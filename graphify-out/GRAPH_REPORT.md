# Graph Report - AgentOPSYN  (2026-12-17)

## Corpus Check
- 237 files · ~102,066 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 12 file(s) not represented in the graph (top: (none) 6, .rego 2, .example 1)

## Summary
- 2805 nodes · 6909 edges · 172 communities (110 shown, 62 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 465 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `91f1fcef`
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
- Runbook
- AgentOPSYN
- Notice
- package.json
- UserManager
- django_apps
- compilerOptions
- RunView.tsx
- .ready_tool
- Progress
- AgentRun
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
- Fixed on 2026-12-09
- llm.py
- ci.yml
- client.py
- AccountTests
- APIKeySerializer
- icons.tsx
- Known issues
- tools.py
- copilot-instructions.md
- service.py
- executor.py
- agent/views.py
- AgentTestCase
- graph.py
- knowledge/tasks.py
- Fixed on 2026-12-09
- observability.py
- ui.tsx
- AgentAction
- icons.tsx
- db
- frontend
- os
- .make_action
- User
- services
- web
- scheduler
- worker
- LlmTests
- redis
- RunbookSerializer
- GatewayError
- audit_anchor.py
- actions.py
- vscode-extension/package.json
- .run_with
- frontend/AGENTS.md
- lock.sh
- api
- SignedWebhookView
- SignInTests
- AlertTests
- usable_tools
- Operations
- DraftTests
- Fixed on 2026-12-09
- Scene.tsx
- EmbeddingTaskTests
- heartbeat.py
- approvals/page.tsx
- McpTool
- server.py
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
- AgentRunSerializer
- FakeProvider
- score
- APIKey
- ApprovalTests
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
- UserSerializer
- EmbeddedSearchTests
- Slack app
- verify_restore.sh
- AgentOPSYN for VS Code
- backup.sh
- restore.sh
- MemberTests
- RepoNameTests
- choose
- accounts/authentication.py
- TestCase
- Team
- MemberDetailView
- backup
- end_user_sessions
- HybridSearchTests
- _session_response
- AlertIntakeTests
- McpServerSerializer
- InviteSerializer
- SlackReplyTaskTests
- SlackUserAdminTests
- TeamTests
- DocumentTests
- TestCase
- API
- LoginEmailThrottle
- RunStep
- ToolGrant
- ManualIngestTests
- HasCustomHeader

## God Nodes (most connected - your core abstractions)
1. `said()` - 60 edges
2. `McpTool` - 56 edges
3. `Notice()` - 56 edges
4. `errorText()` - 50 edges
5. `AgentRun` - 47 edges
6. `User` - 47 edges
7. `GatewayError` - 45 edges
8. `AgentAction` - 43 edges
9. `Organization` - 43 edges
10. `buttonClass()` - 43 edges

## Surprising Connections (you probably didn't know these)
- `Checked on 2026-12-09 (Docker, owner's machine)` --references--> `ChatToolPermissionTests`  [INFERRED]
  PROGRESS.md → backend/agent/tests.py
- `Code map` --references--> `_read()`  [INFERRED]
  AGENTS.md → backend/agent/graph.py
- `Item table` --references--> `MemberTests`  [INFERRED]
  PROGRESS.md → backend/accounts/tests.py
- `Item table` --references--> `TeamTests`  [INFERRED]
  PROGRESS.md → backend/accounts/tests.py
- `Item table` --references--> `EvidenceFitTests`  [INFERRED]
  PROGRESS.md → backend/agent/tests.py

## Import Cycles
- 2-file cycle: `backend/backend/__init__.py -> backend/backend/celery.py -> backend/backend/__init__.py`

## Communities (172 total, 62 thin omitted)

### Community 0 - "with"
Cohesion: 0.05
Nodes (46): environment, if, needs, runs-on, steps, env, REGISTRY, build_args (+38 more)

### Community 1 - "QueryLogSerializer"
Cohesion: 0.13
Nodes (11): QueryLogSerializer, Meta, CancelQueryView, _error(), GenerateRunbookFromQueryView, _own_queries(), QueryDetailView, QueryHistoryView (+3 more)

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
Cohesion: 0.10
Nodes (3): InjectionTests, QuestionTests, said()

### Community 7 - "Runbook"
Cohesion: 0.08
Nodes (14): Command, build_runbook_prompt_from_query(), generate_runbook_content(), Runbook, Meta, RunbookVersion, Meta, create_draft_from_action() (+6 more)

### Community 8 - "AgentOPSYN"
Cohesion: 0.22
Nodes (9): Connect tools (MCP), Contribution, Notes, Project docs, RunWISE, Slack and VS Code, Start, Status (+1 more)

### Community 9 - "Notice"
Cohesion: 0.13
Nodes (41): ConnectorsPage(), PageError(), FILTERS, Runbook, RunbooksPage(), SearchResult, Catalogue(), Props (+33 more)

### Community 10 - "package.json"
Cohesion: 0.08
Nodes (32): eslintConfig, dependencies, next@16.5.0, react@19.2.4, react-dom@19.2.4, devDependencies, eslint@^9, eslint-config-next@16.5.0 (+24 more)

### Community 12 - "django_apps"
Cohesion: 0.09
Nodes (7): AccountsConfig, AgentConfig, ApprovalsConfig, GatewayConfig, IntegrationsConfig, KnowledgeConfig, RunbooksConfig

### Community 13 - "compilerOptions"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 14 - "RunView.tsx"
Cohesion: 0.12
Nodes (27): Question, AgentChat(), chatOf(), EXAMPLES, Item, merge(), BookIcon, InfoIcon (+19 more)

### Community 16 - "Progress"
Cohesion: 0.14
Nodes (14): Checked on 2026-12-08 (Docker, owner's machine), Checked on 2026-12-09 (Docker, owner's machine), Checked on 2026-12-13 (Docker, owner's machine), Continue from here, End-to-end fix (branch `fix/end-to-end`, started 2026-12-17), Keep this file true, Open questions, Phase 0 results (+6 more)

### Community 17 - "AgentRun"
Cohesion: 0.11
Nodes (19): Migration, AgentRun, Meta, cancel(), _checkpointer(), create_tables(), enqueue(), execute() (+11 more)

### Community 18 - "gateway/views.py"
Cohesion: 0.05
Nodes (37): record(), redact(), as_list(), Connector, NeedsSignIn, disconnect(), _post_form(), AuditEntrySerializer (+29 more)

### Community 19 - "frontend/README.md"
Cohesion: 0.50
Nodes (3): Deploy on Vercel, Getting Started, Learn More

### Community 28 - "webhooks/page.tsx"
Cohesion: 0.12
Nodes (43): ConnectorCallbackPage(), Runbook, RunbookPage(), Version, ApiKey, ApiKeysPage(), Member, MembersPage() (+35 more)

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
Cohesion: 0.11
Nodes (15): Command, hybrid(), keyword(), cosine_similarity(), encode_query(), hybrid_search(), _keyword_candidates(), keyword_search() (+7 more)

### Community 39 - "uuid"
Cohesion: 0.06
Nodes (23): Migration, Migration, Migration, Migration, Migration, Migration, Migration, Migration (+15 more)

### Community 40 - "Fixed on 2026-12-09"
Cohesion: 0.21
Nodes (4): _id_fields(), _title_lookup(), _with_searches(), TitleLookupTests

### Community 41 - "llm.py"
Cohesion: 0.14
Nodes (14): AgentStop, check_org_limits(), _check_run_limits(), complete(), _error_code(), is_configured(), LimitReached, _litellm() (+6 more)

### Community 42 - "ci.yml"
Cohesion: 0.18
Nodes (10): runs-on, jobs, containers, name, on, pull_request, push, permissions (+2 more)

### Community 43 - "client.py"
Cohesion: 0.05
Nodes (29): FakeGateway, call_tool(), work(), _leaf_errors(), _limit_result(), _list_all(), list_tools(), _session() (+21 more)

### Community 45 - "APIKeySerializer"
Cohesion: 0.25
Nodes (4): APIKeySerializer, Meta, CreateAPIKeySerializer, APIKeyListCreateView

### Community 46 - "icons.tsx"
Cohesion: 0.13
Nodes (29): AlertsPage(), AskPage(), SignedInLayout(), SECTIONS, SettingsLayout(), AppShell(), isCurrent(), NAV (+21 more)

### Community 47 - "Known issues"
Cohesion: 0.13
Nodes (13): undo_problem(), Integration, Meta, IntegrationSerializer, Meta, Accepted limits, Fixed earlier, Fixed on 2026-12-04 (+5 more)

### Community 48 - "tools.py"
Cohesion: 0.11
Nodes (13): EvidenceFitTests, _allow_null(), _dumps(), fit(), _fit_json(), _fit_text(), _main_list(), _matches() (+5 more)

### Community 50 - "service.py"
Cohesion: 0.06
Nodes (26): span(), _hash(), verify_chain(), NeedsApproval, PolicyUnavailable, AuditEntry, Meta, McpConnection (+18 more)

### Community 51 - "executor.py"
Cohesion: 0.07
Nodes (40): ActionFailed, _actor(), _as_json(), _as_result(), _audit(), _before_state(), _begin(), _call_check() (+32 more)

### Community 52 - "agent/views.py"
Cohesion: 0.14
Nodes (8): is_alert(), QueryLog, ToolRequest, Meta, RunSummarySerializer, Meta, AlertRunListView, WaitingQuestionsView

### Community 53 - "AgentTestCase"
Cohesion: 0.11
Nodes (11): beat(), AgentTestCase, ConversationTests, KnowledgeSearchRunTests, NameLookupTests, ResultLineTests, TitleLookupRunTests, TriageFailureTests (+3 more)

### Community 54 - "graph.py"
Cohesion: 0.11
Nodes (26): _after_investigate(), answer(), approval(), _ask(), on_wait(), _ask_person(), ask_tools(), build() (+18 more)

### Community 55 - "knowledge/tasks.py"
Cohesion: 0.11
Nodes (13): chunk_text(), extract_text_from_event(), simple_token_count(), chunk_and_embed(), get_model(), _load(), _load_in_background(), _mark() (+5 more)

### Community 56 - "Fixed on 2026-12-09"
Cohesion: 0.16
Nodes (5): _arguments(), NullInputTests, _clip(), _compact(), compact_schema()

### Community 58 - "ui.tsx"
Cohesion: 0.11
Nodes (27): data(), isReady(), Loaded, Metric(), OverviewPage(), Runbook, SERVER_STATUS, Step() (+19 more)

### Community 59 - "AgentAction"
Cohesion: 0.05
Nodes (29): IsAdminOrEngineer, _choices(), keep_unchanged(), screen_arguments(), _source(), _walk(), _warning(), GuardTests (+21 more)

### Community 60 - "icons.tsx"
Cohesion: 0.14
Nodes (20): nextConfig, AccountPage(), LoginPage(), MODES, RegisterPage(), ResetForm(), ResetPage(), NotFound() (+12 more)

### Community 61 - "db"
Cohesion: 0.18
Nodes (17): depends_on, depends_on, condition, db, opa, redis, condition, condition (+9 more)

### Community 62 - "frontend"
Cohesion: 0.20
Nodes (10): NEXT_PUBLIC_API_URL, build, container_name, depends_on, environment, ports, stdin_open, tty (+2 more)

### Community 64 - ".make_action"
Cohesion: 0.15
Nodes (7): ActionTestCase, ApproveTests, HonestResultTests, slow(), slow(), PagingTests, RejectTests

### Community 65 - "User"
Cohesion: 0.08
Nodes (9): Invite, Organization, Team, Meta, User, hash_token(), RegisterSerializer, SlackUser (+1 more)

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
Cohesion: 0.10
Nodes (11): IsAdmin, RunbookSerializer, Meta, RunbookVersionSerializer, Meta, _embed(), RunbookDetailView, RunbookListView (+3 more)

### Community 74 - "GatewayError"
Cohesion: 0.09
Nodes (11): _recheck_for_approval(), GatewayError, NotAllowed, Command, can_ask(), check_arguments(), grant_for(), offerable() (+3 more)

### Community 75 - "audit_anchor.py"
Cohesion: 0.05
Nodes (20): append(), _enabled(), _key(), _mac(), _path(), verify(), verify_all(), anchor() (+12 more)

### Community 76 - "actions.py"
Cohesion: 0.09
Nodes (23): create_jira_issue(), _deployment(), _earlier_templates(), _env(), get_deployment_status(), _jira_auth(), _k8s_request(), list_deployment_revisions() (+15 more)

### Community 77 - "vscode-extension/package.json"
Cohesion: 0.07
Nodes (26): activationEvents, default, description, type, default, description, type, categories (+18 more)

### Community 78 - ".run_with"
Cohesion: 0.16
Nodes (3): PrivacyTests, RestartTests, stop_then_read()

### Community 83 - "api"
Cohesion: 0.30
Nodes (12): ApiError, BASE_URL, fetchWithAuth(), firstMessage(), goToLogin(), logout(), publicPost(), readReply() (+4 more)

### Community 84 - "SignedWebhookView"
Cohesion: 0.13
Nodes (6): APIKeyRevokeView, InviteDetailView, ResetLinkView, SlackUserDetailView, SlackUserView, WebhookEndpointDetailView

### Community 85 - "SignInTests"
Cohesion: 0.12
Nodes (4): GatewayTestCase, BulkReviewTests, FirstSignInTests, SignInTests

### Community 86 - "AlertTests"
Cohesion: 0.29
Nodes (3): start(), AlertTests, fake_opa()

### Community 87 - "usable_tools"
Cohesion: 0.16
Nodes (9): _call_key(), _fix_repos(), identify(), _logins(), _look_up_names(), _read(), _repo_match(), actor_for() (+1 more)

### Community 88 - "Operations"
Cohesion: 0.11
Nodes (19): Audit anchor, Backups and restore, Deploy and rollback, First production setup, GitHub Actions, Health and monitoring, Known gaps, Load, security, and recovery checks (+11 more)

### Community 89 - "DraftTests"
Cohesion: 0.18
Nodes (4): DraftTests, RegenerateTests, RunbookTestCase, VersionTests

### Community 90 - "Fixed on 2026-12-09"
Cohesion: 0.21
Nodes (5): _best_match(), _last_failure(), _wanted(), FailedCallRecoveryTests, Fixed on 2026-12-09

### Community 91 - "Scene.tsx"
Cohesion: 0.07
Nodes (38): AuthLayout(), geistSans, jetbrainsMono, metadata, MonitorIcon, MoonIcon, SunIcon, buildScene() (+30 more)

### Community 93 - "heartbeat.py"
Cohesion: 0.11
Nodes (8): alive(), last_seen(), start(), loop(), _start_heartbeat(), HealthCheckMiddleware, health(), ready()

### Community 94 - "approvals/page.tsx"
Cohesion: 0.24
Nodes (12): ApprovalsPage(), asRunAction(), QueuedAction, ActivityLog(), Entry, ApprovalIcon, HistoryIcon, RefreshIcon (+4 more)

### Community 96 - "server.py"
Cohesion: 0.24
Nodes (9): create_jira_issue(), get_deployment_status(), list_deployment_revisions(), main(), restart_deployment(), rollback_deployment(), _safe(), scale_deployment() (+1 more)

### Community 97 - "agent"
Cohesion: 0.29
Nodes (7): build, command, container_name, env_file, extra_hosts, volumes, agent

### Community 98 - "accounts/views.py"
Cohesion: 0.15
Nodes (5): end_access_token(), _clear_refresh_cookie(), LogoutView, RefreshView, _set_refresh_cookie()

### Community 99 - "integrations/tasks.py"
Cohesion: 0.07
Nodes (24): Event, Meta, WebhookEndpoint, Meta, EventSerializer, Meta, WebhookEndpointSerializer, Meta (+16 more)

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
Cohesion: 0.10
Nodes (11): Embedding, Meta, EmbeddingSerializer, Meta, DocumentDetailView, DocumentListView, DocumentSerializer, _manual_documents() (+3 more)

### Community 110 - "AgentRunSerializer"
Cohesion: 0.17
Nodes (6): AgentRunSerializer, Meta, RunActionSerializer, ToolRequestSerializer, waiting_for(), AlertRunDetailView

### Community 112 - "score"
Cohesion: 0.38
Nodes (4): score(), BenchmarkTests, BENCHMARKS_FOR(), search()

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
Cohesion: 0.09
Nodes (22): NeedsClientDetails, client_metadata(), client_metadata_url(), finish(), get_access_token(), _hash(), is_local(), _NoSignInDetails (+14 more)

### Community 125 - "check-contrast.mjs"
Cohesion: 0.22
Nodes (4): css, failures, luminance(), ratio()

### Community 126 - "worker"
Cohesion: 0.29
Nodes (7): worker, build, command, env_file, image, restart, volumes

### Community 127 - "steps"
Cohesion: 0.38
Nodes (7): steps, steps, steps, name, run, uses, working-directory

### Community 128 - "UserSerializer"
Cohesion: 0.20
Nodes (6): UpdateProfileSerializer, Meta, UserSerializer, Meta, AssignUserTeamView, MeView

### Community 131 - "Slack app"
Cohesion: 0.33
Nodes (6): 1. Create the app, 2. Link people, 3. What Slack sends, Not tested, Security notes, Slack app

### Community 135 - "AgentOPSYN for VS Code"
Cohesion: 0.50
Nodes (3): Develop, RunWISE for VS Code, Use it

### Community 145 - "choose"
Cohesion: 0.15
Nodes (8): clean_citations(), _source_url(), SmallTextTests, choose(), closeness(), describe(), _tool_vector(), UsableTool

### Community 148 - "Team"
Cohesion: 0.40
Nodes (3): TeamSerializer, Meta, TeamListCreateView

### Community 149 - "MemberDetailView"
Cohesion: 0.31
Nodes (5): _admins_left(), MemberDetailView, MemberListView, MemberSerializer, Meta

### Community 150 - "backup"
Cohesion: 0.18
Nodes (11): container_name, entrypoint, environment, image, restart, volumes, DB_HOST, DB_NAME (+3 more)

### Community 151 - "end_user_sessions"
Cohesion: 0.33
Nodes (4): end_user_sessions(), ChangePasswordView, _check_password(), ResetPasswordView

### Community 153 - "_session_response"
Cohesion: 0.33
Nodes (3): LoginView, RegisterView, _session_response()

### Community 155 - "McpServerSerializer"
Cohesion: 0.24
Nodes (3): McpServerSerializer, Meta, waiting_for_review()

### Community 156 - "InviteSerializer"
Cohesion: 0.40
Nodes (3): InviteSerializer, Meta, InviteListCreateView

### Community 164 - "API"
Cohesion: 0.50
Nodes (3): Added 2026-12-17 (branch `fix/end-to-end`), API, MCP gateway

## Knowledge Gaps
- **3 isolated node(s):** `PGPASSWORD`, `PGPASSWORD`, `PGPASSWORD`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1015 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **62 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Continue from here (2026-12-17, end of session 1)` connect `graph.py` to `Runbook`, `Notice`, `Progress`, `AgentRun`, `executor.py`, `AgentAction`?**
  _High betweenness centrality (0.161) - this node is a cross-community bridge._
- **Are the 34 inferred relationships involving `McpTool` (e.g. with `_read()` and `risk_check()`) actually correct?**
  _`McpTool` has 34 INFERRED edges - model-reasoned connections that need verification._
- **What connects `PGPASSWORD`, `PGPASSWORD`, `PGPASSWORD` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `with` be split into smaller, more focused modules?**
  _Cohesion score 0.045328399629972246 - nodes in this community are weakly interconnected._
- **Why does `Proposal()` connect `Notice` to `webhooks/page.tsx`, `RunView.tsx`, `graph.py`, `ui.tsx`, `icons.tsx`, `approvals/page.tsx`?**
  _High betweenness centrality (0.155) - this node is a cross-community bridge._
- **Should `QueryLogSerializer` be split into smaller, more focused modules?**
  _Cohesion score 0.13 - nodes in this community are weakly interconnected._
- **Why does `McpTool` connect `executor.py` to `ChatToolPermissionTests`, `.ask`, `.ready_tool`, `RepoNameTests`, `choose`, `gateway/views.py`, `McpServerSerializer`, `Fixed on 2026-12-09`, `client.py`, `tools.py`, `service.py`, `AgentTestCase`, `graph.py`, `AgentAction`, `.make_action`, `User`, `GatewayError`, `SignInTests`, `usable_tools`, `McpTool`, `ApprovalTests`?**
  _High betweenness centrality (0.060) - this node is a cross-community bridge._