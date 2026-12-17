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


class EmbeddedSearchTests(TestCase):
    """Real rows in embedding_v2 and the real SQL. Only the model is a stand-in."""

    def setUp(self):
        self.org = Organization.objects.create(name="One", slug="one")
        self.user = User.objects.create_user(
            email="one@one.test", password="pw", org=self.org, role="engineer"
        )
        self.vector = [1.0] + [0.0] * 1023
        self.runbook = Runbook.objects.create(
            org=self.org,
            title="Checkout latency",
            content="Checkout is slow when the redis cache is full.",
            status="published",
        )
        Embedding.objects.create(
            org=self.org,
            runbook=self.runbook,
            context_chunk="Checkout is slow when the redis cache is full.",
            embedding_v2=self.vector,
            embedding_model="BAAI/bge-m3",
            chunk_index=0,
        )

    def loaded(self):
        return mock.patch.object(retriever, "encode_query", return_value=self.vector)

    def loading(self):
        return mock.patch.object(
            retriever, "encode_query", side_effect=tasks.ModelNotReady
        )

    def test_search_works_with_the_model_loaded_and_a_row_embedded(self):
        # 1.1: the raw SQL returns the vector as text such as "[1,0,...]".
        with self.loaded():
            result = retriever.hybrid_search("checkout", str(self.org.id))
        self.assertEqual(result["results"][0]["runbook_id"], str(self.runbook.id))
        self.assertGreater(result["results"][0]["similarity"], 0.9)

    def test_vector_text_is_read_as_numbers(self):
        self.assertEqual(retriever._vector("[0.5,1,-2]"), [0.5, 1.0, -2.0])
        self.assertEqual(retriever._vector(None), None)
        self.assertEqual(retriever._vector(np.array([1.0, 2.0])), [1.0, 2.0])

    def test_a_normal_question_finds_a_document_by_any_word(self):
        # 1.3: "why" and "is" are not in the text; "checkout" and "slow" are.
        with self.loading():
            result = retriever.hybrid_search("Why is checkout slow?", str(self.org.id))
        self.assertEqual(
            [r["runbook_id"] for r in result["results"]], [str(self.runbook.id)]
        )
        self.assertIsNone(result["results"][0]["similarity"])

    def test_more_matching_words_rank_higher(self):
        other = Runbook.objects.create(
            org=self.org, title="Slow builds", content="x", status="published"
        )
        Embedding.objects.create(
            org=self.org,
            runbook=other,
            context_chunk="Builds are slow on Mondays.",
            chunk_index=0,
        )
        with self.loading():
            result = retriever.hybrid_search("Why is checkout slow?", str(self.org.id))
        self.assertEqual(result["results"][0]["runbook_id"], str(self.runbook.id))
        self.assertEqual(len(result["results"]), 2)

    def test_a_question_with_no_shared_word_finds_nothing(self):
        with self.loading():
            result = retriever.hybrid_search(
                "What GitHub account am I logged in as?", str(self.org.id)
            )
        self.assertEqual(result["results"], [])

    def test_runbook_search_api_answers_with_a_row_embedded(self):
        client = APIClient()
        client.force_authenticate(self.user)
        with self.loaded():
            reply = client.post(
                "/api/runbooks/search/", {"query": "checkout slow"}, format="json"
            )
        self.assertEqual(reply.status_code, 200, reply.data)
        self.assertEqual(reply.data["results"][0]["title"], "Checkout latency")


class RequeueTests(TestCase):
    """1.11: a document whose queue message was lost is queued again."""

    def setUp(self):
        from django.core.cache import cache

        cache.clear()
        self.org = Organization.objects.create(name="One", slug="one")

    def test_old_pending_document_and_unindexed_runbook_are_queued_again(self):
        from datetime import timedelta

        from django.utils import timezone

        event = Event.objects.create(
            org=self.org,
            idempotency_key="k",
            source="notion",
            event_type="manual_ingest",
            raw_payload={},
            normalized_payload={"title": "Doc", "body": "checkout"},
            embedding_status="pending",
        )
        fresh = Event.objects.create(
            org=self.org,
            idempotency_key="k2",
            source="notion",
            event_type="manual_ingest",
            raw_payload={},
            normalized_payload={"title": "Doc", "body": "x"},
            embedding_status="pending",
        )
        runbook = Runbook.objects.create(org=self.org, title="T", content="C", status="published")
        old = timezone.now() - timedelta(minutes=30)
        Event.objects.filter(pk=event.pk).update(ingested_at=old)
        Runbook.objects.filter(pk=runbook.pk).update(updated_at=old)
        with mock.patch.object(tasks.chunk_and_embed, "delay") as delay:
            self.assertEqual(tasks.requeue_unembedded(), 2)
            self.assertEqual(tasks.requeue_unembedded(), 0)  # Not again within the hour.
        queued = {tuple(sorted(c.kwargs.items())) for c in delay.call_args_list}
        self.assertIn((("event_id", str(event.id)), ("source_type", "event")), queued)
        self.assertIn((("runbook_id", str(runbook.id)), ("source_type", "runbook")), queued)
        self.assertNotIn(str(fresh.id), str(queued))


