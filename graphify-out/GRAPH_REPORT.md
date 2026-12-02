# Graph Report - AgentOPSYN  (2026-12-02)

## Corpus Check
- 112 files · ~22,221 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 8 file(s) not represented in the graph (top: (none) 5, .example 1, .ico 1)

## Summary
- 637 nodes · 1111 edges · 39 communities (25 shown, 14 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 106 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `d08b432f`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- integrations/views.py
- accounts/views.py
- agent/views.py
- retriever.py
- frontend
- BaseAdapter
- runbooks/views.py
- approvals/views.py
- AgentOPSYN
- os
- package.json
- UserManager
- django_apps
- compilerOptions
- next
- dashboard/page.tsx
- dependencies
- scripts
- frontend/README.md
- postcss.config.mjs
- Plan
- Architecture
- MCP gateway
- AgentOPSYN: rules for AI agents
- Security
- README.md
- Decisions
- Development
- Known issues
- CLAUDE.md

## God Nodes (most connected - your core abstractions)
1. `Organization` - 22 edges
2. `Event` - 17 edges
3. `Integration` - 16 edges
4. `User` - 16 edges
5. `compilerOptions` - 16 edges
6. `BaseAdapter` - 15 edges
7. `AgentAction` - 14 edges
8. `UserSerializer` - 13 edges
9. `QueryLog` - 13 edges
10. `Embedding` - 13 edges

## Surprising Connections (you probably didn't know these)
- `Event` --uses--> `Organization`  [INFERRED]
  backend/integrations/models.py → backend/accounts/models.py
- `chunk_and_embed()` --uses--> `Event`  [INFERRED]
  backend/knowledge/tasks.py → backend/integrations/models.py
- `ManualIngestView` --uses--> `Event`  [INFERRED]
  backend/knowledge/views.py → backend/integrations/models.py
- `Integration` --uses--> `Organization`  [INFERRED]
  backend/integrations/models.py → backend/accounts/models.py
- `IntegrationDetailView` --uses--> `IsAdmin`  [INFERRED]
  backend/integrations/views.py → backend/accounts/permissions.py

## Import Cycles
- None detected.

## Communities (39 total, 14 thin omitted)

### Community 0 - "integrations/views.py"
Cohesion: 0.05
Nodes (33): execute_action(), _execute_create_jira_ticket(), _execute_flush_redis(), _execute_restart_service(), _execute_rollback(), _execute_scale_deployment(), _execute_slack_alert(), get_adapter() (+25 more)

### Community 1 - "accounts/views.py"
Cohesion: 0.05
Nodes (24): APIKey, Team, Meta, User, IsAdmin, APIKeySerializer, Meta, CreateAPIKeySerializer (+16 more)

### Community 2 - "agent/views.py"
Cohesion: 0.09
Nodes (20): QueryLog, chat(), is_ollama_running(), build_context_string(), _create_pending_action(), extract_json(), run_agent_pipeline(), run_executor() (+12 more)

### Community 3 - "retriever.py"
Cohesion: 0.09
Nodes (18): chunk_text(), extract_text_from_event(), simple_token_count(), Embedding, Meta, cosine_similarity(), encode_query(), mmr_rerank() (+10 more)

### Community 4 - "frontend"
Cohesion: 0.05
Nodes (41): container_name, environment, image, ports, restart, volumes, POSTGRES_DB, POSTGRES_PASSWORD (+33 more)

### Community 5 - "BaseAdapter"
Cohesion: 0.09
Nodes (6): BaseAdapter, DatadogAdapter, GitHubAdapter, JiraAdapter, NotionAdapter, SlackAdapter

### Community 6 - "runbooks/views.py"
Cohesion: 0.14
Nodes (8): Organization, Runbook, RunbookSerializer, Meta, RunbookDetailView, RunbookListView, RunbookSearchView, RunbookVersionsView

### Community 7 - "approvals/views.py"
Cohesion: 0.12
Nodes (15): IsAdminOrEngineer, AgentAction, AuditLog, Meta, AgentActionSerializer, Meta, AuditLogSerializer, Meta (+7 more)

### Community 8 - "AgentOPSYN"
Cohesion: 0.18
Nodes (11): AgentOPSYN, Contribution, GitHub Token, Integration Tokens Setup, Jira API Token, Notes, Notion API Key, Project docs (+3 more)

### Community 10 - "package.json"
Cohesion: 0.12
Nodes (21): eslintConfig, devDependencies, eslint@^9, eslint-config-next@16.2.4, tailwindcss@^4, @tailwindcss/postcss@^4, @types/node@^20, @types/react@^19 (+13 more)

### Community 12 - "django_apps"
Cohesion: 0.11
Nodes (6): AccountsConfig, AgentConfig, ApprovalsConfig, IntegrationsConfig, KnowledgeConfig, RunbooksConfig

### Community 13 - "compilerOptions"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 14 - "next"
Cohesion: 0.13
Nodes (5): nextConfig, geistMono, geistSans, metadata, next

### Community 15 - "dashboard/page.tsx"
Cohesion: 0.29
Nodes (9): DashboardPage(), Team, UserProfile, AgentChat(), Message, Integration, IntegrationsManager(), fetchWithAuth() (+1 more)

### Community 16 - "dependencies"
Cohesion: 0.20
Nodes (8): dependencies, axios@^1.15.2, next@16.2.4, react@19.2.4, react-dom@19.2.4, Runbook, axios, react-dom

### Community 18 - "scripts"
Cohesion: 0.40
Nodes (5): scripts, build, dev, lint, start

### Community 19 - "frontend/README.md"
Cohesion: 0.50
Nodes (3): Deploy on Vercel, Getting Started, Learn More

### Community 29 - "Plan"
Cohesion: 0.20
Nodes (10): Now, Plan, Rules for every stage, Stage 0: Safe starting point, Stage 1: MCP gateway and website, Stage 2: AI brain, Stage 3: Safe actions, Stage 4: Better memory (+2 more)

### Community 30 - "Architecture"
Cohesion: 0.22
Nodes (9): Architecture, Change map, Limits that must stay true, Target, Today, Zone 1: Connect, Zone 2: Know, Zone 3: Reason (+1 more)

### Community 31 - "MCP gateway"
Cohesion: 0.22
Nodes (9): Current MCP rules, Custom server rules (if Q4 = A), MCP gateway, Proposed data, Provider facts, Sign-in choice order, Sign-in rules, Sources (+1 more)

### Community 32 - "AgentOPSYN: rules for AI agents"
Cohesion: 0.25
Nodes (8): AgentOPSYN: rules for AI agents, Checks before saying "done", Code map, Code search, Keep the docs true, Read first, Safety rules, Working rules

### Community 33 - "Security"
Cohesion: 0.25
Nodes (7): If a secret leaks, Main dangers, Prompt injection, Proposed risk tiers (Q7), Secrets, Security, What to protect

### Community 35 - "Decisions"
Cohesion: 0.29
Nodes (6): Adding a decision, Conflicts in the diagram, Decided by the owner, Decisions, Facts needed from the owner, Open questions

### Community 36 - "Development"
Cohesion: 0.29
Nodes (6): Checks, Common problems, Daily commands, Development, First setup, Settings

### Community 37 - "Known issues"
Cohesion: 0.40
Nodes (4): Broken behavior, Known issues, Project gaps, Security and data

## Knowledge Gaps
- **14 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Organization` connect `runbooks/views.py` to `integrations/views.py`, `accounts/views.py`, `agent/views.py`, `retriever.py`, `approvals/views.py`?**
  _High betweenness centrality (0.057) - this node is a cross-community bridge._
- **Are the 11 inferred relationships involving `Organization` (e.g. with `RegisterSerializer` and `QueryLog`) actually correct?**
  _`Organization` has 11 INFERRED edges - model-reasoned connections that need verification._
- **Should `integrations/views.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05359831376091539 - nodes in this community are weakly interconnected._
- **Why does `IsAdmin` connect `accounts/views.py` to `integrations/views.py`, `runbooks/views.py`, `approvals/views.py`?**
  _High betweenness centrality (0.024) - this node is a cross-community bridge._
- **Are the 10 inferred relationships involving `Event` (e.g. with `Organization` and `EventSerializer`) actually correct?**
  _`Event` has 10 INFERRED edges - model-reasoned connections that need verification._
- **Should `accounts/views.py` be split into smaller, more focused modules?**
  _Cohesion score 0.051643192488262914 - nodes in this community are weakly interconnected._
- **Why does `NotionAdapter` connect `BaseAdapter` to `integrations/views.py`?**
  _High betweenness centrality (0.020) - this node is a cross-community bridge._