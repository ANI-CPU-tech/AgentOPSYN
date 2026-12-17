# Graph Report - AgentOPSYN  (2026-12-17)

## Corpus Check
- 234 files · ~99,261 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 12 file(s) not represented in the graph (top: (none) 6, .rego 2, .example 1)

## Summary
- 2756 nodes · 6740 edges · 155 communities (107 shown, 48 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 463 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `2838f705`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- with
- agent/views.py
- runner.py
- ChatToolPermissionTests
- db
- BaseAdapter
- .ask
- Runbook
- AgentOPSYN
- Notice
- package.json
- UserManager
- django_apps
- compilerOptions
- RunView.tsx
- .ready_tool
- Progress
- service.py
- gateway/views.py
- frontend/README.md
- postcss.config.mjs
- webhooks/page.tsx
- Plan
- Architecture
- MCP gateway
- AgentOPSYN: rules for AI agents
- Security
- README.md
- Decisions
- Development
- retriever.py
- CLAUDE.md
- uuid
- Fixed on 2026-12-09
- llm.py
- ci.yml
- net.py
- AccountTests
- server.py
- icons.tsx
- Known issues
- tools.py
- copilot-instructions.md
- McpConnection
- executor.py
- record
- AgentTestCase
- graph.py
- check_action
- Fixed on 2026-12-09
- GatewayError
- ui.tsx
- AgentAction
- react
- db
- frontend
- os
- .make_action
- agent/tests.py
- services
- web
- scheduler
- worker
- LlmTests
- redis
- RunbookSerializer
- WebhookEndpoint
- audit_anchor.py
- actions.py
- vscode-extension/package.json
- observability.py
- frontend/AGENTS.md
- lock.sh
- api
- SignedWebhookView
- SignInTests
- AlertTests
- ModelNotReady
- Operations
- GuardTests
- Scene.tsx
- EmbeddingTaskTests
- heartbeat.py
- alerts/page.tsx
- McpTool
- GatewayError
- agent
- accounts/views.py
- integrations/tasks.py
- scheduler
- env
- x-backend
- frontend
- db
- ops-mcp
- with
- extension.js
- backend
- integrations/views.py
- Command
- FakeProvider
- DocumentTests
- IsAdmin
- Item table
- services
- AlertIntakeTests
- agent
- backup
- db
- healthcheck
- web
- frontend
- oauth.py
- check-contrast.mjs
- worker
- steps
- EmbeddedSearchTests
- Slack app
- verify_restore.sh
- AgentOPSYN for VS Code
- backup.sh
- restore.sh
- execute_action
- Continue from here (2026-12-17, end of session 1)
- choose
- backup
- HybridSearchTests
- McpServerSerializer
- KubernetesTests
- AllowlistTests
- ManualIngestTests
- HasCustomHeader
- _begin

## God Nodes (most connected - your core abstractions)
1. `said()` - 60 edges
2. `McpTool` - 56 edges
3. `Notice()` - 50 edges
4. `User` - 47 edges
5. `AgentRun` - 46 edges
6. `GatewayError` - 45 edges
7. `buttonClass()` - 45 edges
8. `errorText()` - 44 edges
9. `Organization` - 43 edges
10. `AgentAction` - 43 edges

## Surprising Connections (you probably didn't know these)
- `Checked on 2026-12-09 (Docker, owner's machine)` --references--> `ChatToolPermissionTests`  [INFERRED]
  PROGRESS.md → backend/agent/tests.py
- `Code map` --references--> `_read()`  [INFERRED]
  AGENTS.md → backend/agent/graph.py
- `Item table` --references--> `ProductionHealthTests`  [INFERRED]
  PROGRESS.md → backend/backend/tests_health.py
- `Item table` --references--> `TeamTests`  [INFERRED]
  PROGRESS.md → backend/accounts/tests.py
- `Item table` --references--> `ConversationTests`  [INFERRED]
  PROGRESS.md → backend/agent/tests.py

## Import Cycles
- 2-file cycle: `backend/backend/__init__.py -> backend/backend/celery.py -> backend/backend/__init__.py`

## Communities (155 total, 48 thin omitted)

### Community 0 - "with"
Cohesion: 0.05
Nodes (46): environment, if, needs, runs-on, steps, env, REGISTRY, build_args (+38 more)

### Community 1 - "agent/views.py"
Cohesion: 0.07
Nodes (19): AgentRunSerializer, Meta, QueryLogSerializer, Meta, RunActionSerializer, RunSummarySerializer, Meta, ToolRequestSerializer (+11 more)

### Community 2 - "runner.py"
Cohesion: 0.10
Nodes (21): Migration, AgentRun, Meta, RunStep, Meta, cancel(), _checkpointer(), create_tables() (+13 more)

### Community 4 - "db"
Cohesion: 0.20
Nodes (10): container_name, environment, image, ports, restart, volumes, POSTGRES_DB, POSTGRES_PASSWORD (+2 more)

### Community 5 - "BaseAdapter"
Cohesion: 0.07
Nodes (9): BaseAdapter, DatadogAdapter, GitHubAdapter, JiraAdapter, NotionAdapter, SlackAdapter, chunk_text(), extract_text_from_event() (+1 more)

### Community 6 - ".ask"
Cohesion: 0.08
Nodes (7): ConversationTests, InjectionTests, PrivacyTests, QuestionTests, RestartTests, stop_then_read(), said()

### Community 7 - "Runbook"
Cohesion: 0.07
Nodes (17): build_runbook_prompt_from_query(), generate_runbook_content(), find_duplicate(), Runbook, Meta, RunbookVersion, Meta, create_draft_from_action() (+9 more)

### Community 8 - "AgentOPSYN"
Cohesion: 0.22
Nodes (9): Connect tools (MCP), Contribution, Notes, Project docs, RunWISE, Slack and VS Code, Start, Status (+1 more)

### Community 9 - "Notice"
Cohesion: 0.15
Nodes (41): ConnectorCallbackPage(), ConnectorsPage(), PageError(), Runbook, RunbookPage(), Version, RunbooksPage(), ActivityLog() (+33 more)

### Community 10 - "package.json"
Cohesion: 0.05
Nodes (44): eslintConfig, dependencies, next@16.5.0, react@19.2.4, react-dom@19.2.4, devDependencies, eslint@^9, eslint-config-next@16.5.0 (+36 more)

### Community 12 - "django_apps"
Cohesion: 0.09
Nodes (7): AccountsConfig, AgentConfig, ApprovalsConfig, GatewayConfig, IntegrationsConfig, KnowledgeConfig, RunbooksConfig

### Community 13 - "compilerOptions"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 14 - "RunView.tsx"
Cohesion: 0.12
Nodes (28): Question, AgentChat(), chatOf(), EXAMPLES, Item, merge(), BookIcon, ExternalIcon (+20 more)

### Community 16 - "Progress"
Cohesion: 0.14
Nodes (14): Checked on 2026-12-08 (Docker, owner's machine), Checked on 2026-12-09 (Docker, owner's machine), Checked on 2026-12-13 (Docker, owner's machine), Continue from here, End-to-end fix (branch `fix/end-to-end`, started 2026-12-17), Keep this file true, Open questions, Phase 0 results (+6 more)

### Community 17 - "service.py"
Cohesion: 0.07
Nodes (20): _recheck_for_approval(), _risk_for(), _tool_for(), NeedsApproval, NeedsSignIn, mark_needs_sign_in(), approval_problem(), call_tool() (+12 more)

### Community 18 - "gateway/views.py"
Cohesion: 0.06
Nodes (33): NotAllowed, McpTool, Meta, AuditEntrySerializer, Meta, BulkReviewSerializer, BulkToolSerializer, CallbackSerializer (+25 more)

### Community 19 - "frontend/README.md"
Cohesion: 0.50
Nodes (3): Deploy on Vercel, Getting Started, Learn More

### Community 28 - "webhooks/page.tsx"
Cohesion: 0.12
Nodes (38): ApiKey, ApiKeysPage(), SECTIONS, SettingsLayout(), Invite, inviteState(), MyTeam(), ROLE_HELP (+30 more)

### Community 29 - "Plan"
Cohesion: 0.18
Nodes (11): Now, Plan, Rules for every stage, Stage 0: Safe starting point, Stage 1: MCP gateway and website, Stage 2: AI brain, Stage 3: Safe actions, Stage 4: Better memory (+3 more)

### Community 30 - "Architecture"
Cohesion: 0.22
Nodes (9): Architecture, Change map, Limits that must stay true, Target, Today, Zone 1: Connect, Zone 2: Know, Zone 3: Reason (+1 more)

### Community 31 - "MCP gateway"
Cohesion: 0.20
Nodes (9): Current MCP rules, Custom server rules, MCP gateway, Our operations server, Provider facts, Sign-in choice order, Sign-in rules, Sources (+1 more)

### Community 32 - "AgentOPSYN: rules for AI agents"
Cohesion: 0.25
Nodes (8): Checks before saying "done", Code map, Code search, Keep the docs true, Read first, RunWISE: rules for AI agents, Safety rules, Working rules

### Community 33 - "Security"
Cohesion: 0.15
Nodes (12): Approved actions, Audit anchor, Data sent to the AI model, If a secret leaks, Login session and personal keys, Main dangers, Prompt injection, Risk tiers (D11) (+4 more)

### Community 34 - "README.md"
Cohesion: 0.22
Nodes (3): API, MCP gateway, Gemini CLI

### Community 35 - "Decisions"
Cohesion: 0.29
Nodes (6): Adding a decision, Conflicts in the diagram, Decided by the owner, Decisions, Open questions, Set by the builder, approved by the owner on 2026-12-17 (D36)

### Community 36 - "Development"
Cohesion: 0.33
Nodes (6): Checks, Common problems, Daily commands, Development, First setup, Settings

### Community 37 - "retriever.py"
Cohesion: 0.18
Nodes (11): cosine_similarity(), encode_query(), hybrid_search(), _keyword_candidates(), keyword_search(), mmr_rerank(), _row(), _runbook_filter() (+3 more)

### Community 39 - "uuid"
Cohesion: 0.05
Nodes (23): Migration, Migration, Migration, Migration, Migration, Migration, Migration, Migration (+15 more)

### Community 40 - "Fixed on 2026-12-09"
Cohesion: 0.11
Nodes (8): _id_fields(), _repo_match(), _title_lookup(), _with_searches(), RepoNameTests, TitleLookupRunTests, read(), TitleLookupTests

### Community 41 - "llm.py"
Cohesion: 0.13
Nodes (15): AgentStop, check_org_limits(), _check_run_limits(), complete(), _error_code(), is_configured(), LimitReached, _litellm() (+7 more)

### Community 42 - "ci.yml"
Cohesion: 0.18
Nodes (10): runs-on, jobs, containers, name, on, pull_request, push, permissions (+2 more)

### Community 43 - "net.py"
Cohesion: 0.08
Nodes (4): _GuardedBackend, _is_dev_host(), is_public_ip(), _LimitedStream

### Community 45 - "server.py"
Cohesion: 0.30
Nodes (9): create_jira_issue(), get_deployment_status(), list_deployment_revisions(), main(), restart_deployment(), rollback_deployment(), _safe(), scale_deployment() (+1 more)

### Community 46 - "icons.tsx"
Cohesion: 0.12
Nodes (27): SignedInLayout(), AuthLayout(), NotFound(), AppShell(), isCurrent(), NAV, NavItem, NavLinks() (+19 more)

### Community 47 - "Known issues"
Cohesion: 0.29
Nodes (7): Accepted limits, Fixed earlier, Fixed on 2026-12-04, Fixed on 2026-12-08, Fixed on 2026-12-13, Fixed on 2026-12-14, Known issues

### Community 48 - "tools.py"
Cohesion: 0.11
Nodes (13): EvidenceFitTests, _allow_null(), _dumps(), fit(), _fit_json(), _fit_text(), _main_list(), _matches() (+5 more)

### Community 50 - "McpConnection"
Cohesion: 0.12
Nodes (8): McpConnection, Meta, McpOAuthClient, Meta, OAuthState, clean_old_sign_ins(), ConcurrencyTests, Data

### Community 51 - "executor.py"
Cohesion: 0.15
Nodes (16): ActionFailed, _actor(), _as_json(), _before_state(), _call_check(), check_action(), _check_interval(), _check_later() (+8 more)

### Community 52 - "record"
Cohesion: 0.12
Nodes (11): _hash(), record(), anchor(), redact(), verify_chain(), AuditEntry, Meta, log() (+3 more)

### Community 53 - "AgentTestCase"
Cohesion: 0.13
Nodes (7): beat(), AgentTestCase, KnowledgeSearchRunTests, NameLookupTests, TriageFailureTests, WorkerDownTests, fake_opa()

### Community 54 - "graph.py"
Cohesion: 0.09
Nodes (34): _after_investigate(), answer(), approval(), _ask(), on_wait(), _ask_person(), ask_tools(), build() (+26 more)

### Community 55 - "check_action"
Cohesion: 0.16
Nodes (14): _audit(), _fail(), _final_failure(), _now(), page_on_call(), recover_stuck_actions(), _resume_run(), run_undo() (+6 more)

### Community 56 - "Fixed on 2026-12-09"
Cohesion: 0.10
Nodes (10): _arguments(), _best_match(), _last_failure(), _wanted(), FailedCallRecoveryTests, NullInputTests, _clip(), _compact() (+2 more)

### Community 57 - "GatewayError"
Cohesion: 0.12
Nodes (16): FakeGateway, call_tool(), work(), _leaf_errors(), _limit_result(), _list_all(), list_tools(), _session() (+8 more)

### Community 58 - "ui.tsx"
Cohesion: 0.10
Nodes (32): data(), isReady(), Loaded, Metric(), OverviewPage(), Runbook, SERVER_STATUS, Step() (+24 more)

### Community 59 - "AgentAction"
Cohesion: 0.12
Nodes (17): IsAdminOrEngineer, AgentAction, Meta, AuditLog, Meta, AgentActionSerializer, Meta, AuditLogSerializer (+9 more)

### Community 60 - "react"
Cohesion: 0.14
Nodes (16): nextConfig, FILTERS, Runbook, SearchResult, LoginPage(), MODES, RegisterPage(), EyeIcon (+8 more)

### Community 61 - "db"
Cohesion: 0.18
Nodes (17): depends_on, depends_on, condition, db, opa, redis, condition, condition (+9 more)

### Community 62 - "frontend"
Cohesion: 0.20
Nodes (10): NEXT_PUBLIC_API_URL, build, container_name, depends_on, environment, ports, stdin_open, tty (+2 more)

### Community 64 - ".make_action"
Cohesion: 0.14
Nodes (7): _retry_safe(), ActionTestCase, ApproveTests, HonestResultTests, slow(), slow(), RejectTests

### Community 65 - "agent/tests.py"
Cohesion: 0.09
Nodes (16): Organization, User, QueryLog, ToolRequest, Meta, ToolRequestView, Command, McpServer (+8 more)

### Community 66 - "services"
Cohesion: 0.18
Nodes (10): command, container_name, image, volumes, services, opa, volumes, model_cache (+2 more)

### Community 67 - "web"
Cohesion: 0.25
Nodes (8): web, build, command, container_name, env_file, extra_hosts, ports, volumes

### Community 68 - "scheduler"
Cohesion: 0.29
Nodes (7): build, command, container_name, env_file, extra_hosts, volumes, scheduler

### Community 69 - "worker"
Cohesion: 0.29
Nodes (7): worker, build, command, container_name, env_file, extra_hosts, volumes

### Community 71 - "LlmTests"
Cohesion: 0.16
Nodes (3): LlmTests, ResultLineTests, line()

### Community 72 - "redis"
Cohesion: 0.21
Nodes (12): healthcheck, interval, retries, test, timeout, command, container_name, healthcheck (+4 more)

### Community 73 - "RunbookSerializer"
Cohesion: 0.15
Nodes (9): RunbookSerializer, Meta, visible_runbooks(), _embed(), RunbookDetailView, RunbookListView, RunbookPublishView, RunbookSearchView (+1 more)

### Community 74 - "WebhookEndpoint"
Cohesion: 0.14
Nodes (9): Integration, Meta, WebhookEndpoint, Meta, IntegrationSerializer, Meta, WebhookEndpointSerializer, Meta (+1 more)

### Community 75 - "audit_anchor.py"
Cohesion: 0.06
Nodes (19): append(), _enabled(), _key(), _mac(), _path(), verify(), verify_all(), Command (+11 more)

### Community 76 - "actions.py"
Cohesion: 0.14
Nodes (20): create_jira_issue(), _deployment(), _earlier_templates(), _env(), get_deployment_status(), _jira_auth(), _k8s_request(), list_deployment_revisions() (+12 more)

### Community 77 - "vscode-extension/package.json"
Cohesion: 0.07
Nodes (26): activationEvents, default, description, type, default, description, type, categories (+18 more)

### Community 83 - "api"
Cohesion: 0.31
Nodes (11): ApiError, BASE_URL, fetchWithAuth(), firstMessage(), goToLogin(), logout(), readReply(), refresh() (+3 more)

### Community 84 - "SignedWebhookView"
Cohesion: 0.17
Nodes (4): SignedWebhookView, SlackUserDetailView, SlackUserView, WebhookEndpointDetailView

### Community 85 - "SignInTests"
Cohesion: 0.16
Nodes (4): GatewayTestCase, FirstSignInTests, SignInTests, decrypt_credential()

### Community 86 - "AlertTests"
Cohesion: 0.32
Nodes (3): is_alert(), start(), AlertTests

### Community 87 - "ModelNotReady"
Cohesion: 0.29
Nodes (4): get_model(), _load(), _load_in_background(), ModelNotReady

### Community 88 - "Operations"
Cohesion: 0.11
Nodes (19): Audit anchor, Backups and restore, Deploy and rollback, First production setup, GitHub Actions, Health and monitoring, Known gaps, Load, security, and recovery checks (+11 more)

### Community 89 - "GuardTests"
Cohesion: 0.11
Nodes (8): _choices(), keep_unchanged(), screen_arguments(), _source(), _walk(), _warning(), GuardTests, screen()

### Community 91 - "Scene.tsx"
Cohesion: 0.16
Nodes (18): buildScene(), canvas2d(), cloudSprite(), CROSS, disc(), DOLPHIN, FLAP, GULL (+10 more)

### Community 93 - "heartbeat.py"
Cohesion: 0.09
Nodes (9): alive(), last_seen(), start(), loop(), waiting_for(), _start_heartbeat(), HealthCheckMiddleware, health() (+1 more)

### Community 94 - "alerts/page.tsx"
Cohesion: 0.19
Nodes (18): AlertsPage(), ApprovalsPage(), asRunAction(), QueuedAction, AskPage(), BellIcon, ChevronDownIcon, RefreshIcon (+10 more)

### Community 96 - "GatewayError"
Cohesion: 0.14
Nodes (6): as_list(), Connector, PolicyUnavailable, decide(), AddressTests, PolicyClientTests

### Community 97 - "agent"
Cohesion: 0.29
Nodes (7): build, command, container_name, env_file, extra_hosts, volumes, agent

### Community 98 - "accounts/views.py"
Cohesion: 0.04
Nodes (35): end_access_token(), EndableJWTAuthentication, APIKey, Invite, Team, Meta, APIKeySerializer, Meta (+27 more)

### Community 99 - "integrations/tasks.py"
Cohesion: 0.09
Nodes (16): get_adapter(), _asking(), exponential_backoff(), _finished_run(), normalize_and_embed(), _permission_text(), _post_slack(), post_slack_answer() (+8 more)

### Community 100 - "scheduler"
Cohesion: 0.15
Nodes (13): environment, environment, AUDIT_ANCHOR_DIR, build, command, env_file, environment, image (+5 more)

### Community 101 - "env"
Cohesion: 0.15
Nodes (13): env, ALLOWED_HOSTS, BACKEND_URL, DB_HOST, DB_NAME, DB_PASSWORD, DB_PORT, DB_USER (+5 more)

### Community 102 - "x-backend"
Cohesion: 0.15
Nodes (12): volumes, audit_anchors, model_cache, postgres_data, redis_data, x-backend, build, env_file (+4 more)

### Community 103 - "frontend"
Cohesion: 0.17
Nodes (12): NEXT_PUBLIC_API_URL, args, context, dockerfile, web, build, depends_on, image (+4 more)

### Community 104 - "db"
Cohesion: 0.32
Nodes (12): depends_on, condition, db, opa, redis, condition, depends_on, condition (+4 more)

### Community 105 - "ops-mcp"
Cohesion: 0.17
Nodes (12): OPS_MCP_HOST, OPS_MCP_PORT, build, command, env_file, environment, expose, image (+4 more)

### Community 106 - "with"
Cohesion: 0.17
Nodes (12): with, build-args, cache, cache-dependency-path, cache-from, cache-to, context, file (+4 more)

### Community 107 - "extension.js"
Cohesion: 0.25
Nodes (11): activate(), apiKey(), ask(), baseUrl(), escapeHtml(), FINAL, request(), showAnswer() (+3 more)

### Community 108 - "backend"
Cohesion: 0.18
Nodes (11): runs-on, services, env, image, options, ports, POSTGRES_DB, POSTGRES_PASSWORD (+3 more)

### Community 109 - "integrations/views.py"
Cohesion: 0.07
Nodes (22): EventSerializer, Meta, EventDetailView, EventListView, Embedding, Meta, EmbeddingSerializer, Meta (+14 more)

### Community 110 - "Command"
Cohesion: 0.33
Nodes (3): Command, hybrid(), keyword()

### Community 112 - "DocumentTests"
Cohesion: 0.13
Nodes (6): score(), BenchmarkTests, BENCHMARKS_FOR(), search(), DocumentTests, RequeueTests

### Community 114 - "Item table"
Cohesion: 0.16
Nodes (4): ApprovalTests, UsageTests, BulkReviewTests, Item table

### Community 115 - "services"
Cohesion: 0.40
Nodes (5): command, image, restart, volumes, opa

### Community 116 - "AlertIntakeTests"
Cohesion: 0.06
Nodes (6): HealthTests, AlertIntakeTests, SlackCommandTests, SlackReplyTaskTests, SlackUserAdminTests, WebhookEndpointTests

### Community 117 - "agent"
Cohesion: 0.25
Nodes (8): build, command, depends_on, env_file, image, restart, volumes, agent

### Community 118 - "backup"
Cohesion: 0.25
Nodes (8): build, command, env_file, image, profiles, restart, volumes, backup

### Community 119 - "db"
Cohesion: 0.14
Nodes (14): environment, image, restart, volumes, POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, command (+6 more)

### Community 120 - "healthcheck"
Cohesion: 0.57
Nodes (8): healthcheck, healthcheck, interval, retries, test, timeout, healthcheck, healthcheck

### Community 121 - "web"
Cohesion: 0.25
Nodes (8): web, build, command, env_file, image, ports, restart, volumes

### Community 122 - "frontend"
Cohesion: 0.25
Nodes (8): run, NEXT_PUBLIC_API_URL, NEXT_TELEMETRY_DISABLED, defaults, env, runs-on, frontend, working-directory

### Community 123 - "oauth.py"
Cohesion: 0.07
Nodes (32): GatewayError, NeedsClientDetails, ServerUnavailable, check_url(), UnsafeAddress, client_metadata(), client_metadata_url(), disconnect() (+24 more)

### Community 125 - "check-contrast.mjs"
Cohesion: 0.22
Nodes (4): css, failures, luminance(), ratio()

### Community 126 - "worker"
Cohesion: 0.29
Nodes (7): worker, build, command, env_file, image, restart, volumes

### Community 127 - "steps"
Cohesion: 0.38
Nodes (7): steps, steps, steps, name, run, uses, working-directory

### Community 131 - "Slack app"
Cohesion: 0.33
Nodes (6): 1. Create the app, 2. Link people, 3. What Slack sends, Not tested, Security notes, Slack app

### Community 135 - "AgentOPSYN for VS Code"
Cohesion: 0.50
Nodes (3): Develop, RunWISE for VS Code, Use it

### Community 142 - "execute_action"
Cohesion: 0.23
Nodes (4): _as_result(), execute_action(), run_action(), ExecuteTests

### Community 145 - "choose"
Cohesion: 0.17
Nodes (7): clean_citations(), SmallTextTests, choose(), closeness(), describe(), _tool_vector(), UsableTool

### Community 150 - "backup"
Cohesion: 0.18
Nodes (11): container_name, entrypoint, environment, image, restart, volumes, DB_HOST, DB_NAME (+3 more)

### Community 155 - "McpServerSerializer"
Cohesion: 0.28
Nodes (3): McpServerSerializer, Meta, waiting_for_review()

## Knowledge Gaps
- **3 isolated node(s):** `PGPASSWORD`, `PGPASSWORD`, `PGPASSWORD`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1005 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **48 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Continue from here (2026-12-17, end of session 1)` connect `Continue from here (2026-12-17, end of session 1)` to `runner.py`, `Runbook`, `Notice`, `Progress`, `executor.py`, `graph.py`, `check_action`, `GuardTests`?**
  _High betweenness centrality (0.184) - this node is a cross-community bridge._
- **Are the 34 inferred relationships involving `McpTool` (e.g. with `_read()` and `risk_check()`) actually correct?**
  _`McpTool` has 34 INFERRED edges - model-reasoned connections that need verification._
- **What connects `PGPASSWORD`, `PGPASSWORD`, `PGPASSWORD` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `with` be split into smaller, more focused modules?**
  _Cohesion score 0.045328399629972246 - nodes in this community are weakly interconnected._
- **Why does `Proposal()` connect `Notice` to `RunView.tsx`, `Continue from here (2026-12-17, end of session 1)`, `ui.tsx`, `webhooks/page.tsx`, `alerts/page.tsx`?**
  _High betweenness centrality (0.183) - this node is a cross-community bridge._
- **Are the 25 inferred relationships involving `User` (e.g. with `RegisterSerializer` and `UpdateProfileSerializer`) actually correct?**
  _`User` has 25 INFERRED edges - model-reasoned connections that need verification._
- **Should `agent/views.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07051282051282051 - nodes in this community are weakly interconnected._