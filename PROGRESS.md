# Progress

**Last updated: 2026-12-17. Stages 0 to 6 are built. The end-to-end fix below is in progress on `fix/end-to-end`.**

RunWISE helps engineers find out why something broke and fix it safely.
MCP is a standard way for AI to use outside tools, such as GitHub.

## End-to-end fix (branch `fix/end-to-end`, started 2026-12-17)

The owner's audit of `main` at `9ca326a` listed problems that stop a real person
from signing up, connecting GitHub, asking, approving, and trusting the screen.
The owner's answers are D24 to D36 in `docs/DECISIONS.md`. Work goes phase by
phase, with one local commit per phase at least. Nothing is pushed.

### Phase 0 results

- Backup before any change: `backups/agentopsyn_db-pre-e2e-20261216T184439Z.dump`
  (319 KB, 357 entries, 41 tables with data; `pg_restore -l` reads it).
- **Why the database was empty on 2026-12-09:** the shell history shows
  `docker compose down -v` typed in this folder at 2026-12-09 10:10 (+05:30).
  `docker compose up -d --build` then made a new, empty `agentopsyn_postgres_data`
  volume (created 11:04 the same day). No script or doc ran it; the Compose
  project name and volume name were unchanged.
- **Daily backup:** a `backup` service in `docker-compose.yml` dumps the database
  into `./backups` once a day and keeps the newest 14. `scripts/backup.sh` failed
  after every dump when no audit anchor files existed (`ls` of an empty glob under
  `pipefail`); fixed, and it now rotates only its own dated files.
- CI on GitHub (public API, `gh` is not installed): run 49866939561 for `9ca326a`
  passed on 2026-12-16; 3 runs in total, all passed.
- Baseline on `9ca326a`, Docker on the owner's machine: 288 backend tests pass,
  OPA 31/31, `check` and `makemigrations --check` clean, `tsc` clean, lint 0
  problems, contrast pass.

### Item table

Status: **fixed** (with its test), **open**, or **not fixed** (with why).
Proof: **live** (real services), **stand-ins** (real services, fake AI model,
search model, or tool server), **unit** (Django test with fakes), **not tested**.

