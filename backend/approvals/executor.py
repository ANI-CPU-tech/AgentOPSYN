"""Runs an approved action through the MCP gateway, checks it, and can undo it.

The AI never reaches this module. A person approves an exact tool and payload;
this code rechecks that exact pair, uses the approver's own sign-in, and keeps a
one-use execution key so two approvals cannot run the same action twice.
"""

import json
import logging
import time
from datetime import timedelta

import requests
from celery import shared_task
from django.conf import settings
from django.utils import timezone

from gateway import service
from gateway.errors import GatewayError, NeedsSignIn, NotAllowed, PolicyUnavailable
from gateway.models import McpTool
from runbooks.services import link_verified_fix, snapshot

from .models import AgentAction, AuditLog

logger = logging.getLogger(__name__)

MAX_RETRIES = 3
OPS_STATE_TOOLS = ("get_deployment_status", "get_deployment", "describe_deployment")
OPS_TOOLS = ("restart_deployment", "scale_deployment", "rollback_deployment")
RETRY_SAFE = set(OPS_TOOLS)


def ran(action):
    """The tool ran, whatever the check said (B30, D32)."""
    return action.executed_at is not None and action.status in (
        "executed",
        "failed",
        "undo_failed",
    )


class ActionFailed(Exception):
    pass


class CheckFailed(ActionFailed):
    """The tool ran, but the check did not show the expected result. Running
    the same change again does not fix that, so a person is paged instead."""


def _now():
    return timezone.now()


def _audit(action, event, detail="", actor=None):
    try:
        AuditLog.objects.create(
            action=action,
            org=action.org,
            actor=actor,
            event=event,
            detail=detail[:2000],
            snapshot={
                "action_type": action.action_type,
                "status": action.status,
                "risk_level": action.risk_level,
                "payload": action.payload,
                "approved_payload": action.approved_payload,
                "execution_result": action.execution_result,
                "verification": action.verification,
                "retry_count": action.retry_count,
                "undo_status": action.undo_status,
            },
        )
    except Exception:
        # An audit write failure must not make a safe action look successful.
        logger.exception("Could not write audit entry for action %s", action.pk)


def _tool(action, tool_id=None):
    payload = action.payload or {}
    pk = tool_id or payload.get("tool_id")
    if not pk:
        return None
    return (
        McpTool.objects.select_related("server")
        .filter(pk=pk, server__org_id=action.org_id)
        .first()
    )


def _actor(action):
    user = action.approved_by
    if user is None or not user.is_active or user.org_id != action.org_id:
        return None
    return user


def _begin(action):
    """Only one worker may move an approved action to executing."""
    changed = AgentAction.objects.filter(
        pk=action.pk,
        status="approved",
        execution_key__isnull=False,
        approved_by__isnull=False,
    ).update(status="executing", execution_started_at=_now(), updated_at=_now())
    if changed:
        action.refresh_from_db()
    return bool(changed)


def _retry_safe(action):
    payload = action.payload or {}
    if payload.get("retry_safe") is True:
        return True
    if payload.get("retry_safe") is False:
        return False
    # Without a fixed revision, "the previous version" moves after the first
    # rollback, so a second try would roll back one version too far.
    if payload.get("tool") == "rollback_deployment" and (
        (payload.get("arguments") or {}).get("revision") is None
    ):
        return False
    return payload.get("tool") in RETRY_SAFE or action.action_type in RETRY_SAFE


def _as_json(text):
    try:
        value = json.loads(text)
    except (TypeError, ValueError, RecursionError):
        return None
    return value if isinstance(value, dict) else None


def _result_text(result):
    return "\n".join(
        block.get("text", "") for block in result.content if block.get("type") == "text"
    )


def _matches(actual, expected):
    if isinstance(expected, dict):
        return isinstance(actual, dict) and all(
            key in actual and _matches(actual[key], value)
            for key, value in expected.items()
        )
    return actual == expected


def _find_tool(server, names):
    return (
        McpTool.objects.filter(
            server=server, name__in=names, allowed=True, status="reviewed"
        )
        .order_by("name")
        .first()
    )


def _call_check(actor, tool, arguments):
    result = service.call_tool(actor, tool, arguments, read_only=True)
    if result.is_error:
        raise ActionFailed("The check tool returned an error.")
    text = _result_text(result)
    return _as_json(text) or text


