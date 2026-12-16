from rest_framework import serializers

from .models import AgentRun, QueryLog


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
        ]
        read_only_fields = fields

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
            "created_at",
            "run",
        ]
        read_only_fields = fields

    def get_run(self, log):
        run = getattr(log, "run", None)  # Older questions have none.
        return AgentRunSerializer(run).data if run else None
