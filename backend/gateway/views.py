import logging

from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from accounts.permissions import IsAdmin
from . import audit, catalog, oauth, service
from .errors import GatewayError, NeedsSignIn, NotAllowed
from .models import AuditEntry, McpConnection, McpServer, McpTool
from .net import check_url
from .serializers import (
    AuditEntrySerializer,
    BulkReviewSerializer,
    CallbackSerializer,
    McpServerSerializer,
    McpToolSerializer,
    NewServerSerializer,
    OAuthAppSerializer,
    ServerUpdateSerializer,
    ToolReviewSerializer,
)

logger = logging.getLogger(__name__)


class GatewayView(APIView):
    """Admins may change things; everyone in the organization may read."""

    admin_methods = ()
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "mcp"

    def get_permissions(self):
        if self.request.method in self.admin_methods:
            return [IsAdmin()]
        return [IsAuthenticated()]

    def handle_exception(self, exc):
        if isinstance(exc, GatewayError):
            return Response(
                {"detail": str(exc), "code": exc.code}, status=exc.status_code
            )
        return super().handle_exception(exc)

    def get_server(self, pk):
        return get_object_or_404(McpServer, pk=pk, org=self.request.user.org)

    def validated(self, serializer_class):
        serializer = serializer_class(data=self.request.data)
        serializer.is_valid(raise_exception=True)
        return serializer.validated_data

    def server_data(self, server):
        return McpServerSerializer(server, context={"request": self.request}).data


class ClientMetadataView(APIView):
    """Public file that tells sign-in services who we are (CIMD)."""

    authentication_classes = []
    permission_classes = [AllowAny]

    def get(self, request):
        return Response(
            {
                "client_id": oauth.client_metadata_url(),
                **oauth.client_metadata(),
                "token_endpoint_auth_method": "none",
            }
        )


class CatalogView(GatewayView):
    def get(self, request):
        return Response(
            {"connectors": catalog.as_list(), "redirect_uri": oauth.redirect_uri()}
        )


class ServerListView(GatewayView):
    admin_methods = ("POST",)

    def get(self, request):
        servers = McpServer.objects.filter(org=request.user.org)
        return Response([self.server_data(s) for s in servers])

    def post(self, request):
        data = self.validated(NewServerSerializer)
        connector = catalog.BY_KEY.get(data.get("catalog_key"))
        url = connector.url if connector else check_url(data["url"].strip())
        name = connector.name if connector else data["name"].strip()
        if McpServer.objects.filter(org=request.user.org, url=url).exists():
            raise GatewayError("This server is already added.", code="duplicate")
        found = oauth.discover(url)
        try:
            with transaction.atomic():
                server = McpServer.objects.create(
                    org=request.user.org,
                    catalog_key=connector.key if connector else "",
                    name=name,
                    url=url,
                    auth_type="oauth" if found.requires_sign_in else "none",
                    created_by=request.user,
                )
                audit.record("server_added", request.user, server, detail={"url": url})
        except IntegrityError:
            raise GatewayError("This server is already added.", code="duplicate")
        return Response(self.server_data(server), status=status.HTTP_201_CREATED)


class ServerDetailView(GatewayView):
    admin_methods = ("PATCH", "DELETE")

    def get(self, request, pk):
        return Response(self.server_data(self.get_server(pk)))

    def patch(self, request, pk):
        server = self.get_server(pk)
        data = self.validated(ServerUpdateSerializer)
        with transaction.atomic():
            for name, value in data.items():
                setattr(server, name, value)
            if data:
                server.save(update_fields=list(data))
                audit.record("server_updated", request.user, server, detail=data)
        return Response(self.server_data(server))

    def delete(self, request, pk):
        server = self.get_server(pk)
        connections = McpConnection.objects.filter(server=server).select_related(
            "client"
        )
        for connection in connections:
            oauth.disconnect(connection)
        with transaction.atomic():
            audit.record("server_removed", request.user, server)
            server.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class OAuthAppView(GatewayView):
    """An admin enters the app they created at the provider."""

    admin_methods = ("PUT", "DELETE")

    def put(self, request, pk):
        server = self.get_server(pk)
        data = self.validated(OAuthAppSerializer)
        oauth.save_manual_client(
            server, data["client_id"].strip(), data["client_secret"].strip()
        )
        audit.record("app_details_saved", request.user, server)
        return Response(self.server_data(server))

    def delete(self, request, pk):
        server = self.get_server(pk)
        # Sign-ins made with this app stop working, so they go too.
        for connection in McpConnection.objects.filter(
            server=server, client__source="manual"
        ).select_related("client"):
            oauth.disconnect(connection)
        server.oauth_clients.filter(source="manual").delete()
        audit.record("app_details_removed", request.user, server)
        return Response(status=status.HTTP_204_NO_CONTENT)


