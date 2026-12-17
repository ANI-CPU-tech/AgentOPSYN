# Graph Report - AgentOPSYN  (2026-12-17)

## Corpus Check
- 234 files · ~98,867 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 12 file(s) not represented in the graph (top: (none) 6, .rego 2, .example 1)

## Summary
- 2728 nodes · 6799 edges · 155 communities (113 shown, 42 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 559 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `d88f0587`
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
- ToolList.tsx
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
- User
- RepoNameTests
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
- accounts/views.py
- record
- WorkerDownTests
- graph.py
- check_action
- executor.py
- GatewayError
- dashboard/page.tsx
- approvals/views.py
- runbooks/page.tsx
- db
- frontend
- os
- .make_action
- agent/tests.py
- services
- web
- scheduler
- worker
- WebhookTests
- LlmTests
- redis
- Embedding
- time
- audit_anchor.py
- actions.py
- vscode-extension/package.json
- .api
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
- errorText
- McpTool
- execute
- agent
- observability.py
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
- AgentChat.tsx
- FakeProvider
- _title_lookup
- compact_schema
- AgentTestCase
- services
- SlackCommandTests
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
- Integration
- HealthTests
- hybrid_search
- Slack app
- AlertIntakeTests
- knowledge/migrations/0001_initial.py
- verify_restore.sh
- AgentOPSYN for VS Code
- backup.sh
- restore.sh
- execute_action
- ActionFailed
- snapshot
- _source_url
- RunStep
- clean_old_sign_ins
- clean_citations
- backup
- HonestResultTests
- heartbeat.py
- EvidenceFitTests
- encrypt_credential
- catalog.py

## God Nodes (most connected - your core abstractions)
1. `User` - 59 edges
2. `said()` - 59 edges
3. `Organization` - 58 edges
4. `McpTool` - 57 edges
5. `Notice()` - 51 edges
6. `AgentRun` - 49 edges
7. `buttonClass()` - 47 edges
8. `GatewayError` - 45 edges
9. `AgentAction` - 43 edges
10. `errorText()` - 43 edges

## Surprising Connections (you probably didn't know these)
- `Code map` --references--> `_read()`  [INFERRED]
  AGENTS.md → backend/agent/graph.py
- `Checked on 2026-12-09 (Docker, owner's machine)` --references--> `ChatToolPermissionTests`  [INFERRED]
  PROGRESS.md → backend/agent/tests.py
- `Fixed on 2026-12-09` --references--> `_arguments()`  [INFERRED]
  docs/KNOWN_ISSUES.md → backend/agent/graph.py
- `Fixed on 2026-12-09` --references--> `_look_up_names()`  [INFERRED]
  docs/KNOWN_ISSUES.md → backend/agent/graph.py
- `Fixed on 2026-12-09` --references--> `_title_lookup()`  [INFERRED]
  docs/KNOWN_ISSUES.md → backend/agent/graph.py

## Import Cycles
- 2-file cycle: `backend/backend/__init__.py -> backend/backend/celery.py -> backend/backend/__init__.py`

## Communities (155 total, 42 thin omitted)

### Community 0 - "with"
Cohesion: 0.05
Nodes (46): environment, if, needs, runs-on, steps, env, REGISTRY, build_args (+38 more)

### Community 1 - "agent/views.py"
Cohesion: 0.07
Nodes (21): AgentRunSerializer, Meta, QueryLogSerializer, Meta, RunActionSerializer, RunSummarySerializer, Meta, ToolRequestSerializer (+13 more)

### Community 2 - "runner.py"
Cohesion: 0.11
Nodes (13): Migration, _checkpointer(), create_tables(), expire_permission_requests(), expire_queued(), _finish(), _live_runs(), _lock() (+5 more)

### Community 4 - "db"
Cohesion: 0.20
Nodes (10): container_name, environment, image, ports, restart, volumes, POSTGRES_DB, POSTGRES_PASSWORD (+2 more)

### Community 5 - "BaseAdapter"
Cohesion: 0.09
Nodes (6): BaseAdapter, DatadogAdapter, GitHubAdapter, JiraAdapter, NotionAdapter, SlackAdapter

### Community 6 - ".ask"
Cohesion: 0.10
Nodes (4): ConversationTests, InjectionTests, QuestionTests, said()

### Community 7 - "runbooks/views.py"
Cohesion: 0.10
Nodes (15): IsAdmin, IsAdminOrEngineer, RunbookVersion, Meta, RunbookSerializer, Meta, RunbookVersionSerializer, Meta (+7 more)

### Community 8 - "AgentOPSYN"
Cohesion: 0.22
Nodes (9): Connect tools (MCP), Contribution, Notes, Project docs, RunWISE, Slack and VS Code, Start, Status (+1 more)

### Community 9 - "ToolList.tsx"
Cohesion: 0.19
Nodes (19): Props, Props, ServerCard(), STATUS, Catalog, Connector, Server, Tool (+11 more)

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
Cohesion: 0.17
Nodes (22): ToolRow(), AlertIcon, ExternalIcon, InfoIcon, ToolIcon, actionLabel(), ActionStatus, minutesAndSeconds() (+14 more)

### Community 16 - "Progress"
Cohesion: 0.14
Nodes (14): Checked on 2026-12-08 (Docker, owner's machine), Checked on 2026-12-09 (Docker, owner's machine), Checked on 2026-12-13 (Docker, owner's machine), Continue from here, End-to-end fix (branch `fix/end-to-end`, started 2026-12-17), Keep this file true, Open questions, Phase 0 results (+6 more)

### Community 17 - "service.py"
Cohesion: 0.06
Nodes (25): _recheck_for_approval(), NotAllowed, McpConnection, Meta, ToolGrant, Meta, mark_needs_sign_in(), approval_problem() (+17 more)

### Community 18 - "gateway/views.py"
Cohesion: 0.06
Nodes (28): AuditEntrySerializer, Meta, BulkReviewSerializer, BulkToolSerializer, CallbackSerializer, McpServerSerializer, Meta, McpToolSerializer (+20 more)

### Community 19 - "frontend/README.md"
Cohesion: 0.50
Nodes (3): Deploy on Vercel, Getting Started, Learn More

### Community 28 - "webhooks/page.tsx"
Cohesion: 0.12
Nodes (39): RunbookPage(), ApiKey, ApiKeysPage(), Invite, inviteState(), ROLE_HELP, Team, TeamSettings() (+31 more)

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
Cohesion: 0.10
Nodes (11): _keyword_candidates(), keyword_search(), _row(), _runbook_filter(), shannon_entropy(), _vector(), _vector_candidates(), EmbeddingSerializer (+3 more)

### Community 39 - "User"
Cohesion: 0.05
Nodes (26): Migration, Migration, Team, Meta, User, hash_token(), is_alert(), Migration (+18 more)

### Community 40 - "RepoNameTests"
Cohesion: 0.19
Nodes (3): _repo_match(), NameLookupTests, RepoNameTests

### Community 41 - "llm.py"
Cohesion: 0.14
Nodes (15): AgentStop, check_org_limits(), _check_run_limits(), complete(), _error_code(), is_configured(), LimitReached, _litellm() (+7 more)

### Community 42 - "ci.yml"
Cohesion: 0.18
Nodes (10): runs-on, jobs, containers, name, on, pull_request, push, permissions (+2 more)

### Community 43 - "net.py"
Cohesion: 0.07
Nodes (8): check_url(), _GuardedBackend, GuardedTransport, _is_dev_host(), is_public_ip(), _LimitedStream, UnsafeAddress, AddressTests

### Community 45 - "server.py"
Cohesion: 0.24
Nodes (9): create_jira_issue(), get_deployment_status(), list_deployment_revisions(), main(), restart_deployment(), rollback_deployment(), _safe(), scale_deployment() (+1 more)

### Community 46 - "icons.tsx"
Cohesion: 0.08
Nodes (37): nextConfig, SignedInLayout(), SECTIONS, SettingsLayout(), AuthLayout(), NotFound(), AppShell(), isCurrent() (+29 more)

### Community 47 - "Fixed on 2026-12-09"
Cohesion: 0.21
Nodes (5): _best_match(), _last_failure(), _wanted(), FailedCallRecoveryTests, Fixed on 2026-12-09

### Community 48 - "tools.py"
Cohesion: 0.13
Nodes (17): choose(), closeness(), describe(), _dumps(), fit(), _fit_json(), _fit_text(), _main_list() (+9 more)

### Community 50 - "LearnTests"
Cohesion: 0.12
Nodes (6): create_draft_from_action(), DraftTests, LearnTests, RegenerateTests, RunbookTestCase, VersionTests

### Community 51 - "accounts/views.py"
Cohesion: 0.05
Nodes (25): Invite, InviteSerializer, Meta, RegisterSerializer, TeamSerializer, Meta, UpdateProfileSerializer, Meta (+17 more)

### Community 52 - "record"
Cohesion: 0.10
Nodes (12): _hash(), record(), anchor(), redact(), verify_chain(), AuditEntry, Meta, disconnect() (+4 more)

### Community 53 - "WorkerDownTests"
Cohesion: 0.35
Nodes (3): beat(), loop(), WorkerDownTests

### Community 54 - "graph.py"
Cohesion: 0.11
Nodes (30): _after_investigate(), answer(), approval(), _ask(), on_wait(), _ask_person(), ask_tools(), build() (+22 more)

### Community 55 - "check_action"
Cohesion: 0.17
Nodes (20): _actor(), _audit(), _begin(), check_action(), _check_interval(), _check_later(), _fail(), _final_failure() (+12 more)

### Community 56 - "executor.py"
Cohesion: 0.16
Nodes (12): _as_json(), _before_state(), _call_check(), _deployment_check(), _find_tool(), _matches(), ran(), _result_text() (+4 more)

### Community 57 - "GatewayError"
Cohesion: 0.09
Nodes (18): FakeGateway, call_tool(), work(), _leaf_errors(), _limit_result(), _list_all(), list_tools(), _session() (+10 more)

### Community 58 - "dashboard/page.tsx"
Cohesion: 0.18
Nodes (19): data(), isReady(), Loaded, Metric(), OverviewPage(), Question, Runbook, SERVER_STATUS (+11 more)

### Community 59 - "approvals/views.py"
Cohesion: 0.10
Nodes (16): AuditLog, Meta, AgentActionSerializer, Meta, AuditLogSerializer, Meta, ActionDetailView, ActionStatusView (+8 more)

### Community 60 - "runbooks/page.tsx"
Cohesion: 0.15
Nodes (21): PageError(), LoginPage(), MODES, RegisterPage(), CopyIcon, EyeIcon, EyeOffIcon, PasswordField() (+13 more)

### Community 61 - "db"
Cohesion: 0.18
Nodes (17): depends_on, depends_on, condition, db, opa, redis, condition, condition (+9 more)

### Community 62 - "frontend"
Cohesion: 0.20
Nodes (10): NEXT_PUBLIC_API_URL, build, container_name, depends_on, environment, ports, stdin_open, tty (+2 more)

### Community 64 - ".make_action"
Cohesion: 0.16
Nodes (5): _retry_safe(), ActionTestCase, ApproveTests, PagingTests, RejectTests

### Community 65 - "agent/tests.py"
Cohesion: 0.13
Nodes (7): Organization, AgentRun, Meta, QueryLog, ToolRequest, Meta, SlackReplyTaskTests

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

### Community 70 - "WebhookTests"
Cohesion: 0.17
Nodes (8): get_adapter(), _slack_answer_text(), sign(), SignatureTests, SlackAnswerTests, _hmac_sha256(), _same(), verify_signature()

### Community 71 - "LlmTests"
Cohesion: 0.16
Nodes (3): LlmTests, ResultLineTests, line()

### Community 72 - "redis"
Cohesion: 0.21
Nodes (12): healthcheck, interval, retries, test, timeout, command, container_name, healthcheck (+4 more)

### Community 73 - "Embedding"
Cohesion: 0.13
Nodes (8): Embedding, Meta, build_runbook_prompt_from_query(), generate_runbook_content(), find_duplicate(), publish(), update_runbook(), generate_runbook()

### Community 74 - "time"
Cohesion: 0.21
Nodes (5): main(), one(), percentile(), call(), main()

### Community 75 - "audit_anchor.py"
Cohesion: 0.15
Nodes (9): append(), _enabled(), _key(), _mac(), _path(), verify(), verify_all(), Command (+1 more)

### Community 76 - "actions.py"
Cohesion: 0.07
Nodes (27): verify_github(), verify_jira(), verify_notion(), verify_slack(), create_jira_issue(), _deployment(), _earlier_templates(), _env() (+19 more)

### Community 77 - "vscode-extension/package.json"
Cohesion: 0.07
Nodes (26): activationEvents, default, description, type, default, description, type, categories (+18 more)

### Community 78 - ".api"
Cohesion: 0.14
Nodes (5): ApprovalTests, UsageTests, BulkReviewTests, PermissionTests, Item table

### Community 83 - "api"
Cohesion: 0.20
Nodes (16): ConnectorCallbackPage(), Runbook, Version, ArrowLeftIcon, api(), ApiError, BASE_URL, fetchWithAuth() (+8 more)

### Community 84 - "integrations/views.py"
Cohesion: 0.09
Nodes (18): Integration, Meta, SlackUser, Meta, WebhookEndpoint, Meta, EventSerializer, Meta (+10 more)

### Community 85 - "SignInTests"
Cohesion: 0.16
Nodes (3): GatewayTestCase, FirstSignInTests, SignInTests

### Community 87 - "APIKey"
Cohesion: 0.16
Nodes (6): APIKey, APIKeySerializer, Meta, CreateAPIKeySerializer, APIKeyListCreateView, APIKeyAuthentication

### Community 88 - "Operations"
Cohesion: 0.11
Nodes (19): Audit anchor, Backups and restore, Deploy and rollback, First production setup, GitHub Actions, Health and monitoring, Known gaps, Load, security, and recovery checks (+11 more)

### Community 89 - "GuardTests"
Cohesion: 0.11
Nodes (8): _choices(), keep_unchanged(), screen_arguments(), _source(), _walk(), _warning(), GuardTests, screen()

### Community 91 - "Scene.tsx"
Cohesion: 0.16
Nodes (18): buildScene(), canvas2d(), cloudSprite(), CROSS, disc(), DOLPHIN, FLAP, GULL (+10 more)

### Community 92 - "EmbeddingTaskTests"
Cohesion: 0.14
Nodes (4): BenchmarkTests, EmbeddingTaskTests, FakeModel, ManualIngestTests

### Community 94 - "errorText"
Cohesion: 0.19
Nodes (26): AlertsPage(), ApprovalsPage(), asRunAction(), QueuedAction, ConnectorsPage(), FILTERS, Runbook, RunbooksPage() (+18 more)

### Community 95 - "McpTool"
Cohesion: 0.11
Nodes (13): IdentifyTests, SmallTextTests, TitleLookupRunTests, read(), TitleLookupTests, UsableTool, Command, McpServer (+5 more)

### Community 96 - "execute"
Cohesion: 0.13
Nodes (7): cancel(), enqueue(), execute(), restart_stuck(), PrivacyTests, RestartTests, stop_then_read()

### Community 97 - "agent"
Cohesion: 0.29
Nodes (7): build, command, container_name, env_file, extra_hosts, volumes, agent

### Community 99 - "integrations/tasks.py"
Cohesion: 0.12
Nodes (16): _asking(), exponential_backoff(), _finished_run(), get_notion_page_text(), normalize_and_embed(), _permission_text(), _post_slack(), post_slack_answer() (+8 more)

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
Cohesion: 0.08
Nodes (17): Event, Meta, chunk_text(), extract_text_from_event(), simple_token_count(), Command, chunk_and_embed(), get_model() (+9 more)

### Community 110 - "AgentChat.tsx"
Cohesion: 0.29
Nodes (11): AskPage(), AgentChat(), chatOf(), EXAMPLES, merge(), BookIcon, SendIcon, SparkIcon (+3 more)

### Community 112 - "_title_lookup"
Cohesion: 0.18
Nodes (5): _id_fields(), _search_for(), _takes_only_query(), _title_lookup(), _with_searches()

### Community 113 - "compact_schema"
Cohesion: 0.12
Nodes (7): _arguments(), NullInputTests, _allow_null(), _clip(), _compact(), compact_schema(), _nullable()

### Community 114 - "AgentTestCase"
Cohesion: 0.21
Nodes (4): AgentTestCase, KnowledgeSearchRunTests, TriageFailureTests, fake_opa()

### Community 115 - "services"
Cohesion: 0.40
Nodes (5): command, image, restart, volumes, opa

### Community 116 - "SlackCommandTests"
Cohesion: 0.15
Nodes (3): SlackCommandTests, SlackUserAdminTests, WebhookEndpointTests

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
Cohesion: 0.08
Nodes (30): NeedsClientDetails, ServerUnavailable, McpOAuthClient, Meta, OAuthState, make_client(), client_metadata(), client_metadata_url() (+22 more)

### Community 125 - "check-contrast.mjs"
Cohesion: 0.22
Nodes (4): css, failures, luminance(), ratio()

### Community 126 - "worker"
Cohesion: 0.29
Nodes (7): worker, build, command, env_file, image, restart, volumes

### Community 127 - "steps"
Cohesion: 0.38
Nodes (7): steps, steps, steps, name, run, uses, working-directory

### Community 128 - "Integration"
Cohesion: 0.29
Nodes (7): Accepted limits, Fixed earlier, Fixed on 2026-12-04, Fixed on 2026-12-08, Fixed on 2026-12-13, Fixed on 2026-12-14, Known issues

### Community 130 - "hybrid_search"
Cohesion: 0.07
Nodes (11): score(), Command, hybrid(), keyword(), hybrid_search(), mmr_rerank(), reciprocal_rank_fusion(), BENCHMARKS_FOR() (+3 more)

### Community 131 - "Slack app"
Cohesion: 0.33
Nodes (6): 1. Create the app, 2. Link people, 3. What Slack sends, Not tested, Security notes, Slack app

### Community 135 - "AgentOPSYN for VS Code"
Cohesion: 0.50
Nodes (3): Develop, RunWISE for VS Code, Use it

### Community 142 - "execute_action"
Cohesion: 0.23
Nodes (4): _as_result(), execute_action(), run_action(), ExecuteTests

### Community 150 - "backup"
Cohesion: 0.18
Nodes (11): container_name, entrypoint, environment, image, restart, volumes, DB_HOST, DB_NAME (+3 more)

### Community 153 - "HonestResultTests"
Cohesion: 0.42
Nodes (3): HonestResultTests, slow(), slow()

### Community 154 - "heartbeat.py"
Cohesion: 0.18
Nodes (4): alive(), last_seen(), start(), _start_heartbeat()

### Community 156 - "encrypt_credential"
Cohesion: 0.14
Nodes (4): decrypt_credential(), encrypt_credential(), get_fernet(), WebhookTests

### Community 161 - "catalog.py"
Cohesion: 0.29
Nodes (3): as_list(), Connector, CatalogView

## Knowledge Gaps
- **3 isolated node(s):** `PGPASSWORD`, `PGPASSWORD`, `PGPASSWORD`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 997 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **42 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Continue from here (2026-12-17, end of session 1)` connect `executor.py` to `execute`, `Embedding`, `RunView.tsx`, `Progress`, `graph.py`, `check_action`, `GuardTests`?**
  _High betweenness centrality (0.164) - this node is a cross-community bridge._
- **Are the 37 inferred relationships involving `User` (e.g. with `RegisterSerializer` and `UpdateProfileSerializer`) actually correct?**
  _`User` has 37 INFERRED edges - model-reasoned connections that need verification._
- **What connects `PGPASSWORD`, `PGPASSWORD`, `PGPASSWORD` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `with` be split into smaller, more focused modules?**
  _Cohesion score 0.045328399629972246 - nodes in this community are weakly interconnected._
- **Why does `Proposal()` connect `RunView.tsx` to `runbooks/page.tsx`, `api`, `executor.py`, `webhooks/page.tsx`, `errorText`?**
  _High betweenness centrality (0.161) - this node is a cross-community bridge._
- **Are the 37 inferred relationships involving `Organization` (e.g. with `RegisterSerializer` and `AccountTests`) actually correct?**
  _`Organization` has 37 INFERRED edges - model-reasoned connections that need verification._
- **Should `agent/views.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07482993197278912 - nodes in this community are weakly interconnected._