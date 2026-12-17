# Graph Report - AgentOPSYN  (2026-12-17)

## Corpus Check
- 248 files · ~109,629 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .rego 2, .woff2 2)

## Summary
- 2997 nodes · 7422 edges · 179 communities (134 shown, 45 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 593 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `e9006db3`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- with
- agent/views.py
- time
- ChatToolPermissionTests
- db
- BaseAdapter
- .ask
- Runbook
- AgentOPSYN
- Panel
- package.json
- UserManager
- django_apps
- compilerOptions
- Notice
- .ready_tool
- Progress
- AgentRun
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
- record
- CLAUDE.md
- uuid
- json
- ActionTestCase
- ci.yml
- client.py
- AccountTests
- record
- icons.tsx
- Known issues
- tools.py
- copilot-instructions.md
- service.py
- executor.py
- GuardTests
- accounts/serializers.py
- graph.py
- scenarios.spec.ts
- client.py
- webhooks.py
- ui.tsx
- approvals/views.py
- api.ts
- db
- frontend
- os
- llm.py
- User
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
- RepoNameTests
- Operations
- integrations/views.py
- APIKey
- Scene.tsx
- test_gateway.py
- heartbeat.py
- webhooks/page.tsx
- McpTool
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
- executor.py
- WorkerDownTests
- backend/views.py
- WebhookTests
- SlackCommandTests
- WebhookEndpoint
- backup
- db
- healthcheck
- web
- frontend
- oauth.py
- check-contrast.mjs
- worker
- steps
- embed_server.py
- APIView
- DocumentTests
- Slack app
- McpConnection
- environment
- verify_restore.sh
- AgentOPSYN for VS Code
- backup.sh
- restore.sh
- embedder
- compact_schema
- TitleLookupTests
- clean_citations
- RunbookVersion
- AlertIntakeTests
- embedder
- agent/tests.py
- backup
- HealthTests
- score
- x-e2e-env
- UserSerializer
- McpServerSerializer
- Team
- Handler
- QueryLog
- redis
- execute_action
- EvidenceFitTests
- SlackUser
- Continue from here (2026-12-17, end of session 1)
- API
- redis
- agent
- standins
- SignedWebhookView
- celery.py
- frontend
- page_on_call
- HasCustomHeader
- Command
- e2e.sh
- EndableJWTAuthentication
- web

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
- `Item table` --references--> `TeamTests`  [INFERRED]
  PROGRESS.md → backend/accounts/tests.py
- `Item table` --references--> `MemberTests`  [INFERRED]
  PROGRESS.md → backend/accounts/tests.py
- `Fixed on 2026-12-09` --references--> `_arguments()`  [INFERRED]
  docs/KNOWN_ISSUES.md → backend/agent/graph.py
- `Fixed on 2026-12-09` --references--> `_look_up_names()`  [INFERRED]
  docs/KNOWN_ISSUES.md → backend/agent/graph.py

## Import Cycles
- 2-file cycle: `backend/backend/__init__.py -> backend/backend/celery.py -> backend/backend/__init__.py`

## Communities (179 total, 45 thin omitted)

### Community 0 - "with"
Cohesion: 0.05
Nodes (46): environment, if, needs, runs-on, steps, env, REGISTRY, build_args (+38 more)

### Community 1 - "agent/views.py"
Cohesion: 0.07
Nodes (24): AgentRun, Meta, cancel(), AgentRunSerializer, Meta, QueryLogSerializer, Meta, RunActionSerializer (+16 more)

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

### Community 7 - "Runbook"
Cohesion: 0.12
Nodes (10): build_runbook_prompt_from_query(), generate_runbook_content(), Runbook, Meta, create_draft_from_action(), publish(), snapshot(), update_runbook() (+2 more)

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

### Community 17 - "AgentRun"
Cohesion: 0.10
Nodes (18): AgentStop, Migration, _checkpointer(), create_tables(), enqueue(), execute(), expire_permission_requests(), expire_queued() (+10 more)

### Community 18 - "gateway/views.py"
Cohesion: 0.08
Nodes (28): as_list(), Connector, AuditEntrySerializer, Meta, BulkReviewSerializer, BulkToolSerializer, CallbackSerializer, McpToolSerializer (+20 more)

### Community 19 - "frontend/README.md"
Cohesion: 0.50
Nodes (3): Deploy on Vercel, Getting Started, Learn More

### Community 28 - "ToolList.tsx"
Cohesion: 0.16
Nodes (12): Tool, Filter, FILTERS, matches(), Props, says(), STATUS, RISK (+4 more)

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

### Community 35 - "Decisions"
Cohesion: 0.29
Nodes (6): Adding a decision, Conflicts in the diagram, Decided by the owner, Decisions, Open questions, Set by the builder, approved by the owner on 2026-12-17 (D36)

### Community 36 - "Development"
Cohesion: 0.33
Nodes (6): Checks, Common problems, Daily commands, Development, First setup, Settings

### Community 37 - "record"
Cohesion: 0.10
Nodes (8): record(), anchor(), redact(), NeedsSignIn, disconnect(), review_tool(), AuditTests, AlertAccountView

### Community 39 - "uuid"
Cohesion: 0.07
Nodes (23): Migration, Migration, Migration, Migration, Migration, Migration, Migration, Migration (+15 more)

### Community 40 - "json"
Cohesion: 0.21
Nodes (5): _best_match(), _last_failure(), _wanted(), FailedCallRecoveryTests, Fixed on 2026-12-09

### Community 41 - "ActionTestCase"
Cohesion: 0.21
Nodes (4): ApproveTests, HonestResultTests, slow(), slow()

### Community 42 - "ci.yml"
Cohesion: 0.18
Nodes (10): runs-on, jobs, containers, name, on, pull_request, push, permissions (+2 more)

### Community 43 - "client.py"
Cohesion: 0.10
Nodes (7): check_url(), _GuardedBackend, _is_dev_host(), is_public_ip(), _LimitedStream, UnsafeAddress, AddressTests

### Community 44 - "AccountTests"
Cohesion: 0.10
Nodes (3): AccountTests, MemberTests, TeamTests

### Community 45 - "record"
Cohesion: 0.10
Nodes (9): _hash(), verify_chain(), Command, AuditEntry, Meta, McpOAuthClient, Meta, ConcurrencyTests (+1 more)

### Community 46 - "icons.tsx"
Cohesion: 0.10
Nodes (35): SignedInLayout(), SECTIONS, SettingsLayout(), AuthLayout(), NotFound(), AppShell(), isCurrent(), NAV (+27 more)

### Community 47 - "Known issues"
Cohesion: 0.15
Nodes (10): Accepted limits, Fixed earlier, Fixed on 2026-12-04, Fixed on 2026-12-08, Fixed on 2026-12-13, Fixed on 2026-12-14, Known issues, build_mcp() (+2 more)

### Community 48 - "tools.py"
Cohesion: 0.11
Nodes (19): _source_url(), choose(), closeness(), describe(), _clip(), _compact(), _dumps(), fit() (+11 more)

### Community 50 - "service.py"
Cohesion: 0.07
Nodes (20): _recheck_for_approval(), _tool_for(), NeedsApproval, NotAllowed, mark_needs_sign_in(), approval_problem(), call_tool(), log() (+12 more)

### Community 51 - "executor.py"
Cohesion: 0.15
Nodes (17): _actor(), _audit(), _begin(), _fail(), _final_failure(), _now(), recover_stuck_actions(), _resume_run() (+9 more)

### Community 52 - "GuardTests"
Cohesion: 0.11
Nodes (8): _choices(), keep_unchanged(), screen_arguments(), _source(), _walk(), _warning(), GuardTests, screen()

### Community 53 - "accounts/serializers.py"
Cohesion: 0.13
Nodes (7): Invite, hash_token(), InviteSerializer, Meta, RegisterSerializer, InviteListCreateView, RegisterView

### Community 54 - "graph.py"
Cohesion: 0.11
Nodes (29): _after_investigate(), answer(), approval(), _ask(), on_wait(), _ask_person(), ask_tools(), build() (+21 more)

### Community 55 - "scenarios.spec.ts"
Cohesion: 0.09
Nodes (20): description, devDependencies, @playwright/test@^1.58.0, name, private, API, Api, apiLogin() (+12 more)

### Community 56 - "client.py"
Cohesion: 0.11
Nodes (17): FakeGateway, call_tool(), work(), _leaf_errors(), _limit_result(), _list_all(), list_tools(), _session() (+9 more)

### Community 57 - "webhooks.py"
Cohesion: 0.36
Nodes (4): sign(), _hmac_sha256(), _same(), verify_signature()

### Community 58 - "ui.tsx"
Cohesion: 0.13
Nodes (26): data(), isReady(), Loaded, Metric(), OverviewPage(), Runbook, SERVER_STATUS, Step() (+18 more)

### Community 59 - "approvals/views.py"
Cohesion: 0.19
Nodes (7): AuditLog, Meta, AuditLogSerializer, Meta, AuditLogView, _risk_for(), _write_audit_log()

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
Cohesion: 0.14
Nodes (13): _runbooks_asked_for(), check_org_limits(), _check_run_limits(), complete(), _error_code(), is_configured(), LimitReached, _litellm() (+5 more)

### Community 65 - "User"
Cohesion: 0.09
Nodes (12): Organization, User, LlmUsage, Meta, RunStep, Meta, ToolRequest, Meta (+4 more)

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

### Community 70 - "get_adapter"
Cohesion: 0.24
Nodes (4): get_adapter(), _slack_answer_text(), SignatureTests, SlackAnswerTests

### Community 71 - "LlmTests"
Cohesion: 0.16
Nodes (3): LlmTests, ResultLineTests, line()

### Community 72 - "healthcheck"
Cohesion: 0.46
Nodes (8): healthcheck, healthcheck, interval, retries, start_period, test, timeout, healthcheck

### Community 73 - "integrations/views.py"
Cohesion: 0.13
Nodes (13): IsAdmin, IsAdminOrEngineer, RunbookSerializer, Meta, RunbookVersionSerializer, Meta, visible_runbooks(), _embed() (+5 more)

### Community 75 - "audit_anchor.py"
Cohesion: 0.18
Nodes (8): append(), _enabled(), _key(), _mac(), _path(), verify(), verify_all(), AnchorTests

### Community 76 - "actions.py"
Cohesion: 0.09
Nodes (23): create_jira_issue(), _deployment(), _earlier_templates(), _env(), get_deployment_status(), _jira_auth(), _k8s_request(), list_deployment_revisions() (+15 more)

### Community 77 - "vscode-extension/package.json"
Cohesion: 0.07
Nodes (26): activationEvents, default, description, type, default, description, type, categories (+18 more)

### Community 78 - "connectors/page.tsx"
Cohesion: 0.15
Nodes (25): ApprovalsPage(), asRunAction(), QueuedAction, ConnectorsPage(), FILTERS, Runbook, RunbooksPage(), SearchResult (+17 more)

### Community 83 - "standins.py"
Cohesion: 0.06
Nodes (18): FakeProvider, create_jira_issue(), get_deployment_status(), list_deployment_revisions(), main(), restart_deployment(), rollback_deployment(), _safe() (+10 more)

### Community 84 - "knowledge/views.py"
Cohesion: 0.12
Nodes (11): Embedding, Meta, EmbeddingSerializer, Meta, DocumentDetailView, DocumentListView, DocumentSerializer, _manual_documents() (+3 more)

### Community 85 - "SignInTests"
Cohesion: 0.14
Nodes (5): GatewayTestCase, BulkReviewTests, FirstSignInTests, SignInTests, decrypt_credential()

### Community 86 - "AlertTests"
Cohesion: 0.24
Nodes (4): is_alert(), start(), AlertTests, fake_opa()

### Community 87 - "RepoNameTests"
Cohesion: 0.21
Nodes (4): _fix_repos(), _logins(), _repo_match(), RepoNameTests

### Community 88 - "Operations"
Cohesion: 0.11
Nodes (19): Audit anchor, Backups and restore, Deploy and rollback, First production setup, GitHub Actions, Health and monitoring, Known gaps, Load, security, and recovery checks (+11 more)

### Community 89 - "integrations/views.py"
Cohesion: 0.15
Nodes (10): Event, Meta, EventSerializer, Meta, EventDetailView, EventListView, _ingest(), SlackUserDetailView (+2 more)

### Community 90 - "APIKey"
Cohesion: 0.16
Nodes (6): APIKey, APIKeySerializer, Meta, CreateAPIKeySerializer, APIKeyListCreateView, APIKeyAuthentication

### Community 91 - "Scene.tsx"
Cohesion: 0.16
Nodes (18): buildScene(), canvas2d(), cloudSprite(), CROSS, disc(), DOLPHIN, FLAP, GULL (+10 more)

### Community 92 - "test_gateway.py"
Cohesion: 0.33
Nodes (3): PolicyUnavailable, decide(), PolicyClientTests

### Community 93 - "heartbeat.py"
Cohesion: 0.32
Nodes (4): alive(), last_seen(), start(), loop()

### Community 94 - "webhooks/page.tsx"
Cohesion: 0.17
Nodes (12): addressOf(), API_BASE, DatadogPayload(), Endpoint, SlackLink, Source, sourceLabel(), SOURCES (+4 more)

### Community 95 - "McpTool"
Cohesion: 0.14
Nodes (11): IdentifyTests, SmallTextTests, UsableTool, ActionTestCase, RejectTests, Command, McpServer, Meta (+3 more)

### Community 96 - "hybrid_search"
Cohesion: 0.09
Nodes (12): hybrid_search(), _keyword_candidates(), keyword_search(), mmr_rerank(), reciprocal_rank_fusion(), _row(), _runbook_filter(), shannon_entropy() (+4 more)

### Community 97 - "agent"
Cohesion: 0.15
Nodes (13): build, command, container_name, env_file, environment, extra_hosts, volumes, environment (+5 more)

### Community 98 - "accounts/views.py"
Cohesion: 0.08
Nodes (12): end_access_token(), end_user_sessions(), ChangePasswordView, _check_password(), _clear_refresh_cookie(), LoginEmailThrottle, LoginView, LogoutView (+4 more)

### Community 99 - "integrations/tasks.py"
Cohesion: 0.16
Nodes (11): _asking(), exponential_backoff(), _finished_run(), normalize_and_embed(), _permission_text(), _post_slack(), post_slack_answer(), post_slack_channel_answer() (+3 more)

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
Cohesion: 0.17
Nodes (12): with, build-args, cache, cache-dependency-path, cache-from, cache-to, context, file (+4 more)

### Community 107 - "extension.js"
Cohesion: 0.25
Nodes (11): activate(), apiKey(), ask(), baseUrl(), escapeHtml(), FINAL, request(), showAnswer() (+3 more)

### Community 108 - "backend"
Cohesion: 0.18
Nodes (11): runs-on, services, env, image, options, ports, POSTGRES_DB, POSTGRES_PASSWORD (+3 more)

### Community 109 - "knowledge/tasks.py"
Cohesion: 0.10
Nodes (14): chunk_text(), extract_text_from_event(), simple_token_count(), chunk_and_embed(), get_model(), _load(), _load_in_background(), _mark() (+6 more)

### Community 111 - "services"
Cohesion: 0.11
Nodes (17): container_name, profiles, container_name, ports, container_name, profiles, container_name, container_name (+9 more)

### Community 112 - "executor.py"
Cohesion: 0.14
Nodes (17): ActionFailed, _as_json(), _as_result(), _before_state(), _call_check(), check_action(), _check_interval(), _check_later() (+9 more)

### Community 114 - "backend/views.py"
Cohesion: 0.24
Nodes (3): HealthCheckMiddleware, health(), ready()

### Community 117 - "WebhookEndpoint"
Cohesion: 0.15
Nodes (9): Integration, Meta, WebhookEndpoint, Meta, IntegrationSerializer, Meta, WebhookEndpointSerializer, Meta (+1 more)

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
Nodes (24): GatewayError, NeedsClientDetails, ServerUnavailable, client_metadata(), client_metadata_url(), discover(), _discover(), Discovery (+16 more)

### Community 125 - "check-contrast.mjs"
Cohesion: 0.22
Nodes (4): css, failures, luminance(), ratio()

### Community 126 - "worker"
Cohesion: 0.17
Nodes (16): environment, environment, environment, AUDIT_ANCHOR_DIR, EMBEDDING_URL, environment, worker, environment (+8 more)

### Community 127 - "steps"
Cohesion: 0.38
Nodes (7): steps, steps, steps, name, run, uses, working-directory

### Community 129 - "APIView"
Cohesion: 0.16
Nodes (8): _admins_left(), APIKeyRevokeView, InviteDetailView, MemberDetailView, MemberListView, MemberSerializer, Meta, ResetLinkView

### Community 130 - "DocumentTests"
Cohesion: 0.13
Nodes (4): DocumentTests, ManualIngestTests, RemoteModelTests, RequeueTests

### Community 131 - "Slack app"
Cohesion: 0.33
Nodes (6): 1. Create the app, 2. Link people, 3. What Slack sends, Not tested, Security notes, Slack app

### Community 132 - "McpConnection"
Cohesion: 0.15
Nodes (7): McpConnection, Meta, finish(), get_access_token(), _token_fields(), encrypt_credential(), get_fernet()

### Community 133 - "environment"
Cohesion: 0.40
Nodes (16): environment, AI_API_BASE, AI_API_KEY, AI_MODEL, ALLOWED_HOSTS, BACKEND_URL, CORS_ALLOWED_ORIGINS, DEBUG (+8 more)

### Community 135 - "AgentOPSYN for VS Code"
Cohesion: 0.50
Nodes (3): Develop, RunWISE for VS Code, Use it

### Community 142 - "embedder"
Cohesion: 0.29
Nodes (7): build, command, container_name, env_file, extra_hosts, volumes, embedder

### Community 143 - "compact_schema"
Cohesion: 0.14
Nodes (5): _arguments(), NullInputTests, _allow_null(), compact_schema(), _nullable()

### Community 144 - "TitleLookupTests"
Cohesion: 0.11
Nodes (9): _id_fields(), _search_for(), _takes_only_query(), _title_lookup(), _with_searches(), NameLookupTests, TitleLookupRunTests, read() (+1 more)

### Community 146 - "RunbookVersion"
Cohesion: 0.20
Nodes (4): RunbookVersion, Meta, RegenerateTests, VersionTests

### Community 147 - "AlertIntakeTests"
Cohesion: 0.10
Nodes (4): AlertIntakeTests, SlackReplyTaskTests, SlackUserAdminTests, WebhookEndpointTests

### Community 148 - "embedder"
Cohesion: 0.29
Nodes (7): build, command, env_file, image, restart, volumes, embedder

### Community 149 - "agent/tests.py"
Cohesion: 0.15
Nodes (6): AgentTestCase, ApprovalTests, KnowledgeSearchRunTests, TriageFailureTests, UsageTests, Item table

### Community 150 - "backup"
Cohesion: 0.17
Nodes (12): container_name, depends_on, entrypoint, environment, image, restart, volumes, DB_HOST (+4 more)

### Community 152 - "score"
Cohesion: 0.18
Nodes (7): score(), Command, hybrid(), keyword(), BenchmarkTests, BENCHMARKS_FOR(), search()

### Community 153 - "x-e2e-env"
Cohesion: 0.15
Nodes (13): x-e2e-env, AI_API_BASE, AI_API_KEY, AI_MODEL, ALLOWED_HOSTS, BACKEND_URL, CORS_ALLOWED_ORIGINS, DEBUG (+5 more)

### Community 154 - "UserSerializer"
Cohesion: 0.25
Nodes (6): UpdateProfileSerializer, Meta, UserSerializer, Meta, AssignUserTeamView, MeView

### Community 155 - "McpServerSerializer"
Cohesion: 0.22
Nodes (4): McpServerSerializer, Meta, connection_status(), waiting_for_review()

### Community 156 - "Team"
Cohesion: 0.31
Nodes (5): Team, Meta, TeamSerializer, Meta, TeamListCreateView

### Community 158 - "QueryLog"
Cohesion: 0.25
Nodes (3): QueryLog, DraftTests, RunbookTestCase

### Community 159 - "redis"
Cohesion: 0.33
Nodes (6): command, container_name, image, ports, volumes, redis

### Community 160 - "execute_action"
Cohesion: 0.25
Nodes (3): execute_action(), run_action(), ExecuteTests

### Community 162 - "SlackUser"
Cohesion: 0.25
Nodes (3): SlackUser, Meta, SlackUserView

### Community 163 - "Continue from here (2026-12-17, end of session 1)"
Cohesion: 0.15
Nodes (9): ran(), AgentActionSerializer, Meta, ActionDetailView, ActionStatusView, ApproveActionView, PendingActionsView, UndoActionView (+1 more)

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
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1090 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **45 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Continue from here (2026-12-17, end of session 1)` connect `Continue from here (2026-12-17, end of session 1)` to `agent/views.py`, `Runbook`, `Notice`, `executor.py`, `Progress`, `executor.py`, `GuardTests`, `graph.py`?**
  _High betweenness centrality (0.174) - this node is a cross-community bridge._
- **Are the 46 inferred relationships involving `User` (e.g. with `RegisterSerializer` and `UpdateProfileSerializer`) actually correct?**
  _`User` has 46 INFERRED edges - model-reasoned connections that need verification._
- **What connects `PGPASSWORD`, `PGPASSWORD`, `PGPASSWORD` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `with` be split into smaller, more focused modules?**
  _Cohesion score 0.045328399629972246 - nodes in this community are weakly interconnected._
- **Why does `Proposal()` connect `Notice` to `Continue from here (2026-12-17, end of session 1)`, `Panel`, `connectors/page.tsx`, `ui.tsx`, `webhooks/page.tsx`?**
  _High betweenness centrality (0.173) - this node is a cross-community bridge._
- **Are the 38 inferred relationships involving `Organization` (e.g. with `RegisterSerializer` and `AccountTests`) actually correct?**
  _`Organization` has 38 INFERRED edges - model-reasoned connections that need verification._
- **Should `agent/views.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07315233785822021 - nodes in this community are weakly interconnected._