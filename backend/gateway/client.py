"""Talks to MCP servers. No permission checks here: callers use service.py."""

from dataclasses import dataclass, field
from typing import Any

import anyio
import httpx2
from asgiref.sync import async_to_sync
from mcp import Client
from mcp.client.streamable_http import streamable_http_client
from mcp.types import Implementation

from .errors import GatewayError, NeedsSignIn, ServerUnavailable
from .net import GuardedTransport, make_client, timeout_seconds

MAX_TOOLS = 500
MAX_PAGES = 20
MAX_RESULT_CHARS = 100_000


@dataclass
class ToolInfo:
    name: str
    title: str
    description: str
    input_schema: dict
    output_schema: Any
    annotations: dict


@dataclass
class ToolResult:
    is_error: bool
    content: list = field(default_factory=list)
    structured: Any = None
    truncated: bool = False


def _tool_info(tool) -> ToolInfo:
    hints = tool.annotations
    return ToolInfo(
        name=tool.name,
        title=tool.title or "",
        description=tool.description or "",
        input_schema=tool.input_schema or {},
        output_schema=tool.output_schema,
        annotations=hints.model_dump(exclude_none=True) if hints else {},
    )


async def _list_all(client) -> list[ToolInfo]:
    tools, cursor = [], None
    for _ in range(MAX_PAGES):
        page = await client.list_tools(cursor=cursor)
        tools += [_tool_info(t) for t in page.tools]
        cursor = page.next_cursor
        if len(tools) > MAX_TOOLS:
            break
        if not cursor:
            return tools
    raise GatewayError("This server offers too many tools.", code="too_many_tools")


def _limit_result(result) -> ToolResult:
    """Keep text only, up to a size limit. The text is untrusted."""
    out = ToolResult(is_error=bool(result.is_error))
    left = MAX_RESULT_CHARS
    for block in result.content or []:
        if block.type == "text":
            text = block.text[:left]
            out.truncated = out.truncated or len(block.text) > left
            left -= len(text)
            out.content.append({"type": "text", "text": text})
        else:
            out.content.append({"type": block.type, "text": "[not shown]"})
        if len(out.content) >= 100:
            out.truncated = True
            break
    structured = result.structured_content
    if structured is not None:
        if len(str(structured)) <= MAX_RESULT_CHARS:
            out.structured = structured
        else:
            out.truncated = True
    return out


def _leaf_errors(exc):
    if isinstance(exc, BaseExceptionGroup):
        for inner in exc.exceptions:
            yield from _leaf_errors(inner)
    else:
        yield exc


async def _session(url, token, work, label="The server"):
    transport = GuardedTransport()
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    seconds = timeout_seconds()
    try:
        with anyio.fail_after(seconds):
            async with make_client(transport, headers) as http:
                stream = streamable_http_client(
                    url, http_client=http, max_sse_event_size=4_000_000
                )
                async with Client(
                    stream,
                    client_info=Implementation(name="RunWISE", version="1.0"),
                    read_timeout_seconds=seconds,
                    cache=None,
                ) as client:
                    return await work(client)
    except Exception as exc:
        # Our own errors and user cancellation pass through unchanged.
        for leaf in _leaf_errors(exc):
            if isinstance(leaf, GatewayError):
                raise leaf from None
        if transport.last_auth_error == 401:
            raise NeedsSignIn("Sign in to this server again.") from None
        if transport.last_auth_error == 403:
            raise ServerUnavailable(
                f"{label} refused this request. Your account may lack permission.",
                code="forbidden_by_server",
            ) from None
        # 3.5: say who was slow and for how long, not a vague failure.
        if any(
            isinstance(leaf, (TimeoutError, httpx2.TimeoutException))
            for leaf in _leaf_errors(exc)
        ):
            raise ServerUnavailable(
                f"{label} did not answer within {seconds} seconds.",
                code="server_timeout",
            ) from None
        raise ServerUnavailable(f"{label} could not complete the request.") from exc


def list_tools(url, token, label="The server") -> list[ToolInfo]:
    return async_to_sync(_session)(url, token, _list_all, label)


def call_tool(
    url, token, name, arguments, check_tool, label="The server", tools=None
) -> ToolResult:
    """`check_tool(ToolInfo | None)` runs on the listed tool just before the call.

    `tools` (3.8) lets a caller reuse a listing: a filled list is used as is,
    an empty one is filled with the server's listing.

    A failure after the call was sent raises code "result_unknown": the server
    may have done it, so the caller must check before sending it again (2.1).
    """
    sent = False

    async def work(client):
        nonlocal sent
        if not tools:
            listed = await _list_all(client)
            if tools is not None:
                tools[:] = listed
        else:
            listed = tools
        live = next((t for t in listed if t.name == name), None)
        check_tool(live)
        schemas = getattr(client.session, "_tool_output_schemas", None)
        if live is not None and isinstance(schemas, dict) and name not in schemas:
            # shortcut: private SDK cache; without it the SDK lists tools again to check the result.
            schemas[name] = live.output_schema
        sent = True
        return _limit_result(await client.call_tool(name, arguments))

    try:
        return async_to_sync(_session)(url, token, work, label)
    except ServerUnavailable as exc:
        if not sent:
            raise
        raise ServerUnavailable(
            f"{exc} The request was sent, so it may have run.",
            code="result_unknown",
        ) from None
