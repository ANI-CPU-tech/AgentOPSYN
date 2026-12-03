# Development

## First setup

1. Install Docker and Docker Compose.
2. Create settings: `cp backend/.env.example backend/.env`
3. Generate and add these values:

   ```bash
   python3 -c "import secrets; print('SECRET_KEY=' + secrets.token_urlsafe(50))"
   python3 -c "import base64,os; print('FERNET_KEY=' + base64.urlsafe_b64encode(os.urandom(32)).decode())"
   ```

4. Add a key from https://console.groq.com as `GROQ_API_KEY`.
5. Start and create tables:

   ```bash
   docker compose up -d --build
   docker compose exec web python manage.py migrate
   docker compose restart web worker scheduler agent
   ```

6. Open http://localhost:3000/register.

## Daily commands

| Job | Command |
|---|---|
| Start | `docker compose up -d` |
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
| `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` | Yes | Database |
| `FRONTEND_URL`, `BACKEND_URL` | Yes | Public addresses; https in production. MCP sign-in returns to `FRONTEND_URL/connectors/callback` |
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
| `HF_TOKEN` | No | Hugging Face downloads |

## Checks

Use the commands in `../AGENTS.md`. Results from 2026-12-03 are in the table below.

| Check | Result |
|---|---|
| Backend tests | 171 pass |
| Policy tests | 16 pass |
| Website types and lint | 0 problems |
| `npm audit` | 0 problems |

## Common problems

| Problem | Cause or fix |
|---|---|
| `type "vector" does not exist` | Database existed before `db-init.sql`; run `CREATE EXTENSION vector;` once in Postgres |
| `NameError: name 'nn' is not defined` | New AI libraries with PyTorch 2.4.1; rebuild with current `requirements.txt` |
| Groq `model_not_found` | Model is unavailable; set `AI_MODEL` |
| First search takes 1–3 minutes | Search model is downloading |
| Question stays at "Waiting to start" | `docker compose up -d agent` |
| "Waiting for the AI service's limit" | Groq's per-minute limit; it continues by itself |
| "No connected tools could be used" | Sign in, then an admin allows tools with risk 0 |
| Sign-in says the redirect address is wrong | The address at the provider must exactly match the one under **App details** |
| Tool call says the policy service is down | `docker compose up -d opa` |
| `.env` change has no effect | Recreate containers; restart is not enough |
