"""Which tools the AI may see, and how their text is kept small."""

import json
import re
from dataclasses import dataclass
from functools import lru_cache

from gateway import service
from gateway.models import McpServer, McpTool
from knowledge.retriever import cosine_similarity, encode_query

MAX_TOOLS = 10
MAX_TOOL_CHARS = 6_000
MAX_ONE_TOOL_CHARS = 2_000


@dataclass
class UsableTool:
    name: str  # The name the AI uses.
    tool: McpTool
    user: object  # Whose sign-in is used.

    def as_function(self):
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": _clip(self.tool.description or self.tool.title, 300),
                "parameters": compact_schema(self.tool.input_schema),
            },
        }


def _clip(text, limit):
    return text if len(text) <= limit else text[: limit - 1] + "…"


def actor_for(run, server):
    """The person whose sign-in this run may use on this server, or None."""
    if run.trigger == "alert":
        user = server.alert_user
        if user is None or user.role != "admin":
            return None
    else:
        user = run.user
    if user is None or not user.is_active or user.org_id != run.org_id:
        return None
    if server.org_id != run.org_id or not server.is_enabled:
        return None
    if service.connection_status(user, server) not in ("connected", "not_needed"):
        return None
    return user


def usable_tools(run, read_only: bool) -> list[UsableTool]:
    found, names = [], set()
    servers = McpServer.objects.filter(org_id=run.org_id, is_enabled=True)
    for server in servers.select_related("alert_user"):
        user = actor_for(run, server)
        if user is None:
            continue
        tools = McpTool.objects.filter(server=server, allowed=True, status="reviewed")
        for tool in tools.select_related("server"):
            if service.is_read_only(tool) != read_only:
                continue
            name = re.sub(r"[^A-Za-z0-9_-]+", "_", f"{server.name}_{tool.name}")[:60]
            while name in names:
                name = f"{name[:56]}_{len(names)}"
            names.add(name)
            found.append(UsableTool(name, tool, user))
    return found


@lru_cache(maxsize=2000)
def _tool_vector(fingerprint, text):
    return tuple(encode_query(text))


def choose(tools: list[UsableTool], question: str) -> list[UsableTool]:
    """The tools closest to the question, small enough for one request."""
    if len(tools) > MAX_TOOLS:
        wanted = encode_query(question)

        def closeness(item):
            words = item.tool.name.replace("_", " ")
            text = f"{item.tool.server.name} {words}. {_clip(item.tool.description, 300)}"
            return cosine_similarity(wanted, _tool_vector(item.tool.fingerprint, text))

        # Tools that need no input are cheap and often find names, such as "who am I".
        tools = sorted(
            tools,
            key=lambda i: closeness(i)
            + (0.1 if not i.tool.input_schema.get("properties") else 0),
            reverse=True,
        )
    chosen, left = [], MAX_TOOL_CHARS
    for item in tools:
        size = len(json.dumps(item.as_function()))
        if size <= min(left, MAX_ONE_TOOL_CHARS + 500):
            chosen.append(item)
            left -= size
        if len(chosen) == MAX_TOOLS:
            break
    return chosen


_KEEP = ("type", "enum", "required", "anyOf", "oneOf", "allOf", "items", "$ref",
         "$defs", "default", "minimum", "maximum", "format")


def _compact(node, texts):
    if isinstance(node, list):
        return [_compact(n, texts) for n in node[:30]]
    if not isinstance(node, dict):
        return node
    out = {}
    for key in _KEEP:
        if key == "$defs" and isinstance(node.get(key), dict):
            out[key] = {k: _compact(v, texts) for k, v in node[key].items()}
        elif key in node:
            out[key] = _compact(node[key], texts)
    if isinstance(node.get("properties"), dict):
        out["properties"] = {
            k: _compact(v, texts) for k, v in node["properties"].items()
        }
    if texts and isinstance(node.get("description"), str):
        out["description"] = _clip(node["description"], texts)
    return out


def compact_schema(schema):
    """Only for the prompt. Inputs are still checked against the full schema."""
    for texts in (120, 50, 0):
        small = _compact(schema, texts)
        if len(json.dumps(small)) <= MAX_ONE_TOOL_CHARS:
            break
    small.setdefault("type", "object")
    small.setdefault("properties", {})
    return small


def _prune(value):
    if isinstance(value, dict):
        out = {}
        for key, inner in value.items():
            # API results repeat many machine-only addresses and IDs.
            if key != "html_url" and key.endswith("_url"):
                continue
            if key in ("node_id", "gravatar_id"):
                continue
            inner = _prune(inner)
            if inner not in (None, "", [], {}):
                out[key] = inner
        return out
    if isinstance(value, list):
        return [_prune(v) for v in value]
    return value


def result_text(result, limit) -> str:
    """A tool result as short text. It is untrusted."""
    text = "\n".join(b["text"] for b in result.content if b["type"] == "text")
    if not text and result.structured is not None:
        text = json.dumps(result.structured, default=str)
    try:
        text = json.dumps(
            _prune(json.loads(text)), separators=(",", ":"), ensure_ascii=False
        )
    except (ValueError, RecursionError):
        pass
    text = text.replace("\x00", "")
    cut = len(text) > limit or result.truncated
    return text[:limit] + ("\n[The rest was cut.]" if cut else "")
