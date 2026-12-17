import hashlib
import uuid

from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsAdmin, IsAdminOrEngineer
from knowledge.retriever import hybrid_search

from . import services
from .models import Runbook
from .serializers import RunbookSerializer, RunbookVersionSerializer


def _embed(runbook):
    from knowledge.tasks import chunk_and_embed

    chunk_and_embed.delay(runbook_id=str(runbook.id), source_type="runbook")


class RunbookListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        runbooks = services.visible_runbooks(request.user).filter(
            is_archived=False
        ).order_by("-updated_at")[:50]
        return Response(RunbookSerializer(runbooks, many=True).data)

    def post(self, request):
        """A person can write a runbook. It starts as a draft for review."""
        permission = IsAdminOrEngineer()
        if not permission.has_permission(request, self):
            return Response(status=status.HTTP_403_FORBIDDEN)
        # 4.7: a number or a list is not a 500.
        title = str(request.data.get("title") or "").strip()
        content = str(request.data.get("content") or "").strip()
        if not isinstance(request.data.get("content", ""), str) or not title or not content:
            return Response(
                {"detail": "title and content are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        runbook = Runbook.objects.create(
            org=request.user.org,
            title=title[:500],
            content=content,
            status="draft",
            created_by=request.user,
            similarity_hash=hashlib.sha256(content.encode()).hexdigest()[:64],
        )
        # Drafts are not searchable until published, but indexing now makes
        # publishing instant.
        _embed(runbook)
        return Response(RunbookSerializer(runbook).data, status=status.HTTP_201_CREATED)


class RunbookDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def _get(self, pk, user):
        return (
            services.visible_runbooks(user).filter(pk=pk, is_archived=False).first()
        )

    def get(self, request, pk):
        runbook = self._get(pk, request.user)
        if not runbook:
            return Response(status=status.HTTP_404_NOT_FOUND)
        return Response(RunbookSerializer(runbook).data)

    def put(self, request, pk):
        permission = IsAdminOrEngineer()
        if not permission.has_permission(request, self):
            return Response(status=status.HTTP_403_FORBIDDEN)
        runbook = self._get(pk, request.user)
        if not runbook:
            return Response(status=status.HTTP_404_NOT_FOUND)
        content = request.data.get("content")
        title = request.data.get("title")
        if (content is not None and not isinstance(content, str)) or (
            title is not None and not isinstance(title, (str, int, float))
        ):
            return Response(
                {"detail": "title and content must be text."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if content is None and title is None:
            return Response(
                {"detail": "title or content is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if content is not None and not str(content).strip():
            return Response(
                {"detail": "content cannot be empty."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        runbook = services.update_runbook(
            runbook,
            title=str(title).strip()[:500] if title is not None else None,
            content=str(content) if content is not None else None,
            user=request.user,
            note=str(request.data.get("note", ""))[:300],
        )
        _embed(runbook)
        return Response(RunbookSerializer(runbook).data)

    def delete(self, request, pk):
        permission = IsAdmin()
        if not permission.has_permission(request, self):
            return Response(status=status.HTTP_403_FORBIDDEN)
        runbook = self._get(pk, request.user)
        if not runbook:
            return Response(status=status.HTTP_404_NOT_FOUND)
        runbook.is_archived = True
        runbook.status = "archived"
        runbook.save(update_fields=["is_archived", "status", "updated_at"])
        return Response(status=status.HTTP_204_NO_CONTENT)


class RunbookPublishView(APIView):
    permission_classes = [IsAdmin]

    def post(self, request, pk):
        runbook = Runbook.objects.filter(
            pk=pk, org=request.user.org, is_archived=False
        ).first()
        if runbook is None:
            return Response(status=status.HTTP_404_NOT_FOUND)
        if runbook.status == "published":
            return Response(RunbookSerializer(runbook).data)
        runbook = services.publish(runbook, request.user)
        _embed(runbook)
        return Response(RunbookSerializer(runbook).data)


class RunbookVersionsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        runbook = services.visible_runbooks(request.user).filter(pk=pk).first()
        if runbook is None:
            return Response(status=status.HTTP_404_NOT_FOUND)
        versions = runbook.history.select_related("changed_by")
        return Response(RunbookVersionSerializer(versions, many=True).data)


class RunbookSearchView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        query = request.data.get("query")
        query = query.strip() if isinstance(query, str) else ""
        if not query:
            return Response(
                {"detail": "query is required."}, status=status.HTTP_400_BAD_REQUEST
            )
        results = hybrid_search(
            query=query, org_id=str(request.user.org_id), top_k=10
        )
        runbook_results = [
            item for item in results["results"] if item.get("runbook_id")
        ][:5]
        titles = dict(
            Runbook.objects.filter(
                org=request.user.org,
                id__in=[item["runbook_id"] for item in runbook_results],
                status="published",
            ).values_list("id", "title")
        )
        for item in runbook_results:
            item["title"] = titles.get(uuid.UUID(item["runbook_id"]), "")
        return Response(
            {
                "results": runbook_results,
                "confidence": results["confidence"],
                "gap_detected": results["gap_detected"],
                "keyword_candidates": results.get("keyword_candidates", 0),
                "vector_candidates": results.get("vector_candidates", 0),
            }
        )
