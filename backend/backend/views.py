"""Health checks for a load balancer or Kubernetes (Stage 6).

Neither answer includes settings, versions, or error text. `/api/health/` only
says the process is alive. `/api/ready/` also checks the database and cache,
because a web process that cannot reach them should not receive traffic.
"""

import logging

import requests
from django.conf import settings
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

    # 6.4: every tool call needs the policy service, so web is not ready without it.
    try:
        reply = requests.get(f"{settings.OPA_URL}/health", timeout=2)
        reply.raise_for_status()
    except Exception:
        logger.warning("Readiness: the policy service is not reachable")
        problems.append("policy")

    # Workers are reported, not required: web can still serve pages without them.
    from agent import heartbeat

    workers = {queue: heartbeat.alive(queue) for queue in ("agent", "celery")}
    if problems:
        return JsonResponse(
            {"status": "unavailable", "unavailable": problems, "workers": workers},
            status=503,
        )
    return JsonResponse({"status": "ready", "workers": workers})
