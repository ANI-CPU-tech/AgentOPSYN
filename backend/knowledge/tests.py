import threading
import uuid
from unittest import mock

import numpy as np
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from accounts.models import Organization, User
from integrations.models import Event
from runbooks.models import Runbook

from . import benchmarks, retriever, tasks
from .models import Embedding


class FakeModel:
    def __init__(self):
        self.texts = []

    def encode(self, texts, batch_size=32, show_progress_bar=False):
        self.texts.extend(texts)
        vectors = []
        for text in texts:
            vector = np.zeros(1024, dtype=float)
            vector[0] = 1.0 if "checkout" in text.lower() else 0.0
            vector[1] = 1.0 if "payments" in text.lower() else 0.0
            vector[2] = 1.0
            vectors.append(vector)
        return np.array(vectors)


class EmbeddingTaskTests(TestCase):
    def setUp(self):
        self.org = Organization.objects.create(name="One", slug="one")
        self.model = FakeModel()
        patcher = mock.patch.object(tasks, "get_model", return_value=self.model)
        patcher.start()
        self.addCleanup(patcher.stop)

    def event(self, text):
        return Event.objects.create(
            org=self.org,
            idempotency_key=str(uuid.uuid4()),
            source="notion",
            event_type="manual_ingest",
            raw_payload={},
            normalized_payload={"title": "Doc", "body": text},
        )

    def test_event_gets_1024_number_vectors_and_is_marked_done(self):
        event = self.event("checkout is slow")
        tasks.chunk_and_embed.run(event_id=str(event.id), source_type="event")
        event.refresh_from_db()
        self.assertEqual(event.embedding_status, "done")
        rows = Embedding.objects.filter(event=event)
        self.assertGreaterEqual(rows.count(), 1)
        self.assertEqual(len(rows.first().embedding_v2), 1024)
        self.assertIn("bge-m3", rows.first().embedding_model)

    def test_embedding_waits_for_the_model_without_holding_a_worker(self):
        event = self.event("checkout is slow")
        with mock.patch.object(
            tasks, "get_model", side_effect=tasks.ModelNotReady
        ), mock.patch.object(
            tasks.chunk_and_embed, "retry", side_effect=RuntimeError("retry")
        ) as retry:
            with self.assertRaisesMessage(RuntimeError, "retry"):
                tasks.chunk_and_embed.run(event_id=str(event.id), source_type="event")
        self.assertEqual(retry.call_args.kwargs["countdown"], 60)
        event.refresh_from_db()
        self.assertEqual(event.embedding_status, "pending")
        self.assertFalse(Embedding.objects.filter(event=event).exists())

    def test_runbook_is_indexed_with_its_title(self):
        runbook = Runbook.objects.create(
            org=self.org,
            title="Checkout restart",
            content="Restart the checkout deployment.",
            status="published",
        )
        tasks.chunk_and_embed.run(runbook_id=str(runbook.id), source_type="runbook")
        self.assertTrue(
            Embedding.objects.filter(runbook=runbook).exists()
        )
        self.assertTrue(
            any("Checkout restart" in text for text in self.model.texts)
        )

    def test_reindex_replaces_old_chunks(self):
        runbook = Runbook.objects.create(
            org=self.org, title="Checkout", content="Old text.", status="published"
        )
        tasks.chunk_and_embed.run(runbook_id=str(runbook.id), source_type="runbook")
        first = Embedding.objects.filter(runbook=runbook).count()
        runbook.content = "New text about checkout."
        runbook.save()
        tasks.chunk_and_embed.run(runbook_id=str(runbook.id), source_type="runbook")
        self.assertEqual(Embedding.objects.filter(runbook=runbook).count(), first)
        self.assertEqual(
            list(
                Embedding.objects.filter(runbook=runbook).values_list(
                    "context_chunk", flat=True
                )
            ),
            ["Checkout\n\nNew text about checkout."],
        )


