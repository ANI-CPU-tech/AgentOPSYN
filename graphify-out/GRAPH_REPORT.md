# Graph Report - AgentOPSYN  (2026-12-17)

## Corpus Check
- 252 files · ~112,645 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 16 file(s) not represented in the graph (top: (none) 8, .rego 2, .woff2 2)

## Summary
- 3073 nodes · 7495 edges · 177 communities (135 shown, 42 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 562 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `e146a6ad`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- with
- QueryLogSerializer
- services
- ChatToolPermissionTests
- db
- BaseAdapter
- .ask
- TitleLookupTests
- AgentOPSYN
- Panel
- package.json
- check_url
- django_apps
- compilerOptions
- Notice
- .ready_tool
- Progress
- integrations/views.py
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
- requests
- CLAUDE.md
- uuid
- Fixed on 2026-12-09
- get_model
- ci.yml
- executor.py
- AccountTests
- service.py
- icons.tsx
- Known issues
- McpTool
- copilot-instructions.md
- client.py
- .make_action
- GuardTests
- KubernetesTests
- graph.py
- scenarios.spec.ts
- record
- audit_anchor.py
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
- undo_action
- LlmTests
- healthcheck
- Runbook
- observability.py
- net.py
- actions.py
- vscode-extension/package.json
- connectors/page.tsx
- frontend/AGENTS.md
- lock.sh
- standins.py
- SignInTests
- AlertTests
- .run_with
- Operations
- SlackCommandTests
- APIKey
- Scene.tsx
- server.py
- webhooks/page.tsx
- McpTool
- retriever.py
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
- Event
- EmbeddingTaskTests
- services
- WorkerDownTests
- IsAdmin
- SlackCommandTests
- time
- backup
- db
- healthcheck
- web
- frontend
- oauth.py
- execute_action
- check-contrast.mjs
- worker
- steps
- Invite
- json
- .get_server
- Slack app
- GatewayError
- environment
- verify_restore.sh
- AgentOPSYN for VS Code
- backup.sh
- restore.sh
- embedder
- FakeProvider
- RepoNameTests
- call_tool
- ToolList.tsx
- _ingest
- embedder
- .api
- backup
- HealthTests
- UserSerializer
- x-e2e-env
- MemberTests
- McpServerSerializer
- heartbeat.py
- webhooks.py
- jobs
- redis
- WebhookTests
- Team
- _evidence
- DocumentTests
- prod-check.sh
- redis
- agent
- standins
- TeamTests
- UserManager
- ops_mcp/tests.py
- clean_citations
- frontend
- Command
- build_mcp
- e2e.sh
- web

## God Nodes (most connected - your core abstractions)
1. `User` - 67 edges
2. `said()` - 61 edges
3. `Notice()` - 58 edges
4. `Organization` - 57 edges
5. `buttonClass()` - 56 edges
6. `errorText()` - 52 edges
7. `AgentRun` - 51 edges
8. `McpTool` - 47 edges
9. `Item table` - 45 edges
10. `GatewayError` - 41 edges

## Surprising Connections (you probably didn't know these)
- `Needs the owner` --references--> `Integration`  [INFERRED]
  PROGRESS.md → backend/integrations/models.py
- `Code map` --references--> `_read()`  [INFERRED]
  AGENTS.md → backend/agent/graph.py
- `Item table` --references--> `MemberTests`  [INFERRED]
  PROGRESS.md → backend/accounts/tests.py
- `Item table` --references--> `TeamTests`  [INFERRED]
  PROGRESS.md → backend/accounts/tests.py
- `Item table` --references--> `ConversationTests`  [INFERRED]
  PROGRESS.md → backend/agent/tests.py

## Import Cycles
- 2-file cycle: `backend/backend/__init__.py -> backend/backend/celery.py -> backend/backend/__init__.py`

## Communities (177 total, 42 thin omitted)

### Community 0 - "with"
Cohesion: 0.05
Nodes (46): environment, if, needs, runs-on, steps, env, REGISTRY, build_args (+38 more)

### Community 1 - "QueryLogSerializer"
Cohesion: 0.10
Nodes (13): QueryLogSerializer, Meta, CancelQueryView, _error(), GenerateRunbookFromQueryView, _own_queries(), QueryDetailView, QueryHistoryView (+5 more)

### Community 2 - "services"
Cohesion: 0.06
Nodes (45): depends_on, env_file, environment, standins, profiles, AI_API_BASE, AI_API_KEY, AI_MODEL (+37 more)

### Community 4 - "db"
Cohesion: 0.20
Nodes (10): container_name, environment, image, ports, restart, volumes, POSTGRES_DB, POSTGRES_PASSWORD (+2 more)

### Community 5 - "BaseAdapter"
Cohesion: 0.09
Nodes (6): BaseAdapter, DatadogAdapter, GitHubAdapter, JiraAdapter, NotionAdapter, SlackAdapter

### Community 6 - ".ask"
Cohesion: 0.09
Nodes (5): LimitReached, ConversationTests, InjectionTests, QuestionTests, said()

### Community 7 - "TitleLookupTests"
Cohesion: 0.11
Nodes (9): _id_fields(), _search_for(), _takes_only_query(), _title_lookup(), _with_searches(), NameLookupTests, TitleLookupRunTests, read() (+1 more)

### Community 8 - "AgentOPSYN"
Cohesion: 0.22
Nodes (9): Connect tools (MCP), Contribution, Notes, Project docs, RunWISE, Slack and VS Code, Start, Status (+1 more)

### Community 9 - "Panel"
Cohesion: 0.16
Nodes (50): ConnectorCallbackPage(), PageError(), Runbook, RunbookPage(), Version, ApiKey, ApiKeysPage(), Doc (+42 more)

### Community 10 - "package.json"
Cohesion: 0.05
Nodes (44): eslintConfig, dependencies, next@16.5.0, react@19.2.4, react-dom@19.2.4, devDependencies, eslint@^9, eslint-config-next@16.5.0 (+36 more)

### Community 11 - "check_url"
Cohesion: 0.13
Nodes (10): ServerUnavailable, check_url(), is_public_ip(), discover(), _discover(), Discovery, _get_model(), _resource_matches() (+2 more)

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
Cohesion: 0.14
Nodes (14): Checked on 2026-12-08 (Docker, owner's machine), Checked on 2026-12-13 (Docker, owner's machine), Continue from here, End-to-end fix (branch `fix/end-to-end`, started 2026-12-17), Keep this file true, Needs the owner, Open questions, Phase 0 results (+6 more)

### Community 17 - "integrations/views.py"
Cohesion: 0.07
Nodes (28): AgentRun, Meta, QueryLog, RunStep, Meta, ToolRequest, Meta, cancel() (+20 more)

### Community 18 - "gateway/views.py"
Cohesion: 0.07
Nodes (26): as_list(), Connector, AuditEntrySerializer, Meta, BulkReviewSerializer, BulkToolSerializer, CallbackSerializer, McpToolSerializer (+18 more)

### Community 19 - "frontend/README.md"
Cohesion: 0.50
Nodes (3): Deploy on Vercel, Getting Started, Learn More

### Community 28 - "runbooks/views.py"
Cohesion: 0.15
Nodes (12): IsAdminOrEngineer, RunbookSerializer, Meta, RunbookVersionSerializer, Meta, visible_runbooks(), _embed(), RunbookDetailView (+4 more)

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

### Community 34 - "README.md"
Cohesion: 0.20
Nodes (4): Added 2026-12-17 (branch `fix/end-to-end`), API, MCP gateway, Gemini CLI

### Community 35 - "Decisions"
Cohesion: 0.29
Nodes (6): Adding a decision, Conflicts in the diagram, Decided by the owner, Decisions, Open questions, Set by the builder, approved by the owner on 2026-12-17 (D36)

### Community 36 - "Development"
Cohesion: 0.22
Nodes (9): Checks, Common problems, Daily commands, Development, End-to-end run (Phase 7), First setup, Production file behind HTTPS (6.5), Search model service (6.2) (+1 more)

### Community 37 - "requests"
Cohesion: 0.12
Nodes (3): HealthCheckMiddleware, health(), ready()

### Community 39 - "uuid"
Cohesion: 0.06
Nodes (25): Migration, Migration, Migration, Migration, Migration, Migration, Migration, Migration (+17 more)

### Community 40 - "Fixed on 2026-12-09"
Cohesion: 0.15
Nodes (5): FailedCallRecoveryTests, NullInputTests, _clip(), _compact(), compact_schema()

### Community 41 - "get_model"
Cohesion: 0.19
Nodes (6): get_model(), _load(), _load_in_background(), ModelNotReady, RemoteModel, find_duplicate()

### Community 42 - "ci.yml"
Cohesion: 0.25
Nodes (7): name, on, pull_request, push, permissions, contents, branches

### Community 43 - "executor.py"
Cohesion: 0.14
Nodes (18): ActionFailed, _actor(), _as_json(), _as_result(), _before_state(), _call_check(), check_action(), _check_interval() (+10 more)

### Community 45 - "service.py"
Cohesion: 0.11
Nodes (12): _recheck_for_approval(), _tool_for(), NeedsApproval, PolicyUnavailable, mark_needs_sign_in(), decide(), connection_status(), count_tools() (+4 more)

### Community 46 - "icons.tsx"
Cohesion: 0.10
Nodes (35): SignedInLayout(), SECTIONS, SettingsLayout(), AuthLayout(), NotFound(), AppShell(), isCurrent(), NAV (+27 more)

### Community 47 - "Known issues"
Cohesion: 0.14
Nodes (15): choose(), closeness(), describe(), _tool_vector(), cosine_similarity(), encode_query(), Accepted limits, Fixed earlier (+7 more)

### Community 48 - "McpTool"
Cohesion: 0.10
Nodes (13): EvidenceFitTests, _allow_null(), _dumps(), fit(), _fit_json(), _fit_text(), _main_list(), _matches() (+5 more)

### Community 50 - "client.py"
Cohesion: 0.15
Nodes (13): FakeGateway, call_tool(), work(), _leaf_errors(), _limit_result(), _list_all(), list_tools(), _session() (+5 more)

### Community 51 - ".make_action"
Cohesion: 0.14
Nodes (7): _retry_safe(), ActionTestCase, ApproveTests, HonestResultTests, slow(), slow(), RejectTests

### Community 52 - "GuardTests"
Cohesion: 0.11
Nodes (8): _choices(), keep_unchanged(), screen_arguments(), _source(), _walk(), _warning(), GuardTests, screen()

### Community 53 - "KubernetesTests"
Cohesion: 0.26
Nodes (4): list_deployment_revisions(), _rolled_out(), _status_from(), KubernetesTests

### Community 54 - "graph.py"
Cohesion: 0.11
Nodes (25): _after_investigate(), answer(), approval(), _ask(), on_wait(), _ask_person(), ask_tools(), build() (+17 more)

### Community 55 - "scenarios.spec.ts"
Cohesion: 0.08
Nodes (23): description, devDependencies, @playwright/test@^1.58.0, name, private, API, Api, apiLogin() (+15 more)

### Community 56 - "record"
Cohesion: 0.12
Nodes (10): _hash(), record(), anchor(), redact(), verify_chain(), suggested_tier(), sync_tools(), run_together() (+2 more)

### Community 57 - "audit_anchor.py"
Cohesion: 0.08
Nodes (12): append(), _enabled(), _key(), _mac(), _path(), verify(), verify_all(), Command (+4 more)

### Community 58 - "ui.tsx"
Cohesion: 0.13
Nodes (26): data(), isReady(), Loaded, Metric(), OverviewPage(), Runbook, SERVER_STATUS, Step() (+18 more)

### Community 59 - "AgentActionSerializer"
Cohesion: 0.09
Nodes (17): AgentAction, Meta, AuditLog, Meta, AgentActionSerializer, Meta, AuditLogSerializer, Meta (+9 more)

### Community 60 - "api.ts"
Cohesion: 0.11
Nodes (26): nextConfig, AccountPage(), MODES, ResetForm(), ResetPage(), EyeIcon, EyeOffIcon, KeyIcon (+18 more)

### Community 61 - "db"
Cohesion: 0.19
Nodes (17): depends_on, condition, db, opa, redis, depends_on, condition, condition (+9 more)

### Community 62 - "frontend"
Cohesion: 0.20
Nodes (10): NEXT_PUBLIC_API_URL, build, container_name, depends_on, environment, ports, stdin_open, tty (+2 more)

### Community 64 - "llm.py"
Cohesion: 0.12
Nodes (14): AgentStop, check_org_limits(), _check_run_limits(), complete(), _error_code(), is_configured(), _litellm(), _refusal() (+6 more)

### Community 65 - "agent/tests.py"
Cohesion: 0.10
Nodes (11): Organization, User, AuditEntry, Meta, McpConnection, Meta, OAuthState, ToolGrant (+3 more)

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

### Community 70 - "undo_action"
Cohesion: 0.14
Nodes (16): _audit(), _fail(), _final_failure(), _now(), page_on_call(), ran(), recover_stuck_actions(), _resume_run() (+8 more)

### Community 71 - "LlmTests"
Cohesion: 0.16
Nodes (3): LlmTests, ResultLineTests, line()

### Community 72 - "healthcheck"
Cohesion: 0.46
Nodes (8): healthcheck, healthcheck, interval, retries, start_period, test, timeout, healthcheck

### Community 73 - "Runbook"
Cohesion: 0.07
Nodes (16): build_runbook_prompt_from_query(), generate_runbook_content(), Runbook, Meta, RunbookVersion, Meta, create_draft_from_action(), publish() (+8 more)

### Community 75 - "net.py"
Cohesion: 0.11
Nodes (6): _GuardedBackend, GuardedTransport, _is_dev_host(), _LimitedStream, make_client(), timeout_seconds()

### Community 76 - "actions.py"
Cohesion: 0.15
Nodes (17): create_jira_issue(), _deployment(), _earlier_templates(), _env(), get_deployment_status(), _jira_auth(), _k8s_request(), OpsError (+9 more)

### Community 77 - "vscode-extension/package.json"
Cohesion: 0.07
Nodes (26): activationEvents, default, description, type, default, description, type, categories (+18 more)

### Community 78 - "connectors/page.tsx"
Cohesion: 0.15
Nodes (25): ApprovalsPage(), asRunAction(), QueuedAction, ConnectorsPage(), FILTERS, Runbook, RunbooksPage(), SearchResult (+17 more)

### Community 83 - "standins.py"
Cohesion: 0.13
Nodes (8): calls(), chat(), embed(), health(), _question(), _reply(), _tool(), vector()

### Community 85 - "SignInTests"
Cohesion: 0.13
Nodes (4): GatewayTestCase, BulkReviewTests, FirstSignInTests, SignInTests

### Community 86 - "AlertTests"
Cohesion: 0.24
Nodes (4): is_alert(), start(), AlertTests, fake_opa()

### Community 87 - ".run_with"
Cohesion: 0.13
Nodes (6): _checkpointer(), execute(), _lock(), PrivacyTests, RestartTests, stop_then_read()

### Community 88 - "Operations"
Cohesion: 0.11
Nodes (19): Audit anchor, Backups and restore, Deploy and rollback, First production setup, GitHub Actions, Health and monitoring, Known gaps, Load, security, and recovery checks (+11 more)

### Community 89 - "SlackCommandTests"
Cohesion: 0.08
Nodes (11): SlackUser, Meta, EventSerializer, Meta, SlackCommandTests, EventDetailView, EventListView, SignedWebhookView (+3 more)

### Community 90 - "APIKey"
Cohesion: 0.16
Nodes (6): APIKey, APIKeySerializer, Meta, CreateAPIKeySerializer, APIKeyListCreateView, APIKeyAuthentication

### Community 91 - "Scene.tsx"
Cohesion: 0.16
Nodes (18): buildScene(), canvas2d(), cloudSprite(), CROSS, disc(), DOLPHIN, FLAP, GULL (+10 more)

### Community 93 - "server.py"
Cohesion: 0.30
Nodes (9): create_jira_issue(), get_deployment_status(), list_deployment_revisions(), main(), restart_deployment(), rollback_deployment(), _safe(), scale_deployment() (+1 more)

### Community 94 - "webhooks/page.tsx"
Cohesion: 0.17
Nodes (12): addressOf(), API_BASE, DatadogPayload(), Endpoint, SlackLink, Source, sourceLabel(), SOURCES (+4 more)

### Community 95 - "McpTool"
Cohesion: 0.16
Nodes (9): IdentifyTests, SmallTextTests, UsableTool, Command, McpServer, Meta, McpTool, Meta (+1 more)

### Community 96 - "retriever.py"
Cohesion: 0.09
Nodes (12): hybrid_search(), _keyword_candidates(), keyword_search(), mmr_rerank(), reciprocal_rank_fusion(), _row(), _runbook_filter(), shannon_entropy() (+4 more)

### Community 97 - "agent"
Cohesion: 0.15
Nodes (13): build, command, container_name, env_file, environment, extra_hosts, volumes, environment (+5 more)

### Community 98 - "accounts/views.py"
Cohesion: 0.06
Nodes (14): end_access_token(), end_user_sessions(), EndableJWTAuthentication, ChangePasswordView, _check_password(), _clear_refresh_cookie(), HasCustomHeader, LoginEmailThrottle (+6 more)

### Community 99 - "integrations/tasks.py"
Cohesion: 0.12
Nodes (12): _start_heartbeat(), _asking(), exponential_backoff(), _finished_run(), normalize_and_embed(), _permission_text(), _post_slack(), post_slack_answer() (+4 more)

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

### Community 109 - "Event"
Cohesion: 0.06
Nodes (26): Event, Meta, Integration, Meta, IntegrationSerializer, Meta, chunk_text(), extract_text_from_event() (+18 more)

### Community 111 - "services"
Cohesion: 0.11
Nodes (17): container_name, profiles, container_name, ports, container_name, profiles, container_name, container_name (+9 more)

### Community 113 - "WorkerDownTests"
Cohesion: 0.35
Nodes (3): beat(), loop(), WorkerDownTests

### Community 115 - "IsAdmin"
Cohesion: 0.13
Nodes (9): IsAdmin, _admins_left(), APIKeyRevokeView, InviteDetailView, MemberDetailView, MemberListView, MemberSerializer, Meta (+1 more)

### Community 116 - "SlackCommandTests"
Cohesion: 0.08
Nodes (9): WebhookEndpoint, Meta, WebhookEndpointSerializer, Meta, AlertIntakeTests, SlackReplyTaskTests, SlackUserAdminTests, WebhookEndpointTests (+1 more)

### Community 117 - "time"
Cohesion: 0.15
Nodes (6): main(), main(), one(), percentile(), call(), main()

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
Cohesion: 0.08
Nodes (24): NeedsClientDetails, NeedsSignIn, McpOAuthClient, Meta, client_metadata(), client_metadata_url(), finish(), get_access_token() (+16 more)

### Community 124 - "execute_action"
Cohesion: 0.21
Nodes (4): _begin(), execute_action(), run_action(), ExecuteTests

### Community 125 - "check-contrast.mjs"
Cohesion: 0.22
Nodes (4): css, failures, luminance(), ratio()

### Community 126 - "worker"
Cohesion: 0.17
Nodes (16): environment, environment, environment, AUDIT_ANCHOR_DIR, EMBEDDING_URL, environment, worker, environment (+8 more)

### Community 127 - "steps"
Cohesion: 0.36
Nodes (9): steps, steps, steps, steps, if, name, run, uses (+1 more)

### Community 128 - "Invite"
Cohesion: 0.14
Nodes (7): Invite, hash_token(), InviteSerializer, Meta, RegisterSerializer, InviteListCreateView, RegisterView

### Community 129 - "json"
Cohesion: 0.16
Nodes (9): _arguments(), _best_match(), _call_key(), _fix_repos(), investigate(), _last_failure(), _source_url(), _wanted() (+1 more)

### Community 130 - ".get_server"
Cohesion: 0.17
Nodes (5): NotAllowed, disconnect(), AlertAccountView, ConnectionView, ServerDetailView

### Community 131 - "Slack app"
Cohesion: 0.33
Nodes (6): 1. Create the app, 2. Link people, 3. What Slack sends, Not tested, Security notes, Slack app

### Community 132 - "GatewayError"
Cohesion: 0.17
Nodes (6): GatewayError, UnsafeAddress, pick_auth_method(), save_manual_client(), review_tool(), ServerListView

### Community 133 - "environment"
Cohesion: 0.40
Nodes (16): environment, AI_API_BASE, AI_API_KEY, AI_MODEL, ALLOWED_HOSTS, BACKEND_URL, CORS_ALLOWED_ORIGINS, DEBUG (+8 more)

### Community 135 - "AgentOPSYN for VS Code"
Cohesion: 0.50
Nodes (3): Develop, RunWISE for VS Code, Use it

### Community 142 - "embedder"
Cohesion: 0.29
Nodes (7): build, command, container_name, env_file, extra_hosts, volumes, embedder

### Community 145 - "call_tool"
Cohesion: 0.14
Nodes (7): approval_problem(), call_tool(), log(), check_arguments(), _listing_for(), undo_problem(), Open

### Community 146 - "ToolList.tsx"
Cohesion: 0.16
Nodes (12): Tool, Filter, FILTERS, matches(), Props, says(), STATUS, RISK (+4 more)

### Community 147 - "_ingest"
Cohesion: 0.18
Nodes (5): get_adapter(), _slack_answer_text(), SignatureTests, SlackAnswerTests, _ingest()

### Community 148 - "embedder"
Cohesion: 0.29
Nodes (7): build, command, env_file, image, restart, volumes, embedder

### Community 149 - ".api"
Cohesion: 0.16
Nodes (6): AgentTestCase, ApprovalTests, KnowledgeSearchRunTests, TriageFailureTests, UsageTests, Item table

### Community 150 - "backup"
Cohesion: 0.17
Nodes (12): container_name, depends_on, entrypoint, environment, image, restart, volumes, DB_HOST (+4 more)

### Community 152 - "UserSerializer"
Cohesion: 0.25
Nodes (6): UpdateProfileSerializer, Meta, UserSerializer, Meta, AssignUserTeamView, MeView

### Community 153 - "x-e2e-env"
Cohesion: 0.15
Nodes (13): x-e2e-env, AI_API_BASE, AI_API_KEY, AI_MODEL, ALLOWED_HOSTS, BACKEND_URL, CORS_ALLOWED_ORIGINS, DEBUG (+5 more)

### Community 155 - "McpServerSerializer"
Cohesion: 0.24
Nodes (3): McpServerSerializer, Meta, waiting_for_review()

### Community 156 - "heartbeat.py"
Cohesion: 0.24
Nodes (4): alive(), last_seen(), start(), waiting_for()

### Community 157 - "webhooks.py"
Cohesion: 0.31
Nodes (4): sign(), _hmac_sha256(), _same(), verify_signature()

### Community 158 - "jobs"
Cohesion: 0.25
Nodes (8): runs-on, services, runs-on, runs-on, jobs, backend, containers, e2e

### Community 159 - "redis"
Cohesion: 0.33
Nodes (6): command, container_name, image, ports, volumes, redis

### Community 161 - "Team"
Cohesion: 0.31
Nodes (5): Team, Meta, TeamSerializer, Meta, TeamListCreateView

### Community 162 - "_evidence"
Cohesion: 0.33
Nodes (4): _data(), _earlier_turns(), _evidence(), _question()

### Community 163 - "DocumentTests"
Cohesion: 0.07
Nodes (10): score(), Command, hybrid(), keyword(), BenchmarkTests, BENCHMARKS_FOR(), search(), DocumentTests (+2 more)

### Community 164 - "prod-check.sh"
Cohesion: 0.52
Nodes (5): check(), dc(), settings(), prod-check.sh script, up()

### Community 165 - "redis"
Cohesion: 0.40
Nodes (5): command, image, restart, volumes, redis

### Community 166 - "agent"
Cohesion: 0.25
Nodes (8): container_name, depends_on, standins, agent, worker, condition, container_name, depends_on

### Community 167 - "standins"
Cohesion: 0.25
Nodes (8): interval, retries, test, standins, build, command, healthcheck, volumes

### Community 172 - "frontend"
Cohesion: 0.33
Nodes (6): NEXT_PUBLIC_API_URL, container_name, environment, ports, volumes, frontend

### Community 176 - "e2e.sh"
Cohesion: 1.00
Nodes (3): dc(), e2e.sh script, up()

### Community 178 - "web"
Cohesion: 0.67
Nodes (3): web, container_name, ports

## Knowledge Gaps
- **3 isolated node(s):** `PGPASSWORD`, `PGPASSWORD`, `PGPASSWORD`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1129 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **42 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Continue from here (2026-12-17, end of session 1)` connect `undo_action` to `Runbook`, `executor.py`, `Notice`, `Progress`, `integrations/views.py`, `GuardTests`, `graph.py`?**
  _High betweenness centrality (0.206) - this node is a cross-community bridge._
- **Are the 45 inferred relationships involving `User` (e.g. with `RegisterSerializer` and `UpdateProfileSerializer`) actually correct?**
  _`User` has 45 INFERRED edges - model-reasoned connections that need verification._
- **What connects `PGPASSWORD`, `PGPASSWORD`, `PGPASSWORD` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `with` be split into smaller, more focused modules?**
  _Cohesion score 0.045328399629972246 - nodes in this community are weakly interconnected._
- **Why does `Proposal()` connect `Notice` to `undo_action`, `Panel`, `connectors/page.tsx`, `ui.tsx`, `webhooks/page.tsx`?**
  _High betweenness centrality (0.203) - this node is a cross-community bridge._
- **Are the 37 inferred relationships involving `Organization` (e.g. with `RegisterSerializer` and `AccountTests`) actually correct?**
  _`Organization` has 37 INFERRED edges - model-reasoned connections that need verification._
- **Should `QueryLogSerializer` be split into smaller, more focused modules?**
  _Cohesion score 0.10114942528735632 - nodes in this community are weakly interconnected._