"""Per-person sign-in to MCP servers (OAuth 2.1 with PKCE)."""

import base64
import hashlib
import json
import logging
import secrets
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone as dt_timezone
from urllib.parse import urlencode, urlsplit

import anyio
import httpx2
from asgiref.sync import async_to_sync
from django.conf import settings
from django.db import transaction
from django.utils import timezone
from mcp.client.auth.utils import (
    build_oauth_authorization_server_metadata_discovery_urls,
    build_protected_resource_metadata_discovery_urls,
    extract_resource_metadata_from_www_auth,
    extract_scope_from_www_auth,
    issuers_match,
)
from mcp.shared.auth import OAuthMetadata, ProtectedResourceMetadata
from pydantic import ValidationError

from integrations.crypto import decrypt_credential, encrypt_credential

from .client import list_tools
from .errors import GatewayError, NeedsClientDetails, NeedsSignIn, ServerUnavailable
from .models import McpConnection, McpOAuthClient, OAuthState
from .net import check_url, make_client

logger = logging.getLogger(__name__)

STATE_LIFETIME = timedelta(minutes=10)
REFRESH_MARGIN = timedelta(seconds=60)
TOTAL_TIMEOUT_SECONDS = 25
AUTH_METHODS = ("none", "client_secret_post", "client_secret_basic")


class SignInFailed(GatewayError):
    code = "sign_in_failed"


class _NoSignInDetails(Exception):
    pass


@dataclass
class Discovery:
    requires_sign_in: bool
    issuer: str = ""
    resource: str = ""
    scope: str = ""
    metadata: OAuthMetadata | None = None


def redirect_uri():
    return f"{settings.FRONTEND_URL}/connectors/callback"


def client_metadata_url():
    return f"{settings.BACKEND_URL}/api/mcp/client-metadata.json"


def is_local():
    host = urlsplit(settings.FRONTEND_URL).hostname
    return host in ("localhost", "127.0.0.1")


def client_metadata():
    """What we tell a sign-in service about this app."""
    return {
        "client_name": "AgentOPSYN",
        "client_uri": settings.FRONTEND_URL,
        "redirect_uris": [redirect_uri()],
        "grant_types": ["authorization_code", "refresh_token"],
        "response_types": ["code"],
        "application_type": "native" if is_local() else "web",
    }


# --- Discovery ---------------------------------------------------------------


async def _get_model(http, url, model):
    try:
        check_url(url)
    except GatewayError:
        return None
    # A brief failure must not send us to the next page: it may list less.
    for last_try in (False, True):
        try:
            response = await http.get(url, headers={"Accept": "application/json"})
        except httpx2.HTTPError:
            if last_try:
                raise
            continue
        if response.status_code == 429 or response.status_code >= 500:
            if last_try:
                raise ServerUnavailable(
                    "The sign-in service is having problems. Try again in a minute."
                )
            continue
        break
    if response.status_code == 200:
        try:
            return model.model_validate_json(response.content)
        except ValidationError:
            pass
    return None


def _resource_matches(resource: str, server_url: str) -> bool:
    """The server's own description must cover the address we connect to."""
    a, b = urlsplit(resource), urlsplit(server_url)
    same_origin = (a.scheme, a.hostname, a.port) == (b.scheme, b.hostname, b.port)
    base = a.path.rstrip("/")
    path = b.path.rstrip("/")
    return same_origin and (path == base or path.startswith(base + "/"))


async def _discover(url) -> Discovery:
    probe = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": "2025-11-25",
            "capabilities": {},
            "clientInfo": {"name": "AgentOPSYN", "version": "1.0"},
        },
    }
    headers = {"Accept": "application/json, text/event-stream"}
    with anyio.fail_after(TOTAL_TIMEOUT_SECONDS):
        async with make_client() as http:
            # Only the status is needed, so do not wait for a streamed body.
            async with http.stream("POST", url, json=probe, headers=headers) as reply:
                status = reply.status_code
            if status in (200, 202):
                return Discovery(requires_sign_in=False)
            if status not in (400, 401, 403, 404, 405):
                raise ServerUnavailable(f"The server answered with error {status}.")

            hinted = extract_resource_metadata_from_www_auth(reply)
            resource_info = None
            for candidate in build_protected_resource_metadata_discovery_urls(
                hinted, url
            ):
                resource_info = await _get_model(
                    http, candidate, ProtectedResourceMetadata
                )
                if resource_info:
                    break

            if resource_info:
                resource = str(resource_info.resource)
                if not _resource_matches(resource, url):
                    raise SignInFailed("The server's sign-in details do not match it.")
                issuer = str(resource_info.authorization_servers[0])
                candidates = build_oauth_authorization_server_metadata_discovery_urls(
                    issuer, url
                )
                scope = extract_scope_from_www_auth(reply)
                if scope is None:
                    scope = " ".join(resource_info.scopes_supported or [])
            else:
                parts = urlsplit(url)
                resource = url
                issuer = f"{parts.scheme}://{parts.netloc}"
                candidates = build_oauth_authorization_server_metadata_discovery_urls(
                    None, url
                )
                scope = extract_scope_from_www_auth(reply) or ""

            metadata = None
            for candidate in candidates:
                metadata = await _get_model(http, candidate, OAuthMetadata)
                if metadata:
                    break
    if metadata is None:
        raise _NoSignInDetails
    if not issuers_match(str(metadata.issuer), issuer):
        raise SignInFailed("The sign-in service's details do not match.")
    if "S256" not in (metadata.code_challenge_methods_supported or []):
        raise SignInFailed("The sign-in service does not support secure sign-in (PKCE).")
    for endpoint in (
        metadata.authorization_endpoint,
        metadata.token_endpoint,
        metadata.registration_endpoint,
        metadata.revocation_endpoint,
    ):
        if endpoint:
            check_url(str(endpoint))
    supported = metadata.scopes_supported or []
    if scope and "offline_access" in supported and "offline_access" not in scope.split():
        scope += " offline_access"
    return Discovery(True, str(metadata.issuer), resource, scope, metadata)


