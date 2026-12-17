import json
import uuid
from datetime import timedelta
from unittest import mock

from django.test import TestCase, override_settings
from django.utils import timezone
from rest_framework.test import APIClient, force_authenticate

from accounts.models import Organization, User
from gateway import service
from gateway.client import ToolInfo, ToolResult
from gateway.errors import PolicyUnavailable
from gateway.models import McpServer, McpTool

from . import executor
from .models import AgentAction


class FakeGateway:
    """A small MCP server that answers the checks these tests need."""

    def __init__(self, tool):
        self.tool = tool
        self.calls = []
        self.state = {"replicas": 3, "available_replicas": 3, "ready": True, "revision": 1}
        self.error = None
        self.apply_scale = True
        self.rollout = []  # States read one after another, before self.state.

    def info(self, tool=None):
        tool = tool or self.tool
        return ToolInfo(
            name=tool.name,
            title=tool.title,
            description=tool.description,
            input_schema=tool.input_schema,
            output_schema=None,
            annotations=tool.annotations,
        )

    def call(self, url, token, name, arguments, check_tool, label="The server", tools=None):
        self.calls.append((name, arguments))
        live = McpTool.objects.get(server=self.tool.server, name=name)
        check_tool(self.info(live))
        if self.error:
            raise self.error
        if name == "get_deployment_status":
            state = self.rollout.pop(0) if self.rollout else self.state
            return ToolResult(
                is_error=False,
                content=[{"type": "text", "text": json.dumps(state)}],
            )
        if name == "scale_deployment" and self.apply_scale:
            self.state = {**self.state, "replicas": arguments["replicas"]}
        return ToolResult(
            is_error=False,
            content=[{"type": "text", "text": json.dumps({"ok": True})}],
        )


class ActionTestCase(TestCase):
    def setUp(self):
        self.org = Organization.objects.create(name="One", slug="one")
        self.other = Organization.objects.create(name="Two", slug="two")
        self.admin = User.objects.create_user(
            email="admin@one.test", password="pw", org=self.org, role="admin"
        )
        self.engineer = User.objects.create_user(
            email="eng@one.test", password="pw", org=self.org, role="engineer"
        )
        self.outsider = User.objects.create_user(
            email="out@two.test", password="pw", org=self.other, role="admin"
        )
        self.server = McpServer.objects.create(
            org=self.org,
            name="Operations",
            url="https://ops.example.test/mcp",
            auth_type="none",
        )
        self.tool = self.make_tool("scale_deployment", risk_tier=2)
        self.check_tool = self.make_tool("get_deployment_status", risk_tier=0)
        self.fake = FakeGateway(self.tool)

        self.policy = mock.patch(
            "gateway.service.policy.decide", side_effect=self.decide
        )
        self.policy.start()
        self.addCleanup(self.policy.stop)
        self.client_call = mock.patch(
            "gateway.service.client.call_tool", side_effect=self.fake.call
        )
        self.client_call.start()
        self.addCleanup(self.client_call.stop)

    def decide(self, data):
        if data["tool"]["risk_tier"] == 0 and not data["tool"]["destructive_hint"]:
            return "allow", "read only"
        if data.get("approved"):
            return "allow", "approved"
        return "needs_approval", "approval"

    def make_tool(self, name, risk_tier):
        info = ToolInfo(
            name=name,
            title=name.replace("_", " ").title(),
            description=f"{name} for tests",
            input_schema={
                "type": "object",
                "properties": {
                    "service": {"type": "string"},
                    "namespace": {"type": "string"},
                    "replicas": {"type": "integer"},
                },
                "required": ["service"],
            },
            output_schema=None,
            annotations={},
        )
        return McpTool.objects.create(
            server=self.server,
            name=name,
            title=info.title,
            description=info.description,
            input_schema=info.input_schema,
            annotations={},
            fingerprint=service.fingerprint(info),
            status="reviewed",
            allowed=True,
            risk_tier=risk_tier,
        )

    def make_action(self, arguments=None, tool=None, **extra):
        tool = tool or self.tool
        payload = {
            "tool_id": str(tool.pk),
            "tool": tool.name,
            "server": tool.server.name,
            "risk_tier": tool.risk_tier,
            "fingerprint": tool.fingerprint,
            "arguments": arguments or {"service": "api"},
        }
        return AgentAction.objects.create(
            org=self.org,
            action_type="mcp_tool",
            risk_level="high",
            payload=payload,
            impact_summary="test",
            **extra,
        )

    def api(self, user):
        client = APIClient()
        client.force_authenticate(user)
        return client


