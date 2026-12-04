from unittest import mock

from django.test import TestCase
from rest_framework.test import APIClient


class HealthTests(TestCase):
    def setUp(self):
        self.api = APIClient()

    def test_health_needs_no_login(self):
        reply = self.api.get("/api/health/")
        self.assertEqual(reply.status_code, 200)
        self.assertEqual(reply.json(), {"status": "ok"})

    def test_ready_checks_the_database_and_cache(self):
        reply = self.api.get("/api/ready/")
        self.assertEqual(reply.status_code, 200)
        self.assertEqual(reply.json(), {"status": "ready"})

    def test_ready_says_unavailable_when_the_cache_is_down(self):
        with mock.patch("backend.views.cache.set", side_effect=RuntimeError("down")):
            reply = self.api.get("/api/ready/")
        self.assertEqual(reply.status_code, 503)
        self.assertEqual(reply.json()["unavailable"], ["cache"])
        self.assertNotIn("down", reply.content.decode())
