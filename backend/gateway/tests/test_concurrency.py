"""Real simultaneous requests. These need committed data, so they run separately."""

from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from unittest import mock

from django.db import connection
from django.test import TransactionTestCase
from django.utils import timezone

from accounts.models import Organization, User
from gateway import audit, oauth
from gateway.models import AuditEntry, McpConnection, McpOAuthClient, McpServer
from integrations.crypto import decrypt_credential, encrypt_credential


def run_together(work, times):
    def task(_):
        try:
            return work()
        finally:
            connection.close()

    with ThreadPoolExecutor(times) as pool:
        return list(pool.map(task, range(times)))


class ConcurrencyTests(TransactionTestCase):
    TABLES = ("gateway_auditentry", "approvals_auditlog")

    def _fixture_teardown(self):
        # Test cleanup empties tables, which the audit rules refuse.
        with connection.cursor() as cursor:
            for table in self.TABLES:
                cursor.execute(f"ALTER TABLE {table} DISABLE TRIGGER USER")
        super()._fixture_teardown()
        with connection.cursor() as cursor:
            for table in self.TABLES:
                cursor.execute(f"ALTER TABLE {table} ENABLE TRIGGER USER")

    def setUp(self):
        org = Organization.objects.create(name="One", slug="one")
        self.user = User.objects.create_user("a@one.test", "pw", org, role="admin")

    def test_audit_chain_stays_in_order(self):
        run_together(lambda: audit.record("x", self.user), 12)
        self.assertEqual(audit.verify_chain(self.user.org_id), (True, 12, None))
        self.assertEqual(AuditEntry.objects.count(), 12)

    def test_refresh_token_is_used_once(self):
        server = McpServer.objects.create(
            org=self.user.org, name="S", url="https://s.test/", auth_type="oauth"
        )
        client = McpOAuthClient.objects.create(
            server=server,
            issuer="https://s.test",
            redirect_uri="x",
            source="dcr",
            client_id="c",
            token_auth_method="none",
        )
        McpConnection.objects.create(
            server=server,
            user=self.user,
            client=client,
            status="connected",
            issuer="https://s.test",
            token_endpoint="https://s.test/token",
            resource="https://s.test/",
            access_token=encrypt_credential("old"),
            refresh_token=encrypt_credential("r1"),
            expires_at=timezone.now() - timedelta(seconds=1),
        )
        used = []

        def fake(url, client, form):
            used.append(form["refresh_token"])
            return {"access_token": "new", "refresh_token": "r2", "expires_in": 3600}

        with mock.patch.object(oauth, "_token_request", side_effect=fake):
            tokens = run_together(
                lambda: oauth.get_access_token(self.user, server), 6
            )
        self.assertEqual(tokens, ["new"] * 6)
        self.assertEqual(used, ["r1"])
        saved = McpConnection.objects.get()
        self.assertEqual(decrypt_credential(saved.refresh_token), "r2")
