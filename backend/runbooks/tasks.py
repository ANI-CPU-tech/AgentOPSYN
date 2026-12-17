import hashlib
from celery import shared_task
from celery.utils.log import get_task_logger
from .builder import build_runbook_prompt_from_query, generate_runbook_content
from .duplicate_detector import find_duplicate

logger = get_task_logger(__name__)


@shared_task(bind=True, max_retries=3)
def generate_runbook(self, query_log_id: str):
    """
    Auto-generates a runbook after incident resolution.
    Full timeline: alert → context → action → outcome
    Checks for duplicates via cosine similarity before saving.
    Re-embeds into pgvector within 20s of creation.
    """
    try:
        from agent.models import QueryLog
        from .models import Runbook

        query_log = QueryLog.objects.get(id=query_log_id)
        org = query_log.org
        # A draft from this question is revised; otherwise the published one.
        existing_runbook = (
            Runbook.objects.filter(query_log=query_log, status="draft").first()
            or Runbook.objects.filter(query_log=query_log, is_archived=False).first()
        )
        prompt = build_runbook_prompt_from_query(query_log)
        # Generate runbook content via Llama 3
        content = generate_runbook_content(org.id, prompt)

        if not content:
            logger.error(f"Empty runbook for query {query_log_id}")
            return

        # Compute similarity hash
        content_hash = hashlib.sha256(content.encode()).hexdigest()[:64]

        # Duplicate detection
        duplicate = find_duplicate(content, str(org.id))

        target = existing_runbook or duplicate
        from . import services

        if target is not None and target.status == "draft" and (
            target.query_log_id == query_log.id
        ):
            # Only this question's own unreviewed draft is rewritten in place.
            runbook = services.update_runbook(
                target, content=content, note="Draft regenerated"
            )
        elif target is not None and target.status == "published":
            # 2.7: never overwrite reviewed text. Propose the change as a draft;
            # publishing it makes it the next version of the original.
            logger.info("Proposing an update to runbook %s", target.id)
            runbook = Runbook.objects.create(
                query_log=query_log,
                org=org,
                parent=target,
                title=f"Proposed update: {target.title}"[:500],
                content=content,
                status="draft",
                created_by=query_log.user,
                similarity_hash=content_hash,
            )
        else:
            # Brand new runbook. A person publishes it after review, so an AI
            # draft never becomes searchable knowledge on its own.
            runbook = Runbook.objects.create(
                query_log=query_log,
                org=org,
                title=f"Runbook: {query_log.query_text[:100]}",
                content=content,
                status="draft",
                created_by=query_log.user,
                similarity_hash=content_hash,
            )

        logger.info(f"Runbook {runbook.id} saved (v{runbook.version})")

        # Re-embed into pgvector — target: within 20 seconds
        from knowledge.tasks import chunk_and_embed

        chunk_and_embed.delay(runbook_id=str(runbook.id), source_type="runbook")

    except Exception as exc:
        logger.error(f"generate_runbook failed for incident {query_log_id}: {exc}")
        raise self.retry(exc=exc, countdown=15)
