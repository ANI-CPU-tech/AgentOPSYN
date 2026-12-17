# Graph Report - AgentOPSYN  (2026-12-17)

## Corpus Check
- 249 files · ~111,415 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 7, .rego 2, .woff2 2)

## Summary
- 3017 nodes · 7423 edges · 158 communities (120 shown, 38 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 562 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `7c287024`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- with
- QueryLogSerializer
- encrypt_credential
- ChatToolPermissionTests
- db
- BaseAdapter
- .ask
- TitleLookupTests
- AgentOPSYN
- Panel
- package.json
- test_gateway.py
- django_apps
- compilerOptions
- Notice
- .ready_tool
- Progress
- AgentRun
- gateway/views.py
- frontend/README.md
- postcss.config.mjs
- api.ts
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
- guard.py
- AccountTests
- service.py
- icons.tsx
- Known issues
- McpTool
- copilot-instructions.md
- client.py
- executor.py
- GuardTests
- KubernetesTests
- graph.py
- scenarios.spec.ts
- GatewayView
- audit_anchor.py
- dashboard/page.tsx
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
- catalog.py
- LlmTests
- healthcheck
- Runbook
- observability.py
- OAuthState
- actions.py
- vscode-extension/package.json
- Panel
- frontend/AGENTS.md
- lock.sh
- standins.py
- SignInTests
- AlertTests
- Command
- Operations
- integrations/views.py
- integrations/authentication.py
- Scene.tsx
- server.py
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
- Event
- EmbeddingTaskTests
- services
- WorkerDownTests
- SlackCommandTests
- backup
- db
- healthcheck
- web
- frontend
- oauth.py
- retriever.py
- check-contrast.mjs
- worker
- steps
- ManualIngestTests
- Slack app
- environment
- verify_restore.sh
- AgentOPSYN for VS Code
- backup.sh
- restore.sh
- embedder
- RepoNameTests
- EmbeddedSearchTests
- embedder
- .api
- backup
- HealthTests
- x-e2e-env
- McpServerSerializer
- embed_server.py
- jobs
- redis
- score
- redis
- agent
- standins
- ops_mcp/tests.py
- runbooks/tasks.py
- frontend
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
- `Fixed on 2026-12-09` --references--> `grant_for()`  [INFERRED]
  docs/KNOWN_ISSUES.md → backend/gateway/service.py
- `Fixed on 2026-12-09` --references--> `_listing_for()`  [INFERRED]
  docs/KNOWN_ISSUES.md → backend/gateway/service.py
- `Item table` --references--> `_listing_for()`  [INFERRED]
  PROGRESS.md → backend/gateway/service.py

## Import Cycles
- 2-file cycle: `backend/backend/__init__.py -> backend/backend/celery.py -> backend/backend/__init__.py`

## Communities (158 total, 38 thin omitted)

### Community 0 - "with"
Cohesion: 0.05
Nodes (46): environment, if, needs, runs-on, steps, env, REGISTRY, build_args (+38 more)

### Community 1 - "QueryLogSerializer"
Cohesion: 0.06
Nodes (19): alive(), last_seen(), AgentRunSerializer, Meta, QueryLogSerializer, Meta, RunActionSerializer, ToolRequestSerializer (+11 more)

### Community 2 - "encrypt_credential"
Cohesion: 0.12
Nodes (11): McpConnection, Meta, finish(), get_access_token(), _token_fields(), ConcurrencyTests, run_together(), task() (+3 more)

### Community 4 - "db"
Cohesion: 0.20
Nodes (10): container_name, environment, image, ports, restart, volumes, POSTGRES_DB, POSTGRES_PASSWORD (+2 more)

### Community 5 - "BaseAdapter"
Cohesion: 0.09
Nodes (6): BaseAdapter, DatadogAdapter, GitHubAdapter, JiraAdapter, NotionAdapter, SlackAdapter

### Community 6 - ".ask"
Cohesion: 0.07
Nodes (7): ConversationTests, InjectionTests, PrivacyTests, QuestionTests, RestartTests, stop_then_read(), said()

### Community 7 - "TitleLookupTests"
Cohesion: 0.15
Nodes (7): _id_fields(), _search_for(), _takes_only_query(), _title_lookup(), _with_searches(), TitleLookupRunTests, TitleLookupTests

### Community 8 - "AgentOPSYN"
Cohesion: 0.22
Nodes (9): Connect tools (MCP), Contribution, Notes, Project docs, RunWISE, Slack and VS Code, Start, Status (+1 more)

### Community 9 - "Panel"
Cohesion: 0.12
Nodes (48): ConnectorCallbackPage(), Runbook, RunbookPage(), Version, FILTERS, Runbook, RunbooksPage(), SearchResult (+40 more)

### Community 10 - "package.json"
Cohesion: 0.05
Nodes (45): eslintConfig, dependencies, next@16.5.0, react@19.2.4, react-dom@19.2.4, devDependencies, eslint@^9, eslint-config-next@16.5.0 (+37 more)

### Community 11 - "test_gateway.py"
Cohesion: 0.22
Nodes (4): PolicyUnavailable, decide(), AddressTests, PolicyClientTests

### Community 12 - "django_apps"
Cohesion: 0.09
Nodes (7): AccountsConfig, AgentConfig, ApprovalsConfig, GatewayConfig, IntegrationsConfig, KnowledgeConfig, RunbooksConfig

### Community 13 - "compilerOptions"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 14 - "Notice"
Cohesion: 0.09
Nodes (41): b, AgentChat(), chatOf(), EXAMPLES, merge(), ReadyServer, AlertIcon, ExternalIcon (+33 more)

### Community 16 - "Progress"
Cohesion: 0.14
Nodes (14): Checked on 2026-12-08 (Docker, owner's machine), Checked on 2026-12-13 (Docker, owner's machine), Continue from here, End-to-end fix (branch `fix/end-to-end`, started 2026-12-17), Keep this file true, Needs the owner, Open questions, Phase 0 results (+6 more)

### Community 17 - "AgentRun"
Cohesion: 0.11
Nodes (19): Migration, AgentRun, Meta, cancel(), _checkpointer(), create_tables(), enqueue(), execute() (+11 more)

### Community 18 - "gateway/views.py"
Cohesion: 0.09
Nodes (18): _hash(), verify_chain(), Command, AuditEntry, Meta, AuditEntrySerializer, Meta, BulkReviewSerializer (+10 more)

### Community 19 - "frontend/README.md"
Cohesion: 0.50
Nodes (3): Deploy on Vercel, Getting Started, Learn More

### Community 28 - "api.ts"
Cohesion: 0.30
Nodes (12): ApiError, BASE_URL, fetchWithAuth(), firstMessage(), goToLogin(), logout(), publicPost(), readReply() (+4 more)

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
Cohesion: 0.25
Nodes (8): Checks, Common problems, Daily commands, Development, End-to-end run (Phase 7), First setup, Search model service (6.2), Settings

### Community 37 - "requests"
Cohesion: 0.24
Nodes (3): HealthCheckMiddleware, health(), ready()

### Community 39 - "uuid"
Cohesion: 0.06
Nodes (23): Migration, Migration, Migration, Migration, Migration, Migration, Migration, Migration (+15 more)

### Community 40 - "Fixed on 2026-12-09"
Cohesion: 0.10
Nodes (10): _arguments(), _best_match(), _last_failure(), _wanted(), FailedCallRecoveryTests, NullInputTests, _clip(), _compact() (+2 more)

### Community 41 - "get_model"
Cohesion: 0.22
Nodes (5): get_model(), _load(), _load_in_background(), ModelNotReady, RemoteModel

### Community 42 - "ci.yml"
Cohesion: 0.25
Nodes (7): name, on, pull_request, push, permissions, contents, branches

### Community 43 - "guard.py"
Cohesion: 0.29
Nodes (5): _choices(), screen_arguments(), _source(), _walk(), _warning()

### Community 44 - "AccountTests"
Cohesion: 0.09
Nodes (4): UserManager, AccountTests, MemberTests, TeamTests

### Community 45 - "service.py"
Cohesion: 0.07
Nodes (19): _recheck_for_approval(), _tool_for(), NeedsApproval, mark_needs_sign_in(), approval_problem(), call_tool(), log(), can_ask() (+11 more)

### Community 46 - "icons.tsx"
Cohesion: 0.09
Nodes (45): AlertsPage(), ApprovalsPage(), asRunAction(), QueuedAction, AskPage(), SignedInLayout(), SettingsLayout(), AuthLayout() (+37 more)

### Community 47 - "Known issues"
Cohesion: 0.15
Nodes (10): Accepted limits, Fixed earlier, Fixed on 2026-12-04, Fixed on 2026-12-08, Fixed on 2026-12-13, Fixed on 2026-12-14, Known issues, build_mcp() (+2 more)

### Community 48 - "McpTool"
Cohesion: 0.08
Nodes (20): _source_url(), EvidenceFitTests, _allow_null(), choose(), closeness(), describe(), _dumps(), fit() (+12 more)

### Community 50 - "client.py"
Cohesion: 0.08
Nodes (17): FakeGateway, call_tool(), work(), _leaf_errors(), _limit_result(), _list_all(), list_tools(), _session() (+9 more)

### Community 51 - "executor.py"
Cohesion: 0.05
Nodes (45): ActionFailed, _actor(), _as_json(), _as_result(), _audit(), _before_state(), _begin(), _call_check() (+37 more)

### Community 52 - "GuardTests"
Cohesion: 0.17
Nodes (3): keep_unchanged(), GuardTests, screen()

### Community 54 - "graph.py"
Cohesion: 0.10
Nodes (32): _after_investigate(), answer(), approval(), _ask(), on_wait(), _ask_person(), ask_tools(), build() (+24 more)

### Community 55 - "scenarios.spec.ts"
Cohesion: 0.08
Nodes (22): description, devDependencies, @playwright/test@^1.58.0, name, private, API, Api, apiLogin() (+14 more)

### Community 56 - "GatewayView"
Cohesion: 0.07
Nodes (19): record(), redact(), NotAllowed, McpToolSerializer, Meta, count_tools(), review_tool(), sync_tools() (+11 more)

### Community 57 - "audit_anchor.py"
Cohesion: 0.07
Nodes (15): append(), _enabled(), _key(), _mac(), _path(), verify(), verify_all(), anchor() (+7 more)

### Community 58 - "dashboard/page.tsx"
Cohesion: 0.18
Nodes (17): data(), isReady(), Loaded, Metric(), OverviewPage(), Question, Runbook, SERVER_STATUS (+9 more)

### Community 59 - "AgentActionSerializer"
Cohesion: 0.10
Nodes (15): AuditLog, Meta, AgentActionSerializer, Meta, AuditLogSerializer, Meta, ActionDetailView, ActionStatusView (+7 more)

### Community 60 - "api.ts"
Cohesion: 0.11
Nodes (29): nextConfig, PageError(), AccountPage(), SECTIONS, LoginPage(), MODES, RegisterPage(), ResetForm() (+21 more)

### Community 61 - "db"
Cohesion: 0.19
Nodes (17): depends_on, condition, db, opa, redis, depends_on, condition, condition (+9 more)

### Community 62 - "frontend"
Cohesion: 0.20
Nodes (10): NEXT_PUBLIC_API_URL, build, container_name, depends_on, environment, ports, stdin_open, tty (+2 more)

### Community 64 - "llm.py"
Cohesion: 0.11
Nodes (15): clean_citations(), _runbooks_asked_for(), AgentStop, check_org_limits(), _check_run_limits(), complete(), _error_code(), is_configured() (+7 more)

### Community 65 - "agent/tests.py"
Cohesion: 0.08
Nodes (17): Organization, User, start(), loop(), LlmUsage, Meta, QueryLog, RunStep (+9 more)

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

### Community 70 - "catalog.py"
Cohesion: 0.29
Nodes (3): as_list(), Connector, CatalogView

### Community 71 - "LlmTests"
Cohesion: 0.16
Nodes (3): LlmTests, ResultLineTests, line()

### Community 72 - "healthcheck"
Cohesion: 0.46
Nodes (8): healthcheck, healthcheck, interval, retries, start_period, test, timeout, healthcheck

### Community 73 - "Runbook"
Cohesion: 0.06
Nodes (26): IsAdmin, IsAdminOrEngineer, Runbook, Meta, RunbookVersion, Meta, RunbookSerializer, Meta (+18 more)

### Community 76 - "actions.py"
Cohesion: 0.15
Nodes (20): create_jira_issue(), _deployment(), _earlier_templates(), _env(), get_deployment_status(), _jira_auth(), _k8s_request(), list_deployment_revisions() (+12 more)

### Community 77 - "vscode-extension/package.json"
Cohesion: 0.07
Nodes (26): activationEvents, default, description, type, default, description, type, categories (+18 more)

### Community 78 - "Panel"
Cohesion: 0.17
Nodes (25): ConnectorsPage(), Catalogue(), Props, Props, ServerCard(), STATUS, Catalog, Connector (+17 more)

### Community 83 - "standins.py"
Cohesion: 0.05
Nodes (14): FakeProvider, calls(), chat(), embed(), health(), _question(), _reply(), _tool() (+6 more)

### Community 85 - "SignInTests"
Cohesion: 0.12
Nodes (4): GatewayTestCase, BulkReviewTests, FirstSignInTests, SignInTests

### Community 86 - "AlertTests"
Cohesion: 0.24
Nodes (4): is_alert(), start(), AlertTests, fake_opa()

### Community 87 - "Command"
Cohesion: 0.33
Nodes (3): Command, hybrid(), keyword()

### Community 88 - "Operations"
Cohesion: 0.11
Nodes (19): Audit anchor, Backups and restore, Deploy and rollback, First production setup, GitHub Actions, Health and monitoring, Known gaps, Load, security, and recovery checks (+11 more)

### Community 89 - "integrations/views.py"
Cohesion: 0.07
Nodes (22): get_adapter(), Integration, Meta, SlackUser, Meta, WebhookEndpoint, Meta, EventSerializer (+14 more)

### Community 91 - "Scene.tsx"
Cohesion: 0.16
Nodes (18): buildScene(), canvas2d(), cloudSprite(), CROSS, disc(), DOLPHIN, FLAP, GULL (+10 more)

### Community 93 - "server.py"
Cohesion: 0.30
Nodes (9): create_jira_issue(), get_deployment_status(), list_deployment_revisions(), main(), restart_deployment(), rollback_deployment(), _safe(), scale_deployment() (+1 more)

### Community 94 - "webhooks/page.tsx"
Cohesion: 0.20
Nodes (15): addressOf(), API_BASE, DatadogPayload(), Endpoint, SlackLink, Source, sourceLabel(), SOURCES (+7 more)

### Community 95 - "McpTool"
Cohesion: 0.17
Nodes (9): IdentifyTests, SmallTextTests, UsableTool, Command, McpServer, Meta, McpTool, Meta (+1 more)

### Community 96 - "hybrid_search"
Cohesion: 0.19
Nodes (4): hybrid_search(), mmr_rerank(), reciprocal_rank_fusion(), HybridSearchTests

### Community 97 - "agent"
Cohesion: 0.15
Nodes (13): build, command, container_name, env_file, environment, extra_hosts, volumes, environment (+5 more)

### Community 98 - "accounts/views.py"
Cohesion: 0.03
Nodes (45): end_access_token(), end_user_sessions(), EndableJWTAuthentication, APIKey, Invite, Team, Meta, APIKeySerializer (+37 more)

### Community 99 - "integrations/tasks.py"
Cohesion: 0.12
Nodes (13): _asking(), exponential_backoff(), _finished_run(), normalize_and_embed(), _permission_text(), _post_slack(), post_slack_answer(), post_slack_channel_answer() (+5 more)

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
Nodes (24): Event, Meta, chunk_text(), extract_text_from_event(), simple_token_count(), Command, Embedding, Meta (+16 more)

### Community 111 - "services"
Cohesion: 0.11
Nodes (17): container_name, profiles, container_name, ports, container_name, profiles, container_name, container_name (+9 more)

### Community 116 - "SlackCommandTests"
Cohesion: 0.07
Nodes (5): AlertIntakeTests, SlackCommandTests, SlackReplyTaskTests, SlackUserAdminTests, WebhookEndpointTests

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
Cohesion: 0.07
Nodes (32): GatewayError, NeedsClientDetails, ServerUnavailable, McpOAuthClient, Meta, check_url(), _is_dev_host(), is_public_ip() (+24 more)

### Community 124 - "retriever.py"
Cohesion: 0.21
Nodes (7): _keyword_candidates(), keyword_search(), _row(), _runbook_filter(), shannon_entropy(), _vector(), _vector_candidates()

### Community 125 - "check-contrast.mjs"
Cohesion: 0.22
Nodes (4): css, failures, luminance(), ratio()

### Community 126 - "worker"
Cohesion: 0.17
Nodes (16): environment, environment, environment, AUDIT_ANCHOR_DIR, EMBEDDING_URL, environment, worker, environment (+8 more)

### Community 127 - "steps"
Cohesion: 0.36
Nodes (9): steps, steps, steps, steps, if, name, run, uses (+1 more)

### Community 131 - "Slack app"
Cohesion: 0.33
Nodes (6): 1. Create the app, 2. Link people, 3. What Slack sends, Not tested, Security notes, Slack app

### Community 133 - "environment"
Cohesion: 0.40
Nodes (16): environment, AI_API_BASE, AI_API_KEY, AI_MODEL, ALLOWED_HOSTS, BACKEND_URL, CORS_ALLOWED_ORIGINS, DEBUG (+8 more)

### Community 135 - "AgentOPSYN for VS Code"
Cohesion: 0.50
Nodes (3): Develop, RunWISE for VS Code, Use it

### Community 142 - "embedder"
Cohesion: 0.29
Nodes (7): build, command, container_name, env_file, extra_hosts, volumes, embedder

### Community 144 - "RepoNameTests"
Cohesion: 0.18
Nodes (4): _repo_match(), NameLookupTests, RepoNameTests, read()

### Community 148 - "embedder"
Cohesion: 0.29
Nodes (7): build, command, env_file, image, restart, volumes, embedder

### Community 149 - ".api"
Cohesion: 0.14
Nodes (6): AgentTestCase, ApprovalTests, KnowledgeSearchRunTests, TriageFailureTests, UsageTests, Item table

### Community 150 - "backup"
Cohesion: 0.17
Nodes (12): container_name, depends_on, entrypoint, environment, image, restart, volumes, DB_HOST (+4 more)

### Community 153 - "x-e2e-env"
Cohesion: 0.15
Nodes (13): x-e2e-env, AI_API_BASE, AI_API_KEY, AI_MODEL, ALLOWED_HOSTS, BACKEND_URL, CORS_ALLOWED_ORIGINS, DEBUG (+5 more)

### Community 155 - "McpServerSerializer"
Cohesion: 0.15
Nodes (6): NeedsSignIn, McpServerSerializer, Meta, connection_status(), waiting_for_review(), AlertAccountView

### Community 157 - "embed_server.py"
Cohesion: 0.16
Nodes (3): Command, load(), Handler

### Community 158 - "jobs"
Cohesion: 0.25
Nodes (8): runs-on, services, runs-on, runs-on, jobs, backend, containers, e2e

### Community 159 - "redis"
Cohesion: 0.33
Nodes (6): command, container_name, image, ports, volumes, redis

### Community 163 - "score"
Cohesion: 0.18
Nodes (5): score(), BenchmarkTests, BENCHMARKS_FOR(), search(), DocumentTests

### Community 165 - "redis"
Cohesion: 0.40
Nodes (5): command, image, restart, volumes, redis

### Community 166 - "agent"
Cohesion: 0.25
Nodes (8): container_name, depends_on, standins, agent, worker, condition, container_name, depends_on

### Community 167 - "standins"
Cohesion: 0.25
Nodes (8): interval, retries, test, standins, build, command, healthcheck, volumes

### Community 171 - "runbooks/tasks.py"
Cohesion: 0.19
Nodes (4): _start_heartbeat(), build_runbook_prompt_from_query(), generate_runbook_content(), generate_runbook()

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
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1103 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **38 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Continue from here (2026-12-17, end of session 1)` connect `graph.py` to `Runbook`, `guard.py`, `runbooks/tasks.py`, `Notice`, `Progress`, `AgentRun`, `executor.py`?**
  _High betweenness centrality (0.162) - this node is a cross-community bridge._
- **Are the 45 inferred relationships involving `User` (e.g. with `RegisterSerializer` and `UpdateProfileSerializer`) actually correct?**
  _`User` has 45 INFERRED edges - model-reasoned connections that need verification._
- **What connects `PGPASSWORD`, `PGPASSWORD`, `PGPASSWORD` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `with` be split into smaller, more focused modules?**
  _Cohesion score 0.045328399629972246 - nodes in this community are weakly interconnected._
- **Why does `Proposal()` connect `Notice` to `Panel`, `icons.tsx`, `Panel`, `graph.py`, `api.ts`?**
  _High betweenness centrality (0.159) - this node is a cross-community bridge._
- **Are the 37 inferred relationships involving `Organization` (e.g. with `RegisterSerializer` and `AccountTests`) actually correct?**
  _`Organization` has 37 INFERRED edges - model-reasoned connections that need verification._
- **Should `QueryLogSerializer` be split into smaller, more focused modules?**
  _Cohesion score 0.06463414634146342 - nodes in this community are weakly interconnected._