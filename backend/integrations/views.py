import json
import re
import secrets

from django.conf import settings
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from accounts.models import User
from accounts.permissions import IsAdmin
from agent import alerts, llm, runner
from .adapters import get_adapter
from .crypto import decrypt_credential, encrypt_credential
from .models import Event, SlackUser, WebhookEndpoint
from .serializers import EventSerializer, WebhookEndpointSerializer
from .tasks import (
    normalize_and_embed,
    post_slack_answer,
    post_slack_channel_answer,
)
from .webhooks import verify_signature

MAX_WEBHOOK_BYTES = 1_000_000
MENTION = re.compile(r"<@[A-Z0-9]+>", re.IGNORECASE)


def _ingest(source, payload, headers, org, signed=False):
    """Save one event and queue it. A repeat of the same event is skipped."""
    if not isinstance(payload, dict):
        return Response(
            {"detail": "Expected a JSON object."}, status=status.HTTP_400_BAD_REQUEST
        )
    adapter = get_adapter(source)
    try:
        key = adapter.get_idempotency_key(payload, headers)[:255]
        normalized = adapter.normalize(payload, headers)
    except Exception:
        return Response(
            {"detail": "Could not read this event."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    event, created = Event.objects.get_or_create(
        org=org,
        idempotency_key=key,
        defaults={
            "source": source,
            "event_type": str(normalized["event_type"])[:100],
            "raw_payload": payload,
            "normalized_payload": normalized,
        },
    )
    if signed:
        # Unsigned events could be fake, so they never start the AI.
        alerts.start(event)
    # A "pending" repeat means queueing failed the first time, so queue it again.
    if not created and event.embedding_status != "pending":
        return Response({"detail": "duplicate, skipped"}, status=status.HTTP_200_OK)
    normalize_and_embed.delay(str(event.id))
    return Response({"event_id": str(event.id)}, status=status.HTTP_202_ACCEPTED)


class SignedWebhookView(APIView):
    """Each organization has its own address and secret per provider."""

    authentication_classes = []
    permission_classes = []
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "webhook"

    def _slack_user(self, endpoint, slack_user_id):
        if not slack_user_id:
            return None
        link = (
            SlackUser.objects.select_related("user")
            .filter(org_id=endpoint.org_id, slack_user_id=slack_user_id)
            .first()
        )
        if link is None or not link.user.is_active:
            return None
        return link.user

    def _start(self, user, text, endpoint, response_url="", channel="", thread_ts=""):
        text = text.replace("\x00", "").strip()
        if not text:
            return Response(
                {
                    "response_type": "ephemeral",
                    "text": "Ask a question after the command, for example: /opsyn why is checkout slow?",
                }
            )
        if len(text) > 4000:
            text = text[:4000]
        if not llm.is_configured():
            return Response(
                {"response_type": "ephemeral", "text": "The AI model is not set up."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        try:
            run = runner.start_question(user, text, "slack")
        except (runner.TooBusy, llm.LimitReached) as exc:
            return Response(
                {"response_type": "ephemeral", "text": str(exc)},
                status=status.HTTP_429_TOO_MANY_REQUESTS,
            )
        if response_url:
            post_slack_answer.delay(str(run.pk), response_url)
        elif channel:
            post_slack_channel_answer.delay(str(run.pk), channel, thread_ts)
        return Response(
            {
                "response_type": "ephemeral",
                "text": (
                    "Working on it. The answer will appear here, and the full "
                    f"record is at {settings.FRONTEND_URL}/dashboard"
                ),
            }
        )

    def _slash_command(self, endpoint, payload):
        if payload.get("command") not in ("/opsyn", "/agentopsyn"):
            return Response(
                {"response_type": "ephemeral", "text": "Unknown command."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        # Slack retries a slow command. The first one already started the work.
        if str(payload.get("retry_num") or payload.get("X-Slack-Retry-Num") or "0") != "0":
            return Response({"response_type": "ephemeral", "text": "Still working."})
        user = self._slack_user(endpoint, payload.get("user_id"))
        if user is None:
            return Response(
                {
                    "response_type": "ephemeral",
                    "text": (
                        "Your Slack account is not linked to AgentOPSYN. Ask an "
                        "admin to link it on the Connectors page."
                    ),
                },
                status=status.HTTP_403_FORBIDDEN,
            )
        return self._start(
            user,
            payload.get("text", ""),
            endpoint,
            response_url=str(payload.get("response_url") or ""),
        )

    def _event(self, endpoint, payload):
        if payload.get("type") == "url_verification":
            return Response({"challenge": str(payload.get("challenge", ""))})
        if payload.get("type") != "event_callback":
            return Response({"ok": True})
        event = payload.get("event") or {}
        if event.get("type") not in ("app_mention", "message"):
            return Response({"ok": True})
        if event.get("bot_id") or event.get("subtype") == "bot_message":
            return Response({"ok": True})
        user = self._slack_user(endpoint, event.get("user"))
        if user is None:
            return Response({"ok": True})
        text = MENTION.sub(" ", str(event.get("text") or ""))
        if not text.strip() or text.strip() in ("help", "hi", "hello"):
            text = "Say what you need, for example: why is checkout slow?"
        self._start(
            user,
            text,
            endpoint,
            channel=str(event.get("channel") or ""),
            thread_ts=str(event.get("thread_ts") or event.get("ts") or ""),
        )
        return Response({"ok": True})

    def post(self, request, pk):
        endpoint = (
            WebhookEndpoint.objects.select_related("org")
            .filter(pk=pk, is_active=True)
            .first()
        )
        if endpoint is None:
            return Response(status=status.HTTP_404_NOT_FOUND)

        # The signature covers the exact bytes, so read them before parsing.
        body = request._request.body
        if len(body) > MAX_WEBHOOK_BYTES:
            return Response(status=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE)
        secret = decrypt_credential(endpoint.secret)
        if not verify_signature(endpoint.source, secret, body, request.headers):
            return Response(
                {"detail": "Invalid signature."}, status=status.HTTP_401_UNAUTHORIZED
            )

        # Slack retries slow commands and events. The first request already
        # started the work, so a retry must not start it again.
        if endpoint.source == "slack" and request.headers.get(
            "X-Slack-Retry-Num", "0"
        ) not in ("", "0"):
            return Response({"ok": True})

        if endpoint.source == "slack" and "form" in (request.content_type or ""):
            payload = request._request.POST
            return self._slash_command(endpoint, payload)
        try:
            payload = json.loads(body)
        except ValueError:
            return Response(
                {"detail": "Invalid JSON."}, status=status.HTTP_400_BAD_REQUEST
            )
        if endpoint.source == "slack":
            return self._event(endpoint, payload)
        return _ingest(
            endpoint.source, payload, request.headers, endpoint.org, signed=True
        )


class SlackUserView(APIView):
    """Admins link a Slack account to an AgentOPSYN person, one per company."""

    permission_classes = [IsAdmin]

    def get(self, request):
        links = SlackUser.objects.filter(org=request.user.org).select_related("user")
        return Response(
            [
                {
                    "id": str(link.id),
                    "slack_user_id": link.slack_user_id,
                    "email": link.user.email,
                }
                for link in links
            ]
        )

    def post(self, request):
        slack_user_id = str(request.data.get("slack_user_id") or "").strip()
        email = str(request.data.get("email") or "").strip().lower()
        if not slack_user_id or not email:
            return Response(
                {"detail": "slack_user_id and email are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user = User.objects.filter(email=email, org=request.user.org).first()
        if user is None:
            return Response(
                {"detail": "No person in this company has that email."},
                status=status.HTTP_404_NOT_FOUND,
            )
        link, created = SlackUser.objects.update_or_create(
            org=request.user.org,
            slack_user_id=slack_user_id,
            defaults={"user": user},
        )
        return Response(
            {
                "id": str(link.id),
                "slack_user_id": link.slack_user_id,
                "email": link.user.email,
            },
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )


class SlackUserDetailView(APIView):
    permission_classes = [IsAdmin]

    def delete(self, request, pk):
        deleted, _ = SlackUser.objects.filter(
            pk=pk, org=request.user.org
        ).delete()
        if not deleted:
            return Response(status=status.HTTP_404_NOT_FOUND)
        return Response(status=status.HTTP_204_NO_CONTENT)


class WebhookEndpointView(APIView):
    """Admins create, list, and remove signed webhook addresses."""

    permission_classes = [IsAdmin]

    def get(self, request):
        endpoints = WebhookEndpoint.objects.filter(org=request.user.org)
        return Response(WebhookEndpointSerializer(endpoints, many=True).data)

    def post(self, request):
        source = request.data.get("source")
        if source not in dict(WebhookEndpoint.SOURCE_CHOICES):
            return Response(
                {"detail": "Unknown source."}, status=status.HTTP_400_BAD_REQUEST
            )
        # Slack gives you its signing secret. For the others we create one.
        given = str(request.data.get("secret") or "").strip()
        if source == "slack" and not given:
            return Response(
                {"detail": "Paste the Slack signing secret."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        secret = given or secrets.token_urlsafe(32)
        if len(secret) < 16:
            return Response(
                {"detail": "The secret must have at least 16 characters."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        endpoint, _ = WebhookEndpoint.objects.update_or_create(
            org=request.user.org,
            source=source,
            defaults={"secret": encrypt_credential(secret), "is_active": True},
        )
        data = WebhookEndpointSerializer(endpoint).data
        if not given:
            data["secret"] = secret  # Shown only once.
        return Response(data, status=status.HTTP_201_CREATED)


class WebhookEndpointDetailView(APIView):
    permission_classes = [IsAdmin]

    def delete(self, request, pk):
        deleted, _ = WebhookEndpoint.objects.filter(
            pk=pk, org=request.user.org
        ).delete()
        if not deleted:
            return Response(status=status.HTTP_404_NOT_FOUND)
        return Response(status=status.HTTP_204_NO_CONTENT)


class EventListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        events = Event.objects.filter(org=request.user.org).order_by("-ingested_at")[
            :100
        ]
        return Response(EventSerializer(events, many=True).data)


class EventDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        try:
            event = Event.objects.get(pk=pk, org=request.user.org)
        except Event.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)
        return Response(EventSerializer(event).data)
