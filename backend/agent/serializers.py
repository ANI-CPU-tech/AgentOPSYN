from django.utils import timezone
from rest_framework import serializers

from . import heartbeat
from .models import AgentRun, QueryLog

WORKER_DOWN = (
    "The AI worker is not running, so nothing can work on this question. It "
    "starts by itself when the worker is back. An admin can start it with "
    "`docker compose up -d agent`."
)


def waiting_for(run):
    """What an unfinished run is waiting for, so the screen can say it (1.8, 5.2).

    None, or {"for": worker | ai_limit | permission | approval, "until", "detail"}.
    """
    if run.status in AgentRun.FINAL:
        return None
    now = timezone.now()
    if run.status in AgentRun.ACTIVE:
        quiet = (now - run.updated_at).total_seconds() > heartbeat.TELL_AFTER_SECONDS
        if quiet and not heartbeat.alive("agent"):
            return {"for": "worker", "until": None, "detail": WORKER_DOWN}
        if run.waiting_until and run.waiting_until > now:
            return {
                "for": "ai_limit",
                "until": run.waiting_until.isoformat(),
                "detail": "Waiting for the AI service's rate limit.",
            }
        return None
    if run.tool_requests.filter(status="pending").exists():
        return {
            "for": "permission",
            "until": None,
            "detail": "Waiting for you to allow a tool.",
        }
    if run.actions.filter(status="pending").exists():
        return {
            "for": "approval",
            "until": None,
            "detail": "Waiting for an admin or engineer to approve a change.",
        }
    return None


class RunActionSerializer(serializers.Serializer):
    id = serializers.UUIDField()
    status = serializers.CharField()
    risk_level = serializers.CharField()
    server = serializers.CharField(source="payload.server")
    tool = serializers.CharField(source="payload.tool")
    risk_tier = serializers.IntegerField(source="payload.risk_tier")
    arguments = serializers.JSONField(source="payload.arguments")
    approved_at = serializers.DateTimeField()
    executed_at = serializers.DateTimeField()
    execution_result = serializers.JSONField()
    verification = serializers.JSONField()
    undo_status = serializers.CharField()
    undo_result = serializers.JSONField()
    retry_count = serializers.IntegerField()
    paged_at = serializers.DateTimeField()
    page_result = serializers.JSONField()
    warnings = serializers.JSONField(source="payload.warnings", default=list)
    rejection_reason = serializers.CharField()
    runbook_id = serializers.UUIDField()


class ToolRequestSerializer(serializers.Serializer):
    id = serializers.UUIDField()
    status = serializers.CharField()
    server = serializers.CharField(source="tool.server.name")
    tool = serializers.CharField(source="tool.name")
    title = serializers.CharField(source="tool.title")
    arguments = serializers.JSONField()
    always = serializers.BooleanField()


class RunSummarySerializer(serializers.ModelSerializer):
    class Meta:
        model = AgentRun
        fields = [
            "id",
            "trigger",
            "status",
            "input_text",
            "service",
            "urgency",
            "created_at",
            "finished_at",
        ]
        read_only_fields = fields


class AgentRunSerializer(serializers.ModelSerializer):
    steps = serializers.SerializerMethodField()
    actions = serializers.SerializerMethodField()
    tool_requests = serializers.SerializerMethodField()
    waiting = serializers.SerializerMethodField()
    elapsed_seconds = serializers.SerializerMethodField()

    class Meta:
        model = AgentRun
        fields = RunSummarySerializer.Meta.fields + [
            "answer",
            "grounded",
            "sources",
            "notice",
            "error",
            "steps",
            "actions",
            "tool_requests",
            "waiting",
            "elapsed_seconds",
        ]
        read_only_fields = fields

    def get_waiting(self, run):
        return waiting_for(run)

    def get_elapsed_seconds(self, run):
        end = run.finished_at or timezone.now()
        return max(0, int((end - run.created_at).total_seconds()))

    def get_steps(self, run):
        return [{"stage": s.stage, "text": s.text} for s in run.steps.all()]

    def get_actions(self, run):
        actions = sorted(
            (a for a in run.actions.all() if a.action_type == "mcp_tool"),
            key=lambda a: a.position or 0,
        )
        return RunActionSerializer(actions, many=True).data

    def get_tool_requests(self, run):
        requests = run.tool_requests.select_related("tool__server")
        return ToolRequestSerializer(requests, many=True).data


class QueryLogSerializer(serializers.ModelSerializer):
    user_email = serializers.EmailField(source="user.email", read_only=True)
    run = serializers.SerializerMethodField()

    class Meta:
        model = QueryLog
        fields = [
            "id",
            "user_email",
            "query_text",
            "response_text",
            "source",
            "conversation_id",
            "created_at",
            "run",
        ]
        read_only_fields = fields

    def get_run(self, log):
        run = getattr(log, "run", None)  # Older questions have none.
        return AgentRunSerializer(run).data if run else None