class DocumentTests(TestCase):
    def setUp(self):
        from rest_framework.test import APIClient

        from accounts.models import Organization, User

        org = Organization.objects.create(name="D", slug="docs-d")
        self.engineer = User.objects.create_user(email="e@d.test", password="pw", org=org, role="engineer")
        self.viewer = User.objects.create_user(email="v@d.test", password="pw", org=org, role="viewer")
        self.client_for = lambda user: (lambda c: (c.force_authenticate(user), c)[1])(APIClient())

    def test_saving_a_document_again_replaces_it(self):
        # 4.6: before, an edit kept the old copy too.
        from integrations.models import Event

        api = self.client_for(self.engineer)
        with mock.patch("knowledge.views.chunk_and_embed.delay"):
            first = api.post("/api/embeddings/ingest/", {"label": "Deploy guide", "text": "v1"})
            second = api.post("/api/embeddings/ingest/", {"label": "Deploy guide", "text": "v2"})
        self.assertEqual((first.status_code, second.status_code), (202, 202))
        self.assertEqual(Event.objects.filter(event_type="manual_ingest").count(), 1)
        self.assertEqual(Event.objects.get().raw_payload["text"], "v2")
        docs = self.client_for(self.viewer).get("/api/knowledge/documents/").data
        self.assertEqual([(d["label"], d["searchable"]) for d in docs], [("Deploy guide", False)])
        self.assertEqual(
            self.client_for(self.viewer).delete(f"/api/knowledge/documents/{docs[0]['id']}/").status_code, 403
        )
        self.assertEqual(api.delete(f"/api/knowledge/documents/{docs[0]['id']}/").status_code, 204)

    def test_viewers_cannot_add_company_knowledge(self):
        reply = self.client_for(self.viewer).post("/api/embeddings/ingest/", {"label": "x", "text": "y"})
        self.assertEqual(reply.status_code, 403)

    def test_bad_input_is_a_400_not_a_500(self):
        # 4.7
        api = self.client_for(self.engineer)
        self.assertEqual(api.post("/api/embeddings/search/", {"query": "x", "top_k": "abc"}, format="json").status_code, 400)
        self.assertEqual(api.post("/api/runbooks/", {"title": 123, "content": ["a"]}, format="json").status_code, 400)
        self.assertEqual(api.post("/api/runbooks/search/", {"query": 5}, format="json").status_code, 400)
        with mock.patch("runbooks.views._embed"):
            self.assertEqual(api.post("/api/runbooks/", {"title": 123, "content": "ok"}, format="json").status_code, 201)


class RemoteModelTests(TestCase):
    """6.2: web, worker and agent ask the one embedder service."""

    @override_settings(EMBEDDING_URL="http://embedder.test:8001")
    def test_remote_model_is_used_when_configured(self):
        reply = mock.Mock(status_code=200)
        reply.json.return_value = {"vectors": [[0.1, 0.2]]}
        with mock.patch("requests.post", return_value=reply) as post:
            vectors = tasks.get_model(wait=False).encode(["hi"])
        self.assertEqual(vectors.shape, (1, 2))
        self.assertEqual(post.call_args.args[0], "http://embedder.test:8001/embed")
        self.assertIsNone(tasks._model)  # No local copy was loaded.

    @override_settings(EMBEDDING_URL="http://embedder.test:8001")
    def test_unreachable_or_loading_service_means_not_ready(self):
        import requests

        with mock.patch("requests.post", side_effect=requests.ConnectionError()):
            with self.assertRaises(tasks.ModelNotReady):
                retriever.encode_query("hi")
        with mock.patch("requests.post", return_value=mock.Mock(status_code=503)):
            with self.assertRaises(tasks.ModelNotReady):
                retriever.encode_query("hi")
