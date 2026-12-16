# API

Current endpoints, read from code. Base: `http://localhost:8000/api/`

**Login:** send `Authorization: Bearer <access token>` unless marked otherwise.
VS Code may send `X-API-Key: <personal key>` instead. Both use the same company
and role checks.

| Method | Path | Who | Purpose |
|---|---|---|---|
| GET | `health/` | Public | Process is alive; no database |
| GET | `ready/` | Public | Database and cache answer; 503 when not |
| POST | `auth/register/`, `auth/login/` | Public | Create account (`org_name` or `invite_code`); log in. Sets the renewal cookie |
| POST | `auth/token/refresh/` | Cookie + `X-Requested-With: XMLHttpRequest` | Get new login token |
| POST | `auth/logout/` | Cookie + same header | Cancel the session |
| GET, POST | `auth/invites/` | Admin | List or create invite codes |
| DELETE | `auth/invites/<id>/` | Admin | Cancel an unused code |
| GET, PUT | `auth/me/` | Any user | Read or change profile |
| GET, POST | `auth/api-keys/` | Any user | List personal keys (admins see the company's); create a personal key for VS Code |
| DELETE | `auth/api-keys/<id>/` | Owner or admin | Revoke a key |
| GET, POST | `auth/teams/` | Admin | List or create teams |
| POST | `auth/users/<id>/team/` | Admin | Set user's team |
| POST | `webhooks/in/<id>/` | Provider signature | Receive events, Slack commands/events |
| GET, POST | `webhook-endpoints/` | Admin | List or create signed addresses; the secret is shown once |
| DELETE | `webhook-endpoints/<id>/` | Admin | Remove one |
| GET, POST | `slack-users/` | Admin | List or link Slack member IDs to people |
| DELETE | `slack-users/<id>/` | Admin | Remove a link |
| GET | `events/`, `events/<id>/` | Any user | Read events |
| POST | `embeddings/search/` | Any user | Search knowledge |
| POST | `embeddings/ingest/` | Any user | Add text (repeat-safe) |
| POST | `query/` | Any user | Ask AI. Answers 202 at once; read `query/<id>/` for progress |
| GET | `query/history/`, `query/<id>/` | Asker only | Own questions, with `run`: status, steps, answer, sources, suggested changes |
| POST | `query/<id>/cancel/` | Asker only | Stop. Also works while the run waits for tool permission |
| POST | `query/<id>/tools/<request_id>/` | Asker only | Answer a tool request in the chat (D19). Body `{"decision": "once" \| "always" \| "deny"}`. `409` if already answered, or if the tool changed or was turned off. Returns the question, like `query/<id>/` |
| POST | `query/<id>/generate-runbook/` | Asker only | Create a draft runbook for review |
| GET | `alerts/`, `alerts/<id>/` | Admin or engineer | Alert investigations |
| GET | `actions/pending/` | Admin or engineer | Waiting actions |
| GET, PUT | `actions/<id>/` | Admin or engineer | Read or edit action; an edit clears approval and rechecks risk |
| POST | `actions/<id>/approve/`, `actions/<id>/reject/` | Admin or engineer | Decide; approval is bound to exact inputs |
| GET | `actions/<id>/status/` | Any user | Read status, retries, verification, undo, paging |
| POST | `actions/<id>/undo/` | Admin or engineer | Run the stored undo once |
| GET | `actions/audit-log/` | Admin | Read audit log |
| GET, POST | `runbooks/` | Any user | List published/draft runbooks; create a draft |
| POST | `runbooks/search/` | Any user | Hybrid published-runbook search; returns titles |
| GET | `runbooks/<id>/` | Any user | Read a runbook |
| PUT | `runbooks/<id>/` | Admin or engineer | Edit; saves a permanent version |
| DELETE | `runbooks/<id>/` | Admin | Archive |
| GET | `runbooks/<id>/versions/` | Any user | Permanent version history |
| POST | `runbooks/<id>/publish/` | Admin | Publish a reviewed draft |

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