class ApproveTests(ActionTestCase):
    def test_approve_binds_exact_payload_and_executes(self):
        action = self.make_action()
        patcher = mock.patch("approvals.executor.run_action.delay")
        run_action = patcher.start()
        self.addCleanup(patcher.stop)
        reply = self.api(self.admin).post(f"/api/actions/{action.pk}/approve/")
        self.assertEqual(reply.status_code, 202)
        action.refresh_from_db()
        self.assertEqual(action.status, "approved")
        self.assertEqual(action.approved_payload, action.payload)
        self.assertIsNotNone(action.execution_key)
        run_action.assert_called_once_with(str(action.pk))

    def test_two_people_cannot_both_approve(self):
        action = self.make_action()
        with mock.patch("approvals.executor.run_action.delay"):
            first = self.api(self.admin).post(f"/api/actions/{action.pk}/approve/")
            second = self.api(self.engineer).post(f"/api/actions/{action.pk}/approve/")
        self.assertEqual(first.status_code, 202)
        self.assertEqual(second.status_code, 409)

    def test_only_one_executor_can_claim_an_action(self):
        action = self.make_action()
        action.status = "approved"
        action.approved_by = self.admin
        action.approved_payload = action.payload
        action.execution_key = uuid.uuid4()
        action.save()
        self.assertTrue(executor._begin(action))
        self.assertFalse(executor._begin(action))

    def test_edit_after_approval_is_refused(self):
        action = self.make_action()
        with mock.patch("approvals.executor.run_action.delay"):
            self.assertEqual(
                self.api(self.admin).post(f"/api/actions/{action.pk}/approve/").status_code,
                202,
            )
        reply = self.api(self.admin).put(
            f"/api/actions/{action.pk}/",
            {"arguments": {"service": "other"}},
            format="json",
        )
        self.assertEqual(reply.status_code, 409)

    def test_edit_rechecks_the_schema_and_cannot_lower_risk(self):
        action = self.make_action()
        reply = self.api(self.admin).put(
            f"/api/actions/{action.pk}/",
            {"arguments": {"service": "api", "replicas": "many", "risk_tier": 0}},
            format="json",
        )
        self.assertEqual(reply.status_code, 400)
        reply = self.api(self.admin).put(
            f"/api/actions/{action.pk}/",
            {"arguments": {"service": "api", "replicas": 4}},
            format="json",
        )
        self.assertEqual(reply.status_code, 200)
        action.refresh_from_db()
        self.assertEqual(action.payload["risk_tier"], 2)
        self.assertEqual(action.risk_level, "high")

    def test_changed_tool_cannot_be_approved(self):
        action = self.make_action()
        McpTool.objects.filter(pk=self.tool.pk).update(fingerprint="new-version")
        reply = self.api(self.admin).post(f"/api/actions/{action.pk}/approve/")
        self.assertEqual(reply.status_code, 409)
        action.refresh_from_db()
        self.assertEqual(action.status, "pending")

    def test_denied_policy_cannot_be_approved(self):
        action = self.make_action()
        with mock.patch.object(
            service, "decide", return_value=("deny", "This tool is turned off.")
        ):
            reply = self.api(self.admin).post(f"/api/actions/{action.pk}/approve/")
        self.assertEqual(reply.status_code, 409)

    def test_other_company_cannot_approve(self):
        action = self.make_action()
        reply = self.api(self.outsider).post(f"/api/actions/{action.pk}/approve/")
        self.assertEqual(reply.status_code, 404)


