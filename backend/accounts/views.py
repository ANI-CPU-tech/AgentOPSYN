import hashlib
import uuid

from django.conf import settings
from django.contrib.auth.hashers import make_password
from django.db import IntegrityError, transaction
from django.utils import timezone
from rest_framework import status
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.permissions import AllowAny, BasePermission, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle, SimpleRateThrottle
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
from rest_framework_simplejwt.serializers import TokenRefreshSerializer
from rest_framework_simplejwt.tokens import RefreshToken

from .models import APIKey, Invite, Team, User
from .serializers import (
    RegisterSerializer,
    UserSerializer,
    UpdateProfileSerializer,
    APIKeySerializer,
    CreateAPIKeySerializer,
    InviteSerializer,
    TeamSerializer,
)
from .authentication import end_access_token
from .permissions import IsAdmin


def _session_response(user, status_code=status.HTTP_200_OK):
    """Access token goes in the body; refresh token only in an HttpOnly cookie."""
    refresh = RefreshToken.for_user(user)
    response = Response(
        {"access": str(refresh.access_token), "user": UserSerializer(user).data},
        status=status_code,
    )
    _set_refresh_cookie(response, str(refresh))
    return response


def _set_refresh_cookie(response, token):
    response.set_cookie(
        settings.REFRESH_COOKIE_NAME,
        token,
        max_age=int(settings.SIMPLE_JWT["REFRESH_TOKEN_LIFETIME"].total_seconds()),
        path=settings.REFRESH_COOKIE_PATH,
        httponly=True,
        secure=not settings.DEBUG,
        samesite="Strict",
    )


def _clear_refresh_cookie(response):
    response.delete_cookie(
        settings.REFRESH_COOKIE_NAME,
        path=settings.REFRESH_COOKIE_PATH,
        samesite="Strict",
    )
    return response


class HasCustomHeader(BasePermission):
    """Cookie endpoints need this header. Other sites cannot send it without CORS."""

    def has_permission(self, request, view):
        return request.headers.get("X-Requested-With") == "XMLHttpRequest"


class LoginEmailThrottle(SimpleRateThrottle):
    scope = "login_email"

    def get_cache_key(self, request, view):
        email = str(request.data.get("email", "")).strip().lower()
        if not email:
            return None
        return self.cache_format % {
            "scope": self.scope,
            "ident": hashlib.sha256(email.encode()).hexdigest(),
        }


class RegisterView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "register"

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return _session_response(serializer.save(), status.HTTP_201_CREATED)


