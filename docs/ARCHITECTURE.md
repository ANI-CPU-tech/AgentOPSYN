# Architecture

## Today

```text
Website -> Django -> Postgres
             |-> Redis -> Celery workers (normal, and "agent" for AI runs)
             |              `-> LangGraph steps -> LiteLLM -> Groq
             |-> MCP gateway -> OPA policy -> connected MCP servers
             `-> GitHub / Jira / Notion / Slack (old API keys, until D12)
```

**Question:** website → queue → Triage → Investigate → (Plan → Risk check) → Answer → (wait for a person).

- Plan runs only for an alert or when the person asks for a change.
- Investigate calls read-only tools with the asker's own sign-in. Alerts use the admin account chosen on the Connectors page.
- Progress is saved after each step in Postgres. A restarted worker continues. Saved progress is deleted at the end.
- One worker per run (a Postgres lock). The scheduler re-queues a run that has been silent for 3 minutes; 3 attempts at most.
- Code builds the source list and removes citations of sources that do not exist.
- A suggested change is saved for a person. It cannot run before Stage 3.

| File in `backend/agent/` | Job |
|---|---|
| `graph.py` | The steps |
| `tools.py` | Which tools the AI may see; keeps text small |
| `llm.py` | The only AI model calls; limits and usage |
| `runner.py` | Start, run, resume, stop |
| `alerts.py` | Signed alert to AI run |

**Event:** webhook → duplicate check → (signed Datadog alert: AI run) → database → Celery → text chunks → embeddings.

**Action:** pending → person approves → direct API call → audit record.

| Part | Today |
|---|---|
| Backend | Django 6.1.4 and Django REST Framework |
| Website | Next.js 16.5.0 and React 19.2.4 |
| Database | Postgres with pgvector 0.5.1 extension |
| Background work | Celery, Redis, and a scheduler |
| AI model | Groq `openai/gpt-oss-20b` |
| Search model | `all-mpnet-base-v2`, 768 numbers per text |

Versions were seen on 2026-12-03 and are locked.

## Target

![Target architecture](../assets/architecture.png)

### Zone 1: Connect

- People ask in Slack, on the web, or in VS Code.
- Alerts are checked, de-duplicated, and placed in Redis.
- Every tool call uses the MCP gateway.
- The gateway handles routing, personal sign-in, allowed tools, policy, and audit.

### Zone 2: Know

- bge-m3 creates embeddings (numbers that represent meaning).
- pgvector stores runbooks, incidents, and success scores.
- Search uses keywords and meaning, then re-ranks.
- Verified fixes become runbooks.

### Zone 3: Reason

LangGraph runs these steps:

```text
Triage -> Investigate -> Plan -> Risk check
                                  |-> no action: Answer with sources
                                  |-> safe: Action executor
                                  `-> risky: Human approval -> Action executor
```

- **Triage:** alert or question, service, and urgency
- **Investigate:** live, read-only tool calls
- **Plan:** runbook plus proposed tool calls
- **Risk check:** rates every step

### Zone 4: Act

- A person can approve, edit, or reject.
- The executor uses the MCP gateway.
- Verify checks the result, then undoes or retries if needed.
- Verified fixes go back to Zone 2.

## Change map

| Today | Target | Stage |
|---|---|---|
| `integrations/views.py`, `handshakes.py`, `tasks.py` | MCP gateway and sign-in | 1 |
| `IntegrationManager.tsx` | MCP server pages | 1 |
| Webhooks and adapters | Verified event intake | 1 |
| `approvals/safety.py` | OPA policy | 1 and 3 |
| `approvals/executor.py` | Gateway executor, verify, undo | 3 |
| `knowledge/retriever.py` | Hybrid search | 4 |
| `runbooks/tasks.py` | Self-improving memory | 4 |

## Limits that must stay true

1. Data never crosses organizations.
2. The AI suggests; code and policy decide.
3. Investigation cannot change anything.
4. No tool call skips the gateway.
5. An approval covers the exact tool and inputs shown.
