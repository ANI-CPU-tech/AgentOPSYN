"""Asks OPA if a call may run. Any problem means no."""

import logging

import requests
from django.conf import settings

from .errors import PolicyUnavailable

logger = logging.getLogger(__name__)

DECISIONS = {"allow", "deny", "needs_approval"}


def decide(data: dict) -> tuple[str, str]:
    try:
        response = requests.post(
            f"{settings.OPA_URL}/v1/data/agentopsyn/gateway/decision",
            json={"input": data},
            timeout=3,
        )
        response.raise_for_status()
        result = response.json()["result"]
        decision, reason = result["decision"], result["reason"]
        if decision not in DECISIONS or not isinstance(reason, str):
            raise ValueError("unexpected decision")
    except (requests.RequestException, ValueError, KeyError, TypeError) as exc:
        logger.error("Policy check failed: %s", type(exc).__name__)
        raise PolicyUnavailable(
            "The safety policy is not available, so nothing was run."
        ) from None
    return decision, reason
