import uuid
import hashlib
import hmac
import json
import time
from unittest import mock

from django.core.cache import cache
from django.test import SimpleTestCase, TestCase
from rest_framework.test import APIClient

from accounts.models import Organization, User
from agent.models import AgentRun
from gateway.models import McpServer
from .adapters import get_adapter
from .crypto import encrypt_credential
from .models import Event, SlackUser, WebhookEndpoint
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

    def test_test_alert_button_starts_one_investigation(self):
        # 4.5: before, there was no way to check the alert path from settings.
        admin = APIClient()
        admin.force_authenticate(self.admin)
        url = f"/api/webhook-endpoints/{self.endpoint.pk}/test/"
        reply = admin.post(url)
        self.assertEqual(reply.status_code, 200, reply.data)
        run = AgentRun.objects.get()
        self.assertEqual(reply.data["run_id"], str(run.pk))
        self.assertEqual(run.trigger, "alert")
        McpServer.objects.update(alert_user=None)
        reply = admin.post(url)
        self.assertIsNone(reply.data["run_id"])
        self.assertIn("alert account", reply.data["detail"])
        engineer = User.objects.create_user(
            email="e@one.test", password="a-Long-pass-918", org=self.org, role="engineer"
        )
        admin.force_authenticate(engineer)
        self.assertEqual(admin.post(url).status_code, 403)

    def test_wrong_signature_does_not(self):
        self.assertEqual(self.send("wrong-secret-value").status_code, 401)
        self.assertFalse(AgentRun.objects.exists())

    def test_old_unsigned_address_does_not_exist(self):
        self.assertEqual(
            APIClient().post("/api/webhooks/datadog/", self.alert, format="json").status_code,
            404,
        )


class SlackAnswerTests(SimpleTestCase):
    def test_source_links_are_added_to_the_answer(self):
        from types import SimpleNamespace

        from .tasks import _slack_answer_text

        run = SimpleNamespace(
            status="done",
            answer="It broke [S1].",
            error="",
            sources=[
                {
                    "label": "GitHub",
                    "url": "https://github.com/acme/app/pull/1",
                }
            ],
        )
        text = _slack_answer_text(run)
        self.assertIn("Sources:", text)
        self.assertIn("https://github.com/acme/app/pull/1", text)

    def test_no_links_means_no_sources_section(self):
        from types import SimpleNamespace

        from .tasks import _slack_answer_text

        text = _slack_answer_text(
            SimpleNamespace(status="done", answer="Done.", error="", sources=[])
        )
        self.assertEqual(text, "Done.")


class WebhookEndpointTests(TestCase):
    def setUp(self):
        cache.clear()
        org = Organization.objects.create(name="one", slug="one")
        user = User.objects.create_user("a@one.test", "pw", org, role="admin")
        self.api = APIClient()
        self.api.force_authenticate(user)

    def test_webhook_secret_is_shown_once_and_encrypted(self):
        reply = self.api.post("/api/webhook-endpoints/", {"source": "github"})
        self.assertEqual(reply.status_code, 201)
        secret = reply.data["secret"]
        self.assertNotIn(secret, WebhookEndpoint.objects.get().secret)
        self.assertNotIn(secret, str(self.api.get("/api/webhook-endpoints/").data))
        self.assertEqual(
            self.api.post("/api/webhook-endpoints/", {"source": "slack"}).status_code, 400
        )


