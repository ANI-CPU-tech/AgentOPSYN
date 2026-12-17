import uuid

from django.db import transaction
from django.utils import timezone
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import IsAdmin, IsAdminOrEngineer
from agent import runner
from agent.guard import keep_unchanged
from gateway import service
from gateway.errors import GatewayError
from gateway.models import McpTool

from . import executor
from .models import AgentAction, AuditLog
from .serializers import AgentActionSerializer, AuditLogSerializer

RISK_LEVELS = {0: "low", 1: "medium", 2: "high", 3: "critical"}
MAX_PAYLOAD_KEYS = 100


def _write_audit_log(action, actor, event, detail=""):
    """Helper — writes an append-only AuditLog entry."""
    AuditLog.objects.create(
        action=action,
        org=action.org,
        actor=actor,
        event=event,
        detail=detail,
        snapshot={
            "action_type": action.action_type,
            "risk_level": action.risk_level,
            "status": action.status,
            "payload": action.payload,
            "approved_payload": action.approved_payload,
            "retry_count": action.retry_count,
            "verification": action.verification,
            "undo_status": action.undo_status,
        },
    )


def _tool_for(action):
    payload = action.payload or {}
    if not payload.get("tool_id"):
        return None
    return (
        McpTool.objects.select_related("server")
        .filter(pk=payload["tool_id"], server__org_id=action.org_id)
        .first()
    )


def _risk_for(tool):
    tier = max(int(tool.risk_tier), 1)
    return RISK_LEVELS[tier], tier


def _recheck_for_approval(user, action):
    """Returns (tool, error_response). Checks the exact tool and inputs again."""
    if action.action_type != "mcp_tool":
        return None, Response(
            {"detail": "This action type is not supported any more."},
            status=status.HTTP_409_CONFLICT,
        )
    tool = _tool_for(action)
    if tool is None:
        return None, Response(
            {"detail": "The tool is no longer available."},
            status=status.HTTP_409_CONFLICT,
        )
    if not service.offerable(tool):
        return None, Response(
            {"detail": "This tool is turned off or must be reviewed by an admin."},
            status=status.HTTP_409_CONFLICT,
        )
    payload = action.payload or {}
    if payload.get("fingerprint") != tool.fingerprint:
        return None, Response(
            {"detail": "The tool changed after this change was suggested."},
            status=status.HTTP_409_CONFLICT,
        )
    arguments = payload.get("arguments") or {}
    try:
        service.check_arguments(tool, arguments, service.MAX_AI_ARGUMENT_BYTES)
        decision, reason = service.decide(user, tool)
    except GatewayError as exc:
        return None, Response(
            {"detail": str(exc), "code": exc.code}, status=exc.status_code
        )
    if decision != "needs_approval":
        return None, Response(
            {"detail": f"This change may not run: {reason}"},
            status=status.HTTP_409_CONFLICT,
        )
    if tool.server.auth_type == "oauth":
        state = service.connection_status(user, tool.server)
        if state != "connected":
            return None, Response(
                {
                    "detail": "Sign in to this connector with your own account first.",
                    "code": "needs_sign_in",
                },
                status=status.HTTP_409_CONFLICT,
            )
    return tool, None


class PendingActionsView(APIView):
    permission_classes = [IsAdminOrEngineer]

    def get(self, request):
        actions = AgentAction.objects.filter(
            org=request.user.org, status="pending"
        ).order_by("-created_at")
        return Response(AgentActionSerializer(actions, many=True).data)


