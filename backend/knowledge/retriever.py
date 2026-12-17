"""Find knowledge by meaning and by exact words, then re-rank (Stage 4).

bge-m3 vectors live in `embedding_v2` (1,024 numbers). The old 768-number
`embedding` column is left untouched for existing rows (D18). Keyword search
works even before a runbook has been embedded, so a new fix is searchable at
once; the vector part improves as the worker catches up.
"""

import json
import logging
import math
from typing import List

import numpy as np
from django.conf import settings
from django.db import connection

from .models import Embedding

logger = logging.getLogger(__name__)

CONFIDENCE_THRESHOLD = 0.30
ENTROPY_THRESHOLD = 5.0
MMR_LAMBDA = 0.7


def encode_query(query: str) -> list:
    """Raises ModelNotReady instead of waiting for a first-time download."""
    from .tasks import get_model

    model = get_model(wait=False)
    vector = model.encode([query])[0]
    return vector.tolist() if hasattr(vector, "tolist") else list(vector)


def cosine_similarity(a: list, b: list) -> float:
    a, b = np.array(a, dtype=float), np.array(b, dtype=float)
    if a.shape != b.shape:
        return 0.0
    denom = np.linalg.norm(a) * np.linalg.norm(b)
    return float(np.dot(a, b) / denom) if denom > 0 else 0.0


def reciprocal_rank_fusion(
    vector_ids: List[str], keyword_ids: List[str], k: int | None = None
) -> dict:
    """Combine two ranked lists. A result near the top of either list wins."""
    k = k if k is not None else getattr(settings, "KNOWLEDGE_RRF_K", 60)
    scores = {}
    for rank, item in enumerate(vector_ids, start=1):
        scores[item] = scores.get(item, 0.0) + 1.0 / (k + rank)
    for rank, item in enumerate(keyword_ids, start=1):
        scores[item] = scores.get(item, 0.0) + 1.0 / (k + rank)
    return scores


def mmr_rerank(
    query_vector: list, candidates: list, top_k: int = 5, lambda_: float = MMR_LAMBDA
) -> list:
    """Balance relevance with variety so one runbook does not fill every slot."""
    if not candidates:
        return []

    selected = []
    remaining = list(candidates)
    while remaining and len(selected) < top_k:
        scored = []
        for candidate in remaining:
            vector = candidate.get("vector")
            if vector is None:
                # Keyword-only candidates keep their fusion order at the end.
                scored.append((0.0, candidate))
                continue
            relevance = cosine_similarity(query_vector, vector)
            redundancy = (
                max(
                    cosine_similarity(vector, other["vector"])
                    for other in selected
                    if other.get("vector") is not None
                )
                if any(other.get("vector") is not None for other in selected)
                else 0.0
            )
            scored.append((lambda_ * relevance - (1 - lambda_) * redundancy, candidate))
        best = max(scored, key=lambda pair: pair[0])
        selected.append(best[1])
        remaining.remove(best[1])
    return selected


def shannon_entropy(vectors: list) -> float:
    if not vectors or len(vectors) < 2:
        return 0.0
    sims = []
    for i in range(len(vectors)):
        for j in range(i + 1, len(vectors)):
            sims.append(cosine_similarity(vectors[i], vectors[j]))
    if not sims:
        return 0.0
    total = sum(sims) or 1.0
    probs = [s / total for s in sims]
    return -sum(p * math.log2(p) for p in probs if p > 0)


def _runbook_filter(repo_name):
    # Drafts are not given to the AI until a person publishes them.
    sql = "AND (e.runbook_id IS NULL OR r.status = 'published')"
    params = []
    if repo_name:
        sql += " AND (e.repo_name = %s OR e.repo_name = '')"
        params.append(repo_name)
    return sql, params


def _vector_candidates(query_vector, org_id, limit, repo_name):
    filt, params = _runbook_filter(repo_name)
    with connection.cursor() as cursor:
        cursor.execute(
            f"""
            SELECT e.id, e.context_chunk, e.chunk_index, e.event_id, e.runbook_id,
                   e.embedding_v2, 1 - (e.embedding_v2 <=> %s::vector) AS similarity
            FROM knowledge_embedding e
            LEFT JOIN runbooks_runbook r ON r.id = e.runbook_id
            WHERE e.org_id = %s AND e.embedding_v2 IS NOT NULL
            {filt}
            ORDER BY e.embedding_v2 <=> %s::vector
            LIMIT %s
            """,
            [query_vector, org_id, *params, query_vector, limit],
        )
        return cursor.fetchall()


