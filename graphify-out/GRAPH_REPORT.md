# Graph Report - AgentOPSYN  (2026-12-03)

## Corpus Check
- 170 files · ~46,979 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 12 file(s) not represented in the graph (top: (none) 6, .rego 2, .example 1)

## Summary
- 1535 nodes · 3518 edges · 91 communities (62 shown, 29 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 218 edges (avg confidence: 0.93)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `def6dc34`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- decrypt_credential
- APIKey
- runner.py
- retriever.py
- db
- BaseAdapter
- .ask
- approvals/views.py
- AgentOPSYN
- os
- package.json
- UserManager
- django_apps
- compilerOptions
- api.ts
- .ready_tool
- Progress
- McpConnection
- gateway/views.py
- frontend/README.md
- postcss.config.mjs
- runbooks/views.py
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
- test_gateway.py
- oauth.py
- NeedsSignIn
- frontend
- net.py
- AccountTests
- client.py
- AuditEntry
- accounts/views.py
- decrypt_credential
- copilot-instructions.md
- FakeProvider
- IntegrationSerializer
- graph.py
- check_url
- service.py
- agent/tests.py
- UserSerializer
- McpTool
- RegisterSerializer
- db
- frontend
- Invite
- Team
- McpServerSerializer
- services
- web
- scheduler
- worker
- execute
- LlmTests
- healthcheck
- APIView
- opa
- agent/__init__.py
- HasCustomHeader
- WebhookTests
- frontend/AGENTS.md
- lock.sh
- catalog.py
- SignInTests
- AlertTests
- AgentTestCase
- GatewayView
- record
- AlertAccountView
- agent

## God Nodes (most connected - your core abstractions)
1. `said()` - 41 edges
2. `AgentRun` - 31 edges
3. `McpTool` - 28 edges
4. `SignInTests` - 28 edges
5. `errorText()` - 28 edges
6. `GatewayError` - 27 edges
7. `Organization` - 26 edges
8. `AccountTests` - 26 edges
9. `decrypt_credential()` - 25 edges
10. `GatewayView` - 24 edges

## Surprising Connections (you probably didn't know these)
- `Code map` --references--> `_read()`  [INFERRED]
  AGENTS.md → backend/agent/graph.py
- `Where to start in the code for Stage 3` --references--> `AgentAction`  [INFERRED]
  PROGRESS.md → backend/approvals/models.py
- `Data` --references--> `AuditEntry`  [INFERRED]
  docs/MCP.md → backend/gateway/models.py
- `Data` --references--> `McpConnection`  [INFERRED]
  docs/MCP.md → backend/gateway/models.py
- `Data` --references--> `OAuthState`  [INFERRED]
  docs/MCP.md → backend/gateway/models.py

## Import Cycles
- None detected.

## Communities (91 total, 29 thin omitted)

### Community 0 - "decrypt_credential"
Cohesion: 0.18
Nodes (7): execute_action(), _execute_create_jira_ticket(), _execute_flush_redis(), _execute_restart_service(), _execute_rollback(), _execute_scale_deployment(), _execute_slack_alert()

### Community 1 - "APIKey"
Cohesion: 0.17
Nodes (6): APIKey, APIKeySerializer, Meta, CreateAPIKeySerializer, APIKeyListCreateView, APIKeyAuthentication

### Community 2 - "runner.py"
Cohesion: 0.08
Nodes (20): IsAdminOrEngineer, AgentRun, Meta, cancel(), AgentRunSerializer, Meta, QueryLogSerializer, Meta (+12 more)

### Community 3 - "retriever.py"
Cohesion: 0.06
Nodes (19): chunk_text(), extract_text_from_event(), simple_token_count(), Embedding, Meta, cosine_similarity(), mmr_rerank(), shannon_entropy() (+11 more)

### Community 4 - "db"
Cohesion: 0.20
Nodes (10): container_name, environment, image, ports, restart, volumes, POSTGRES_DB, POSTGRES_PASSWORD (+2 more)

### Community 5 - "BaseAdapter"
Cohesion: 0.09
Nodes (6): BaseAdapter, DatadogAdapter, GitHubAdapter, JiraAdapter, NotionAdapter, SlackAdapter

### Community 6 - ".ask"
Cohesion: 0.12
Nodes (4): InjectionTests, PrivacyTests, QuestionTests, said()

### Community 7 - "approvals/views.py"
Cohesion: 0.10
Nodes (17): AgentAction, Meta, AuditLog, Meta, classify_risk(), AgentActionSerializer, Meta, AuditLogSerializer (+9 more)

### Community 8 - "AgentOPSYN"
Cohesion: 0.17
Nodes (12): AgentOPSYN, Connect tools (MCP), Contribution, GitHub Token, Jira API Token, Notes, Notion API Key, Old Integration Tokens Setup (+4 more)

### Community 10 - "package.json"
Cohesion: 0.08
Nodes (31): eslintConfig, dependencies, next@16.5.0, react@19.2.4, react-dom@19.2.4, devDependencies, eslint@^9, eslint-config-next@16.5.0 (+23 more)

### Community 12 - "django_apps"
Cohesion: 0.09
Nodes (7): AccountsConfig, AgentConfig, ApprovalsConfig, GatewayConfig, IntegrationsConfig, KnowledgeConfig, RunbooksConfig

### Community 13 - "compilerOptions"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 14 - "api.ts"
Cohesion: 0.06
Nodes (68): nextConfig, AlertsPage(), STATUS, ConnectorCallbackPage(), ConnectorsPage(), Tab, DashboardPage(), Team (+60 more)

### Community 16 - "Progress"
Cohesion: 0.22
Nodes (9): Before Stage 3, Continue from here, Keep this file true, Progress, What does not work yet, What was tested, What works, Where to start in the code for Stage 3 (+1 more)

### Community 17 - "McpConnection"
Cohesion: 0.17
Nodes (6): McpConnection, Meta, ConcurrencyTests, run_together(), task(), ConnectionView

### Community 18 - "gateway/views.py"
Cohesion: 0.18
Nodes (12): CallbackSerializer, McpToolSerializer, Meta, NewServerSerializer, OAuthAppSerializer, ServerUpdateSerializer, ToolReviewSerializer, review_tool() (+4 more)

### Community 19 - "frontend/README.md"
Cohesion: 0.50
Nodes (3): Deploy on Vercel, Getting Started, Learn More

### Community 28 - "runbooks/views.py"
Cohesion: 0.08
Nodes (7): Runbook, RunbookSerializer, Meta, RunbookDetailView, RunbookListView, RunbookSearchView, RunbookVersionsView

### Community 29 - "Plan"
Cohesion: 0.20
Nodes (10): Now, Plan, Rules for every stage, Stage 0: Safe starting point, Stage 1: MCP gateway and website, Stage 2: AI brain, Stage 3: Safe actions, Stage 4: Better memory (+2 more)

### Community 30 - "Architecture"
Cohesion: 0.22
Nodes (9): Architecture, Change map, Limits that must stay true, Target, Today, Zone 1: Connect, Zone 2: Know, Zone 3: Reason (+1 more)

### Community 31 - "MCP gateway"
Cohesion: 0.22
Nodes (8): Current MCP rules, Custom server rules, MCP gateway, Provider facts, Sign-in choice order, Sign-in rules, Sources, Tool-call path

### Community 32 - "AgentOPSYN: rules for AI agents"
Cohesion: 0.25
Nodes (8): AgentOPSYN: rules for AI agents, Checks before saying "done", Code map, Code search, Keep the docs true, Read first, Safety rules, Working rules

### Community 33 - "Security"
Cohesion: 0.20
Nodes (9): Data sent to the AI model, If a secret leaks, Login session, Main dangers, Prompt injection, Risk tiers (D11), Secrets, Security (+1 more)

### Community 34 - "README.md"
Cohesion: 0.29
Nodes (3): API, MCP gateway, Gemini CLI

### Community 35 - "Decisions"
Cohesion: 0.29
Nodes (6): Adding a decision, Conflicts in the diagram, Decided by the owner, Decisions, Open questions, Set by the builder, for owner review

### Community 36 - "Development"
Cohesion: 0.29
Nodes (6): Checks, Common problems, Daily commands, Development, First setup, Settings

### Community 37 - "Known issues"
Cohesion: 0.33
Nodes (5): Broken behavior, Fixed on 2026-12-02 and 2026-12-03, Known issues, Project gaps, Security and data

### Community 39 - "test_gateway.py"
Cohesion: 0.05
Nodes (18): Migration, Migration, User, Migration, Migration, Migration, Migration, Migration (+10 more)

### Community 40 - "oauth.py"
Cohesion: 0.12
Nodes (17): NeedsClientDetails, client_metadata(), client_metadata_url(), finish(), _hash(), is_local(), _NoSignInDetails, pick_auth_method() (+9 more)

### Community 42 - "frontend"
Cohesion: 0.08
Nodes (26): runs-on, steps, timeout-minutes, run, defaults, runs-on, steps, timeout-minutes (+18 more)

### Community 43 - "net.py"
Cohesion: 0.09
Nodes (8): _GuardedBackend, GuardedTransport, _is_dev_host(), is_public_ip(), _LimitedStream, make_client(), UnsafeAddress, _post_form()

### Community 45 - "client.py"
Cohesion: 0.17
Nodes (11): call_tool(), work(), _leaf_errors(), _limit_result(), _list_all(), _session(), _tool_info(), ToolInfo (+3 more)

### Community 46 - "AuditEntry"
Cohesion: 0.14
Nodes (9): _hash(), verify_chain(), AuditEntry, Meta, AuditEntrySerializer, Meta, AuditTests, AuditVerifyView (+1 more)

### Community 47 - "accounts/views.py"
Cohesion: 0.18
Nodes (6): _clear_refresh_cookie(), LoginView, LogoutView, RefreshView, _session_response(), _set_refresh_cookie()

### Community 48 - "decrypt_credential"
Cohesion: 0.12
Nodes (17): Organization, decrypt_credential(), get_fernet(), Event, Meta, Integration, Meta, WebhookEndpoint (+9 more)

### Community 53 - "IntegrationSerializer"
Cohesion: 0.07
Nodes (17): verify_github(), verify_jira(), verify_notion(), verify_slack(), IntegrationSerializer, Meta, WebhookEndpointSerializer, Meta (+9 more)

### Community 54 - "graph.py"
Cohesion: 0.07
Nodes (38): _after_investigate(), answer(), approval(), _arguments(), _ask(), on_wait(), build(), clean_citations() (+30 more)

### Community 55 - "check_url"
Cohesion: 0.18
Nodes (10): ServerUnavailable, check_url(), discover(), _discover(), Discovery, _get_model(), _resource_matches(), SignInFailed (+2 more)

### Community 56 - "service.py"
Cohesion: 0.10
Nodes (16): list_tools(), GatewayError, NeedsApproval, NotAllowed, PolicyUnavailable, mark_needs_sign_in(), decide(), call_tool() (+8 more)

### Community 57 - "agent/tests.py"
Cohesion: 0.08
Nodes (21): check_org_limits(), _check_run_limits(), complete(), _error_code(), is_configured(), _litellm(), _retry_wait(), _save_usage() (+13 more)

### Community 58 - "UserSerializer"
Cohesion: 0.25
Nodes (6): UpdateProfileSerializer, Meta, UserSerializer, Meta, AssignUserTeamView, MeView

### Community 59 - "McpTool"
Cohesion: 0.18
Nodes (8): SmallTextTests, McpOAuthClient, Meta, McpServer, Meta, McpTool, Meta, Data

### Community 60 - "RegisterSerializer"
Cohesion: 0.24
Nodes (3): hash_token(), RegisterSerializer, RegisterView

### Community 61 - "db"
Cohesion: 0.19
Nodes (16): depends_on, condition, db, opa, redis, condition, condition, depends_on (+8 more)

### Community 62 - "frontend"
Cohesion: 0.20
Nodes (10): NEXT_PUBLIC_API_URL, build, container_name, depends_on, environment, ports, stdin_open, tty (+2 more)

### Community 63 - "Invite"
Cohesion: 0.31
Nodes (4): Invite, InviteSerializer, Meta, InviteListCreateView

### Community 64 - "Team"
Cohesion: 0.31
Nodes (5): Team, Meta, TeamSerializer, Meta, TeamListCreateView

### Community 66 - "services"
Cohesion: 0.22
Nodes (8): container_name, image, ports, services, redis, volumes, model_cache, postgres_data

### Community 67 - "web"
Cohesion: 0.25
Nodes (8): web, build, command, container_name, env_file, extra_hosts, ports, volumes

### Community 68 - "scheduler"
Cohesion: 0.29
Nodes (7): build, command, container_name, env_file, extra_hosts, volumes, scheduler

### Community 69 - "worker"
Cohesion: 0.29
Nodes (7): worker, build, command, container_name, env_file, extra_hosts, volumes

### Community 70 - "execute"
Cohesion: 0.14
Nodes (6): _checkpointer(), execute(), _lock(), restart_stuck(), RestartTests, stop_then_read()

### Community 72 - "healthcheck"
Cohesion: 0.53
Nodes (6): healthcheck, interval, retries, test, timeout, healthcheck

### Community 73 - "APIView"
Cohesion: 0.29
Nodes (3): IsAdmin, APIKeyRevokeView, InviteDetailView

### Community 74 - "opa"
Cohesion: 0.40
Nodes (5): command, container_name, image, volumes, opa

### Community 78 - "WebhookTests"
Cohesion: 0.06
Nodes (12): get_adapter(), AlertIntakeTests, IntegrationTests, sign(), SignatureTests, WebhookTests, _ingest(), SignedWebhookView (+4 more)

### Community 83 - "catalog.py"
Cohesion: 0.33
Nodes (3): as_list(), Connector, CatalogView

### Community 86 - "AlertTests"
Cohesion: 0.32
Nodes (3): is_alert(), start(), AlertTests

### Community 87 - "AgentTestCase"
Cohesion: 0.21
Nodes (3): AgentTestCase, ApprovalTests, fake_opa()

### Community 89 - "GatewayView"
Cohesion: 0.15
Nodes (5): ClientMetadataView, GatewayView, SyncToolsView, TestView, ToolCallView

### Community 90 - "record"
Cohesion: 0.16
Nodes (6): record(), redact(), disconnect(), log(), OAuthAppView, ServerDetailView

### Community 97 - "agent"
Cohesion: 0.29
Nodes (7): build, command, container_name, env_file, extra_hosts, volumes, agent

## Knowledge Gaps
- **29 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Organization` connect `decrypt_credential` to `retriever.py`, `approvals/views.py`, `test_gateway.py`, `AccountTests`, `runbooks/views.py`, `McpConnection`, `agent/tests.py`, `RegisterSerializer`?**
  _High betweenness centrality (0.042) - this node is a cross-community bridge._
- **Are the 21 inferred relationships involving `AgentRun` (e.g. with `start()` and `_after_investigate()`) actually correct?**
  _`AgentRun` has 21 INFERRED edges - model-reasoned connections that need verification._
- **Should `runner.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08456659619450317 - nodes in this community are weakly interconnected._
- **Why does `AgentRun` connect `runner.py` to `execute`, `test_gateway.py`, `LlmTests`, `WebhookTests`, `decrypt_credential`, `graph.py`, `AlertTests`, `AgentTestCase`, `agent/tests.py`?**
  _High betweenness centrality (0.025) - this node is a cross-community bridge._
- **Are the 16 inferred relationships involving `McpTool` (e.g. with `_read()` and `risk_check()`) actually correct?**
  _`McpTool` has 16 INFERRED edges - model-reasoned connections that need verification._
- **Should `retriever.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06140350877192982 - nodes in this community are weakly interconnected._
- **Why does `User` connect `test_gateway.py` to `approvals/views.py`, `AccountTests`, `accounts/views.py`, `decrypt_credential`, `McpConnection`, `agent/tests.py`, `UserSerializer`, `RegisterSerializer`?**
  _High betweenness centrality (0.023) - this node is a cross-community bridge._