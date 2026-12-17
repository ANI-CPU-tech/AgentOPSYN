from rest_framework import serializers

from . import catalog, service
from .models import AuditEntry, McpServer, McpTool


class McpServerSerializer(serializers.ModelSerializer):
    my_status = serializers.SerializerMethodField()
    tool_count = serializers.SerializerMethodField()
    has_app = serializers.SerializerMethodField()
    needs_app = serializers.SerializerMethodField()
    setup_url = serializers.SerializerMethodField()
    alert_account = serializers.EmailField(
        source="alert_user.email", read_only=True, default=None
    )

    class Meta:
        model = McpServer
        fields = [
            "id",
            "catalog_key",
            "name",
            "url",
            "auth_type",
            "is_enabled",
            "tools_synced_at",
            "created_at",
            "my_status",
            "tool_count",
            "has_app",
            "needs_app",
            "setup_url",
            "alert_account",
        ]
        read_only_fields = fields

    def get_my_status(self, server):
        return service.connection_status(self.context["request"].user, server)

    def get_tool_count(self, server):
        tools = server.tools.exclude(status="missing")
        return {
            "total": tools.count(),
            "allowed": tools.filter(allowed=True).count(),
            "to_review": tools.filter(status__in=["new", "changed"]).count(),
            # Tools the AI cannot read with until an admin reviews them (3.1).
            "needs_admin": service.waiting_for_review(server.org_id, server),
        }

    def get_has_app(self, server):
        return server.oauth_clients.filter(source="manual").exists()

    def _connector(self, server):
        return catalog.BY_KEY.get(server.catalog_key)

    def get_needs_app(self, server):
        connector = self._connector(server)
        return bool(connector and connector.needs_app)

    def get_setup_url(self, server):
        connector = self._connector(server)
        return connector.setup_url if connector else ""


class NewServerSerializer(serializers.Serializer):
    catalog_key = serializers.ChoiceField(choices=list(catalog.BY_KEY), required=False)
    name = serializers.CharField(max_length=100, required=False)
    url = serializers.CharField(max_length=500, required=False)

    def validate(self, data):
        if bool(data.get("catalog_key")) == bool(data.get("url")):
            raise serializers.ValidationError(
                "Choose a connector or enter an address, not both."
            )
        if data.get("url") and not data.get("name"):
            raise serializers.ValidationError({"name": "Enter a name."})
        return data


class ServerUpdateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=100, required=False)
    is_enabled = serializers.BooleanField(required=False)


class OAuthAppSerializer(serializers.Serializer):
    client_id = serializers.CharField(max_length=500)
    client_secret = serializers.CharField(
        max_length=2000, required=False, allow_blank=True, default=""
    )


class CallbackSerializer(serializers.Serializer):
    state = serializers.CharField(max_length=500)
    code = serializers.CharField(
        max_length=8000, required=False, allow_blank=True, default=""
    )
    iss = serializers.CharField(
        max_length=500, required=False, allow_blank=True, default=""
    )
    error = serializers.CharField(
        max_length=500, required=False, allow_blank=True, default=""
    )


class McpToolSerializer(serializers.ModelSerializer):
    class Meta:
        model = McpTool
        fields = [
            "id",
            "name",
            "title",
            "description",
            "input_schema",
            "annotations",
            "fingerprint",
            "status",
            "allowed",
            "risk_tier",
            "reviewed_at",
            "differs_at",
            "differs_for",
        ]
        read_only_fields = fields


class ToolReviewSerializer(serializers.Serializer):
    allowed = serializers.BooleanField()
    risk_tier = serializers.IntegerField(min_value=0, max_value=3)
    fingerprint = serializers.CharField(max_length=64)


class BulkToolSerializer(serializers.Serializer):
    id = serializers.UUIDField()
    fingerprint = serializers.CharField(max_length=64)


class BulkReviewSerializer(serializers.Serializer):
    """One decision for many tools (3.2). Each tool still gets its own audit entry."""

    tools = BulkToolSerializer(many=True, allow_empty=False, max_length=500)
    allowed = serializers.BooleanField()
    risk_tier = serializers.IntegerField(min_value=0, max_value=3)


class AuditEntrySerializer(serializers.ModelSerializer):
    class Meta:
        model = AuditEntry
        fields = [
            "sequence",
            "call_id",
            "event",
            "actor_email",
            "server_name",
            "tool_name",
            "risk_tier",
            "detail",
            "created_at",
        ]
        read_only_fields = fields
