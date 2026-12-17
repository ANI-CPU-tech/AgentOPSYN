from django.db import models
import uuid
from accounts.models import Organization, User


class QueryLog(models.Model):
    SOURCE_CHOICES = [
        ("vscode", "VS Code"),
        ("dashboard", "Dashboard"),
        ("slack", "Slack"),
    ]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="queries")
    org = models.ForeignKey(
        Organization, on_delete=models.CASCADE, related_name="queries"
    )
    query_text = models.TextField()
    response_text = models.TextField(blank=True, default="")
    confidence_score = models.FloatField(default=0.0)
    sources = models.JSONField(default=list)
    gap_detected = models.BooleanField(default=False)
    source = models.CharField(
        max_length=20, choices=SOURCE_CHOICES, default="dashboard"
    )
    # Questions in one chat share this. Follow-ups see the earlier turns.
    conversation_id = models.UUIDField(null=True, blank=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"[{self.source}] {self.query_text[:60]} - {self.user.email}"


class AgentRun(models.Model):
    """One question or alert going through the AI steps."""

    TRIGGER_CHOICES = [("question", "Question"), ("alert", "Alert")]
    STATUS_CHOICES = [
        ("queued", "Waiting to start"),
        ("running", "Running"),
        ("waiting_approval", "Waiting for approval"),
        ("done", "Done"),
        ("failed", "Failed"),
        ("cancelled", "Stopped"),
    ]
    ACTIVE = ("queued", "running")
    FINAL = ("done", "failed", "cancelled")

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    org = models.ForeignKey(
        Organization, on_delete=models.CASCADE, related_name="agent_runs"
    )
    # Empty for alerts: no person asked.
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, null=True, related_name="agent_runs"
    )
    trigger = models.CharField(max_length=10, choices=TRIGGER_CHOICES)
    query_log = models.OneToOneField(
        QueryLog, on_delete=models.CASCADE, null=True, related_name="run"
    )
    event = models.OneToOneField(
        "integrations.Event", on_delete=models.SET_NULL, null=True, related_name="run"
    )
    input_text = models.TextField()
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default="queued", db_index=True
    )
    service = models.CharField(max_length=100, blank=True, default="")
    urgency = models.CharField(max_length=10, blank=True, default="")
    answer = models.TextField(blank=True, default="")
    # True when the answer names at least one real source.
    grounded = models.BooleanField(default=False)
    sources = models.JSONField(default=list)
    notice = models.TextField(blank=True, default="")
    error = models.TextField(blank=True, default="")
    attempts = models.PositiveSmallIntegerField(default=0)
    cancel_requested = models.BooleanField(default=False)
    # Set while the run waits for the AI service's rate limit, for a countdown.
    waiting_until = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    started_at = models.DateTimeField(null=True, blank=True)
    finished_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["org", "trigger", "-created_at"])]


class ToolRequest(models.Model):
    """The AI wants a read-only tool the person has not allowed yet (D19).

    The chat shows it; only the person who asked may answer it.
    """

    STATUS_CHOICES = [
        ("pending", "Waiting for the person"),
        ("allowed", "Allowed"),
        ("denied", "Not allowed"),
        ("done", "Used"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    org = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="+")
    run = models.ForeignKey(
        AgentRun, on_delete=models.CASCADE, related_name="tool_requests"
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="+")
    tool = models.ForeignKey(
        "gateway.McpTool", on_delete=models.CASCADE, related_name="+"
    )
    # The request is only for this exact tool version and these inputs.
    fingerprint = models.CharField(max_length=64)
    arguments = models.JSONField(default=dict)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="pending")
    always = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    decided_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["created_at"]
        indexes = [models.Index(fields=["run", "status"])]


class RunStep(models.Model):
    """Progress shown to the person while the AI works."""

    run = models.ForeignKey(AgentRun, on_delete=models.CASCADE, related_name="steps")
    stage = models.CharField(max_length=20)
    text = models.CharField(max_length=300)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["id"]


class LlmUsage(models.Model):
    """One AI model call. Used for limits; holds no text."""

    org = models.ForeignKey(
        Organization, on_delete=models.CASCADE, related_name="llm_usage"
    )
    run = models.ForeignKey(
        AgentRun, on_delete=models.SET_NULL, null=True, related_name="usage"
    )
    model = models.CharField(max_length=100)
    prompt_tokens = models.PositiveIntegerField()
    completion_tokens = models.PositiveIntegerField()
    cost_usd = models.DecimalField(max_digits=12, decimal_places=8)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [models.Index(fields=["org", "created_at"])]
