import hashlib
from unittest import mock

from django.test import TestCase
from rest_framework.test import APIClient

from accounts.models import Organization, User
from agent.models import QueryLog
from runbooks import services
from runbooks.models import Runbook, RunbookVersion


class RunbookTestCase(TestCase):
    def setUp(self):
        self.org = Organization.objects.create(name="One", slug="one")
        self.other = Organization.objects.create(name="Two", slug="two")
        self.admin = User.objects.create_user(
            email="admin@one.test", password="pw", org=self.org, role="admin"
        )
        self.viewer = User.objects.create_user(
            email="viewer@one.test", password="pw", org=self.org, role="viewer"
        )
        self.outsider = User.objects.create_user(
            email="admin@two.test", password="pw", org=self.other, role="admin"
        )
        self.runbook = Runbook.objects.create(
            org=self.org,
            title="Checkout fix",
            content="Restart checkout.",
            status="published",
            similarity_hash=hashlib.sha256(b"Restart checkout.").hexdigest()[:64],
        )

    def api(self, user):
        client = APIClient()
        client.force_authenticate(user)
        return client


class VersionTests(RunbookTestCase):
    def test_edit_keeps_the_old_version(self):
        with mock.patch("runbooks.views._embed"):
            reply = self.api(self.admin).put(
                f"/api/runbooks/{self.runbook.pk}/",
                {"content": "Restart checkout twice.", "note": "better steps"},
                format="json",
            )
        self.assertEqual(reply.status_code, 200)
        self.runbook.refresh_from_db()
        self.assertEqual(self.runbook.version, 2)
        history = RunbookVersion.objects.get(runbook=self.runbook, version=1)
        self.assertEqual(history.content, "Restart checkout.")
        self.assertEqual(history.changed_by, self.admin)
        self.assertEqual(history.change_note, "better steps")

    def test_history_endpoint_returns_versions(self):
        with mock.patch("runbooks.views._embed"):
            self.api(self.admin).put(
                f"/api/runbooks/{self.runbook.pk}/",
                {"content": "Restart checkout twice."},
                format="json",
            )
        reply = self.api(self.admin).get(f"/api/runbooks/{self.runbook.pk}/versions/")
        self.assertEqual(reply.status_code, 200)
        self.assertEqual(reply.data[0]["version"], 1)
        self.assertIn("Restart checkout.", reply.data[0]["content"])

    def test_viewer_cannot_edit(self):
        with mock.patch("runbooks.views._embed"):
            reply = self.api(self.viewer).put(
                f"/api/runbooks/{self.runbook.pk}/",
                {"content": "changed"},
                format="json",
            )
        self.assertEqual(reply.status_code, 403)

    def test_other_company_cannot_read(self):
        reply = self.api(self.outsider).get(f"/api/runbooks/{self.runbook.pk}/")
        self.assertEqual(reply.status_code, 404)

    def test_search_returns_a_title_a_person_can_click(self):
        found = {
            "results": [
                {
                    "id": "chunk-1",
                    "runbook_id": str(self.runbook.id),
                    "content": "Restart checkout.",
                    "similarity": 0.8,
                    "rrf": 0.03,
                }
            ],
            "confidence": 0.8,
            "gap_detected": False,
            "keyword_candidates": 1,
            "vector_candidates": 1,
        }
        with mock.patch("runbooks.views.hybrid_search", return_value=found):
            reply = self.api(self.viewer).post(
                "/api/runbooks/search/", {"query": "checkout"}, format="json"
            )
        self.assertEqual(reply.status_code, 200)
        self.assertEqual(reply.data["results"][0]["title"], "Checkout fix")


class LearnTests(RunbookTestCase):
    def test_publish_adds_a_reviewer_and_indexes_the_text(self):
        draft = Runbook.objects.create(
            org=self.org, title="Review me", content="Try this.", status="draft"
        )
        with mock.patch("runbooks.views._embed") as embed:
            reply = self.api(self.admin).post(f"/api/runbooks/{draft.pk}/publish/")
        self.assertEqual(reply.status_code, 200)
        draft.refresh_from_db()
        self.assertEqual(draft.status, "published")
        self.assertEqual(draft.reviewed_by, self.admin)
        embed.assert_called_once()

    def test_success_score_is_smoothed(self):
        self.runbook.record_outcome(True)
        self.runbook.record_outcome(False)
        self.assertEqual(self.runbook.success_count, 1)
        self.assertEqual(self.runbook.failure_count, 1)
        self.assertEqual(self.runbook.success_score, 0.5)
        self.runbook.record_outcome(True)
        self.assertGreater(self.runbook.success_score, 0.5)

    def test_verified_fix_becomes_a_draft_for_review(self):
        from agent.models import AgentRun
        from approvals.models import AgentAction

        log = QueryLog.objects.create(
            user=self.admin, org=self.org, query_text="checkout is down"
        )
        run = AgentRun.objects.create(
            org=self.org,
            user=self.admin,
            trigger="question",
            query_log=log,
            input_text="checkout is down",
            answer="Restart the deployment and watch readiness.",
        )
        action = AgentAction.objects.create(
            org=self.org,
            run=run,
            query_log=log,
            position=0,
            action_type="mcp_tool",
            risk_level="high",
            approved_by=self.admin,
            payload={"tool": "restart_deployment", "arguments": {"service": "checkout"}},
            execution_result={"ok": True},
            verification={"status": "passed"},
        )
        draft = services.create_draft_from_action(action)
        self.assertIsNotNone(draft)
        self.assertEqual(draft.status, "draft")
        self.assertEqual(draft.created_by, self.admin)
        self.assertEqual(action.runbook_id, draft.id)

    def test_services_update_runbook_snapshots_once(self):
        services.update_runbook(
            self.runbook, content="Restart checkout twice.", user=self.admin
        )
        services.update_runbook(
            self.runbook, content="Restart checkout three times.", user=self.admin
        )
        self.runbook.refresh_from_db()
        self.assertEqual(self.runbook.version, 3)
        self.assertEqual(
            RunbookVersion.objects.filter(runbook=self.runbook).count(), 2
        )


