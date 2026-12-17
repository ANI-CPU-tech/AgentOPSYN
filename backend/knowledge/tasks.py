import threading

from celery import shared_task
from celery.utils.log import get_task_logger
from django.conf import settings
from django.db import transaction
from sentence_transformers import SentenceTransformer

from .chunker import chunk_text, extract_text_from_event
from .models import Embedding

logger = get_task_logger(__name__)

# Load model once at module level — reused across all Celery tasks in this worker.
_model = None
_model_lock = threading.Lock()  # Held for the whole (slow) load.
_loader_lock = threading.Lock()  # Only guards starting the background load.
_loader = None
# How many minutes an embedding waits for the first model download.
MODEL_WAIT_RETRIES = 180


class ModelNotReady(Exception):
    """The search model is still downloading or loading."""


def _load():
    global _model
    with _model_lock:
        if _model is None:
            name = getattr(settings, "EMBEDDING_MODEL", "BAAI/bge-m3")
            logger.info("Loading embedding model %s (first time)...", name)
            _model = SentenceTransformer(name)
    return _model


def _load_in_background():
    try:
        _load()
    except Exception:
        logger.exception("Could not load the embedding model")


class RemoteModel:
    """6.2: the one shared copy of the search model, in the `embedder` service."""

    def encode(self, texts, batch_size=16, show_progress_bar=False, **_):
        import numpy as np
        import requests

        try:
            reply = requests.post(
                f"{settings.EMBEDDING_URL}/embed",
                json={"texts": list(texts), "batch_size": batch_size},
                timeout=settings.EMBEDDING_TIMEOUT_SECONDS,
            )
        except requests.RequestException as exc:
            raise ModelNotReady("The search service is not answering.") from exc
        if reply.status_code == 503:
            raise ModelNotReady("The search model is still loading.")
        reply.raise_for_status()
        return np.array(reply.json()["vectors"], dtype=float)


def get_model(wait: bool = True) -> SentenceTransformer:
    """The search model. With wait=False, never blocks: the first download is
    about 2 GB, so web requests and AI steps start it in the background and
    raise ModelNotReady until it is loaded."""
    global _loader
    if settings.EMBEDDING_URL:
        return RemoteModel()
    if _model is not None:
        return _model
    if wait:
        return _load()
    with _loader_lock:
        if _model is None and (_loader is None or not _loader.is_alive()):
            _loader = threading.Thread(
                target=_load_in_background, name="embedding-model", daemon=True
            )
            _loader.start()
    if _model is None:
        raise ModelNotReady("The search model is still loading.")
    return _model


def _source(source_type, event_id, runbook_id):
    if source_type == "event":
        from integrations.models import Event

        obj = Event.objects.get(id=event_id)
        text = extract_text_from_event(obj.normalized_payload)
        return obj, obj.org, text, {"event": obj}, ""

    if source_type == "runbook":
        from runbooks.models import Runbook

        obj = Runbook.objects.get(id=runbook_id)
        text = f"{obj.title}\n\n{obj.content}"
        return obj, obj.org, text, {"runbook": obj}, ""

    raise ValueError(f"Unknown source type: {source_type}")


def _repo_name(obj, source_type):
    if source_type == "event":
        metadata = obj.normalized_payload.get("metadata", {})
        return str(metadata.get("repo", ""))[:255]
    return ""


def _mark(source_type, obj, status):
    if source_type == "event" and getattr(obj, "embedding_status", None) is not None:
        obj.embedding_status = status
        obj.save(update_fields=["embedding_status"])


