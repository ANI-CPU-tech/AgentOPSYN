import json
import secrets

from django.db import transaction
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from accounts.permissions import IsAdmin
from agent import alerts
from .adapters import get_adapter
from .authentication import APIKeyAuthentication
from .crypto import decrypt_credential, encrypt_credential
from .handshakes import verify_github, verify_jira, verify_notion, verify_slack
from .models import Event, Integration, WebhookEndpoint
from .serializers import (
    SECRET_KEYS,
    EventSerializer,
    IntegrationSerializer,
    WebhookEndpointSerializer,
)
from .tasks import normalize_and_embed, scrape_github_history, sync_notion_pages
from .webhooks import verify_signature

MAX_WEBHOOK_BYTES = 1_000_000


def _ingest(source, payload, headers, org, signed=False):
    """Save one event and queue it. A repeat of the same event is skipped."""
    if not isinstance(payload, dict):
        return Response(
            {"detail": "Expected a JSON object."}, status=status.HTTP_400_BAD_REQUEST
        )
    adapter = get_adapter(source)
    try:
        key = adapter.get_idempotency_key(payload, headers)[:255]
        normalized = adapter.normalize(payload, headers)
    except Exception:
        return Response(
            {"detail": "Could not read this event."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    event, created = Event.objects.get_or_create(
        org=org,
        idempotency_key=key,
        defaults={
            "source": source,
            "event_type": str(normalized["event_type"])[:100],
            "raw_payload": payload,
            "normalized_payload": normalized,
        },
    )
    if signed:
        # Unsigned events could be fake, so they never start the AI.
        alerts.start(event)
    # A "pending" repeat means queueing failed the first time, so queue it again.
    if not created and event.embedding_status != "pending":
        return Response({"detail": "duplicate, skipped"}, status=status.HTTP_200_OK)
    normalize_and_embed.delay(str(event.id))
    return Response({"event_id": str(event.id)}, status=status.HTTP_202_ACCEPTED)


class WebhookReceiverView(APIView):
    """Old API-key webhook. Removed together with the old integrations (D12)."""

    authentication_classes = [APIKeyAuthentication]
    permission_classes = [IsAuthenticated]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "webhook"

    def post(self, request, source):
        if source not in ("github", "jira", "slack", "notion", "datadog"):
            return Response(
                {"detail": "Unknown source."}, status=status.HTTP_404_NOT_FOUND
            )
        return _ingest(source, request.data, request.headers, request.user.org)


class SignedWebhookView(APIView):
    """Each organization has its own address and secret per provider."""

    authentication_classes = []
    permission_classes = []
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "webhook"

    def post(self, request, pk):
        endpoint = (
            WebhookEndpoint.objects.select_related("org")
            .filter(pk=pk, is_active=True)
            .first()
        )
        if endpoint is None:
            return Response(status=status.HTTP_404_NOT_FOUND)

        # The signature covers the exact bytes, so read them before parsing.
        body = request._request.body
        if len(body) > MAX_WEBHOOK_BYTES:
            return Response(status=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE)
        secret = decrypt_credential(endpoint.secret)
        if not verify_signature(endpoint.source, secret, body, request.headers):
            return Response(
                {"detail": "Invalid signature."}, status=status.HTTP_401_UNAUTHORIZED
            )
        try:
            payload = json.loads(body)
        except ValueError:
            return Response(
                {"detail": "Invalid JSON."}, status=status.HTTP_400_BAD_REQUEST
            )

        # Slack asks for this once when the address is added.
        if (
            endpoint.source == "slack"
            and isinstance(payload, dict)
            and payload.get("type") == "url_verification"
        ):
            return Response({"challenge": str(payload.get("challenge", ""))})
        return _ingest(
            endpoint.source, payload, request.headers, endpoint.org, signed=True
        )


class WebhookEndpointView(APIView):
    """Admins create, list, and remove signed webhook addresses."""

    permission_classes = [IsAdmin]

    def get(self, request):
        endpoints = WebhookEndpoint.objects.filter(org=request.user.org)
        return Response(WebhookEndpointSerializer(endpoints, many=True).data)

    def post(self, request):
        source = request.data.get("source")
        if source not in dict(WebhookEndpoint.SOURCE_CHOICES):
            return Response(
                {"detail": "Unknown source."}, status=status.HTTP_400_BAD_REQUEST
            )
        # Slack gives you its signing secret. For the others we create one.
        given = str(request.data.get("secret") or "").strip()
        if source == "slack" and not given:
            return Response(
                {"detail": "Paste the Slack signing secret."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        secret = given or secrets.token_urlsafe(32)
        if len(secret) < 16:
            return Response(
                {"detail": "The secret must have at least 16 characters."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        endpoint, _ = WebhookEndpoint.objects.update_or_create(
            org=request.user.org,
            source=source,
            defaults={"secret": encrypt_credential(secret), "is_active": True},
        )
        data = WebhookEndpointSerializer(endpoint).data
        if not given:
            data["secret"] = secret  # Shown only once.
        return Response(data, status=status.HTTP_201_CREATED)


class WebhookEndpointDetailView(APIView):
    permission_classes = [IsAdmin]

    def delete(self, request, pk):
        deleted, _ = WebhookEndpoint.objects.filter(
            pk=pk, org=request.user.org
        ).delete()
        if not deleted:
            return Response(status=status.HTTP_404_NOT_FOUND)
        return Response(status=status.HTTP_204_NO_CONTENT)


def _verify_and_encrypt(source, config, saved=None):
    """Check new credentials with the provider and encrypt them. Returns (config, error)."""
    config = dict(config)
    saved = saved or {}
    token = config.get("token")
    if source == "github" and token and not verify_github(token):
        return None, "Invalid GitHub token."
    if source == "notion" and token and not verify_notion(token):
        return None, "Invalid Notion token."
    if source == "jira" and token:
        domain = config.get("domain") or saved.get("domain") or ""
        email = config.get("email") or saved.get("email") or ""
        if not verify_jira(domain, email, token):
            return None, "Invalid Jira credentials."
    if (
        source == "slack"
        and "webhook_url" in config
        and not verify_slack(config["webhook_url"])
    ):
        return None, "Invalid Slack webhook URL."
    for key in SECRET_KEYS & config.keys():
        config[key] = encrypt_credential(str(config[key]))
    return config, None


def _start_sync(integration, user, limit=50):
    if not integration.is_active:
        return
    if integration.source == "github":
        repositories = integration.config.get("repositories", [])
        if isinstance(repositories, str):
            repositories = [repositories]
        for repo_name in repositories:
            scrape_github_history.delay(
                repo_full_name=repo_name,
                org_id=str(integration.org_id),
                user_id=str(user.id),
                limit=limit,
            )
    elif integration.source == "notion":
        sync_notion_pages.delay(
            integration_id=str(integration.id), org_id=str(integration.org_id)
        )


def _bad_request(detail):
    return Response({"detail": detail}, status=status.HTTP_400_BAD_REQUEST)


class IntegrationListCreateView(APIView):
    """Old API-key integrations. They are replaced by MCP connectors."""

    permission_classes = [IsAdmin]

    def get(self, request):
        integrations = Integration.objects.filter(org=request.user.org)
        return Response(IntegrationSerializer(integrations, many=True).data)

    def post(self, request):
        source = request.data.get("source")
        config = request.data.get("config", {})
        if not isinstance(config, dict):
            return _bad_request("config must be an object.")
        if Integration.objects.filter(org=request.user.org, source=source).exists():
            return _bad_request(
                f"Integration for {source} already exists. Use PUT to update."
            )
        config, error = _verify_and_encrypt(source, config)
        if error:
            return _bad_request(error)
        serializer = IntegrationSerializer(data={"source": source, "config": config})
        serializer.is_valid(raise_exception=True)
        integration = serializer.save(org=request.user.org)
        _start_sync(integration, request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class IntegrationDetailView(APIView):
    permission_classes = [IsAdmin]

    def _get_integration(self, pk, org):
        return Integration.objects.filter(pk=pk, org=org).first()

    def get(self, request, pk):
        obj = self._get_integration(pk, request.user.org)
        if not obj:
            return Response(status=status.HTTP_404_NOT_FOUND)
        return Response(IntegrationSerializer(obj).data)

    def put(self, request, pk):
        obj = self._get_integration(pk, request.user.org)
        if not obj:
            return Response(status=status.HTTP_404_NOT_FOUND)
        config = request.data.get("config", {})
        if not isinstance(config, dict):
            return _bad_request("config must be an object.")
        config, error = _verify_and_encrypt(obj.source, config, obj.config)
        if error:
            return _bad_request(error)
        with transaction.atomic():
            obj = Integration.objects.select_for_update().get(pk=obj.pk)
            obj.config = {**obj.config, **config}
            if isinstance(request.data.get("is_active"), bool):
                obj.is_active = request.data["is_active"]
            obj.save(update_fields=["config", "is_active"])
        _start_sync(obj, request.user)
        return Response(IntegrationSerializer(obj).data)

    def delete(self, request, pk):
        obj = self._get_integration(pk, request.user.org)
        if not obj:
            return Response(status=status.HTTP_404_NOT_FOUND)
        obj.is_active = False
        obj.save(update_fields=["is_active"])
        return Response(status=status.HTTP_204_NO_CONTENT)

    def patch(self, request, pk):
        obj = self._get_integration(pk, request.user.org)
        if not obj:
            return Response(status=status.HTTP_404_NOT_FOUND)
        if not obj.is_active:
            return _bad_request("This integration is turned off.")
        _start_sync(obj, request.user)
        return Response({"detail": "Sync triggered!"}, status=status.HTTP_200_OK)


class EventListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        events = Event.objects.filter(org=request.user.org).order_by("-ingested_at")[
            :100
        ]
        return Response(EventSerializer(events, many=True).data)


class EventDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        try:
            event = Event.objects.get(pk=pk, org=request.user.org)
        except Event.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)
        return Response(EventSerializer(event).data)
