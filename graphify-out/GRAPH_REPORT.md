# Graph Report - AgentOPSYN  (2026-12-17)

## Corpus Check
- 241 files · ~105,001 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 12 file(s) not represented in the graph (top: (none) 6, .rego 2, .example 1)

## Summary
- 2877 nodes · 7011 edges · 176 communities (114 shown, 62 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 403 edges (avg confidence: 0.93)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `07fd93b2`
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
- [id]/page.tsx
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
- json
- ActionTestCase
- ci.yml
- client.py
- AccountTests
- APIKey
- icons.tsx
- Known issues
- tools.py
- copilot-instructions.md
- service.py
- executor.py
- GuardTests
- accounts/serializers.py
- graph.py
- get_model
- SimpleTestCase
- integrations/tests.py
- dashboard/page.tsx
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
- LlmTests
- healthcheck
- integrations/views.py
- fit
- audit_anchor.py
- actions.py
- vscode-extension/package.json
- ToolList.tsx
- frontend/AGENTS.md
- lock.sh
- ui.tsx
- WebhookEndpointSerializer
- SignInTests
- AlertTests
- re
- Operations
- .run_with
- agent/tests.py
- Scene.tsx
- AgentRunSerializer
- heartbeat.py
- AppShell.tsx
- McpTool
- EmbeddedSearchTests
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
- Organization
- EmbeddingTaskTests
- FakeProvider
- _verify
- SignedWebhookView
- ApprovalTests
- WebhookTests
- SlackCommandTests
- HonestResultTests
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
- score
- Slack app
- verify_restore.sh
- AgentOPSYN for VS Code
- backup.sh
- restore.sh
- embedder
- MemberTests
- _look_up_names
- choose
- TestCase
- embedder
- Item table
- backup
- HealthTests
- HybridSearchTests
- catalog.py
- AlertIntakeTests
- McpServerSerializer
- override_settings
- Handler
- SlackUserAdminTests
- redis
- execute_action
- Continue from here (2026-12-17, end of session 1)
- API
- redis
- record_version_snapshot
- ActionFailed
- SlackUserView

## God Nodes (most connected - your core abstractions)
1. `said()` - 61 edges
2. `Notice()` - 58 edges
3. `errorText()` - 52 edges
4. `McpTool` - 46 edges
5. `Item table` - 44 edges
6. `User` - 44 edges
7. `GatewayError` - 43 edges
8. `Organization` - 42 edges
9. `Panel()` - 40 edges
10. `api()` - 40 edges

## Surprising Connections (you probably didn't know these)
- `Checked on 2026-12-09 (Docker, owner's machine)` --references--> `ChatToolPermissionTests`  [INFERRED]
  PROGRESS.md → backend/agent/tests.py
- `Code map` --references--> `_read()`  [INFERRED]
  AGENTS.md → backend/agent/graph.py
- `Item table` --references--> `EmbeddedSearchTests`  [INFERRED]
  PROGRESS.md → backend/knowledge/tests.py
- `Item table` --references--> `RequeueTests`  [INFERRED]
  PROGRESS.md → backend/knowledge/tests.py
- `Item table` --references--> `RemoteModelTests`  [INFERRED]
  PROGRESS.md → backend/knowledge/tests.py

## Import Cycles
- 2-file cycle: `backend/backend/__init__.py -> backend/backend/celery.py -> backend/backend/__init__.py`

## Communities (176 total, 62 thin omitted)

### Community 0 - "with"
Cohesion: 0.05
Nodes (46): environment, if, needs, runs-on, steps, env, REGISTRY, build_args (+38 more)

### Community 1 - "agent/views.py"
Cohesion: 0.10
Nodes (16): QueryLog, QueryLogSerializer, Meta, RunSummarySerializer, Meta, AlertRunListView, CancelQueryView, _error() (+8 more)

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
Cohesion: 0.09
Nodes (4): ConversationTests, InjectionTests, QuestionTests, said()

### Community 7 - "Runbook"
Cohesion: 0.07
Nodes (16): build_runbook_prompt_from_query(), generate_runbook_content(), Runbook, Meta, RunbookVersion, Meta, create_draft_from_action(), publish() (+8 more)

### Community 8 - "AgentOPSYN"
Cohesion: 0.22
Nodes (9): Connect tools (MCP), Contribution, Notes, Project docs, RunWISE, Slack and VS Code, Start, Status (+1 more)

### Community 9 - "Panel"
Cohesion: 0.13
Nodes (48): AlertsPage(), RunbookPage(), FILTERS, Runbook, RunbooksPage(), SearchResult, ApiKey, ApiKeysPage() (+40 more)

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
Cohesion: 0.11
Nodes (33): b, PageError(), ToolRow(), AlertIcon, ExternalIcon, InfoIcon, ShieldIcon, ToolIcon (+25 more)

### Community 16 - "Progress"
Cohesion: 0.14
Nodes (14): Checked on 2026-12-08 (Docker, owner's machine), Checked on 2026-12-09 (Docker, owner's machine), Checked on 2026-12-13 (Docker, owner's machine), Continue from here, End-to-end fix (branch `fix/end-to-end`, started 2026-12-17), Keep this file true, Open questions, Phase 0 results (+6 more)

### Community 17 - "AgentRun"
Cohesion: 0.11
Nodes (19): Migration, AgentRun, Meta, cancel(), _checkpointer(), create_tables(), enqueue(), execute() (+11 more)

### Community 18 - "gateway/views.py"
Cohesion: 0.05
Nodes (41): _hash(), record(), verify_chain(), Command, AuditEntry, Meta, McpServer, Meta (+33 more)

### Community 19 - "frontend/README.md"
Cohesion: 0.50
Nodes (3): Deploy on Vercel, Getting Started, Learn More

### Community 28 - "[id]/page.tsx"
Cohesion: 0.12
Nodes (11): nextConfig, ConnectorCallbackPage(), Runbook, Version, ArrowLeftIcon, RUN_STATUS, RUNBOOK_STATUS, RunStatus (+3 more)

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

### Community 37 - "retriever.py"
Cohesion: 0.19
Nodes (11): cosine_similarity(), encode_query(), hybrid_search(), _keyword_candidates(), keyword_search(), mmr_rerank(), _row(), _runbook_filter() (+3 more)

### Community 39 - "uuid"
Cohesion: 0.06
Nodes (23): Migration, Migration, Migration, Migration, Migration, Migration, Migration, Migration (+15 more)

### Community 40 - "json"
Cohesion: 0.18
Nodes (8): _arguments(), _best_match(), _call_key(), _fix_repos(), investigate(), _last_failure(), _wanted(), Fixed on 2026-12-09

### Community 41 - "ActionTestCase"
Cohesion: 0.16
Nodes (5): _retry_safe(), ActionTestCase, ApproveTests, PagingTests, RejectTests

### Community 42 - "ci.yml"
Cohesion: 0.18
Nodes (10): runs-on, jobs, containers, name, on, pull_request, push, permissions (+2 more)

### Community 43 - "client.py"
Cohesion: 0.07
Nodes (7): _GuardedBackend, GuardedTransport, _is_dev_host(), is_public_ip(), _LimitedStream, timeout_seconds(), UnsafeAddress

### Community 45 - "APIKey"
Cohesion: 0.14
Nodes (6): APIKey, APIKeySerializer, Meta, CreateAPIKeySerializer, APIKeyListCreateView, APIKeyAuthentication

### Community 46 - "icons.tsx"
Cohesion: 0.10
Nodes (31): SECTIONS, SettingsLayout(), AuthLayout(), NotFound(), AgentChat(), chatOf(), EXAMPLES, merge() (+23 more)

### Community 47 - "Known issues"
Cohesion: 0.13
Nodes (13): undo_problem(), Integration, Meta, IntegrationSerializer, Meta, Accepted limits, Fixed earlier, Fixed on 2026-12-04 (+5 more)

### Community 48 - "tools.py"
Cohesion: 0.15
Nodes (12): _allow_null(), _clip(), _compact(), compact_schema(), _dumps(), _fit_json(), _fit_text(), _main_list() (+4 more)

### Community 50 - "service.py"
Cohesion: 0.06
Nodes (29): FakeGateway, span(), call_tool(), work(), _leaf_errors(), _limit_result(), _list_all(), list_tools() (+21 more)

### Community 51 - "executor.py"
Cohesion: 0.17
Nodes (20): _actor(), _audit(), _begin(), check_action(), _check_interval(), _check_later(), _fail(), _final_failure() (+12 more)

### Community 52 - "GuardTests"
Cohesion: 0.11
Nodes (8): _choices(), keep_unchanged(), screen_arguments(), _source(), _walk(), _warning(), GuardTests, screen()

### Community 53 - "accounts/serializers.py"
Cohesion: 0.09
Nodes (11): Invite, Team, Meta, hash_token(), InviteSerializer, Meta, RegisterSerializer, TeamSerializer (+3 more)

### Community 54 - "graph.py"
Cohesion: 0.12
Nodes (25): _after_investigate(), answer(), approval(), _ask(), on_wait(), _ask_person(), ask_tools(), build() (+17 more)

### Community 55 - "get_model"
Cohesion: 0.19
Nodes (6): get_model(), _load(), _load_in_background(), ModelNotReady, RemoteModel, find_duplicate()

### Community 57 - "integrations/tests.py"
Cohesion: 0.11
Nodes (10): get_adapter(), SlackUser, Meta, _slack_answer_text(), sign(), SignatureTests, SlackAnswerTests, _hmac_sha256() (+2 more)

### Community 58 - "dashboard/page.tsx"
Cohesion: 0.19
Nodes (18): data(), isReady(), Loaded, Metric(), OverviewPage(), Question, Runbook, SERVER_STATUS (+10 more)

### Community 59 - "approvals/views.py"
Cohesion: 0.09
Nodes (18): AuditLog, Meta, AgentActionSerializer, Meta, AuditLogSerializer, Meta, ActionDetailView, ActionStatusView (+10 more)

### Community 60 - "api.ts"
Cohesion: 0.22
Nodes (14): ResetForm(), ResetPage(), ApiError, BASE_URL, fetchWithAuth(), firstMessage(), goToLogin(), logout() (+6 more)

### Community 61 - "db"
Cohesion: 0.19
Nodes (17): depends_on, condition, db, opa, redis, depends_on, condition, condition (+9 more)

### Community 62 - "frontend"
Cohesion: 0.20
Nodes (10): NEXT_PUBLIC_API_URL, build, container_name, depends_on, environment, ports, stdin_open, tty (+2 more)

### Community 63 - "os"
Cohesion: 0.08
Nodes (3): _Noop, env_list(), main()

### Community 64 - "llm.py"
Cohesion: 0.14
Nodes (14): AgentStop, check_org_limits(), _check_run_limits(), complete(), _error_code(), is_configured(), LimitReached, _litellm() (+6 more)

### Community 65 - "User"
Cohesion: 0.07
Nodes (14): User, redact(), PolicyUnavailable, McpConnection, Meta, OAuthState, ToolGrant, Meta (+6 more)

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
Cohesion: 0.06
Nodes (19): IsAdmin, IsAdminOrEngineer, EventSerializer, Meta, EventDetailView, EventListView, SlackUserDetailView, WebhookEndpointDetailView (+11 more)

### Community 74 - "fit"
Cohesion: 0.16
Nodes (5): _evidence(), EvidenceFitTests, fit(), _prune(), result_text()

### Community 75 - "audit_anchor.py"
Cohesion: 0.14
Nodes (10): append(), _enabled(), _key(), _mac(), _path(), verify(), verify_all(), anchor() (+2 more)

### Community 76 - "actions.py"
Cohesion: 0.07
Nodes (32): create_jira_issue(), _deployment(), _earlier_templates(), _env(), get_deployment_status(), _jira_auth(), _k8s_request(), list_deployment_revisions() (+24 more)

### Community 77 - "vscode-extension/package.json"
Cohesion: 0.07
Nodes (26): activationEvents, default, description, type, default, description, type, categories (+18 more)

### Community 78 - "ToolList.tsx"
Cohesion: 0.17
Nodes (26): ConnectorsPage(), ActivityLog(), Entry, Catalogue(), Props, Props, ServerCard(), STATUS (+18 more)

### Community 83 - "ui.tsx"
Cohesion: 0.14
Nodes (21): AccountPage(), LoginPage(), MODES, RegisterPage(), EyeIcon, EyeOffIcon, KeyIcon, PasswordField() (+13 more)

### Community 84 - "WebhookEndpointSerializer"
Cohesion: 0.40
Nodes (3): WebhookEndpointSerializer, Meta, WebhookEndpointView

### Community 85 - "SignInTests"
Cohesion: 0.12
Nodes (4): GatewayTestCase, BulkReviewTests, FirstSignInTests, SignInTests

### Community 86 - "AlertTests"
Cohesion: 0.29
Nodes (3): start(), AlertTests, fake_opa()

### Community 87 - "re"
Cohesion: 0.15
Nodes (4): clean_citations(), _logins(), _repo_match(), _runbooks_asked_for()

### Community 88 - "Operations"
Cohesion: 0.11
Nodes (19): Audit anchor, Backups and restore, Deploy and rollback, First production setup, GitHub Actions, Health and monitoring, Known gaps, Load, security, and recovery checks (+11 more)

### Community 89 - ".run_with"
Cohesion: 0.19
Nodes (3): PrivacyTests, RestartTests, stop_then_read()

### Community 90 - "agent/tests.py"
Cohesion: 0.16
Nodes (5): is_alert(), RunStep, Meta, ToolRequest, Meta

### Community 91 - "Scene.tsx"
Cohesion: 0.16
Nodes (18): buildScene(), canvas2d(), cloudSprite(), CROSS, disc(), DOLPHIN, FLAP, GULL (+10 more)

### Community 92 - "AgentRunSerializer"
Cohesion: 0.15
Nodes (6): AgentRunSerializer, Meta, RunActionSerializer, ToolRequestSerializer, waiting_for(), AlertRunDetailView

### Community 93 - "heartbeat.py"
Cohesion: 0.08
Nodes (7): alive(), last_seen(), start(), _start_heartbeat(), HealthCheckMiddleware, health(), ready()

### Community 94 - "AppShell.tsx"
Cohesion: 0.13
Nodes (31): ApprovalsPage(), asRunAction(), QueuedAction, AskPage(), SignedInLayout(), AppShell(), isCurrent(), NAV (+23 more)

### Community 97 - "agent"
Cohesion: 0.15
Nodes (13): build, command, container_name, env_file, environment, extra_hosts, volumes, environment (+5 more)

### Community 98 - "accounts/views.py"
Cohesion: 0.05
Nodes (29): end_access_token(), end_user_sessions(), EndableJWTAuthentication, UpdateProfileSerializer, Meta, UserSerializer, Meta, _admins_left() (+21 more)

### Community 99 - "integrations/tasks.py"
Cohesion: 0.11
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
Cohesion: 0.17
Nodes (12): with, build-args, cache, cache-dependency-path, cache-from, cache-to, context, file (+4 more)

### Community 107 - "extension.js"
Cohesion: 0.25
Nodes (11): activate(), apiKey(), ask(), baseUrl(), escapeHtml(), FINAL, request(), showAnswer() (+3 more)

### Community 108 - "backend"
Cohesion: 0.18
Nodes (11): runs-on, services, env, image, options, ports, POSTGRES_DB, POSTGRES_PASSWORD (+3 more)

### Community 109 - "Organization"
Cohesion: 0.05
Nodes (25): Organization, Event, Meta, WebhookEndpoint, Meta, chunk_text(), extract_text_from_event(), simple_token_count() (+17 more)

### Community 112 - "_verify"
Cohesion: 0.21
Nodes (10): _as_json(), _before_state(), _call_check(), _deployment_check(), _find_tool(), _matches(), _result_text(), _tool() (+2 more)

### Community 113 - "SignedWebhookView"
Cohesion: 0.26
Nodes (3): _ingest(), SignedWebhookView, TestAlertView

### Community 117 - "HonestResultTests"
Cohesion: 0.42
Nodes (3): HonestResultTests, slow(), slow()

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
Cohesion: 0.06
Nodes (35): NeedsClientDetails, ServerUnavailable, McpOAuthClient, Meta, check_url(), make_client(), client_metadata(), client_metadata_url() (+27 more)

### Community 125 - "check-contrast.mjs"
Cohesion: 0.22
Nodes (4): css, failures, luminance(), ratio()

### Community 126 - "worker"
Cohesion: 0.17
Nodes (16): environment, environment, environment, AUDIT_ANCHOR_DIR, EMBEDDING_URL, environment, worker, environment (+8 more)

### Community 127 - "steps"
Cohesion: 0.38
Nodes (7): steps, steps, steps, name, run, uses, working-directory

### Community 130 - "score"
Cohesion: 0.24
Nodes (6): score(), hybrid(), keyword(), BenchmarkTests, BENCHMARKS_FOR(), search()

### Community 131 - "Slack app"
Cohesion: 0.33
Nodes (6): 1. Create the app, 2. Link people, 3. What Slack sends, Not tested, Security notes, Slack app

### Community 135 - "AgentOPSYN for VS Code"
Cohesion: 0.50
Nodes (3): Develop, RunWISE for VS Code, Use it

### Community 142 - "embedder"
Cohesion: 0.29
Nodes (7): build, command, container_name, env_file, extra_hosts, volumes, embedder

### Community 144 - "_look_up_names"
Cohesion: 0.10
Nodes (11): _id_fields(), _look_up_names(), _search_for(), _takes_only_query(), _title_lookup(), _with_searches(), NameLookupTests, RepoNameTests (+3 more)

### Community 145 - "choose"
Cohesion: 0.21
Nodes (7): _source_url(), SmallTextTests, choose(), closeness(), describe(), _tool_vector(), UsableTool

### Community 147 - "TestCase"
Cohesion: 0.12
Nodes (6): TeamTests, ResultLineTests, line(), ProductionHealthTests, SlackReplyTaskTests, WebhookEndpointTests

### Community 148 - "embedder"
Cohesion: 0.29
Nodes (7): build, command, env_file, image, restart, volumes, embedder

### Community 149 - "Item table"
Cohesion: 0.11
Nodes (9): beat(), loop(), AgentTestCase, KnowledgeSearchRunTests, TriageFailureTests, UsageTests, WorkerDownTests, DocumentTests (+1 more)

### Community 150 - "backup"
Cohesion: 0.17
Nodes (12): container_name, depends_on, entrypoint, environment, image, restart, volumes, DB_HOST (+4 more)

### Community 155 - "McpServerSerializer"
Cohesion: 0.22
Nodes (4): McpServerSerializer, Meta, connection_status(), waiting_for_review()

### Community 159 - "redis"
Cohesion: 0.33
Nodes (6): command, container_name, image, ports, volumes, redis

### Community 160 - "execute_action"
Cohesion: 0.23
Nodes (4): _as_result(), execute_action(), run_action(), ExecuteTests

### Community 163 - "Continue from here (2026-12-17, end of session 1)"
Cohesion: 0.40
Nodes (3): ran(), UndoActionView, Continue from here (2026-12-17, end of session 1)

### Community 164 - "API"
Cohesion: 0.50
Nodes (3): Added 2026-12-17 (branch `fix/end-to-end`), API, MCP gateway

### Community 165 - "redis"
Cohesion: 0.40
Nodes (5): command, image, restart, volumes, redis

## Knowledge Gaps
- **3 isolated node(s):** `PGPASSWORD`, `PGPASSWORD`, `PGPASSWORD`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1049 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **62 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Continue from here (2026-12-17, end of session 1)` connect `Continue from here (2026-12-17, end of session 1)` to `Runbook`, `Notice`, `_verify`, `AgentRun`, `Progress`, `executor.py`, `GuardTests`, `graph.py`?**
  _High betweenness centrality (0.165) - this node is a cross-community bridge._
- **Are the 24 inferred relationships involving `McpTool` (e.g. with `usable_tools()` and `UsableTool`) actually correct?**
  _`McpTool` has 24 INFERRED edges - model-reasoned connections that need verification._
- **What connects `PGPASSWORD`, `PGPASSWORD`, `PGPASSWORD` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `with` be split into smaller, more focused modules?**
  _Cohesion score 0.045328399629972246 - nodes in this community are weakly interconnected._
- **Why does `Proposal()` connect `Notice` to `Panel`, `Continue from here (2026-12-17, end of session 1)`, `AppShell.tsx`, `ToolList.tsx`?**
  _High betweenness centrality (0.162) - this node is a cross-community bridge._
- **Should `agent/views.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10384068278805121 - nodes in this community are weakly interconnected._
- **Why does `McpTool` connect `gateway/views.py` to `User`, `ActionTestCase`, `McpServerSerializer`, `.ready_tool`, `_look_up_names`, `choose`, `tools.py`, `executor.py`, `_verify`, `service.py`, `graph.py`, `SignInTests`, `integrations/tests.py`, `agent/tests.py`, `approvals/views.py`, `McpTool`?**
  _High betweenness centrality (0.041) - this node is a cross-community bridge._