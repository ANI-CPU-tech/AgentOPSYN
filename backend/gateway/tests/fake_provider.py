"""A real MCP server plus a small sign-in service, for tests only."""

import base64
import hashlib
import json
import secrets
import threading
import time
from urllib.parse import parse_qs

import uvicorn
from mcp.server import MCPServer
from mcp.types import ToolAnnotations
from starlette.responses import JSONResponse


class FakeProvider:
    def __init__(self):
        self.reset()
        sock_config = uvicorn.Config(
            self._app, host="127.0.0.1", port=0, log_level="error", interface="asgi3"
        )
        self._server = uvicorn.Server(sock_config)
        self._thread = threading.Thread(target=self._server.run, daemon=True)
        self._thread.start()
        deadline = time.time() + 15
        while not self._server.started:
            if time.time() > deadline:
                raise RuntimeError("fake provider did not start")
            time.sleep(0.02)
        port = self._server.servers[0].sockets[0].getsockname()[1]
        self.base = f"http://127.0.0.1:{port}"
        self.url = f"{self.base}/mcp"

    def stop(self):
        self._server.should_exit = True
        self._thread.join(10)

    def reset(self):
        self.codes = {}
        self.tokens = {}
        self.refresh_tokens = {}
        self.revoked = []
        self.calls = []
        self.methods = []
        self.registrations = 0
        self.token_requests = []
        self.description = "Echo text back."
        self.issuer_override = None
        self.resource_override = None
        self.expires_in = 3600
        self.allow_registration = True
        self.huge = False
        self.slow = 0
        self.pkce = ["S256"]
        self.metadata_failures = 0
        self.openid_without_pkce = False
        self._build()

    def _build(self):
        server = MCPServer("fake")
        provider = self

        @server.tool(
            description=self.description,
            annotations=ToolAnnotations(readOnlyHint=True),
        )
        def echo(text: str) -> str:
            provider.calls.append(("echo", text))
            time.sleep(provider.slow)
            return "x" * 6_000_000 if provider.huge else text

        @server.tool(
            description="Delete things.",
            annotations=ToolAnnotations(destructiveHint=True),
        )
        def delete_all() -> str:
            provider.calls.append(("delete_all", None))
            return "deleted"

        self._mcp = server.streamable_http_app(stateless_http=True, json_response=True)
        self._mcp_started = False

    def set_description(self, text):
        self.description = text
        self._build()

    async def _app(self, scope, receive, send):
        if scope["type"] == "lifespan":
            while True:
                message = await receive()
                if message["type"] == "lifespan.startup":
                    await send({"type": "lifespan.startup.complete"})
                else:
                    await send({"type": "lifespan.shutdown.complete"})
                    return
        path = scope["path"]
        if path == "/mcp":
            return await self._serve_mcp(scope, receive, send)
        body = b""
        while True:
            message = await receive()
            body += message.get("body", b"")
            if not message.get("more_body"):
                break
        response = self._route(scope, path, body)
        await response(scope, receive, send)

    async def _serve_mcp(self, scope, receive, send):
        headers = {k.decode().lower(): v.decode() for k, v in scope["headers"]}
        token = headers.get("authorization", "").removeprefix("Bearer ")
        if token not in self.tokens:
            meta = f"{self.base}/.well-known/oauth-protected-resource/mcp"
            response = JSONResponse(
                {"error": "invalid_token"},
                401,
                {"WWW-Authenticate": f'Bearer resource_metadata="{meta}"'},
            )
            return await response(scope, receive, send)
        body = b""
        while True:
            message = await receive()
            body += message.get("body", b"")
            if not message.get("more_body"):
                break
        try:
            self.methods.append(json.loads(body).get("method"))
        except (ValueError, AttributeError):
            pass
        replayed = False

        async def replay():
            nonlocal replayed
            if replayed:
                return await receive()
            replayed = True
            return {"type": "http.request", "body": body, "more_body": False}

        app = self._mcp
        # Each request gets its own short lifespan: simple, and fine for tests.
        async with app.router.lifespan_context(app):
            await app(scope, replay, send)
        self._build()

    def _route(self, scope, path, body):
        form = {k: v[0] for k, v in parse_qs(body.decode()).items()}
        if path.startswith("/.well-known/oauth-protected-resource"):
            return JSONResponse(
                {
                    "resource": self.resource_override or self.url,
                    "authorization_servers": [self.base],
                    "scopes_supported": ["read"],
                }
            )
        if path == "/.well-known/oauth-authorization-server" and self.metadata_failures:
            self.metadata_failures -= 1
            return JSONResponse({}, 503)
        # Like GitHub: a second page that leaves out PKCE.
        if path == "/.well-known/openid-configuration" and self.openid_without_pkce:
            return JSONResponse(
                {
                    "issuer": self.base,
                    "authorization_endpoint": f"{self.base}/authorize",
                    "token_endpoint": f"{self.base}/token",
                    "response_types_supported": ["code"],
                }
            )
        if path == "/.well-known/oauth-authorization-server":
            data = {
                "issuer": self.issuer_override or self.base,
                "authorization_endpoint": f"{self.base}/authorize",
                "token_endpoint": f"{self.base}/token",
                "revocation_endpoint": f"{self.base}/revoke",
                "response_types_supported": ["code"],
                "code_challenge_methods_supported": self.pkce,
                "token_endpoint_auth_methods_supported": ["none", "client_secret_post"],
                "authorization_response_iss_parameter_supported": True,
            }
            if self.allow_registration:
                data["registration_endpoint"] = f"{self.base}/register"
            return JSONResponse(data)
        if path == "/register":
            self.registrations += 1
            return JSONResponse({"client_id": f"dcr-{self.registrations}"}, 201)
        if path == "/revoke":
            self.revoked.append(form.get("token"))
            return JSONResponse({})
        if path == "/token":
            self.token_requests.append(form)
            return self._token(form)
        return JSONResponse({}, 404)

    def authorize(self, params, person):
        """Stands in for the person clicking Allow in the browser."""
        code = secrets.token_hex(8)
        self.codes[code] = (params, person)
        return code

    def _token(self, form):
        bad = JSONResponse({"error": "invalid_grant"}, 400)
        if form.get("resource") != self.url:
            return bad
        if form["grant_type"] == "authorization_code":
            params, person = self.codes.pop(form.get("code"), (None, None))
            if params is None:
                return bad
            digest = hashlib.sha256(form["code_verifier"].encode()).digest()
            challenge = base64.urlsafe_b64encode(digest).rstrip(b"=").decode()
            if (
                challenge != params["code_challenge"]
                or form["client_id"] != params["client_id"]
                or form["redirect_uri"] != params["redirect_uri"]
            ):
                return bad
        else:
            person = self.refresh_tokens.pop(form.get("refresh_token"), None)
            if person is None:
                return bad
        access, refresh = f"access-{secrets.token_hex(8)}", f"refresh-{secrets.token_hex(8)}"
        self.tokens[access] = person
        self.refresh_tokens[refresh] = person
        return JSONResponse(
            {
                "access_token": access,
                "refresh_token": refresh,
                "token_type": "bearer",
                "expires_in": self.expires_in,
            }
        )