def discover(url) -> Discovery:
    check_url(url)
    try:
        return async_to_sync(_discover)(url)
    except _NoSignInDetails:
        # Newer servers may not accept our probe. Check if they work without sign-in.
        try:
            list_tools(url, "")
        except GatewayError:
            raise ServerUnavailable(
                "This address does not look like an MCP server we can sign in to."
            ) from None
        return Discovery(requires_sign_in=False)
    except (TimeoutError, httpx2.HTTPError) as exc:
        raise ServerUnavailable(
            "Could not reach this server. Check the address and try again."
        ) from exc


# --- Our app details at the sign-in service -----------------------------------


def pick_auth_method(metadata, has_secret):
    supported = metadata.token_endpoint_auth_methods_supported
    if not has_secret:
        return "none"
    if supported and "client_secret_post" in supported:
        return "client_secret_post"
    # RFC 8414: basic is the default when nothing is listed.
    return "client_secret_basic"


def save_manual_client(server, client_id, client_secret):
    found = discover(server.url)
    if not found.requires_sign_in:
        raise GatewayError("This server does not need sign-in.")
    method = pick_auth_method(found.metadata, bool(client_secret))
    # GitHub lists no methods, and expects the secret in the form body.
    if client_secret and not found.metadata.token_endpoint_auth_methods_supported:
        method = "client_secret_post"
    client, _ = McpOAuthClient.objects.update_or_create(
        server=server,
        issuer=found.issuer,
        redirect_uri=redirect_uri(),
        source="manual",
        defaults={
            "client_id": client_id,
            "client_secret": encrypt_credential(client_secret),
            "token_auth_method": method,
            "secret_expires_at": None,
        },
    )
    return client


async def _register(metadata, method):
    body = {**client_metadata(), "token_endpoint_auth_method": method}
    with anyio.fail_after(TOTAL_TIMEOUT_SECONDS):
        async with make_client() as http:
            return await http.post(
                str(metadata.registration_endpoint),
                json=body,
                headers={"Accept": "application/json"},
            )


def _register_client(server, found):
    supported = found.metadata.token_endpoint_auth_methods_supported
    wanted = next(
        (m for m in AUTH_METHODS if m in supported) if supported else iter(()),
        "client_secret_basic",
    )
    try:
        response = async_to_sync(_register)(found.metadata, wanted)
        data = response.json() if response.status_code in (200, 201) else None
    except (TimeoutError, httpx2.HTTPError, ValueError):
        raise ServerUnavailable("Could not register with the sign-in service.")
    if not isinstance(data, dict) or not isinstance(data.get("client_id"), str):
        raise NeedsClientDetails(
            "The sign-in service did not accept automatic registration. "
            "An admin must create an app there and enter its details."
        )
    secret = data.get("client_secret") or ""
    method = data.get("token_endpoint_auth_method") or wanted
    if method not in AUTH_METHODS or (method != "none" and not secret):
        raise SignInFailed("The sign-in service uses a method we do not support.")
    expires = data.get("client_secret_expires_at") or 0
    client, _ = McpOAuthClient.objects.update_or_create(
        server=server,
        issuer=found.issuer,
        redirect_uri=redirect_uri(),
        source="dcr",
        defaults={
            "client_id": data["client_id"][:500],
            "client_secret": encrypt_credential(secret),
            "token_auth_method": method,
            "secret_expires_at": datetime.fromtimestamp(expires, dt_timezone.utc)
            if secret and expires
            else None,
        },
    )
    return client


