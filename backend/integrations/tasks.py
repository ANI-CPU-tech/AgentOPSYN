import random
from celery import shared_task
from celery.utils.log import get_task_logger
from django.conf import settings
import requests
from .crypto import decrypt_credential, encrypt_credential
from .adapters.notion import NotionAdapter
from knowledge.tasks import chunk_and_embed
from .models import Integration, Event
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


@shared_task(bind=True)
def scrape_github_history(
    self, repo_full_name: str, org_id: str, user_id: str, limit: int = 50
):
    """
    Actively fetches recent commits from the GitHub REST API
    and ingests them into the knowledge base using the decrypted org token.
    """
    from integrations.models import Event, Integration
    from accounts.models import Organization
    from .crypto import decrypt_credential

    # ✨ 1. FETCH AND DECRYPT THE TOKEN ✨
    try:
        integration = Integration.objects.get(org_id=org_id, source="github")
        encrypted_token = integration.config.get("token")

        if not encrypted_token:
            logger.error(f"No GitHub token found in config for org {org_id}.")
            return

        real_token = decrypt_credential(encrypted_token)

        if not real_token:
            logger.error(f"Failed to decrypt GitHub token for org {org_id}.")
            return

    except Integration.DoesNotExist:
        logger.error(f"No GitHub integration found for org {org_id}.")
        return

    # ✨ 2. USE THE DECRYPTED TOKEN ✨
    headers = {
        "Authorization": f"Bearer {real_token}",
        "Accept": "application/vnd.github.v3+json",
    }

    url = f"https://api.github.com/repos/{repo_full_name}/commits?per_page={limit}"

    response = requests.get(url, headers=headers, timeout=15)
    if response.status_code != 200:
        logger.error(f"GitHub API failed: {response.text}")
        return

    commits = response.json()
    logger.info(f"Fetched {len(commits)} commits from {repo_full_name}")

    org = Organization.objects.get(id=org_id)
    new_events_count = 0  # 🚀 Track how many are actually new

    # Process each commit into our standard Event format
    for commit in commits:
        sha = commit.get("sha")
        author = commit.get("commit", {}).get("author", {}).get("name", "unknown")
        message = commit.get("commit", {}).get("message", "")
        commit_url = commit.get("html_url", "")
        timestamp = commit.get("commit", {}).get("author", {}).get("date")

        # Check if we already ingested this commit
        idempotency_key = f"github_api_commit:{sha}"
        if Event.objects.filter(
            org=org, idempotency_key=idempotency_key
        ).exists():
            continue

        normalized = {
            "source": "github",
            "event_type": "historical_commit",
            "title": f"Historical Commit by {author}",
            "body": message,
            "actor": author,
            "url": commit_url,
            "timestamp": timestamp,
            "metadata": {"repo": repo_full_name, "sha": sha},
        }

        # Save to database
        event = Event.objects.create(
            idempotency_key=idempotency_key,
            source="github",
            event_type="historical_commit",
            raw_payload=commit,
            normalized_payload=normalized,
            org=org,
        )

        # Send it to the RAG pipeline!
        from knowledge.tasks import chunk_and_embed

        chunk_and_embed.delay(event_id=str(event.id), source_type="event")
        new_events_count += 1

    # ✨ 3. UPDATE THE CLOCK SO THE FRONTEND KNOWS WE SYNCED ✨
    integration.last_synced_at = timezone.now()
    integration.save(update_fields=["last_synced_at"])

    logger.info(
        f"Successfully triggered embedding for {new_events_count} NEW commits in {repo_full_name}."
    )


@shared_task
def sync_all_github_repos():
    """Finds all active GitHub integrations and triggers a scrape for each."""
    from .models import Integration

    github_integrations = Integration.objects.filter(source="github", is_active=True)

    for integration in github_integrations:
        # ✨ SUPPORT THE NEW FRONTEND ARRAY FORMAT ✨
        repos = integration.config.get("repositories", [])

        # Fallback just in case you still have old data in the DB
        if not repos and integration.config.get("repo_full_name"):
            repos = [integration.config.get("repo_full_name")]

        for repo_name in repos:
            scrape_github_history.delay(
                repo_full_name=repo_name,
                org_id=str(integration.org.id),
                user_id="system-scheduler",
                limit=10,  # Smaller limit for periodic syncs
            )


