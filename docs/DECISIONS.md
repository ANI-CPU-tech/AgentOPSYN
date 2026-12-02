# Decisions

**Open** means the owner has not answered. Recommendations are not decisions.

## Decided by the owner

| ID | Decision | Date |
|---|---|---|
| D1 | Replace shared API-key integrations with MCP | 2026-12-02 |
| D2 | Users can add and connect MCP servers on the website | 2026-12-02 |
| D3 | `assets/architecture.png` is the target design | 2026-12-02 |
| D4 | Work must be production quality; ask instead of assuming | 2026-12-02 |

"Users" in D2 does not yet say who may add a server. See Q3.

## Open questions

| ID | Question | Options | Recommended | Needed by |
|---|---|---|---|---|
| Q1 | How to deliver? | **A:** stages. **B:** all at once | A: mistakes are easier to find | Stage 0 |
| Q2 | Which AI model? | **A:** Groq now through LiteLLM, vLLM later. **B:** local only | A: the 4 GB graphics card fits only a very small model | Stage 2 |
| Q3 | Who adds MCP servers? | **A:** admins add; each person signs in. **B:** anyone adds | A: safer | Stage 1 |
| Q4 | Which servers? | **A:** diagram servers and custom HTTPS addresses. **B:** diagram servers only | A, with private addresses blocked | Stage 1 |
| Q5 | What do restart, scale, and rollback control? | **A:** Kubernetes. **B:** Docker. **C:** other | A, tested on local k3d | Stage 3 |
| Q6 | Whose account runs an approved action? | **A:** approver. **B:** person who asked | A: the approver takes responsibility | Stage 1 |
| Q7 | What runs without approval? | **A:** tier 0; admins may later allow tier 1. **B:** tiers 0 and 1 | A: safer start | Stage 2 |
| Q8 | What happens to API-key integrations? | **A:** remove after MCP works. **B:** keep both | A: one safe path is easier to protect | Stage 1 |
| Q9 | What builds our own MCP server? | **A:** official SDK `MCPServer`. **B:** separate `fastmcp` package | A: one less library, but the diagram says FastMCP | Stage 3 |
| Q10 | How does Grafana sign-in work? | **A:** per-user Grafana token. **B:** sign-in proxy. **C:** skip for now | C until Grafana access is confirmed | Stage 1 |
| Q11 | Which account investigates alerts? | **A:** admin-connected, read-only account. **B:** none | A: alerts have no signed-in person | Stage 2 |

### Facts needed from the owner

| ID | Fact | Needed by |
|---|---|---|
| F1 | Which GitHub, Jira, Notion, Slack, Datadog, and Grafana accounts can be used for tests? | Stage 1 |
| F2 | Who or what receives "page on-call"? | Stage 3 |
| F3 | Local only or online? If online, which host and domain? | Stage 1 |
| F4 | Can the AgentOPSYN database be wiped? | Stage 0 |

F3 matters early because some MCP sign-in methods need a public HTTPS address.

## Conflicts in the diagram

| Diagram says | Problem | Status |
|---|---|---|
| Groq **and** local model with data in-house | Groq receives the data | Q2 |
| "No shared API keys" | Alerts have no signed-in user | Q11 |
| "No shared API keys" | Grafana's own server does not start a standard MCP sign-in | Q10 |
| "Every action has a reverse" | A sent message cannot always be fully undone | Proposed: label it and always ask |
| "Cannot be edited" audit log | A database owner can still change data | Proposed: block app edits and detect changes |

## Adding a decision

Move the question to the decided table. Add the answer, date, and reason. Do not delete an old decision; mark what replaced it.