class LoginView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle, LoginEmailThrottle]
    throttle_scope = "login"

    def post(self, request):
        email = str(request.data.get("email", "")).strip()
        password = str(request.data.get("password", ""))

        # Older accounts may be stored with capital letters.
        user = (
            User.objects.filter(email=email.lower()).first()
            or User.objects.filter(email__iexact=email).first()
        )
        if user is None:
            # Same work for unknown emails, so timing does not reveal accounts.
            make_password(password)
        if user is None or not user.check_password(password) or not user.is_active:
            return Response(
                {"detail": "Invalid email or password."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        user.last_login_at = timezone.now()
        user.save(update_fields=["last_login_at"])
        return _session_response(user)


class RefreshView(APIView):
    authentication_classes = []
    permission_classes = [HasCustomHeader]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "refresh"

    def post(self, request):
        raw = request.COOKIES.get(settings.REFRESH_COOKIE_NAME)
        denied = Response(
            {"detail": "Please log in again."}, status=status.HTTP_401_UNAUTHORIZED
        )
        if not raw:
            return denied
        serializer = TokenRefreshSerializer(data={"refresh": raw})
        try:
            user_id = RefreshToken(raw).get("user_id")
            if not User.objects.filter(pk=user_id, is_active=True).exists():
                return _clear_refresh_cookie(denied)
            serializer.is_valid(raise_exception=True)
        except (TokenError, InvalidToken, AuthenticationFailed):
            return _clear_refresh_cookie(denied)
        response = Response({"access": serializer.validated_data["access"]})
        _set_refresh_cookie(response, serializer.validated_data["refresh"])
        return response


class LogoutView(APIView):
    authentication_classes = []
    permission_classes = [HasCustomHeader]

    def post(self, request):
        # S15: the access token stops working now, not in 15 minutes.
        header = request.headers.get("Authorization", "")
        if header.startswith("Bearer "):
            end_access_token(header[7:].strip())
        raw = request.COOKIES.get(settings.REFRESH_COOKIE_NAME)
        if raw:
            try:
                RefreshToken(raw).blacklist()
            except TokenError:
                pass  # Already expired or cancelled.
        return _clear_refresh_cookie(Response(status=status.HTTP_204_NO_CONTENT))


class InviteListCreateView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request):
        invites = Invite.objects.filter(org=request.user.org).order_by("-created_at")
        return Response(InviteSerializer(invites[:100], many=True).data)

    def post(self, request):
        serializer = InviteSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        invite = serializer.save()
        # The code is shown only once. We store just its hash.
        return Response(
            {**InviteSerializer(invite).data, "code": invite.raw_code},
            status=status.HTTP_201_CREATED,
        )


class InviteDetailView(APIView):
    permission_classes = [IsAdmin]

    def delete(self, request, pk):
        deleted, _ = Invite.objects.filter(
            pk=pk, org=request.user.org, used_at__isnull=True
        ).delete()
        if not deleted:
            return Response(status=status.HTTP_404_NOT_FOUND)
        return Response(status=status.HTTP_204_NO_CONTENT)


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UserSerializer(request.user).data)

    def put(self, request):
        serializer = UpdateProfileSerializer(
            request.user, data=request.data, partial=True, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(UserSerializer(request.user).data)


class APIKeyListCreateView(APIView):
    """Anyone may make a personal key for VS Code. It keeps their own role."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        keys = APIKey.objects.filter(org=request.user.org).select_related("user")
        if request.user.role != "admin":
            keys = keys.filter(user=request.user)
        return Response(APIKeySerializer(keys, many=True).data)

    def post(self, request):
        serializer = CreateAPIKeySerializer(
            data=request.data, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        api_key = serializer.save()
        return Response(
            APIKeySerializer(api_key, context={"raw_key": api_key._raw_key}).data,
            status=status.HTTP_201_CREATED,
        )


class APIKeyRevokeView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, pk):
        keys = APIKey.objects.filter(pk=pk, org=request.user.org)
        if request.user.role != "admin":
            keys = keys.filter(user=request.user)
        key = keys.first()
        if key is None:
            return Response(
                {"detail": "API Key not found"}, status=status.HTTP_404_NOT_FOUND
            )
        key.revoked_at = timezone.now()
        key.save(update_fields=["revoked_at"])
        return Response(status=status.HTTP_204_NO_CONTENT)


class TeamListCreateView(APIView):
    """Everyone sees the company's teams; only admins create them (B18)."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        teams = Team.objects.filter(org=request.user.org).order_by("name")
        return Response(TeamSerializer(teams, many=True).data)

    def post(self, request):
        if request.user.role != "admin":
            return Response(
                {"detail": "Only an admin can create a team."},
                status=status.HTTP_403_FORBIDDEN,
            )
        serializer = TeamSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        repo = serializer.validated_data["repo_full_name"]
        duplicate = {"detail": "A team for this repository already exists."}
        if Team.objects.filter(org=request.user.org, repo_full_name=repo).exists():
            return Response(duplicate, status=status.HTTP_400_BAD_REQUEST)
        try:
            with transaction.atomic():
                serializer.save(org=request.user.org)
        except IntegrityError:  # Two admins at the same moment.
            return Response(duplicate, status=status.HTTP_400_BAD_REQUEST)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class AssignUserTeamView(APIView):
    """A person picks their own team; an admin can set anyone's (B18)."""

    permission_classes = [IsAuthenticated]

    def post(self, request, user_id):
        if request.user.role != "admin" and str(user_id) != str(request.user.id):
            return Response(
                {"detail": "Only an admin can change someone else's team."},
                status=status.HTTP_403_FORBIDDEN,
            )
        try:
            user_to_update = User.objects.get(id=user_id, org=request.user.org)
        except User.DoesNotExist:
            return Response(
                {"detail": "User not found."}, status=status.HTTP_404_NOT_FOUND
            )

        team_id = request.data.get("team_id")
        if team_id:
            try:
                team = Team.objects.get(id=uuid.UUID(str(team_id)), org=request.user.org)
            except (Team.DoesNotExist, ValueError):
                return Response(
                    {"detail": "Team not found."}, status=status.HTTP_400_BAD_REQUEST
                )
            user_to_update.team = team
        else:
            user_to_update.team = None

        user_to_update.save(update_fields=["team"])
        return Response(UserSerializer(user_to_update).data, status=status.HTTP_200_OK)