@shared_task(bind=True, max_retries=3)
def chunk_and_embed(
    self, event_id: str = None, runbook_id: str = None, source_type: str = "event"
):
    """Split one event or runbook, embed every chunk, and store the new vectors."""
    try:
        source_obj, org, raw_text, fk_kwargs, _ = _source(
            source_type, event_id, runbook_id
        )
    except Exception as exc:
        logger.error("Could not fetch %s %s: %s", source_type, event_id or runbook_id, exc)
        raise self.retry(exc=exc, countdown=5)

    reference = event_id or runbook_id
    if not raw_text.strip():
        logger.warning("Empty text for %s %s — skipping", source_type, reference)
        _mark(source_type, source_obj, "done")
        return

    chunks = chunk_text(raw_text)
    if not chunks:
        logger.warning("No chunks produced for %s %s — skipping", source_type, reference)
        _mark(source_type, source_obj, "done")
        return

    try:
        # Never hold a worker thread during the first download: approved
        # actions share these threads. Keyword search works in the meantime.
        model = get_model(wait=False)
    except ModelNotReady as exc:
        raise self.retry(exc=exc, countdown=60, max_retries=MODEL_WAIT_RETRIES)

    try:
        vectors = model.encode(
            chunks,
            batch_size=getattr(settings, "EMBEDDING_BATCH_SIZE", 16),
            show_progress_bar=False,
        )
    except ModelNotReady as exc:
        raise self.retry(exc=exc, countdown=60, max_retries=MODEL_WAIT_RETRIES)
    except Exception as exc:
        logger.error("Embedding failed for %s %s: %s", source_type, reference, exc)
        _mark(source_type, source_obj, "failed")
        raise self.retry(exc=exc, countdown=10)

    dimensions = getattr(settings, "EMBEDDING_DIMENSIONS", 1024)
    rows = []
    for index, (piece, vector) in enumerate(zip(chunks, vectors)):
        values = vector.tolist() if hasattr(vector, "tolist") else list(vector)
        if len(values) != dimensions:
            logger.error(
                "Embedding model returned %s numbers; expected %s",
                len(values),
                dimensions,
            )
            _mark(source_type, source_obj, "failed")
            raise ValueError("The embedding model has the wrong size.")
        rows.append(
            Embedding(
                org=org,
                context_chunk=piece,
                embedding_v2=values,
                embedding_model=getattr(settings, "EMBEDDING_MODEL", "")[:120],
                chunk_index=index,
                checkpoint=True,
                repo_name=_repo_name(source_obj, source_type),
                **fk_kwargs,
            )
        )

    # Replace this source's chunks in one transaction. A failed retry never
    # leaves half of the old text next to half of the new text.
    with transaction.atomic():
        Embedding.objects.filter(**fk_kwargs).delete()
        Embedding.objects.bulk_create(rows, batch_size=100)
        _mark(source_type, source_obj, "done")

    logger.info("Saved %s chunks for %s %s", len(rows), source_type, reference)


REQUEUE_AFTER_MINUTES = 10


@shared_task(ignore_result=True)
def requeue_unembedded():
    """Queue again documents and runbooks that never got their search rows.

    A lost queue message (for example after Redis was recreated) left them
    "pending" for ever, so they were never searchable (1.11). Re-embedding is
    safe: chunk_and_embed replaces a source's rows in one transaction.
    """
    from datetime import timedelta

    from django.core.cache import cache
    from django.utils import timezone

    from integrations.models import Event
    from runbooks.models import Runbook

    old = timezone.now() - timedelta(minutes=REQUEUE_AFTER_MINUTES)
    events = Event.objects.filter(
        embedding_status__in=("pending", "processing"), ingested_at__lt=old
    ).values_list("id", flat=True)[:100]
    runbooks = (
        Runbook.objects.filter(is_archived=False, updated_at__lt=old)
        .exclude(embeddings__isnull=False)
        .values_list("id", flat=True)[:100]
    )
    queued = 0
    for kind, ids in (("event", events), ("runbook", runbooks)):
        for pk in ids:
            # Once an hour at most, so a slow model download is not flooded.
            if not cache.add(f"runwise:requeue:{kind}:{pk}", 1, timeout=3600):
                continue
            key = "event_id" if kind == "event" else "runbook_id"
            chunk_and_embed.delay(**{key: str(pk)}, source_type=kind)
            queued += 1
    if queued:
        logger.info("Queued %s documents again for search", queued)
    return queued
