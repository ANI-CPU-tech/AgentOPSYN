# Development

## First setup

1. Install Docker and Docker Compose.
2. Create settings: `cp backend/.env.example backend/.env`
3. Generate and add these values:

   ```bash
   python3 -c "import secrets; print('SECRET_KEY=' + secrets.token_urlsafe(50))"
   python3 -c "import secrets; print('DB_PASSWORD=' + secrets.token_urlsafe(24))"
   python3 -c "import base64,os; print('FERNET_KEY=' + base64.urlsafe_b64encode(os.urandom(32)).decode())"
   ```

   Also set `AUDIT_ANCHOR_KEY` to a different long random value when you want
   the outside audit anchor (recommended, and required by the production file).

4. Add a key from https://console.groq.com as `GROQ_API_KEY`.
5. Link the file where Compose can read it, then start and create tables:

   ```bash
   ln -s backend/.env .env
   docker compose up -d --build
   docker compose exec web python manage.py migrate
   docker compose restart web worker scheduler agent
   ```

   Compose reads `./.env` for the database password; Django reads
   `backend/.env`. The symlink keeps them one file. On a system without
   symlinks, copy it and keep both copies in step.

6. Open http://localhost:3000/register.

## Daily commands

| Job | Command |
|---|---|
| Start | `docker compose up -d` |
| After `git pull` | `docker compose up -d --build`, then `docker compose exec web python manage.py migrate`, then `docker compose restart web worker scheduler agent`. Without `migrate`, the worker fails with `column ... does not exist` |
| Stop, keep data | `docker compose down` |
| Logs | `docker compose logs -f` |
| Apply `.env` change | `docker compose up -d --force-recreate web worker scheduler agent` |
| Restart workers after code change | `docker compose restart worker scheduler agent` |
| Install changed Python libraries | `docker compose up -d --build` (every backend service has its own image) |
| Make a migration | `docker compose exec --user "$(id -u):$(id -g)" web python manage.py makemigrations` |
| Update Python libraries | edit `backend/requirements.in`, then run `backend/lock.sh` |
| Create admin | `docker compose exec web python manage.py createsuperuser` |

**Never use `docker compose down -v` unless you want to delete the database.**

## Settings

| Name | Required | Purpose |
|---|---|---|
| `SECRET_KEY` | Yes | Protects login tokens |
| `DEBUG` | Local | Must be `False` in production |
| `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` | Yes | Database; no sample password is shipped |
| `FRONTEND_URL`, `BACKEND_URL` | Yes | Public addresses; https in production. MCP sign-in returns to `FRONTEND_URL/connectors/callback` |
| `PUBLIC_API_URL` | Production website build | Public `https://.../api` address baked into the Next.js image |
| `ALLOWED_HOSTS` | Production | Backend host names, comma-separated |
| `CORS_ALLOWED_ORIGINS` | No | Extra allowed website addresses, comma-separated; https only in production |
| `NUM_PROXIES` | Production | Trusted proxies in front; wrong value weakens request limits |
| `OPA_URL` | No | Policy service |
| `REDIS_CACHE_URL`, `CELERY_BROKER_URL` | No | Redis |
| `DEBUG_MCP_HOSTS` | No | Local test servers that skip address rules; ignored in production |
| `NEXT_PUBLIC_API_URL` | Website | API address; set when the website is built |
| `FERNET_KEY` | Yes | Encrypts saved tokens; keep it |
| `GROQ_API_KEY` | For chat | Groq access |
| `AI_MODEL`, `AI_API_KEY`, `AI_API_BASE` | No | Other model, in LiteLLM's format |
| `AI_MAX_PROMPT_CHARS`, `AI_REQUEST_TIMEOUT_SECONDS` | No | Size and time of one AI call |
| `AI_RUN_MAX_SECONDS`, `AI_RUN_MAX_TOKENS`, `AI_RUN_MAX_COST_USD`, `AI_RUN_MAX_TOOL_CALLS` | No | Limits per question |
| `AI_ORG_DAILY_MAX_TOKENS`, `AI_ORG_DAILY_MAX_COST_USD`, `AI_USER_MAX_ACTIVE_RUNS`, `AI_ORG_MAX_ALERT_RUNS_PER_HOUR` | No | Limits per organization or person |
| `ACTION_MAX_TRIES`, `ACTION_RETRY_DELAYS` | No | Retries for repeatable actions (default 3 tries, 5 s and 15 s waits) |
| `ACTION_VERIFY_SECONDS`, `ACTION_VERIFY_INTERVAL_SECONDS` | No | How long the check waits for a Kubernetes rollout to finish (default 300 s, read every 10 s). Must be 60 s below `ACTION_STUCK_AFTER_SECONDS` |
| `PAGING_WEBHOOK_URL`, `PAGING_SLACK_WEBHOOK_URL` | Production | Where failed actions and failed undo page (F2 is open) |
| `EMBEDDING_MODEL`, `EMBEDDING_DIMENSIONS`, `EMBEDDING_BATCH_SIZE` | No | Search model; defaults are bge-m3 at 1,024 |
| `KNOWLEDGE_*_CANDIDATES`, `KNOWLEDGE_RRF_K` | No | Hybrid search depth and fusion |
| `SLACK_BOT_TOKEN` | Slack | Bot token for channel replies |
| `OTEL_ENABLED`, `OTEL_*` | No | Tracing; install `requirements-otel.txt` first |
| `LANGFUSE_*` | No | Optional LiteLLM traces |
| `AUDIT_ANCHOR_DIR`, `AUDIT_ANCHOR_KEY` | Production | Outside tamper anchor for the audit chain |
| `OPS_ALLOWED_NAMESPACES`, `OPS_ALLOWED_DEPLOYMENTS`, `JIRA_*`, `SLACK_ALLOWED_CHANNELS`, `SLACK_WEBHOOK_URL` | Ops MCP | Allowlists for our own operations server |
| `HF_TOKEN` | No | Hugging Face downloads |

