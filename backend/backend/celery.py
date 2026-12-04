import os
from celery import Celery

os.environ.setdefault(
    "DJANGO_SETTINGS_MODULE", "backend.settings"
)  # 🔥 change if needed

app = Celery("config")

app.config_from_object("django.conf:settings", namespace="CELERY")

import django  # noqa: E402

django.setup()
from backend import observability  # noqa: E402

observability.configure()
app.autodiscover_tasks()
