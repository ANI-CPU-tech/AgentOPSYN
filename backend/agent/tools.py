"""Which tools the AI may see, and how their text is kept small."""

import json
import re
from dataclasses import dataclass
from functools import lru_cache

from gateway import service
from gateway.models import McpServer, McpTool, ToolGrant
from knowledge.retriever import cosine_similarity, encode_query
from knowledge.tasks import ModelNotReady

MAX_TOOLS = 10
MAX_TOOL_CHARS = 6_000
MAX_ONE_TOOL_CHARS = 2_000


@dataclass
class UsableTool:
    name: str  # The name the AI uses.
    tool: McpTool
    user: object  # Whose sign-in is used.
    ask: bool = False  # The person must allow it in the chat first (D19).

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
    """Tools for one step. Reads the person has not allowed come back with ask=True.

    Only a person who asked a question can allow tools in the chat, so alerts
    use only what an admin allowed for everyone.
    """
    found, names = [], set()
    asker = run.trigger == "question" and run.user_id is not None
    servers = McpServer.objects.filter(org_id=run.org_id, is_enabled=True)
    for server in servers.select_related("alert_user"):
        user = actor_for(run, server)
        if user is None:
            continue
        tools = McpTool.objects.filter(server=server, status__in=("new", "reviewed"))
        granted = set()
        if read_only and asker:
            granted = {
                (tool_id, mark)
                for tool_id, mark in ToolGrant.objects.filter(
                    org_id=run.org_id, user=user, tool__server=server
                ).values_list("tool_id", "fingerprint")
            }
        for tool in tools.select_related("server"):
            if not service.offerable(tool):
                continue
            company = tool.allowed and service.is_read_only(tool)
            if read_only:
                if company:
                    ask = False
                elif asker and service.can_ask(tool):
                    ask = (tool.pk, tool.fingerprint) not in granted
                else:
                    continue
            else:
                # Reads belong to the investigation, not to suggested changes.
                if company or service.can_ask(tool):
                    continue
                # An alert has nobody who asked, so it suggests only changes an
                # admin allowed for everyone.
                if not asker and not tool.allowed:
                    continue
                ask = False
            name = re.sub(r"[^A-Za-z0-9_-]+", "_", f"{server.name}_{tool.name}")[:60]
            while name in names:
                name = f"{name[:56]}_{len(names)}"
            names.add(name)
            found.append(UsableTool(name, tool, user, ask))
    return found


@lru_cache(maxsize=2000)
def _tool_vector(fingerprint, text):
    return tuple(encode_query(text))


def _words(text):
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def choose(tools: list[UsableTool], question: str) -> list[UsableTool]:
    """The tools closest to the question, small enough for one request."""
    total = sum(len(json.dumps(item.as_function())) for item in tools)
    # Rank whenever not every tool fits; otherwise the first tools in the
    # database fill the space and the one the question needs is left out.
    if len(tools) > MAX_TOOLS or total > MAX_TOOL_CHARS:

        def describe(item):
            words = item.tool.name.replace("_", " ")
            return f"{item.tool.server.name} {words}. {_clip(item.tool.description, 300)}"

        try:
            wanted = encode_query(question)

            def closeness(item):
                vector = _tool_vector(item.tool.fingerprint, describe(item))
                return cosine_similarity(wanted, vector)

        except ModelNotReady:
            # Shared words until the search model is loaded. A word found in
            # few tools, such as "repositories", counts more than "list".
            asked = _words(question)
            found = {id(item): _words(describe(item)) for item in tools}
            seen_in = {}
            for words in found.values():
                for word in words & asked:
                    seen_in[word] = seen_in.get(word, 0) + 1

            def closeness(item):
                words = found[id(item)]
                weight = sum(1 / seen_in[w] for w in words & asked)
                return weight / (len(words) or 1) ** 0.5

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
        small = _allow_null(_compact(schema, texts))
        if len(json.dumps(small)) <= MAX_ONE_TOOL_CHARS:
            break
    return small


def _allow_null(small):
    """Some models fill optional inputs with null, and the AI service then refuses
    the whole reply. Accept null here; graph._arguments drops it before the call."""
    small.setdefault("type", "object")
    small.setdefault("properties", {})
    required = set(small.get("required") or [])
    for name, prop in small["properties"].items():
        if name in required or not isinstance(prop, dict):
            continue
        kind = prop.get("type")
        if isinstance(kind, str) and kind != "null":
            prop["type"] = [kind, "null"]
        elif isinstance(kind, list) and "null" not in kind:
            prop["type"] = [*kind, "null"]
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
