# Graph Report - AgentOPSYN  (2026-12-17)

## Corpus Check
- 249 files · ~110,650 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .rego 2, .woff2 2)

## Summary
- 3009 nodes · 7442 edges · 186 communities (137 shown, 49 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 593 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `3dd028b5`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- with
- QueryLogSerializer
- time
- ChatToolPermissionTests
- db
- BaseAdapter
- .ask
- APIView
- AgentOPSYN
- Panel
- package.json
- UserManager
- django_apps
- compilerOptions
- Notice
- .ready_tool
- Progress
- runner.py
- gateway/views.py
- frontend/README.md
- postcss.config.mjs
- ToolList.tsx
- Plan
- Architecture
- MCP gateway
- AgentOPSYN: rules for AI agents
- Security
- README.md
- Decisions
- Development
- AlertAccountView
- CLAUDE.md
- uuid
- TitleLookupTests
- ActionTestCase
- ci.yml
- GatewayView
- AccountTests
- record
- icons.tsx
- Known issues
- McpTool
- copilot-instructions.md
- service.py
- executor.py
- GuardTests
- Invite
- graph.py
- scenarios.spec.ts
- .get_server
- integrations/tests.py
- ui.tsx
- AgentActionSerializer
- api.ts
- db
- frontend
- os
- llm.py
- agent/tests.py
- services
- web
- scheduler
- worker
- get_adapter
- LlmTests
- healthcheck
- integrations/views.py
- observability.py
- audit_anchor.py
- actions.py
- vscode-extension/package.json
- connectors/page.tsx
- frontend/AGENTS.md
- lock.sh
- standins.py
- knowledge/views.py
- SignInTests
- AlertTests
- AgentRun
- Operations
- EventSerializer
- APIKey
- Scene.tsx
- AgentRunSerializer
- server.py
- webhooks/page.tsx
- IdentifyTests
- hybrid_search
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
- knowledge/tasks.py
- EmbeddingTaskTests
- services
- _verify
- WorkerDownTests
- start_question
- FakeProvider
- SlackCommandTests
- WebhookEndpoint
- backup
- db
- healthcheck
- web
- frontend
- oauth.py
- Command
- check-contrast.mjs
- worker
- steps
- AnchorTests
- APIView
- ManualIngestTests
- Slack app
- AuditLog
- environment
- verify_restore.sh
- AgentOPSYN for VS Code
- backup.sh
- restore.sh
- embedder
- restart_stuck
- AgentTestCase
- EmbeddedSearchTests
- RunbookVersion
- SlackReplyTaskTests
- embedder
- .api
- backup
- HealthTests
- AlertIntakeTests
- x-e2e-env
- UserSerializer
- McpServerSerializer
- Team
- embed_server.py
- jobs
- redis
- execute_action
- webhooks.py
- SlackUser
- score
- API
- redis
- agent
- standins
- SignedWebhookView
- RegisterSerializer
- ops_mcp/tests.py
- Runbook
- frontend
- McpToolSerializer
- SlackUserAdminTests
- RunbookVersion
- e2e.sh
- TestAlertView
- web
- UsageView
- page_on_call
- DocumentTests
- ResultLineTests
- _TokenRejected
- Command
- EndableJWTAuthentication

## God Nodes (most connected - your core abstractions)
1. `User` - 68 edges
2. `said()` - 61 edges
3. `Organization` - 58 edges
4. `Notice()` - 58 edges
5. `McpTool` - 57 edges
6. `buttonClass()` - 56 edges
7. `errorText()` - 52 edges
8. `AgentRun` - 51 edges
9. `GatewayError` - 45 edges
10. `Item table` - 44 edges

## Surprising Connections (you probably didn't know these)
- `Code map` --references--> `_read()`  [INFERRED]
  AGENTS.md → backend/agent/graph.py
- `Item table` --references--> `MemberTests`  [INFERRED]
  PROGRESS.md → backend/accounts/tests.py
- `Item table` --references--> `TeamTests`  [INFERRED]
  PROGRESS.md → backend/accounts/tests.py
- `Item table` --references--> `ConversationTests`  [INFERRED]
  PROGRESS.md → backend/agent/tests.py
- `Item table` --references--> `EvidenceFitTests`  [INFERRED]
  PROGRESS.md → backend/agent/tests.py

## Import Cycles
- 2-file cycle: `backend/backend/__init__.py -> backend/backend/celery.py -> backend/backend/__init__.py`

## Communities (186 total, 49 thin omitted)

### Community 0 - "with"
Cohesion: 0.05
Nodes (46): environment, if, needs, runs-on, steps, env, REGISTRY, build_args (+38 more)

### Community 1 - "QueryLogSerializer"
Cohesion: 0.15
Nodes (11): enqueue(), QueryLogSerializer, Meta, CancelQueryView, _error(), GenerateRunbookFromQueryView, _own_queries(), QueryDetailView (+3 more)

### Community 2 - "time"
Cohesion: 0.21
Nodes (5): main(), one(), percentile(), call(), main()

### Community 4 - "db"
Cohesion: 0.20
Nodes (10): container_name, environment, image, ports, restart, volumes, POSTGRES_DB, POSTGRES_PASSWORD (+2 more)

### Community 5 - "BaseAdapter"
Cohesion: 0.09
Nodes (6): BaseAdapter, DatadogAdapter, GitHubAdapter, JiraAdapter, NotionAdapter, SlackAdapter

### Community 6 - ".ask"
Cohesion: 0.08
Nodes (7): ConversationTests, InjectionTests, PrivacyTests, QuestionTests, RestartTests, stop_then_read(), said()

### Community 7 - "APIView"
Cohesion: 0.13
Nodes (9): end_user_sessions(), APIKeyRevokeView, ChangePasswordView, _check_password(), InviteDetailView, LoginView, ResetLinkView, ResetPasswordView (+1 more)

### Community 8 - "AgentOPSYN"
Cohesion: 0.22
Nodes (9): Connect tools (MCP), Contribution, Notes, Project docs, RunWISE, Slack and VS Code, Start, Status (+1 more)

### Community 9 - "Panel"
Cohesion: 0.16
Nodes (50): ConnectorCallbackPage(), PageError(), Runbook, RunbookPage(), Version, ApiKey, ApiKeysPage(), Doc (+42 more)

### Community 10 - "package.json"
Cohesion: 0.05
Nodes (44): eslintConfig, dependencies, next@16.5.0, react@19.2.4, react-dom@19.2.4, devDependencies, eslint@^9, eslint-config-next@16.5.0 (+36 more)

### Community 12 - "django_apps"
Cohesion: 0.09
Nodes (7): AccountsConfig, AgentConfig, ApprovalsConfig, GatewayConfig, IntegrationsConfig, KnowledgeConfig, RunbooksConfig

### Community 13 - "compilerOptions"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 14 - "Notice"
Cohesion: 0.08
Nodes (47): b, AlertsPage(), AskPage(), Question, AgentChat(), chatOf(), EXAMPLES, Item (+39 more)

### Community 16 - "Progress"
Cohesion: 0.15
Nodes (13): Checked on 2026-12-08 (Docker, owner's machine), Checked on 2026-12-13 (Docker, owner's machine), Continue from here, End-to-end fix (branch `fix/end-to-end`, started 2026-12-17), Keep this file true, Open questions, Phase 0 results, Progress (+5 more)

### Community 17 - "runner.py"
Cohesion: 0.18
Nodes (9): AgentStop, Migration, _checkpointer(), create_tables(), execute(), expire_permission_requests(), _finish(), _lock() (+1 more)

### Community 18 - "gateway/views.py"
Cohesion: 0.13
Nodes (12): as_list(), Connector, BulkReviewSerializer, BulkToolSerializer, CallbackSerializer, NewServerSerializer, OAuthAppSerializer, ServerUpdateSerializer (+4 more)

### Community 19 - "frontend/README.md"
Cohesion: 0.50
Nodes (3): Deploy on Vercel, Getting Started, Learn More

### Community 28 - "ToolList.tsx"
Cohesion: 0.16
Nodes (12): Tool, Filter, FILTERS, matches(), Props, says(), STATUS, RISK (+4 more)

### Community 29 - "Plan"
Cohesion: 0.17
Nodes (12): End-to-end fix (branch `fix/end-to-end`, 2026-12-17), Now, Plan, Rules for every stage, Stage 0: Safe starting point, Stage 1: MCP gateway and website, Stage 2: AI brain, Stage 3: Safe actions (+4 more)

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

### Community 35 - "Decisions"
Cohesion: 0.29
Nodes (6): Adding a decision, Conflicts in the diagram, Decided by the owner, Decisions, Open questions, Set by the builder, approved by the owner on 2026-12-17 (D36)

### Community 36 - "Development"
Cohesion: 0.25
Nodes (8): Checks, Common problems, Daily commands, Development, End-to-end run (Phase 7), First setup, Search model service (6.2), Settings

### Community 39 - "uuid"
Cohesion: 0.06
Nodes (19): Migration, Migration, Migration, Migration, Migration, Migration, Migration, Migration (+11 more)

### Community 40 - "TitleLookupTests"
Cohesion: 0.06
Nodes (13): _title_lookup(), EvidenceFitTests, FailedCallRecoveryTests, NullInputTests, RepoNameTests, TitleLookupRunTests, read(), TitleLookupTests (+5 more)

### Community 41 - "ActionTestCase"
Cohesion: 0.19
Nodes (4): ApproveTests, HonestResultTests, slow(), slow()

### Community 42 - "ci.yml"
Cohesion: 0.25
Nodes (7): name, on, pull_request, push, permissions, contents, branches

### Community 43 - "GatewayView"
Cohesion: 0.12
Nodes (8): AuditEntrySerializer, Meta, AuditVerifyView, AuditView, ClientMetadataView, GatewayView, SyncToolsView, TestView

### Community 44 - "AccountTests"
Cohesion: 0.10
Nodes (3): AccountTests, MemberTests, TeamTests

### Community 45 - "record"
Cohesion: 0.16
Nodes (9): _hash(), record(), anchor(), redact(), verify_chain(), AuditEntry, Meta, log() (+1 more)

### Community 46 - "icons.tsx"
Cohesion: 0.10
Nodes (35): SignedInLayout(), SECTIONS, SettingsLayout(), AuthLayout(), NotFound(), AppShell(), isCurrent(), NAV (+27 more)

### Community 47 - "Known issues"
Cohesion: 0.10
Nodes (16): undo_problem(), Integration, Meta, IntegrationSerializer, Meta, Accepted limits, Fixed earlier, Fixed on 2026-12-04 (+8 more)

### Community 48 - "McpTool"
Cohesion: 0.07
Nodes (26): SmallTextTests, choose(), closeness(), describe(), _dumps(), fit(), _fit_json(), _fit_text() (+18 more)

### Community 50 - "service.py"
Cohesion: 0.04
Nodes (41): ActionTestCase, FakeGateway, RejectTests, _recheck_for_approval(), span(), call_tool(), work(), _leaf_errors() (+33 more)

### Community 51 - "executor.py"
Cohesion: 0.17
Nodes (20): _actor(), _audit(), _begin(), check_action(), _check_interval(), _check_later(), _fail(), _final_failure() (+12 more)

### Community 52 - "GuardTests"
Cohesion: 0.11
Nodes (8): _choices(), keep_unchanged(), screen_arguments(), _source(), _walk(), _warning(), GuardTests, screen()

### Community 53 - "Invite"
Cohesion: 0.20
Nodes (5): Invite, hash_token(), InviteSerializer, Meta, InviteListCreateView

### Community 54 - "graph.py"
Cohesion: 0.06
Nodes (45): _after_investigate(), answer(), _arguments(), _ask(), on_wait(), _ask_person(), ask_tools(), _best_match() (+37 more)

### Community 55 - "scenarios.spec.ts"
Cohesion: 0.08
Nodes (22): description, devDependencies, @playwright/test@^1.58.0, name, private, API, Api, apiLogin() (+14 more)

### Community 56 - ".get_server"
Cohesion: 0.19
Nodes (4): CallbackView, OAuthAppView, ServerDetailView, ServerListView

### Community 58 - "ui.tsx"
Cohesion: 0.13
Nodes (26): data(), isReady(), Loaded, Metric(), OverviewPage(), Runbook, SERVER_STATUS, Step() (+18 more)

### Community 59 - "AgentActionSerializer"
Cohesion: 0.12
Nodes (11): ran(), AgentActionSerializer, Meta, ActionDetailView, ActionStatusView, ApproveActionView, PendingActionsView, RejectActionView (+3 more)

### Community 60 - "api.ts"
Cohesion: 0.11
Nodes (26): nextConfig, AccountPage(), MODES, ResetForm(), ResetPage(), EyeIcon, EyeOffIcon, KeyIcon (+18 more)

### Community 61 - "db"
Cohesion: 0.19
Nodes (17): depends_on, condition, db, opa, redis, depends_on, condition, condition (+9 more)

### Community 62 - "frontend"
Cohesion: 0.20
Nodes (10): NEXT_PUBLIC_API_URL, build, container_name, depends_on, environment, ports, stdin_open, tty (+2 more)

### Community 63 - "os"
Cohesion: 0.15
Nodes (3): env_list(), main(), main()

### Community 64 - "llm.py"
Cohesion: 0.15
Nodes (12): check_org_limits(), _check_run_limits(), complete(), _error_code(), is_configured(), _litellm(), _refusal(), _retry_wait() (+4 more)

### Community 65 - "agent/tests.py"
Cohesion: 0.05
Nodes (22): Organization, User, _outcome(), Migration, Migration, QueryLog, ToolRequest, Meta (+14 more)

### Community 66 - "services"
Cohesion: 0.18
Nodes (10): command, container_name, image, volumes, services, opa, volumes, model_cache (+2 more)

### Community 67 - "web"
Cohesion: 0.25
Nodes (8): web, build, command, container_name, env_file, extra_hosts, ports, volumes

### Community 68 - "scheduler"
Cohesion: 0.25
Nodes (8): build, command, container_name, env_file, environment, extra_hosts, volumes, scheduler

### Community 69 - "worker"
Cohesion: 0.29
Nodes (7): worker, build, command, container_name, env_file, extra_hosts, volumes

### Community 72 - "healthcheck"
Cohesion: 0.46
Nodes (8): healthcheck, healthcheck, interval, retries, start_period, test, timeout, healthcheck

### Community 73 - "integrations/views.py"
Cohesion: 0.18
Nodes (9): IsAdmin, IsAdminOrEngineer, RunbookSerializer, Meta, _embed(), RunbookDetailView, RunbookListView, RunbookPublishView (+1 more)

### Community 74 - "observability.py"
Cohesion: 0.06
Nodes (6): start(), loop(), _start_heartbeat(), HealthCheckMiddleware, _Noop, health()

### Community 75 - "audit_anchor.py"
Cohesion: 0.23
Nodes (8): append(), _enabled(), _key(), _mac(), _path(), verify(), verify_all(), Command

### Community 76 - "actions.py"
Cohesion: 0.14
Nodes (20): create_jira_issue(), _deployment(), _earlier_templates(), _env(), get_deployment_status(), _jira_auth(), _k8s_request(), list_deployment_revisions() (+12 more)

### Community 77 - "vscode-extension/package.json"
Cohesion: 0.07
Nodes (26): activationEvents, default, description, type, default, description, type, categories (+18 more)

### Community 78 - "connectors/page.tsx"
Cohesion: 0.15
Nodes (25): ApprovalsPage(), asRunAction(), QueuedAction, ConnectorsPage(), FILTERS, Runbook, RunbooksPage(), SearchResult (+17 more)

### Community 83 - "standins.py"
Cohesion: 0.12
Nodes (8): calls(), chat(), embed(), health(), _question(), _reply(), _tool(), vector()

### Community 84 - "knowledge/views.py"
Cohesion: 0.15
Nodes (7): DocumentDetailView, DocumentListView, DocumentSerializer, _manual_documents(), ManualIngestView, SearchSerializer, SemanticSearchView

### Community 85 - "SignInTests"
Cohesion: 0.16
Nodes (3): GatewayTestCase, FirstSignInTests, SignInTests

### Community 86 - "AlertTests"
Cohesion: 0.32
Nodes (3): is_alert(), start(), AlertTests

### Community 87 - "AgentRun"
Cohesion: 0.21
Nodes (8): approval(), AgentRun, Meta, cancel(), RunSummarySerializer, Meta, AlertRunListView, Continue from here (2026-12-17, end of session 1)

### Community 88 - "Operations"
Cohesion: 0.11
Nodes (19): Audit anchor, Backups and restore, Deploy and rollback, First production setup, GitHub Actions, Health and monitoring, Known gaps, Load, security, and recovery checks (+11 more)

### Community 89 - "EventSerializer"
Cohesion: 0.24
Nodes (6): EventSerializer, Meta, EventDetailView, EventListView, SlackUserDetailView, WebhookEndpointDetailView

### Community 90 - "APIKey"
Cohesion: 0.16
Nodes (6): APIKey, APIKeySerializer, Meta, CreateAPIKeySerializer, APIKeyListCreateView, APIKeyAuthentication

### Community 91 - "Scene.tsx"
Cohesion: 0.16
Nodes (18): buildScene(), canvas2d(), cloudSprite(), CROSS, disc(), DOLPHIN, FLAP, GULL (+10 more)

### Community 92 - "AgentRunSerializer"
Cohesion: 0.20
Nodes (5): AgentRunSerializer, Meta, RunActionSerializer, ToolRequestSerializer, AlertRunDetailView

### Community 93 - "server.py"
Cohesion: 0.36
Nodes (8): create_jira_issue(), get_deployment_status(), list_deployment_revisions(), restart_deployment(), rollback_deployment(), _safe(), scale_deployment(), send_slack_message()

### Community 94 - "webhooks/page.tsx"
Cohesion: 0.17
Nodes (12): addressOf(), API_BASE, DatadogPayload(), Endpoint, SlackLink, Source, sourceLabel(), SOURCES (+4 more)

### Community 96 - "hybrid_search"
Cohesion: 0.21
Nodes (3): hybrid_search(), reciprocal_rank_fusion(), HybridSearchTests

### Community 97 - "agent"
Cohesion: 0.15
Nodes (13): build, command, container_name, env_file, environment, extra_hosts, volumes, environment (+5 more)

### Community 98 - "accounts/views.py"
Cohesion: 0.09
Nodes (7): end_access_token(), _clear_refresh_cookie(), HasCustomHeader, LoginEmailThrottle, LogoutView, RefreshView, _set_refresh_cookie()

### Community 99 - "integrations/tasks.py"
Cohesion: 0.10
Nodes (15): ready(), PolicyUnavailable, decide(), PolicyClientTests, _asking(), exponential_backoff(), _finished_run(), normalize_and_embed() (+7 more)

### Community 100 - "scheduler"
Cohesion: 0.29
Nodes (7): build, command, env_file, image, restart, volumes, scheduler

### Community 101 - "env"
Cohesion: 0.15
Nodes (13): env, ALLOWED_HOSTS, BACKEND_URL, DB_HOST, DB_NAME, DB_PASSWORD, DB_PORT, DB_USER (+5 more)

### Community 102 - "x-backend"
Cohesion: 0.15
Nodes (12): volumes, audit_anchors, model_cache, postgres_data, redis_data, x-backend, build, depends_on (+4 more)

### Community 103 - "frontend"
Cohesion: 0.17
Nodes (12): NEXT_PUBLIC_API_URL, args, context, dockerfile, web, build, depends_on, image (+4 more)

### Community 104 - "db"
Cohesion: 0.16
Nodes (20): build, command, depends_on, env_file, image, restart, volumes, depends_on (+12 more)

### Community 105 - "ops-mcp"
Cohesion: 0.17
Nodes (12): OPS_MCP_HOST, OPS_MCP_PORT, build, command, env_file, environment, expose, image (+4 more)

### Community 106 - "with"
Cohesion: 0.14
Nodes (14): with, build-args, cache, cache-dependency-path, cache-from, cache-to, context, file (+6 more)

### Community 107 - "extension.js"
Cohesion: 0.25
Nodes (11): activate(), apiKey(), ask(), baseUrl(), escapeHtml(), FINAL, request(), showAnswer() (+3 more)

### Community 108 - "backend"
Cohesion: 0.25
Nodes (8): env, image, options, ports, POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, db

### Community 109 - "knowledge/tasks.py"
Cohesion: 0.10
Nodes (13): chunk_text(), extract_text_from_event(), simple_token_count(), chunk_and_embed(), get_model(), _load(), _load_in_background(), _mark() (+5 more)

### Community 111 - "services"
Cohesion: 0.11
Nodes (17): container_name, profiles, container_name, ports, container_name, profiles, container_name, container_name (+9 more)

### Community 112 - "_verify"
Cohesion: 0.15
Nodes (12): ActionFailed, _as_json(), _before_state(), _call_check(), CheckFailed, _deployment_check(), _find_tool(), _matches() (+4 more)

### Community 114 - "start_question"
Cohesion: 0.18
Nodes (6): alive(), last_seen(), _live_runs(), start_question(), TooBusy, waiting_for()

### Community 117 - "WebhookEndpoint"
Cohesion: 0.27
Nodes (5): WebhookEndpoint, Meta, WebhookEndpointSerializer, Meta, WebhookEndpointView

### Community 118 - "backup"
Cohesion: 0.25
Nodes (8): build, command, env_file, image, profiles, restart, volumes, backup

### Community 119 - "db"
Cohesion: 0.14
Nodes (14): environment, image, restart, volumes, POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, command (+6 more)

### Community 120 - "healthcheck"
Cohesion: 0.47
Nodes (10): healthcheck, healthcheck, healthcheck, interval, retries, start_period, test, timeout (+2 more)

### Community 121 - "web"
Cohesion: 0.25
Nodes (8): web, build, command, env_file, image, ports, restart, volumes

### Community 122 - "frontend"
Cohesion: 0.25
Nodes (8): run, NEXT_PUBLIC_API_URL, NEXT_TELEMETRY_DISABLED, defaults, env, runs-on, frontend, working-directory

### Community 123 - "oauth.py"
Cohesion: 0.05
Nodes (43): NeedsClientDetails, ServerUnavailable, McpConnection, Meta, McpOAuthClient, Meta, OAuthState, check_url() (+35 more)

### Community 124 - "Command"
Cohesion: 0.17
Nodes (7): Command, hybrid(), keyword(), _keyword_candidates(), keyword_search(), _runbook_filter(), _vector_candidates()

### Community 125 - "check-contrast.mjs"
Cohesion: 0.22
Nodes (4): css, failures, luminance(), ratio()

### Community 126 - "worker"
Cohesion: 0.17
Nodes (16): environment, environment, environment, AUDIT_ANCHOR_DIR, EMBEDDING_URL, environment, worker, environment (+8 more)

### Community 127 - "steps"
Cohesion: 0.36
Nodes (9): steps, steps, steps, steps, if, name, run, uses (+1 more)

### Community 129 - "APIView"
Cohesion: 0.31
Nodes (5): _admins_left(), MemberDetailView, MemberListView, MemberSerializer, Meta

### Community 130 - "ManualIngestTests"
Cohesion: 0.19
Nodes (3): ManualIngestTests, RemoteModelTests, RequeueTests

### Community 131 - "Slack app"
Cohesion: 0.33
Nodes (6): 1. Create the app, 2. Link people, 3. What Slack sends, Not tested, Security notes, Slack app

### Community 132 - "AuditLog"
Cohesion: 0.28
Nodes (5): AuditLog, Meta, AuditLogSerializer, Meta, AuditLogView

### Community 133 - "environment"
Cohesion: 0.40
Nodes (16): environment, AI_API_BASE, AI_API_KEY, AI_MODEL, ALLOWED_HOSTS, BACKEND_URL, CORS_ALLOWED_ORIGINS, DEBUG (+8 more)

### Community 135 - "AgentOPSYN for VS Code"
Cohesion: 0.50
Nodes (3): Develop, RunWISE for VS Code, Use it

### Community 142 - "embedder"
Cohesion: 0.29
Nodes (7): build, command, container_name, env_file, extra_hosts, volumes, embedder

### Community 143 - "restart_stuck"
Cohesion: 0.29
Nodes (4): expire_queued(), restart_stuck(), restart_stuck_runs(), run_agent()

### Community 144 - "AgentTestCase"
Cohesion: 0.18
Nodes (5): AgentTestCase, KnowledgeSearchRunTests, NameLookupTests, TriageFailureTests, fake_opa()

### Community 146 - "RunbookVersion"
Cohesion: 0.14
Nodes (5): DraftTests, LearnTests, RegenerateTests, RunbookTestCase, VersionTests

### Community 148 - "embedder"
Cohesion: 0.29
Nodes (7): build, command, env_file, image, restart, volumes, embedder

### Community 149 - ".api"
Cohesion: 0.15
Nodes (4): ApprovalTests, UsageTests, BulkReviewTests, Item table

### Community 150 - "backup"
Cohesion: 0.17
Nodes (12): container_name, depends_on, entrypoint, environment, image, restart, volumes, DB_HOST (+4 more)

### Community 153 - "x-e2e-env"
Cohesion: 0.15
Nodes (13): x-e2e-env, AI_API_BASE, AI_API_KEY, AI_MODEL, ALLOWED_HOSTS, BACKEND_URL, CORS_ALLOWED_ORIGINS, DEBUG (+5 more)

### Community 154 - "UserSerializer"
Cohesion: 0.25
Nodes (6): UpdateProfileSerializer, Meta, UserSerializer, Meta, AssignUserTeamView, MeView

### Community 155 - "McpServerSerializer"
Cohesion: 0.24
Nodes (3): McpServerSerializer, Meta, waiting_for_review()

### Community 156 - "Team"
Cohesion: 0.31
Nodes (5): Team, Meta, TeamSerializer, Meta, TeamListCreateView

### Community 157 - "embed_server.py"
Cohesion: 0.16
Nodes (3): Command, load(), Handler

### Community 158 - "jobs"
Cohesion: 0.25
Nodes (8): runs-on, services, runs-on, runs-on, jobs, backend, containers, e2e

### Community 159 - "redis"
Cohesion: 0.33
Nodes (6): command, container_name, image, ports, volumes, redis

### Community 160 - "execute_action"
Cohesion: 0.23
Nodes (4): _as_result(), execute_action(), run_action(), ExecuteTests

### Community 161 - "webhooks.py"
Cohesion: 0.48
Nodes (3): _hmac_sha256(), _same(), verify_signature()

### Community 162 - "SlackUser"
Cohesion: 0.25
Nodes (3): SlackUser, Meta, SlackUserView

### Community 163 - "score"
Cohesion: 0.38
Nodes (4): score(), BenchmarkTests, BENCHMARKS_FOR(), search()

### Community 164 - "API"
Cohesion: 0.50
Nodes (3): Added 2026-12-17 (branch `fix/end-to-end`), API, MCP gateway

### Community 165 - "redis"
Cohesion: 0.40
Nodes (5): command, image, restart, volumes, redis

### Community 166 - "agent"
Cohesion: 0.25
Nodes (8): container_name, depends_on, standins, agent, worker, condition, container_name, depends_on

### Community 167 - "standins"
Cohesion: 0.25
Nodes (8): interval, retries, test, standins, build, command, healthcheck, volumes

### Community 170 - "ops_mcp/tests.py"
Cohesion: 0.17
Nodes (3): AllowlistTests, KubernetesTests, ServerTests

### Community 171 - "Runbook"
Cohesion: 0.12
Nodes (10): record_version_snapshot(), build_runbook_prompt_from_query(), generate_runbook_content(), Runbook, Meta, create_draft_from_action(), publish(), snapshot() (+2 more)

### Community 172 - "frontend"
Cohesion: 0.33
Nodes (6): NEXT_PUBLIC_API_URL, container_name, environment, ports, volumes, frontend

### Community 173 - "McpToolSerializer"
Cohesion: 0.47
Nodes (4): McpToolSerializer, Meta, ToolDetailView, ToolListView

### Community 175 - "RunbookVersion"
Cohesion: 0.22
Nodes (6): RunbookVersion, Meta, RunbookVersionSerializer, Meta, visible_runbooks(), RunbookVersionsView

### Community 176 - "e2e.sh"
Cohesion: 1.00
Nodes (3): dc(), e2e.sh script, up()

### Community 177 - "TestAlertView"
Cohesion: 0.25
Nodes (4): get_adapter(), SignatureTests, _ingest(), TestAlertView

### Community 178 - "web"
Cohesion: 0.67
Nodes (3): web, container_name, ports

## Knowledge Gaps
- **3 isolated node(s):** `PGPASSWORD`, `PGPASSWORD`, `PGPASSWORD`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1098 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **49 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Continue from here (2026-12-17, end of session 1)` connect `AgentRun` to `Runbook`, `Notice`, `_verify`, `Progress`, `executor.py`, `GuardTests`, `graph.py`, `AgentActionSerializer`?**
  _High betweenness centrality (0.200) - this node is a cross-community bridge._
- **Are the 46 inferred relationships involving `User` (e.g. with `RegisterSerializer` and `UpdateProfileSerializer`) actually correct?**
  _`User` has 46 INFERRED edges - model-reasoned connections that need verification._
- **What connects `PGPASSWORD`, `PGPASSWORD`, `PGPASSWORD` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `with` be split into smaller, more focused modules?**
  _Cohesion score 0.045328399629972246 - nodes in this community are weakly interconnected._
- **Why does `Proposal()` connect `Notice` to `Panel`, `connectors/page.tsx`, `AgentRun`, `ui.tsx`, `webhooks/page.tsx`?**
  _High betweenness centrality (0.198) - this node is a cross-community bridge._
- **Are the 38 inferred relationships involving `Organization` (e.g. with `RegisterSerializer` and `AccountTests`) actually correct?**
  _`Organization` has 38 INFERRED edges - model-reasoned connections that need verification._
- **Should `QueryLogSerializer` be split into smaller, more focused modules?**
  _Cohesion score 0.1471861471861472 - nodes in this community are weakly interconnected._