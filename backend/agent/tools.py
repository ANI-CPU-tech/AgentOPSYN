"""Which tools the AI may see, and how their text is kept small."""

import json
import re
from dataclasses import dataclass
from functools import lru_cache
from itertools import zip_longest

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


def _singular(text):
    return {w.rstrip("s") for w in _words(text.replace("_", " "))}


def _by_closeness(tools, question):
    def describe(item):
        words = item.tool.name.replace("_", " ")
        return f"{item.tool.server.name} {words}. {_clip(item.tool.description, 300)}"

    try:
        wanted = encode_query(question)
        said = _singular(question)

        def closeness(item):
            vector = _tool_vector(item.tool.fingerprint, describe(item))
            # "list the latest commits" names list_commits, not get_commit.
            name = _singular(item.tool.name)
            named = len(name & said) / (len(name) or 1)
            return cosine_similarity(wanted, vector) + 0.1 * named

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
    return sorted(
        tools,
        key=lambda i: closeness(i)
        + (0.1 if not i.tool.input_schema.get("properties") else 0),
        reverse=True,
    )


def _share(ranked, question):
    """A question that names several connectors ("check GitHub, then post in
    Slack") gets the best tools of each in turn, or one part's tools fill the
    space. Each connector is ranked by the part of the question that names it."""
    by_name = {}
    for item in ranked:
        by_name.setdefault(item.tool.server.name, []).append(item)

    def naming(name, parts):
        return [p for p in parts if re.search(rf"\b{re.escape(name)}\b", p, re.I)]

    named = [n for n in by_name if naming(n, [question])]
    if len(named) < 2:
        return ranked
    lines = re.split(r"\n+|[.?!]\s+", question)
    # Such as the first line, a few words for the actions needed (graph._wanted).
    shared = [p for p in lines if not any(naming(n, [p]) for n in named)]
    groups = []
    for name in named:
        parts = list(shared)
        for line in naming(name, lines):
            if any(naming(other, [line]) for other in named if other != name):
                parts += naming(name, re.split(r",\s*|\band\b|\bthen\b", line))
            else:
                parts.append(line)
        groups.append(_by_closeness(by_name[name], " ".join(parts) or question))
    turns = [item for turn in zip_longest(*groups) for item in turn if item]
    return turns + [item for item in ranked if item.tool.server.name not in named]


def choose(tools: list[UsableTool], question: str) -> list[UsableTool]:
    """The tools closest to the question, small enough for one request."""
    total = sum(len(json.dumps(item.as_function())) for item in tools)
    # Rank whenever not every tool fits; otherwise the first tools in the
    # database fill the space and the one the question needs is left out.
    if len(tools) > MAX_TOOLS or total > MAX_TOOL_CHARS:

        tools = _share(_by_closeness(tools, question), question)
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
    for name, prop in list(small["properties"].items()):
        if name in required or not isinstance(prop, dict):
            continue
        small["properties"][name] = _nullable(prop)
    return small


def _nullable(prop):
    """The same input rule, with null allowed as well."""
    for key in ("anyOf", "oneOf"):
        if isinstance(prop.get(key), list):
            if {"type": "null"} not in prop[key]:
                prop[key] = [*prop[key], {"type": "null"}]
            return prop
    if "$ref" in prop or "allOf" in prop:
        return {"anyOf": [prop, {"type": "null"}]}
    kind = prop.get("type")
    if isinstance(kind, str) and kind != "null":
        prop["type"] = [kind, "null"]
    elif isinstance(kind, list) and "null" not in kind:
        prop["type"] = [*kind, "null"]
    # A fixed list of values must list null too, or null is still refused.
    if isinstance(prop.get("enum"), list) and None not in prop["enum"]:
        prop["enum"] = [*prop["enum"], None]
    return prop


# Keys that only repeat machine data. They never help an answer.
_NOISE = {
    "node_id",
    "gravatar_id",
    "site_admin",
    "user_view_type",
    "author_association",
    "performed_via_github_app",
    "reactions",
    "_links",
    "active_lock_reason",
}


def _prune(value):
    if isinstance(value, dict):
        out = {}
        for key, inner in value.items():
            # API results repeat many machine-only addresses and IDs.
            if key != "html_url" and key.endswith("_url"):
                continue
            if key in _NOISE:
                continue
            inner = _prune(inner)
            if inner not in (None, "", [], {}):
                out[key] = inner
        return out
    if isinstance(value, list):
        return [_prune(v) for v in value]
    return value


