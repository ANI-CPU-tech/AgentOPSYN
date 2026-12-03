# API

Current endpoints, read from code. Base: `http://localhost:8000/api/`

**Login:** send `Authorization: Bearer <access token>` unless marked otherwise.

| Method | Path | Who | Purpose |
|---|---|---|---|
| POST | `auth/register/`, `auth/login/` | Public | Create account (`org_name` or `invite_code`); log in. Sets the renewal cookie |
| POST | `auth/token/refresh/` | Cookie + `X-Requested-With: XMLHttpRequest` | Get new login token |
| POST | `auth/logout/` | Cookie + same header | Cancel the session |
| GET, POST | `auth/invites/` | Admin | List or create invite codes |
| DELETE | `auth/invites/<id>/` | Admin | Cancel an unused code |
| GET, PUT | `auth/me/` | Any user | Read or change profile |
| GET, POST | `auth/api-keys/` | Admin | List or create keys |
| DELETE | `auth/api-keys/<id>/` | Admin | Revoke key |
| GET, POST | `auth/teams/` | Admin | List or create teams |
| POST | `auth/users/<id>/team/` | Admin | Set user's team |
| POST | `webhooks/<source>/` | `X-API-Key` | Receive event (old, S5) |
| POST | `webhooks/in/<id>/` | Provider signature | Receive event |
| GET, POST | `webhook-endpoints/` | Admin | List or create signed addresses; the secret is shown once |
| DELETE | `webhook-endpoints/<id>/` | Admin | Remove one |
| GET, POST | `integrations/` | Admin | Old API-key integrations |
| GET, PUT, PATCH, DELETE | `integrations/<id>/` | Admin | Manage, sync, or turn off |
| GET | `events/`, `events/<id>/` | Any user | Read events |
| POST | `embeddings/search/` | Any user | Search knowledge |
| POST | `embeddings/ingest/` | Any user | Add text |
| POST | `query/` | Any user | Ask AI. Answers 202 at once; read `query/<id>/` for progress |
| GET | `query/history/`, `query/<id>/` | Asker only | Own questions, with `run`: status, steps, answer, sources, suggested changes |
| POST | `query/<id>/cancel/` | Asker only | Stop |
| POST | `query/<id>/generate-runbook/` | Asker only | Create runbook (the company can read it) |
| GET | `alerts/`, `alerts/<id>/` | Admin or engineer | Alert investigations |
| GET | `actions/pending/` | Admin or engineer | Waiting actions |
| GET, PUT | `actions/<id>/` | Admin or engineer | Read or edit action |
| POST | `actions/<id>/approve/`, `actions/<id>/reject/` | Admin or engineer | Decide. AI-suggested changes can only be rejected until Stage 3 (409) |
| GET | `actions/<id>/status/` | Any user | Read status |
| GET | `actions/audit-log/` | Admin | Read audit log |
| GET, POST | `runbooks/` | Any user | List or create |
| POST | `runbooks/search/` | Any user | Search (B8) |
| GET, PUT, DELETE | `runbooks/<id>/` | Any user | Read, change, or archive |
| GET | `runbooks/<id>/versions/` | Any user | Versions (B9) |

## MCP gateway

| Method | Path | Who | Purpose |
|---|---|---|---|
| GET | `mcp/catalog/` | Any user | Ready-made connectors |
| GET | `mcp/servers/` | Any user | Connectors and my sign-in status |
| POST | `mcp/servers/` | Admin | Add: `catalog_key`, or `name` and `url` |
| GET | `mcp/servers/<id>/` | Any user | Read one |
| PATCH, DELETE | `mcp/servers/<id>/` | Admin | Rename, turn on or off, remove |
| PUT, DELETE | `mcp/servers/<id>/app/` | Admin | App details from the provider |
| POST, DELETE | `mcp/servers/<id>/connection/` | Any user | Start my sign-in; sign out |
| PUT, DELETE | `mcp/servers/<id>/alert-account/` | Admin | Lend my sign-in to alerts; stop |
| POST | `mcp/oauth/callback/` | Same user | Finish sign-in |
| POST | `mcp/servers/<id>/test/` | Any user | Check with my sign-in |
| POST | `mcp/servers/<id>/sync-tools/` | Admin | Reload tools |
| GET | `mcp/servers/<id>/tools/` | Any user | Admins see all; others see allowed tools |
| PATCH | `mcp/tools/<id>/` | Admin | Allow, block, set risk |
| POST | `mcp/tools/<id>/call/` | Any user | Run an allowed tier 0 tool |
| GET | `mcp/audit/`, `mcp/audit/verify/` | Admin | Read history; check for tampering |
| GET | `mcp/client-metadata.json` | Public | Our app details for sign-in services |

Gateway errors look like `{"detail": "...", "code": "needs_sign_in"}`.

Every result should be limited to the user's organization. IDs like S5 are explained in `KNOWN_ISSUES.md`.
