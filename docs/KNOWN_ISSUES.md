# Known issues

Checked on 2026-12-02. Line numbers may move.

- **Tested:** we ran code that showed the problem or its direct cause.
- **Code:** seen by reading; not run.

## Security and data

| ID | Problem | Where in `backend/` | Proof | Fix |
|---|---|---|---|---|
| S1 | Knowing an organization ID lets anyone join it as an engineer | `accounts/serializers.py:35` | Code | Stage 0 |
| S2 | Notion token can be saved without encryption or checking; a duplicate class replaces the version that does this | `integrations/views.py:196`, `:297` | Tested which class runs | Stage 0 |
| S3 | Datadog key is not encrypted | `integrations/views.py` | Code | Stage 0 |
| S4 | Integration replies include saved config, including unencrypted secrets | `integrations/serializers.py` | Code | Stage 0 |
| S5 | Webhooks lack provider signature checks | `integrations/views.py:30` | Code | Stage 1 |
| S6 | Duplicate keys are global, so one company's event can block another's | `integrations/models.py:40` | Code | Stage 0 |
| S7 | Two approvals at once can run an action twice | `approvals/views.py:95` | Code | Stage 3 |
| S8 | Audit rows can be edited; deleting an action deletes its audit rows | `approvals/models.py:63` | Code | Stage 1 |
| S9 | Untrusted text goes straight into AI prompts; the "question" guard only checks the first word | `agent/pipeline.py:117` | Code | Stage 2 |
| S10 | No request limits on login or chat | `backend/settings.py` | Code | Stage 0 |
| S11 | Login token is in browser storage; logout does not cancel it | `../frontend/src` | Code | Stage 0 |
| S12 | Any member, including viewers, can create API keys and revoke any key in the company | `accounts/views.py:118`, `:137` | Code | Stage 0 |
| S13 | Every member can read the whole company's chat history | `agent/views.py:120` | Code | Ask owner if intended |
| S14 | Database and Redis ports are open on the network; Redis has no password | `../docker-compose.yml` | Code | Stage 0 |

## Broken behavior

| ID | Problem | Where in `backend/` | Proof | Fix |
|---|---|---|---|---|
| B1 | Restart, scale, and rollback crash | `approvals/executor.py:146` | Tested | Stage 3 |
| B2 | **Flush Redis says it worked but does nothing** | `approvals/executor.py:178` | Tested | Stage 3 |
| B3 | `execute_command` can be proposed but cannot run | `agent/pipeline.py:17` | Tested | Stage 2 |
| B4 | GitHub event type is always `unknown` because the header name does not match | `integrations/adapters/github.py:6` | Tested header lookup | Stage 1 |
| B5 | Different pull requests get the same duplicate key | `integrations/adapters/github.py:45` | Tested key | Stage 1 |
| B6 | Failed event is marked as seen, so its retry is skipped for 24 hours | `integrations/views.py:50` | Code | Stage 1 |
| B7 | Updating Notion fails because an input is missing | `integrations/views.py:158` | Tested task call | Stage 1 |
| B8 | Runbooks never become searchable | `knowledge/tasks.py:44`, `knowledge/retriever.py:96` | Code | Stage 4 |
| B9 | Runbook version history is always empty | `runbooks/views.py:102` | Code | Stage 4 |
| B10 | "Review Doc" link has no page | `../frontend/src/app/runbooks/page.tsx:133` | Code | Stage 4 |
| B11 | Login fails for an email saved with capitals before `@` | `accounts/views.py:46` | Tested email saving rule | Stage 0 |
| B12 | 26–255 character company name passes the check, but database limit is 25 | `accounts/models.py:13` | Tested the check | Stage 0 |
| B13 | Empty runbook causes an undefined-name error | `runbooks/tasks.py:30` | Code | Stage 4 |
| B14 | Embedding serializer names a missing field | `knowledge/serializers.py:10` | Tested | Stage 4 |
| B15 | Confidence default is a list, not a number | `agent/models.py:19` | Code | Stage 0 |
| B16 | Manual documents can be added twice after a restart | `knowledge/views.py:52` | Code | Stage 4 |
| B17 | Jira links use a fake address; default project is `KAN` | `integrations/adapters/jira.py:17`, `approvals/executor.py:110` | Code | Stage 1/3 |
| B18 | "Join Workspace" works only for admins | `accounts/views.py` | Code | Ask owner if intended |
| B19 | Chat used all retries in our test; cause unknown | `agent/pipeline.py:187` | Tested once | Stage 2 |

## Project gaps

| ID | Gap | Fix |
|---|---|---|
| P1 | 0 tests and no GitHub checks | Stage 0 |
| P2 | 23 lint problems (18 errors, 5 warnings); type check passes | Stage 0 |
| P3 | Migrations are not committed | Stage 0 |
| P4 | Most Python libraries are not locked | Stage 0 |
| P5 | Development servers and root containers are used | Stage 0/6 |
| P6 | GitHub schedule never runs; Celery Beat is missing | Stage 1 |
| P7 | Search model downloads again when containers are recreated | Stage 4 |
| P8 | Website address is fixed to `localhost:8000` | Stage 0 |
| P9 | Website shows the wrong AI model name | Stage 0 |