class ConnectionView(GatewayView):
    """Each person signs in and out for themselves."""

    throttle_scope = "mcp_connect"

    def post(self, request, pk):
        server = self.get_server(pk)
        if not server.is_enabled:
            raise NotAllowed("This server is turned off.")
        connector = catalog.BY_KEY.get(server.catalog_key)
        address = oauth.start(
            request.user, server, connector.scopes if connector else ""
        )
        return Response({"authorization_url": address})

    def delete(self, request, pk):
        server = self.get_server(pk)
        connection = (
            McpConnection.objects.select_related("client")
            .filter(server=server, user=request.user)
            .first()
        )
        if connection:
            revoked = oauth.disconnect(connection)
            audit.record(
                "disconnected", request.user, server, detail={"revoked": revoked}
            )
        return Response(status=status.HTTP_204_NO_CONTENT)


class AlertAccountView(GatewayView):
    """An admin lends their own sign-in for investigating alerts (D15)."""

    admin_methods = ("PUT", "DELETE")

    def put(self, request, pk):
        server = self.get_server(pk)
        ready = service.connection_status(request.user, server)
        if ready not in ("connected", "not_needed"):
            raise NeedsSignIn("Sign in to this connector first.")
        return self._save(server, request.user, "alert_account_set")

    def delete(self, request, pk):
        return self._save(self.get_server(pk), None, "alert_account_removed")

    def _save(self, server, user, event):
        with transaction.atomic():
            server.alert_user = user
            server.save(update_fields=["alert_user"])
            audit.record(event, self.request.user, server)
        return Response(self.server_data(server))


class CallbackView(GatewayView):
    throttle_scope = "mcp_connect"

    def post(self, request):
        data = self.validated(CallbackSerializer)
        connection = oauth.finish(
            request.user, data["state"], data["code"], data["iss"], data["error"]
        )
        audit.record("connected", request.user, connection.server)
        server = connection.server
        # 3.3: load the tools after an admin's first sign-in, not on a later click.
        if request.user.role == "admin" and server.tools_synced_at is None:
            try:
                service.sync_tools(request.user, server)
                server.refresh_from_db()
            except GatewayError as exc:
                logger.warning("Could not load tools after sign-in: %s", exc.code)
        return Response(self.server_data(server))


class TestView(GatewayView):
    """Checks the server with the person's own sign-in. Changes nothing."""

    def post(self, request, pk):
        server = self.get_server(pk)
        return Response({"tools": service.count_tools(request.user, server)})


class SyncToolsView(GatewayView):
    admin_methods = ("POST",)

    def post(self, request, pk):
        return Response(service.sync_tools(request.user, self.get_server(pk)))


class ToolListView(GatewayView):
    def get(self, request, pk):
        server = self.get_server(pk)
        tools = server.tools.all()
        # Only team-approved tools are visible to everyone else.
        if request.user.role != "admin":
            tools = tools.filter(allowed=True, status="reviewed")
        return Response(McpToolSerializer(tools, many=True).data)


class ToolDetailView(GatewayView):
    admin_methods = ("PATCH",)

    def patch(self, request, pk):
        data = self.validated(ToolReviewSerializer)
        tool = service.review_tool(
            request.user, pk, data["allowed"], data["risk_tier"], data["fingerprint"]
        )
        if tool is None:
            return Response(status=status.HTTP_404_NOT_FOUND)
        return Response(McpToolSerializer(tool).data)


class BulkReviewView(GatewayView):
    """Review many tools of one server at once, so the rate limit is not hit (3.2)."""

    admin_methods = ("POST",)

    def post(self, request, pk):
        server = self.get_server(pk)
        data = self.validated(BulkReviewSerializer)
        mine = set(
            McpTool.objects.filter(server=server).values_list("pk", flat=True)
        )
        reviewed, errors = [], []
        for item in data["tools"]:
            if item["id"] not in mine:
                errors.append({"id": str(item["id"]), "detail": "Not a tool of this connector."})
                continue
            try:
                service.review_tool(
                    request.user, item["id"], data["allowed"], data["risk_tier"],
                    item["fingerprint"],
                )
            except GatewayError as exc:
                errors.append({"id": str(item["id"]), "detail": str(exc)})
                continue
            reviewed.append(str(item["id"]))
        return Response({"reviewed": reviewed, "errors": errors})


class ToolCallView(GatewayView):
    def post(self, request, pk):
        tool = get_object_or_404(
            McpTool.objects.select_related("server"),
            pk=pk,
            server__org=request.user.org,
        )
        if not tool.allowed and request.user.role != "admin":
            return Response(status=status.HTTP_404_NOT_FOUND)
        result = service.call_tool(
            request.user, tool, request.data.get("arguments", {})
        )
        return Response(
            {
                "is_error": result.is_error,
                "content": result.content,
                "structured": result.structured,
                "truncated": result.truncated,
            }
        )


class AuditView(GatewayView):
    admin_methods = ("GET",)

    def get(self, request):
        entries = AuditEntry.objects.filter(org_id=request.user.org_id)
        before = request.query_params.get("before", "")
        if before.isdigit():
            entries = entries.filter(sequence__lt=int(before))
        return Response(AuditEntrySerializer(entries[:100], many=True).data)


class AuditVerifyView(GatewayView):
    admin_methods = ("GET",)

    def get(self, request):
        ok, checked, bad = audit.verify_chain(request.user.org_id)
        return Response({"ok": ok, "checked": checked, "first_bad": bad})
