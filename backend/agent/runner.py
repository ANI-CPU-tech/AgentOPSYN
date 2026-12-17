"""Starts, runs, and resumes AI runs. One worker per run at a time."""

import logging
import os
import uuid
from contextlib import contextmanager
from datetime import timedelta

# Saved progress may hold only plain data, never Python objects.
os.environ.setdefault("LANGGRAPH_STRICT_MSGPACK", "true")

from django.conf import settings  # noqa: E402
from django.db import connection, transaction  # noqa: E402
from django.db.models import Q  # noqa: E402
from django.utils import timezone  # noqa: E402

from . import heartbeat  # noqa: E402
from .llm import AgentStop, check_org_limits  # noqa: E402
from .models import AgentRun, QueryLog, RunStep, ToolRequest  # noqa: E402

logger = logging.getLogger(__name__)

MAX_ATTEMPTS = 3


class TooBusy(Exception):
    pass


def _live_runs(user):
    """Runs that still hold a place. Questions queued while no AI worker runs
    are dead until it starts again, so they do not lock the person out."""
    active = AgentRun.objects.filter(user=user, status__in=AgentRun.ACTIVE)
    if not heartbeat.alive("agent"):
        quiet = timezone.now() - timedelta(seconds=heartbeat.TELL_AFTER_SECONDS)
        active = active.exclude(status="queued", created_at__lt=quiet)
    return active


def start_question(user, text, source, conversation=None):
    check_org_limits(user.org_id)
    with transaction.atomic():
        # One request at a time per person, so the limit below cannot be raced.
        type(user).objects.select_for_update().get(pk=user.pk)
        active = _live_runs(user).count()
        if active >= settings.AI_USER_MAX_ACTIVE_RUNS:
            raise TooBusy("Wait for your earlier questions to finish.")
        log = QueryLog.objects.create(
            user=user,
            org=user.org,
            query_text=text,
            source=source,
            conversation_id=conversation or uuid.uuid4(),
        )
        run = AgentRun.objects.create(
            org=user.org,
            user=user,
            trigger="question",
            query_log=log,
            input_text=text,
        )
    enqueue(run.pk)
    return run


def enqueue(run_id):
    from .tasks import run_agent

    try:
        run_agent.delay(str(run_id))
    except Exception:
        # The scheduler picks it up later.
        logger.exception("Could not queue run %s", run_id)


@contextmanager
def _checkpointer():
    """A separate database connection: progress is saved outside our transactions."""
    import psycopg
    from langgraph.checkpoint.postgres import PostgresSaver
    from psycopg.rows import dict_row

    db = connection.settings_dict
    with psycopg.connect(
        dbname=db["NAME"],
        user=db["USER"],
        password=db["PASSWORD"],
        host=db["HOST"],
        port=db["PORT"],
        autocommit=True,
        prepare_threshold=0,
        row_factory=dict_row,
    ) as conn:
        yield PostgresSaver(conn), conn


def create_tables():
    with _checkpointer() as (saver, _):
        saver.setup()


def _lock(conn, run_id) -> bool:
    # Freed by Postgres itself if this worker dies.
    row = conn.execute(
        "SELECT pg_try_advisory_lock(hashtextextended(%s, 0)) AS locked",
        [f"agent-run:{run_id}"],
    ).fetchone()
    return row["locked"]


def execute(run_id):
    """Runs until finished or waiting for a person. Safe to call twice."""
    from langgraph.types import Command

    from .graph import build

    with _checkpointer() as (saver, conn):
        if not _lock(conn, run_id):
            return
        run = AgentRun.objects.filter(pk=run_id).first()
        if run is None or run.status in AgentRun.FINAL:
            return
        graph = build(saver)
        config = {"configurable": {"thread_id": str(run.pk)}, "recursion_limit": 30}
        saved = graph.get_state(config)
        paused = any(task.interrupts for task in saved.tasks)
        if run.cancel_requested:
            return _finish(saver, run, "cancelled")
        if paused and (
            run.actions.filter(status="pending").exists()
            or run.tool_requests.filter(status="pending").exists()
        ):
            AgentRun.objects.filter(pk=run.pk).update(status="waiting_approval")
            return
        if not paused and run.attempts >= MAX_ATTEMPTS:
            return _finish(saver, run, "failed", "This kept stopping, so it was ended.")
        AgentRun.objects.filter(pk=run.pk).update(
            status="running",
            attempts=run.attempts + (0 if paused else 1),
            # The time limit is per attempt, and the clock restarts after a
            # person answers: time spent waiting for them does not count.
            started_at=timezone.now(),
            updated_at=timezone.now(),
        )
        if paused:
            work = Command(resume=True)
        elif saved.next:
            work = None  # Continue after a restart.
        else:
            # A finished graph has values but no next step.
            work = None if saved.values else {"run_id": str(run.pk)}
        try:
            if work is not None or saved.next:
                graph.invoke(work, config, durability="sync")
        except AgentStop as exc:
            run.refresh_from_db()
            if run.cancel_requested:
                return _finish(saver, run, "cancelled")
            return _finish(saver, run, "failed", str(exc))
        except Exception:
            logger.exception("Run %s failed", run.pk)
            return _finish(saver, run, "failed", "Something went wrong. Try again.")
        run.refresh_from_db()
        if graph.get_state(config).next:
            status = "cancelled" if run.cancel_requested else "waiting_approval"
            if status == "waiting_approval":
                AgentRun.objects.filter(pk=run.pk).update(status=status)
                _save_log(run)
                # The person may have answered while this worker still held the run.
                if not (
                    run.actions.filter(status="pending").exists()
                    or run.tool_requests.filter(status="pending").exists()
                ):
                    enqueue(run.pk)
                return
            return _finish(saver, run, status)
        _finish(saver, run, "done")


