# Decisions

**Open** means the owner has not answered. Recommendations are not decisions.

## Decided by the owner

| ID | Decision | Date |
|---|---|---|
| D1 | Replace shared API-key integrations with MCP | 2026-12-02 |
| D2 | Users can add and connect MCP servers on the website | 2026-12-02 |
| D3 | `assets/architecture.png` is the target design | 2026-12-02 |
| D4 | Work must be production quality; ask instead of assuming | 2026-12-02 |
| D5 | Q1: deliver in tested stages | 2026-12-02 |
| D6 | Q2: Groq now through LiteLLM; vLLM later | 2026-12-02 |
| D7 | Q3: admins add MCP servers; each person signs in with their own account | 2026-12-02 |
| D8 | Q4: diagram servers and custom HTTPS addresses; private addresses blocked | 2026-12-02 |
| D9 | Q5: restart, scale, and rollback control Kubernetes; test on local k3d | 2026-12-02 |
| D10 | Q6: an approved action runs with the approver's account | 2026-12-02 |
| D11 | Q7: only tier 0 runs without approval; admins may later allow tier 1 | 2026-12-02 |
| D12 | Q8: remove API-key integrations **once MCP works**; keep signed alert webhooks | 2026-12-02 |
| D13 | Q9: build our own MCP server with the official SDK | 2026-12-02 |
| D14 | Q10: skip Grafana until access is confirmed | 2026-12-02 |
| D15 | Q11: an admin-connected, read-only account investigates alerts | 2026-12-02 |
| D16 | F1: use GitHub, Atlassian (Jira), Notion, and Slack. Add a Connectors tab with many more developer tools | 2026-12-02 |
| D17 | F3: local now, online later; public addresses are settings | 2026-12-02 |
| D18 | F4: keep all data; add migrations on top | 2026-12-02 |

## Set by the builder, for owner review

These were needed for Stage 2. They are safe defaults, not owner decisions.

| ID | Choice | Why |
|---|---|---|
| B-1 | People see only their own chat history | Answers can now hold data from one person's private accounts (see S13) |
| B-2 | Only signed Datadog alerts start the AI | Other events are too many and are not always problems |
| B-3 | Per question: 240 s, 8 tool calls, 40,000 tokens, $0.05. Per organization and day: 200,000 tokens, $1 | Limits were required but no numbers were given; all are settings |
| B-4 | The answer is shown before the approval wait | The person needs the facts to decide |

D7 explains "users" in D2: anyone may connect, but only admins add.

## Open questions

| ID | Question | Needed by |
|---|---|---|
| F2 | Who or what receives "page on-call"? | Stage 3 |
| S13 | Should every member read the whole company's chat history? Until answered: no (B-1) | Before production |
| B18 | Should only admins be able to join a workspace? | Before production |
| Q12 | Grafana Cloud does offer standard MCP sign-in at `https://mcp.grafana.com/mcp`. Our earlier note said Grafana did not. Add it? (Changes D14) | Any time |

## Conflicts in the diagram

| Diagram says | Problem | Status |
|---|---|---|
| Groq **and** local model with data in-house | Groq receives the data | D6 |
| "No shared API keys" | Alerts have no signed-in user | D15 |
| "No shared API keys" | Self-hosted Grafana does not start a standard MCP sign-in; Grafana Cloud does | D14, Q12 |
| "Every action has a reverse" | A sent message cannot always be fully undone | Proposed: label it and always ask |
| "Cannot be edited" audit log | A database owner can still change data | Built: the database refuses edits, and linked hashes detect changes |

## Adding a decision

Move the question to the decided table. Add the answer, date, and reason. Do not delete an old decision; mark what replaced it.
