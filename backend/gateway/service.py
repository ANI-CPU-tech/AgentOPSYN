"""The one door for every tool call."""

import hashlib
import json
import logging
import threading
import time
import uuid

from django.db import transaction
from django.utils import timezone
from jsonschema import Draft202012Validator
from jsonschema.exceptions import SchemaError, ValidationError
from jsonschema.validators import extend
from referencing import Registry
from referencing.exceptions import Unresolvable

from . import audit, client, oauth, policy
from .errors import GatewayError, NeedsApproval, NeedsSignIn, NotAllowed
from .models import McpConnection, McpTool, ToolGrant

logger = logging.getLogger(__name__)

MAX_ARGUMENT_BYTES = 100_000
# The AI chooses these inputs after reading untrusted text, so keep them short.
MAX_AI_ARGUMENT_BYTES = 4_000

# Patterns come from the server, and a bad one can freeze the process.
# The server still checks them itself.
_Validator = extend(Draft202012Validator)
_Validator.VALIDATORS.pop("pattern", None)
_Validator.VALIDATORS.pop("patternProperties", None)


def fingerprint(info: client.ToolInfo) -> str:
    body = {
        "name": info.name,
        "title": info.title,
        "description": info.description,
        "input_schema": info.input_schema,
        "output_schema": info.output_schema,
        "annotations": info.annotations,
    }
    raw = json.dumps(body, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(raw.encode()).hexdigest()


def suggested_tier(annotations: dict) -> int:
    """Only a suggestion for the admin. Hints from a server are not trusted."""
    if annotations.get("destructive_hint"):
        return 3
    if annotations.get("read_only_hint"):
        return 0
    return 2


def _with_token(user, server, work):
    token = oauth.get_access_token(user, server)
    try:
        return work(token)
    except NeedsSignIn:
        oauth.mark_needs_sign_in(user, server)
        raise


def count_tools(user, server) -> int:
    if not server.is_enabled:
        raise NotAllowed("This server is turned off.")
    return len(_with_token(user, server, lambda t: client.list_tools(server.url, t, server.name)))


def sync_tools(user, server):
    """Read the server's tools. New or changed tools stay off until reviewed."""
    if not server.is_enabled:
        raise NotAllowed("This server is turned off.")
    live = _with_token(user, server, lambda t: client.list_tools(server.url, t, server.name))
    if any("\x00" in json.dumps(t.__dict__, default=str, ensure_ascii=False) for t in live):
        raise GatewayError("This server sent invalid text.", code="invalid_reply")
    counts = {"new": 0, "changed": 0, "missing": 0, "total": len(live)}
    with transaction.atomic():
        existing = {
            t.name: t for t in McpTool.objects.select_for_update().filter(server=server)
        }
        seen = set()
        for info in live:
            if not info.name or len(info.name) > 255 or info.name in seen:
                raise GatewayError(
                    "This server has a tool with an invalid name.", code="invalid_reply"
                )
            seen.add(info.name)
            mark = fingerprint(info)
            tool = existing.get(info.name)
            if tool is None:
                tool = McpTool(
                    server=server,
                    name=info.name,
                    risk_tier=max(suggested_tier(info.annotations), 1),
                )
                counts["new"] += 1
            elif tool.fingerprint == mark and tool.status != "missing":
                if tool.differs_at:
                    tool.differs_at, tool.differs_for = None, ""
                    tool.save(update_fields=["differs_at", "differs_for"])
                continue
            elif tool.status == "new":
                pass
            else:
                tool.status, tool.allowed = "changed", False
                counts["changed"] += 1
            tool.differs_at, tool.differs_for = None, ""
            tool.title = info.title[:255]
            tool.description = info.description
            tool.input_schema = info.input_schema
            tool.annotations = info.annotations
            tool.fingerprint = mark
            tool.save()
        gone = [
            t for n, t in existing.items() if n not in seen and t.status != "missing"
        ]
        for tool in gone:
            tool.status, tool.allowed = "missing", False
            tool.save(update_fields=["status", "allowed"])
        counts["missing"] = len(gone)
        server.tools_synced_at = timezone.now()
        server.save(update_fields=["tools_synced_at"])
        audit.record("tools_synced", user, server, detail=counts)
    return counts


def review_tool(user, tool_id, allowed, risk_tier, seen_fingerprint):
    with transaction.atomic():
        tool = (
            McpTool.objects.select_for_update(of=("self",))
            .select_related("server")
            .filter(pk=tool_id, server__org_id=user.org_id)
            .first()
        )
        if tool is None:
            return None
        if tool.status == "missing":
            raise GatewayError("The server no longer offers this tool.")
        # The admin must be deciding about the version they actually saw.
        if seen_fingerprint != tool.fingerprint:
            raise GatewayError(
                "This tool changed while you were looking at it. Review it again.",
                code="tool_changed",
            )
        if allowed and risk_tier == 0 and tool.annotations.get("destructive_hint"):
            raise GatewayError(
                "The server says this tool is destructive, so it cannot be tier 0."
            )
        tool.allowed = allowed
        tool.risk_tier = risk_tier
        tool.status = "reviewed"
        tool.reviewed_by = user
        tool.reviewed_at = timezone.now()
        tool.save()
        audit.record(
            "tool_reviewed",
            user,
            tool.server,
            tool,
            detail={"allowed": allowed, "risk_tier": risk_tier},
        )
    return tool


def check_arguments(tool, arguments, max_bytes=MAX_ARGUMENT_BYTES):
    if not isinstance(arguments, dict):
        raise GatewayError("Inputs must be an object.", code="invalid_input")
    try:
        size = len(json.dumps(arguments).encode())
    except (TypeError, ValueError):
        raise GatewayError("Inputs are not valid.", code="invalid_input")
    if size > max_bytes:
        raise GatewayError("Inputs are too large.", code="invalid_input")
    try:
        # An empty registry means no schema can make us download anything.
        _Validator(tool.input_schema, registry=Registry()).validate(arguments)
    except ValidationError as exc:
        where = ".".join(str(p) for p in exc.absolute_path)
        raise GatewayError(
            f"Input is not valid{f' at {where}' if where else ''}: {exc.message[:200]}",
            code="invalid_input",
        )
    except (SchemaError, Unresolvable, RecursionError, TypeError, ValueError):
        raise GatewayError(
            "This tool's input rules cannot be checked, so it was not run.",
            code="invalid_schema",
        )


def is_read_only(tool) -> bool:
    return tool.risk_tier == 0 and not tool.annotations.get("destructive_hint")


def offerable(tool) -> bool:
    """A person may approve this tool in the chat (D19).

    A tool that changed or vanished waits for an admin's review, and an admin
    can turn a reviewed tool off for everyone.
    """
    return tool.status == "new" or (tool.status == "reviewed" and tool.allowed)


def can_ask(tool) -> bool:
    """A read-only tool the person may allow for themselves in the chat (D19).

    The server's own hints decide this, and the policy checks them again.
    """
    hints = tool.annotations
    return (
        offerable(tool)
        and bool(hints.get("read_only_hint"))
        and not hints.get("destructive_hint")
    )


def waiting_for_review(org_id, server=None) -> int:
    """Tools the AI cannot read with until an admin reviews them (3.1).

    A new tool the server did not label as read-only or not (so it can be
    neither read nor suggested safely), or a tool that changed.
    """
    from .models import McpTool

    tools = McpTool.objects.filter(
        server__org_id=org_id, server__is_enabled=True, status__in=("new", "changed")
    ).only("status", "annotations", "allowed")
    if server is not None:
        tools = tools.filter(server=server)
    return sum(
        1
        for tool in tools
        if tool.status == "changed" or tool.annotations.get("read_only_hint") is None
    )


def grant_for(user, tool, arguments=None, *, request=None, run=None) -> str:
    """The person's own permission for this read: "once", "always" or "none".

    "once" is a chat answer for this run, this tool version, and these inputs.
    "always" is saved for this person and this tool version only.
    """
    if not can_ask(tool):
        return "none"
    if request is not None:
        exact = (
            request.org_id == user.org_id
            and request.user_id == user.pk
            and request.tool_id == tool.pk
            and request.run_id == getattr(run, "pk", None)
            and request.status == "allowed"
            and request.fingerprint == tool.fingerprint
            and request.arguments == arguments
        )
        return "once" if exact else "none"
    saved = ToolGrant.objects.filter(
        org_id=user.org_id, user=user, tool=tool, fingerprint=tool.fingerprint
    )
    return "always" if saved.exists() else "none"


def decide(
    user, tool, read_only=False, *, approved=False, approval=None, grant="none"
):
    server = tool.server
    return policy.decide(
        {
            "read_only": read_only,
            "approved": bool(approved),
            "approval": approval or {},
            "grant": grant,
            "user": {
                "id": str(user.pk),
                "role": user.role,
                "org_id": str(user.org_id),
            },
            "server": {
                "enabled": server.is_enabled,
                "org_id": str(server.org_id),
            },
            "tool": {
                "allowed": tool.allowed,
                "status": tool.status,
                "risk_tier": tool.risk_tier,
                "destructive_hint": bool(tool.annotations.get("destructive_hint")),
                "read_only_hint": bool(tool.annotations.get("read_only_hint")),
            },
        }
    )


def approval_problem(user, tool, arguments, action):
    """Why an approved action may not run, or None. Code checks the exact pair.

    The policy service is consulted too, but it cannot see the database. This
    check binds the approval to the approver, the tool version, and the inputs.
    """
    if action is None:
        return "This action has no approval."
    payload = action.payload or {}
    if action.org_id != user.org_id or tool.server.org_id != user.org_id:
        return "This action is not available."
    if action.approved_by_id != user.pk:
        return "An action runs with the account of the person who approved it."
    if action.status not in ("approved", "executing"):
        return "This action is not approved to run."
    if action.approved_payload and action.approved_payload != payload:
        return "The action changed after it was approved."
    if payload.get("tool_id") != str(tool.pk):
        return "This action is for a different tool."
    if payload.get("fingerprint") != tool.fingerprint:
        return "The tool changed after it was approved."
    if payload.get("arguments") != arguments:
        return "The inputs changed after they were approved."
    if not action.execution_key:
        return "This action has no one-use execution key."
    return None


def undo_problem(user, tool, arguments, action):
    """Why the undo of an approved action may not run, or None."""
    if action is None:
        return "There is no action to undo."
    if action.org_id != user.org_id or tool.server.org_id != user.org_id:
        return "This action is not available."
    if action.approved_by_id != user.pk:
        return "An undo runs with the account of the person who approved it."
    if action.executed_at is None or action.status not in (
        "executed",
        "failed",
        "undo_failed",
    ):
        return "Only a change that ran can be undone."
    if action.undo_status not in ("available", "running", "failed"):
        return "This action has no undo."
    payload = action.undo_payload or {}
    if payload.get("tool_id") != str(tool.pk):
        return "This undo is for a different tool."
    if payload.get("arguments") != arguments:
        return "The undo inputs changed."
    if not action.execution_key:
        return "This action has no one-use key."
    return None


# 3.8: one tool listing per run, server and person, for read calls only.
RUN_TOOLS_SECONDS = 120
RUN_TOOLS_MAX = 100
_run_tools: dict[tuple, tuple[float, list]] = {}
_run_tools_lock = threading.Lock()


def _listing_for(user, tool, run, read_only, changes):
    """A shared list for this run's read calls, or None to list again.

    Approvals, undos and anything that can change something always list again,
    so the changed-tool check sees what the server says right now. A read call
    still runs the check, against a listing at most RUN_TOOLS_SECONDS old.
    """
    if run is None or not read_only or changes or not is_read_only(tool):
        return None
    key = (str(run.id), user.pk, tool.server_id)
    now = time.monotonic()
    with _run_tools_lock:
        for old in [k for k, (at, _) in _run_tools.items() if now - at > RUN_TOOLS_SECONDS]:
            del _run_tools[old]
        if key not in _run_tools:
            if len(_run_tools) >= RUN_TOOLS_MAX:
                del _run_tools[next(iter(_run_tools))]
            _run_tools[key] = (now, [])
        return _run_tools[key][1]


def call_tool(
    user,
    tool,
    arguments,
    *,
    read_only=False,
    run=None,
    approved_action=None,
    undo_action=None,
    tool_request=None,
) -> client.ToolResult:
    """`read_only` blocks every tool that can change something, whatever the policy."""
    server = tool.server
    if server.org_id != user.org_id:
        raise NotAllowed("This tool is not available.")
    call_id = uuid.uuid4()
    context = {"run": str(run.id), "trigger": run.trigger} if run else {}
    approval = None
    if approved_action is not None and undo_action is not None:
        raise NotAllowed("An action cannot be both an approval and an undo.")
    if approved_action is not None:
        problem = approval_problem(user, tool, arguments, approved_action)
        if problem:
            raise NotAllowed(problem)
        approval = {
            "action_id": str(approved_action.pk),
            "approver_id": str(approved_action.approved_by_id),
            "execution_key": str(approved_action.execution_key),
            "exact": True,
        }
        context["approval"] = str(approved_action.pk)
    if undo_action is not None:
        problem = undo_problem(user, tool, arguments, undo_action)
        if problem:
            raise NotAllowed(problem)
        approval = {
            "action_id": str(undo_action.pk),
            "approver_id": str(undo_action.approved_by_id),
            "execution_key": str(undo_action.execution_key),
            "exact": True,
        }
        context["undo"] = str(undo_action.pk)

    def log(event, **detail):
        audit.record(event, user, server, tool, call_id, {**context, **detail})

    try:
        check_arguments(
            tool, arguments, MAX_AI_ARGUMENT_BYTES if run else MAX_ARGUMENT_BYTES
        )
        grant = (
            grant_for(user, tool, arguments, request=tool_request, run=run)
            if read_only
            else "none"
        )
        if read_only and not is_read_only(tool) and grant == "none":
            raise NotAllowed("Only read-only tools may be used here.")
        if grant != "none":
            context["grant"] = grant
        decision, reason = decide(
            user,
            tool,
            read_only,
            approved=approved_action is not None or undo_action is not None,
            approval=approval,
            grant=grant,
        )
        if decision == "needs_approval":
            raise NeedsApproval(reason)
        if decision != "allow":
            raise NotAllowed(reason)
        token = oauth.get_access_token(user, server)
    except GatewayError as exc:
        log("denied", reason=exc.code, arguments=arguments)
        raise

    # If this cannot be saved, the call does not happen.
    log("started", arguments=arguments)
    changed = False

    def check_tool(live):
        nonlocal changed
        if live is None or fingerprint(live) != tool.fingerprint:
            changed = True
            raise NotAllowed(
                "The server describes this tool differently for your account than "
                "when it was reviewed, so it was not run. An admin was told and can "
                "reload the tools on the Connectors page.",
                code="tool_changed",
            )

    try:
        from backend.observability import span

        with span(
            "mcp.call",
            **{
                "mcp.server": server.name,
                "mcp.tool": tool.name,
                "mcp.risk_tier": tool.risk_tier,
                "run.id": str(run.id) if run else "",
            },
        ):
            listing = _listing_for(
                user, tool, run, read_only, approved_action or undo_action
            )
            result = client.call_tool(
                server.url, token, tool.name, arguments, check_tool, server.name,
                tools=listing,
            )
    except GatewayError as exc:
        if changed:
            # 3.4: refuse it for this person only; never change it for everyone.
            McpTool.objects.filter(pk=tool.pk).update(
                differs_at=timezone.now(), differs_for=user.email
            )
        if isinstance(exc, NeedsSignIn):
            oauth.mark_needs_sign_in(user, server)
        log("failed", reason=exc.code)
        raise
    except Exception:
        log("failed", reason="internal_error")
        raise
    log(
        "tool_error" if result.is_error else "succeeded",
        blocks=len(result.content),
        truncated=result.truncated,
    )
    return result


def connection_status(user, server) -> str:
    if server.auth_type == "none":
        return "not_needed"
    connection = McpConnection.objects.filter(server=server, user=user).first()
    return connection.status if connection else "not_connected"