def resolve_client(server, found) -> McpOAuthClient:
    """Order from the MCP spec: admin's app, CIMD, then automatic registration."""
    saved = {
        c.source: c
        for c in McpOAuthClient.objects.filter(
            server=server, issuer=found.issuer, redirect_uri=redirect_uri()
        )
    }
    if "manual" in saved:
        return saved["manual"]
    if (
        found.metadata.client_id_metadata_document_supported
        and client_metadata_url().startswith("https://")
    ):
        return McpOAuthClient.objects.get_or_create(
            server=server,
            issuer=found.issuer,
            redirect_uri=redirect_uri(),
            source="cimd",
            defaults={
                "client_id": client_metadata_url(),
                "token_auth_method": "none",
            },
        )[0]
    if "dcr" in saved and not saved["dcr"].is_expired:
        return saved["dcr"]
    if found.metadata.registration_endpoint:
        return _register_client(server, found)
    raise NeedsClientDetails(
        "An admin must create an app at this provider and enter its details."
    )


# --- Sign-in -------------------------------------------------------------------


def _hash(value):
    return hashlib.sha256(value.encode()).hexdigest()


def start(user, server, scope_override="") -> str:
    """Returns the address where the user signs in."""
    found = discover(server.url)
    if not found.requires_sign_in:
        raise GatewayError("This server does not need sign-in.")
    client = resolve_client(server, found)
    state = secrets.token_urlsafe(32)
    verifier = secrets.token_urlsafe(64)
    challenge = (
        base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest())
        .rstrip(b"=")
        .decode()
    )
    scope = scope_override or found.scope
    # Only the newest sign-in attempt for this server stays valid.
    OAuthState.objects.filter(user=user, server=server).delete()
    OAuthState.objects.create(
        state_hash=_hash(state),
        user=user,
        server=server,
        client=client,
        code_verifier=encrypt_credential(verifier),
        metadata=json.loads(found.metadata.model_dump_json(exclude_none=True)),
        resource=found.resource,
        scope=scope,
        expires_at=timezone.now() + STATE_LIFETIME,
    )
    params = {
        "response_type": "code",
        "client_id": client.client_id,
        "redirect_uri": client.redirect_uri,
        "state": state,
        "code_challenge": challenge,
        "code_challenge_method": "S256",
        "resource": found.resource,
    }
    if scope:
        params["scope"] = scope
    if "offline_access" in scope.split():
        params["prompt"] = "consent"
    endpoint = str(found.metadata.authorization_endpoint)
    return endpoint + ("&" if "?" in endpoint else "?") + urlencode(params)


async def _post_form(url, form, client_id, secret, method):
    auth = None
    form = {k: v for k, v in form.items() if v}
    if method == "client_secret_basic":
        # RFC 6749 2.3.1: form-encode each part before joining.
        auth = httpx2.BasicAuth(
            urlencode({"": client_id})[1:], urlencode({"": secret})[1:]
        )
    else:
        form["client_id"] = client_id
        if method == "client_secret_post":
            form["client_secret"] = secret
    with anyio.fail_after(TOTAL_TIMEOUT_SECONDS):
        async with make_client() as http:
            return await http.post(
                url,
                data=form,
                auth=auth if auth else httpx2.USE_CLIENT_DEFAULT,
                headers={"Accept": "application/json"},
            )


class _TokenRejected(Exception):
    """The sign-in service said no (not a network problem)."""


def _token_request(url, client, form):
    check_url(url)
    secret = decrypt_credential(client.client_secret)
    if client.client_secret and not secret:
        raise SignInFailed("The saved app secret cannot be read.")
    try:
        response = async_to_sync(_post_form)(
            url, form, client.client_id, secret, client.token_auth_method
        )
    except (TimeoutError, httpx2.HTTPError):
        raise ServerUnavailable("The sign-in service did not answer.")
    if response.status_code >= 500 or response.status_code == 429:
        raise ServerUnavailable("The sign-in service is having problems.")
    try:
        data = response.json()
    except ValueError:
        data = None
    # Some services report errors with status 200, so check the body too.
    if (
        response.status_code != 200
        or not isinstance(data, dict)
        or not isinstance(data.get("access_token"), str)
        or not data["access_token"]
        or data.get("error")
        or str(data.get("token_type") or "bearer").lower() not in ("bearer", "user")
    ):
        raise _TokenRejected
    return data


def _token_fields(data):
    try:
        lifetime = int(data.get("expires_in") or 0)
    except (TypeError, ValueError):
        lifetime = 0
    return {
        "access_token": encrypt_credential(data["access_token"]),
        "scope": str(data.get("scope") or ""),
        "expires_at": timezone.now() + timedelta(seconds=lifetime)
        if lifetime > 0
        else None,
        "status": "connected",
    }


