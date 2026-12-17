# Graph Report - AgentOPSYN  (2026-12-17)

## Corpus Check
- 240 files · ~104,294 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 12 file(s) not represented in the graph (top: (none) 6, .rego 2, .example 1)

## Summary
- 2826 nodes · 6926 edges · 172 communities (108 shown, 64 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 407 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `21e775c8`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- with
- agent/tests.py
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
- Fixed on 2026-12-09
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
- AgentTestCase
- graph.py
- knowledge/tasks.py
- Fixed on 2026-12-09
- observability.py
- dashboard/page.tsx
- approvals/views.py
- api.ts
- db
- frontend
- os
- ToolInfo
- User
- services
- web
- scheduler
- worker
- LlmTests
- redis
- RunbookSerializer
- record
- audit_anchor.py
- actions.py
- vscode-extension/package.json
- ToolList.tsx
- frontend/AGENTS.md
- lock.sh
- ui.tsx
- integrations/views.py
- SignInTests
- AlertTests
- re
- Operations
- .run_with
- server.py
- Scene.tsx
- guard.py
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
- knowledge/views.py
- EmbeddingTaskTests
- FakeProvider
- benchmark_search.py
- ops_mcp/tests.py
- .api
- services
- SlackCommandTests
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
- Event
- knowledge/tests.py
- Slack app
- verify_restore.sh
- AgentOPSYN for VS Code
- backup.sh
- restore.sh
- KubernetesTests
- MemberTests
- RepoNameTests
- choose
- requeue_unembedded
- TestCase
- WorkerDownTests
- backup
- threading
- HybridSearchTests
- HasCustomHeader
- AlertIntakeTests
- McpServerSerializer
- override_settings
- SlackReplyTaskTests
- SlackUserAdminTests
- TeamTests
- execute_action
- McpConnection
- API
- _TokenRejected
- record_version_snapshot

## God Nodes (most connected - your core abstractions)
1. `said()` - 61 edges
2. `Notice()` - 58 edges
3. `errorText()` - 52 edges
4. `McpTool` - 46 edges
5. `User` - 44 edges
6. `Item table` - 43 edges
7. `GatewayError` - 43 edges
8. `Organization` - 42 edges
9. `Panel()` - 40 edges
10. `api()` - 40 edges

## Surprising Connections (you probably didn't know these)
- `Code map` --references--> `_read()`  [INFERRED]
  AGENTS.md → backend/agent/graph.py
- `Checked on 2026-12-09 (Docker, owner's machine)` --references--> `ChatToolPermissionTests`  [INFERRED]
  PROGRESS.md → backend/agent/tests.py
- `Fixed on 2026-12-09` --references--> `_look_up_names()`  [INFERRED]
  docs/KNOWN_ISSUES.md → backend/agent/graph.py
- `Fixed on 2026-12-09` --references--> `_title_lookup()`  [INFERRED]
  docs/KNOWN_ISSUES.md → backend/agent/graph.py
- `Fixed on 2026-12-09` --references--> `_with_searches()`  [INFERRED]
  docs/KNOWN_ISSUES.md → backend/agent/graph.py

## Import Cycles
- 2-file cycle: `backend/backend/__init__.py -> backend/backend/celery.py -> backend/backend/__init__.py`

## Communities (172 total, 64 thin omitted)

### Community 0 - "with"
Cohesion: 0.05
Nodes (46): environment, if, needs, runs-on, steps, env, REGISTRY, build_args (+38 more)

### Community 1 - "agent/tests.py"
Cohesion: 0.05
Nodes (38): check_org_limits(), _check_run_limits(), complete(), _error_code(), is_configured(), _litellm(), _refusal(), _retry_wait() (+30 more)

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
Nodes (4): LimitReached, InjectionTests, QuestionTests, said()

### Community 7 - "Runbook"
Cohesion: 0.07
Nodes (18): build_runbook_prompt_from_query(), generate_runbook_content(), Runbook, Meta, RunbookVersion, Meta, RunbookVersionSerializer, Meta (+10 more)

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
Cohesion: 0.09
Nodes (22): AgentStop, Migration, AgentRun, Meta, RunStep, Meta, cancel(), _checkpointer() (+14 more)

### Community 18 - "gateway/views.py"
Cohesion: 0.07
Nodes (31): _hash(), verify_chain(), as_list(), Connector, AuditEntry, Meta, AuditEntrySerializer, Meta (+23 more)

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
Cohesion: 0.16
Nodes (12): cosine_similarity(), encode_query(), hybrid_search(), _keyword_candidates(), keyword_search(), mmr_rerank(), reciprocal_rank_fusion(), _row() (+4 more)

### Community 39 - "uuid"
Cohesion: 0.06
Nodes (23): Migration, Migration, Migration, Migration, Migration, Migration, Migration, Migration (+15 more)

### Community 40 - "Fixed on 2026-12-09"
Cohesion: 0.15
Nodes (7): _best_match(), _id_fields(), _search_for(), _takes_only_query(), _title_lookup(), _with_searches(), TitleLookupTests

### Community 41 - "ActionTestCase"
Cohesion: 0.15
Nodes (7): ActionTestCase, ApproveTests, HonestResultTests, slow(), slow(), PagingTests, RejectTests

### Community 42 - "ci.yml"
Cohesion: 0.18
Nodes (10): runs-on, jobs, containers, name, on, pull_request, push, permissions (+2 more)

### Community 43 - "client.py"
Cohesion: 0.08
Nodes (8): check_url(), _GuardedBackend, _is_dev_host(), is_public_ip(), _LimitedStream, UnsafeAddress, AddressTests, PolicyClientTests

### Community 46 - "icons.tsx"
Cohesion: 0.10
Nodes (31): SECTIONS, SettingsLayout(), AuthLayout(), NotFound(), AgentChat(), chatOf(), EXAMPLES, merge() (+23 more)

### Community 47 - "Known issues"
Cohesion: 0.13
Nodes (13): undo_problem(), Integration, Meta, IntegrationSerializer, Meta, Accepted limits, Fixed earlier, Fixed on 2026-12-04 (+5 more)

### Community 48 - "tools.py"
Cohesion: 0.11
Nodes (13): EvidenceFitTests, _allow_null(), _dumps(), fit(), _fit_json(), _fit_text(), _main_list(), _matches() (+5 more)

### Community 50 - "service.py"
Cohesion: 0.08
Nodes (17): _recheck_for_approval(), span(), NeedsApproval, mark_needs_sign_in(), decide(), approval_problem(), call_tool(), log() (+9 more)

### Community 51 - "executor.py"
Cohesion: 0.10
Nodes (34): ActionFailed, _actor(), _as_json(), _audit(), _before_state(), _begin(), _call_check(), check_action() (+26 more)

### Community 53 - "AgentTestCase"
Cohesion: 0.15
Nodes (5): AgentTestCase, ConversationTests, KnowledgeSearchRunTests, TriageFailureTests, fake_opa()

### Community 54 - "graph.py"
Cohesion: 0.11
Nodes (30): _after_investigate(), answer(), approval(), _ask(), on_wait(), _ask_person(), ask_tools(), build() (+22 more)

### Community 55 - "knowledge/tasks.py"
Cohesion: 0.13
Nodes (12): chunk_text(), extract_text_from_event(), simple_token_count(), chunk_and_embed(), get_model(), _load(), _load_in_background(), _mark() (+4 more)

### Community 56 - "Fixed on 2026-12-09"
Cohesion: 0.10
Nodes (10): _arguments(), _last_failure(), _wanted(), FailedCallRecoveryTests, NullInputTests, _clip(), _compact(), compact_schema() (+2 more)

### Community 58 - "dashboard/page.tsx"
Cohesion: 0.19
Nodes (18): data(), isReady(), Loaded, Metric(), OverviewPage(), Question, Runbook, SERVER_STATUS (+10 more)

### Community 59 - "approvals/views.py"
Cohesion: 0.09
Nodes (17): keep_unchanged(), AuditLog, Meta, AgentActionSerializer, Meta, AuditLogSerializer, Meta, ActionDetailView (+9 more)

### Community 60 - "api.ts"
Cohesion: 0.22
Nodes (14): ResetForm(), ResetPage(), ApiError, BASE_URL, fetchWithAuth(), firstMessage(), goToLogin(), logout() (+6 more)

### Community 61 - "db"
Cohesion: 0.18
Nodes (17): depends_on, depends_on, condition, db, opa, redis, condition, condition (+9 more)

### Community 62 - "frontend"
Cohesion: 0.20
Nodes (10): NEXT_PUBLIC_API_URL, build, container_name, depends_on, environment, ports, stdin_open, tty (+2 more)

### Community 64 - "ToolInfo"
Cohesion: 0.14
Nodes (12): FakeGateway, work(), _limit_result(), _list_all(), list_tools(), _tool_info(), ToolInfo, ToolResult (+4 more)

### Community 65 - "User"
Cohesion: 0.14
Nodes (5): Organization, User, Command, McpServer, Meta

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

### Community 72 - "redis"
Cohesion: 0.21
Nodes (12): healthcheck, interval, retries, test, timeout, command, container_name, healthcheck (+4 more)

### Community 73 - "RunbookSerializer"
Cohesion: 0.12
Nodes (11): IsAdmin, IsAdminOrEngineer, RunbookSerializer, Meta, visible_runbooks(), _embed(), RunbookDetailView, RunbookListView (+3 more)

### Community 74 - "record"
Cohesion: 0.09
Nodes (10): record(), redact(), NotAllowed, disconnect(), review_tool(), sync_tools(), AuditTests, AlertAccountView (+2 more)

### Community 75 - "audit_anchor.py"
Cohesion: 0.07
Nodes (16): append(), _enabled(), _key(), _mac(), _path(), verify(), verify_all(), anchor() (+8 more)

### Community 76 - "actions.py"
Cohesion: 0.14
Nodes (20): create_jira_issue(), _deployment(), _earlier_templates(), _env(), get_deployment_status(), _jira_auth(), _k8s_request(), list_deployment_revisions() (+12 more)

### Community 77 - "vscode-extension/package.json"
Cohesion: 0.07
Nodes (26): activationEvents, default, description, type, default, description, type, categories (+18 more)

### Community 78 - "ToolList.tsx"
Cohesion: 0.17
Nodes (26): ConnectorsPage(), ActivityLog(), Entry, Catalogue(), Props, Props, ServerCard(), STATUS (+18 more)

### Community 83 - "ui.tsx"
Cohesion: 0.14
Nodes (21): AccountPage(), LoginPage(), MODES, RegisterPage(), EyeIcon, EyeOffIcon, KeyIcon, PasswordField() (+13 more)

### Community 84 - "integrations/views.py"
Cohesion: 0.06
Nodes (17): get_adapter(), SlackUser, Meta, WebhookEndpoint, Meta, EventSerializer, Meta, WebhookEndpointSerializer (+9 more)

### Community 85 - "SignInTests"
Cohesion: 0.16
Nodes (3): GatewayTestCase, FirstSignInTests, SignInTests

### Community 86 - "AlertTests"
Cohesion: 0.32
Nodes (3): is_alert(), start(), AlertTests

### Community 87 - "re"
Cohesion: 0.15
Nodes (5): clean_citations(), _fix_repos(), _logins(), _repo_match(), _runbooks_asked_for()

### Community 88 - "Operations"
Cohesion: 0.11
Nodes (19): Audit anchor, Backups and restore, Deploy and rollback, First production setup, GitHub Actions, Health and monitoring, Known gaps, Load, security, and recovery checks (+11 more)

### Community 89 - ".run_with"
Cohesion: 0.19
Nodes (3): PrivacyTests, RestartTests, stop_then_read()

### Community 90 - "server.py"
Cohesion: 0.30
Nodes (9): create_jira_issue(), get_deployment_status(), list_deployment_revisions(), main(), restart_deployment(), rollback_deployment(), _safe(), scale_deployment() (+1 more)

### Community 91 - "Scene.tsx"
Cohesion: 0.16
Nodes (18): buildScene(), canvas2d(), cloudSprite(), CROSS, disc(), DOLPHIN, FLAP, GULL (+10 more)

### Community 92 - "guard.py"
Cohesion: 0.27
Nodes (5): _choices(), screen_arguments(), _source(), _walk(), _warning()

### Community 93 - "heartbeat.py"
Cohesion: 0.12
Nodes (5): alive(), last_seen(), HealthCheckMiddleware, health(), ready()

### Community 94 - "AppShell.tsx"
Cohesion: 0.13
Nodes (31): ApprovalsPage(), asRunAction(), QueuedAction, AskPage(), SignedInLayout(), AppShell(), isCurrent(), NAV (+23 more)

### Community 97 - "agent"
Cohesion: 0.29
Nodes (7): build, command, container_name, env_file, extra_hosts, volumes, agent

### Community 98 - "accounts/views.py"
Cohesion: 0.03
Nodes (43): end_access_token(), end_user_sessions(), EndableJWTAuthentication, Invite, Team, Meta, APIKeySerializer, Meta (+35 more)

### Community 99 - "integrations/tasks.py"
Cohesion: 0.12
Nodes (13): _asking(), exponential_backoff(), _finished_run(), normalize_and_embed(), _permission_text(), _post_slack(), post_slack_answer(), post_slack_channel_answer() (+5 more)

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

### Community 109 - "knowledge/views.py"
Cohesion: 0.13
Nodes (11): Embedding, Meta, EmbeddingSerializer, Meta, DocumentDetailView, DocumentListView, DocumentSerializer, _manual_documents() (+3 more)

### Community 112 - "benchmark_search.py"
Cohesion: 0.18
Nodes (3): Command, hybrid(), keyword()

### Community 114 - ".api"
Cohesion: 0.15
Nodes (4): ApprovalTests, UsageTests, BulkReviewTests, Item table

### Community 115 - "services"
Cohesion: 0.40
Nodes (5): command, image, restart, volumes, opa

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
Nodes (35): call_tool(), _leaf_errors(), _session(), GatewayError, NeedsClientDetails, NeedsSignIn, ServerUnavailable, GuardedTransport (+27 more)

### Community 125 - "check-contrast.mjs"
Cohesion: 0.22
Nodes (4): css, failures, luminance(), ratio()

### Community 126 - "worker"
Cohesion: 0.29
Nodes (7): worker, build, command, env_file, image, restart, volumes

### Community 127 - "steps"
Cohesion: 0.38
Nodes (7): steps, steps, steps, name, run, uses, working-directory

### Community 128 - "Event"
Cohesion: 0.25
Nodes (3): Event, Meta, Command

### Community 130 - "knowledge/tests.py"
Cohesion: 0.13
Nodes (6): score(), BenchmarkTests, BENCHMARKS_FOR(), search(), DocumentTests, ManualIngestTests

### Community 131 - "Slack app"
Cohesion: 0.33
Nodes (6): 1. Create the app, 2. Link people, 3. What Slack sends, Not tested, Security notes, Slack app

### Community 135 - "AgentOPSYN for VS Code"
Cohesion: 0.50
Nodes (3): Develop, RunWISE for VS Code, Use it

### Community 144 - "RepoNameTests"
Cohesion: 0.20
Nodes (4): NameLookupTests, RepoNameTests, TitleLookupRunTests, read()

### Community 145 - "choose"
Cohesion: 0.16
Nodes (10): _source_url(), SmallTextTests, choose(), closeness(), describe(), _tool_vector(), UsableTool, McpTool (+2 more)

### Community 147 - "TestCase"
Cohesion: 0.15
Nodes (4): ResultLineTests, line(), HealthTests, WebhookEndpointTests

### Community 150 - "backup"
Cohesion: 0.18
Nodes (11): container_name, entrypoint, environment, image, restart, volumes, DB_HOST, DB_NAME (+3 more)

### Community 151 - "threading"
Cohesion: 0.33
Nodes (3): start(), loop(), _start_heartbeat()

### Community 160 - "execute_action"
Cohesion: 0.20
Nodes (5): _as_result(), execute_action(), run_action(), ExecuteTests, PolicyUnavailable

### Community 163 - "McpConnection"
Cohesion: 0.12
Nodes (8): McpConnection, Meta, McpOAuthClient, Meta, OAuthState, clean_old_sign_ins(), ConcurrencyTests, Data

### Community 164 - "API"
Cohesion: 0.50
Nodes (3): Added 2026-12-17 (branch `fix/end-to-end`), API, MCP gateway

## Knowledge Gaps
- **3 isolated node(s):** `PGPASSWORD`, `PGPASSWORD`, `PGPASSWORD`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1024 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **64 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Continue from here (2026-12-17, end of session 1)` connect `graph.py` to `Runbook`, `Notice`, `Progress`, `AgentRun`, `executor.py`, `guard.py`?**
  _High betweenness centrality (0.174) - this node is a cross-community bridge._
- **Are the 24 inferred relationships involving `McpTool` (e.g. with `usable_tools()` and `UsableTool`) actually correct?**
  _`McpTool` has 24 INFERRED edges - model-reasoned connections that need verification._
- **What connects `PGPASSWORD`, `PGPASSWORD`, `PGPASSWORD` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `with` be split into smaller, more focused modules?**
  _Cohesion score 0.045328399629972246 - nodes in this community are weakly interconnected._
- **Why does `Proposal()` connect `Notice` to `graph.py`, `Panel`, `AppShell.tsx`, `ToolList.tsx`?**
  _High betweenness centrality (0.170) - this node is a cross-community bridge._
- **Should `agent/tests.py` be split into smaller, more focused modules?**
  _Cohesion score 0.04570970328789094 - nodes in this community are weakly interconnected._
- **Why does `McpTool` connect `choose` to `ToolInfo`, `agent/tests.py`, `User`, `McpConnection`, `ActionTestCase`, `record`, `oauth.py`, `.ready_tool`, `RepoNameTests`, `tools.py`, `gateway/views.py`, `executor.py`, `service.py`, `SignInTests`, `graph.py`, `.api`, `approvals/views.py`, `McpTool`?**
  _High betweenness centrality (0.040) - this node is a cross-community bridge._