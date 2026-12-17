import uuid

from django.db import models
from django.db.models import Q
from django.utils import timezone

from accounts.models import Organization, User


class McpServer(models.Model):
    AUTH_CHOICES = [("oauth", "Sign-in"), ("none", "No sign-in")]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    org = models.ForeignKey(
        Organization, on_delete=models.CASCADE, related_name="mcp_servers"
    )
    catalog_key = models.CharField(max_length=50, blank=True, default="")
    name = models.CharField(max_length=100)
    url = models.URLField(max_length=500)
    auth_type = models.CharField(max_length=10, choices=AUTH_CHOICES)
    is_enabled = models.BooleanField(default=True)
    created_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, related_name="+"
    )
    # The admin whose sign-in investigates alerts, because nobody asked (D15).
    alert_user = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name="+"
    )
    tools_synced_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(
                fields=["org", "url"], name="unique_mcp_server_url_per_org"
            )
        ]

    def __str__(self):
        return f"{self.org_id} {self.name}"


class McpOAuthClient(models.Model):
    """Our app details at one sign-in service. Never used with another issuer."""

    SOURCE_CHOICES = [
        ("manual", "Entered by an admin"),
        ("cimd", "Client ID Metadata Document"),
        ("dcr", "Dynamic Client Registration"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    server = models.ForeignKey(
        McpServer, on_delete=models.CASCADE, related_name="oauth_clients"
    )
    issuer = models.CharField(max_length=500)
    redirect_uri = models.CharField(max_length=500)
    source = models.CharField(max_length=10, choices=SOURCE_CHOICES)
    client_id = models.CharField(max_length=500)
    client_secret = models.TextField(blank=True, default="")  # encrypted
    token_auth_method = models.CharField(max_length=30)
    secret_expires_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["server", "issuer", "redirect_uri", "source"],
                name="unique_mcp_oauth_client",
            )
        ]

    @property
    def is_expired(self):
        return (
            self.secret_expires_at is not None
            and self.secret_expires_at <= timezone.now()
        )


class McpConnection(models.Model):
    """One person's sign-in to one server."""

    STATUS_CHOICES = [
        ("connected", "Connected"),
        ("needs_sign_in", "Needs sign-in"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    server = models.ForeignKey(
        McpServer, on_delete=models.CASCADE, related_name="connections"
    )
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="mcp_connections"
    )
    client = models.ForeignKey(McpOAuthClient, on_delete=models.CASCADE)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    issuer = models.CharField(max_length=500)
    token_endpoint = models.CharField(max_length=500)
    revocation_endpoint = models.CharField(max_length=500, blank=True, default="")
    resource = models.CharField(max_length=500)
    access_token = models.TextField()  # encrypted
    refresh_token = models.TextField(blank=True, default="")  # encrypted
    scope = models.TextField(blank=True, default="")
    expires_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["server", "user"], name="unique_mcp_connection"
            )
        ]


class OAuthState(models.Model):
    """A sign-in that has started but not finished. Short-lived and used once."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    state_hash = models.CharField(max_length=64, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="+")
    server = models.ForeignKey(McpServer, on_delete=models.CASCADE, related_name="+")
    client = models.ForeignKey(
        McpOAuthClient, on_delete=models.CASCADE, related_name="+"
    )
    code_verifier = models.TextField()  # encrypted
    metadata = models.JSONField()
    resource = models.CharField(max_length=500)
    scope = models.TextField(blank=True, default="")
    expires_at = models.DateTimeField(db_index=True)
    used_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)


class McpTool(models.Model):
    STATUS_CHOICES = [
        ("new", "New"),
        ("reviewed", "Reviewed"),
        ("changed", "Changed since review"),
        ("missing", "No longer offered"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    server = models.ForeignKey(
        McpServer, on_delete=models.CASCADE, related_name="tools"
    )
    name = models.CharField(max_length=255)
    title = models.CharField(max_length=255, blank=True, default="")
    description = models.TextField(blank=True, default="")
    input_schema = models.JSONField(default=dict)
    annotations = models.JSONField(default=dict)
    fingerprint = models.CharField(max_length=64)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="new")
    allowed = models.BooleanField(default=False)
    risk_tier = models.PositiveSmallIntegerField(default=3)
    # 3.4: the server described this tool differently for one person. Only that
    # person's call is refused; an admin reloads the tools to decide.
    differs_at = models.DateTimeField(null=True, blank=True)
    differs_for = models.CharField(max_length=254, blank=True, default="")
    reviewed_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name="+"
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(
                fields=["server", "name"], name="unique_mcp_tool_per_server"
            ),
            models.CheckConstraint(
                condition=Q(risk_tier__gte=0, risk_tier__lte=3),
                name="mcp_tool_risk_tier_0_to_3",
            ),
            models.CheckConstraint(
                condition=Q(allowed=False) | Q(status="reviewed"),
                name="mcp_tool_allowed_only_if_reviewed",
            ),
        ]


class AuditEntry(models.Model):
    """
    Append-only record of every gateway event. The database refuses changes,
    and each row's hash covers the row before it, so tampering can be detected.

    Plain IDs instead of foreign keys: removing a server or user must not
    change or delete history.
    """

    id = models.BigAutoField(primary_key=True)
    org_id = models.UUIDField()
    sequence = models.BigIntegerField()
    call_id = models.UUIDField(db_index=True)
    event = models.CharField(max_length=30)
    actor_id = models.UUIDField(null=True)
    actor_email = models.CharField(max_length=254, blank=True, default="")
    server_id = models.UUIDField(null=True)
    server_name = models.CharField(max_length=100, blank=True, default="")
    tool_name = models.CharField(max_length=255, blank=True, default="")
    risk_tier = models.PositiveSmallIntegerField(null=True)
    detail = models.JSONField(default=dict)
    created_at = models.DateTimeField()
    previous_hash = models.CharField(max_length=64)
    hash = models.CharField(max_length=64)

    class Meta:
        ordering = ["-sequence"]
        constraints = [
            models.UniqueConstraint(
                fields=["org_id", "sequence"], name="unique_audit_sequence_per_org"
            )
        ]


class ToolGrant(models.Model):
    """One person's "Always allow" for one exact version of a read-only tool (D19).

    It covers only that person. A new tool version needs a new grant.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    org = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="+")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="tool_grants")
    tool = models.ForeignKey(McpTool, on_delete=models.CASCADE, related_name="grants")
    fingerprint = models.CharField(max_length=64)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "tool"], name="unique_tool_grant")
        ]
