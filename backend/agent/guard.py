"""Keeps hostile text from moving between tools (S18, D31).

Tool results are untrusted. Control characters and text that reads like
instructions to the AI block a suggested change. Other text copied from a tool
or document is kept, but the approver sees a warning naming where it came from.
Plain names (identifier fields, the tool's own choices, branches, paths,
numbers, commit ids) need no warning.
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
# Plain fields that name a place in code. Their values must still be plain.
PLAIN_KEYS = {"branch", "ref", "base", "head", "path", "file", "sha", "commit"}
SUSPICIOUS = re.compile(
    r"(ignore\s+(all\s+)?(previous|above)|system\s+prompt|developer\s+message|"
    r"you\s+are\s+now|approve\s+this|run\s+this\s+(command|tool)|"
    r"<\s*/?\s*(system|assistant|data)\b)",
    re.IGNORECASE,
)
LINK = re.compile(r"https?://", re.IGNORECASE)


def _walk(value, path=()):
    if isinstance(value, dict):
        for key, inner in value.items():
            yield from _walk(inner, path + (str(key),))
    elif isinstance(value, list):
        for index, inner in enumerate(value):
            yield from _walk(inner, path + (str(index),))
    else:
        yield path, value


def _source(value, findings):
    """The finding this exact text came from, or None."""
    if not isinstance(value, str) or len(value) < 3:
        return None
    for finding in findings or []:
        if value in (finding.get("text") or ""):
            return finding
    return None


def _choices(schema, path):
    """Values the tool's own input schema lists for this field."""
    node = schema or {}
    for part in path:
        if part.isdigit():
            node = node.get("items") or {}
        else:
            node = (node.get("properties") or {}).get(part) or {}
    options = list(node.get("enum") or [])
    for branch in (node.get("anyOf") or []) + (node.get("oneOf") or []):
        options += list(branch.get("enum") or [])
    return options


def _warning(path, reason, finding=None):
    item = {"field": ".".join(path), "path": list(path), "reason": reason}
    if finding:
        item["source"] = finding.get("id", "")
        item["source_label"] = finding.get("label", "")
    return item


def screen_arguments(arguments, findings, question="", schema=None):
    """Returns (why the change must be dropped or None, warnings for the approver).

    `question` is the person's own text, which is trusted for this purpose.
    `schema` is the tool's input schema; values it lists are safe choices.
    """
    warnings = []
    for path, value in _walk(arguments):
        if not isinstance(value, str):
            continue
        if any(ord(c) < 32 and c not in "\n\t" for c in value):
            return "An input contains control characters.", []
        if SUSPICIOUS.search(value):
            return "An input looks like an instruction, not a value.", []
        if value in question:
            continue
        key = path[-1].lower() if path else ""
        finding = _source(value, findings)
        plain = IDENTIFIER.match(value) and (
            key in IDENTIFIER_KEYS or key in PLAIN_KEYS or value.isdigit()
        )
        if value in _choices(schema, path) or (plain and not LINK.search(value)):
            continue
        if len(value) > MAX_STRING:
            warnings.append(_warning(path, "Long text. Read it before approving.", finding))
        elif LINK.search(value):
            warnings.append(_warning(path, "Contains a link. Check where it goes.", finding))
        elif "```" in value:
            warnings.append(_warning(path, "Contains a code block.", finding))
        elif finding and key in IDENTIFIER_KEYS:
            warnings.append(_warning(path, "A name copied from another system is not a plain name.", finding))
        elif finding:
            warnings.append(_warning(path, "Copied from another system.", finding))
    return None, warnings


def keep_unchanged(warnings, old_arguments, new_arguments):
    """After an edit, keep warnings only for fields whose value did not change."""

    def at(arguments, path):
        for part in path:
            if isinstance(arguments, list) and part.isdigit() and int(part) < len(arguments):
                arguments = arguments[int(part)]
            elif isinstance(arguments, dict) and part in arguments:
                arguments = arguments[part]
            else:
                return None
        return arguments

    return [
        w for w in warnings or []
        if at(old_arguments, w.get("path", [])) == at(new_arguments, w.get("path", []))
    ]
