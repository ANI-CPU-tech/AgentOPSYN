"""Turns a signed alert into an AI run."""

import logging
from datetime import timedelta

from django.conf import settings
from django.db import IntegrityError, transaction
from django.utils import timezone

from gateway.models import McpServer

from . import runner
from .models import AgentRun

logger = logging.getLogger(__name__)


def is_alert(event) -> bool:
    """Only Datadog events that report a problem. Other events are just saved."""
    if event.source != "datadog":
        return False
    status = str(event.normalized_payload.get("metadata", {}).get("status", ""))
    return "recover" not in status.lower()


def start(event):
    if not is_alert(event):
        return None
    # Off until an admin chooses an alert account (D15).
    if not McpServer.objects.filter(
        org_id=event.org_id, is_enabled=True, alert_user__isnull=False
    ).exists():
        return None
    recent = AgentRun.objects.filter(
        org_id=event.org_id,
        trigger="alert",
        created_at__gte=timezone.now() - timedelta(hours=1),
    ).count()
    if recent >= settings.AI_ORG_MAX_ALERT_RUNS_PER_HOUR:
        logger.warning("Too many alerts for organization %s", event.org_id)
        return None
    data = event.normalized_payload
    text = f"{data.get('title', '')}\n{data.get('body', '')}".replace("\x00", "")[:5000]
    try:
        with transaction.atomic():
            run = AgentRun.objects.create(
                org_id=event.org_id, trigger="alert", event=event, input_text=text
            )
    except IntegrityError:
        return None  # The provider sent the same alert again.
    runner.enqueue(run.pk)
    return run
