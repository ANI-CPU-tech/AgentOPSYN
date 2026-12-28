# Known issues

Checked on 2026-12-08. Line numbers may move.

- **Tested:** we ran code that showed the problem or its direct cause.
- **Code:** seen by reading; not run.

## Open

| ID | Problem | Where | Proof | Next |
|---|---|---|---|---|
| S15 | After logout, an already issued login token works for up to 15 minutes | `backend/settings.py` | Code | Accepted for now; short expiry limits it |
| B18 | "Join Workspace" works only for admins | `accounts/views.py` | Code | Ask owner (B-12); current behavior is intentional until answered |
| B21 | Groq's free plan makes longer questions wait; several people at once wait longer | `agent/llm.py` | Tested | Owner: paid plan or another model |
| B22 | The AI sees only the first 5,000 characters of a tool result | `agent/graph.py` | Code | Accepted; keeps prompts inside B21 |
| P1 | GitHub checks are written but have not run on GitHub | `.github/workflows/` | Written | Push with a token that has the `workflow` scope |
| P11 | Tools are reviewed one at a time; slow for servers with many tools | `gateway` | Code | Ask owner |
| P12 | No real Kubernetes, Jira, Slack workspace, or VS Code marketplace test | `ops_mcp/`, `docs/SLACK.md`, `vscode-extension/` | Not tested | Owner test before relying on it |
| P13 | The real bge-m3 benchmark has not run because the model is not available here; tests use a fake model | `knowledge/benchmarks.py` | Not tested | Run `benchmark_search` on a machine with the model |
| P14 | The production Compose file and deploy workflow have not run on a real server or GitHub | `docker-compose.prod.yml`, `.github/workflows/` | Not tested | First production deploy |
| B30 | After a failed check the action is `failed`, so the website offers no undo even though the tool ran | `approvals/executor.py`, `gateway/service.py` `undo_problem` | Code | Ask owner: allow undo of a failed action whose tool ran |
| B31 | With `groq/openai/gpt-oss-20b`, the Plan step often gets "Parsing failed" from Groq (0 of 6 tries worked; `gpt-oss-120b` had 0 parse failures in 6) | `agent/llm.py`, setting `AI_MODEL` | Tested | Retries added (B26). Owner: choose the model |
| P15 | Production web runs 4 gunicorn processes; each loads its own bge-m3 (about 2.3 GB), plus 1 in `worker` and 1 in `agent`: about 14 GB RAM | `docker-compose.prod.yml` | Code | Owner: server size, or fewer web processes |
| S20 | Fixed 2026-12-17 (D35, 6.6): `integrations/handshakes.py`, `scrape_github_history`, `sync_all_github_repos`, `sync_notion_pages`, `get_notion_page_text` and `approvals/safety.py` (`classify_risk`) removed; nothing called them. Stored `Integration` rows and tokens are untouched and wait for the owner (S19) | `integrations/`, `approvals/` | Fixed | — |

## Accepted limits

| ID | Limit | Why it is accepted |
|---|---|---|
| S13 | People see only their own chat history | Open decision; answers can contain one person's private tool data (B-1) |
| Q12 | Grafana is not in the catalogue | D14; a new owner decision would change it |
| F2 | Paging needs a configured webhook | Owner has not chosen a paging product (B-5) |
| B33 | Until the search model has loaded (first start, or after the model cache is deleted), tool picking with more than 10 tools uses shared words and can miss the right tool, e.g. `get_me` for "which account is logged in" (`agent/tools.py` `choose`) | The model loads in the background within minutes; ranking is right after that |
| S19 | Old `Integration` rows and their encrypted API-key tokens are kept for data history (D18), but no route or scheduled task reads them | D12 removed the paths; revoke those provider tokens and delete the rows when the owner no longer needs the history |

## Fixed on 2026-12-14

| ID | Problem | Fix |
|---|---|---|
| B44 | The website felt laggy. The backdrop SVG ran endless CSS animations, so the browser redrew the whole page 60 times a second, and every card's `backdrop-blur` was redrawn with it. Tested at 1600×1000 in Chromium: compositor busy 1,386 ms of every 4 s on the login page | `Scene.tsx` draws on a small pixel canvas, 12 frames a second, none while the tab is hidden, one still frame for reduced motion. Cards have no backdrop blur. Login page now 235 ms per 4 s; dashboard 365 ms (1,304 ms with the card blur put back) |
| B43 | The lighthouse in the backdrop floated above the cliff | Buildings stand on the lowest ground under them |

## Fixed on 2026-12-13

| ID | Problem | Fix |
|---|---|---|
| B42 | The team create and join forms showed to everyone, but the API allows only admins, so others got an error | Moved to **Settings → Team and invites**, shown only to admins |
| B41 | Team errors used `alert()` popups and removing an alert address used `window.confirm` | Messages show on the page; removals ask in place (`ConfirmBar`) |
| B40 | The docs said people create a personal API key on the website, but there was no page for it | **Settings → API keys**: create, copy once, turn off |
| B39 | The Runbooks list hid load errors (only `console.error`) and showed the smoothed success score as a percentage of tries | Error shows with Try again; the card shows "Worked N of M times" |