class ActionDetailView(APIView):
    permission_classes = [IsAdminOrEngineer]

    def _get_action(self, pk, org):
        try:
            return AgentAction.objects.get(pk=pk, org=org)
        except AgentAction.DoesNotExist:
            return None

    def get(self, request, pk):
        action = self._get_action(pk, request.user.org)
        if not action:
            return Response(status=status.HTTP_404_NOT_FOUND)
        return Response(AgentActionSerializer(action).data)

    def put(self, request, pk):
        """Edit inputs before approval. The tool and its version cannot change."""
        new_arguments = request.data.get("arguments", request.data.get("payload"))
        if not isinstance(new_arguments, dict):
            return Response(
                {"detail": "arguments must be an object."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if len(new_arguments) > MAX_PAYLOAD_KEYS:
            return Response(
                {"detail": "Too many inputs."}, status=status.HTTP_400_BAD_REQUEST
            )

        with transaction.atomic():
            action = (
                AgentAction.objects.select_for_update()
                .filter(pk=pk, org=request.user.org)
                .first()
            )
            if action is None:
                return Response(status=status.HTTP_404_NOT_FOUND)
            if action.status != "pending":
                return Response(
                    {"detail": "Only pending actions can be edited."},
                    status=status.HTTP_409_CONFLICT,
                )
            if action.action_type != "mcp_tool":
                return Response(
                    {"detail": "This action type cannot be edited."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            tool = _tool_for(action)
            if tool is None:
                return Response(
                    {"detail": "The tool is no longer available."},
                    status=status.HTTP_409_CONFLICT,
                )
            if not service.offerable(tool):
                return Response(
                    {"detail": "This tool is turned off or must be reviewed by an admin."},
                    status=status.HTTP_409_CONFLICT,
                )
            if (action.payload or {}).get("fingerprint") != tool.fingerprint:
                return Response(
                    {"detail": "The tool changed after this change was suggested."},
                    status=status.HTTP_409_CONFLICT,
                )
            try:
                service.check_arguments(
                    tool, new_arguments, service.MAX_AI_ARGUMENT_BYTES
                )
            except GatewayError as exc:
                return Response(
                    {"detail": str(exc), "code": exc.code}, status=exc.status_code
                )

            # The risk is decided by the tool's reviewed tier, not by the editor.
            risk_level, tier = _risk_for(tool)
            old_payload = action.payload or {}
            action.payload = {
                **old_payload,
                "arguments": new_arguments,
                "risk_tier": tier,
                # D31: a warning stays only while its field keeps the copied value.
                "warnings": keep_unchanged(
                    old_payload.get("warnings"),
                    old_payload.get("arguments") or {},
                    new_arguments,
                ),
            }
            action.risk_level = risk_level
            action.impact_summary = (
                f"{tool.server.name}: {tool.name}\n"
                f"Risk tier: {tier} ({risk_level})\n"
                f"Inputs: {new_arguments}"
            )
            action.save(
                update_fields=["payload", "risk_level", "impact_summary", "updated_at"]
            )
            _write_audit_log(
                action, request.user, "edited", "Inputs modified before approval"
            )
        return Response(AgentActionSerializer(action).data)


class ApproveActionView(APIView):
    permission_classes = [IsAdminOrEngineer]

    def post(self, request, pk):
        with transaction.atomic():
            action = (
                AgentAction.objects.select_for_update()
                .filter(pk=pk, org=request.user.org)
                .first()
            )
            if action is None:
                return Response(status=status.HTTP_404_NOT_FOUND)
            if action.status != "pending":
                return Response(
                    {"detail": "Someone already decided on this action."},
                    status=status.HTTP_409_CONFLICT,
                )

            tool, error = _recheck_for_approval(request.user, action)
            if error:
                return error

            now = timezone.now()
            # The approval binds the exact payload the approver saw. Editing
            # after this point is refused because the status is no longer pending.
            action.status = "approved"
            action.approved_by = request.user
            action.approved_at = now
            action.approved_payload = action.payload
            action.execution_key = uuid.uuid4()
            action.updated_at = now
            action.save(
                update_fields=[
                    "status",
                    "approved_by",
                    "approved_at",
                    "approved_payload",
                    "execution_key",
                    "updated_at",
                ]
            )
            _write_audit_log(action, request.user, "approved", "Inputs approved exactly")

        # Execution is separate so the request returns quickly. The scheduler
        # picks up an approved action if this message is lost.
        queued = True
        try:
            executor.run_action.delay(str(action.pk))
        except Exception:
            queued = False
        detail = (
            "Approved. The action is running and will be checked."
            if queued
            # Say the truth: the scheduler queues it again within 5 minutes (2.3).
            else "Approved, but it could not be queued yet. It starts within 5 minutes."
        )
        return Response(
            {
                "status": action.status,
                "queued": queued,
                "risk_level": action.risk_level,
                "detail": detail,
            },
            status=status.HTTP_202_ACCEPTED,
        )


class RejectActionView(APIView):
    permission_classes = [IsAdminOrEngineer]

    def post(self, request, pk):
        reason = str(request.data.get("reason") or "No reason provided.")[:2000]
        with transaction.atomic():
            action = (
                AgentAction.objects.select_for_update()
                .filter(pk=pk, org=request.user.org)
                .first()
            )
            if action is None:
                return Response(status=status.HTTP_404_NOT_FOUND)
            if action.status != "pending":
                return Response(
                    {"detail": f"Action is already {action.status}."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            now = timezone.now()
            action.status = "rejected"
            action.rejection_reason = reason
            action.updated_at = now
            action.save(
                update_fields=["status", "rejection_reason", "updated_at"]
            )
            _write_audit_log(action, request.user, "rejected", reason)
        if action.run_id and not action.run.actions.filter(status="pending").exists():
            runner.enqueue(action.run_id)
        return Response({"status": "rejected", "reason": reason})


class UndoActionView(APIView):
    permission_classes = [IsAdminOrEngineer]

    def post(self, request, pk):
        action = AgentAction.objects.filter(pk=pk, org=request.user.org).first()
        if action is None:
            return Response(status=status.HTTP_404_NOT_FOUND)
        if not executor.ran(action):
            return Response(
                {"detail": "Only a change that ran can be undone."},
                status=status.HTTP_409_CONFLICT,
            )
        if action.undo_status not in ("available", "failed") or not action.undo_payload:
            return Response(
                {"detail": "This action has no undo."},
                status=status.HTTP_409_CONFLICT,
            )
        _write_audit_log(action, request.user, "undo_started", "Undo requested")
        # The worker claims the undo atomically, so two clicks cannot both run it.
        try:
            executor.run_undo.delay(str(action.pk))
            queued = True
        except Exception:
            queued = False
        if not queued:
            return Response(
                {"detail": "The undo could not be queued. Try again."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        return Response(
            {"status": action.status, "undo_status": "queued"},
            status=status.HTTP_202_ACCEPTED,
        )


class ActionStatusView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        try:
            action = AgentAction.objects.get(pk=pk, org=request.user.org)
        except AgentAction.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)
        return Response(
            {
                "status": action.status,
                "retry_count": action.retry_count,
                "execution_result": action.execution_result,
                "verification": action.verification,
                "undo_status": action.undo_status,
                "undo_result": action.undo_result,
                "paged_at": action.paged_at,
                "page_result": action.page_result,
                "approved_at": action.approved_at,
                "executed_at": action.executed_at,
                "runbook_id": str(action.runbook_id) if action.runbook_id else None,
            }
        )


class AuditLogView(APIView):
    """Immutable full audit trail — Admin only."""

    permission_classes = [IsAdmin]

    def get(self, request):
        logs = (
            AuditLog.objects.filter(org=request.user.org)
            .select_related("action", "actor")
            .order_by("-created_at")[:200]
        )
        return Response(AuditLogSerializer(logs, many=True).data)