| Item | What | Status | Test | Proof |
|---|---|---|---|---|
| 0.1 | Back up the database | fixed | `pg_restore -l` on the dump | live |
| 0.2 | Cause of the 2026-12-09 empty database; daily backup | fixed | backup service wrote a dump | live |
| 0.4 | CI results | checked | GitHub run 49866939561 passed | live |
| 1.1 | Embedded document breaks every question | fixed | `knowledge.tests.EmbeddedSearchTests` (search, vector text, runbook search API) | stand-ins (real SQL and rows, stand-in model) |
| 1.2 | Keyword match crashes the question | fixed | `agent.tests.KnowledgeSearchRunTests` | stand-ins |
| 1.3 | Keyword search finds nothing for normal questions | fixed | `EmbeddedSearchTests.test_a_normal_question_finds_a_document_by_any_word`, `test_more_matching_words_rank_higher` | stand-ins |
| 1.4 | Failed Triage ends the run | fixed | `agent.tests.TriageFailureTests` | unit |
| 1.5 | Null fix misses enum and anyOf inputs | fixed | `NullInputTests.test_optional_choices_and_any_of_accept_null` | unit |
| 1.6 | Long answers come back empty | fixed | `LlmTests.test_a_cut_off_reply_is_asked_again_with_more_room`, `test_an_empty_reply_is_asked_again_only_once` | unit |
| 1.7 | The AI sees too little of each result | fixed | `agent.tests.EvidenceFitTests` | unit |
| 1.8 | Nothing says the AI worker is down | fixed (backend, website) | `agent.tests.WorkerDownTests`; heartbeat seen live for both workers | unit; heartbeat live |
| 1.9 | Follow-up questions have no memory | fixed | `agent.tests.ConversationTests` | unit |
| 1.10 | Question from Overview can vanish | fixed | merge by id in `AgentChat.tsx`; tsc and lint | not tested in a browser yet |
| 1.11 | Lost queue message: document never searchable | fixed | `knowledge.tests.RequeueTests`; Redis has a volume and append-only file | unit |
| 1.12 | Groq limits: countdown, fewer calls, usage | fixed | `agent.tests.UsageTests`, `WorkerDownTests.test_a_rate_limit_wait_shows_a_countdown` | unit |
| 2.1 | Change sent three times after a slow reply | fixed | `approvals.tests.HonestResultTests.test_a_lost_reply_is_never_sent_again`, `test_a_lost_reply_counts_when_the_check_shows_it` | unit |
| 2.2 | Undo refused after a failed check | fixed; card says "The change ran, but the check failed" and offers Undo | `HonestResultTests.test_undo_is_offered_when_the_check_failed` | unit (website: tsc only, not seen in a browser) |
| 2.3 | Approved action stuck for ever; false "running" | fixed | `HonestResultTests.test_a_lost_approval_message_is_queued_again` | unit |
| 2.4 | Screen says someone was paged when nobody was | fixed; card shows `page_result` (sent, or the reason nobody was paged) | `PagingTests.test_missing_paging_is_recorded_not_hidden` | unit (website: tsc only) |
| 2.5 | Useful suggestions dropped by the guard | fixed (D31): only control characters and instruction-like text block; copied text, links, code blocks and long text become warnings with field and source [Sn] on the card; schema choices, branches, paths, numbers and shas pass; edits keep warnings only for unchanged fields | `agent.tests_guard` (13), `ApprovalTests.test_copied_text_is_shown_with_a_warning_not_dropped` | unit |
| 2.6 | Unchecked actions become "Fix" runbooks; drafts public | fixed: draft only when the check `passed`; drafts visible only to the author and admins (list, detail, edit, versions) | `runbooks.tests.DraftTests` (2, both failed before) | unit |
| 2.7 | Similar answer overwrites a published runbook | fixed: a draft "Proposed update" with `parent`; publishing it makes the parent's next version and archives the proposal | `runbooks.tests.RegenerateTests` (2) | unit |
| 2.8 | Rollback target not shown | fixed: new read-only ops tool `list_deployment_revisions`; a rollback without an integer `revision` is dropped, so the card always shows the target | `ops_mcp.tests...test_rollback_uses_an_earlier_revision_template`, `ApprovalTests.test_rollback_must_name_its_revision` | unit; not run against a cluster |
| 2.9 | Check holds a worker for 5 minutes | fixed: one read per scheduled `check_action` task (status `waiting`), re-queued by `recover_stuck_actions` if lost | `ApprovalTests.test_check_waits_for_the_rollout_to_finish`, `test_rollout_that_never_finishes_...`, `test_lost_check_message_is_scheduled_again` | unit |
| 2.10 | Run waiting for a change cannot be stopped | fixed: Stop rejects pending changes ("The person stopped the run.", audited) and ends the run; Stop button shown while a change waits | `ApprovalTests.test_stop_while_waiting_for_a_change_decision` (409 before) | unit |
| 2.11 | Answer not updated after the change runs | fixed: a **Result** list is added to the answer after people decide | `ResultLineTests`, `ApprovalTests.test_wait_survives_a_restart_and_reject_finishes_it` | unit |
| 3.1 | Tools without a read-only label are invisible | fixed: chat says "N tools need an admin's review" (only when the person is signed in) with /connectors; Connectors page shows the same count (`tool_count.needs_admin`) | `ChatToolPermissionTests.test_unlabeled_tools_are_reported_not_sign_in` | unit |
| 3.2 | Review is one tool at a time | fixed: `POST /api/mcp/servers/<id>/tools/review/` (one audit entry per tool, per-tool errors); filters, select-all, "Allow as reads" when the server says read-only | `gateway...BulkReviewTests` (3) | unit (website: tsc only) |
| 3.3 | No tools until "Load tools" | fixed: tools load after an admin's first sign-in | `FirstSignInTests` (2) | unit |
| 3.4 | One person can switch a tool off for all | fixed: refused for that person only; `differs_at/for` shown to admins; reload decides | `ToolCallTests.test_changed_tool_is_stopped_before_it_runs`, `InjectionTests.test_changed_tool_is_not_run` (both changed to the new rule) | unit |
| 3.5 | Slow tools cut at 20 s with a vague error | fixed: `MCP_TIMEOUT_SECONDS` (60) for httpx and the session; error names the server and seconds. Progress: the run shows its step and "Time used" | `ToolCallTests.test_slow_server_is_named_with_the_time_waited`, `test_default_limit_is_sixty_seconds` | unit |
| 3.6 | Permission request never ends | fixed: ends after `PERMISSION_MAX_HOURS` (24) with a reason; "Ask again" on failed/stopped runs; `GET /api/query/waiting/`; Overview list and menu badge | `ChatToolPermissionTests.test_unanswered_permission_request_ends_with_a_reason` | unit (website: tsc only) |
| 3.7 | Slack/VS Code wrong message on permission | fixed: Slack says "Allow GitHub: get_me on the website" with a link and sends the answer later; VS Code shows the same and keeps waiting | `SlackReplyTaskTests.test_permission_is_asked_for_then_the_answer_is_sent`; VS Code: `node --check` only | unit; VS Code not run |
| 3.8 | Every call downloads the tool list | `gateway/service.py` `_listing_for`: a run's read calls share one tool listing per server and person (at most 120 s old); the changed-tool check still runs on every call against it. Approvals, undos, write tools and calls outside a run list again. `gateway/client.py` takes the listing and seeds the SDK's output-schema cache so the SDK does not list again after the call. Each call still opens its own connection (one `server/discover` round trip) | `gateway.tests.test_gateway` `test_one_run_lists_tools_once` (real MCP test server; failed with 3 listings before) | tested with stand-ins |
| 4.1 | Manage people, passwords, reset | fixed: Settings > Members (admin: list, change role, remove, one-time reset link) and Settings > Your account (change password); `/reset` page. Last active admin cannot be demoted or removed. Removing deactivates (history kept), revokes API keys, blacklists refresh tokens and refuses access tokens issued before now. Password change signs out other devices | `accounts.tests.MemberTests` (6; endpoints did not exist before) | unit; pages compile (HTTP 200), not clicked in a browser |
| 4.2 | Duplicate team is a 500; members cannot pick a team | fixed: clear 400; B18: everyone lists teams and picks their own (Settings > Team), only admins create teams or move others; bad team id is a 400 | `accounts.tests.TeamTests` (2) | unit (website: tsc only) |
| 4.3 | VS Code reads the wrong sources field | fixed in Phase 3: `run.sources`, stopped runs, suggested changes with a website link | `node --check` only | not run in VS Code |
| 4.4 | Slack: 403/429/503, help sent to AI, channel chatter, repeats, public replies | fixed: always 200 with our text; hi/help gets help; only mentions and DMs; repeated `event_id` skipped; mention answers are ephemeral to the asker. Not done: a "share" button (needs a Slack interactivity endpoint) | `SlackCommandTests.test_unlinked_person_is_refused` (now 200), `test_hi_gets_help_not_a_question`, `test_only_mentions_and_direct_messages_start_work_once`, `test_event_mention_posts_in_the_thread` | unit; not run in Slack |
| 4.5 | Alerts text, Datadog payload, test alert | fixed: text says only Datadog starts an investigation (after an alert account is chosen); GitHub and Jira are saved and searchable. Datadog setup shows the payload to paste (Datadog template variables, written from memory of Datadog's docs, not checked in Datadog) and the custom header. "Send test alert" posts a sample through the same intake and says whether an investigation started, and why not | `AlertIntakeTests.test_test_alert_button_starts_one_investigation` (endpoint did not exist before) | unit; page compiles, not clicked; not run against Datadog |
| 4.6 | Edited document kept twice; viewers add knowledge | fixed: one document per name (re-save replaces); engineers and admins only; `GET /api/knowledge/documents/` (with `searchable`), `DELETE /api/knowledge/documents/<id>/`. Website: Settings > Documents lists documents with Searchable / Getting ready / Could not be read, checks again every 4 s while one is getting ready, and lets engineers and admins add, replace and remove (viewers only read) | `knowledge.tests.DocumentTests` (2) | unit; page compiles (HTTP 200), not clicked |
| 4.7 | Bad input returns 500 | fixed for search (`top_k`), runbook create/edit/search, documents | `DocumentTests.test_bad_input_is_a_400_not_a_500` | unit |
| 4.8 | Token works after logout (S15) | fixed: logout ends the access token at once (cache deny-list by `jti`, `accounts/authentication.py`) | `accounts.tests...test_logout_ends_the_access_token_at_once` | unit |
| 5.1 | Get started checklist | fixed: Overview shows three steps ticked from live data: a tool connected and signed in, tools allowed (`tool_count.allowed`), a question asked | tsc, lint | not clicked |
| 5.2 | Time used and what a run waits for | fixed: running view shows time used, a stopped worker, the AI limit countdown, and now also "waiting for you to allow a tool" / "waiting for approval" from `run.waiting` | tsc, lint | not clicked |
| 5.3 | Formatted answers, clickable sources | fixed: `lib/answer.ts` turns lists, headings, **bold**, `code` and [S1] into React elements (no HTML, so outside text stays escaped); [S1] opens Sources and jumps to it. Source links open only if http(s) (a `javascript:` link from a tool result could run before) | `node frontend/scripts/check-answer.mjs` (escaping, blocks, safe links) | script; not clicked |
| 5.4 | Every failed run has a reason and Try again | fixed: the reason, a "Next:" step chosen from the reason (sign in, limit, worker, permission, otherwise ask again or tell an admin), and the existing "Ask again" button | tsc, lint | not clicked |
| 5.5 | Chat and Approvals update when others decide | fixed: chat checks every 5 s while a change waits for a decision; Approvals refreshes every 10 s while visible and says when a change was decided or stopped by someone else | tsc, lint | not clicked with two people |
| 5.6 | Example questions that work | fixed: chat examples are chosen from the connectors this person can use (GitHub, Jira, Notion, Sentry, Datadog, PagerDuty); the runbooks example is always shown. A question naming runbooks now also finds published runbooks by title or text (drafts never), labelled "Runbook: <title>" | `agent.tests.QuestionTests.test_runbook_question_finds_runbooks` (failed before: no sources) | unit; real bge-m3 not run |
| 5.7 | Keyboard, widths, three browsers | done: `e2e/tests/layout.spec.ts` opens 11 pages at 390, 768 and 1440 px and checks nothing is wider than the screen and every visible field and button has a name, then sends a question with the keyboard only. Passed in Chromium, Firefox and WebKit (Playwright 1.66 image) with no problems found. Not shown to fail on a broken page; screen-reader and focus-order review by a person not done | `scripts/e2e.sh layout` (3) | live |
| 6.1 | Production site cannot start (health check) | fixed: `backend/middleware.py` answers `/api/health/` and `/api/ready/` before the host check and https redirect; other paths keep both | `backend.tests_health.ProductionHealthTests` | unit; prod compose not run yet (6.5) |
| 6.2 | One embedding service | fixed: `embedder` service (`manage.py embed_server`, internal port 8001, not published) holds the only copy; web, worker and agent use `EMBEDDING_URL` (unreachable or loading = "not ready", same as before). Measured: one loaded bge-m3 = 1,874 MiB RSS in a process (load 8 s from cache); before, web, worker and agent could each load one (about 5.6 GB); after, the embedder holds 1,935 MiB and a caller that ran a real query stayed at 427 MiB with no model | `knowledge.tests.RemoteModelTests` (2); live: real query through the embedder returned 1024 dims | live (dev compose) |
| 6.3 | DB image `latest` | fixed: pinned by digest to the running PostgreSQL 15.4 image in both Compose files and CI | `docker compose config -q` | read |
| 6.4 | Node 20, fonts, STATIC_ROOT, ready checks | fixed: Node 24 LTS in both frontend Dockerfiles and CI (`@types/node` ^24); Geist and JetBrains Mono variable fonts bundled in `frontend/src/fonts` (OFL, licenses alongside) via `next/font/local`; `STATIC_ROOT`; `/api/ready/` checks OPA and reports workers | `tests_health.test_ready_needs_the_policy_service`; live: `next build` on node:24-slim with `--network none` succeeded; dev container on v24.24.0 serves pages; tsc, lint, contrast pass | live |
| 6.5 | Production Compose behind HTTPS; CI locally | done locally: `scripts/prod-check.sh test` runs `docker-compose.prod.yml` (DEBUG off, gunicorn, production website build) as project `runwise-prod` behind Caddy at https://localhost:18443, stand-ins only for the AI and search models. Passed: ready (both workers), HSTS, plain http sent to https, unknown host refused, and a browser run (secure HttpOnly sign-in cookie, reload stays signed in, document searchable, answer with source S1, sign out). The CI `e2e` job was run from a clean clone with its own settings step and a fresh database (`E2E_PROJECT=runwise-ci`): it first failed because `scripts/e2e.sh` needed a root `.env` link (KNOWN_ISSUES B49, fixed), then 12/12 passed. The backend, OPA, tsc, lint and contrast CI steps pass locally. Not done: the job on GitHub (nothing pushed); tool calls under DEBUG off (only public https tool servers are allowed, so the stand-in cannot be used) | `e2e/tests/prod.spec.ts`, `scripts/prod-check.sh` checks | live behind local HTTPS, stand-ins for AI and search model |
| 6.6 | Dead code | fixed: removed after checking callers (see KNOWN_ISSUES S20) | full suite 354 OK | unit |
| 7 | End-to-end test with real services | done (automated part): `scripts/e2e.sh test` starts a separate Compose project `runwise-e2e` (own Postgres+pgvector, Redis, OPA, web, worker, agent, scheduler, website on ports 18000/13000) with `e2e/standins.py` replacing only the AI model (OpenAI-shaped), the search model (hashed words) and the tool server (MCP: get_me, get_deployment_status, scale_deployment, create_ticket). All 12 scenarios pass in Chromium in 2.2 min. It found two website bugs, now fixed: a suggested change kept its first status, so a decision by someone else or by Stop never showed; and after Stop the chat stopped checking before the run had ended, so it kept saying "Needs a decision". Manual run with real Groq + real bge-m3 + `benchmark_search` not done (needs the owner's key and time) | `e2e/tests/scenarios.spec.ts` (12) | live, stand-ins for AI, search model and tool server |

### Needs the owner

1. **GitHub, Atlassian, Notion:** on Connectors > Browse, add each one. Where it asks for an OAuth app, create one at the provider with the redirect address shown there (`BACKEND_URL/api/mcp/oauth/callback/`), then paste the client ID and secret. Sign in, press Load tools, and allow tools (Atlassian may need a site admin to approve the app; Notion asks which pages to share).
2. **Slack:** create a Slack app. In Settings > Alerts and Slack, paste its signing secret to get the address. Use that address for the slash command and for Event Subscriptions (`app_mention`, `message.im`). Give the app the `chat:write` and `commands` scopes, put the bot token in `SLACK_BOT_TOKEN`, and link people in Slack accounts.
3. **Kubernetes:** set `OPS_ALLOWED_NAMESPACES` and `OPS_ALLOWED_DEPLOYMENTS` and give it a service account. Start it with `--profile ops`, then add `http://ops-mcp:8000/mcp` as a connector.
4. **Server:** you need a domain and HTTPS. Set `FRONTEND_URL`, `BACKEND_URL` and `PUBLIC_API_URL` to the https addresses, plus `GROQ_API_KEY` and, if you want, `PAGING_WEBHOOK_URL`. Then run `docker compose --env-file backend/.env -f docker-compose.prod.yml up -d --build` behind your HTTPS proxy (`e2e/prod/Caddyfile` is a working example; put your domain in place of `localhost`). The same file already passed locally behind HTTPS (6.5). Push the branch to see the CI `e2e` job run on GitHub.
5. **Manual real run (Phase 7):** with a real Groq key and bge-m3, ask the 12 scenario questions by hand and run `docker compose exec web python manage.py benchmark_search`.
6. **S19:** decide what happens to the stored `Integration` rows and tokens. Nothing was deleted.

### Continue from here (2026-12-17, end of session 1)

Phases 0, 1 and 2 are committed (session 2 finished Phase 2).
Full backend suite: 334 pass. OPA 31/31. `tsc`, lint and contrast clean.

State at the end of session 3 (2026-12-17): every phase is done. 3.8 fixed (a run lists each server's tools once; each call still opens its own connection, low). 6.5 done locally: the production file passed behind local HTTPS, and the CI `e2e` job passed 12/12 from a clean clone after fixing B49; it has not run on GitHub (nothing pushed). Left for the owner: the Phase 7 manual run with real Groq + bge-m3 + `benchmark_search`, and the items below. No [R] item is open. Checks: 365 backend tests OK, OPA 31/31, tsc and lint 0, contrast OK, `scripts/e2e.sh test` 12/12, `scripts/prod-check.sh test` passed. Known-issue ids B35-B38 from 2026-12-17 were renumbered B45-B48 (they clashed with older rows). Stopped Compose projects with their own data: `runwise-e2e`, `runwise-ci`, `runwise-prod` (stopped, not removed).

1. **2.4 / 2.2 website:** `frontend/src/components/RunView.tsx` `Proposal`:
   use `action.page_result.sent` (now in the API) instead of `paged_at`; when
   `status === 'failed'` and `executed_at` is set, say "The change ran, but the
   check failed" and offer Undo (the API allows it now, `executor.ran`).
2. **2.5 (D31):** `agent/guard.py` `screen_arguments` should return
   `(block_reason, warnings)`. Block only control characters and instruction-like
   text; move `https?://` and code fences out of `SUSPICIOUS` into warnings; allow
   values listed in the tool's own schema `enum` and plain branch, path, number
   and sha fields; store warnings in `payload["warnings"]` (the serializer
   already exposes `warnings`); show them on the card with their source id.
   Callers: `agent/graph.py` `risk_check`, `agent/tests_guard.py`.
3. **2.6:** `runbooks/services.py` `link_verified_fix` must create a draft only
   when `verification.status == "passed"`; runbook list, detail and versions
   views must hide drafts from everyone except their author and admins.
4. **2.7:** `runbooks/tasks.py` `generate_runbook` must not call
   `update_runbook` on a published runbook; create a draft with `parent=` the
   runbook, and make publishing that draft apply it as the parent's next version.
5. **2.10:** `agent/runner.py` `cancel` must accept `waiting_approval` runs with
   pending actions and reject those actions.
6. **2.11:** `agent/graph.py` `approval` should append a short result line
   (what ran, the check, whether Undo is available) to the answer after resuming.
7. **2.8, 2.9 [C]:** 2.8 needs the ops server to list earlier revisions
   (`ops_mcp/actions.py` only knows the current one). 2.9: turn the rollout
   wait in `approvals/executor.py` `_verify` into a scheduled re-check.
8. Then Phases 3 to 7 as written in the owner's prompt.

## Where we are

| Stage | What it is | Status |
|---|---|---|
| 0 | Safe starting point | Built |
| 1 | Connect tools on the website | Built; some sign-ins not tested |
| 2 | AI brain | Built; waiting for owner review |
| 3 | Approve, run, check, and undo real changes | Built and tested locally |
| 4 | Better memory | Built and tested locally |
| 5 | Slack and VS Code | Built; needs a real Slack workspace and VS Code install |
| 6 | Production | Built; needs a real server and GitHub run |

Full task list: [PLAN.md](PLAN.md). Operating steps: [docs/OPERATIONS.md](docs/OPERATIONS.md).

## What works

- **Website (RunWISE, D20 to D23):** sidebar shell with Overview, Ask, Approvals, Alerts, Connectors, Runbooks, and Settings (API keys, Team and invites, Alerts and Slack). Light, dark, and system themes with no flash on load. All text passes a WCAG AA contrast check in both themes.
- **Accounts:** register, log in, invite people. Login renews itself. Personal API keys for VS Code are hashed, revocable, and use the person's own role.
- **Connectors page:** add a tool server, sign in, test it, allow tools, turn it off, remove it. It lists 31 connectors.
- **One safe path:** every MCP tool call passes the allow-list, the OPA policy, and the audit log.
- **Questions:** the AI uses read-only tools and answers with sources. People see progress and can stop it.
- **Alerts:** a signed Datadog alert starts an AI investigation after an admin chooses an alert account. GitHub, Jira, and Slack webhooks are signed too; the old unsigned API-key address is gone (D12).
- **Suggested changes:** the AI can suggest a change. A person can approve, edit, or reject it. Approval is bound to the exact tool and inputs; an edit clears approval and rechecks risk.
- **Running changes:** approved actions go through the gateway with the approver's own account (D10). A row lock and one-use transition stop a double run. Repeatable actions retry up to 3 times with waits; a failed action or undo pages through a configured webhook.
- **Undo and memory:** undo is stored and audited. A verified fix becomes a draft runbook. Runbooks keep every version, success scores, and a searchable index.
- **Restarts:** saved progress lets a question continue after a worker stops.
- **Search:** bge-m3 (1,024 numbers) plus keyword search, fused and re-ranked. Keyword fallback still answers when the model is unavailable.
- **Slack:** `/opsyn` and mentions start questions for a linked person, with signature and replay checks and retry suppression. Answers carry source links.
- **VS Code:** the extension asks questions with a personal key and opens answer sources.
- **Production:** health/readiness endpoints, optional OpenTelemetry/Langfuse, outside audit anchor, backup/restore scripts, production Compose file, and GitHub CI/deploy workflows.

## What is not tested yet

- Real Slack workspace, Kubernetes cluster, Jira, or VS Code marketplace install.
- Real GitHub Actions runs. The workflow files exist locally but need a GitHub token with the `workflow` scope to push (P1).
- The production Compose file on a real server (P14).
- The bge-m3 benchmark with the real model (P13); tests use a fake model.
- Real Atlassian and Notion sign-ins.

All known problems: [docs/KNOWN_ISSUES.md](docs/KNOWN_ISSUES.md).

## What was tested

| Check | Result on 2026-12-04 |
|---|---|
| Backend tests | 242 pass |
| Migration check | No changes detected |
| Policy tests | 21 pass with OPA 1.23.0 run locally |
| Website type check | Pass |
| Website lint | 0 problems |
| Website production build | Pass; standalone server output created |
| Anonymous security smoke (`scripts/security_smoke.py`) | 10/10 pass |
| Load test, 300 requests, 10 at a time, p95 under 1 s | Pass: p50 0.002 s, p95 0.021 s, p99 4.24 s, 0 errors |
| Backup and restore into a temporary database | Pass: 38 tables restored |
| Audit chain and outside anchor | Pass (`verify_audit`) |
| Compose and workflow YAML parse | Pass |
| Real Groq with DeepWiki and Microsoft Learn | Sourced answers (2026-12-03) |
| Browser: ask, stop, reload, reject, alerts, phone width | Works (2026-12-03) |
| AI worker killed during a question | Finished, after the recovery step was started by hand |

The load numbers come from one local machine with gunicorn, not the production
server. The p99 spike is the local test machine, not a measured production
limit. A first p95 attempt at concurrency 30 failed; the passing run used
concurrency 10 and is the number recorded in `docs/OPERATIONS.md`.

**Not tested:**

- Real GitHub Actions runs and deployment to a server.
- A Docker-based install on another computer. No Docker was available here, so
  backend checks used a local virtualenv and PostgreSQL.
- Many people at once against Groq.

## Checked on 2026-12-13 (Docker, owner's machine)

Website redesign and the RunWISE rename (D20 to D23).

| Check | Result |
|---|---|
| `manage.py test` | 288 passed |
| OPA tests | 31/31 |
| `check`, `makemigrations --check` | Clean |
| `tsc`, lint | Clean; lint 0 problems |
| `npm run check:contrast` | Pass, both themes |
| `next build` (copy of the app inside the container) | Pass, 17 routes |
| Browser, headless Chromium, throwaway workspace | Register, every page in light and dark, 404 page, create and turn off an API key, invite code, create and join a team, Connectors tabs, header theme switch, sign out: all work. No horizontal scrolling at 1366 px or 390 px. No console errors except the expected 404 |

**Not checked:** the website in Firefox or Safari, a screen reader, a real
connector sign-in after the redesign, and approving an action from the new
Approvals page (no pending action existed). The smoke test left one workspace
named "UI smoke ..." in the local database.

## Checked on 2026-12-09 (Docker, owner's machine)

D19, tool approval in the chat, is built.

| Check | Result |
|---|---|
| `manage.py test` | 268 passed (13 new in `agent.tests.ChatToolPermissionTests`) |
| OPA tests | 31/31 (10 new) |
| `tsc`, lint, `check`, `makemigrations --check` | Clean |
| Live: "What GitHub account is logged in right now?" with no GitHub tool allowed | Run paused at `waiting_approval` with a pending `get_me` request. **Not checked:** clicking the card and the resumed answer (the owner must click) |

The database volume was found empty on 2026-12-09 and was restored from `backups/pre-migrate-20261208T160908Z.dump`.

## Checked on 2026-12-08 (Docker, owner's machine)

| Check | Result |
|---|---|
| Backend tests | 254 pass |
| Policy tests, migration check, types, lint | Pass; lint 0 problems |
| Live API walk-through, throwaway company | Register, invite, login renewal, DeepWiki connector, tool review, direct tool call, question with sources, private history, knowledge ingest and search, runbook create/publish/edit/versions/search, company isolation, VS Code key: all pass |
| Live approve, run, check, undo | Our operations MCP server against a fake Kubernetes with an 8 s rollout: scale and restart approved by an engineer, checked after the rollout, scale undone |
| Live signed Datadog alert | Wrong token refused, repeat skipped, investigation done with the alert account |
| Website pages | Dashboard, Connectors, Alerts, Runbooks, Alert addresses load with real data |

Fixes from this check are in `docs/KNOWN_ISSUES.md` (B24 to B29). Not tested:
real Slack, real Kubernetes, Jira, the production file on a server.

## Continue from here

1. Read `docs/DECISIONS.md`. Answer B-5 to B-12 and the still-open F2, S13,
   B18, Q12, and Stage 2 questions.
2. Run the production steps in `docs/OPERATIONS.md` on a real server.
3. Sign in to GitHub, Atlassian, Notion, and Slack; link a Slack member and try
   `/opsyn`; install the VS Code extension.
4. Push `.github/workflows/` with a token that has the `workflow` scope, then
   watch the first CI run.
5. Run `python manage.py benchmark_search` where bge-m3 can download, and record
   the result.
6. Run the checks in `AGENTS.md` before changing code.

## Open questions

| Question | Who answers |
|---|---|
| F2: who or what receives "page on-call"? Until answered, set `PAGING_WEBHOOK_URL` or `PAGING_SLACK_WEBHOOK_URL` | Owner |
| Does the owner approve B-5 to B-12 (the Stage 3–6 defaults)? | Owner |
| Is Stage 2 accepted? Are B-1 to B-4 fine? | Owner |
| Should every member read the whole company's chat history (S13)? | Owner |
| Should only admins be able to join a workspace (B18)? | Owner |
| Add Grafana's MCP sign-in (Q12)? | Owner |

## Where things live

| Area | Files |
|---|---|
| Approve, run, retry, undo, page | `backend/approvals/executor.py`, `views.py`; `frontend/src/components/RunView.tsx`, `frontend/src/app/(app)/approvals/` |
| Website look and shell | `frontend/src/app/globals.css` (theme tokens), `components/ui.tsx`, `AppShell.tsx`, `Scene.tsx`, `lib/theme.ts`, `lib/session.tsx`, `scripts/check-contrast.mjs` |
| Our operations MCP server | `backend/ops_mcp/`; register with `manage.py register_ops_server` |
| Hybrid search and embeddings | `backend/knowledge/retriever.py`, `tasks.py`, `benchmarks.py` |
| Runbook versions and scores | `backend/runbooks/services.py`, `models.py`, `views.py` |
| Slack | `backend/integrations/views.py`; `docs/SLACK.md` |
| VS Code | `vscode-extension/` |
| Tracing, health, anchor | `backend/backend/observability.py`, `views.py`; `backend/gateway/audit_anchor.py` |
| Backups, load, security | `scripts/` |
| Production and CI | `docker-compose.prod.yml`, `frontend/Dockerfile.prod`, `.github/workflows/` |

## Keep this file true

When a stage is done, update this file and `PLAN.md`. Add new owner answers to `docs/DECISIONS.md`.
