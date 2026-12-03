# Plan

**Status: Stages 0, 1, and 2 are built and tested locally. Stage 2 waits for owner review.**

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
- [ ] Owner signs in to GitHub (done), Atlassian, Notion, and Slack
- [x] Keep alert webhooks and add signature checks (no website page for signed addresses yet)
- [ ] Remove old API-key integrations (Q8; after real sign-ins work)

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

**Done when:** an alert and a question both give a sourced answer, and neither can cause an unapproved change.

## Stage 3: Safe actions

**Goal:** approve, run, check, and undo real actions.
**Needs:** Q5, Q6, Q7, Q9, F2.

- [ ] Add Approve, Edit, and Reject; recheck risk after edits
- [ ] Stop the same action running twice
- [ ] Build our own MCP server for allowed operations
- [ ] Add restart, scale, rollback, Jira, and Slack actions
- [ ] Add checks, up to 3 tries with waits, undo, and paging

**Done when:** tests cover success, failure, undo, undo failure, and two people approving at once.

## Stage 4: Better memory

**Goal:** find the right runbook and learn from verified fixes.
**Needs:** F4.

- [ ] Use bge-m3 (1,024 numbers per text; today it is 768) and rebuild search data
- [ ] Combine keyword and meaning search, then re-rank
- [ ] Make runbooks searchable and keep old versions
- [ ] Store success scores
- [ ] Save verified fixes as draft runbooks for review

**Done when:** a fixed set of test questions scores better than today's search.

## Stage 5: More ways to ask

- [ ] Slack app with signature checks
- [ ] VS Code access
- [ ] Links to sources in every answer

**Done when:** the same user permissions apply on web, Slack, and VS Code.

## Stage 6: Production

**Needs:** F3.

- [ ] OpenTelemetry tracing; optional Langfuse
- [ ] Backups and a tested restore
- [ ] GitHub Actions build and deploy
- [ ] Load, security, and recovery tests
- [ ] Monitoring and an operations guide

**Done when:** deploy, rollback, and restore have each been tested.

## Rules for every stage

- Security and permission tests come with the feature.
- Database changes have a safe upgrade and rollback plan.
- Secrets are hidden from logs.
- Docs match the code.
- The owner reviews a working demo before the next stage.
