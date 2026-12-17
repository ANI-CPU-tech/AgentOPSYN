from unittest import mock

from django.test import TestCase, override_settings
from rest_framework.test import APIClient


class HealthTests(TestCase):
    def setUp(self):
        self.api = APIClient()

    def test_health_needs_no_login(self):
        reply = self.api.get("/api/health/")
        self.assertEqual(reply.status_code, 200)
        self.assertEqual(reply.json(), {"status": "ok"})

    def test_ready_checks_the_database_and_cache(self):
        with mock.patch("backend.views.requests.get"):
            reply = self.api.get("/api/ready/")
        self.assertEqual(reply.status_code, 200)
        self.assertEqual(reply.json()["status"], "ready")
        self.assertEqual(set(reply.json()["workers"]), {"agent", "celery"})

    def test_ready_needs_the_policy_service(self):
        # 6.4
        with mock.patch("backend.views.requests.get", side_effect=OSError("refused")):
            reply = self.api.get("/api/ready/")
        self.assertEqual(reply.status_code, 503)
        self.assertEqual(reply.json()["unavailable"], ["policy"])

    def test_ready_says_unavailable_when_the_cache_is_down(self):
        with mock.patch("backend.views.cache.set", side_effect=RuntimeError("down")), \
                mock.patch("backend.views.requests.get"):
            reply = self.api.get("/api/ready/")
        self.assertEqual(reply.status_code, 503)
        self.assertEqual(reply.json()["unavailable"], ["cache"])
        self.assertNotIn("down", reply.content.decode())


class ProductionHealthTests(TestCase):
    @override_settings(DEBUG=False, ALLOWED_HOSTS=["runwise.example.com"], SECURE_SSL_REDIRECT=True)
    def test_container_health_check_works_in_production_settings(self):
        # 6.1: before, 400 for the host, then a redirect to https.
        reply = self.client.get("/api/health/", HTTP_HOST="127.0.0.1:8000")
        self.assertEqual(reply.status_code, 200)
        other = self.client.get("/api/auth/me/", HTTP_HOST="127.0.0.1:8000")
        self.assertEqual(other.status_code, 400)
