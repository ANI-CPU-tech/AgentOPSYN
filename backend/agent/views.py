import uuid
from datetime import timedelta

from django.conf import settings
from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from accounts.permissions import IsAdminOrEngineer
from runbooks.tasks import generate_runbook

from . import llm, runner
from gateway import audit, service
from gateway.models import ToolGrant

from .models import AgentRun, QueryLog, ToolRequest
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
        conversation = request.data.get("conversation")
        if conversation not in (None, ""):
            # Only the person's own chat can be continued.
            try:
                conversation = uuid.UUID(str(conversation))
            except ValueError:
                return _error("Unknown chat.")
            if not _own_queries(request).filter(conversation_id=conversation).exists():
                return _error("Unknown chat.")
        else:
            conversation = None
        if not llm.is_configured():
            return _error(
                "The AI model is not set up. Add GROQ_API_KEY to backend/.env.",
                status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        try:
            run = runner.start_question(request.user, text, source, conversation)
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


class WaitingQuestionsView(APIView):
    """The person's own questions waiting for their permission (3.6)."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        hours = settings.PERMISSION_MAX_HOURS
        requests = (
            ToolRequest.objects.filter(
                org=request.user.org,
                user=request.user,
                status="pending",
                run__status="waiting_approval",
            )
            .select_related("run__query_log", "tool__server")
            .order_by("-created_at")[:20]
        )
        return Response(
            [
                {
                    "query_id": str(r.run.query_log_id),
                    "question": (r.run.input_text or "")[:200],
                    "tool": f"{r.tool.server.name}: {r.tool.name}",
                    "asked_at": r.created_at,
                    "ends_at": r.created_at + timedelta(hours=hours),
                }
                for r in requests
                if r.run.query_log_id
            ]
        )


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


class ToolRequestView(APIView):
    """The person who asked answers a tool request in the chat (D19).

    once: this one call. always: saved for this person and this tool version.
    deny: the AI goes on without it.
    """

    permission_classes = [IsAuthenticated]

    def post(self, request, pk, request_id):
        decision = request.data.get("decision")
        if decision not in ("once", "always", "deny"):
            return _error("decision must be once, always or deny.")
        with transaction.atomic():
            asked = get_object_or_404(
                ToolRequest.objects.select_for_update().select_related(
                    "tool__server", "run"
                ),
                pk=request_id,
                run__query_log__in=_own_queries(request).filter(pk=pk),
                user=request.user,
                org=request.user.org,
            )
            if asked.status != "pending":
                return _error("This was already answered.", status.HTTP_409_CONFLICT)
            tool = asked.tool
            if decision != "deny":
                # The tool must still be the version the person was shown.
                if not service.can_ask(tool) or tool.fingerprint != asked.fingerprint:
                    return _error(
                        "This tool changed or was turned off. Ask again.",
                        status.HTTP_409_CONFLICT,
                    )
                if not tool.server.is_enabled:
                    return _error("This connector is turned off.", status.HTTP_409_CONFLICT)
            asked.status = "denied" if decision == "deny" else "allowed"
            asked.always = decision == "always"
            asked.decided_at = timezone.now()
            asked.save(update_fields=["status", "always", "decided_at"])
            if decision == "always":
                ToolGrant.objects.update_or_create(
                    user=request.user,
                    tool=tool,
                    defaults={"org": request.user.org, "fingerprint": tool.fingerprint},
                )
            audit.record(
                "tool_permission",
                request.user,
                tool.server,
                tool,
                detail={"run": str(asked.run_id), "decision": decision},
            )
            left = ToolRequest.objects.filter(run=asked.run, status="pending").exists()
        if not left:
            runner.enqueue(asked.run_id)
        return Response(QueryLogSerializer(asked.run.query_log).data)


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


class UsageView(APIView):
    """AI use in the last 24 hours, against the limits (D27, 1.12)."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        from datetime import timedelta

        from django.conf import settings
        from django.db.models import Sum

        from .models import LlmUsage

        since = timezone.now() - timedelta(days=1)
        rows = LlmUsage.objects.filter(org=request.user.org, created_at__gte=since)

        def total(qs):
            sums = qs.aggregate(
                a=Sum("prompt_tokens"), b=Sum("completion_tokens"), c=Sum("cost_usd")
            )
            return (sums["a"] or 0) + (sums["b"] or 0), float(sums["c"] or 0)

        tokens, cost = total(rows)
        mine, _ = total(rows.filter(run__user=request.user))
        return Response(
            {
                "tokens": tokens,
                "cost_usd": round(cost, 4),
                "my_tokens": mine,
                "limit_tokens": settings.AI_ORG_DAILY_MAX_TOKENS,
                "limit_cost_usd": float(settings.AI_ORG_DAILY_MAX_COST_USD),
                "question_limit_tokens": settings.AI_RUN_MAX_TOKENS,
                "model": settings.AI_MODEL,
            }
        )
