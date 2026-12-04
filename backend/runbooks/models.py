import uuid

from django.db import models
from django.utils import timezone

from accounts.models import Organization, User


class Runbook(models.Model):
    STATUS_CHOICES = [
        ("draft", "Draft, needs review"),
        ("published", "Published"),
        ("archived", "Archived"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    org = models.ForeignKey(
        Organization, on_delete=models.CASCADE, related_name="runbooks"
    )
    query_log = models.ForeignKey(
        "agent.QueryLog",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="runbooks",
    )
    title = models.CharField(max_length=500)
    content = models.TextField()  # full markdown runbook
    version = models.IntegerField(default=1)
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default="published", db_index=True
    )

    # Self-referential FK kept for old data. New versions use RunbookVersion.
    parent = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="versions",
    )

    # A verified fix becomes a draft until an admin reviews it (Stage 4).
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_runbooks",
    )
    reviewed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_runbooks",
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)

    # A simple, explainable success score. LaPlace smoothing keeps a new fix
    # from jumping to 100% after one lucky use.
    success_count = models.PositiveIntegerField(default=0)
    failure_count = models.PositiveIntegerField(default=0)
    success_score = models.FloatField(default=0.5, db_index=True)
    last_used_at = models.DateTimeField(null=True, blank=True)

    # Hash of content used for cosine similarity duplicate detection
    similarity_hash = models.CharField(max_length=64, db_index=True, blank=True)
    is_archived = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]

    def record_outcome(self, success: bool):
        if success:
            self.success_count += 1
        else:
            self.failure_count += 1
        total = self.success_count + self.failure_count
        self.success_score = round((self.success_count + 1) / (total + 2), 4)
        self.last_used_at = timezone.now()
        self.save(
            update_fields=[
                "success_count",
                "failure_count",
                "success_score",
                "last_used_at",
                "updated_at",
            ]
        )

    def __str__(self):
        return f"[v{self.version}] {self.title}"


class RunbookVersion(models.Model):
    """A permanent snapshot of a runbook before it changed."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    runbook = models.ForeignKey(
        Runbook, on_delete=models.CASCADE, related_name="history"
    )
    version = models.IntegerField()
    title = models.CharField(max_length=500)
    content = models.TextField()
    changed_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name="+"
    )
    change_note = models.CharField(max_length=300, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-version"]
        constraints = [
            models.UniqueConstraint(
                fields=["runbook", "version"], name="unique_runbook_version"
            )
        ]

    def __str__(self):
        return f"{self.runbook_id} v{self.version}"
