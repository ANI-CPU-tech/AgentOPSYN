FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    HF_HOME=/home/app/.cache/huggingface

# Same user ID as a typical first Linux user, so files made in dev are yours.
RUN useradd --create-home --uid 1000 app \
    && mkdir -p /home/app/.cache/huggingface /var/lib/agentopsyn/audit \
    && chown -R app:app /home/app/.cache /var/lib/agentopsyn

WORKDIR /app

RUN pip install --no-cache-dir --default-timeout=1000 \
    torch==2.7.1 \
    --index-url https://download.pytorch.org/whl/cpu

# pg_dump, pg_restore, createdb, and dropdb are used by scripts/backup.sh and
# scripts/verify_restore.sh when run as a one-off Compose service.
RUN apt-get update \
    && apt-get install -y --no-install-recommends postgresql-client \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt requirements-otel.txt .
RUN pip install --no-cache-dir --default-timeout=1000 -r requirements.txt \
    && pip install --no-cache-dir --default-timeout=1000 -r requirements-otel.txt
# Fail the build if a requirement replaced the CPU torch above (for example
# with a multi-GB CUDA build after a version conflict).
RUN python -c "import torch; v = torch.__version__; assert v == '2.7.1+cpu', v"

COPY --chown=app:app . .
USER app

EXPOSE 8000

# docker-compose.yml replaces this with the development server.
CMD ["gunicorn", "backend.wsgi:application", "--bind", "0.0.0.0:8000", "--worker-class", "gthread", "--workers", "2", "--threads", "8", "--timeout", "120"]
