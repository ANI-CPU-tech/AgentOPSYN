from rest_framework import serializers

from .models import Runbook, RunbookVersion


class RunbookSerializer(serializers.ModelSerializer):
    created_by_email = serializers.EmailField(source="created_by.email", read_only=True)
    reviewed_by_email = serializers.EmailField(
        source="reviewed_by.email", read_only=True
    )

    class Meta:
        model = Runbook
        fields = [
            "id",
            "title",
            "content",
            "version",
            "status",
            "similarity_hash",
            "is_archived",
            "success_count",
            "failure_count",
            "success_score",
            "last_used_at",
            "created_by_email",
            "reviewed_by_email",
            "reviewed_at",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "version",
            "status",
            "similarity_hash",
            "is_archived",
            "success_count",
            "failure_count",
            "success_score",
            "last_used_at",
            "created_by_email",
            "reviewed_by_email",
            "reviewed_at",
            "created_at",
            "updated_at",
        ]


class RunbookVersionSerializer(serializers.ModelSerializer):
    changed_by_email = serializers.EmailField(
        source="changed_by.email", read_only=True
    )

    class Meta:
        model = RunbookVersion
        fields = [
            "id",
            "version",
            "title",
            "content",
            "changed_by_email",
            "change_note",
            "created_at",
        ]
        read_only_fields = fields