def _verify(action, actor, tool):
    payload = action.payload or {}
    check = payload.get("check")
    if isinstance(check, dict):
        check_tool = _tool(action, check.get("tool_id"))
        if check_tool is None and check.get("tool"):
            check_tool = McpTool.objects.filter(
                server=tool.server,
                name=check["tool"],
                allowed=True,
                status="reviewed",
            ).first()
        if check_tool is None:
            return {"status": "failed", "detail": "The check tool is not available."}
        if not service.is_read_only(check_tool):
            return {"status": "failed", "detail": "The check tool is not read-only."}
        actual = _call_check(actor, check_tool, check.get("arguments") or {})
        expected = check.get("expect")
        if expected is None:
            return {"status": "passed", "detail": actual}
        if isinstance(actual, str) and isinstance(expected, str):
            passed = expected in actual
        else:
            passed = _matches(actual, expected)
        return {
            "status": "passed" if passed else "failed",
            "detail": actual,
            "expected": expected,
        }

    # Built-in Kubernetes actions get an automatic status check.
    name = (payload.get("tool") or "").lower()
    if name in OPS_TOOLS:
        state_tool = _find_tool(tool.server, OPS_STATE_TOOLS)
        if state_tool is None or not service.is_read_only(state_tool):
            return {"status": "not_checked", "detail": "No read-only check tool."}
        arguments = {
            key: value
            for key, value in (payload.get("arguments") or {}).items()
            if key in ("service", "namespace", "deployment")
        }
        wanted = (payload.get("arguments") or {}).get("replicas")
        seconds = int(getattr(settings, "ACTION_VERIFY_SECONDS", 300))
        interval = _check_interval()
        earlier = action.verification or {}
        started = earlier.get("started") if earlier.get("status") == "waiting" else None
        started = started or time.time()
        actual = _call_check(actor, state_tool, arguments)
        if not isinstance(actual, dict):
            return {"status": "not_checked", "detail": actual}
        passed, final = _deployment_check(name, actual, wanted)
        if passed or final or time.time() + interval > started + seconds:
            return {"status": "passed" if passed else "failed", "detail": actual}
        # A rollout takes time; reading the state at once proves nothing. Read
        # again later from a scheduled task instead of holding a worker (2.9).
        return {"status": "waiting", "detail": actual, "started": started}

    return {"status": "not_checked", "detail": "No check is configured."}


def _deployment_check(name, actual, wanted):
    """(passed, final) for a deployment state read after a change."""
    if wanted is not None and actual.get("replicas") != wanted:
        return False, name == "scale_deployment" and "rolled_out" not in actual
    if "rolled_out" in actual:
        if actual.get("rollout_failed"):
            return False, True
        return bool(actual["rolled_out"]), False
    # A server without rollout details: the old, immediate check.
    passed = bool(actual.get("ready")) or (
        actual.get("available_replicas") is not None
        and actual.get("available_replicas") == actual.get("replicas")
    )
    return passed, True


def _before_state(action, actor, tool):
    """What is needed to reverse an action, captured before it runs."""
    payload = action.payload or {}
    undo = payload.get("undo")
    if isinstance(undo, dict):
        undo_tool = _tool(action, undo.get("tool_id"))
        if undo_tool is None and undo.get("tool"):
            undo_tool = McpTool.objects.filter(
                server=tool.server,
                name=undo["tool"],
                allowed=True,
                status="reviewed",
            ).first()
        if undo_tool is not None:
            return {
                "tool_id": str(undo_tool.pk),
                "arguments": undo.get("arguments") or {},
            }

    name = (payload.get("tool") or "").lower()
    if name not in ("scale_deployment", "rollback_deployment"):
        return None
    state_tool = _find_tool(tool.server, OPS_STATE_TOOLS)
    if state_tool is None or not service.is_read_only(state_tool):
        return None
    arguments = {
        key: value
        for key, value in (payload.get("arguments") or {}).items()
        if key in ("service", "namespace", "deployment")
    }
    try:
        state = _call_check(actor, state_tool, arguments)
    except (GatewayError, ActionFailed):
        return None
    undo_arguments = dict(payload.get("arguments") or {})
    if name == "scale_deployment":
        replicas = state.get("replicas") if isinstance(state, dict) else None
        if replicas is None:
            return None
        undo_arguments["replicas"] = replicas
    else:
        revision = state.get("revision") if isinstance(state, dict) else None
        if revision is None:
            return None
        undo_arguments["revision"] = revision
    return {"tool_id": str(tool.pk), "arguments": undo_arguments}


def _fail(action, message, retry=False):
    kept = action.execution_result if action.executed_at else {}
    AgentAction.objects.filter(pk=action.pk).update(
        status="approved",
        execution_result={**(kept or {}), "error": message},
        updated_at=_now(),
    )
    action.refresh_from_db()
    _audit(action, "failed_attempt", message, action.approved_by)
    return {
        "success": False,
        "result": {},
        "error": message,
        # Once the tool ran, sending it again is never safe.
        "retry": retry and _retry_safe(action) and action.executed_at is None,
    }


