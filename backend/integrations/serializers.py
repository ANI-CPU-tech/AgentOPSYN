from rest_framework import serializers
from .models import Integration, Event, WebhookEndpoint

SECRET_KEYS = {"token", "webhook_url", "api_key"}


class IntegrationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Integration
        fields = ["id", "source", "config", "is_active", "last_synced_at", "created_at"]
        read_only_fields = ["id", "created_at", "last_synced_at"]

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data["config"] = {
            k: v for k, v in (data["config"] or {}).items() if k not in SECRET_KEYS
        }
        return data


class EventSerializer(serializers.ModelSerializer):
    class Meta:
        model = Event
        fields = [
            "id",
            "source",
            "event_type",
            "normalized_payload",
            "embedding_status",
            "ingested_at",
        ]
        read_only_fields = fields


class WebhookEndpointSerializer(serializers.ModelSerializer):
    class Meta:
        model = WebhookEndpoint
        fields = ["id", "source", "is_active", "created_at"]
        read_only_fields = fields
