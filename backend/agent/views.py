from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from accounts.permissions import IsAdminOrEngineer
from runbooks.tasks import generate_runbook

from . import llm, runner
from .models import AgentRun, QueryLog
from .serializers import AgentRunSerializer, QueryLogSerializer, RunSummarySerializer

MAX_QUESTION_CHARS = 4000


def _error(detail, code=status.HTTP_400_BAD_REQUEST):
    return Response({"detail": detail}, status=code)


class QueryView(APIView):
    """Starts the work and returns at once. Read `query/<id>/` for progress."""

    permission_classes = [IsAuthenticated]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "chat"

    def post(self, request):
        text = request.data.get("query")
        if not isinstance(text, str) or not text.replace("\x00", "").strip():
            return _error("query is required.")
        text = text.replace("\x00", "").strip()
        if len(text) > MAX_QUESTION_CHARS:
            return _error(f"Use at most {MAX_QUESTION_CHARS} characters.")
        source = request.data.get("source", "dashboard")
        if source not in dict(QueryLog.SOURCE_CHOICES):
            return _error("Unknown source.")
        if not llm.is_configured():
            return _error(
                "The AI model is not set up. Add GROQ_API_KEY to backend/.env.",
                status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        try:
            run = runner.start_question(request.user, text, source)
        except (runner.TooBusy, llm.LimitReached) as exc:
            return _error(str(exc), status.HTTP_429_TOO_MANY_REQUESTS)
        return Response(
            QueryLogSerializer(run.query_log).data, status=status.HTTP_202_ACCEPTED
        )


# Answers can hold data that only the asker's own accounts may read, so each
# person sees only their own questions.
def _own_queries(request):
    return QueryLog.objects.filter(
        org=request.user.org, user=request.user
    ).select_related("user", "run")


class QueryHistoryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        logs = _own_queries(request).order_by("-created_at")[:50]
        logs = logs.prefetch_related("run__steps", "run__actions")
        return Response(QueryLogSerializer(logs, many=True).data)


class QueryDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        return Response(
            QueryLogSerializer(get_object_or_404(_own_queries(request), pk=pk)).data
        )


class CancelQueryView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        run = get_object_or_404(AgentRun, query_log__in=_own_queries(request).filter(pk=pk))
        if not runner.cancel(run):
            return _error("This is already finished.", status.HTTP_409_CONFLICT)
        return Response(status=status.HTTP_204_NO_CONTENT)


class GenerateRunbookFromQueryView(APIView):
    """Writes a runbook from one of your answers. The company can read runbooks."""

    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        query_log = get_object_or_404(_own_queries(request), pk=pk)
        if not query_log.response_text:
            return _error("This question has no answer yet.", status.HTTP_409_CONFLICT)
        generate_runbook.delay(str(query_log.id))
        return Response(
            {"detail": "AI is generating the runbook in the background!"},
            status=status.HTTP_202_ACCEPTED,
        )


class AlertRunListView(APIView):
    permission_classes = [IsAdminOrEngineer]

    def get(self, request):
        runs = AgentRun.objects.filter(org=request.user.org, trigger="alert")[:50]
        return Response(RunSummarySerializer(runs, many=True).data)


class AlertRunDetailView(APIView):
    permission_classes = [IsAdminOrEngineer]

    def get(self, request, pk):
        run = get_object_or_404(
            AgentRun, pk=pk, org=request.user.org, trigger="alert"
        )
        return Response(AgentRunSerializer(run).data)