def _keyword_candidates(query, org_id, limit, repo_name):
    """Documents that share any meaningful word with the query, best first.

    English stemming drops words such as "why" and "is", and matching any word
    (not every word) lets a normal question find a document. Ranking still
    puts documents that share more words first.
    """
    filt, params = _runbook_filter(repo_name)
    with connection.cursor() as cursor:
        cursor.execute(
            f"""
            WITH q AS (
                SELECT replace(
                    plainto_tsquery('english', %s)::text, '&', '|'
                )::tsquery AS query
            )
            SELECT e.id, e.context_chunk, e.chunk_index, e.event_id, e.runbook_id,
                   e.embedding_v2,
                   ts_rank_cd(to_tsvector('english', e.context_chunk), q.query)
                       AS rank
            FROM knowledge_embedding e
            CROSS JOIN q
            LEFT JOIN runbooks_runbook r ON r.id = e.runbook_id
            WHERE e.org_id = %s
              AND to_tsvector('english', e.context_chunk) @@ q.query
            {filt}
            ORDER BY rank DESC
            LIMIT %s
            """,
            [query, org_id, *params, limit],
        )
        return cursor.fetchall()


def _vector(value):
    # Raw SQL returns pgvector values as text such as "[0.1,0.2]".
    if value is None:
        return None
    return json.loads(value) if isinstance(value, str) else [float(v) for v in value]


def _row(row, similarity=None):
    return {
        "id": str(row[0]),
        "content": row[1],
        "chunk_index": row[2],
        "event_id": str(row[3]) if row[3] else None,
        "runbook_id": str(row[4]) if row[4] else None,
        "vector": _vector(row[5]),
        "similarity": float(similarity) if similarity is not None else None,
    }


def hybrid_search(
    query: str, org_id: str, top_k: int = 10, repo_name: str = ""
) -> dict:
    """Vector + keyword candidates, fused by rank, then re-ranked with MMR."""
    vector_limit = int(getattr(settings, "KNOWLEDGE_VECTOR_CANDIDATES", 50))
    keyword_limit = int(getattr(settings, "KNOWLEDGE_KEYWORD_CANDIDATES", 50))
    query_vector = None
    from .tasks import ModelNotReady

    try:
        query_vector = encode_query(query)
    except ModelNotReady:
        logger.info("Search model not loaded yet; using keywords only")
    except Exception:
        # Keyword search still works if the model is not downloaded yet.
        logger.exception("Could not encode the search query; using keywords only")

    vector_rows = []
    if query_vector is not None:
        vector_rows = _vector_candidates(
            query_vector, org_id, max(top_k, vector_limit), repo_name
        )
    keyword_rows = _keyword_candidates(
        query, org_id, max(top_k, keyword_limit), repo_name
    )

    candidates = {}
    vector_ids = []
    keyword_ids = []
    for position, row in enumerate(vector_rows, start=1):
        item = _row(row, row[6])
        item["vector_rank"] = position
        item["keyword_rank"] = None
        candidates[item["id"]] = item
        vector_ids.append(item["id"])
    for position, row in enumerate(keyword_rows, start=1):
        item = candidates.get(str(row[0]))
        if item is None:
            item = _row(row)
            item["vector_rank"] = None
            candidates[item["id"]] = item
        item["keyword_rank"] = position
        item.setdefault("similarity", None)
        keyword_ids.append(item["id"])

    fused = reciprocal_rank_fusion(vector_ids, keyword_ids)
    merged = list(candidates.values())
    for item in merged:
        item["rrf"] = round(fused.get(item["id"], 0.0), 8)

    if not merged:
        return {
            "results": [],
            "confidence": 0.0,
            "gap_detected": True,
            "gap_reason": "No knowledge matches this question yet.",
            "vector_candidates": 0,
            "keyword_candidates": 0,
        }

    # Sort by fusion first, then let MMR choose the final order of vector hits.
    merged.sort(key=lambda item: item["rrf"], reverse=True)
    if query_vector is not None and any(item.get("vector") for item in merged):
        merged = mmr_rerank(query_vector, merged, top_k=top_k)
    results = merged[:top_k]

    similarities = [
        item["similarity"] for item in results if item.get("similarity") is not None
    ]
    confidence = round(sum(similarities) / len(similarities), 4) if similarities else 0.0
    vectors = [item["vector"] for item in results if item.get("vector")]
    entropy = shannon_entropy(vectors)
    gap = confidence < CONFIDENCE_THRESHOLD and not keyword_ids
    for item in results:
        item.pop("vector", None)
    return {
        "results": results,
        "confidence": confidence,
        "gap_detected": gap,
        "entropy": round(entropy, 4),
        "threshold": CONFIDENCE_THRESHOLD,
        "vector_candidates": len(vector_ids),
        "keyword_candidates": len(keyword_ids),
    }


def keyword_search(query: str, org_id: str, top_k: int = 10, repo_name: str = "") -> dict:
    """Only exact-word matches. Used as the benchmark baseline."""
    rows = _keyword_candidates(query, org_id, max(top_k, 50), repo_name)
    results = []
    for position, row in enumerate(rows[:top_k], start=1):
        item = _row(row)
        item["keyword_rank"] = position
        item["vector_rank"] = None
        item["rrf"] = round(1.0 / (60 + position), 8)
        item["similarity"] = None
        item.pop("vector", None)
        results.append(item)
    return {
        "results": results,
        "confidence": 0.0,
        "gap_detected": not results,
        "keyword_candidates": len(rows),
        "vector_candidates": 0,
    }


# Old callers used this name. It now runs the better hybrid search.
semantic_search = hybrid_search