class ExecuteTests(ActionTestCase):
    def approved(self, arguments=None):
        action = self.make_action(arguments)
        action.status = "approved"
        action.approved_by = self.admin
        action.approved_payload = action.payload
        action.execution_key = uuid.uuid4()
        action.save()
        return action

    def test_success_records_result_verification_and_undo(self):
        action = self.approved({"service": "api", "replicas": 5})
        result = executor.execute_action(action)
        self.assertTrue(result["success"], result)
        action.refresh_from_db()
        self.assertEqual(action.status, "executed")
        self.assertEqual(action.verification["status"], "passed")
        self.assertEqual(action.undo_status, "available")
        self.assertEqual(action.undo_payload["arguments"]["replicas"], 3)

    def test_same_action_cannot_run_twice(self):
        action = self.approved({"service": "api", "replicas": 5})
        self.assertTrue(executor.execute_action(action)["success"])
        calls = len(self.fake.calls)
        second = executor.execute_action(action)
        self.assertFalse(second["success"])
        self.assertTrue(second.get("duplicate"))
        self.assertEqual(len(self.fake.calls), calls)

    def test_changed_payload_after_approval_does_not_run(self):
        action = self.approved({"service": "api", "replicas": 5})
        action.payload["arguments"]["replicas"] = 9
        action.save(update_fields=["payload"])
        result = executor.execute_action(action)
        self.assertFalse(result["success"])
        self.assertIn("changed", result["error"])
        self.assertFalse(any(name == "scale_deployment" for name, _ in self.fake.calls))

    def test_failed_check_is_retried_then_failed_and_paged(self):
        action = self.approved({"service": "api", "replicas": 5})
        self.fake.apply_scale = False
        with mock.patch.object(executor, "page_on_call") as page:
            with self.settings(ACTION_RETRY_DELAYS=[], ACTION_MAX_TRIES=1):
                executor.run_action(str(action.pk))
        action.refresh_from_db()
        self.assertEqual(action.status, "failed")
        page.assert_called_once()

    def run_checks(self, later, limit=20):
        """Run the scheduled re-checks one by one, as the queue would."""
        count = 0
        while later.called and count < limit:
            args = later.call_args.args[0]
            later.reset_mock()
            executor.check_action(*args)
            count += 1
        return count

    def test_check_waits_for_the_rollout_to_finish(self):
        # 2.9: the wait is a scheduled re-check, not a sleeping worker thread.
        action = self.approved({"service": "api", "replicas": 5})
        rolling = {"replicas": 5, "ready": True, "rolled_out": False}
        # The first read is the state before the change, for undo.
        self.fake.rollout = [dict(self.fake.state), rolling, rolling]
        self.fake.state = {"replicas": 5, "ready": True, "rolled_out": True}
        with mock.patch.object(executor.time, "sleep") as sleep, mock.patch.object(
            executor.check_action, "apply_async"
        ) as later:
            result = executor.execute_action(action)
            self.assertTrue(result["waiting"], result)
            action.refresh_from_db()
            self.assertEqual(
                (action.status, action.verification["status"]), ("executing", "waiting")
            )
            self.assertEqual(self.run_checks(later), 2)
        sleep.assert_not_called()
        action.refresh_from_db()
        self.assertEqual(action.status, "executed")
        self.assertTrue(action.verification["detail"]["rolled_out"])

    def test_rollout_that_never_finishes_fails_without_running_again(self):
        action = self.approved({"service": "api", "replicas": 5})
        self.fake.state = {"replicas": 5, "ready": True, "rolled_out": False}
        clock = iter(range(0, 100_000, 100))
        with mock.patch.object(
            executor.time, "time", side_effect=lambda: next(clock)
        ), mock.patch.object(executor.check_action, "apply_async") as later, \
                mock.patch.object(executor, "page_on_call") as page, self.settings(
            ACTION_RETRY_DELAYS=[], ACTION_MAX_TRIES=3
        ):
            executor.run_action(str(action.pk))
            self.run_checks(later)
        action.refresh_from_db()
        self.assertEqual(action.status, "failed")
        self.assertIsNotNone(action.executed_at)
        page.assert_called_once()
        changes = [name for name, _ in self.fake.calls if name == "scale_deployment"]
        self.assertEqual(changes, ["scale_deployment"])

    def test_lost_check_message_is_scheduled_again(self):
        action = self.approved({"service": "api", "replicas": 5})
        self.fake.state = {"replicas": 5, "ready": True, "rolled_out": False}
        with mock.patch.object(executor.check_action, "apply_async"):
            executor.execute_action(action)
        AgentAction.objects.filter(pk=action.pk).update(
            updated_at=timezone.now() - timedelta(minutes=10)
        )
        with mock.patch.object(executor.check_action, "delay") as again:
            executor.recover_stuck_actions()
        again.assert_called_once_with(str(action.pk))

    def test_failed_rollout_stops_waiting(self):
        action = self.approved({"service": "api", "replicas": 5})
        self.fake.state = {"replicas": 5, "rolled_out": False, "rollout_failed": True}
        with mock.patch.object(executor.check_action, "apply_async") as later:
            result = executor.execute_action(action)
        self.assertFalse(result["success"])
        self.assertFalse(result["retry"])
        later.assert_not_called()

    def test_rollback_without_a_revision_is_not_retried(self):
        rollback = self.make_tool("rollback_deployment", risk_tier=3)
        loose = self.make_action({"service": "api"}, tool=rollback)
        pinned = self.make_action({"service": "api", "revision": 3}, tool=rollback)
        self.assertFalse(executor._retry_safe(loose))
        self.assertTrue(executor._retry_safe(pinned))

    def test_undo_runs_once_and_marks_success(self):
        action = self.approved({"service": "api", "replicas": 5})
        self.assertTrue(executor.execute_action(action)["success"])
        action.refresh_from_db()
        undo = executor.undo_action(action)
        self.assertTrue(undo["success"], undo)
        action.refresh_from_db()
        self.assertEqual((action.status, action.undo_status), ("undone", "succeeded"))
        self.assertEqual(self.fake.state["replicas"], 3)
        self.assertFalse(executor.undo_action(action)["success"])

    def test_undo_failure_is_recorded_and_paged(self):
        action = self.approved({"service": "api", "replicas": 5})
        self.assertTrue(executor.execute_action(action)["success"])
        action.refresh_from_db()
        with mock.patch.object(
            service, "call_tool", side_effect=PolicyUnavailable("down")
        ):
            with mock.patch.object(executor, "page_on_call") as page:
                result = executor.undo_action(action)
        self.assertFalse(result["success"])
        action.refresh_from_db()
        self.assertEqual((action.status, action.undo_status), ("undo_failed", "failed"))
        page.assert_called_once()


