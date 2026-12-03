from celery import shared_task
from django.utils import timezone
from rest_framework_simplejwt.token_blacklist.models import OutstandingToken

from .models import OAuthState


@shared_task
def clean_old_sign_ins():
    """Remove unfinished MCP sign-ins and login tokens that have expired."""
    now = timezone.now()
    OAuthState.objects.filter(expires_at__lt=now).delete()
    OutstandingToken.objects.filter(expires_at__lt=now).delete()
