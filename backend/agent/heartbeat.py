"""Workers say they are alive every few seconds.

The website reads this to tell a person that nothing will pick up their
question, instead of showing "Waiting to start" for ever (1.8).
"""

import logging
import threading
import time

from django.core.cache import cache

logger = logging.getLogger(__name__)

KEY = "runwise:worker-heartbeat:{}"
EVERY_SECONDS = 5
SILENT_AFTER_SECONDS = 20
# A question waits this long before the person is told the worker is down.
TELL_AFTER_SECONDS = 15


def beat(queues):
    for name in queues:
        cache.set(KEY.format(name), time.time(), timeout=SILENT_AFTER_SECONDS * 3)


def start(queues):
    queues = sorted(queues)

    def loop():
        while True:
            try:
                beat(queues)
            except Exception:  # Redis down: the next beat tries again.
                logger.warning("Could not save the worker heartbeat")
            time.sleep(EVERY_SECONDS)

    threading.Thread(target=loop, name="heartbeat", daemon=True).start()
    logger.info("Heartbeat started for queues %s", ", ".join(queues))


def last_seen(queue):
    """Seconds since the worker for this queue was last seen, or None."""
    try:
        seen = cache.get(KEY.format(queue))
    except Exception:
        return None
    return None if seen is None else time.time() - float(seen)


def alive(queue="agent"):
    seconds = last_seen(queue)
    return seconds is not None and seconds < SILENT_AFTER_SECONDS