class HybridSearchTests(TestCase):
    def setUp(self):
        self.org = Organization.objects.create(name="One", slug="one")
        self.other = Organization.objects.create(name="Two", slug="two")
        self.published = Runbook.objects.create(
            org=self.org,
            title="Checkout pods not ready",
            content="Check the checkout deployment and its readiness probe.",
            status="published",
        )
        self.draft = Runbook.objects.create(
            org=self.org,
            title="Checkout secret draft",
            content="Checkout draft advice that nobody reviewed.",
            status="draft",
        )
        self.vector = [1.0] + [0.0] * 1023
        Embedding.objects.create(
            org=self.org,
            runbook=self.published,
            context_chunk="Checkout pods not ready after deploy. Readiness probe.",
            embedding_v2=self.vector,
            embedding_model="BAAI/bge-m3",
            chunk_index=0,
        )
        Embedding.objects.create(
            org=self.org,
            runbook=self.draft,
            context_chunk="Checkout draft advice that nobody reviewed.",
            embedding_v2=self.vector,
            embedding_model="BAAI/bge-m3",
            chunk_index=0,
        )

    def test_keyword_search_finds_the_published_runbook(self):
        with mock.patch.object(retriever, "encode_query", side_effect=RuntimeError):
            result = retriever.hybrid_search(
                "checkout pods", str(self.org.id), top_k=5
            )
        self.assertTrue(result["results"])
        self.assertEqual(result["results"][0]["runbook_id"], str(self.published.id))
        self.assertFalse(result["gap_detected"])

    def test_drafts_and_other_companies_are_not_returned(self):
        with mock.patch.object(retriever, "encode_query", side_effect=RuntimeError):
            result = retriever.hybrid_search(
                "checkout draft", str(self.org.id), top_k=10
            )
        ids = [item.get("runbook_id") for item in result["results"]]
        self.assertNotIn(str(self.draft.id), ids)
        with mock.patch.object(retriever, "encode_query", side_effect=RuntimeError):
            other = retriever.hybrid_search(
                "checkout", str(self.other.id), top_k=10
            )
        self.assertEqual(other["results"], [])

    def test_hybrid_keeps_a_keyword_only_runbook(self):
        Embedding.objects.create(
            org=self.org,
            runbook=self.published,
            context_chunk="payments webhook timeout",
            embedding_v2=None,
            chunk_index=1,
        )
        with mock.patch.object(retriever, "encode_query", side_effect=RuntimeError):
            result = retriever.hybrid_search("webhook timeout", str(self.org.id))
        self.assertTrue(result["results"])
        self.assertEqual(result["keyword_candidates"], 1)

    def test_search_does_not_wait_for_the_model_download(self):
        started = threading.Event()
        release = threading.Event()

        def slow_load(name):
            started.set()
            release.wait(5)
            return mock.Mock()

        with mock.patch.object(tasks, "_model", None), mock.patch.object(
            tasks, "_loader", None
        ), mock.patch.object(tasks, "SentenceTransformer", side_effect=slow_load):
            result = retriever.hybrid_search("checkout pods", str(self.org.id))
            self.assertTrue(started.wait(5))
            # Keyword results come back while the model is still loading.
            self.assertTrue(result["results"])
            self.assertEqual(result["vector_candidates"], 0)
            with self.assertRaises(tasks.ModelNotReady):
                tasks.get_model(wait=False)
            release.set()
            tasks._loader.join(5)
            self.assertIsNotNone(tasks.get_model(wait=False))

    def test_rrf_prefers_a_result_near_the_top_of_both_lists(self):
        scores = retriever.reciprocal_rank_fusion(["a", "b", "c"], ["b", "c"], k=60)
        self.assertGreater(scores["b"], scores["a"])
        self.assertGreater(scores["b"], scores["c"])


class BenchmarkTests(TestCase):
    def test_a_perfect_search_scores_one(self):
        def search(query, top_k=5):
            return {"results": [{"content": " ".join(BENCHMARKS_FOR(query))}]}

        def BENCHMARKS_FOR(query):
            for case in benchmarks.BENCHMARKS:
                if case["query"] == query:
                    return case["expect"]
            return []

        self.assertEqual(benchmarks.score(search, benchmarks.BENCHMARKS), 1.0)

    def test_an_empty_search_scores_zero(self):
        self.assertEqual(
            benchmarks.score(lambda q, top_k=5: {"results": []}, benchmarks.BENCHMARKS),
            0.0,
        )


@override_settings(EMBEDDING_DIMENSIONS=1024)
class ManualIngestTests(TestCase):
    def setUp(self):
        self.org = Organization.objects.create(name="One", slug="one")
        self.user = User.objects.create_user(
            email="one@one.test", password="pw", org=self.org
        )
        patcher = mock.patch("knowledge.views.chunk_and_embed")
        self.task = patcher.start()
        self.addCleanup(patcher.stop)

    def api(self):
        client = APIClient()
        client.force_authenticate(self.user)
        return client

    def test_saving_the_same_document_twice_keeps_one_copy(self):
        body = {"text": "The checkout runbook body.", "label": "checkout"}
        first = self.api().post("/api/embeddings/ingest/", body, format="json")
        second = self.api().post("/api/embeddings/ingest/", body, format="json")
        self.assertEqual(first.status_code, 202)
        self.assertEqual(second.status_code, 202)
        self.assertEqual(Event.objects.count(), 1)
        self.task.delay.assert_called()
