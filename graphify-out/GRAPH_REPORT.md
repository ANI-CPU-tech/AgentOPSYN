# Graph Report - AgentOPSYN  (2026-12-29)

## Corpus Check
- 252 files · ~113,677 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 22 file(s) not represented in the graph (top: (none) 8, .zip 4, .rego 2)

## Summary
- 3087 nodes · 7472 edges · 173 communities (123 shown, 50 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 499 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `7bed67f9`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- with
- embed_server.py
- services
- ChatToolPermissionTests
- db
- BaseAdapter
- .ask
- TitleLookupTests
- AgentOPSYN
- Panel
- frontend/package.json
- SimpleTestCase
- django_apps
- compilerOptions
- Notice
- .ready_tool
- Progress
- agent/views.py
- gateway/views.py
- frontend/README.md
- postcss.config.mjs
- Runbook
- Plan
- Architecture
- MCP gateway
- AgentOPSYN: rules for AI agents
- Security
- README.md
- Decisions
- Development
- observability.py
- CLAUDE.md
- uuid
- Fixed on 2026-12-09
- GuardTests
- ci.yml
- McpTool
- AccountTests
- agent/tests.py
- icons.tsx
- Known issues
- tools.py
- copilot-instructions.md
- client.py
- .make_action
- guard.py
- OpsError
- graph.py
- scenarios.spec.ts
- record
- WebhookTests
- ui.tsx
- approvals/views.py
- api.ts
- db
- frontend
- heartbeat.py
- llm.py
- runbooks/tasks.py
- services
- web
- scheduler
- worker
- executor.py
- LlmTests
- healthcheck
- Runbook
- WorkerDownTests
- net.py
- actions.py
- vscode-extension/package.json
- connectors/page.tsx
- frontend/AGENTS.md
- lock.sh
- standins.py
- requests
- SignInTests
- AlertTests
- .run_with
- Operations
- SlackCommandTests
- verify_chain
- Scene.tsx
- KubernetesTests
- webhooks/page.tsx
- IdentifyTests
- hybrid_search
- agent
- User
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
- EmbeddedSearchTests
- AllowlistTests
- AlertIntakeTests
- can_ask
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
- SlackUserAdminTests
- API
- AgentStop
- Slack app
- record_version_snapshot
- environment
- verify_restore.sh
- AgentOPSYN for VS Code
- backup.sh
- restore.sh
- embedder
- FakeProvider
- RepoNameTests
- ToolList.tsx
- Organization
- embedder
- Item table
- backup
- HealthTests
- x-e2e-env
- McpServerSerializer
- Integration
- jobs
- redis
- DocumentTests
- prod-check.sh
- redis
- agent
- standins
- Command
- UserManager
- choose
- frontend
- HasCustomHeader
- e2e.sh
- _TokenRejected
- web

## God Nodes (most connected - your core abstractions)
1. `User` - 64 edges
2. `said()` - 62 edges
3. `Notice()` - 58 edges
4. `Organization` - 56 edges
5. `buttonClass()` - 56 edges
6. `errorText()` - 52 edges
7. `Item table` - 45 edges
8. `Panel()` - 40 edges
9. `api()` - 40 edges
10. `AgentRun` - 39 edges

## Surprising Connections (you probably didn't know these)
- `Code map` --references--> `_read()`  [INFERRED]
  AGENTS.md → backend/agent/graph.py
- `Fixed on 2026-12-09` --references--> `_arguments()`  [INFERRED]
  docs/KNOWN_ISSUES.md → backend/agent/graph.py
- `Fixed on 2026-12-09` --references--> `_title_lookup()`  [INFERRED]
  docs/KNOWN_ISSUES.md → backend/agent/graph.py
- `Fixed on 2026-12-09` --references--> `_with_searches()`  [INFERRED]
  docs/KNOWN_ISSUES.md → backend/agent/graph.py
- `Continue from here (2026-12-17, end of session 1)` --references--> `risk_check()`  [INFERRED]
  PROGRESS.md → backend/agent/graph.py

## Import Cycles
- 2-file cycle: `backend/backend/__init__.py -> backend/backend/celery.py -> backend/backend/__init__.py`

## Communities (173 total, 50 thin omitted)

### Community 0 - "with"
Cohesion: 0.05
Nodes (46): environment, if, needs, runs-on, steps, env, REGISTRY, build_args (+38 more)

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
Cohesion: 0.10
Nodes (5): LimitReached, ConversationTests, InjectionTests, QuestionTests, said()

### Community 7 - "TitleLookupTests"
Cohesion: 0.12
Nodes (9): _id_fields(), _search_by_kind(), _search_for(), _takes_only_query(), _title_lookup(), _with_searches(), TitleLookupRunTests, read() (+1 more)

### Community 8 - "AgentOPSYN"
Cohesion: 0.22
Nodes (9): Connect tools (MCP), Contribution, Notes, Project docs, RunWISE, Slack and VS Code, Start, Status (+1 more)

### Community 9 - "Panel"
Cohesion: 0.16
Nodes (50): ConnectorCallbackPage(), PageError(), Runbook, RunbookPage(), Version, ApiKey, ApiKeysPage(), Doc (+42 more)

### Community 10 - "frontend/package.json"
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
Cohesion: 0.18
Nodes (11): Checked on 2026-12-08 (Docker, owner's machine), Checked on 2026-12-13 (Docker, owner's machine), Continue from here, Keep this file true, Open questions, Progress, What is not tested yet, What was tested (+3 more)

### Community 17 - "agent/views.py"
Cohesion: 0.04
Nodes (44): Migration, AgentRun, Meta, LlmUsage, Meta, QueryLog, RunStep, Meta (+36 more)

### Community 18 - "gateway/views.py"
Cohesion: 0.08
Nodes (26): as_list(), Connector, AuditEntrySerializer, Meta, BulkReviewSerializer, BulkToolSerializer, CallbackSerializer, McpToolSerializer (+18 more)

### Community 19 - "frontend/README.md"
Cohesion: 0.50
Nodes (3): Deploy on Vercel, Getting Started, Learn More

### Community 28 - "Runbook"
Cohesion: 0.06
Nodes (27): IsAdmin, IsAdminOrEngineer, Embedding, Meta, EmbeddingSerializer, Meta, DocumentDetailView, DocumentListView (+19 more)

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
Cohesion: 0.22
Nodes (9): Checks, Common problems, Daily commands, Development, End-to-end run (Phase 7), First setup, Production file behind HTTPS (6.5), Search model service (6.2) (+1 more)

### Community 39 - "uuid"
Cohesion: 0.06
Nodes (23): Migration, Migration, Migration, Migration, Migration, Migration, Migration, Migration (+15 more)

### Community 40 - "Fixed on 2026-12-09"
Cohesion: 0.13
Nodes (7): _arguments(), NullInputTests, _allow_null(), _clip(), _compact(), compact_schema(), _nullable()

### Community 42 - "ci.yml"
Cohesion: 0.25
Nodes (7): name, on, pull_request, push, permissions, contents, branches

### Community 43 - "McpTool"
Cohesion: 0.11
Nodes (15): ActionFailed, _as_json(), _before_state(), _call_check(), CheckFailed, _deployment_check(), _find_tool(), _matches() (+7 more)

### Community 44 - "AccountTests"
Cohesion: 0.10
Nodes (3): AccountTests, MemberTests, TeamTests

### Community 45 - "agent/tests.py"
Cohesion: 0.07
Nodes (17): User, _hash(), Command, AuditEntry, Meta, McpConnection, Meta, McpServer (+9 more)

### Community 46 - "icons.tsx"
Cohesion: 0.10
Nodes (35): SignedInLayout(), SECTIONS, SettingsLayout(), AuthLayout(), NotFound(), AppShell(), isCurrent(), NAV (+27 more)

### Community 47 - "Known issues"
Cohesion: 0.15
Nodes (10): Accepted limits, Fixed earlier, Fixed on 2026-12-04, Fixed on 2026-12-08, Fixed on 2026-12-13, Fixed on 2026-12-14, Known issues, build_mcp() (+2 more)

### Community 48 - "tools.py"
Cohesion: 0.09
Nodes (18): EvidenceFitTests, _by_closeness(), closeness(), describe(), _dumps(), fit(), _fit_json(), _fit_text() (+10 more)

### Community 50 - "client.py"
Cohesion: 0.11
Nodes (15): FakeGateway, call_tool(), work(), _leaf_errors(), _limit_result(), _list_all(), list_tools(), _session() (+7 more)

### Community 51 - ".make_action"
Cohesion: 0.13
Nodes (8): _retry_safe(), ActionTestCase, ApproveTests, HonestResultTests, slow(), slow(), PagingTests, RejectTests

### Community 52 - "guard.py"
Cohesion: 0.19
Nodes (6): _choices(), keep_unchanged(), screen_arguments(), _source(), _walk(), _warning()

### Community 53 - "OpsError"
Cohesion: 0.25
Nodes (8): _deployment(), get_deployment_status(), _k8s_request(), OpsError, restart_deployment(), rollback_deployment(), scale_deployment(), _target()

### Community 54 - "graph.py"
Cohesion: 0.08
Nodes (36): _after_investigate(), answer(), approval(), _ask(), on_wait(), _ask_person(), ask_tools(), _best_match() (+28 more)

### Community 55 - "scenarios.spec.ts"
Cohesion: 0.08
Nodes (23): description, devDependencies, @playwright/test@^1.58.0, name, private, API, Api, apiLogin() (+15 more)

### Community 56 - "record"
Cohesion: 0.08
Nodes (14): record(), redact(), NotAllowed, mark_needs_sign_in(), log(), count_tools(), review_tool(), suggested_tier() (+6 more)

### Community 57 - "WebhookTests"
Cohesion: 0.06
Nodes (17): append(), _enabled(), _key(), _mac(), _path(), verify(), anchor(), AnchorTests (+9 more)

### Community 58 - "ui.tsx"
Cohesion: 0.13
Nodes (26): data(), isReady(), Loaded, Metric(), OverviewPage(), Runbook, SERVER_STATUS, Step() (+18 more)

### Community 59 - "approvals/views.py"
Cohesion: 0.10
Nodes (17): AuditLog, Meta, AgentActionSerializer, Meta, AuditLogSerializer, Meta, ActionDetailView, ActionStatusView (+9 more)

### Community 60 - "api.ts"
Cohesion: 0.11
Nodes (26): nextConfig, AccountPage(), MODES, ResetForm(), ResetPage(), EyeIcon, EyeOffIcon, KeyIcon (+18 more)

### Community 61 - "db"
Cohesion: 0.19
Nodes (17): depends_on, condition, db, opa, redis, depends_on, condition, condition (+9 more)

### Community 62 - "frontend"
Cohesion: 0.20
Nodes (10): NEXT_PUBLIC_API_URL, build, container_name, depends_on, environment, ports, stdin_open, tty (+2 more)

### Community 63 - "heartbeat.py"
Cohesion: 0.19
Nodes (4): alive(), last_seen(), start(), _start_heartbeat()

### Community 64 - "llm.py"
Cohesion: 0.16
Nodes (11): check_org_limits(), _check_run_limits(), complete(), _error_code(), is_configured(), _litellm(), _refusal(), _retry_wait() (+3 more)

### Community 65 - "runbooks/tasks.py"
Cohesion: 0.24
Nodes (4): build_runbook_prompt_from_query(), generate_runbook_content(), find_duplicate(), generate_runbook()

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

### Community 70 - "executor.py"
Cohesion: 0.15
Nodes (22): _actor(), _audit(), _begin(), check_action(), _check_interval(), _check_later(), _fail(), _final_failure() (+14 more)

### Community 71 - "LlmTests"
Cohesion: 0.06
Nodes (10): end_access_token(), EndableJWTAuthentication, LlmTests, env_list(), main(), main(), one(), percentile() (+2 more)

### Community 72 - "healthcheck"
Cohesion: 0.46
Nodes (8): healthcheck, healthcheck, interval, retries, start_period, test, timeout, healthcheck

### Community 73 - "Runbook"
Cohesion: 0.07
Nodes (12): verify_all(), main(), RunbookVersion, Meta, create_draft_from_action(), snapshot(), update_runbook(), DraftTests (+4 more)

### Community 74 - "WorkerDownTests"
Cohesion: 0.35
Nodes (3): beat(), loop(), WorkerDownTests

### Community 75 - "net.py"
Cohesion: 0.07
Nodes (12): _recheck_for_approval(), GatewayError, NeedsApproval, PolicyUnavailable, _GuardedBackend, GuardedTransport, _is_dev_host(), is_public_ip() (+4 more)

### Community 76 - "actions.py"
Cohesion: 0.19
Nodes (12): create_jira_issue(), _earlier_templates(), _env(), _jira_auth(), list_deployment_revisions(), _replica_sets(), _require(), _rolled_out() (+4 more)

### Community 77 - "vscode-extension/package.json"
Cohesion: 0.07
Nodes (26): activationEvents, default, description, type, default, description, type, categories (+18 more)

### Community 78 - "connectors/page.tsx"
Cohesion: 0.15
Nodes (25): ApprovalsPage(), asRunAction(), QueuedAction, ConnectorsPage(), FILTERS, Runbook, RunbooksPage(), SearchResult (+17 more)

### Community 83 - "standins.py"
Cohesion: 0.12
Nodes (8): calls(), chat(), embed(), health(), _question(), _reply(), _tool(), vector()

### Community 84 - "requests"
Cohesion: 0.24
Nodes (3): HealthCheckMiddleware, health(), ready()

### Community 85 - "SignInTests"
Cohesion: 0.13
Nodes (5): GatewayTestCase, BulkReviewTests, FirstSignInTests, SignInTests, decrypt_credential()

### Community 86 - "AlertTests"
Cohesion: 0.24
Nodes (4): is_alert(), start(), AlertTests, fake_opa()

### Community 87 - ".run_with"
Cohesion: 0.13
Nodes (6): _checkpointer(), execute(), _lock(), PrivacyTests, RestartTests, stop_then_read()

### Community 88 - "Operations"
Cohesion: 0.11
Nodes (19): Audit anchor, Backups and restore, Deploy and rollback, First production setup, GitHub Actions, Health and monitoring, Known gaps, Load, security, and recovery checks (+11 more)

### Community 90 - "verify_chain"
Cohesion: 0.18
Nodes (4): verify_chain(), Command, run_together(), task()

### Community 91 - "Scene.tsx"
Cohesion: 0.16
Nodes (18): buildScene(), canvas2d(), cloudSprite(), CROSS, disc(), DOLPHIN, FLAP, GULL (+10 more)

### Community 94 - "webhooks/page.tsx"
Cohesion: 0.17
Nodes (12): addressOf(), API_BASE, DatadogPayload(), Endpoint, SlackLink, Source, sourceLabel(), SOURCES (+4 more)

### Community 96 - "hybrid_search"
Cohesion: 0.11
Nodes (12): cosine_similarity(), hybrid_search(), _keyword_candidates(), keyword_search(), mmr_rerank(), reciprocal_rank_fusion(), _row(), _runbook_filter() (+4 more)

### Community 97 - "agent"
Cohesion: 0.15
Nodes (13): build, command, container_name, env_file, environment, extra_hosts, volumes, environment (+5 more)

### Community 98 - "User"
Cohesion: 0.03
Nodes (43): end_user_sessions(), APIKey, Invite, Team, Meta, APIKeySerializer, Meta, CreateAPIKeySerializer (+35 more)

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
Cohesion: 0.10
Nodes (14): chunk_text(), extract_text_from_event(), simple_token_count(), load(), chunk_and_embed(), get_model(), _load(), _load_in_background() (+6 more)

### Community 111 - "services"
Cohesion: 0.11
Nodes (17): container_name, profiles, container_name, ports, container_name, profiles, container_name, container_name (+9 more)

### Community 117 - "can_ask"
Cohesion: 0.33
Nodes (3): can_ask(), grant_for(), offerable()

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
Nodes (31): NeedsClientDetails, ServerUnavailable, McpOAuthClient, Meta, check_url(), client_metadata(), client_metadata_url(), disconnect() (+23 more)

### Community 124 - "execute_action"
Cohesion: 0.23
Nodes (4): _as_result(), execute_action(), run_action(), ExecuteTests

### Community 125 - "check-contrast.mjs"
Cohesion: 0.22
Nodes (4): css, failures, luminance(), ratio()

### Community 126 - "worker"
Cohesion: 0.17
Nodes (16): environment, environment, environment, AUDIT_ANCHOR_DIR, EMBEDDING_URL, environment, worker, environment (+8 more)

### Community 127 - "steps"
Cohesion: 0.36
Nodes (9): steps, steps, steps, steps, if, name, run, uses (+1 more)

### Community 129 - "API"
Cohesion: 0.50
Nodes (3): Added 2026-12-17 (branch `fix/end-to-end`), API, MCP gateway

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

### Community 143 - "FakeProvider"
Cohesion: 0.11
Nodes (9): FakeProvider, create_jira_issue(), get_deployment_status(), list_deployment_revisions(), restart_deployment(), rollback_deployment(), _safe(), scale_deployment() (+1 more)

### Community 146 - "ToolList.tsx"
Cohesion: 0.16
Nodes (12): Tool, Filter, FILTERS, matches(), Props, says(), STATUS, RISK (+4 more)

### Community 147 - "Organization"
Cohesion: 0.05
Nodes (22): Organization, Event, Meta, SlackUser, Meta, WebhookEndpoint, Meta, EventSerializer (+14 more)

### Community 148 - "embedder"
Cohesion: 0.29
Nodes (7): build, command, env_file, image, restart, volumes, embedder

### Community 149 - "Item table"
Cohesion: 0.13
Nodes (7): AgentTestCase, ApprovalTests, KnowledgeSearchRunTests, NameLookupTests, TriageFailureTests, UsageTests, Item table

### Community 150 - "backup"
Cohesion: 0.17
Nodes (12): container_name, depends_on, entrypoint, environment, image, restart, volumes, DB_HOST (+4 more)

### Community 153 - "x-e2e-env"
Cohesion: 0.15
Nodes (13): x-e2e-env, AI_API_BASE, AI_API_KEY, AI_MODEL, ALLOWED_HOSTS, BACKEND_URL, CORS_ALLOWED_ORIGINS, DEBUG (+5 more)

### Community 155 - "McpServerSerializer"
Cohesion: 0.15
Nodes (6): NeedsSignIn, McpServerSerializer, Meta, connection_status(), waiting_for_review(), AlertAccountView

### Community 156 - "Integration"
Cohesion: 0.17
Nodes (9): undo_problem(), Integration, Meta, IntegrationSerializer, Meta, Open, End-to-end fix (branch `fix/end-to-end`, started 2026-12-17), Needs the owner (+1 more)

### Community 158 - "jobs"
Cohesion: 0.25
Nodes (8): runs-on, services, runs-on, runs-on, jobs, backend, containers, e2e

### Community 159 - "redis"
Cohesion: 0.33
Nodes (6): command, container_name, image, ports, volumes, redis

### Community 163 - "DocumentTests"
Cohesion: 0.11
Nodes (7): score(), BenchmarkTests, BENCHMARKS_FOR(), search(), DocumentTests, ManualIngestTests, RemoteModelTests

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

### Community 168 - "Command"
Cohesion: 0.33
Nodes (3): Command, hybrid(), keyword()

### Community 171 - "choose"
Cohesion: 0.13
Nodes (8): clean_citations(), _source_url(), ResultLineTests, line(), SmallTextTests, tool(), choose(), UsableTool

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
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1135 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **50 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Continue from here (2026-12-17, end of session 1)` connect `executor.py` to `runbooks/tasks.py`, `Runbook`, `McpTool`, `Notice`, `agent/views.py`, `guard.py`, `graph.py`, `Integration`?**
  _High betweenness centrality (0.146) - this node is a cross-community bridge._
- **Are the 42 inferred relationships involving `User` (e.g. with `RegisterSerializer` and `UpdateProfileSerializer`) actually correct?**
  _`User` has 42 INFERRED edges - model-reasoned connections that need verification._
- **What connects `PGPASSWORD`, `PGPASSWORD`, `PGPASSWORD` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `with` be split into smaller, more focused modules?**
  _Cohesion score 0.045328399629972246 - nodes in this community are weakly interconnected._
- **Why does `Proposal()` connect `Notice` to `executor.py`, `Panel`, `connectors/page.tsx`, `ui.tsx`, `webhooks/page.tsx`?**
  _High betweenness centrality (0.144) - this node is a cross-community bridge._
- **Are the 36 inferred relationships involving `Organization` (e.g. with `RegisterSerializer` and `AccountTests`) actually correct?**
  _`Organization` has 36 INFERRED edges - model-reasoned connections that need verification._
- **Should `services` be split into smaller, more focused modules?**
  _Cohesion score 0.05603864734299517 - nodes in this community are weakly interconnected._