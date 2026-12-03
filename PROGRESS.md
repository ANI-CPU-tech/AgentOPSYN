# Progress

**Last updated: 2026-12-03. Stages 0, 1, and 2 are built. Stage 3 is next.**

AgentOPSYN helps engineers find out why something broke and fix it safely.
MCP is a standard way for AI to use outside tools, such as GitHub.

## Where we are

| Stage | What it is | Status |
|---|---|---|
| 0 | Safe starting point | Built |
| 1 | Connect tools on the website | Built; some sign-ins not tested |
| 2 | AI brain | Built; waiting for owner review |
| 3 | Approve, run, check, and undo real changes | **Next; not started** |
| 4 | Better memory | Not started |
| 5 | Slack and VS Code | Not started |
| 6 | Production | Not started |

Full task list: [PLAN.md](PLAN.md).

## What works

- **Accounts:** register, log in, invite people. Login renews itself.
- **Connectors page:** add a tool server, sign in, test it, allow tools, turn it off, remove it. It lists 31 connectors.
- **One safe path:** every MCP tool call passes the allow-list, the OPA policy, and the audit log.
- **Questions:** the AI uses read-only tools and answers with sources. People see progress and can stop it.
- **Alerts:** a signed Datadog alert starts an AI investigation after an admin chooses an alert account.
- **Suggested changes:** the AI can suggest a change. A person can reject it.
- **Restarts:** saved progress lets a question continue after a worker stops.
- **Runbooks:** an answer can be saved as a runbook (a saved fix guide).

## What does not work yet

- AI-suggested changes cannot be approved, edited, or run. That is Stage 3.
- The old API-key integrations still exist. Remove them only after real MCP sign-ins work (D12).
- Saved runbooks do not appear in search (B8, Stage 4).
- Groq's free plan makes long questions wait (B21).

All known problems: [docs/KNOWN_ISSUES.md](docs/KNOWN_ISSUES.md).

## What was tested

| Check | Result on 2026-12-03 |
|---|---|
| Backend tests | 171 pass |
| Policy tests | 16 pass |
| Website type and lint checks | 0 problems |
| Breaking 20 safety checks on purpose | Tests notice all 20 |
| Real Groq with DeepWiki and Microsoft Learn | Sourced answers |
| Browser: ask, stop, reload, reject, alerts, phone width | Works |
| AI worker killed during a question | Finished, after the recovery step was started by hand |

**Not tested:**

- Chat reading a real GitHub account. GitHub sign-in works, but the owner has allowed none of its tools.
- Real Datadog, Atlassian, Notion, and Slack accounts
- Many people at once
- A full install on a different computer
- Automatic GitHub checks. Their file, `.github/workflows/ci.yml`, is not in Git yet because the owner's token cannot push it.

## Continue from here

1. Get access to the GitHub repository. Work on a new branch.
2. Follow **First setup** in [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md). Make your own `.env`, secrets, and Groq key. The owner's database and sign-ins are not in Git.
3. Register on http://localhost:3000/register. Open **Connectors** and add a server.
4. Run the checks in [AGENTS.md](AGENTS.md). All must pass before you change code.
5. Give your coding agent this message:

   ```text
   Read AGENTS.md, PROGRESS.md, PLAN.md, and docs/DECISIONS.md.
   Then read docs/ARCHITECTURE.md, docs/SECURITY.md, and docs/KNOWN_ISSUES.md.
   Continue with Stage 3. Do not assume anything: ask me about open decisions first.
   Build and test one part at a time, update the docs, and do not commit or push unless I ask.
   ```

## Before Stage 3

| Question | Who answers |
|---|---|
| F2: who or what receives "page on-call"? | Owner |
| Is Stage 2 accepted? Are B-1 to B-4 in `docs/DECISIONS.md` fine? | Owner |
| Should we add a way to allow many tools at once? | Owner |

## Where to start in the code for Stage 3

| File | Why |
|---|---|
| `backend/approvals/views.py` | Approve and edit of `mcp_tool` return 409 today |
| `backend/approvals/models.py` | `AgentAction`: the suggested change |
| `backend/gateway/service.py` | `call_tool`: the only allowed way to run a tool |
| `backend/policy/gateway.rego` | Who may run what |
| `backend/agent/graph.py` | Where a run waits for a person |
| `backend/agent/runner.py` | Starts and continues runs |
| `frontend/src/components/RunView.tsx` | Shows the suggested change and Reject |

Must stay true:

- Only tier 0 (read-only) tools run without approval (D11).
- An approved action uses the **approver's** account (D10).
- Check permission and risk again after an edit and right before running.
- The same action must never run twice.
- The AI never sets its own risk or permission.

## Keep this file true

When a stage is done, update this file and `PLAN.md`. Add new owner answers to `docs/DECISIONS.md`.
