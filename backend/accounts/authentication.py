"""Access tokens that end at once on logout (S15, 4.8)."""

import time

from django.core.cache import cache
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
from rest_framework_simplejwt.tokens import AccessToken

KEY = "runwise:ended-token:{}"


def end_access_token(raw):
    """Refuse this access token from now until it would have expired anyway."""
    try:
        token = AccessToken(raw)
    except TokenError:
        return  # Already invalid.
    left = int(token["exp"] - time.time())
    if left > 0:
        cache.set(KEY.format(token["jti"]), 1, timeout=left + 5)


class EndableJWTAuthentication(JWTAuthentication):
    def get_validated_token(self, raw_token):
        token = super().get_validated_token(raw_token)
        if cache.get(KEY.format(token.get("jti", ""))):
            raise InvalidToken("This sign-in has ended. Sign in again.")
        return token
