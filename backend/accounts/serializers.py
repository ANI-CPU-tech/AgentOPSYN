import hashlib
import secrets
from datetime import timedelta
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import transaction
from django.utils import timezone
from django.utils.text import slugify
from rest_framework import serializers
from .models import User, Organization, APIKey, Team, Invite


def hash_token(raw: str) -> str:
    return hashlib.sha256(raw.encode()).hexdigest()


class RegisterSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=8, max_length=128)
    org_name = serializers.CharField(max_length=255, required=False, allow_blank=True)
    invite_code = serializers.CharField(
        max_length=128, required=False, allow_blank=True
    )

    def validate_email(self, value):
        value = value.strip().lower()
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("A user with this email already exists!")
        return value

    def validate(self, data):
        if bool(data.get("org_name")) == bool(data.get("invite_code")):
            raise serializers.ValidationError(
                "Provide either an organization name or an invite code."
            )
        try:
            validate_password(data["password"], User(email=data["email"]))
        except DjangoValidationError as exc:
            raise serializers.ValidationError({"password": exc.messages})
        return data

    @transaction.atomic
    def create(self, validated_data):
        code = validated_data.get("invite_code")
        if code:
            invite = (
                Invite.objects.select_for_update()
                .filter(token_hash=hash_token(code))
                .first()
            )
            if invite is None or not invite.is_usable:
                raise serializers.ValidationError(
                    {"invite_code": "This invite code is invalid or has expired."}
                )
            invite.used_at = timezone.now()
            invite.save(update_fields=["used_at"])
            org, role = invite.org, invite.role
        else:
            org = self._create_org(validated_data["org_name"])
            role = "admin"

        return User.objects.create_user(
            email=validated_data["email"],
            password=validated_data["password"],
            org=org,
            role=role,
        )

    @staticmethod
    def _create_org(name):
        base_slug = slugify(name)[:90] or "org"
        slug = base_slug
        counter = 1
        while Organization.objects.filter(slug=slug).exists():
            slug = f"{base_slug}-{counter}"
            counter += 1
        return Organization.objects.create(name=name, slug=slug)


class InviteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Invite
        fields = ["id", "role", "expires_at", "used_at", "created_at"]
        read_only_fields = ["id", "expires_at", "used_at", "created_at"]

    def create(self, validated_data):
        request = self.context["request"]
        raw = secrets.token_urlsafe(32)
        invite = Invite.objects.create(
            org=request.user.org,
            created_by=request.user,
            role=validated_data.get("role", "engineer"),
            token_hash=hash_token(raw),
            expires_at=timezone.now() + timedelta(days=7),
        )
        invite.raw_code = raw
        return invite


class UserSerializer(serializers.ModelSerializer):
    org_id = serializers.UUIDField(source="org.id", read_only=True)
    org_name = serializers.CharField(source="org.name", read_only=True)
    team_id = serializers.UUIDField(source="team.id", read_only=True, allow_null=True)
    team_name = serializers.CharField(
        source="team.name", read_only=True, allow_null=True
    )

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "role",
            "org_id",
            "org_name",
            "team_id",
            "team_name",
            "created_at",
        ]
        read_only_fields = ["id", "org_id", "org_name", "created_at"]


class UpdateProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["email"]

    def validate_email(self, value):
        value = value.strip().lower()
        user = self.context["request"].user
        if User.objects.exclude(pk=user.pk).filter(email__iexact=value).exists():
            raise serializers.ValidationError("This email is already in use.")
        return value


class APIKeySerializer(serializers.ModelSerializer):
    raw_key = serializers.SerializerMethodField()

    class Meta:
        model = APIKey
        fields = ["id", "label", "raw_key", "created_at", "revoked_at", "is_active"]
        read_only_fields = ["id", "created_at", "revoked_at", "is_active"]

    def get_raw_key(self, obj):
        return self.context.get("raw_key")


class CreateAPIKeySerializer(serializers.Serializer):
    label = serializers.CharField(max_length=100)

    def create(self, validated_data):
        user = self.context["request"].user
        raw_key = secrets.token_urlsafe(40)
        key_hash = hashlib.sha256(raw_key.encode()).hexdigest()
        api_key = APIKey.objects.create(
            label=validated_data["label"],
            key_hash=key_hash,
            user=user,
            org=user.org,
        )
        api_key._raw_key = raw_key
        return api_key


class TeamSerializer(serializers.ModelSerializer):
    class Meta:
        model = Team
        fields = ["id", "name", "repo_full_name", "created_at"]
        read_only_fields = ["id", "created_at"]
