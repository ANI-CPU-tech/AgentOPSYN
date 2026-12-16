from unittest import mock
from urllib.parse import parse_qsl, urlsplit

from django.core.cache import cache
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from accounts.models import Organization, User
from gateway import policy
from gateway.models import McpServer, McpTool
from .fake_provider import FakeProvider


def fake_opa(data):
    """Same rules as policy/gateway.rego, which has its own tests."""
    tool = data["tool"]
    if (
        not data["server"]["enabled"]
        or tool["status"] not in ("new", "reviewed")
        or (tool["status"] == "reviewed" and not tool["allowed"])
        or data["user"]["org_id"] != data["server"]["org_id"]
        or data.get("grant") not in ("none", "once", "always")
    ):
        return "deny", "denied"
    tier = 2 if tool["risk_tier"] == 0 and tool["destructive_hint"] else tool["risk_tier"]
    read_ok = (tool["allowed"] and tool["status"] == "reviewed" and tier == 0) or (
        data["grant"] in ("once", "always")
        and tool.get("read_only_hint")
        and not tool["destructive_hint"]
    )
    if data.get("read_only") and not read_ok:
        return "deny", "read only"
    if data.get("approved"):
        approval = data.get("approval") or {}
        if (
            approval.get("approver_id") != data["user"]["id"]
            or approval.get("exact") is not True
            or not approval.get("execution_key")
            or not approval.get("action_id")
        ):
            return "deny", "bad approval"
    if read_ok:
        return "allow", "ok"
    if data.get("approved"):
        return "allow", "approved"
    return "needs_approval", "approval"


@override_settings(DEBUG_MCP_HOSTS=["127.0.0.1"])
class GatewayTestCase(TestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.provider = FakeProvider()
        cls.addClassCleanup(cls.provider.stop)

    def setUp(self):
        cache.clear()
        self.provider.reset()
        patcher = mock.patch.object(policy, "decide", side_effect=fake_opa)
        self.opa = patcher.start()
        self.addCleanup(patcher.stop)
        self.org = Organization.objects.create(name="One", slug="one")
        self.other_org = Organization.objects.create(name="Two", slug="two")
        self.admin = self.make_user("admin@one.test", "admin")
        self.engineer = self.make_user("eng@one.test", "engineer")
        self.outsider = self.make_user("admin@two.test", "admin", self.other_org)

    def make_user(self, email, role, org=None):
        return User.objects.create_user(
            email=email, password="a-Long-pass-918", org=org or self.org, role=role
        )

    def api(self, user):
        client = APIClient()
        client.force_authenticate(user)
        return client

    def add_server(self):
        reply = self.api(self.admin).post(
            "/api/mcp/servers/", {"name": "Fake", "url": self.provider.url}, format="json"
        )
        self.assertEqual(reply.status_code, 201, reply.data)
        return McpServer.objects.get(pk=reply.data["id"])

    def begin(self, user, server):
        reply = self.api(user).post(f"/api/mcp/servers/{server.id}/connection/")
        self.assertEqual(reply.status_code, 200, reply.data)
        return dict(parse_qsl(urlsplit(reply.data["authorization_url"]).query))

    def finish(self, user, params, code=None, **extra):
        data = {
            "state": params["state"],
            "code": code or self.provider.authorize(params, user.email),
            "iss": self.provider.base,
            **extra,
        }
        return self.api(user).post("/api/mcp/oauth/callback/", data, format="json")

    def connect(self, user, server):
        reply = self.finish(user, self.begin(user, server))
        self.assertEqual(reply.status_code, 200, reply.data)

    def ready_tool(self, name="echo", tier=0):
        """A server with one allowed tool, and the admin signed in."""
        server = self.add_server()
        self.connect(self.admin, server)
        reply = self.api(self.admin).post(f"/api/mcp/servers/{server.id}/sync-tools/")
        self.assertEqual(reply.status_code, 200, reply.data)
        tool = McpTool.objects.get(server=server, name=name)
        reply = self.review(tool, True, tier)
        self.assertEqual(reply.status_code, 200, reply.data)
        tool.refresh_from_db()
        return tool

    def review(self, tool, allowed, tier, user=None, fingerprint=None):
        return self.api(user or self.admin).patch(
            f"/api/mcp/tools/{tool.id}/",
            {
                "allowed": allowed,
                "risk_tier": tier,
                "fingerprint": fingerprint or tool.fingerprint,
            },
            format="json",
        )

    def call(self, user, tool, arguments=None):
        return self.api(user).post(
            f"/api/mcp/tools/{tool.id}/call/",
            {"arguments": {"text": "hi"} if arguments is None else arguments},
            format="json",
        )