class SlackCommandTests(TestCase):
    def setUp(self):
        self.org = Organization.objects.create(name="One", slug="slack-one")
        self.user = User.objects.create_user(
            email="eng@one.test", password="pw", org=self.org, role="engineer"
        )
        self.endpoint = WebhookEndpoint.objects.create(
            org=self.org, source="slack", secret=encrypt_credential(SECRET)
        )
        self.run = mock.Mock(pk="00000000-0000-0000-0000-000000000001")
        patcher = mock.patch(
            "integrations.views.runner.start_question", return_value=self.run
        )
        self.start = patcher.start()
        self.addCleanup(patcher.stop)
        patcher = mock.patch("integrations.views.post_slack_answer")
        self.reply = patcher.start()
        self.addCleanup(patcher.stop)
        patcher = mock.patch("integrations.views.llm.is_configured", return_value=True)
        patcher.start()
        self.addCleanup(patcher.stop)
        SlackUser.objects.create(
            org=self.org, slack_user_id="U123", user=self.user
        )

    def post_form(self, fields, secret=SECRET):
        from urllib.parse import urlencode

        body = urlencode(fields).encode()
        stamp = str(int(time.time()))
        signature = "v0=" + hmac.new(
            secret.encode(), f"v0:{stamp}:".encode() + body, hashlib.sha256
        ).hexdigest()
        return APIClient().post(
            f"/api/webhooks/in/{self.endpoint.id}/",
            body,
            content_type="application/x-www-form-urlencoded",
            HTTP_X_SLACK_REQUEST_TIMESTAMP=stamp,
            HTTP_X_SLACK_SIGNATURE=signature,
        )

    def test_linked_person_can_ask(self):
        reply = self.post_form(
            {
                "command": "/opsyn",
                "text": "why is checkout slow?",
                "user_id": "U123",
                "response_url": "https://hooks.slack.test/reply",
            }
        )
        self.assertEqual(reply.status_code, 200)
        self.start.assert_called_once()
        self.assertEqual(self.start.call_args.args[2], "slack")
        self.reply.delay.assert_called_once()

    def test_unlinked_person_is_refused(self):
        reply = self.post_form(
            {"command": "/opsyn", "text": "help", "user_id": "U999"}
        )
        # 4.4: Slack replaces any non-200 with its own error, so ours is a 200.
        self.assertEqual(reply.status_code, 200)
        self.assertIn("not linked", reply.data["text"])
        self.start.assert_not_called()

    def test_bad_signature_cannot_start_work(self):
        reply = self.post_form(
            {"command": "/opsyn", "text": "why?", "user_id": "U123"},
            secret="wrong",
        )
        self.assertEqual(reply.status_code, 401)
        self.start.assert_not_called()

    def test_slack_retry_does_not_start_twice(self):
        fields = {
            "command": "/opsyn",
            "text": "why?",
            "user_id": "U123",
            "retry_num": "1",
        }
        reply = self.post_form(fields)
        self.assertEqual(reply.status_code, 200)
        self.start.assert_not_called()

    def test_slack_retry_header_does_not_start_twice(self):
        from urllib.parse import urlencode

        body = urlencode(
            {"command": "/opsyn", "text": "why?", "user_id": "U123"}
        ).encode()
        stamp = str(int(time.time()))
        signature = "v0=" + hmac.new(
            SECRET.encode(), f"v0:{stamp}:".encode() + body, hashlib.sha256
        ).hexdigest()
        reply = APIClient().post(
            f"/api/webhooks/in/{self.endpoint.id}/",
            body,
            content_type="application/x-www-form-urlencoded",
            HTTP_X_SLACK_REQUEST_TIMESTAMP=stamp,
            HTTP_X_SLACK_SIGNATURE=signature,
            HTTP_X_SLACK_RETRY_NUM="1",
        )
        self.assertEqual(reply.status_code, 200)
        self.start.assert_not_called()

    def test_event_mention_posts_in_the_thread(self):
        payload = {
            "type": "event_callback",
            "event": {
                "type": "app_mention",
                "user": "U123",
                "text": "<@U0BOT> why is checkout slow?",
                "channel": "C1",
                "ts": "123.456",
            },
        }
        body = json.dumps(payload).encode()
        stamp = str(int(time.time()))
        signature = "v0=" + hmac.new(
            SECRET.encode(), f"v0:{stamp}:".encode() + body, hashlib.sha256
        ).hexdigest()
        with mock.patch("integrations.views.post_slack_channel_answer") as notify:
            reply = APIClient().post(
                f"/api/webhooks/in/{self.endpoint.id}/",
                body,
                content_type="application/json",
                HTTP_X_SLACK_REQUEST_TIMESTAMP=stamp,
                HTTP_X_SLACK_SIGNATURE=signature,
            )
        self.assertEqual(reply.status_code, 200)
        self.start.assert_called_once()
        notify.delay.assert_called_once()
        # 4.4: the answer goes only to the asker.
        self.assertEqual(notify.delay.call_args.args[3], "U123")

    def event(self, event, event_id=None):
        # The dedupe cache may outlive one test run, so ids must be new.
        event_id = event_id or f"Ev{uuid.uuid4()}"
        payload = {"type": "event_callback", "event_id": event_id, "event": event}
        body = json.dumps(payload).encode()
        stamp = str(int(time.time()))
        signature = "v0=" + hmac.new(
            SECRET.encode(), f"v0:{stamp}:".encode() + body, hashlib.sha256
        ).hexdigest()
        with mock.patch("integrations.views.post_slack_channel_answer"), \
                mock.patch("integrations.views.post_slack_message") as said:
            reply = APIClient().post(
                f"/api/webhooks/in/{self.endpoint.id}/", body,
                content_type="application/json",
                HTTP_X_SLACK_REQUEST_TIMESTAMP=stamp, HTTP_X_SLACK_SIGNATURE=signature,
            )
        self.assertEqual(reply.status_code, 200)
        return said

    def test_hi_gets_help_not_a_question(self):
        said = self.event({"type": "app_mention", "user": "U123", "text": "<@U0BOT> hi", "channel": "C1", "ts": "1.2"})
        self.start.assert_not_called()
        self.assertIn("Ask me what broke", said.delay.call_args.args[1])

    def test_only_mentions_and_direct_messages_start_work_once(self):
        self.event({"type": "message", "user": "U123", "text": "deploy broke", "channel": "C1", "channel_type": "channel", "ts": "1"})
        self.start.assert_not_called()
        dm = {"type": "message", "user": "U123", "text": "why slow?", "channel": "D1", "channel_type": "im", "ts": "2"}
        same = f"Ev{uuid.uuid4()}"
        self.event(dm, same)
        self.event(dm, same)  # Slack sent it twice.
        self.start.assert_called_once()


