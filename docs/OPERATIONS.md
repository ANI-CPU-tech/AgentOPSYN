# Operations

This is the runbook for running RunWISE in production. It matches
`docker-compose.prod.yml`, the workflows in `.github/workflows/`, and the
scripts in `scripts/`.

The owner still has to choose the real server, domain, and paging destination
(F2). The defaults here are safe placeholders for **local** checks only.

## What runs

| Service | Job | Reachable from |
|---|---|---|
| `web` | Django API through gunicorn | Reverse proxy on port 8000 |
| `worker` | Webhooks, embeddings, runbook work | Internal only |
| `agent` | LangGraph AI runs on the `agent` queue | Internal only |
| `scheduler` | Celery beat jobs | Internal only |
| `frontend` | Next.js standalone server | Reverse proxy on port 3000 |
| `db` | Postgres with pgvector | `web`, workers |
| `redis` | Celery broker and cache | `web`, workers |
| `opa` | Policy decisions | `web` |
| `ops-mcp` | Our reviewed Kubernetes, Jira, and Slack tools (optional profile) | `web` |
| `backup` | One-off database/anchor backup and restore helper (`tools` profile) | Operator |

Put TLS in front of `web` and `frontend`. Only those two ports should be
public. The database, Redis, and OPA must not be published.

## First production setup

1. Copy the repository to the server and create settings:

   ```bash
   cp backend/.env.example backend/.env
   ln -s backend/.env .env
   ```

   Compose reads `./.env` for interpolation; Django reads `backend/.env`.

2. Fill in at least:

   | Name | Why |
   |---|---|
   | `DEBUG=False` | Enables HTTPS-only cookies, HSTS, and host checks |
   | `SECRET_KEY` | Long random value |
   | `DB_PASSWORD` | Long random value; required; there is no sample |
   | `FERNET_KEY` | Encrypts saved sign-ins; keep and back it up |
   | `ALLOWED_HOSTS` | Public API host name |
   | `FRONTEND_URL`, `BACKEND_URL`, `PUBLIC_API_URL` | Public `https://` addresses |
   | `CORS_ALLOWED_ORIGINS` | Public website origin if it differs from `FRONTEND_URL` |
   | `GROQ_API_KEY` | AI answers |
   | `AUDIT_ANCHOR_DIR`, `AUDIT_ANCHOR_KEY` | Tamper anchor outside the database |
   | `PAGING_WEBHOOK_URL` or `PAGING_SLACK_WEBHOOK_URL` | F2 destination for failed undo or action |

   `docker-compose.prod.yml` sets `AUDIT_ANCHOR_DIR` to
   `/var/lib/agentopsyn/audit` and keeps it in the `audit_anchors` volume. The
   backup service archives that volume together with the database.

3. Start and migrate:

   ```bash
   docker compose --env-file backend/.env -f docker-compose.prod.yml up -d --build
   docker compose --env-file backend/.env -f docker-compose.prod.yml exec web \
     python manage.py migrate
   docker compose --env-file backend/.env -f docker-compose.prod.yml exec web \
     python manage.py createsuperuser
   ```

4. Register the operations MCP server only after `OPS_ALLOWED_*` and the
   Kubernetes credentials are set:

   ```bash
   docker compose --env-file backend/.env -f docker-compose.prod.yml \
     --profile ops up -d ops-mcp
   docker compose --env-file backend/.env -f docker-compose.prod.yml exec web \
     python manage.py register_ops_server \
       --url http://ops-mcp:8000/mcp \
       --admin-email you@example.com
   ```

   The command reviews the six known tools and refuses unknown ones. Every call
   still goes through the gateway, policy, approval, and audit path.

5. Sign in on the website, add GitHub/Atlassian/Notion in **Connectors**, and
   link Slack accounts under **Settings → Alerts and Slack**.

## Health and monitoring

| Address | Meaning |
|---|---|
| `GET /api/health/` | The process is alive. No database access. |
| `GET /api/ready/` | The database and cache answer. Returns 503 with only `{"status":"unavailable","unavailable":[...]}` when not. |