class PagingTests(ActionTestCase):
    def test_page_uses_the_configured_webhook_without_secrets(self):
        action = self.make_action()
        with self.settings(PAGING_WEBHOOK_URL="https://page.example.test/hook"):
            with mock.patch("approvals.executor.requests.post") as post:
                post.return_value.raise_for_status.return_value = None
                result = executor.page_on_call(action, "the action failed")
        self.assertTrue(result["sent"])
        body = post.call_args.kwargs["json"]
        self.assertEqual(body["action_id"], str(action.pk))
        self.assertNotIn("token", str(body).lower())
        action.refresh_from_db()
        self.assertIsNotNone(action.paged_at)

    def test_missing_paging_is_recorded_not_hidden(self):
        action = self.make_action()
        with self.settings(PAGING_WEBHOOK_URL="", PAGING_SLACK_WEBHOOK_URL=""):
            result = executor.page_on_call(action, "failed")
        self.assertFalse(result["sent"])
        action.refresh_from_db()
        self.assertEqual(
            action.page_result["reason"], "Nobody was paged: no paging webhook is set."
        )
        # 2.4: nobody was paged, so the screen must not say so.
        self.assertIsNone(action.paged_at)


class RejectTests(ActionTestCase):
    def test_reject_records_reason_and_resumes_run(self):
        from agent.models import AgentRun

        run = AgentRun.objects.create(
            org=self.org, trigger="question", input_text="why"
        )
        action = self.make_action(run=run, position=0)
        with mock.patch("agent.runner.enqueue") as enqueue:
            reply = self.api(self.engineer).post(
                f"/api/actions/{action.pk}/reject/", {"reason": "not now"}, format="json"
            )
        self.assertEqual(reply.status_code, 200)
        action.refresh_from_db()
        self.assertEqual((action.status, action.rejection_reason), ("rejected", "not now"))
        enqueue.assert_called_once_with(run.pk)


