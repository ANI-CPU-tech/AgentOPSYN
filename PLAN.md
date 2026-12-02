# Plan

**Status: draft. No MCP code has been written.** The owner must approve the stage order (Q1 in `docs/DECISIONS.md`).

Target: [architecture diagram](assets/architecture.png). Design: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Now

- [x] Run the current app in Docker
- [x] Read the code and list known problems
- [x] Write project docs
- [ ] Get answers to open questions
- [ ] Commit the setup fixes and docs when the owner asks

## Stage 0: Safe starting point

**Goal:** make later changes repeatable and testable.

- [ ] Confirm whether the database can be wiped (F4)
- [ ] Commit database migrations; stop ignoring them
- [ ] Lock Python library versions
- [ ] Add the first tests and automatic GitHub checks
- [ ] Fix the security problems marked "Stage 0" in `docs/KNOWN_ISSUES.md`
- [ ] Use a production web server and separate dev/production settings
- [ ] Put the website's API address in settings
- [ ] Set up a login session that renews itself

**Done when:** a fresh copy installs with the documented commands and all checks pass.

## Stage 1: MCP gateway and website

**Goal:** people connect tools on the website and use them through one safe path.
**Needs:** Q3, Q4, Q6, Q8, Q10, F1, F3.

- [ ] Add tables for servers, sign-ins, tools, and tool calls
- [ ] Add MCP connection and sign-in
- [ ] Add tool allow-list, policy check (OPA), and audit log
- [ ] Block unsafe addresses and oversized results
- [ ] Add website pages to add, sign in, test, disable, and remove a server
- [ ] Connect the chosen providers
- [ ] Keep alert webhooks and add signature checks
- [ ] Apply the Q8 answer to old integrations

**Done when:** two people in one organization use separate sign-ins, another organization sees neither, and blocked tools cannot run.

## Stage 2: AI brain

**Goal:** replace the fixed steps with LangGraph.
**Needs:** Q2, Q7, Q11.

- [ ] Add LiteLLM with time and cost limits
- [ ] Add Triage, Investigate, Plan, Risk check, and Answer
- [ ] Save progress so approvals survive a restart
- [ ] Run long work in the background and stream progress
- [ ] Allow only read-only calls during investigation
- [ ] Add prompt-injection tests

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
