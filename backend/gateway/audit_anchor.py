"""A tamper check that lives outside the database (S16).

The audit table already has a hash chain. A database owner could rewrite the
whole chain, so after every entry we also append a keyed line to a file outside
the database. If the database is rewritten, the last line no longer matches.
"""

import fcntl
import hashlib
import hmac
import json
import logging
import os
import uuid

from django.conf import settings

logger = logging.getLogger(__name__)


def _enabled() -> bool:
    return bool(getattr(settings, "AUDIT_ANCHOR_DIR", ""))


def _key() -> bytes:
    # A dedicated key is best. SECRET_KEY is still a secret the database owner
    # does not have when the database is separate.
    value = getattr(settings, "AUDIT_ANCHOR_KEY", "") or settings.SECRET_KEY
    return value.encode()


def _path(org_id) -> str:
    return os.path.join(str(settings.AUDIT_ANCHOR_DIR), f"{org_id}.jsonl")


def _mac(org_id, sequence, entry_hash) -> str:
    body = f"{org_id}:{sequence}:{entry_hash}".encode()
    return hmac.new(_key(), body, hashlib.sha256).hexdigest()


def append(entry):
    """Append one line after the database accepted the entry."""
    if not _enabled():
        return
    os.makedirs(settings.AUDIT_ANCHOR_DIR, exist_ok=True)
    line = json.dumps(
        {
            "org_id": str(entry.org_id),
            "sequence": entry.sequence,
            "hash": entry.hash,
            "mac": _mac(entry.org_id, entry.sequence, entry.hash),
        },
        sort_keys=True,
        separators=(",", ":"),
    )
    path = _path(entry.org_id)
    with open(path, "a", encoding="utf-8") as handle:
        fcntl.flock(handle, fcntl.LOCK_EX)
        try:
            handle.write(line + "\n")
            handle.flush()
            os.fsync(handle.fileno())
        finally:
            fcntl.flock(handle, fcntl.LOCK_UN)


def verify(org_id, database_last_hash=None, database_count=None):
    """Returns (ok, detail, anchored lines)."""
    if not _enabled():
        return True, "Anchoring is off.", 0
    path = _path(org_id)
    if not os.path.exists(path):
        if database_last_hash:
            return False, "No anchor file exists for this organization.", 0
        return True, "Nothing has been recorded yet.", 0

    items = []
    with open(path, encoding="utf-8") as handle:
        fcntl.flock(handle, fcntl.LOCK_SH)
        try:
            for number, line in enumerate(handle, start=1):
                try:
                    item = json.loads(line)
                except ValueError:
                    return False, f"Anchor line {number} is not valid JSON.", len(items)
                try:
                    sequence = int(item["sequence"])
                    stored = str(item["hash"])
                    org = str(item["org_id"])
                except (KeyError, TypeError, ValueError):
                    return False, f"Anchor line {number} is incomplete.", len(items)
                if org != str(org_id):
                    return False, f"Anchor line {number} belongs to another company.", len(items)
                if item.get("mac") != _mac(org_id, sequence, stored):
                    return False, f"Anchor line {number} has a bad signature.", len(items)
                items.append((sequence, stored))
        finally:
            fcntl.flock(handle, fcntl.LOCK_UN)

    # Two requests can commit close together, so the file order may not match
    # the sequence order. The keyed MACs still prove each line is ours.
    items.sort()
    previous = 0
    last = None
    for sequence, stored in items:
        if sequence != previous + 1:
            return False, f"The anchor breaks the sequence at {sequence}.", len(items)
        previous = sequence
        last = stored
    count = len(items)

    if database_last_hash and last != database_last_hash:
        return False, "The database's last hash does not match the anchor.", count
    if database_count is not None and database_count != count:
        return False, "The database has a different number of entries than the anchor.", count
    return True, "The anchor matches the database.", count


def verify_all():
    from .models import AuditEntry

    results = []
    org_ids = (
        AuditEntry.objects.order_by()
        .values_list("org_id", flat=True)
        .distinct()
    )
    for org_id in org_ids:
        last = (
            AuditEntry.objects.filter(org_id=org_id)
            .order_by("-sequence")
            .values_list("hash", flat=True)
            .first()
        )
        count = AuditEntry.objects.filter(org_id=org_id).count()
        ok, detail, lines = verify(org_id, last, count)
        results.append(
            {
                "org_id": str(uuid.UUID(str(org_id))),
                "ok": ok,
                "detail": detail,
                "lines": lines,
            }
        )
    return results
