# Known issues

Checked on 2026-12-03. Line numbers may move.

- **Tested:** we ran code that showed the problem or its direct cause.
- **Code:** seen by reading; not run.

## Security and data

| ID | Problem | Where in `backend/` | Proof | Fix |
|---|---|---|---|---|
| S5 | Old `webhooks/<source>/` address uses an API key and has no signature check. The new `webhooks/in/<id>/` address does check | `integrations/views.py` | Code | Stage 1, with D12 |
| S7 | Two approvals at once can run an action twice | `approvals/views.py:95` | Code | Stage 3 |
| S18 | Hostile text could move data between two allowed read-only tools. Inputs are short and every call is recorded | `agent/graph.py` | Code | Stage 6 |
| S15 | After logout, an already issued login token works for up to 15 minutes | `backend/settings.py` | Code | Accepted for now |
| S16 | A database owner can switch off the audit rules. The hash check detects later edits, but not a full rewrite of the history | `gateway/audit.py` | Code | Stage 6 |
| S17 | The sample database password is in `docker-compose.yml` | `../docker-compose.yml` | Code | Stage 6 |

## Broken behavior

| ID | Problem | Where in `backend/` | Proof | Fix |
|---|---|---|---|---|
| B1 | Restart, scale, and rollback crash | `approvals/executor.py:146` | Tested | Stage 3 |
| B2 | **Flush Redis says it worked but does nothing** | `approvals/executor.py:178` | Tested | Stage 3 |
| B8 | Runbooks never become searchable | `knowledge/tasks.py:44`, `knowledge/retriever.py:96` | Tested | Stage 4 |
| B9 | Runbook version history is always empty | `runbooks/views.py:102` | Code | Stage 4 |
| B10 | "Review Doc" link has no page | `../frontend/src/app/runbooks/page.tsx:133` | Code | Stage 4 |
| B14 | Embedding serializer names a missing field | `knowledge/serializers.py:10` | Tested | Stage 4 |
| B16 | Manual documents can be added twice after a restart | `knowledge/views.py:52` | Code | Stage 4 |
| B17 | Default Jira project is `KAN` (the fake link is fixed) | `approvals/executor.py` | Code | Stage 3 |
| B18 | "Join Workspace" works only for admins | `accounts/views.py` | Code | Ask owner if intended |
| B21 | Groq's free plan (8,000 tokens per minute) makes longer questions wait; several people at once wait longer | `agent/llm.py` | Tested | Owner: paid plan or other model |
| B22 | The AI sees only the first 5,000 characters of a tool result | `agent/graph.py` | Code | Accepted; needed for B21 |
| B23 | On a phone, the dashboard menu is cut to a thin strip | `frontend/src/app/dashboard/page.tsx` | Tested | Stage 5 |

## Project gaps

| ID | Gap | Fix |
|---|---|---|
| P1 | GitHub checks are written but have not run on GitHub | When pushed |
| P5 | Website container still uses the development server and root user | Stage 6 |
| P10 | Signed webhook addresses have no website page; use the API | Stage 1, with D12 |
| P11 | Tools are reviewed one at a time; slow for servers with many tools | Ask owner |

## Fixed on 2026-12-02 and 2026-12-03

S1, S2, S3, S4, S6, S8, S10, S11, S12, S14, B4, B5, B6, B7, B11, B12, B15, P2, P3, P4, P6, P7, P8, P9, B20 (a brief network failure showed a false PKCE error), S9, S13 (people now see only their own history), B3, B13, B19. Git history has the old descriptions.