def execute_action(action, actor=None) -> dict:
    """One attempt. Returns success, result, error, and whether a retry is safe."""
    action.refresh_from_db()
    if action.action_type != "mcp_tool":
        return {
            "success": False,
            "result": {},
            "error": f"No executor found for action_type: {action.action_type}",
            "retry": False,
        }
    user = actor or _actor(action)
    if user is None:
        return _fail(action, "The approver is no longer active in this company.")
    if not _begin(action):
        # Another worker has it, or it is already finished. Never overwrite it.
        return {
            "success": False,
            "result": {},
            "error": "This action is already running or finished.",
            "retry": False,
            "duplicate": True,
        }

    payload = action.payload or {}
    tool = _tool(action)
    if tool is None:
        return _fail(action, "The tool is no longer available.")
    arguments = payload.get("arguments") or {}

    problem = service.approval_problem(user, tool, arguments, action)
    if problem:
        return _fail(action, problem)

    undo = action.undo_payload if action.undo_status == "available" else None
    if undo is None:
        before = _before_state(action, user, tool)
        if before:
            AgentAction.objects.filter(pk=action.pk).update(
                undo_status="available", undo_payload=before, updated_at=_now()
            )
            action.refresh_from_db()

    try:
        try:
            result = service.call_tool(user, tool, arguments, approved_action=action)
        except GatewayError as exc:
            if exc.code != "result_unknown":
                raise
            return _unknown_result(action, user, tool, str(exc))
        if result.is_error:
            raise ActionFailed("The tool reported an error.")
        # The change ran. Saved apart from the check, so Undo stays possible (B30).
        AgentAction.objects.filter(pk=action.pk).update(
            executed_at=_now(), execution_result=_as_result(result), updated_at=_now()
        )
        action.refresh_from_db()
        verification = _verify(action, user, tool)
        if verification.get("status") == "waiting":
            return _check_later(action, verification)
        if verification.get("status") == "failed":
            AgentAction.objects.filter(pk=action.pk).update(verification=verification)
            raise CheckFailed("The change ran, but the check failed.")
    except CheckFailed as exc:
        return _fail(action, str(exc))
    except NeedsSignIn as exc:
        return _fail(action, str(exc))
    except (NotAllowed, PolicyUnavailable) as exc:
        return _fail(action, str(exc))
    except (ActionFailed, GatewayError) as exc:
        return _fail(action, str(exc), retry=True)
    except Exception:
        logger.exception("Action %s failed", action.pk)
        return _fail(action, "Something went wrong while running the action.", retry=True)

    return _succeeded(action, user, verification)


def _check_interval():
    return max(1, int(getattr(settings, "ACTION_VERIFY_INTERVAL_SECONDS", 10)))


def _check_later(action, verification):
    AgentAction.objects.filter(pk=action.pk).update(
        verification=verification, updated_at=_now()
    )
    check_action.apply_async((str(action.pk),), countdown=_check_interval())
    return {"success": False, "waiting": True, "result": {}, "error": "", "retry": False}


@shared_task(ignore_result=True)
def check_action(action_id):
    """Read the state again after a change whose rollout was still going (2.9)."""
    action = AgentAction.objects.filter(
        pk=action_id, status="executing", verification__status="waiting"
    ).first()
    if action is None:
        return
    lost_reply = action.verification.get("after_lost_reply", "")
    user, tool = _actor(action), _tool(action)
    try:
        if user is None or tool is None:
            raise CheckFailed("The change ran, but the check could not run.")
        verification = _verify(action, user, tool)
        if verification.get("status") == "waiting":
            verification["after_lost_reply"] = lost_reply
            _check_later(action, verification)
            return
        if verification.get("status") != "passed" and lost_reply:
            raise CheckFailed(
                f"{lost_reply} RunWISE did not send it again. Check the outside "
                "system before trying again."
            )
        if verification.get("status") == "failed":
            AgentAction.objects.filter(pk=action.pk).update(verification=verification)
            raise CheckFailed("The change ran, but the check failed.")
    except CheckFailed as exc:
        message = str(exc)
    except Exception:
        logger.exception("Check for action %s failed", action.pk)
        message = "The change ran, but the check could not finish."
    else:
        if action.executed_at is None:
            AgentAction.objects.filter(pk=action.pk).update(executed_at=_now())
            action.refresh_from_db()
        _succeeded(action, user, verification)
        return
    _fail(action, message)
    action.refresh_from_db()
    _final_failure(action, message)