@shared_task(bind=True)
def sync_notion_pages(self, integration_id: str, org_id: str):
    from integrations.models import Integration, Event
    from accounts.models import Organization
    from knowledge.tasks import chunk_and_embed
    import requests
    from django.utils import timezone
    from celery.utils.log import get_task_logger

    logger = get_task_logger(__name__)

    try:
        integration = Integration.objects.get(id=integration_id)
        org = Organization.objects.get(id=org_id)
        db_token = integration.config.get("token", "")

        real_token = decrypt_credential(db_token)
        if not real_token and db_token.startswith(("ntn_", "secret_")):
            # Saved unencrypted by an older version. Encrypt it now.
            real_token = db_token
            integration.config["token"] = encrypt_credential(db_token)
            integration.save(update_fields=["config"])

        if not real_token:
            logger.error(f"Failed to resolve a valid Notion token for org {org_id}.")
            return "Token Resolution Failed"

        # 🚀 2. SET CORRECT HEADERS
        headers = {
            "Authorization": f"Bearer {real_token}",
            "Content-Type": "application/json",
            "Notion-Version": "2022-06-28",  # Current stable version
        }

        # ✨ 3. FETCH PAGES
        search_url = "https://api.notion.com/v1/search"
        payload = {"filter": {"value": "page", "property": "object"}}

        response = requests.post(
            search_url, json=payload, headers=headers, timeout=15
        )

        if response.status_code != 200:
            logger.error(f"Notion API Error: {response.status_code} {response.text}")
            return f"API Error: {response.status_code}"

        pages = response.json().get("results", [])
        new_pages_count = 0

        # ✨ 4. PROCESS AND INGEST EACH PAGE
        for page in pages:
            page_id = page.get("id")
            url = page.get("url", "")
            last_edited_time = page.get("last_edited_time")

            # Extract title safely (Notion nests properties deeply)
            title = "Untitled Page"
            try:
                properties = page.get("properties", {})
                for key, prop in properties.items():
                    if prop.get("type") == "title":
                        title_arr = prop.get("title", [])
                        if title_arr:
                            title = title_arr[0].get("plain_text", "Untitled")
                        break
            except Exception:
                pass

            # 🚀 NEW: Fetch the actual text inside the page!
            page_content = get_notion_page_text(page_id, headers)

            # Create an idempotency key using the last edited time
            # This ensures we only re-embed if the page has actually changed
            idempotency_key = f"notion_page:{page_id}:{last_edited_time}"
            if Event.objects.filter(
            org=org, idempotency_key=idempotency_key
        ).exists():
                continue

            normalized = {
                "source": "notion",
                "event_type": "page_updated",
                "title": f"Notion Page: {title}",
                "body": page_content,  # 🚀 NEW: Feed the actual text to the RAG pipeline
                "actor": "Notion Integration",
                "url": url,
                "timestamp": last_edited_time,
                "metadata": {"page_id": page_id},
            }

            # Save to database
            event = Event.objects.create(
                idempotency_key=idempotency_key,
                source="notion",
                event_type="page_updated",
                raw_payload=page,
                normalized_payload=normalized,
                org=org,
            )

            # Send it to the RAG pipeline!
            chunk_and_embed.delay(event_id=str(event.id), source_type="event")
            new_pages_count += 1

        # 🚀 5. UPDATE TIMESTAMP
        integration.last_synced_at = timezone.now()
        integration.save(update_fields=["last_synced_at"])

        logger.info(
            f"Successfully triggered embedding for {new_pages_count} NEW Notion pages."
        )
        return f"Successfully synced {new_pages_count} new/updated pages out of {len(pages)} total."

    except Exception as e:
        logger.error(f"Notion Sync Crash: {str(e)}")
        return str(e)


def get_notion_page_text(page_id: str, headers: dict) -> str:
    """Fetches the blocks inside a Notion page and extracts the plain text."""
    import requests

    url = f"https://api.notion.com/v1/blocks/{page_id}/children"
    response = requests.get(url, headers=headers, timeout=15)

    if response.status_code != 200:
        return ""

    blocks = response.json().get("results", [])
    text_content = []

    for block in blocks:
        block_type = block.get("type")
        # Notion nests text deeply depending on if it's a paragraph, heading, etc.
        if block_type and isinstance(block.get(block_type), dict):
            rich_text_array = block[block_type].get("rich_text", [])
            for text_obj in rich_text_array:
                text_content.append(text_obj.get("plain_text", ""))

    return "\n".join(text_content)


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
