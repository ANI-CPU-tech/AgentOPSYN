# API

Current endpoints, read from code. Base: `http://localhost:8000/api/`

**Login:** send `Authorization: Bearer <access token>` unless marked otherwise.

| Method | Path | Who | Purpose |
|---|---|---|---|
| POST | `auth/register/`, `auth/login/` | Public | Create account; log in |
| POST | `auth/token/refresh/` | Refresh token | Get new login token |
| POST | `auth/logout/` | Any user | Cancel refresh token |
| GET, PUT | `auth/me/` | Any user | Read or change profile |
| GET, POST | `auth/api-keys/` | Any user (S12) | List or create keys |
| DELETE | `auth/api-keys/<id>/` | Any user (S12) | Revoke key |
| GET, POST | `auth/teams/` | Admin | List or create teams |
| POST | `auth/users/<id>/team/` | Admin | Set user's team |
| POST | `webhooks/<source>/` | `X-API-Key` | Receive event |
| GET, POST | `integrations/` | Admin | Old API-key integrations |
| GET, PUT, PATCH, DELETE | `integrations/<id>/` | Admin | Manage, sync, or turn off |
| GET | `events/`, `events/<id>/` | Any user | Read events |
| POST | `embeddings/search/` | Any user | Search knowledge |
| POST | `embeddings/ingest/` | Any user | Add text |
| POST | `query/` | Any user | Ask AI |
| GET | `query/history/`, `query/<id>/` | Any user | Read company chat history |
| POST | `query/<id>/generate-runbook/` | Any user | Create runbook |
| GET | `actions/pending/` | Admin or engineer | Waiting actions |
| GET, PUT | `actions/<id>/` | Admin or engineer | Read or edit action |
| POST | `actions/<id>/approve/`, `actions/<id>/reject/` | Admin or engineer | Decide |
| GET | `actions/<id>/status/` | Any user | Read status |
| GET | `actions/audit-log/` | Admin | Read audit log |
| GET, POST | `runbooks/` | Any user | List or create |
| POST | `runbooks/search/` | Any user | Search (B8) |
| GET, PUT, DELETE | `runbooks/<id>/` | Any user | Read, change, or archive |
| GET | `runbooks/<id>/versions/` | Any user | Versions (B9) |

Every result should be limited to the user's organization. IDs like S12 are explained in `KNOWN_ISSUES.md`.
