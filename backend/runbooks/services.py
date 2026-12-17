"""Versioning and learning from verified fixes (Stage 4)."""

import hashlib
import logging

from django.db import transaction
from django.utils import timezone

from .models import Runbook, RunbookVersion

logger = logging.getLogger(__name__)


def snapshot(runbook, user=None, note="", version=None):
    """Save the current text as a permanent version. Safe to call twice."""
    if not runbook.pk:
        return None
    number = version if version is not None else runbook.version
    if RunbookVersion.objects.filter(runbook=runbook, version=number).exists():
        return None
    return RunbookVersion.objects.create(
        runbook=runbook,
        version=number,
        title=runbook.title,
        content=runbook.content,
        changed_by=user if getattr(user, "pk", None) else None,
        change_note=note[:300],
    )


def update_runbook(runbook, *, title=None, content=None, user=None, note=""):
    """Keep the old text, then write the new text as the next version."""
    with transaction.atomic():
        locked = Runbook.objects.select_for_update().get(pk=runbook.pk)
        snapshot(locked, user, note)
        if title is not None:
            locked.title = title
        if content is not None:
            locked.content = content
            locked.similarity_hash = hashlib.sha256(content.encode()).hexdigest()[:64]
        locked.version += 1
        locked.save()
        return locked


def create_draft_from_action(action):
    """Turn a verified fix into a draft runbook for a person to review."""
    if action.runbook_id:
        return action.runbook
    run = action.run
    if run is None or not (run.answer or "").strip():
        return None
    payload = action.payload or {}
    title = f"Fix: {payload.get('tool', action.action_type)}"
    if run.service:
        title = f"Fix for {run.service}: {payload.get('tool', action.action_type)}"
    content = (
        f"## Summary\n\n{run.answer.strip()}\n\n"
        "## Problem Description\n\n"
        f"{run.input_text.strip()[:4000]}\n\n"
        "## Investigation Steps\n\n"
        + "\n".join(f"- {s.text}" for s in run.steps.all()[:30])
        + "\n\n## Resolution Steps\n\n"
        f"- Tool: `{payload.get('tool', action.action_type)}`\n"
        f"- Inputs: `{payload.get('arguments', {})}`\n"
        f"- Result: `{action.execution_result}`\n\n"
        "## Verification\n\n"
        f"`{action.verification}`\n\n"
        "## Prevention\n\n"
        "Review this draft, remove anything that is specific to one incident, "
        "and publish it when it is safe to reuse.\n"
    )
    with transaction.atomic():
        runbook = Runbook.objects.create(
            org_id=action.org_id,
            query_log_id=run.query_log_id,
            title=title[:500],
            content=content,
            status="draft",
            created_by=action.approved_by,
        )
        action.runbook = runbook
        action.save(update_fields=["runbook"])
    logger.info("Created draft runbook %s from action %s", runbook.pk, action.pk)
    return runbook


def publish(runbook, user):
    """Publish a draft. A proposed update becomes the next version of its parent."""
    parent = runbook.parent
    if runbook.status == "draft" and parent is not None and not parent.is_archived:
        with transaction.atomic():
            updated = update_runbook(
                parent,
                content=runbook.content,
                user=user,
                note=f"Applied proposed update {runbook.pk}",
            )
            Runbook.objects.filter(pk=runbook.pk).update(
                status="archived", is_archived=True, reviewed_by=user,
                reviewed_at=timezone.now(),
            )
            Runbook.objects.filter(pk=updated.pk).update(
                reviewed_by=user, reviewed_at=timezone.now()
            )
            updated.refresh_from_db()
            return updated
    with transaction.atomic():
        locked = Runbook.objects.select_for_update().get(pk=runbook.pk)
        locked.status = "published"
        locked.is_archived = False
        locked.reviewed_by = user
        locked.reviewed_at = timezone.now()
        locked.save(update_fields=["status", "is_archived", "reviewed_by", "reviewed_at"])
        return locked


def link_verified_fix(action, success):
    """Update success scores and create a draft only for a verified success.

    A change that ran with no check (or a skipped check) teaches nothing (2.6).
    """
    runbook = action.runbook
    checked = (action.verification or {}).get("status") == "passed"
    if success and not checked:
        return runbook
    if runbook is None and success:
        runbook = create_draft_from_action(action)
    if runbook is not None:
        runbook.record_outcome(success)
    return runbook


def visible_runbooks(user):
    """Runbooks this person may see. Drafts are private to their author and admins."""
    from django.db.models import Q

    runbooks = Runbook.objects.filter(org=user.org)
    if user.role != "admin":
        runbooks = runbooks.filter(~Q(status="draft") | Q(created_by=user))
    return runbooks