## Fixed on 2026-12-09

| ID | Problem | Fix |
|---|---|---|
| B38 | "Latest commits in latch verify repository" failed: the AI searched commit text across all of GitHub, or wrote `repo:latch-verify` with no owner and the wrong spelling (the repo is `ANI-CPU-tech/LatchVerify`) | `agent/graph.py`: triage also returns the `repository` and `page` the question names; the identify step (`_look_up_names`) looks them up with allowed search tools and tells the AI the exact owner/repo or page ID. `_fix_repos` turns a bare `repo:name` or a guessed `owner`/`repo` into the real one with `search_repositories` (prefers the person's own account). Live: `_fix_repos` turned `repo:latch-verify` into `repo:ANI-CPU-tech/LatchVerify` and `list_commits` then ran on the right repo. **Not checked live:** the triage name step and a full answer (OpenRouter free daily limit used up) |
| B37 | Asking for a Notion page by title failed: the AI passed the title to `notion-fetch`, which needs an ID or URL, got `validation_error`, and stopped | `agent/graph.py`: the investigate rules say to search for a named page first; after a failed call the next round names the failure and ranks search tools first (`_last_failure`, `_wanted`); a failed identity lookup is dropped. The AI did not always follow that, and sometimes the search tool was not even offered. Now code does it: `_with_searches` offers a connector's search tool next to any tool that needs an ID or URL, and `_title_lookup` / `_best_match` turn a title given as an ID into a search, then read the result with the exact (or containing) title. Live with `nvidia/nemotron-3.5-super-vl:free`: 2 of 2 runs read "React notes" (search, then fetch by ID) and answered from the page |
| B36 | The AI guessed account names (e.g. owner `anirudh-realm` for the repo `anirudh-realm`), got 404, then tried a tool that does not exist; the retry resent the same request 3 times and gave up | New `identify` step in `agent/graph.py` reads the person's own account first with an allowed no-input identity tool (e.g. GitHub `get_me`); `agent/llm.py` retries a refused reply with the reason; the investigate prompt says to look names up, not guess. Live: 3 of 3 runs answered "latest commits in anirudh-realm" with sources |
| B35 | Groq's model filled optional tool inputs with `null` (e.g. `get_teams` `{"user": null}`); Groq refused the reply against the schema, all 3 retries failed, and the run skipped investigation ("The AI model could not process this request.") | `agent/tools.py` `compact_schema` lets optional inputs be null in the prompt; `agent/graph.py` `_arguments` drops null inputs before the call. The word fallback in `choose` also weights rare words higher |
| B34 | On networks with DNS64 (some hotspots), hosts such as `github.com` also resolve to NAT64 addresses (`64:ff9b::/96`). The address check refused all NAT64 addresses, so every GitHub sign-in refresh failed with "The sign-in service did not answer." | `gateway/net.py` `is_public_ip` checks the IPv4 address inside a NAT64 address; private ones are still refused |
| B32 | Every tool had to be allowed on the Connectors page before the AI could read with it | D19: the chat asks the person (`agent/graph.py` `ask_tools`, `agent/views.py` `ToolRequestView`, `gateway/service.py` `grant_for`, `policy/gateway.rego` `read_ok`) |
| B45 | Fixed 2026-12-17 (found by the Phase 7 run): a suggested change kept the status it first showed, so a decision by another person or by Stop never appeared in the chat | `frontend/src/components/RunView.tsx` | Fixed | — |
| B46 | Fixed 2026-12-17 (Phase 7): after Stop on a run waiting for a change, the chat stopped checking before the worker ended the run and kept saying "Needs a decision" | `frontend/src/components/AgentChat.tsx` | Fixed | — |
| S21 | Fixed 2026-12-17 (5.3): a source link from a tool result was used as `href` without a check, so a `javascript:` link could run in the page; now only http(s) links open | `frontend/src/components/RunView.tsx` | Fixed | — |
| B47 | Web, worker and agent still import PyTorch through `sentence_transformers` at start (about 400 MB each) although the embedder now holds the model; a lazy import would save it but tests patch that name | `backend/knowledge/tasks.py` | Open | Low |
| B48 | Fixed 2026-12-17 (3.8): each tool call listed every tool again. A run's read calls now share one listing per server and person (at most 120 s old); the changed-tool check still runs on each call. Still open, low: each call opens its own connection (one `server/discover` round trip) | `backend/gateway/service.py` `_listing_for`, `backend/gateway/client.py` `call_tool` | Fixed (listing) | Low |
| B49 | Fixed 2026-12-17 (6.5, found by running the CI job from a clean clone): `scripts/e2e.sh` relied on a root `.env` link that only exists on a set-up machine, so the CI `e2e` job would fail at once with `required variable DB_PASSWORD is missing a value`. It now passes `--env-file backend/.env` | `scripts/e2e.sh` | Fixed | — |
| B50 | Fixed 2026-12-29 (found with a real Slack workspace): the answer said "I do not have a Slack messaging tool" while its own suggested `slack_send_message` waited for approval. The answer step was told only how many changes waited; it now gets their tool names. The model writes the sentence, so a wrong one is less likely, not impossible | `backend/agent/graph.py` `answer` | Fixed | Low |
| B51 | Fixed 2026-12-29 (found with a real Slack workspace): a request to send a message was treated as a plain question, so no change was suggested. Sorting the question allowed 300 tokens, then 600; the reasoning model used them all, the reply was cut off, and the default "no change wanted" was used without telling anyone. It now allows 500 (1000 for models other than gpt-oss), then double. Still open, low: if sorting fails anyway, the screen does not say so | `backend/agent/graph.py` `triage` | Fixed (limit) | Low |
| B52 | Fixed 2026-12-29 (found with real GitHub, Notion, and Slack): a question that names several connectors ended with "no Slack tool". (1) The few tools shown to the AI all came from one or two connectors; each named connector now gets its best tools in turn, and a tool that needs a `channel_id` brings the channel search. (2) A model that thinks at length used all its room and replied with nothing; models other than gpt-oss get double the room, and OpenRouter models are asked for low thinking. (3) With no suggestion, the answer guessed that a tool was missing; it is now told not to. Suggest step with the real model: 3 of 3 correct. The whole question was not run again | `backend/agent/tools.py` `_share`, `backend/agent/graph.py`, `backend/agent/llm.py` | Fixed | Low |

## Fixed on 2026-12-08

- **B24 (tested):** after `git pull`, the four new migrations were not applied,
  and the worker failed every 5 minutes with `column ... approved_payload does
  not exist`. Applied; `DEVELOPMENT.md` now lists the after-pull steps.
- **B25 (tested):** the first search, question, or runbook step downloaded
  bge-m3 (about 2.3 GB) inside the request, so search hung for minutes and a
  question with more than 10 tools failed. The model now loads in the
  background; until it is ready, search uses keywords and tool choice uses
  shared words. Embeddings retry each minute instead of holding a worker.
- **B26 (tested):** Groq's "Parsing failed" reply was not retried, so the Plan
  step gave up at once (see B31).
- **B27 (tested):** the action check read the deployment at once, so it passed
  before the rollout had finished. It now waits until every pod is new and
  available (`rolled_out`), up to `ACTION_VERIFY_SECONDS`, and stops early on
  `ProgressDeadlineExceeded`. A failed check pages instead of running the change
  again, and a rollback without a fixed revision is no longer retried (a second
  try would go back one version too far).
- **B28 (code + unit test):** Slack replies slept in a worker for up to 2
  minutes and gave up before a 4-minute question could finish. They now
  re-check without holding a thread, for the whole run time, and only post to
  `https://hooks.slack.com/`. The VS Code extension now waits 6 minutes.
- **B29 (code):** the Celery worker used one process per CPU, and each loaded
  its own bge-m3 (12 copies on a 12-CPU machine). It now uses 4 threads that
  share one copy, like the `agent` worker.
- `backups/` is now ignored by git; it holds database dumps.

## Fixed on 2026-12-04

S5, S7, S16, S17, S18, B1, B2, B8, B9, B10, B14, B16, B17, B23, P5, P10.
Git history and the Stage 3–6 tests have the details.

- **S5:** the old unsigned API-key webhook address is gone; only signed
  `webhooks/in/<id>/` remains.
- **S7:** approval uses a row lock and a one-use status transition.
- **S16:** each audit entry is also written to a keyed file outside the
  database; `verify_audit` checks both.
- **S17:** Compose refuses to start without `DB_PASSWORD`; no sample password
  is in the repository.
- **S18:** inputs copied from tool results must be plain identifiers; free text
  and instructions are refused before an action is saved.
- **B1/B2:** the executor uses the MCP gateway for every action; no flush or
  direct crash paths remain.
- **B8/B9/B14/B16:** hybrid search, permanent versions, the serializer field,
  and repeat-safe manual ingest are fixed and tested.
- **B10/P10:** the runbook detail page and the signed-webhook/Slack admin page
  exist.
- **B23:** the dashboard stacks on a phone instead of clipping the menu.
- **P5:** the production website image uses Next.js standalone as a non-root
  user.

## Fixed earlier

S1, S2, S3, S4, S6, S8, S10, S11, S12, S14, B3, B4, B5, B6, B7, B11, B12, B13,
B15, B19, B20, P2, P3, P4, P6, P7, P8, P9. Git history has the old
descriptions.
