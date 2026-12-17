import random
from celery import shared_task
from celery.utils.log import get_task_logger
from django.conf import settings
import requests
from knowledge.tasks import chunk_and_embed
from .models import Event
from django.utils import timezone

logger = get_task_logger(__name__)

MAX_RETRIES = 3
BASE_DELAY = 1
CAP_DELAY = 32
JITTER = 0.5


def exponential_backoff(retry_number: int) -> float:
    delay = min(CAP_DELAY, BASE_DELAY * (2**retry_number))
    jitter = random.uniform(0, JITTER)
    return delay + jitter


@shared_task(bind=True, max_retries=MAX_RETRIES)
def normalize_and_embed(self, event_id: str):
    """
    Fetches the Event, updates status to processing,
    then hands off to the knowledge app for chunking + embedding.
    Retries with exponential backoff on failure.
    """
    from .models import Event

    try:
        event = Event.objects.get(id=event_id)
    except Event.DoesNotExist:
        logger.error(f"Event {event_id} not found — skipping.")
        return

    event.embedding_status = "processing"
    event.save(update_fields=["embedding_status"])

    try:
        # Hand off to the knowledge app Celery task
        from knowledge.tasks import chunk_and_embed

        chunk_and_embed.delay(event_id=event_id, source_type="event")
        logger.info(f"Dispatched chunk_and_embed for event {event_id}")

    except Exception as exc:
        retry_num = self.request.retries
        delay = exponential_backoff(retry_num)
        logger.warning(
            f"normalize_and_embed failed for {event_id} "
            f"(attempt {retry_num + 1}/{MAX_RETRIES}). "
            f"Retrying in {delay:.1f}s. Error: {exc}"
        )

        event.embedding_status = "failed"
        event.save(update_fields=["embedding_status"])

        raise self.retry(exc=exc, countdown=delay)


def _slack_answer_text(run) -> str:
    """Plain text for Slack, with links to the sources a person can open."""
    if run.status == "done":
        text = (run.answer or "The answer was empty.").strip()
    elif run.status == "waiting_approval":
        text = (
            (run.answer or "").strip()
            + "\n\nA change is waiting for approval on the RunWISE website."
        ).strip()
    else:
        text = run.error or "The question could not be answered."
    links = []
    for source in (run.sources or [])[:8]:
        url = source.get("url")
        if url:
            links.append(f"- {source.get('label', 'Source')}: {url}")
    if links:
        text = text[:2500] + "\n\nSources:\n" + "\n".join(links)
    return text[:3000]


def _post_slack(response_url: str, text: str) -> bool:
    try:
        reply = requests.post(
            response_url,
            json={"response_type": "ephemeral", "text": text},
            timeout=15,
        )
        return reply.status_code < 400
    except requests.RequestException as exc:
        logger.warning("Slack reply failed: %s", type(exc).__name__)
        return False


SLACK_POLL_SECONDS = 3
SLACK_RESPONSE_PREFIX = "https://hooks.slack.com/"


def _slack_polls():
    # Long enough for the slowest allowed run, plus time in the queue.
    return (settings.AI_RUN_MAX_SECONDS + 120) // SLACK_POLL_SECONDS


PERMISSION_POLL_SECONDS = 15


def _asking(run):
    """Pending tool permission requests of a run (3.7)."""
    return list(
        run.tool_requests.filter(status="pending").select_related("tool__server")[:3]
    )


def _permission_text(run, asking):
    names = ", ".join(f"{r.tool.server.name}: {r.tool.name}" for r in asking)
    return (
        f"RunWISE needs your permission to use {names}. Allow it on the website: "
        f"{settings.FRONTEND_URL}/ask?id={run.query_log_id}\n"
        "The answer will be sent here when it is ready."
    )


def _finished_run(task, run_id, told=False):
    """The run once it has an answer, or once it needs the person's permission.
    Otherwise checks again later without holding a worker thread: approved
    actions share these threads."""
    from agent.models import AgentRun

    run = AgentRun.objects.filter(pk=run_id).first()
    if run is None or run.status in AgentRun.FINAL:
        return run
    if run.status == "waiting_approval":
        asking = _asking(run)
        if not asking or not told:
            return run
        # Told already: wait for the person, slowly, up to the permission limit.
        polls = settings.PERMISSION_MAX_HOURS * 3600 // PERMISSION_POLL_SECONDS + 10
        if task.request.retries >= polls:
            return "late"
        raise task.retry(countdown=PERMISSION_POLL_SECONDS, max_retries=polls)
    if task.request.retries >= _slack_polls():
        return "late"
    countdown = PERMISSION_POLL_SECONDS if told else SLACK_POLL_SECONDS
    raise task.retry(countdown=countdown, max_retries=_slack_polls())


LATE = "This is taking longer than usual. Open RunWISE to see the answer."


def _reply_text(task, run, told, again):
    """The text to send now, after scheduling the later answer if needed."""
    if run == "late":
        return LATE
    asking = _asking(run) if run.status == "waiting_approval" else []
    if asking and not told:
        again()
        return _permission_text(run, asking)
    return _slack_answer_text(run)


@shared_task(bind=True)
def post_slack_answer(self, run_id: str, response_url: str, told: bool = False):
    """Send one run's answer back to the Slack command that asked."""
    # The address comes from a signed Slack request; still never post elsewhere.
    if not response_url.startswith(SLACK_RESPONSE_PREFIX):
        logger.warning("Refusing a Slack reply address outside Slack.")
        return False
    run = _finished_run(self, run_id, told)
    if run is None:
        return False
    text = _reply_text(
        self, run, told,
        lambda: post_slack_answer.apply_async(
            (run_id, response_url), {"told": True}, countdown=PERMISSION_POLL_SECONDS
        ),
    )
    return _post_slack(response_url, text)


@shared_task(bind=True)
def post_slack_channel_answer(
    self, run_id: str, channel: str, thread_ts: str = "", slack_user: str = "",
    told: bool = False,
):
    """Post one run's answer in the channel that asked."""
    run = _finished_run(self, run_id, told)
    if run is None:
        return False
    text = _reply_text(
        self, run, told,
        lambda: post_slack_channel_answer.apply_async(
            (run_id, channel, thread_ts, slack_user), {"told": True},
            countdown=PERMISSION_POLL_SECONDS,
        ),
    )
    return post_slack_message(channel, text, thread_ts, slack_user)


@shared_task
def post_slack_message(channel: str, text: str, thread_ts: str = "", slack_user: str = ""):
    """Post a bot message. With `slack_user`, only that person sees it (4.4):
    a mention's answer may hold their private tool data."""
    token = getattr(settings, "SLACK_BOT_TOKEN", "")
    if not token:
        logger.warning("SLACK_BOT_TOKEN is not set; cannot answer in Slack.")
        return False
    body = {"channel": channel, "text": text[:3000]}
    if thread_ts:
        body["thread_ts"] = thread_ts
    method = "chat.postMessage"
    if slack_user:
        body["user"] = slack_user
        method = "chat.postEphemeral"
    try:
        response = requests.post(
            f"https://slack.com/api/{method}",
            json=body,
            headers={"Authorization": f"Bearer {token}"},
            timeout=15,
        )
        data = response.json()
        if response.status_code >= 400 or not data.get("ok"):
            logger.warning("Slack refused the message: %s", data.get("error", "unknown"))
            return False
        return True
    except (requests.RequestException, ValueError) as exc:
        logger.warning("Slack message failed: %s", type(exc).__name__)
        return False
