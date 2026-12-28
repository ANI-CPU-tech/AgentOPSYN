"""The only way to call the AI model. Every call is counted and limited."""

import logging
import os
import re
import time
from datetime import timedelta
from decimal import Decimal
from types import SimpleNamespace

from django.conf import settings
from django.db.models import Sum
from django.utils import timezone

from .models import LlmUsage

logger = logging.getLogger(__name__)

MAX_ATTEMPTS = 4
MAX_REPLY_TOKENS = 4000
# Groq's words when the model wrote a bad tool call or reply. Asking again helps.
BAD_REPLY = (
    "did not call a tool",
    "tool_use_failed",
    "failed to call a function",
    "not in request.tools",
    "tool call validation failed",
    "json_validate_failed",
    "failed to generate json",
    "does not match the expected schema",
    # gpt-oss on Groq sometimes writes a reply Groq cannot parse.
    "parsing failed",
    "could not be parsed",
)


class AgentStop(Exception):
    """Ends a run. The message is safe to show to the person."""


class LimitReached(AgentStop):
    """No more AI calls for this run, but what we already know can still be shown."""


def _litellm():
    # Slow to import, and the web server does not need it.
    os.environ.setdefault("LITELLM_LOCAL_MODEL_COST_MAP", "True")
    import litellm

    litellm.telemetry = False
    logging.getLogger("LiteLLM").setLevel(logging.WARNING)
    litellm.suppress_debug_info = True
    if getattr(settings, "LANGFUSE_PUBLIC_KEY", "") and getattr(
        settings, "LANGFUSE_SECRET_KEY", ""
    ):
        try:
            import langfuse  # noqa: F401
        except ImportError:
            logger.warning(
                "Langfuse keys are set but the langfuse package is not installed."
            )
        else:
            litellm.success_callback = ["langfuse"]
            litellm.failure_callback = ["langfuse"]
    return litellm


def _totals(usage):
    sums = usage.aggregate(
        a=Sum("prompt_tokens"), b=Sum("completion_tokens"), c=Sum("cost_usd")
    )
    return (sums["a"] or 0) + (sums["b"] or 0), sums["c"] or Decimal(0)


def check_org_limits(org_id):
    since = timezone.now() - timedelta(days=1)
    tokens, cost = _totals(LlmUsage.objects.filter(org_id=org_id, created_at__gte=since))
    if (
        tokens >= settings.AI_ORG_DAILY_MAX_TOKENS
        or cost >= settings.AI_ORG_DAILY_MAX_COST_USD
    ):
        raise LimitReached("Your organization reached its AI limit for the last 24 hours.")


def is_configured():
    return bool(settings.AI_API_KEY or settings.AI_API_BASE)


def _check_run_limits(run):
    tokens, cost = _totals(LlmUsage.objects.filter(run=run))
    if tokens >= settings.AI_RUN_MAX_TOKENS or cost >= settings.AI_RUN_MAX_COST_USD:
        raise LimitReached("This question reached its AI usage limit.")


def _retry_wait(exc, attempt):
    headers = getattr(getattr(exc, "response", None), "headers", None) or {}
    try:
        return float(headers.get("retry-after"))
    except (TypeError, ValueError):
        pass
    found = re.search(r"try again in (?:(\d+)m)?([\d.]+)s", str(exc))
    if found:
        return int(found[1] or 0) * 60 + float(found[2])
    return 2.0**attempt