## Checks

Use the commands in `../AGENTS.md`. After changing colors in `frontend/src/app/globals.css`, also run
`docker compose exec -T frontend npm run check:contrast`; CI runs it too. Results from 2026-12-04 are in the table below.

| Check | Result |
|---|---|
| Backend tests | 242 pass |
| Migration check | No changes detected |
| Policy tests | 21 pass with OPA 1.23.0 |
| Website types, lint, build | Pass |
| `npm audit` | 0 problems |
| Anonymous security smoke | 10/10 pass |
| Load test | 300 requests at concurrency 10 passed, p95 0.021 s |

Production setup, backups, restore, and deploy are in [OPERATIONS.md](OPERATIONS.md).
Search quality can be measured with `python manage.py benchmark_search` where
the real bge-m3 model is available.

## End-to-end run (Phase 7)

```bash
scripts/e2e.sh test     # 12 scenarios, Chromium, about 3 minutes
scripts/e2e.sh layout   # 5.7: 11 pages at 390/768/1440 in Chromium, Firefox, WebKit (Docker image)
scripts/e2e.sh stop     # stops the e2e containers; never use `down -v`
```

It is a separate Compose project (`runwise-e2e`, ports 18000 and 13000) with
its own database, so your development data is never touched. Only the AI
model, the search model and the tool server are stand-ins (`e2e/standins.py`).
Each run clears the e2e project's Django cache so sign-up limits start fresh.
`E2E_PROJECT=name scripts/e2e.sh test` uses another project and database, for
example to repeat the CI job from a clean clone.

## Production file behind HTTPS (6.5)

```bash
scripts/prod-check.sh test   # build docker-compose.prod.yml, put Caddy (HTTPS) in front, check it
scripts/prod-check.sh stop   # never use `down -v`
```

It runs `docker-compose.prod.yml` with DEBUG off as Compose project
`runwise-prod`, at https://localhost:18443 (Caddy's own certificate, so the
browser warns). Its settings are made once in `e2e/.prod.env` (git ignores it).
The check covers ready, HSTS, the https redirect, the host check, a secure
sign-in cookie, a reload staying signed in, a document becoming searchable, an
answer with a source, and sign-out. With DEBUG off only public https tool
servers are allowed, so tool calls are covered by the e2e run instead.

## Search model service (6.2)

Compose runs `embedder`, the only copy of bge-m3 (about 1.9 GB). Web, worker
and agent call it at `EMBEDDING_URL`. Set `EMBEDDING_URL=` (empty) to load the
model in each process instead.

## Common problems

| Problem | Cause or fix |
|---|---|
| Compose says `DB_PASSWORD` is required | Create `backend/.env`, set `DB_PASSWORD`, then `ln -s backend/.env .env` |
| `type "vector" does not exist` | Database existed before `db-init.sql`; run `CREATE EXTENSION vector;` once in Postgres |
| `NameError: name 'nn' is not defined` | New AI libraries with PyTorch 2.4.1; rebuild with current `requirements.txt` |
| Groq `model_not_found` | Model is unavailable; set `AI_MODEL` |
| Search uses keywords only for a while after first start | bge-m3 (about 2.3 GB) downloads in the background; requests never wait for it. Embeddings retry every minute until it is ready |
| Search uses keywords only | The embedding worker has not downloaded the model yet; keyword fallback still works |
| Question stays at "Waiting to start" | `docker compose up -d agent` |
| "Waiting for the AI service's limit" | Groq's per-minute limit; it continues by itself |
| "No connected tools could be used" | Sign in, then an admin allows tools with risk 0 |
| Sign-in says the redirect address is wrong | The address at the provider must exactly match the one under **App details** |
| Tool call says the policy service is down | `docker compose up -d opa` |
| `.env` change has no effect | Recreate containers; restart is not enough |
| Slack says the account is not linked | An admin links the Slack member ID under **Settings → Alerts and Slack** |
| `verify_audit` says no anchor file | Set `AUDIT_ANCHOR_DIR`, restart, and check that the volume is writable and backed up |
