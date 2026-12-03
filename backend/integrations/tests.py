import hashlib
import hmac
import json
import time
from unittest import mock

from django.core.cache import cache
from django.test import SimpleTestCase, TestCase
from rest_framework.test import APIClient, APIRequestFactory, force_authenticate

from accounts.models import Organization, User
from agent.models import AgentRun
from gateway.models import McpServer
from .adapters import get_adapter
from .crypto import decrypt_credential, encrypt_credential
from .models import Event, Integration, WebhookEndpoint
from .views import WebhookReceiverView
from .webhooks import verify_signature

SECRET = "a-test-secret-of-enough-length"


def sign(body, secret=SECRET, prefix="sha256="):
    return prefix + hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()


class SignatureTests(SimpleTestCase):
    def test_each_provider(self):
        body = b'{"a":1}'
        now = time.time()
        stamp = str(int(now))
        good = {
            "github": {"X-Hub-Signature-256": sign(body)},
            "jira": {"X-Hub-Signature": sign(body)},
            "datadog": {"X-AgentOPSYN-Token": SECRET},
            "slack": {
                "X-Slack-Request-Timestamp": stamp,
                "X-Slack-Signature": sign(f"v0:{stamp}:".encode() + body, prefix="v0="),
            },
        }
        for source, headers in good.items():
            self.assertTrue(verify_signature(source, SECRET, body, headers, now), source)
            self.assertFalse(verify_signature(source, SECRET, body, {}, now), source)
            self.assertFalse(verify_signature(source, "", body, headers, now), source)
            self.assertFalse(verify_signature(source, "other", body, headers, now), source)
            if source != "datadog":
                self.assertFalse(
                    verify_signature(source, SECRET, body + b" ", headers, now), source
                )
        self.assertFalse(
            verify_signature("slack", SECRET, body, good["slack"], now + 400)
        )
        self.assertFalse(
            verify_signature("github", SECRET, body, {"X-Hub-Signature-256": "é"}, now)
        )
        self.assertFalse(verify_signature("other", SECRET, body, {}, now))

    def test_different_pull_requests_have_different_keys(self):
        adapter = get_adapter("github")
        keys = {
            adapter.get_idempotency_key({}, {"X-GitHub-Delivery": d}) for d in ("1", "2")
        }
        self.assertEqual(len(keys), 2)

    def test_jira_link_uses_the_real_site(self):
        payload = {
            "issue": {"key": "AB-1", "self": "https://x.atlassian.net/rest/api/2/issue/1"}
        }
        self.assertEqual(
            get_adapter("jira").normalize(payload, {})["url"],
            "https://x.atlassian.net/browse/AB-1",
        )


class WebhookTests(TestCase):
    def setUp(self):
        cache.clear()
        self.orgs = [
            Organization.objects.create(name=n, slug=n) for n in ("one", "two")
        ]
        self.endpoints = [
            WebhookEndpoint.objects.create(
                org=o, source="github", secret=encrypt_credential(SECRET)
            )
            for o in self.orgs
        ]
        patcher = mock.patch("integrations.views.normalize_and_embed")
        self.task = patcher.start()
        self.addCleanup(patcher.stop)

    def send(self, endpoint=None, delivery="d1", secret=SECRET, body=None, event="push"):
        body = body if body is not None else json.dumps({"ref": "main"}).encode()
        return APIClient().post(
            f"/api/webhooks/in/{(endpoint or self.endpoints[0]).id}/",
            body,
            content_type="application/json",
            HTTP_X_HUB_SIGNATURE_256=sign(body, secret),
            HTTP_X_GITHUB_DELIVERY=delivery,
            HTTP_X_GITHUB_EVENT=event,
        )

    def test_signed_event_is_saved_with_its_type(self):
        self.assertEqual(self.send(event="pull_request").status_code, 202)
        self.assertEqual(Event.objects.get().event_type, "pull_request")
        self.task.delay.assert_called_once()

    def test_wrong_signature_saves_nothing(self):
        self.assertEqual(self.send(secret="wrong").status_code, 401)
        self.assertFalse(Event.objects.exists())

    def test_turned_off_address_is_not_found(self):
        WebhookEndpoint.objects.update(is_active=False)
        self.assertEqual(self.send().status_code, 404)

    def test_same_event_in_two_organizations_is_saved_for_both(self):
        for endpoint in self.endpoints:
            self.assertEqual(self.send(endpoint).status_code, 202)
        self.assertEqual(Event.objects.count(), 2)

    def test_repeat_is_skipped(self):
        self.send()
        Event.objects.update(embedding_status="done")
        self.assertEqual(self.send().status_code, 200)
        self.assertEqual(self.task.delay.call_count, 1)

    def test_retry_after_queue_failure_is_queued(self):
        self.task.delay.side_effect = ConnectionError
        with self.assertRaises(ConnectionError):
            self.send()
        self.task.delay.side_effect = None
        self.assertEqual(self.send().status_code, 202)
        self.assertEqual(Event.objects.count(), 1)

    def test_bad_bodies(self):
        for body in (b"", b"x", b"[]", b"1", b"null"):
            self.assertEqual(self.send(body=body).status_code, 400, body)

    def test_slack_challenge_needs_a_signature(self):
        endpoint = WebhookEndpoint.objects.create(
            org=self.orgs[0], source="slack", secret=encrypt_credential(SECRET)
        )
        body = json.dumps({"type": "url_verification", "challenge": "c"}).encode()
        stamp = str(int(time.time()))
        headers = {
            "HTTP_X_SLACK_REQUEST_TIMESTAMP": stamp,
            "HTTP_X_SLACK_SIGNATURE": sign(f"v0:{stamp}:".encode() + body, prefix="v0="),
        }
        url = f"/api/webhooks/in/{endpoint.id}/"
        post = APIClient().post
        good = post(url, body, content_type="application/json", **headers)
        self.assertEqual(good.data, {"challenge": "c"})
        self.assertEqual(post(url, body, content_type="application/json").status_code, 401)