Point the load balancer's liveness check at `/api/health/` and its readiness
check at `/api/ready/`. The production compose health checks use the same.

### OpenTelemetry

Tracing is off by default. The backend image includes the optional packages;
for a local virtualenv run `pip install -r backend/requirements-otel.txt`, then
set:

```bash
OTEL_ENABLED=True
OTEL_SERVICE_NAME=agentopsyn
OTEL_EXPORTER_OTLP_ENDPOINT=https://otlp.example.com
OTEL_EXPORTER_OTLP_HEADERS=authorization=Bearer ...
```

Spans cover AI calls and MCP tool calls. They carry model, server, tool, and run
IDs only. Do **not** add prompts, tool results, or tokens.

Langfuse is optional and separate: install the `langfuse` package and set
`LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY`, and `LANGFUSE_HOST`. LiteLLM then
sends model traces to Langfuse. This is not needed for OpenTelemetry.

### What to alert on

- `/api/ready/` failing for more than two minutes.
- A failed undo or a failed approved action (the action pages on-call once F2
  is configured).
- Audit verification failure (`python manage.py verify_audit`).
- Celery queue age; the scheduler re-queues silent AI runs after 3 minutes.
- Disk space for Postgres, model cache, and audit anchors.

## Backups and restore

`scripts/backup.sh` writes a compressed Postgres dump and, when
`AUDIT_ANCHOR_DIR` is set, a tar of the anchor files. It keeps 14 by default.

In Compose, run it as a one-off `tools` service. That service has the Postgres
client and reads the audit anchor volume:

```bash
mkdir -p backups
docker compose --env-file backend/.env -f docker-compose.prod.yml \
  --profile tools run --rm backup
```

The files appear in `./backups`. The container runs as UID 1000; if the server
user has another UID, run `sudo chown 1000:1000 backups` once. Schedule this
daily with cron and copy the directory off the server. A backup on the same
disk is not a backup.

On a machine with `pg_dump` and direct database access, the same script runs
directly:

```bash
DB_NAME=agentopsyn_db DB_USER=agentopsyn_user DB_HOST=db.example.com \
DB_PASSWORD="$DB_PASSWORD" AUDIT_ANCHOR_DIR=/path/to/anchors \
  ./scripts/backup.sh /backups
```

### Tested restore

`scripts/verify_restore.sh` creates a temporary database, restores the dump,
checks the schema and (when `AUDIT_ANCHOR_DIR` is set) the audit anchor, then
drops the temporary database:

```bash
docker compose --env-file backend/.env -f docker-compose.prod.yml \
  --profile tools run --rm backup \
  /bin/bash /scripts/verify_restore.sh /backups/agentopsyn_db-....dump
```

For a real recovery, stop the writers first, then restore into the database:

```bash
docker compose --env-file backend/.env -f docker-compose.prod.yml \
  stop web worker agent scheduler
docker compose --env-file backend/.env -f docker-compose.prod.yml \
  --profile tools run --rm -e RESTORE_ALLOW=yes backup \
  /bin/bash /scripts/restore.sh /backups/agentopsyn_db-....dump
docker compose --env-file backend/.env -f docker-compose.prod.yml \
  up -d web worker agent scheduler
docker compose --env-file backend/.env -f docker-compose.prod.yml \
  exec web python manage.py migrate
docker compose --env-file backend/.env -f docker-compose.prod.yml \
  exec web python manage.py verify_audit
```

Test a restore before changing production, and record the date and result.

## Audit anchor

Each audit entry is appended to the database hash chain and to a keyed line in
`AUDIT_ANCHOR_DIR`. Verify both inside the web service:

```bash
docker compose --env-file backend/.env -f docker-compose.prod.yml \
  exec web python manage.py verify_audit
```

A failure means the database and the outside file disagree. Treat it as a
security incident, preserve both copies, and do not "repair" the chain.

## Deploy and rollback

### GitHub Actions

- `ci.yml` runs the backend tests, OPA tests, frontend type/lint/build, and both
  container builds.