def _save_log(run):
    if run.query_log_id:
        QueryLog.objects.filter(pk=run.query_log_id).update(
            response_text=run.answer, sources=run.sources
        )


def _finish(saver, run, status, error=""):
    run.refresh_from_db()
    with transaction.atomic():
        AgentRun.objects.filter(pk=run.pk).update(
            status=status,
            error=error,
            finished_at=timezone.now(),
            updated_at=timezone.now(),
        )
        if status != "done":
            run.actions.filter(status="pending").update(
                status="rejected", rejection_reason="The run ended."
            )
        run.tool_requests.filter(status="pending").update(
            status="denied", decided_at=timezone.now()
        )
        _save_log(run)
    # Saved progress holds tool results; it is not needed any more.
    saver.delete_thread(str(run.pk))


def cancel(run) -> bool:
    """True if the run was stopped or will stop soon."""
    now = timezone.now()
    if AgentRun.objects.filter(pk=run.pk, status="queued", attempts=0).update(
        status="cancelled", cancel_requested=True, finished_at=now, updated_at=now
    ):
        return True
    if AgentRun.objects.filter(pk=run.pk, status__in=AgentRun.ACTIVE).update(
        cancel_requested=True
    ):
        return True
    # A run waiting for a person (tool permission or a change) can be stopped
    # too (2.10). Changes already approved keep running; pending ones are refused.
    with transaction.atomic():
        waiting = AgentRun.objects.filter(pk=run.pk, status="waiting_approval").filter(
            Q(tool_requests__status="pending") | Q(actions__status="pending")
        )
        if not AgentRun.objects.filter(pk__in=waiting.values("pk")).update(
            cancel_requested=True
        ):
            return False
        from approvals.models import AuditLog

        for action in run.actions.select_for_update().filter(status="pending"):
            action.status = "rejected"
            action.rejection_reason = "The person stopped the run."
            action.save(update_fields=["status", "rejection_reason", "updated_at"])
            AuditLog.objects.create(
                action=action, org_id=action.org_id, actor=run.user,
                event="rejected", detail=action.rejection_reason,
                snapshot={"status": action.status, "payload": action.payload},
            )
    enqueue(run.pk)
    return True


QUEUE_TIMEOUT_ERROR = (
    "The AI worker did not start this question within {minutes} minutes. "
    "Ask again when it is running."
)


def expire_queued():
    """End questions no worker started in time, with a clear reason."""
    seconds = settings.AI_QUEUE_MAX_SECONDS
    cutoff = timezone.now() - timedelta(seconds=seconds)
    now = timezone.now()
    old = AgentRun.objects.filter(status="queued", attempts=0, created_at__lt=cutoff)
    for run in old[:500]:
        ended = AgentRun.objects.filter(pk=run.pk, status="queued", attempts=0).update(
            status="failed",
            error=QUEUE_TIMEOUT_ERROR.format(minutes=max(1, seconds // 60)),
            finished_at=now,
            updated_at=now,
        )
        if ended:
            run.tool_requests.filter(status="pending").update(
                status="denied", decided_at=now
            )


PERMISSION_TIMEOUT_ERROR = (
    "Nobody answered the request to use {tool} within {hours} hours, so this "
    "question ended. Ask again to start over."
)


def expire_permission_requests():
    """A tool permission request ends after PERMISSION_MAX_HOURS (3.6)."""
    hours = max(1, int(getattr(settings, "PERMISSION_MAX_HOURS", 24)))
    cutoff = timezone.now() - timedelta(hours=hours)
    old = ToolRequest.objects.filter(
        status="pending", created_at__lt=cutoff, run__status="waiting_approval"
    ).select_related("tool__server")
    with _checkpointer() as (saver, conn):
        for request in old[:100]:
            run_id = str(request.run_id)
            if not _lock(conn, run_id):
                continue
            try:
                run = AgentRun.objects.get(pk=run_id)
                if run.status == "waiting_approval":
                    label = f"{request.tool.server.name}: {request.tool.name}"
                    _finish(
                        saver, run, "failed",
                        PERMISSION_TIMEOUT_ERROR.format(tool=label, hours=hours),
                    )
            finally:
                conn.execute(
                    "SELECT pg_advisory_unlock(hashtextextended(%s, 0))",
                    [f"agent-run:{run_id}"],
                )


def restart_stuck():
    """Re-queue runs whose worker died or whose queue message was lost."""
    expire_queued()
    expire_permission_requests()
    old = timezone.now() - timedelta(minutes=3)
    stuck = AgentRun.objects.filter(status__in=AgentRun.ACTIVE, updated_at__lt=old)
    for pk in stuck.values_list("pk", flat=True)[:100]:
        # Do not add it to the queue again until it has had time to run.
        AgentRun.objects.filter(pk=pk).update(updated_at=timezone.now())
        enqueue(pk)
    # A person can reject while the worker still holds the run.
    waiting = AgentRun.objects.filter(status="waiting_approval")
    waiting = waiting.exclude(actions__status="pending").exclude(
        tool_requests__status="pending"
    )
    for pk in waiting.values_list("pk", flat=True)[:100]:
        enqueue(pk)
    RunStep.objects.filter(created_at__lt=timezone.now() - timedelta(days=30)).delete()