class AlertIntakeTests(TestCase):
    """Only a signed alert may start the AI."""

    def setUp(self):
        cache.clear()
        self.org = Organization.objects.create(name="One", slug="one")
        self.admin = User.objects.create_user(
            email="a@one.test", password="a-Long-pass-918", org=self.org, role="admin"
        )
        McpServer.objects.create(
            org=self.org, name="S", url="https://s.test/mcp", auth_type="none",
            alert_user=self.admin,
        )
        for target in ("integrations.views.normalize_and_embed", "agent.runner.enqueue"):
            patcher = mock.patch(target)
            patcher.start()
            self.addCleanup(patcher.stop)
        self.endpoint = WebhookEndpoint.objects.create(
            org=self.org, source="datadog", secret=encrypt_credential(SECRET)
        )
        self.alert = {"id": "1", "title": "CPU high", "alert_transition": "Triggered"}

    def send(self, secret):
        return APIClient().post(
            f"/api/webhooks/in/{self.endpoint.pk}/",
            self.alert,
            format="json",
            headers={"X-AgentOPSYN-Token": secret},
        )

    def test_signed_alert_starts_the_ai_once(self):
        self.assertEqual(self.send(SECRET).status_code, 202)
        self.send(SECRET)
        run = AgentRun.objects.get()
        self.assertEqual((run.org, run.trigger, run.user), (self.org, "alert", None))

    def test_wrong_signature_does_not(self):
        self.assertEqual(self.send("wrong-secret-value").status_code, 401)
        self.assertFalse(AgentRun.objects.exists())

    def test_old_unsigned_address_does_not(self):
        view = WebhookReceiverView.as_view(authentication_classes=[])
        request = APIRequestFactory().post("/", self.alert, format="json")
        force_authenticate(request, self.admin)
        self.assertEqual(view(request, source="datadog").status_code, 202)
        self.assertFalse(AgentRun.objects.exists())


class IntegrationTests(TestCase):
    def setUp(self):
        cache.clear()
        org = Organization.objects.create(name="one", slug="one")
        user = User.objects.create_user("a@one.test", "pw", org, role="admin")
        self.api = APIClient()
        self.api.force_authenticate(user)

    def add(self, source, config):
        return self.api.post(
            "/api/integrations/", {"source": source, "config": config}, format="json"
        )

    @mock.patch("integrations.views.sync_notion_pages")
    @mock.patch("integrations.views.verify_notion", return_value=True)
    def test_secrets_are_encrypted_and_hidden(self, *_):
        for source, key in (("notion", "token"), ("datadog", "api_key")):
            reply = self.add(source, {key: "plain-secret", "workspace": "w"})
            self.assertEqual(reply.status_code, 201, reply.data)
            self.assertEqual(reply.data["config"], {"workspace": "w"})
            saved = Integration.objects.get(source=source).config[key]
            self.assertNotIn("plain-secret", saved)
            self.assertEqual(decrypt_credential(saved), "plain-secret")
        self.assertNotIn("token", str(self.api.get("/api/integrations/").data))

    @mock.patch("integrations.views.sync_notion_pages")
    @mock.patch("integrations.views.verify_notion", return_value=False)
    def test_bad_notion_token_is_refused(self, _, sync):
        self.assertEqual(self.add("notion", {"token": "x"}).status_code, 400)
        sync.delay.assert_not_called()

    @mock.patch("integrations.views.sync_notion_pages")
    @mock.patch("integrations.views.verify_notion", return_value=True)
    def test_notion_update_starts_sync_with_all_inputs(self, _, sync):
        pk = self.add("notion", {"token": "x"}).data["id"]
        reply = self.api.put(
            f"/api/integrations/{pk}/", {"config": {"token": "y"}}, format="json"
        )
        self.assertEqual(reply.status_code, 200)
        self.assertEqual(
            set(sync.delay.call_args.kwargs), {"integration_id", "org_id"}
        )

    def test_webhook_secret_is_shown_once_and_encrypted(self):
        reply = self.api.post("/api/webhook-endpoints/", {"source": "github"})
        self.assertEqual(reply.status_code, 201)
        secret = reply.data["secret"]
        self.assertNotIn(secret, WebhookEndpoint.objects.get().secret)
        self.assertNotIn(secret, str(self.api.get("/api/webhook-endpoints/").data))
        self.assertEqual(
            self.api.post("/api/webhook-endpoints/", {"source": "slack"}).status_code, 400
        )
