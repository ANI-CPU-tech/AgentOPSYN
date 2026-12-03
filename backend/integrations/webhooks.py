"""Provider signature checks for incoming webhooks."""

import hashlib
import hmac
import time

SLACK_MAX_AGE_SECONDS = 300


def _hmac_sha256(secret: str, message: bytes) -> str:
    return hmac.new(secret.encode(), message, hashlib.sha256).hexdigest()


def _same(a: str, b: str) -> bool:
    return hmac.compare_digest(a.encode(), b.encode())


def verify_signature(source: str, secret: str, body: bytes, headers, now=None) -> bool:
    """True only when the request was signed with our secret. Unknown source: False."""
    if not secret:
        return False

    if source == "github":
        expected = "sha256=" + _hmac_sha256(secret, body)
        return _same(headers.get("X-Hub-Signature-256", ""), expected)

    if source == "jira":
        expected = "sha256=" + _hmac_sha256(secret, body)
        return _same(headers.get("X-Hub-Signature", ""), expected)

    if source == "slack":
        timestamp = headers.get("X-Slack-Request-Timestamp", "")
        if not timestamp.isdigit():
            return False
        if abs((now or time.time()) - int(timestamp)) > SLACK_MAX_AGE_SECONDS:
            return False
        expected = "v0=" + _hmac_sha256(secret, f"v0:{timestamp}:".encode() + body)
        return _same(headers.get("X-Slack-Signature", ""), expected)

    if source == "datadog":
        # Datadog does not sign webhooks. It can send a secret in a custom header.
        return _same(headers.get("X-AgentOPSYN-Token", ""), secret)

    return False
