# Plan

**Status: Stages 0 to 6 are built and tested locally. Owner review and real accounts still needed.**

Target: [architecture diagram](assets/architecture.png). Design: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Now

- [x] Run the current app in Docker
- [x] Read the code and list known problems
- [x] Write project docs
- [x] Get answers to open questions (F2 is still open)
- [x] Commit the setup fixes and docs
- [x] Owner signs in to GitHub and starts Stage 2
- [ ] Owner allows GitHub tools and reviews Stage 2
- [ ] Owner signs in to Atlassian, Notion, and Slack
- [x] Commit Stages 0 to 2

## Stage 0: Safe starting point

**Goal:** make later changes repeatable and testable.

- [x] Confirm whether the database can be wiped (F4: no, keep everything)
- [x] Stop ignoring database migrations (committed)
- [x] Lock Python library versions
- [x] Add the first tests
- [ ] Run the GitHub checks once (`.github/workflows/ci.yml` is written but only on the owner's computer; pushing it needs a GitHub token with the `workflow` scope)
- [x] Fix the security problems marked "Stage 0" in `docs/KNOWN_ISSUES.md`
- [x] Use a production web server and separate dev/production settings (backend)
- [x] Put the website's API address in settings
- [x] Set up a login session that renews itself

**Done when:** a fresh copy installs with the documented commands and all checks pass.

## Stage 1: MCP gateway and website

**Goal:** people connect tools on the website and use them through one safe path.
**Needs:** Q3, Q4, Q6, Q8, Q10, F1, F3.

- [x] Add tables for servers, sign-ins, tools, and tool calls
- [x] Add MCP connection and sign-in
- [x] Add tool allow-list, policy check (OPA), and audit log
- [x] Block unsafe addresses and oversized results
- [x] Add website pages to add, sign in, test, disable, and remove a server
- [x] Add a catalogue of 31 developer connectors
- [ ] Owner signs in to Atlassian, Notion, and Slack (GitHub done)
- [x] Keep alert webhooks, add signature checks, and add the signed-webhook page
- [x] Remove old API-key integrations (Q8; signed webhooks kept)

**Done when:** two people in one organization use separate sign-ins, another organization sees neither, and blocked tools cannot run.

## Stage 2: AI brain

**Goal:** replace the fixed steps with LangGraph.
**Needs:** Q2, Q7, Q11.

- [x] Add LiteLLM with time and cost limits
- [x] Add Triage, Investigate, Plan, Risk check, and Answer
- [x] Save progress so approvals survive a restart
- [x] Run long work in the background and show live progress (the website asks every 1.5 s)
- [x] Allow only read-only calls during investigation
- [x] Add prompt-injection tests
- [x] Ask the person in the chat before using a read-only tool they have not allowed (D19)

**Done when:** an alert and a question both give a sourced answer, and neither can cause an unapproved change.

## Stage 3: Safe actions

**Goal:** approve, run, check, and undo real actions.
**Needs:** Q5, Q6, Q7, Q9, F2.

- [x] Add Approve, Edit, and Reject; recheck risk after edits
- [x] Stop the same action running twice
- [x] Build our own MCP server for allowed operations
- [x] Add restart, scale, rollback, Jira, and Slack actions
- [x] Add checks, up to 3 tries with waits, undo, and paging

**Done when:** tests cover success, failure, undo, undo failure, and two people approving at once.

## Stage 4: Better memory

**Goal:** find the right runbook and learn from verified fixes.
**Needs:** F4.

- [x] Use bge-m3 (1,024 numbers per text; today it is 768) and rebuild search data
- [x] Combine keyword and meaning search, then re-rank
- [x] Make runbooks searchable and keep old versions
- [x] Store success scores
- [x] Save verified fixes as draft runbooks for review

**Done when:** a fixed set of test questions scores better than today's search.

Benchmark command and tests are in place; the real bge-m3 run is pending (P13).

## Stage 5: More ways to ask

- [x] Slack app with signature checks
- [x] VS Code access
- [x] Links to sources in every answer

**Done when:** the same user permissions apply on web, Slack, and VS Code.

## Stage 6: Production

**Needs:** F3.

- [x] OpenTelemetry tracing; optional Langfuse
- [x] Backups and a tested restore
- [x] GitHub Actions build and deploy (written, not run on GitHub)
- [x] Load, security, and recovery tests (local)
- [x] Monitoring and an operations guide

**Done when:** deploy, rollback, and restore have each been tested.

Restore was tested locally. Deploy and rollback are written but not yet run on a real server (P14).

## Website redesign and RunWISE name (D20 to D23)

- [x] Rename every visible "AgentOPSYN" and "OPSYN" to RunWISE: website, AI prompts, Slack, VS Code, connector notes, OAuth app name, docs. Internal ids stay (D20)
- [x] Teal and slate theme with light, dark, and system modes; pixel coastline with a lighthouse; Geist and JetBrains Mono (D21)
- [x] Contrast check (`npm run check:contrast`) for every text pair in both themes, run in CI
- [x] Sidebar app shell with header theme switch and user menu; Overview home (D22)
- [x] Restyle Ask, Alerts, Connectors, Runbooks, Alert addresses, Login, Register
- [x] New pages: Approvals queue, Settings → API keys, Settings → Team and invites (D23)
- [ ] Owner reviews the new look in both themes

## Rules for every stage

- Security and permission tests come with the feature.
- Database changes have a safe upgrade and rollback plan.
- Secrets are hidden from logs.
- Docs match the code.
- The owner reviews a working demo before the next stage.

## End-to-end fix (branch `fix/end-to-end`, 2026-12-17)

Item details and test names are in `PROGRESS.md` (Item table).

- [x] Phases 0-2: security, chat, approvals, guard, drafts, rollout checks
- [x] Phase 3, including 3.8 (a run lists each server's tools once; each call still opens its own connection)
- [x] Phase 4: logout, teams, members and passwords, Slack, alerts and test alert, documents
- [x] Phase 5: get started, waiting reasons, formatted answers, next steps, live decisions, examples, layout in three browsers
- [x] Phase 6: health checks, one embedding service, pinned database image, Node 24 and bundled fonts, dead code
- [x] 6.5: `docker-compose.prod.yml` behind local HTTPS (`scripts/prod-check.sh`) and the CI `e2e` job from a clean clone both pass locally; seeing it pass on GitHub needs a push (owner)
- [x] Phase 7: 12 end-to-end scenarios pass on the real stack with stand-ins (`scripts/e2e.sh test`)
- [ ] Phase 7 manual run with real Groq, real bge-m3 and `benchmark_search` (needs the owner)

