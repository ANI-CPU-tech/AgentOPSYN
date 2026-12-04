import uuid
from django.db import models
from accounts.models import Organization, User


class AgentAction(models.Model):
    RISK_CHOICES = [
        ("low", "Low"),
        ("medium", "Medium"),
        ("high", "High"),
        ("critical", "Critical"),
    ]
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("approved", "Approved"),
        ("executing", "Executing"),
        ("rejected", "Rejected"),
        ("executed", "Executed"),
        ("failed", "Failed"),
        ("undone", "Undone"),
        ("undo_failed", "Undo failed"),
    ]
    UNDO_CHOICES = [
        ("not_supported", "No undo"),
        ("available", "Available"),
        ("running", "Undo running"),
        ("succeeded", "Undone"),
        ("failed", "Undo failed"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    query_log = models.ForeignKey(
        "agent.QueryLog",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="actions",
    )

    # Set for changes proposed by the AI steps. The pair stops duplicates when a
    # step is repeated after a restart.
    run = models.ForeignKey(
        "agent.AgentRun",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="actions",
    )
    position = models.PositiveSmallIntegerField(null=True, blank=True)

    org = models.ForeignKey(
        Organization, on_delete=models.CASCADE, related_name="actions"
    )

    action_type = models.CharField(max_length=100)  # e.g. 'restart_service'
    risk_level = models.CharField(max_length=20, choices=RISK_CHOICES, default="medium")
    payload = models.JSONField(default=dict)  # action parameters
    impact_summary = models.TextField(blank=True)  # plain-English shown to human

    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default="pending", db_index=True
    )

    approved_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="approved_actions",
    )
    approved_at = models.DateTimeField(null=True, blank=True)
    # The exact payload the approver saw. An edit after approval must not run.
    approved_payload = models.JSONField(default=dict, blank=True)
    # One use only. The database and the executor both check it.
    execution_key = models.UUIDField(null=True, blank=True, unique=True)
    execution_started_at = models.DateTimeField(null=True, blank=True)
    executed_at = models.DateTimeField(null=True, blank=True)
    execution_result = models.JSONField(default=dict)  # output of the action
    verification = models.JSONField(default=dict, blank=True)
    verified_at = models.DateTimeField(null=True, blank=True)
    rejection_reason = models.TextField(blank=True)
    retry_count = models.IntegerField(default=0)

    # What can reverse this action, and what happened when we tried.
    undo_status = models.CharField(
        max_length=20, choices=UNDO_CHOICES, default="not_supported"
    )
    undo_payload = models.JSONField(default=dict, blank=True)
    undo_result = models.JSONField(default=dict, blank=True)
    undo_attempted_at = models.DateTimeField(null=True, blank=True)

    # Set when a verified fix becomes a draft runbook, or when an action came
    # from a published runbook.
    runbook = models.ForeignKey(
        "runbooks.Runbook",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="actions",
    )

    # Paging is a setting because F2 is still open.
    paged_at = models.DateTimeField(null=True, blank=True)
    page_result = models.JSONField(default=dict, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["run", "position"], name="unique_action_per_run_position"
            )
        ]

    def __str__(self):
        return f"[{self.risk_level.upper()}] {self.action_type} — {self.status}"


class AuditLog(models.Model):
    """
    Immutable record of every decision made on every AgentAction.
    Never deleted. Never updated. Append-only.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    action = models.ForeignKey(
        AgentAction, on_delete=models.PROTECT, related_name="audit_logs"
    )
    org = models.ForeignKey(
        Organization, on_delete=models.PROTECT, related_name="audit_logs"
    )
    actor = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="audit_logs",
    )
    event = models.CharField(
        max_length=50
    )  # 'approved', 'rejected', 'executed', 'failed'
    detail = models.TextField(blank=True)
    snapshot = models.JSONField(default=dict)  # full action state at this moment
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"[{self.event}] action:{self.action_id} by {self.actor}"
