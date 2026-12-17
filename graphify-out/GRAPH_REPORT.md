# Graph Report - AgentOPSYN  (2026-12-17)

## Corpus Check
- 241 files · ~106,412 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 14 file(s) not represented in the graph (top: (none) 6, .rego 2, .woff2 2)

## Summary
- 2868 nodes · 7215 edges · 160 communities (113 shown, 47 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 589 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `8e8dae28`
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
- retriever.py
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
- guard.py
- accounts/serializers.py
- graph.py
- get_model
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
- server.py
- knowledge/views.py
- SignInTests
- AlertTests
- RepoNameTests
- Operations
- GuardTests
- RunStep
- Scene.tsx
- test_gateway.py
- heartbeat.py
- webhooks/page.tsx
- McpTool
- hybrid_search
- agent
- accounts/views.py
- integrations/views.py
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
- FakeProvider
- executor.py
- WorkerDownTests
- backend/views.py
- WebhookTests
- SlackCommandTests
- NotionAdapter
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
- Embedding
- DocumentTests
- Slack app
- gateway/tasks.py
- _TokenRejected
- verify_restore.sh
- AgentOPSYN for VS Code
- backup.sh
- restore.sh
- embedder
- JiraAdapter
- TitleLookupTests
- choose
- AlertIntakeTests
- embedder
- agent/tests.py
- backup
- HealthTests
- catalog.py
- McpServerSerializer
- Handler
- redis
- execute_action
- Continue from here (2026-12-17, end of session 1)
- API
- redis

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
- `Checked on 2026-12-09 (Docker, owner's machine)` --references--> `ChatToolPermissionTests`  [INFERRED]
  PROGRESS.md → backend/agent/tests.py
- `Item table` --references--> `TeamTests`  [INFERRED]
  PROGRESS.md → backend/accounts/tests.py
- `Item table` --references--> `MemberTests`  [INFERRED]
  PROGRESS.md → backend/accounts/tests.py
- `Fixed on 2026-12-09` --references--> `_look_up_names()`  [INFERRED]
  docs/KNOWN_ISSUES.md → backend/agent/graph.py

## Import Cycles
- 2-file cycle: `backend/backend/__init__.py -> backend/backend/celery.py -> backend/backend/__init__.py`

## Communities (160 total, 47 thin omitted)

### Community 0 - "with"
Cohesion: 0.05
Nodes (46): environment, if, needs, runs-on, steps, env, REGISTRY, build_args (+38 more)

### Community 1 - "agent/views.py"
Cohesion: 0.07
Nodes (28): AgentRun, Meta, QueryLog, cancel(), enqueue(), _live_runs(), start_question(), AgentRunSerializer (+20 more)

### Community 2 - "time"
Cohesion: 0.21
Nodes (5): main(), one(), percentile(), call(), main()

### Community 4 - "db"
Cohesion: 0.20
Nodes (10): container_name, environment, image, ports, restart, volumes, POSTGRES_DB, POSTGRES_PASSWORD (+2 more)

### Community 5 - "BaseAdapter"
Cohesion: 0.17
Nodes (4): BaseAdapter, DatadogAdapter, GitHubAdapter, SlackAdapter

### Community 6 - ".ask"
Cohesion: 0.08
Nodes (6): InjectionTests, PrivacyTests, QuestionTests, RestartTests, stop_then_read(), said()

### Community 7 - "Runbook"
Cohesion: 0.06
Nodes (18): Command, build_runbook_prompt_from_query(), generate_runbook_content(), Runbook, Meta, RunbookVersion, Meta, create_draft_from_action() (+10 more)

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
Cohesion: 0.14
Nodes (14): Checked on 2026-12-08 (Docker, owner's machine), Checked on 2026-12-09 (Docker, owner's machine), Checked on 2026-12-13 (Docker, owner's machine), Continue from here, End-to-end fix (branch `fix/end-to-end`, started 2026-12-17), Keep this file true, Open questions, Phase 0 results (+6 more)

### Community 17 - "AgentRun"
Cohesion: 0.10
Nodes (16): AgentStop, Migration, ToolRequest, Meta, _checkpointer(), create_tables(), execute(), expire_permission_requests() (+8 more)

### Community 18 - "gateway/views.py"
Cohesion: 0.07
Nodes (26): AuditEntrySerializer, Meta, BulkReviewSerializer, BulkToolSerializer, CallbackSerializer, McpToolSerializer, Meta, NewServerSerializer (+18 more)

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

### Community 37 - "retriever.py"
Cohesion: 0.13
Nodes (14): choose(), closeness(), describe(), _tool_vector(), cosine_similarity(), encode_query(), _keyword_candidates(), keyword_search() (+6 more)

### Community 39 - "uuid"
Cohesion: 0.06
Nodes (23): Migration, Migration, Migration, Migration, Migration, Migration, Migration, Migration (+15 more)

### Community 40 - "json"
Cohesion: 0.12
Nodes (7): _arguments(), _best_match(), _last_failure(), _wanted(), FailedCallRecoveryTests, NullInputTests, Fixed on 2026-12-09

### Community 41 - "ActionTestCase"
Cohesion: 0.15
Nodes (6): ActionTestCase, ApproveTests, HonestResultTests, slow(), slow(), RejectTests

### Community 42 - "ci.yml"
Cohesion: 0.18
Nodes (10): runs-on, jobs, containers, name, on, pull_request, push, permissions (+2 more)

### Community 43 - "client.py"
Cohesion: 0.09
Nodes (8): _GuardedBackend, GuardedTransport, _is_dev_host(), is_public_ip(), _LimitedStream, make_client(), timeout_seconds(), UnsafeAddress

### Community 44 - "AccountTests"
Cohesion: 0.10
Nodes (3): AccountTests, MemberTests, TeamTests

### Community 45 - "record"
Cohesion: 0.10
Nodes (11): verify_all(), _hash(), record(), anchor(), redact(), verify_chain(), Command, AuditEntry (+3 more)

### Community 46 - "icons.tsx"
Cohesion: 0.10
Nodes (35): SignedInLayout(), SECTIONS, SettingsLayout(), AuthLayout(), NotFound(), AppShell(), isCurrent(), NAV (+27 more)

### Community 47 - "Known issues"
Cohesion: 0.13
Nodes (13): undo_problem(), Integration, Meta, IntegrationSerializer, Meta, Accepted limits, Fixed earlier, Fixed on 2026-12-04 (+5 more)

### Community 48 - "tools.py"
Cohesion: 0.10
Nodes (16): EvidenceFitTests, _allow_null(), _clip(), _compact(), compact_schema(), _dumps(), fit(), _fit_json() (+8 more)

### Community 50 - "service.py"
Cohesion: 0.08
Nodes (19): _recheck_for_approval(), GatewayError, NeedsApproval, NotAllowed, McpConnection, Meta, mark_needs_sign_in(), approval_problem() (+11 more)

### Community 51 - "executor.py"
Cohesion: 0.14
Nodes (16): line(), _audit(), _begin(), _final_failure(), _now(), page_on_call(), recover_stuck_actions(), _resume_run() (+8 more)

### Community 52 - "guard.py"
Cohesion: 0.19
Nodes (6): _choices(), keep_unchanged(), screen_arguments(), _source(), _walk(), _warning()

### Community 53 - "accounts/serializers.py"
Cohesion: 0.08
Nodes (12): APIKey, Invite, APIKeySerializer, Meta, CreateAPIKeySerializer, hash_token(), InviteSerializer, Meta (+4 more)

### Community 54 - "graph.py"
Cohesion: 0.09
Nodes (33): _after_investigate(), answer(), approval(), _ask(), on_wait(), _ask_person(), ask_tools(), build() (+25 more)

### Community 55 - "get_model"
Cohesion: 0.19
Nodes (6): get_model(), _load(), _load_in_background(), ModelNotReady, RemoteModel, find_duplicate()

### Community 56 - "client.py"
Cohesion: 0.14
Nodes (14): FakeGateway, call_tool(), work(), _leaf_errors(), _limit_result(), _list_all(), list_tools(), _session() (+6 more)

### Community 57 - "webhooks.py"
Cohesion: 0.31
Nodes (4): sign(), _hmac_sha256(), _same(), verify_signature()

### Community 58 - "ui.tsx"
Cohesion: 0.13
Nodes (26): data(), isReady(), Loaded, Metric(), OverviewPage(), Runbook, SERVER_STATUS, Step() (+18 more)

### Community 59 - "approvals/views.py"
Cohesion: 0.11
Nodes (16): AuditLog, Meta, AgentActionSerializer, Meta, AuditLogSerializer, Meta, ActionDetailView, ActionStatusView (+8 more)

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
Cohesion: 0.13
Nodes (14): check_org_limits(), _check_run_limits(), complete(), _error_code(), is_configured(), LimitReached, _litellm(), _refusal() (+6 more)

### Community 65 - "User"
Cohesion: 0.13
Nodes (7): Organization, User, Command, McpServer, Meta, ToolGrant, Meta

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

### Community 72 - "healthcheck"
Cohesion: 0.46
Nodes (8): healthcheck, healthcheck, interval, retries, start_period, test, timeout, healthcheck

### Community 73 - "integrations/views.py"
Cohesion: 0.13
Nodes (12): IsAdmin, IsAdminOrEngineer, RunbookSerializer, Meta, RunbookVersionSerializer, Meta, _embed(), RunbookDetailView (+4 more)

### Community 75 - "audit_anchor.py"
Cohesion: 0.19
Nodes (7): append(), _enabled(), _key(), _mac(), _path(), verify(), AnchorTests

### Community 76 - "actions.py"
Cohesion: 0.09
Nodes (23): create_jira_issue(), _deployment(), _earlier_templates(), _env(), get_deployment_status(), _jira_auth(), _k8s_request(), list_deployment_revisions() (+15 more)

### Community 77 - "vscode-extension/package.json"
Cohesion: 0.07
Nodes (26): activationEvents, default, description, type, default, description, type, categories (+18 more)

### Community 78 - "connectors/page.tsx"
Cohesion: 0.15
Nodes (25): ApprovalsPage(), asRunAction(), QueuedAction, ConnectorsPage(), FILTERS, Runbook, RunbooksPage(), SearchResult (+17 more)

### Community 83 - "server.py"
Cohesion: 0.24
Nodes (9): create_jira_issue(), get_deployment_status(), list_deployment_revisions(), main(), restart_deployment(), rollback_deployment(), _safe(), scale_deployment() (+1 more)

### Community 84 - "knowledge/views.py"
Cohesion: 0.17
Nodes (7): DocumentDetailView, DocumentListView, DocumentSerializer, _manual_documents(), ManualIngestView, SearchSerializer, SemanticSearchView

### Community 85 - "SignInTests"
Cohesion: 0.13
Nodes (4): GatewayTestCase, BulkReviewTests, FirstSignInTests, SignInTests

### Community 86 - "AlertTests"
Cohesion: 0.24
Nodes (4): is_alert(), start(), AlertTests, fake_opa()

### Community 87 - "RepoNameTests"
Cohesion: 0.23
Nodes (3): _repo_match(), RepoNameTests, read()

### Community 88 - "Operations"
Cohesion: 0.11
Nodes (19): Audit anchor, Backups and restore, Deploy and rollback, First production setup, GitHub Actions, Health and monitoring, Known gaps, Load, security, and recovery checks (+11 more)

### Community 91 - "Scene.tsx"
Cohesion: 0.16
Nodes (18): buildScene(), canvas2d(), cloudSprite(), CROSS, disc(), DOLPHIN, FLAP, GULL (+10 more)

### Community 92 - "test_gateway.py"
Cohesion: 0.23
Nodes (4): PolicyUnavailable, decide(), AddressTests, PolicyClientTests

### Community 93 - "heartbeat.py"
Cohesion: 0.10
Nodes (6): alive(), last_seen(), start(), loop(), _start_heartbeat(), ready()

### Community 94 - "webhooks/page.tsx"
Cohesion: 0.17
Nodes (12): addressOf(), API_BASE, DatadogPayload(), Endpoint, SlackLink, Source, sourceLabel(), SOURCES (+4 more)

### Community 96 - "hybrid_search"
Cohesion: 0.14
Nodes (4): hybrid_search(), reciprocal_rank_fusion(), EmbeddedSearchTests, HybridSearchTests

### Community 97 - "agent"
Cohesion: 0.15
Nodes (13): build, command, container_name, env_file, environment, extra_hosts, volumes, environment (+5 more)

### Community 98 - "accounts/views.py"
Cohesion: 0.04
Nodes (34): end_access_token(), end_user_sessions(), EndableJWTAuthentication, Team, Meta, TeamSerializer, Meta, UpdateProfileSerializer (+26 more)

### Community 99 - "integrations/views.py"
Cohesion: 0.06
Nodes (30): Event, Meta, SlackUser, Meta, WebhookEndpoint, Meta, EventSerializer, Meta (+22 more)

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
Cohesion: 0.15
Nodes (8): chunk_text(), extract_text_from_event(), simple_token_count(), chunk_and_embed(), _mark(), _repo_name(), requeue_unembedded(), _source()

### Community 112 - "executor.py"
Cohesion: 0.13
Nodes (22): ActionFailed, _actor(), _as_json(), _before_state(), _call_check(), check_action(), _check_interval(), _check_later() (+14 more)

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
Nodes (35): NeedsClientDetails, ServerUnavailable, McpOAuthClient, Meta, OAuthState, check_url(), client_metadata(), client_metadata_url() (+27 more)

### Community 125 - "check-contrast.mjs"
Cohesion: 0.22
Nodes (4): css, failures, luminance(), ratio()

### Community 126 - "worker"
Cohesion: 0.17
Nodes (16): environment, environment, environment, AUDIT_ANCHOR_DIR, EMBEDDING_URL, environment, worker, environment (+8 more)

### Community 127 - "steps"
Cohesion: 0.38
Nodes (7): steps, steps, steps, name, run, uses, working-directory

### Community 129 - "Embedding"
Cohesion: 0.40
Nodes (4): Embedding, Meta, EmbeddingSerializer, Meta

### Community 130 - "DocumentTests"
Cohesion: 0.07
Nodes (11): score(), Command, hybrid(), keyword(), BenchmarkTests, BENCHMARKS_FOR(), search(), DocumentTests (+3 more)

### Community 131 - "Slack app"
Cohesion: 0.33
Nodes (6): 1. Create the app, 2. Link people, 3. What Slack sends, Not tested, Security notes, Slack app

### Community 135 - "AgentOPSYN for VS Code"
Cohesion: 0.50
Nodes (3): Develop, RunWISE for VS Code, Use it

### Community 142 - "embedder"
Cohesion: 0.29
Nodes (7): build, command, container_name, env_file, extra_hosts, volumes, embedder

### Community 144 - "TitleLookupTests"
Cohesion: 0.17
Nodes (6): _id_fields(), _search_for(), _takes_only_query(), _title_lookup(), _with_searches(), TitleLookupTests

### Community 145 - "choose"
Cohesion: 0.15
Nodes (4): clean_citations(), _source_url(), SmallTextTests, UsableTool

### Community 147 - "AlertIntakeTests"
Cohesion: 0.10
Nodes (4): AlertIntakeTests, SlackReplyTaskTests, SlackUserAdminTests, WebhookEndpointTests

### Community 148 - "embedder"
Cohesion: 0.29
Nodes (7): build, command, env_file, image, restart, volumes, embedder

### Community 149 - "agent/tests.py"
Cohesion: 0.11
Nodes (10): AgentTestCase, ApprovalTests, ConversationTests, KnowledgeSearchRunTests, NameLookupTests, ResultLineTests, TitleLookupRunTests, TriageFailureTests (+2 more)

### Community 150 - "backup"
Cohesion: 0.17
Nodes (12): container_name, depends_on, entrypoint, environment, image, restart, volumes, DB_HOST (+4 more)

### Community 153 - "catalog.py"
Cohesion: 0.29
Nodes (3): as_list(), Connector, CatalogView

### Community 155 - "McpServerSerializer"
Cohesion: 0.15
Nodes (6): NeedsSignIn, McpServerSerializer, Meta, connection_status(), waiting_for_review(), AlertAccountView

### Community 159 - "redis"
Cohesion: 0.33
Nodes (6): command, container_name, image, ports, volumes, redis

### Community 160 - "execute_action"
Cohesion: 0.23
Nodes (4): _as_result(), execute_action(), run_action(), ExecuteTests

### Community 164 - "API"
Cohesion: 0.50
Nodes (3): Added 2026-12-17 (branch `fix/end-to-end`), API, MCP gateway

### Community 165 - "redis"
Cohesion: 0.40
Nodes (5): command, image, restart, volumes, redis

## Knowledge Gaps
- **3 isolated node(s):** `PGPASSWORD`, `PGPASSWORD`, `PGPASSWORD`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1031 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **47 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Continue from here (2026-12-17, end of session 1)` connect `graph.py` to `agent/views.py`, `Continue from here (2026-12-17, end of session 1)`, `Runbook`, `Notice`, `executor.py`, `Progress`, `executor.py`, `guard.py`?**
  _High betweenness centrality (0.189) - this node is a cross-community bridge._
- **Are the 46 inferred relationships involving `User` (e.g. with `RegisterSerializer` and `UpdateProfileSerializer`) actually correct?**
  _`User` has 46 INFERRED edges - model-reasoned connections that need verification._
- **What connects `PGPASSWORD`, `PGPASSWORD`, `PGPASSWORD` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `with` be split into smaller, more focused modules?**
  _Cohesion score 0.045328399629972246 - nodes in this community are weakly interconnected._
- **Why does `Proposal()` connect `Notice` to `Panel`, `connectors/page.tsx`, `graph.py`, `ui.tsx`, `webhooks/page.tsx`?**
  _High betweenness centrality (0.187) - this node is a cross-community bridge._
- **Are the 38 inferred relationships involving `Organization` (e.g. with `RegisterSerializer` and `AccountTests`) actually correct?**
  _`Organization` has 38 INFERRED edges - model-reasoned connections that need verification._
- **Should `agent/views.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0677555958862674 - nodes in this community are weakly interconnected._