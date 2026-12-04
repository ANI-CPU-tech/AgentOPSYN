import hashlib
import json
import logging
import uuid

from django.db import connection, transaction
from django.utils import timezone

from .models import AuditEntry

logger = logging.getLogger(__name__)

GENESIS = "0" * 64
_SECRET_WORDS = ("token", "secret", "password", "authorization", "api_key", "apikey",
                 "credential", "cookie", "private_key")
_MAX_TEXT = 500


def redact(value, depth=0):
    """Hide secret-looking fields and shorten long text before it is stored."""
    if depth > 6:
        return "[too deep]"
    if isinstance(value, dict):
        return {
            str(k)[:100]: "[hidden]"
            if any(w in str(k).lower().replace("-", "_") for w in _SECRET_WORDS)
            else redact(v, depth + 1)
            for k, v in list(value.items())[:50]
        }
    if isinstance(value, (list, tuple)):
        return [redact(v, depth + 1) for v in value[:50]]
    if isinstance(value, str):
        # Postgres cannot store the NUL character in JSON.
        value = value.replace("\x00", "")
        return value if len(value) <= _MAX_TEXT else value[:_MAX_TEXT] + "…"
    return value


def _hash(entry: AuditEntry) -> str:
    body = {
        "org_id": str(entry.org_id),
        "sequence": entry.sequence,
        "call_id": str(entry.call_id),
        "event": entry.event,
        "actor_id": str(entry.actor_id) if entry.actor_id else None,
        "actor_email": entry.actor_email,
        "server_id": str(entry.server_id) if entry.server_id else None,
        "server_name": entry.server_name,
        "tool_name": entry.tool_name,
        "risk_tier": entry.risk_tier,
        "detail": entry.detail,
        "created_at": entry.created_at.isoformat(),
        "previous_hash": entry.previous_hash,
    }
    raw = json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(raw.encode()).hexdigest()


@transaction.atomic
def record(event, user, server=None, tool=None, call_id=None, detail=None):
    org_id = user.org_id
    # One writer per organization at a time keeps the chain in order.
    lock_key = uuid.UUID(str(org_id)).int & 0x7FFFFFFFFFFFFFFF
    with connection.cursor() as cursor:
        cursor.execute("SELECT pg_advisory_xact_lock(%s)", [lock_key])
    last = AuditEntry.objects.filter(org_id=org_id).order_by("-sequence").first()
    # Round-trip through JSON so the hash sees exactly what is stored.
    safe_detail = json.loads(json.dumps(redact(detail or {}), default=str))
    entry = AuditEntry(
        org_id=org_id,
        sequence=last.sequence + 1 if last else 1,
        call_id=call_id or uuid.uuid4(),
        event=event,
        actor_id=user.id,
        actor_email=user.email,
        server_id=server.id if server else None,
        server_name=server.name if server else "",
        tool_name=tool.name if tool else "",
        risk_tier=tool.risk_tier if tool else None,
        detail=safe_detail,
        created_at=timezone.now(),
        previous_hash=last.hash if last else GENESIS,
    )
    entry.hash = _hash(entry)
    entry.save(force_insert=True)

    def anchor():
        from . import audit_anchor

        audit_anchor.append(entry)

    # If the surrounding transaction rolls back, no anchor line should remain.
    transaction.on_commit(anchor)
    return entry


def verify_chain(org_id):
    """Returns (ok, entries checked, first bad sequence or None)."""
    previous, expected = GENESIS, 1
    checked = 0
    entries = AuditEntry.objects.filter(org_id=org_id).order_by("sequence")
    for entry in entries.iterator(chunk_size=500):
        if (
            entry.sequence != expected
            or entry.previous_hash != previous
            or entry.hash != _hash(entry)
        ):
            return False, checked, entry.sequence
        previous, expected, checked = entry.hash, expected + 1, checked + 1
    return True, checked, None