class DraftTests(RunbookTestCase):
    def fix(self, verification):
        from agent.models import AgentRun
        from approvals.models import AgentAction

        log = QueryLog.objects.create(user=self.admin, org=self.org, query_text="down")
        run = AgentRun.objects.create(
            org=self.org, user=self.admin, trigger="question", query_log=log,
            input_text="down", answer="Restart it.",
        )
        return AgentAction.objects.create(
            org=self.org, run=run, query_log=log, position=0, action_type="mcp_tool",
            risk_level="high", approved_by=self.admin,
            payload={"tool": "restart", "arguments": {}}, verification=verification,
        )

    def test_only_a_passed_check_makes_a_fix_runbook(self):
        # 2.6: a change with no check, or a skipped one, proves nothing.
        for verification in ({}, {"status": "unavailable"}, {"status": "skipped"}):
            action = self.fix(verification)
            self.assertIsNone(services.link_verified_fix(action, True))
            self.assertIsNone(action.runbook_id)
        action = self.fix({"status": "passed"})
        self.assertEqual(services.link_verified_fix(action, True).status, "draft")

    def test_drafts_are_private_to_their_author_and_admins(self):
        engineer = User.objects.create_user(
            email="eng@one.test", password="pw", org=self.org, role="engineer"
        )
        draft = Runbook.objects.create(
            org=self.org, title="Mine", content="x", status="draft", created_by=engineer
        )
        others = Runbook.objects.create(
            org=self.org, title="Not mine", content="y", status="draft", created_by=self.admin
        )
        listed = [r["id"] for r in self.api(engineer).get("/api/runbooks/").data]
        self.assertIn(str(draft.pk), listed)
        self.assertNotIn(str(others.pk), listed)
        self.assertIn(str(self.runbook.pk), listed)
        self.assertEqual(self.api(self.viewer).get(f"/api/runbooks/{draft.pk}/").status_code, 404)
        self.assertEqual(
            self.api(self.viewer).get(f"/api/runbooks/{draft.pk}/versions/").status_code, 404
        )
        self.assertEqual(self.api(engineer).get(f"/api/runbooks/{others.pk}/").status_code, 404)
        self.assertEqual(self.api(self.admin).get(f"/api/runbooks/{draft.pk}/").status_code, 200)
        self.assertEqual(self.api(engineer).get(f"/api/runbooks/{draft.pk}/").status_code, 200)


class RegenerateTests(RunbookTestCase):
    def generate(self, log, duplicate=None):
        from runbooks import tasks

        with mock.patch.object(tasks, "generate_runbook_content", return_value="New text."), \
                mock.patch.object(tasks, "find_duplicate", return_value=duplicate), \
                mock.patch.object(tasks, "build_runbook_prompt_from_query", return_value="p"), \
                mock.patch("knowledge.tasks.chunk_and_embed.delay"):
            tasks.generate_runbook(str(log.pk))

    def test_published_runbook_is_never_overwritten(self):
        # 2.7: before, a near-duplicate rewrote reviewed text with no review.
        log = QueryLog.objects.create(user=self.admin, org=self.org, query_text="checkout")
        self.generate(log, duplicate=self.runbook)
        self.runbook.refresh_from_db()
        self.assertEqual((self.runbook.content, self.runbook.version), ("Restart checkout.", 1))
        proposal = Runbook.objects.get(parent=self.runbook)
        self.assertEqual((proposal.status, proposal.content), ("draft", "New text."))
        # Running again revises the same proposal, not the published runbook.
        self.generate(log, duplicate=self.runbook)
        self.assertEqual(Runbook.objects.filter(parent=self.runbook).count(), 1)
        self.runbook.refresh_from_db()
        self.assertEqual(self.runbook.content, "Restart checkout.")

    def test_publishing_a_proposal_makes_the_next_version(self):
        log = QueryLog.objects.create(user=self.admin, org=self.org, query_text="checkout")
        self.generate(log, duplicate=self.runbook)
        proposal = Runbook.objects.get(parent=self.runbook)
        with mock.patch("runbooks.views._embed"):
            reply = self.api(self.admin).post(f"/api/runbooks/{proposal.pk}/publish/")
        self.assertEqual(reply.status_code, 200)
        self.assertEqual(reply.data["id"], str(self.runbook.pk))
        self.runbook.refresh_from_db()
        proposal.refresh_from_db()
        self.assertEqual((self.runbook.content, self.runbook.version), ("New text.", 2))
        self.assertEqual(self.runbook.reviewed_by, self.admin)
        self.assertTrue(proposal.is_archived)
        self.assertTrue(
            RunbookVersion.objects.filter(runbook=self.runbook, content="Restart checkout.").exists()
        )
