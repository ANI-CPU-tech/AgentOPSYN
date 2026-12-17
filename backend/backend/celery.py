import os
from celery import Celery
from celery.signals import worker_ready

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


@worker_ready.connect
def _start_heartbeat(sender=None, **kwargs):
    """Lets the website say when no worker is running (agent/heartbeat.py)."""
    from agent import heartbeat

    heartbeat.start(sender.app.amqp.queues.consume_from.keys())