def _as_result(result):
    return {
        "is_error": result.is_error,
        "content": result.content,
        "structured": result.structured,
        "truncated": result.truncated,
    }


def _unknown_result(action, user, tool, message):
    """The request was sent but no reply came. Never send it again blindly:
    read the state, and count it as done only if the check shows it (2.1)."""
    AgentAction.objects.filter(pk=action.pk).update(
        execution_result={"error": message, "result_unknown": True}, updated_at=_now()
    )
    action.refresh_from_db()
    try:
        verification = _verify(action, user, tool)
    except Exception:
        logger.exception("Could not check action %s after a lost reply", action.pk)
        verification = {"status": "not_checked"}
    if verification.get("status") == "waiting":
        verification["after_lost_reply"] = message
        return _check_later(action, verification)
    if verification.get("status") == "passed":
        AgentAction.objects.filter(pk=action.pk).update(
            executed_at=_now(), updated_at=_now()
        )
        action.refresh_from_db()
        return _succeeded(action, user, verification)
    return _fail(
        action,
        f"{message} RunWISE did not send it again. Check the outside system "
        "before trying again.",
    )


def _succeeded(action, user, verification):
    AgentAction.objects.filter(pk=action.pk).update(
        status="executed",
        executed_at=action.executed_at or _now(),
        verification=verification,
        verified_at=_now(),
        updated_at=_now(),
    )
    action.refresh_from_db()
    _audit(action, "executed", "Action ran and was checked", user)
    try:
        link_verified_fix(action, True)
    except Exception:
        logger.exception("Could not learn from action %s", action.pk)
    _resume_run(action)
    return {
        "success": True,
        "result": action.execution_result,
        "verification": verification,
        "error": "",
        "retry": False,
    }


def _resume_run(action):
    """The person decided, so the waiting run can finish its last step."""
    if not action.run_id:
        return
    if action.run.actions.filter(status="pending").exists():
        return
    try:
        from agent import runner

        runner.enqueue(action.run_id)
    except Exception:
        logger.exception("Could not resume run %s", action.run_id)


def _final_failure(action, message):
    AgentAction.objects.filter(pk=action.pk).update(
        status="failed",
        execution_result={**(action.execution_result or {}), "error": message},
        updated_at=_now(),
    )
    action.refresh_from_db()
    _audit(action, "failed", message, action.approved_by)
    try:
        link_verified_fix(action, False)
    except Exception:
        logger.exception("Could not record failure for action %s", action.pk)
    page_on_call(action, message)
    _resume_run(action)


@shared_task(ignore_result=True)
def run_action(action_id):
    """Runs with up to three tries, waiting between them."""
    action = AgentAction.objects.filter(pk=action_id).first()
    if action is None:
        return
    delays = list(getattr(settings, "ACTION_RETRY_DELAYS", (5, 15)))
    attempts = max(1, int(getattr(settings, "ACTION_MAX_TRIES", MAX_RETRIES)))
    for attempt in range(attempts):
        result = execute_action(action)
        if result["success"]:
            return
        if result.get("duplicate") or result.get("waiting"):
            return
        action.refresh_from_db()
        if not result.get("retry") or attempt + 1 >= attempts:
            _final_failure(action, result["error"])
            return
        AgentAction.objects.filter(pk=action.pk).update(
            retry_count=attempt + 1, updated_at=_now()
        )
        if attempt < len(delays):
            time.sleep(delays[attempt])


@shared_task(ignore_result=True)
def run_undo(action_id):
    action = AgentAction.objects.filter(pk=action_id).first()
    if action:
        undo_action(action)


@shared_task(ignore_result=True)
def recover_stuck_actions():
    """Fail an action whose worker died, instead of leaving it 'executing'.

    The tool may already have run, so this never retries by itself. It marks
    the result unknown, audits it, and pages a person.
    """
    seconds = int(getattr(settings, "ACTION_STUCK_AFTER_SECONDS", 600))
    cutoff = _now() - timedelta(seconds=seconds)
    message = (
        "The worker stopped while running this action. The result is unknown; "
        "check the outside system before trying again."
    )
    # An approval whose queue message was lost never started. Queue it again:
    # only one worker can move it to executing, so it cannot run twice (2.3).
    lost = AgentAction.objects.filter(
        status="approved",
        execution_started_at__isnull=True,
        approved_at__lt=_now() - timedelta(minutes=2),
    )
    for pk in lost.values_list("pk", flat=True)[:100]:
        try:
            run_action.delay(str(pk))
        except Exception:
            logger.exception("Could not queue approved action %s again", pk)
    # A scheduled re-check whose queue message was lost is scheduled again.
    quiet = _now() - timedelta(seconds=_check_interval() * 3 + 60)
    waiting = AgentAction.objects.filter(
        status="executing", verification__status="waiting", updated_at__lt=quiet
    )
    for pk in waiting.values_list("pk", flat=True)[:100]:
        try:
            check_action.delay(str(pk))
        except Exception:
            logger.exception("Could not queue the check for action %s again", pk)
    stuck = AgentAction.objects.filter(
        status="executing", execution_started_at__lt=cutoff
    ).exclude(verification__status="waiting", updated_at__gte=quiet)
    for action in stuck[:100]:
        changed = AgentAction.objects.filter(
            pk=action.pk, status="executing"
        ).update(
            status="failed",
            execution_result={"error": message},
            updated_at=_now(),
        )
        if not changed:
            continue
        action.refresh_from_db()
        _audit(action, "failed", message, action.approved_by)
        try:
            link_verified_fix(action, False)
        except Exception:
            logger.exception("Could not record failure for action %s", action.pk)
        page_on_call(action, message)
        _resume_run(action)