- `deploy.yml` publishes versioned backend and frontend images to GHCR on a
  tag. The deploy job runs only when the repository variable
  `DEPLOY_ENABLED=true` is set, and uses `DEPLOY_HOST`, `DEPLOY_USER`, and
  `DEPLOY_SSH_KEY`.

The CI files are written but have **not run on GitHub** yet. Pushing them
requires a token with the `workflow` scope (P1).

### Manual deploy

```bash
git fetch --tags
git checkout v1.2.3
docker compose --env-file backend/.env -f docker-compose.prod.yml build
# Migrations are additive (D18). Run them before new traffic.
docker compose --env-file backend/.env -f docker-compose.prod.yml \
  run --rm web python manage.py migrate
docker compose --env-file backend/.env -f docker-compose.prod.yml up -d
```

Apply migrations before sending traffic to the new version. Migrations are
additive (D18): keep old data and add new fields.

### Roll back

Application rollback:

```bash
git checkout v1.2.2
docker compose --env-file backend/.env -f docker-compose.prod.yml up -d --build
```

Database rollback is a restore, not a reverse migration. Take a backup
immediately before a deploy that changes data. Do not run
`docker compose down -v`.

## Load, security, and recovery checks

Run these against a staging deployment, not against a laptop-only dev server.

```bash
# 300 requests, 10 at a time, p95 under 1 s, under 1% errors
python3 scripts/load_test.py \
  --url https://ops.example.com/api/ready/ \
  --requests 300 --concurrency 10 --p95 1.0

# Anonymous access, browser headers, CORS, and health output
python3 scripts/security_smoke.py --base https://ops.example.com/api

# Backup -> temporary restore -> schema count
docker compose --env-file backend/.env -f docker-compose.prod.yml \
  --profile tools run --rm backup \
  /bin/bash /scripts/verify_restore.sh /backups/latest.dump
```

The load script has no third-party dependencies. Use `--header` for an
authenticated read-only address if `/api/ready/` is too small a test.

Local results on 2026-12-04 are in `PROGRESS.md`. They are not a promise about
the production server or its network.

## Paging (F2)

F2 is still open. Until the owner chooses a paging product, set one of:

```bash
PAGING_WEBHOOK_URL=https://alerts.example.com/opsyn
# or
PAGING_SLACK_WEBHOOK_URL=https://hooks.slack.com/services/...
```

A failed undo, or an approved action that still fails after retries, sends one
message and records the result on the action. With neither setting, the failure
is logged and shown on the action; no page is sent.

## Slack

Slack uses a signing secret per webhook address. Admins link each Slack member
ID to a person on **Settings → Alerts and Slack**; the person's own role is used.
The setup steps, events, and slash commands are in
[SLACK.md](SLACK.md).

## VS Code

The extension in `../vscode-extension/` uses a personal API key. People create
their own key under **Settings → API keys** (`POST /api/auth/api-keys/`) and keep it in VS Code secret
storage. It has the same company and role checks as the website. VS Code opens
answers and source links; approve, edit, and reject stay on the website so the
decision and audit trail remain in one place.

## Recovery scenarios

| What happened | What to do |
|---|---|
| Worker killed during a question | The scheduler re-queues a silent run after 3 minutes; some tools may run again, so approved changes use one-use locks |
| Action executed but verification failed | The executor retries only repeatable tools; otherwise it records failure and pages |
| Undo failed | The action stays `undo_failed`, is audited, and pages; investigate before re-running |
| Redis lost | Queues are lost; re-queue from the website or wait for alerts to retry. The database and audit chain are unaffected |
| Database lost | Restore the latest dump into an empty database, run migrations, then verify the audit anchor |
| Audit anchor lost | Keep the database copy; a restore will report a mismatch. Treat as an incident |
| Bad deploy | Check out the last tag and rebuild; restore the database only if a data migration cannot be rolled back |

## Known gaps

- No real Slack workspace, Kubernetes cluster, GitHub, Jira, or Notion account
  was available to test sign-ins and changes end to end.
- The GitHub workflows have not run on GitHub (P1).
- Load numbers come from a local machine, not the production server.
