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
   docker compose exec --user "$(id -u):$(id -g)" web python manage.py makemigrations
   docker compose exec web python manage.py migrate
   docker compose restart web worker
   ```

6. Open http://localhost:3000/register.

## Daily commands

| Job | Command |
|---|---|
| Start | `docker compose up -d` |
| Stop, keep data | `docker compose down` |
| Logs | `docker compose logs -f` |
| Apply `.env` change | `docker compose up -d --force-recreate web worker` |
| Restart worker after code change | `docker compose restart worker` |
| Create admin | `docker compose exec web python manage.py createsuperuser` |

**Never use `docker compose down -v` unless you want to delete the database.**

## Settings

| Name | Required | Purpose |
|---|---|---|
| `SECRET_KEY` | Yes | Protects login tokens |
| `DEBUG` | Local | Must be `False` in production |
| `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` | Yes | Database |
| `CORS_ALLOWED_ORIGINS` | No | Extra allowed website addresses, comma-separated |
| `FERNET_KEY` | Yes | Encrypts saved tokens; keep it |
| `GROQ_API_KEY` | For chat | Groq access |
| `HF_TOKEN` | No | Hugging Face downloads |

## Checks

Use the commands in `../AGENTS.md`. On 2026-12-02: Django check passed, migration check passed, type check passed, lint had 23 problems, and there were 0 tests.

## Common problems

| Problem | Cause or fix |
|---|---|
| `Dependency on app with no migrations: accounts` | Migrations are not committed; run `makemigrations` |
| `type "vector" does not exist` | Database existed before `db-init.sql`; run `CREATE EXTENSION vector;` once in Postgres |
| `NameError: name 'nn' is not defined` | New AI libraries with PyTorch 2.4.1; rebuild with current `requirements.txt` |
| Groq `model_not_found` | Model is unavailable; update `agent/ollama_client.py` |
| First search takes 1–3 minutes | Search model is downloading |
| `.env` change has no effect | Recreate containers; restart is not enough |