def finish(user, state, code, iss, error) -> McpConnection:
    """Second half of sign-in. The state works once, and only for this user."""
    pending = (
        OAuthState.objects.select_related("server", "client")
        .filter(state_hash=_hash(state), user=user, server__org_id=user.org_id)
        .first()
    )
    if pending is None or pending.expires_at <= timezone.now():
        raise SignInFailed("This sign-in has expired. Please try again.")
    used = OAuthState.objects.filter(pk=pending.pk, used_at__isnull=True).update(
        used_at=timezone.now()
    )
    if not used:
        raise SignInFailed("This sign-in was already used. Please try again.")
    metadata = OAuthMetadata.model_validate(pending.metadata)
    if iss:
        if iss != str(metadata.issuer):
            raise SignInFailed("The sign-in reply came from the wrong service.")
    elif metadata.authorization_response_iss_parameter_supported:
        raise SignInFailed("The sign-in reply is missing required details.")
    if error or not code:
        raise SignInFailed("Sign-in was cancelled or refused.")
    if not pending.server.is_enabled:
        raise SignInFailed("This server is turned off.")

    verifier = decrypt_credential(pending.code_verifier)
    try:
        data = _token_request(
            str(metadata.token_endpoint),
            pending.client,
            {
                "grant_type": "authorization_code",
                "code": code,
                "redirect_uri": pending.client.redirect_uri,
                "code_verifier": verifier,
                "resource": pending.resource,
            },
        )
    except _TokenRejected:
        raise SignInFailed("The sign-in service refused the request.") from None

    refresh = data.get("refresh_token")
    fields = _token_fields(data)
    connection, _ = McpConnection.objects.update_or_create(
        server=pending.server,
        user=user,
        defaults={
            **fields,
            "scope": fields["scope"] or pending.scope,
            "client": pending.client,
            "issuer": str(metadata.issuer),
            "token_endpoint": str(metadata.token_endpoint),
            "revocation_endpoint": str(metadata.revocation_endpoint or ""),
            "resource": pending.resource,
            "refresh_token": encrypt_credential(refresh)
            if isinstance(refresh, str)
            else "",
        },
    )
    pending.delete()
    return connection


def get_access_token(user, server) -> str:
    """A working token for this person, refreshed if it is about to expire."""
    if server.auth_type == "none":
        return ""
    rejected = False
    with transaction.atomic():
        # The lock stops two requests from using the same refresh token.
        connection = (
            McpConnection.objects.select_for_update(of=("self",))
            .select_related("client")
            .filter(server=server, user=user)
            .first()
        )
        if connection is None or connection.status != "connected":
            raise NeedsSignIn("Sign in to this server first.")
        expiring = (
            connection.expires_at is not None
            and connection.expires_at <= timezone.now() + REFRESH_MARGIN
        )
        if expiring:
            refresh = decrypt_credential(connection.refresh_token)
            try:
                if not refresh or connection.client.is_expired:
                    raise _TokenRejected
                data = _token_request(
                    connection.token_endpoint,
                    connection.client,
                    {
                        "grant_type": "refresh_token",
                        "refresh_token": refresh,
                        "resource": connection.resource,
                    },
                )
                fields = _token_fields(data)
                fields["scope"] = fields["scope"] or connection.scope
                for name, value in fields.items():
                    setattr(connection, name, value)
                new_refresh = data.get("refresh_token")
                if isinstance(new_refresh, str) and new_refresh:
                    connection.refresh_token = encrypt_credential(new_refresh)
                connection.save()
            except _TokenRejected:
                # Raised after the block so this change is saved, not rolled back.
                connection.status = "needs_sign_in"
                connection.save(update_fields=["status", "updated_at"])
                rejected = True
        token = decrypt_credential(connection.access_token)
    if rejected or not token:
        raise NeedsSignIn("Your sign-in has expired. Please sign in again.")
    return token


def mark_needs_sign_in(user, server):
    McpConnection.objects.filter(server=server, user=user).update(
        status="needs_sign_in"
    )


def disconnect(connection):
    """Delete our copy first, then ask the provider to cancel it (best effort)."""
    token = decrypt_credential(connection.refresh_token) or decrypt_credential(
        connection.access_token
    )
    client, url = connection.client, connection.revocation_endpoint
    secret = decrypt_credential(client.client_secret)
    connection.delete()
    if not (url and token):
        return False
    try:
        check_url(url)
        response = async_to_sync(_post_form)(
            url, {"token": token}, client.client_id, secret, client.token_auth_method
        )
        return response.status_code == 200
    except (GatewayError, TimeoutError, httpx2.HTTPError):
        logger.warning("Could not cancel a token at the provider.")
        return False
