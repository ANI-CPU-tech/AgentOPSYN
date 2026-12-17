from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import serializers, status
from rest_framework.permissions import IsAuthenticated

import hashlib

from accounts.permissions import IsAdminOrEngineer

from .retriever import semantic_search
from .tasks import chunk_and_embed
from .models import Embedding
from .serializers import EmbeddingSerializer


class SearchSerializer(serializers.Serializer):
    query = serializers.CharField(max_length=4000, trim_whitespace=True)
    top_k = serializers.IntegerField(min_value=1, max_value=20, default=5)


class DocumentSerializer(serializers.Serializer):
    label = serializers.CharField(max_length=200, trim_whitespace=True)
    text = serializers.CharField(max_length=500_000, trim_whitespace=True)


def _manual_documents(org):
    from integrations.models import Event

    return Event.objects.filter(org=org, event_type="manual_ingest")


class SemanticSearchView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        data = SearchSerializer(data=request.data)  # 4.7: never a 500 on bad input
        data.is_valid(raise_exception=True)
        result = semantic_search(
            query=data.validated_data["query"],
            org_id=str(request.user.org_id),
            top_k=data.validated_data["top_k"],
        )
        return Response(result, status=status.HTTP_200_OK)


class ManualIngestView(APIView):
    """Add or update one company document, by name (4.6).

    Saving the same name again replaces the old text, so the AI never reads
    two versions. Engineers and admins only.
    """

    permission_classes = [IsAdminOrEngineer]

    def post(self, request):
        data = DocumentSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        label = data.validated_data["label"]
        text = data.validated_data["text"].replace("\x00", "")
        key = "manual:" + hashlib.sha256(
            f"{request.user.org_id}:{label}".encode()
        ).hexdigest()
        from integrations.models import Event

        event, created = Event.objects.update_or_create(
            org=request.user.org,
            idempotency_key=key,
            defaults={
                "source": "notion",  # treat manual ingests as notion-like docs
                "event_type": "manual_ingest",
                "raw_payload": {"text": text, "label": label},
                "normalized_payload": {
                    "source": "notion",
                    "event_type": "manual_ingest",
                    "title": label,
                    "body": text,
                    "actor": str(request.user.id),
                    "url": "",
                    "timestamp": None,
                    "metadata": {},
                },
                "embedding_status": "pending",
            },
        )
        chunk_and_embed.delay(event_id=str(event.id), source_type="event")
        return Response(
            {
                "detail": "Ingestion started." if created else "Updated.",
                "event_id": str(event.id),
            },
            status=status.HTTP_202_ACCEPTED,
        )


class DocumentListView(APIView):
    """Company documents and whether each one is searchable yet (4.6)."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        from django.db.models import Count

        docs = (
            _manual_documents(request.user.org)
            .annotate(chunks=Count("embeddings"))
            .order_by("-ingested_at")[:200]
        )
        return Response(
            [
                {
                    "id": str(d.id),
                    "label": (d.raw_payload or {}).get("label", ""),
                    "characters": len((d.raw_payload or {}).get("text", "")),
                    "status": d.embedding_status,
                    "searchable": d.embedding_status == "done" and d.chunks > 0,
                    "added_at": d.ingested_at,
                }
                for d in docs
            ]
        )


class DocumentDetailView(APIView):
    permission_classes = [IsAdminOrEngineer]

    def delete(self, request, pk):
        doc = _manual_documents(request.user.org).filter(pk=pk).first()
        if doc is None:
            return Response(status=status.HTTP_404_NOT_FOUND)
        doc.delete()  # Its search chunks go with it.
        return Response(status=status.HTTP_204_NO_CONTENT)
