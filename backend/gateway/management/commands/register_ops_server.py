"""Connects our own operations MCP server and reviews its known tools.

This is an explicit admin action. It never allows a tool whose name is not in
the reviewed list, and every tool still goes through the gateway at call time.
"""

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from accounts.models import User
from gateway import service
from gateway.models import McpServer, McpTool

# Tiers were chosen for the damage each tool can do, not by the server.
TOOL_TIERS = {
    "get_deployment_status": 0,
    "restart_deployment": 3,
    "scale_deployment": 3,
    "rollback_deployment": 3,
    "create_jira_issue": 1,
    "send_slack_message": 1,
}


class Command(BaseCommand):
    help = "Add or update the AgentOPSYN operations MCP server and review its tools."

    def add_arguments(self, parser):
        parser.add_argument("--url", required=True, help="Streamable HTTP URL, ending /mcp")
        parser.add_argument("--name", default="Operations")
        parser.add_argument("--admin-email", required=True)
        parser.add_argument(
            "--alert-user-email",
            default="",
            help="Admin whose sign-in alerts use (D15). Defaults to --admin-email.",
        )
        parser.add_argument("--dry-run", action="store_true")

    def handle(self, *args, **options):
        try:
            admin = User.objects.get(email=options["admin_email"].lower())
        except User.DoesNotExist:
            raise CommandError("No user has that email.")
        if admin.role != "admin" or not admin.is_active:
            raise CommandError("That person must be an active admin.")
        alert_user = admin
        if options["alert_user_email"]:
            try:
                alert_user = User.objects.get(
                    email=options["alert_user_email"].lower(), org=admin.org
                )
            except User.DoesNotExist:
                raise CommandError("No alert user has that email in this company.")
            if alert_user.role != "admin" or not alert_user.is_active:
                raise CommandError("The alert user must be an active admin.")

        server = McpServer.objects.filter(org=admin.org, url=options["url"]).first()
        if options["dry_run"]:
            self.stdout.write(
                f"Would add {options['url']} for {admin.org.name} and review "
                f"{len(TOOL_TIERS)} known tools."
            )
            return

        with transaction.atomic():
            if server is None:
                server = McpServer.objects.create(
                    org=admin.org,
                    name=options["name"][:100],
                    url=options["url"],
                    auth_type="none",
                    created_by=admin,
                    alert_user=alert_user,
                )
                created = True
            else:
                server.name = options["name"][:100]
                server.auth_type = "none"
                server.alert_user = alert_user
                server.is_enabled = True
                server.save(update_fields=["name", "auth_type", "alert_user", "is_enabled"])
                created = False

            counts = service.sync_tools(admin, server)
            self.stdout.write(
                f"{'Added' if created else 'Updated'} {server.name}: "
                f"{counts['total']} tools, {counts['new']} new, "
                f"{counts['changed']} changed, {counts['missing']} missing."
            )

            reviewed = 0
            for tool in McpTool.objects.filter(server=server):
                tier = TOOL_TIERS.get(tool.name)
                if tier is None:
                    self.stdout.write(
                        f"  left off: {tool.name} is not in the reviewed list"
                    )
                    continue
                service.review_tool(
                    admin, tool.pk, allowed=True, risk_tier=tier,
                    seen_fingerprint=tool.fingerprint,
                )
                reviewed += 1
            missing = sorted(set(TOOL_TIERS) - set(
                McpTool.objects.filter(server=server).values_list("name", flat=True)
            ))
            if missing:
                raise CommandError(
                    "The server did not offer: " + ", ".join(missing)
                )
            self.stdout.write(
                self.style.SUCCESS(
                    f"Reviewed {reviewed} tools. Alerts will use {alert_user.email}."
                )
            )
