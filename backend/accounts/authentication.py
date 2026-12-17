"""Access tokens that end at once on logout (S15, 4.8)."""

import time

from django.core.cache import cache
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
from rest_framework_simplejwt.tokens import AccessToken

KEY = "runwise:ended-token:{}"
USER_KEY = "runwise:sessions-ended:{}"


def end_access_token(raw):
    """Refuse this access token from now until it would have expired anyway."""
    try:
        token = AccessToken(raw)
    except TokenError:
        return  # Already invalid.
    left = int(token["exp"] - time.time())
    if left > 0:
        cache.set(KEY.format(token["jti"]), 1, timeout=left + 5)


def end_user_sessions(user):
    """End every sign-in of this person: refresh tokens now, access tokens issued before now."""
    from django.conf import settings
    from rest_framework_simplejwt.token_blacklist.models import (
        BlacklistedToken,
        OutstandingToken,
    )

    for token in OutstandingToken.objects.filter(user=user, blacklistedtoken__isnull=True):
        BlacklistedToken.objects.get_or_create(token=token)
    life = int(settings.SIMPLE_JWT["ACCESS_TOKEN_LIFETIME"].total_seconds())
    cache.set(USER_KEY.format(user.pk), int(time.time()), timeout=life + 5)


class EndableJWTAuthentication(JWTAuthentication):
    def get_validated_token(self, raw_token):
        token = super().get_validated_token(raw_token)
        if cache.get(KEY.format(token.get("jti", ""))):
            raise InvalidToken("This sign-in has ended. Sign in again.")
        ended = cache.get(USER_KEY.format(token.get("user_id", "")))
        if ended and token.get("iat", 0) < ended:
            raise InvalidToken("This sign-in has ended. Sign in again.")
        return token