def _dumps(value):
    return json.dumps(value, separators=(",", ":"), ensure_ascii=False)


def _shorten(value, limit):
    """Every text value cut to `limit` characters; the structure stays."""
    if isinstance(value, str):
        return value if len(value) <= limit else value[:limit] + "…"
    if isinstance(value, dict):
        return {k: _shorten(v, limit) for k, v in value.items()}
    if isinstance(value, list):
        return [_shorten(v, limit) for v in value]
    return value


def _matches(value, words):
    return len(words & _words(_dumps(value))) if words else 0


def _main_list(data):
    """The list that holds the results: the value itself, or a key such as items."""
    if isinstance(data, list):
        return None, data
    if isinstance(data, dict):
        lists = [(k, v) for k, v in data.items() if isinstance(v, list) and v]
        if lists:
            return max(lists, key=lambda kv: len(_dumps(kv[1])))
    return None, None


def _fit_json(data, limit, words):
    for size in (600, 300, 150, 80):
        small = _shorten(data, size)
        text = _dumps(small)
        if len(text) <= limit:
            note = "" if size == 600 and small == data else "\n[Long values were shortened.]"
            return text + note if len(text) + len(note) <= limit else text
    small = _shorten(data, 80)
    key, items = _main_list(small)
    if not items:
        return None
    # Keep the items that share most words with the question, in their order.
    order = sorted(range(len(items)), key=lambda i: -_matches(items[i], words))
    keep = set()
    note_room = 120
    for index in order:
        trial = [items[i] for i in sorted(keep | {index})]
        whole = trial if key is None else {**small, key: trial}
        if len(_dumps(whole)) + note_room > limit:
            continue
        keep.add(index)
    if not keep:
        return None
    trial = [items[i] for i in sorted(keep)]
    whole = trial if key is None else {**small, key: trial}
    return (
        _dumps(whole)
        + f"\n[Showing {len(keep)} of {len(items)} items, those closest to the "
        "question. The rest was cut.]"
    )


def _fit_text(text, limit, words):
    """Plain text: the start, then the lines that share most words with the question."""
    note = "\n[Some lines were cut.]"
    room = limit - len(note)
    if room <= 0:
        return text[:limit]
    lines = text.splitlines()
    head, used, rest = [], 0, []
    for index, line in enumerate(lines):
        if used + len(line) + 1 > room // 2:
            rest = list(enumerate(lines))[index:]
            break
        head.append(line)
        used += len(line) + 1
    chosen = []
    for index, line in sorted(rest, key=lambda il: -len(words & _words(il[1]))):
        if not words & _words(line):
            break
        if used + len(line) + 1 > room:
            continue
        chosen.append((index, line))
        used += len(line) + 1
    body = "\n".join(head + [line for _, line in sorted(chosen)])
    if not body:
        body = text[:room]
    return body[:room] + note


def fit(text, limit, question=""):
    """A tool result in at most `limit` characters. JSON keeps its shape and the
    items that match the question; the AI is told what was cut."""
    if len(text) <= limit:
        return text
    words = _words(question) - _COMMON
    try:
        data = json.loads(text)
    except (ValueError, RecursionError):
        data = None
    if isinstance(data, (dict, list)):
        fitted = _fit_json(data, limit, words)
        if fitted is not None and len(fitted) <= limit + 200:
            return fitted
    return _fit_text(text, limit, words)


# Words too common to say which part of a result matters.
_COMMON = {
    "the", "a", "an", "is", "are", "was", "of", "to", "in", "on", "for", "and",
    "or", "my", "me", "i", "what", "why", "how", "when", "who", "which", "did",
    "do", "does", "it", "this", "that", "with", "at", "by", "from", "show",
    "list", "last", "latest", "get", "find", "tell", "about", "be", "can",
}


def result_text(result, limit, question="") -> str:
    """A tool result as short text. It is untrusted."""
    text = "\n".join(b["text"] for b in result.content if b["type"] == "text")
    if not text and result.structured is not None:
        text = json.dumps(result.structured, default=str)
    try:
        text = _dumps(_prune(json.loads(text)))
    except (ValueError, RecursionError):
        pass
    text = text.replace("\x00", "")
    if result.truncated:
        text += "\n[The server's reply was too long and was cut.]"
    return fit(text, limit, question)