class HonestResultTests(ActionTestCase):
    """2.1 and 2.2: an unknown result is checked, never sent again; a change
    that ran can be undone even when its check failed."""

    def approve(self, action):
        reply = self.api(self.admin).post(f"/api/actions/{action.pk}/approve/")
        self.assertEqual(reply.status_code, 202, reply.data)

    def run_it(self, action):
        with mock.patch.object(executor.time, "sleep"), override_settings(
            ACTION_VERIFY_SECONDS=0
        ):
            executor.run_action(str(action.pk))
        action.refresh_from_db()
        return action

    def test_a_lost_reply_is_never_sent_again(self):
        from gateway.errors import ServerUnavailable

        action = self.make_action({"service": "api", "replicas": 5})
        with mock.patch("approvals.executor.run_action.delay"):
            self.approve(action)
        original = self.fake.call

        def slow(url, token, name, arguments, check_tool, label="The server", tools=None):
            result = original(url, token, name, arguments, check_tool)
            if name == "scale_deployment":
                raise ServerUnavailable("The server took too long.", code="result_unknown")
            return result

        self.fake.apply_scale = False  # The change did not take effect.
        with mock.patch("gateway.service.client.call_tool", side_effect=slow):
            action = self.run_it(action)
        sent = [c for c in self.fake.calls if c[0] == "scale_deployment"]
        self.assertEqual(len(sent), 1)
        self.assertEqual(action.status, "failed")
        self.assertIn("did not send it again", action.execution_result["error"])

    def test_a_lost_reply_counts_when_the_check_shows_it(self):
        from gateway.errors import ServerUnavailable

        action = self.make_action({"service": "api", "replicas": 5})
        with mock.patch("approvals.executor.run_action.delay"):
            self.approve(action)
        original = self.fake.call

        def slow(url, token, name, arguments, check_tool, label="The server", tools=None):
            result = original(url, token, name, arguments, check_tool)
            if name == "scale_deployment":
                raise ServerUnavailable("Too long.", code="result_unknown")
            return result

        with mock.patch("gateway.service.client.call_tool", side_effect=slow):
            action = self.run_it(action)
        self.assertEqual(len([c for c in self.fake.calls if c[0] == "scale_deployment"]), 1)
        self.assertEqual(action.status, "executed")

    def test_undo_is_offered_when_the_check_failed(self):
        action = self.make_action({"service": "api", "replicas": 5})
        with mock.patch("approvals.executor.run_action.delay"):
            self.approve(action)
        self.fake.apply_scale = False  # The check will fail.
        action = self.run_it(action)
        self.assertEqual(action.status, "failed")
        self.assertIsNotNone(action.executed_at)
        self.assertEqual(len([c for c in self.fake.calls if c[0] == "scale_deployment"]), 1)
        self.assertEqual(action.undo_status, "available")
        with mock.patch("approvals.executor.run_undo.delay") as undo:
            reply = self.api(self.admin).post(f"/api/actions/{action.pk}/undo/")
        self.assertEqual(reply.status_code, 202, reply.data)
        undo.assert_called_once()

    def test_a_lost_approval_message_is_queued_again(self):
        from datetime import timedelta

        from django.utils import timezone

        action = self.make_action()
        with mock.patch("approvals.executor.run_action.delay", side_effect=OSError):
            reply = self.api(self.admin).post(f"/api/actions/{action.pk}/approve/")
        self.assertIn("could not be queued", reply.data["detail"])
        AgentAction.objects.filter(pk=action.pk).update(
            approved_at=timezone.now() - timedelta(minutes=5)
        )
        with mock.patch("approvals.executor.run_action.delay") as again:
            executor.recover_stuck_actions()
        again.assert_called_once_with(str(action.pk))
