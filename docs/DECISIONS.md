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
| D19 | Tool approval in the chat: when the AI needs a tool that is not allowed, the chat asks. Any signed-in person may approve for themselves. "Allow once" covers that one call; "Always allow" is saved **for that person only** and makes a read-only tool risk 0 for them. Tools that change things can be approved in the chat too, but every run still shows the exact inputs and needs a click. Admins keep company-wide control on Connectors. Built 2026-12-09: a tool counts as read-only when its server marks it `readOnlyHint` and not `destructiveHint`; an admin turning a reviewed tool off blocks it for everyone; a tool that changed since it was approved asks again; alerts use only admin-allowed tools, because nobody is there to answer. | 2026-12-09 |
| D20 | The product is now called **RunWISE** (written exactly so). Every name people can see changes, short forms like "OPSYN" included: the website, the AI's name for itself, Slack and VS Code text, connector notes, the OAuth app name, and docs. Internal identifiers stay so nothing breaks and no data or sessions are lost: database and container names, the refresh cookie, the OPA package, the `X-AgentOPSYN-Token` webhook header, the `/opsyn` Slack command (`/agentopsyn` still works too), and the VS Code extension and setting ids | 2026-12-13 |
| D21 | New website look, inspired by LatchVerify but its own: teal and slate colors; a light theme, a dark theme, and "system", switched from the header; an original pixel-art coastline with a lighthouse behind the content; Geist for text and JetBrains Mono for headings and code | 2026-12-13 |
| D22 | One app shell with a sidebar (Overview, Ask, Approvals, Alerts, Connectors, Runbooks, Settings) and an Overview home page that uses only existing endpoints | 2026-12-13 |
| D23 | Add screens for features the backend already had: an Approvals queue, personal API keys, invite management, and an admin-only Team settings page | 2026-12-13 |
| D24 | Name (confirms D20): the product is **RunWISE**, written exactly so. Internal ids stay (database and container names, cookie, `/opsyn`, `X-AgentOPSYN-Token`, VS Code ids). The GitHub repository keeps its name | 2026-12-17 |
| D25 | The builder may commit locally on a new branch, at least once per phase. No push | 2026-12-17 |
| D26 | B31: the default AI model is `groq/openai/gpt-oss-120b`. It stays a setting (`AI_MODEL`) and is in `.env.example` | 2026-12-17 |
| D27 | B-3: keep the per-question cost limit. The daily company limit is easy to change (a setting), and the website shows usage | 2026-12-17 |
| D28 | B18: any member may pick their own team from a list. Only admins create teams. Admins can also set anyone's team. Replaces B-12 for B18 | 2026-12-17 |
| D29 | S13: people see only their own chat history (confirms B-1) | 2026-12-17 |
| D30 | S15: logout ends the login token at once | 2026-12-17 |
| D31 | S18: copied or suspicious text is shown to the approver with a warning and its source, instead of dropping the whole suggestion. Control characters and text that looks like instructions to the AI are still blocked | 2026-12-17 |
| D32 | B30: Undo is allowed when the tool ran, even if the check failed | 2026-12-17 |
| D33 | F2: paging goes to one webhook from settings (`PAGING_WEBHOOK_URL`). If none is set, the screen says that nobody was paged | 2026-12-17 |
| D34 | Q12: do not add Grafana now (D14 stays) | 2026-12-17 |
| D35 | S19, S20: remove the old API-key code that nothing calls. Do not delete stored rows or tokens; list them and wait for the owner | 2026-12-17 |
| D36 | B-1 to B-12 are approved, except where D26 to D35 differ | 2026-12-17 |
| D37 | Slack MCP sign-in asks only to search and read public channels, read users, and send messages (`chat:write`). Every message still needs a person's approval (D7, D11, D19) | 2026-12-29 |

## Set by the builder, approved by the owner on 2026-12-17 (D36)

These were needed for later stages. D26 to D35 change B-3, B-5, and B-12.

| ID | Choice | Why |
|---|---|---|
| B-1 | People see only their own chat history | Answers can now hold data from one person's private accounts (see S13) |
| B-2 | Only signed Datadog alerts start the AI | Other events are too many and are not always problems |
| B-3 | Per question: 240 s, 8 tool calls, 40,000 tokens, $0.05. Per organization and day: 200,000 tokens, $1 | Limits were required but no numbers were given; all are settings |
| B-4 | The answer is shown before the approval wait | The person needs the facts to decide |
| B-5 | Until F2 is answered, paging goes to a configured webhook (`PAGING_WEBHOOK_URL` or `PAGING_SLACK_WEBHOOK_URL`); with neither, it logs and shows the failure | A safe destination was needed to finish Stage 3 without inventing an owner decision |
| B-6 | AI-written runbooks and verified-fix runbooks start as drafts; an admin publishes them | Wrong or one-off advice must not become searchable knowledge automatically |
| B-7 | Only admins link Slack member IDs to people; a person's own role is used | Same permission rule as the website (D7) |
| B-8 | Anyone may create a personal API key; admins can see company keys, others only their own | VS Code needs access without sharing a key; the person's role still applies |
| B-9 | OpenTelemetry is off by default and carries no prompt, token, or tool result | Tracing must not create a new data leak |
| B-10 | Compose requires `DB_PASSWORD`; there is no sample password | S17; a checked-in sample is a production hazard |
| B-11 | The outside audit anchor is written after the database commit and must be backed up with it | Avoid orphan lines when a transaction rolls back |
| B-12 | S13 and B18 keep today's behavior until the owner answers | Do not infer a company-wide history or open joining rule |

D7 explains "users" in D2: anyone may connect, but only admins add.

## Open questions

None. F2, S13, B18, Q12, and the B-1 to B-12 review were answered on 2026-12-17 (D26 to D36).

## Conflicts in the diagram

| Diagram says | Problem | Status |
|---|---|---|
| Groq **and** local model with data in-house | Groq receives the data | D6 |
| "No shared API keys" | Alerts have no signed-in user | D15 |
| "No shared API keys" | Self-hosted Grafana does not start a standard MCP sign-in; Grafana Cloud does | D14, Q12 |
| "Every action has a reverse" | A sent message cannot always be fully undone | Proposed: label it and always ask |
| "Cannot be edited" audit log | A database owner can still change data | Built: the database refuses edits, linked hashes detect changes, and an outside anchor detects a full rewrite when configured |

## Adding a decision

Move the question to the decided table. Add the answer, date, and reason. Do not delete an old decision; mark what replaced it.