def undo_action(action) -> dict:
    """Runs the stored undo exactly once. Failure pages on-call."""
    action.refresh_from_db()
    if not ran(action):
        return {"success": False, "error": "Only a change that ran can be undone."}
    changed = AgentAction.objects.filter(
        pk=action.pk, undo_status__in=("available", "failed")
    ).update(undo_status="running", undo_attempted_at=_now(), updated_at=_now())
    if not changed:
        return {"success": False, "error": "This action has no undo, or it already ran."}
    action.refresh_from_db()
    user = _actor(action)
    tool = _tool(action, (action.undo_payload or {}).get("tool_id"))
    arguments = (action.undo_payload or {}).get("arguments") or {}
    if user is None or tool is None:
        return _undo_failed(action, "The undo could not be prepared.")
    try:
        result = service.call_tool(user, tool, arguments, undo_action=action)
        if result.is_error:
            raise ActionFailed("The undo tool reported an error.")
    except Exception as exc:
        return _undo_failed(action, str(exc))
    AgentAction.objects.filter(pk=action.pk).update(
        status="undone",
        undo_status="succeeded",
        undo_result={
            "is_error": result.is_error,
            "content": result.content,
            "structured": result.structured,
        },
        updated_at=_now(),
    )
    action.refresh_from_db()
    _audit(action, "undone", "Undo ran", user)
    if action.runbook_id:
        action.runbook.record_outcome(False)
    _resume_run(action)
    return {"success": True, "result": action.undo_result}


def _undo_failed(action, message):
    AgentAction.objects.filter(pk=action.pk).update(
        status="undo_failed",
        undo_status="failed",
        undo_result={"error": message},
        updated_at=_now(),
    )
    action.refresh_from_db()
    _audit(action, "undo_failed", message, action.approved_by)
    if action.runbook_id:
        action.runbook.record_outcome(False)
    page_on_call(action, f"Undo failed: {message}")
    _resume_run(action)
    return {"success": False, "error": message}


def page_on_call(action, reason):
    """Send a paging message. F2 is open, so the destination is a setting."""
    summary = f"RunWISE action {action.pk} ({action.action_type})"
    body = {
        "action_id": str(action.pk),
        "org_id": str(action.org_id),
        "summary": summary,
        "reason": reason[:2000],
    }
    # D33: one webhook. The old Slack setting is still read as that webhook.
    url = getattr(settings, "PAGING_WEBHOOK_URL", "") or getattr(
        settings, "PAGING_SLACK_WEBHOOK_URL", ""
    )
    if url.startswith("https://hooks.slack.com/"):
        body = {"text": f"{summary}: {reason[:1500]}"}
    try:
        if url:
            response = requests.post(url, json=body, timeout=10)
            response.raise_for_status()
            result = {"sent": True, "channel": "webhook"}
        else:
            logger.warning("Paging is not configured: %s", summary)
            result = {
                "sent": False,
                "reason": "Nobody was paged: no paging webhook is set.",
            }
    except requests.RequestException as exc:
        logger.warning("Page failed: %s", type(exc).__name__)
        result = {"sent": False, "reason": "Nobody was paged: the paging webhook failed."}
    # paged_at means someone was really paged (2.4).
    AgentAction.objects.filter(pk=action.pk).update(
        paged_at=_now() if result["sent"] else None,
        page_result=result,
        updated_at=_now(),
    )
    return result


def record_version_snapshot(action, user, note="Action edited"):
    """Compatibility helper for old callers; versions live on runbooks now."""
    if action.runbook_id:
        snapshot(action.runbook, user, note)
