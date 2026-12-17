# Graph Report - AgentOPSYN  (2026-12-17)

## Corpus Check
- 235 files · ~99,846 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 12 file(s) not represented in the graph (top: (none) 6, .rego 2, .example 1)

## Summary
- 2760 nodes · 6798 edges · 177 communities (119 shown, 58 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 508 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `715c0874`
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
- runbooks/views.py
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
- TitleLookupTests
- llm.py
- ci.yml
- net.py
- AccountTests
- server.py
- icons.tsx
- Fixed on 2026-12-09
- tools.py
- copilot-instructions.md
- LearnTests
- APIView
- record
- WorkerDownTests
- graph.py
- check_action
- knowledge/views.py
- GatewayError
- ui.tsx
- approvals/views.py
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
- get_adapter
- LlmTests
- redis
- runbooks/tasks.py
- time
- audit_anchor.py
- actions.py
- vscode-extension/package.json
- ApprovalTests
- frontend/AGENTS.md
- lock.sh
- api
- integrations/views.py
- SignInTests
- AlertTests
- APIKey
- Operations
- GuardTests
- safety.py
- Scene.tsx
- EmbeddingTaskTests
- backend/views.py
- alerts/page.tsx
- McpTool
- test_gateway.py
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
- accounts/serializers.py
- FakeProvider
- DocumentTests
- _arguments
- AgentTestCase
- services
- AlertIntakeTests
- agent
- backup
- db
- healthcheck
- web
- frontend
- oauth.py
- SignedWebhookView
- check-contrast.mjs
- worker
- steps
- benchmark_search.py
- HealthTests
- EmbeddedSearchTests
- Slack app
- AgentRunSerializer
- django_db
- verify_restore.sh
- AgentOPSYN for VS Code
- backup.sh
- restore.sh
- execute_action
- ModelNotReady
- UserSerializer
- choose
- guard.py
- AnchorTests
- WebhookEndpoint
- re
- backup
- webhooks.py
- HybridSearchTests
- APIKeySerializer
- heartbeat.py
- McpServerSerializer
- WebhookTests
- SlackCommandTests
- SlackUser
- KubernetesTests
- catalog.py
- InviteSerializer
- TeamSerializer
- ToolRequest
- AllowlistTests
- IsAdmin
- page_on_call
- ManualIngestTests
- HasCustomHeader
- UsageView
- Command
- EndableJWTAuthentication
- IntegrationSerializer
- _begin

## God Nodes (most connected - your core abstractions)
1. `said()` - 59 edges
2. `McpTool` - 57 edges
3. `User` - 53 edges
4. `Organization` - 52 edges
5. `Notice()` - 50 edges
6. `AgentRun` - 49 edges
7. `GatewayError` - 45 edges
8. `buttonClass()` - 45 edges
9. `errorText()` - 44 edges
10. `AgentAction` - 43 edges

## Surprising Connections (you probably didn't know these)
- `Checked on 2026-12-09 (Docker, owner's machine)` --references--> `ChatToolPermissionTests`  [INFERRED]
  PROGRESS.md → backend/agent/tests.py
- `Code map` --references--> `_read()`  [INFERRED]
  AGENTS.md → backend/agent/graph.py
- `Item table` --references--> `TeamTests`  [INFERRED]
  PROGRESS.md → backend/accounts/tests.py
- `Item table` --references--> `EmbeddedSearchTests`  [INFERRED]
  PROGRESS.md → backend/knowledge/tests.py
- `Item table` --references--> `RequeueTests`  [INFERRED]
  PROGRESS.md → backend/knowledge/tests.py

## Import Cycles
- 2-file cycle: `backend/backend/__init__.py -> backend/backend/celery.py -> backend/backend/__init__.py`

## Communities (177 total, 58 thin omitted)

### Community 0 - "with"
Cohesion: 0.05
Nodes (46): environment, if, needs, runs-on, steps, env, REGISTRY, build_args (+38 more)

### Community 1 - "agent/views.py"
Cohesion: 0.10
Nodes (17): is_alert(), is_configured(), QueryLog, cancel(), QueryLogSerializer, Meta, RunSummarySerializer, Meta (+9 more)

### Community 2 - "runner.py"
Cohesion: 0.11
Nodes (20): Migration, AgentRun, Meta, RunStep, Meta, _checkpointer(), create_tables(), enqueue() (+12 more)

### Community 4 - "db"
Cohesion: 0.20
Nodes (10): container_name, environment, image, ports, restart, volumes, POSTGRES_DB, POSTGRES_PASSWORD (+2 more)

### Community 5 - "BaseAdapter"
Cohesion: 0.09
Nodes (6): BaseAdapter, DatadogAdapter, GitHubAdapter, JiraAdapter, NotionAdapter, SlackAdapter

### Community 6 - ".ask"
Cohesion: 0.08
Nodes (6): InjectionTests, PrivacyTests, QuestionTests, RestartTests, stop_then_read(), said()

### Community 7 - "runbooks/views.py"
Cohesion: 0.07
Nodes (20): Runbook, Meta, RunbookVersion, Meta, RunbookSerializer, Meta, RunbookVersionSerializer, Meta (+12 more)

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

### Community 15 - ".ready_tool"
Cohesion: 0.12
Nodes (4): TriageFailureTests, PermissionTests, ToolCallTests, Item table

### Community 16 - "Progress"
Cohesion: 0.14
Nodes (14): Checked on 2026-12-08 (Docker, owner's machine), Checked on 2026-12-09 (Docker, owner's machine), Checked on 2026-12-13 (Docker, owner's machine), Continue from here, End-to-end fix (branch `fix/end-to-end`, started 2026-12-17), Keep this file true, Open questions, Phase 0 results (+6 more)

### Community 17 - "service.py"
Cohesion: 0.07
Nodes (21): _recheck_for_approval(), GatewayError, NeedsApproval, NotAllowed, mark_needs_sign_in(), approval_problem(), call_tool(), check_tool() (+13 more)

### Community 18 - "gateway/views.py"
Cohesion: 0.06
Nodes (31): McpConnection, Meta, AuditEntrySerializer, Meta, BulkReviewSerializer, BulkToolSerializer, CallbackSerializer, McpToolSerializer (+23 more)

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
Cohesion: 0.16
Nodes (13): hybrid(), keyword(), cosine_similarity(), encode_query(), hybrid_search(), _keyword_candidates(), keyword_search(), mmr_rerank() (+5 more)

### Community 39 - "uuid"
Cohesion: 0.10
Nodes (15): Migration, Migration, Migration, Migration, Migration, Migration, Migration, Migration (+7 more)

### Community 40 - "TitleLookupTests"
Cohesion: 0.10
Nodes (10): _id_fields(), _search_for(), _takes_only_query(), _title_lookup(), _with_searches(), NameLookupTests, RepoNameTests, TitleLookupRunTests (+2 more)

### Community 41 - "llm.py"
Cohesion: 0.13
Nodes (14): AgentStop, check_org_limits(), _check_run_limits(), complete(), _error_code(), LimitReached, _litellm(), _refusal() (+6 more)

### Community 42 - "ci.yml"
Cohesion: 0.18
Nodes (10): runs-on, jobs, containers, name, on, pull_request, push, permissions (+2 more)

### Community 43 - "net.py"
Cohesion: 0.09
Nodes (8): check_url(), _GuardedBackend, GuardedTransport, _is_dev_host(), is_public_ip(), _LimitedStream, UnsafeAddress, AddressTests

### Community 45 - "server.py"
Cohesion: 0.24
Nodes (9): create_jira_issue(), get_deployment_status(), list_deployment_revisions(), main(), restart_deployment(), rollback_deployment(), _safe(), scale_deployment() (+1 more)

### Community 46 - "icons.tsx"
Cohesion: 0.12
Nodes (27): SignedInLayout(), AuthLayout(), NotFound(), AppShell(), isCurrent(), NAV, NavItem, NavLinks() (+19 more)

### Community 47 - "Fixed on 2026-12-09"
Cohesion: 0.12
Nodes (12): _best_match(), _last_failure(), _wanted(), FailedCallRecoveryTests, Accepted limits, Fixed earlier, Fixed on 2026-12-04, Fixed on 2026-12-08 (+4 more)

### Community 48 - "tools.py"
Cohesion: 0.11
Nodes (13): EvidenceFitTests, _allow_null(), _dumps(), fit(), _fit_json(), _fit_text(), _main_list(), _matches() (+5 more)

### Community 50 - "LearnTests"
Cohesion: 0.18
Nodes (4): DraftTests, RegenerateTests, RunbookTestCase, VersionTests

### Community 51 - "APIView"
Cohesion: 0.16
Nodes (7): APIKeyRevokeView, InviteDetailView, LoginView, RefreshView, RegisterView, _session_response(), _set_refresh_cookie()

### Community 52 - "record"
Cohesion: 0.14
Nodes (9): _hash(), record(), redact(), verify_chain(), AuditEntry, Meta, log(), ConcurrencyTests (+1 more)

### Community 54 - "graph.py"
Cohesion: 0.10
Nodes (30): _after_investigate(), answer(), approval(), _ask(), on_wait(), _ask_person(), ask_tools(), build() (+22 more)

### Community 55 - "check_action"
Cohesion: 0.11
Nodes (30): ActionFailed, _actor(), _as_json(), _audit(), _before_state(), _call_check(), check_action(), _check_interval() (+22 more)

### Community 56 - "knowledge/views.py"
Cohesion: 0.13
Nodes (11): Embedding, Meta, EmbeddingSerializer, Meta, DocumentDetailView, DocumentListView, DocumentSerializer, _manual_documents() (+3 more)

### Community 57 - "GatewayError"
Cohesion: 0.12
Nodes (16): FakeGateway, call_tool(), work(), _leaf_errors(), _limit_result(), _list_all(), list_tools(), _session() (+8 more)

### Community 58 - "ui.tsx"
Cohesion: 0.10
Nodes (32): data(), isReady(), Loaded, Metric(), OverviewPage(), Runbook, SERVER_STATUS, Step() (+24 more)

### Community 59 - "approvals/views.py"
Cohesion: 0.08
Nodes (21): IsAdminOrEngineer, keep_unchanged(), ran(), AgentAction, Meta, AuditLog, Meta, AgentActionSerializer (+13 more)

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
Cohesion: 0.16
Nodes (6): ActionTestCase, ApproveTests, HonestResultTests, slow(), slow(), RejectTests

### Community 65 - "agent/tests.py"
Cohesion: 0.13
Nodes (6): Organization, User, McpServer, Meta, ToolGrant, Meta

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

### Community 70 - "get_adapter"
Cohesion: 0.20
Nodes (5): get_adapter(), _slack_answer_text(), SignatureTests, SlackAnswerTests, _ingest()

### Community 71 - "LlmTests"
Cohesion: 0.16
Nodes (3): LlmTests, ResultLineTests, line()

### Community 72 - "redis"
Cohesion: 0.21
Nodes (12): healthcheck, interval, retries, test, timeout, command, container_name, healthcheck (+4 more)

### Community 73 - "runbooks/tasks.py"
Cohesion: 0.33
Nodes (3): build_runbook_prompt_from_query(), generate_runbook_content(), generate_runbook()

### Community 74 - "time"
Cohesion: 0.21
Nodes (5): main(), one(), percentile(), call(), main()

### Community 75 - "audit_anchor.py"
Cohesion: 0.21
Nodes (9): append(), _enabled(), _key(), _mac(), _path(), verify(), verify_all(), anchor() (+1 more)

### Community 76 - "actions.py"
Cohesion: 0.14
Nodes (20): create_jira_issue(), _deployment(), _earlier_templates(), _env(), get_deployment_status(), _jira_auth(), _k8s_request(), list_deployment_revisions() (+12 more)

### Community 77 - "vscode-extension/package.json"
Cohesion: 0.07
Nodes (26): activationEvents, default, description, type, default, description, type, categories (+18 more)

### Community 83 - "api"
Cohesion: 0.31
Nodes (11): ApiError, BASE_URL, fetchWithAuth(), firstMessage(), goToLogin(), logout(), readReply(), refresh() (+3 more)

### Community 84 - "integrations/views.py"
Cohesion: 0.19
Nodes (8): Event, Meta, EventSerializer, Meta, EventDetailView, EventListView, SlackUserDetailView, WebhookEndpointDetailView

### Community 85 - "SignInTests"
Cohesion: 0.14
Nodes (4): GatewayTestCase, BulkReviewTests, FirstSignInTests, SignInTests

### Community 88 - "Operations"
Cohesion: 0.11
Nodes (19): Audit anchor, Backups and restore, Deploy and rollback, First production setup, GitHub Actions, Health and monitoring, Known gaps, Load, security, and recovery checks (+11 more)

### Community 91 - "Scene.tsx"
Cohesion: 0.16
Nodes (18): buildScene(), canvas2d(), cloudSprite(), CROSS, disc(), DOLPHIN, FLAP, GULL (+10 more)

### Community 94 - "alerts/page.tsx"
Cohesion: 0.19
Nodes (18): AlertsPage(), ApprovalsPage(), asRunAction(), QueuedAction, AskPage(), BellIcon, ChevronDownIcon, RefreshIcon (+10 more)

### Community 95 - "McpTool"
Cohesion: 0.27
Nodes (4): IdentifyTests, Command, McpTool, Meta

### Community 96 - "test_gateway.py"
Cohesion: 0.16
Nodes (7): PolicyUnavailable, decide(), PolicyClientTests, verify_github(), verify_jira(), verify_notion(), verify_slack()

### Community 97 - "agent"
Cohesion: 0.29
Nodes (7): build, command, container_name, env_file, extra_hosts, volumes, agent

### Community 98 - "accounts/views.py"
Cohesion: 0.15
Nodes (4): end_access_token(), _clear_refresh_cookie(), LoginEmailThrottle, LogoutView

### Community 99 - "integrations/tasks.py"
Cohesion: 0.07
Nodes (26): finish(), get_access_token(), SignInFailed, _token_fields(), _token_request(), decrypt_credential(), encrypt_credential(), get_fernet() (+18 more)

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

### Community 109 - "knowledge/tasks.py"
Cohesion: 0.17
Nodes (8): chunk_text(), extract_text_from_event(), simple_token_count(), chunk_and_embed(), _mark(), _repo_name(), requeue_unembedded(), _source()

### Community 110 - "accounts/serializers.py"
Cohesion: 0.14
Nodes (5): Invite, Team, Meta, hash_token(), RegisterSerializer

### Community 112 - "DocumentTests"
Cohesion: 0.13
Nodes (6): score(), BenchmarkTests, BENCHMARKS_FOR(), search(), DocumentTests, RequeueTests

### Community 114 - "AgentTestCase"
Cohesion: 0.14
Nodes (5): AgentTestCase, ConversationTests, KnowledgeSearchRunTests, UsageTests, fake_opa()

### Community 115 - "services"
Cohesion: 0.40
Nodes (5): command, image, restart, volumes, opa

### Community 116 - "AlertIntakeTests"
Cohesion: 0.10
Nodes (4): AlertIntakeTests, SlackReplyTaskTests, SlackUserAdminTests, WebhookEndpointTests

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
Nodes (26): NeedsClientDetails, ServerUnavailable, McpOAuthClient, Meta, OAuthState, client_metadata(), client_metadata_url(), disconnect() (+18 more)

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

### Community 132 - "AgentRunSerializer"
Cohesion: 0.15
Nodes (6): AgentRunSerializer, Meta, RunActionSerializer, ToolRequestSerializer, waiting_for(), AlertRunDetailView

### Community 133 - "django_db"
Cohesion: 0.12
Nodes (8): Migration, Migration, Migration, Migration, Migration, Migration, Migration, Migration

### Community 135 - "AgentOPSYN for VS Code"
Cohesion: 0.50
Nodes (3): Develop, RunWISE for VS Code, Use it

### Community 142 - "execute_action"
Cohesion: 0.23
Nodes (4): _as_result(), execute_action(), run_action(), ExecuteTests

### Community 143 - "ModelNotReady"
Cohesion: 0.24
Nodes (5): get_model(), _load(), _load_in_background(), ModelNotReady, find_duplicate()

### Community 144 - "UserSerializer"
Cohesion: 0.20
Nodes (6): UpdateProfileSerializer, Meta, UserSerializer, Meta, AssignUserTeamView, MeView

### Community 145 - "choose"
Cohesion: 0.16
Nodes (10): _source_url(), SmallTextTests, choose(), closeness(), describe(), _clip(), _compact(), compact_schema() (+2 more)

### Community 146 - "guard.py"
Cohesion: 0.27
Nodes (5): _choices(), screen_arguments(), _source(), _walk(), _warning()

### Community 148 - "WebhookEndpoint"
Cohesion: 0.27
Nodes (5): WebhookEndpoint, Meta, WebhookEndpointSerializer, Meta, WebhookEndpointView

### Community 149 - "re"
Cohesion: 0.18
Nodes (4): clean_citations(), _fix_repos(), _logins(), _repo_match()

### Community 150 - "backup"
Cohesion: 0.18
Nodes (11): container_name, entrypoint, environment, image, restart, volumes, DB_HOST, DB_NAME (+3 more)

### Community 151 - "webhooks.py"
Cohesion: 0.31
Nodes (4): sign(), _hmac_sha256(), _same(), verify_signature()

### Community 153 - "APIKeySerializer"
Cohesion: 0.25
Nodes (4): APIKeySerializer, Meta, CreateAPIKeySerializer, APIKeyListCreateView

### Community 154 - "heartbeat.py"
Cohesion: 0.18
Nodes (5): alive(), last_seen(), start(), loop(), _start_heartbeat()

### Community 155 - "McpServerSerializer"
Cohesion: 0.28
Nodes (3): McpServerSerializer, Meta, waiting_for_review()

### Community 159 - "SlackUser"
Cohesion: 0.25
Nodes (3): SlackUser, Meta, SlackUserView

### Community 162 - "InviteSerializer"
Cohesion: 0.40
Nodes (3): InviteSerializer, Meta, InviteListCreateView

### Community 163 - "TeamSerializer"
Cohesion: 0.40
Nodes (3): TeamSerializer, Meta, TeamListCreateView

### Community 164 - "ToolRequest"
Cohesion: 0.33
Nodes (3): ToolRequest, Meta, WaitingQuestionsView

## Knowledge Gaps
- **3 isolated node(s):** `PGPASSWORD`, `PGPASSWORD`, `PGPASSWORD`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1009 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **58 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Continue from here (2026-12-17, end of session 1)` connect `graph.py` to `agent/views.py`, `runbooks/views.py`, `runbooks/tasks.py`, `Notice`, `Progress`, `guard.py`, `check_action`, `approvals/views.py`?**
  _High betweenness centrality (0.147) - this node is a cross-community bridge._
- **Are the 35 inferred relationships involving `McpTool` (e.g. with `_read()` and `risk_check()`) actually correct?**
  _`McpTool` has 35 INFERRED edges - model-reasoned connections that need verification._
- **What connects `PGPASSWORD`, `PGPASSWORD`, `PGPASSWORD` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `with` be split into smaller, more focused modules?**
  _Cohesion score 0.045328399629972246 - nodes in this community are weakly interconnected._
- **Why does `Proposal()` connect `Notice` to `RunView.tsx`, `graph.py`, `ui.tsx`, `webhooks/page.tsx`, `alerts/page.tsx`?**
  _High betweenness centrality (0.143) - this node is a cross-community bridge._
- **Are the 31 inferred relationships involving `User` (e.g. with `RegisterSerializer` and `UpdateProfileSerializer`) actually correct?**
  _`User` has 31 INFERRED edges - model-reasoned connections that need verification._
- **Should `agent/views.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10121457489878542 - nodes in this community are weakly interconnected._