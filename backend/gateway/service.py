"""The one door for every tool call."""

import hashlib
import json
import logging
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
from .models import McpConnection, McpTool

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
    return len(_with_token(user, server, lambda t: client.list_tools(server.url, t)))


def sync_tools(user, server):
    """Read the server's tools. New or changed tools stay off until reviewed."""
    if not server.is_enabled:
        raise NotAllowed("This server is turned off.")
    live = _with_token(user, server, lambda t: client.list_tools(server.url, t))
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
                continue
            elif tool.status == "new":
                pass
            else:
                tool.status, tool.allowed = "changed", False
                counts["changed"] += 1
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


def decide(user, tool, read_only=False) -> tuple[str, str]:
    server = tool.server
    return policy.decide(
        {
            "read_only": read_only,
            "user": {"role": user.role, "org_id": str(user.org_id)},
            "server": {
                "enabled": server.is_enabled,
                "org_id": str(server.org_id),
            },
            "tool": {
                "allowed": tool.allowed,
                "status": tool.status,
                "risk_tier": tool.risk_tier,
                "destructive_hint": bool(tool.annotations.get("destructive_hint")),
            },
        }
    )


def call_tool(user, tool, arguments, *, read_only=False, run=None) -> client.ToolResult:
    """`read_only` blocks every tool that can change something, whatever the policy."""
    server = tool.server
    if server.org_id != user.org_id:
        raise NotAllowed("This tool is not available.")
    call_id = uuid.uuid4()
    context = {"run": str(run.id), "trigger": run.trigger} if run else {}

    def log(event, **detail):
        audit.record(event, user, server, tool, call_id, {**context, **detail})

    try:
        check_arguments(
            tool, arguments, MAX_AI_ARGUMENT_BYTES if run else MAX_ARGUMENT_BYTES
        )
        if read_only and not is_read_only(tool):
            raise NotAllowed("Only read-only tools may be used here.")
        decision, reason = decide(user, tool, read_only)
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
                "This tool changed since it was reviewed, so it was not run.",
                code="tool_changed",
            )

    try:
        result = client.call_tool(server.url, token, tool.name, arguments, check_tool)
    except GatewayError as exc:
        if changed:
            McpTool.objects.filter(pk=tool.pk, fingerprint=tool.fingerprint).update(
                status="changed", allowed=False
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
