"""Optional OpenTelemetry tracing (Stage 6).

Off by default. If OTEL_ENABLED is true and the SDK is installed, spans go to
the configured OTLP endpoint. If the SDK is missing, the app still runs and
logs one warning. No prompt text, token, or tool result is attached to a span.
"""

import logging
from contextlib import nullcontext

from django.conf import settings

logger = logging.getLogger(__name__)


class _Noop:
    def start_as_current_span(self, *args, **kwargs):
        return nullcontext()

    def start_span(self, *args, **kwargs):
        return nullcontext()


tracer = _Noop()


def configure():
    global tracer
    if not getattr(settings, "OTEL_ENABLED", False):
        return
    try:
        from opentelemetry import trace
        from opentelemetry.exporter.otlp.proto.http.trace_exporter import (
            OTLPSpanExporter,
        )
        from opentelemetry.sdk.resources import Resource
        from opentelemetry.sdk.trace import TracerProvider
        from opentelemetry.sdk.trace.export import BatchSpanProcessor
    except ImportError:
        logger.warning(
            "OTEL_ENABLED is true but the OpenTelemetry SDK is not installed; "
            "traces are off."
        )
        return

    headers = {}
    for item in getattr(settings, "OTEL_EXPORTER_OTLP_HEADERS", "").split(","):
        key, _, value = item.partition("=")
        if key.strip():
            headers[key.strip()] = value.strip()
    provider = TracerProvider(
        resource=Resource.create(
            {"service.name": getattr(settings, "OTEL_SERVICE_NAME", "agentopsyn")}
        )
    )
    endpoint = getattr(settings, "OTEL_EXPORTER_OTLP_ENDPOINT", "")
    exporter = (
        OTLPSpanExporter(endpoint=endpoint, headers=headers)
        if endpoint
        else OTLPSpanExporter(headers=headers)
    )
    provider.add_span_processor(BatchSpanProcessor(exporter))
    trace.set_tracer_provider(provider)
    tracer = trace.get_tracer("agentopsyn")
    logger.info("OpenTelemetry tracing is on for %s", endpoint or "the default endpoint")


def span(name, **attributes):
    """A span with only non-secret, low-cardinality attributes."""
    return tracer.start_as_current_span(name, attributes=attributes)
