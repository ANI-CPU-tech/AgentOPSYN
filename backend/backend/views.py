"""Health checks for a load balancer or Kubernetes (Stage 6).

Neither answer includes settings, versions, or error text. `/api/health/` only
says the process is alive. `/api/ready/` also checks the database and cache,
because a web process that cannot reach them should not receive traffic.
"""

import logging

from django.core.cache import cache
from django.db import connection
from django.http import JsonResponse

logger = logging.getLogger(__name__)


def health(request):
    return JsonResponse({"status": "ok"})


def ready(request):
    problems = []
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
    except Exception:
        logger.exception("Readiness: the database is not reachable")
        problems.append("database")

    try:
        cache.set("opsyn:ready", "1", timeout=5)
        if cache.get("opsyn:ready") != "1":
            raise RuntimeError("cache did not return the value it stored")
    except Exception:
        logger.exception("Readiness: the cache is not reachable")
        problems.append("cache")

    if problems:
        return JsonResponse(
            {"status": "unavailable", "unavailable": problems}, status=503
        )
    return JsonResponse({"status": "ready"})
