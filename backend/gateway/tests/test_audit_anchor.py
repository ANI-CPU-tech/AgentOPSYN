import json
import os
import tempfile

from django.test import TestCase, override_settings

from accounts.models import Organization, User
from gateway import audit, audit_anchor
from gateway.models import AuditEntry


@override_settings(AUDIT_ANCHOR_KEY="anchor-test-key")
class AnchorTests(TestCase):
    def setUp(self):
        self.directory = tempfile.mkdtemp(prefix="opsyn-anchor-")
        self.override = override_settings(AUDIT_ANCHOR_DIR=self.directory)
        self.override.enable()
        self.addCleanup(self.override.disable)
        self.org = Organization.objects.create(name="One", slug="one")
        self.user = User.objects.create_user(
            email="one@one.test", password="pw", org=self.org
        )

    def record(self):
        with self.captureOnCommitCallbacks(execute=True):
            return audit.record("tool_called", self.user, detail={"ok": True})

    def path(self):
        return os.path.join(self.directory, f"{self.org.id}.jsonl")

    def test_each_entry_adds_a_keyed_line(self):
        first = self.record()
        second = self.record()
        with open(self.path()) as handle:
            lines = [json.loads(line) for line in handle]
        self.assertEqual([line["sequence"] for line in lines], [1, 2])
        self.assertEqual(lines[-1]["hash"], second.hash)
        ok, detail, count = audit_anchor.verify(
            self.org.id, second.hash, AuditEntry.objects.count()
        )
        self.assertTrue(ok, detail)
        self.assertEqual(count, 2)
        self.assertNotEqual(first.hash, second.hash)

    def test_a_changed_anchor_line_is_detected(self):
        entry = self.record()
        with open(self.path()) as handle:
            lines = [json.loads(line) for line in handle]
        lines[0]["hash"] = "0" * 64
        with open(self.path(), "w") as handle:
            handle.write(json.dumps(lines[0]) + "\n")
        ok, detail, _ = audit_anchor.verify(self.org.id, entry.hash, 1)
        self.assertFalse(ok)
        self.assertIn("signature", detail)

    def test_out_of_order_lines_are_sorted_for_the_check(self):
        self.record()
        second = self.record()
        with open(self.path()) as handle:
            lines = handle.readlines()
        with open(self.path(), "w") as handle:
            handle.writelines(reversed(lines))
        ok, detail, count = audit_anchor.verify(self.org.id, second.hash, 2)
        self.assertTrue(ok, detail)
        self.assertEqual(count, 2)

    def test_a_rewritten_database_is_detected(self):
        entry = self.record()
        ok, detail, _ = audit_anchor.verify(self.org.id, "f" * 64, 1)
        self.assertFalse(ok)
        self.assertIn("does not match", detail)
        self.assertNotEqual(entry.hash, "f" * 64)

    def test_a_missing_anchor_file_is_detected(self):
        entry = self.record()
        os.remove(self.path())
        ok, detail, _ = audit_anchor.verify(self.org.id, entry.hash, 1)
        self.assertFalse(ok)
        self.assertIn("No anchor", detail)
