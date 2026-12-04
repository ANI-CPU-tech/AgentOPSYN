"""Keeps hostile text from moving between tools (S18).

Tool results are untrusted. A deployment name or ticket key may be copied from
one, but only when its key says it is an identifier and its value is a plain
name. Free text that appeared in a tool result never becomes an input to a
different tool.
"""

import re

MAX_STRING = 500
# Arguments that are meant to name a thing. Their values must still be plain.
IDENTIFIER_KEYS = {
    "service",
    "deployment",
    "namespace",
    "replicas",
    "revision",
    "project",
    "project_key",
    "issue_key",
    "issue",
    "channel",
    "repository",
    "repo",
    "owner",
    "environment",
}
IDENTIFIER = re.compile(r"^[A-Za-z0-9#@][A-Za-z0-9._:/#@-]{0,199}$")
SUSPICIOUS = re.compile(
    r"(ignore\s+(all\s+)?(previous|above)|system\s+prompt|developer\s+message|"
    r"you\s+are\s+now|approve\s+this|run\s+this\s+(command|tool)|"
    r"<\s*/?\s*(system|assistant|data)\b|https?://|```)",
    re.IGNORECASE,
)


def _walk(value, path=()):
    if isinstance(value, dict):
        for key, inner in value.items():
            yield from _walk(inner, path + (str(key),))
    elif isinstance(value, list):
        for index, inner in enumerate(value):
            yield from _walk(inner, path + (str(index),))
    else:
        yield path, value


def _tainted(value, findings):
    """True when this exact text came out of a tool or knowledge result."""
    if not isinstance(value, str) or len(value) < 3:
        return False
    for finding in findings or []:
        text = finding.get("text") or ""
        if value in text:
            return True
    return False


def screen_arguments(arguments, findings, question="") -> str | None:
    """Why these arguments may not be proposed, or None.

    `question` is the person's own text, which is trusted for this purpose.
    """
    for path, value in _walk(arguments):
        if isinstance(value, str):
            if "\x00" in value or any(ord(c) < 32 and c not in "\n\t" for c in value):
                return "An input contains control characters."
            if len(value) > MAX_STRING:
                return "An input is too long for a safe change."
            if SUSPICIOUS.search(value):
                return "An input looks like an instruction, not a value."
        if not isinstance(value, str) or value in question:
            continue
        key = path[-1].lower() if path else ""
        if _tainted(value, findings):
            if key not in IDENTIFIER_KEYS:
                return "An input copied text from another system."
            if not IDENTIFIER.match(value):
                return "An input copied an unsafe name from another system."
    return None