def complete(
    org_id,
    messages,
    *,
    run=None,
    tools=None,
    schema=None,
    max_tokens=800,
    seconds_left=lambda: 60.0,
    on_wait=lambda seconds: None,
):
    """Returns the model's message. Raises AgentStop when it cannot."""
    if not is_configured():
        raise AgentStop("The AI model is not set up. Add GROQ_API_KEY to backend/.env.")
    litellm = _litellm()
    extra = {}
    if tools:
        extra.update(tools=tools, tool_choice="required")
    if schema:
        extra["response_format"] = {
            "type": "json_schema",
            "json_schema": {"name": "reply", "strict": True, "schema": schema},
        }
    if "gpt-oss" in settings.AI_MODEL:
        extra["reasoning_effort"] = "low"
    else:
        # Other models may think at length first. A reply that is cut off is
        # paid for twice and can use up the whole question's limit.
        max_tokens = min(max_tokens * 2, MAX_REPLY_TOKENS)
        if settings.AI_MODEL.startswith("openrouter/"):
            # Not off: without any thinking the model suggested made-up changes.
            extra["extra_body"] = {"reasoning": {"effort": "low"}}
    grown = False

    for attempt in range(1, MAX_ATTEMPTS + 1):
        check_org_limits(org_id)
        if run is not None:
            _check_run_limits(run)
        left = seconds_left()
        if left <= 1:
            raise LimitReached("This took too long.")
        try:
            from backend.observability import span

            with span(
                "ai.complete",
                **{
                    "ai.model": settings.AI_MODEL,
                    "ai.attempt": attempt,
                    "run.id": str(run.pk) if run is not None else "",
                },
            ):
                reply = litellm.completion(
                    model=settings.AI_MODEL,
                    api_key=settings.AI_API_KEY,
                    api_base=settings.AI_API_BASE,
                    messages=messages,
                    max_tokens=max_tokens,
                    temperature=0.1,
                    timeout=min(settings.AI_REQUEST_TIMEOUT_SECONDS, left),
                    num_retries=0,
                    drop_params=True,
                    **extra,
                )
                _save_usage(litellm, org_id, run, reply)
            choice = reply.choices[0]
            message = choice.message
            cut = getattr(choice, "finish_reason", None) == "length"
            empty = not (message.content or "").strip() and not getattr(
                message, "tool_calls", None
            )
            if (cut or empty) and not grown and attempt < MAX_ATTEMPTS:
                # Reasoning tokens count towards max_tokens, so a long answer can
                # be cut off or come back empty. Ask once more with more room.
                grown = True
                max_tokens = min(max_tokens * 2, MAX_REPLY_TOKENS)
                continue
            return message
        except litellm.RateLimitError as exc:
            # A waiting time longer than we have means the daily limit is used up.
            wait = _retry_wait(exc, attempt) + 0.5
            if "request too large" in str(exc).lower():
                raise AgentStop("This question needs more text than the AI model accepts.")
            if attempt == MAX_ATTEMPTS or wait > min(seconds_left() - 5, 70):
                raise LimitReached("The AI service is busy or its limit is used up. Try again later.")
            on_wait(wait)
            time.sleep(wait)
        except litellm.AuthenticationError:
            logger.error("AI model refused our key")
            raise AgentStop("The AI service refused our key. An admin must check it.") from None
        except litellm.BadRequestError as exc:
            text = str(exc).lower()
            if "did not call a tool" in text and attempt >= 2:
                return SimpleNamespace(content="", tool_calls=None)  # It wants no tool.
            if not any(words in text for words in BAD_REPLY) or attempt >= 3:
                logger.error("AI model refused the request: %s", _error_code(exc))
                raise LimitReached("The AI model could not process this request.") from None
            # Sending the same request again gets the same bad reply, so say
            # what was wrong. The reason names only our tools and inputs.
            messages = [
                *messages,
                {
                    "role": "user",
                    "content": f"Your last reply was refused: {_refusal(exc)} "
                    "Reply again. Call only tools from the list, with inputs that "
                    "match their schema, or call finish.",
                },
            ]
        except (
            litellm.Timeout,
            litellm.APIConnectionError,
            litellm.InternalServerError,
            litellm.ServiceUnavailableError,
            litellm.APIError,
        ) as exc:
            logger.warning("AI call failed: %s", type(exc).__name__)
            if attempt == MAX_ATTEMPTS:
                raise LimitReached("Could not reach the AI service. Try again.") from None
            time.sleep(min(2.0**attempt, max(seconds_left() - 1, 0)))
    raise LimitReached("The AI model could not process this request.")


def _refusal(exc):
    """The AI service's reason for refusing a reply, short, without the prompt."""
    text = str(exc)
    found = re.search(r"(tool call validation failed:.*|did not call a tool.*|"
                      r"failed to call a function.*|json_validate_failed.*)", text,
                      re.IGNORECASE | re.DOTALL)
    return (found[1] if found else "the reply did not match the request.")[:300]


def _error_code(exc):
    """Only the code: the full error can repeat the prompt."""
    found = re.search(r'"code"\s*:\s*"([\w-]{1,60})"', str(exc))
    return found[1] if found else type(exc).__name__


def _save_usage(litellm, org_id, run, reply):
    usage = getattr(reply, "usage", None)
    try:
        # Groq's reply leaves out "groq/", so the price is found with our own name.
        prices = litellm.cost_per_token(
            model=settings.AI_MODEL,
            prompt_tokens=getattr(usage, "prompt_tokens", 0) or 0,
            completion_tokens=getattr(usage, "completion_tokens", 0) or 0,
        )
        cost = sum(Decimal(str(p)) for p in prices)
    except Exception:  # No price is known, for example for our own vLLM server.
        logger.warning("No price is known for this AI model; only tokens are limited.")
        cost = Decimal(0)
    LlmUsage.objects.create(
        org_id=org_id,
        run=run,
        model=settings.AI_MODEL[:100],
        prompt_tokens=getattr(usage, "prompt_tokens", 0) or 0,
        completion_tokens=getattr(usage, "completion_tokens", 0) or 0,
        cost_usd=round(cost, 8),
    )