class SlackReplyTaskTests(TestCase):
    URL = "https://hooks.slack.com/commands/T1/1/abc"

    def setUp(self):
        self.org = Organization.objects.create(name="One", slug="slack-reply")
        self.user = User.objects.create_user(
            email="eng@reply.test", password="pw", org=self.org, role="engineer"
        )
        self.run = AgentRun.objects.create(
            org=self.org, user=self.user, trigger="question", input_text="q"
        )

    def test_waits_without_sleeping_while_the_run_works(self):
        from . import tasks

        with mock.patch.object(
            tasks.post_slack_answer, "retry", side_effect=RuntimeError("later")
        ) as retry, mock.patch.object(tasks, "_post_slack") as post:
            with self.assertRaisesMessage(RuntimeError, "later"):
                tasks.post_slack_answer.run(str(self.run.pk), self.URL)
        post.assert_not_called()
        # Covers the slowest allowed run, not a fixed two minutes.
        polls = retry.call_args.kwargs["max_retries"] * tasks.SLACK_POLL_SECONDS
        self.assertGreater(polls, 240)

    def test_posts_the_answer_when_done(self):
        from . import tasks

        AgentRun.objects.filter(pk=self.run.pk).update(status="done", answer="It is X.")
        with mock.patch.object(tasks, "_post_slack", return_value=True) as post:
            self.assertTrue(tasks.post_slack_answer.run(str(self.run.pk), self.URL))
        self.assertIn("It is X.", post.call_args.args[1])

    def test_permission_is_asked_for_then_the_answer_is_sent(self):
        # 3.7: before, Slack said "A change is waiting" and never answered.
        from agent.models import ToolRequest
        from gateway.models import McpServer, McpTool

        from . import tasks

        server = McpServer.objects.create(org=self.org, name="GitHub", url="https://x.test/mcp")
        tool = McpTool.objects.create(server=server, name="get_me", fingerprint="f")
        AgentRun.objects.filter(pk=self.run.pk).update(status="waiting_approval")
        ToolRequest.objects.create(
            org=self.org, run=self.run, user=self.user, tool=tool, fingerprint="f"
        )
        with mock.patch.object(tasks, "_post_slack", return_value=True) as post, \
                mock.patch.object(tasks.post_slack_answer, "apply_async") as later:
            tasks.post_slack_answer.run(str(self.run.pk), self.URL)
        text = post.call_args.args[1]
        self.assertIn("Allow it on the website", text)
        self.assertIn("GitHub: get_me", text)
        self.assertNotIn("A change is waiting", text)
        self.assertEqual(later.call_args.args[1], {"told": True})
        # Still waiting: no second message, just a slow re-check.
        with mock.patch.object(
            tasks.post_slack_answer, "retry", side_effect=RuntimeError("later")
        ), mock.patch.object(tasks, "_post_slack") as post:
            with self.assertRaisesMessage(RuntimeError, "later"):
                tasks.post_slack_answer.run(str(self.run.pk), self.URL, told=True)
        post.assert_not_called()
        AgentRun.objects.filter(pk=self.run.pk).update(status="done", answer="You are octocat.")
        ToolRequest.objects.update(status="done")
        with mock.patch.object(tasks, "_post_slack", return_value=True) as post:
            tasks.post_slack_answer.run(str(self.run.pk), self.URL, told=True)
        self.assertIn("You are octocat.", post.call_args.args[1])

    def test_refuses_a_reply_address_outside_slack(self):
        from . import tasks

        AgentRun.objects.filter(pk=self.run.pk).update(status="done", answer="x")
        with mock.patch.object(tasks, "_post_slack") as post:
            self.assertFalse(
                tasks.post_slack_answer.run(str(self.run.pk), "http://10.0.0.1/x")
            )
        post.assert_not_called()


class SlackUserAdminTests(TestCase):
    def setUp(self):
        self.org = Organization.objects.create(name="One", slug="slack-admin")
        self.admin = User.objects.create_user(
            email="admin@one.test", password="pw", org=self.org, role="admin"
        )
        self.other = User.objects.create_user(
            email="eng@one.test", password="pw", org=self.org, role="engineer"
        )

    def api(self):
        client = APIClient()
        client.force_authenticate(self.admin)
        return client

    def test_admin_links_a_person(self):
        reply = self.api().post(
            "/api/slack-users/",
            {"slack_user_id": "U1", "email": "eng@one.test"},
            format="json",
        )
        self.assertEqual(reply.status_code, 201)
        self.assertEqual(reply.data["email"], "eng@one.test")

    def test_unknown_email_is_refused(self):
        reply = self.api().post(
            "/api/slack-users/",
            {"slack_user_id": "U1", "email": "nobody@else.test"},
            format="json",
        )
        self.assertEqual(reply.status_code, 404)

    def test_engineer_cannot_manage_links(self):
        client = APIClient()
        client.force_authenticate(self.other)
        reply = client.post(
            "/api/slack-users/",
            {"slack_user_id": "U1", "email": "eng@one.test"},
            format="json",
        )
        self.assertEqual(reply.status_code, 403)
