# Graph Report - AgentOPSYN  (2026-12-14)

## Corpus Check
- 231 files · ~87,746 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 12 file(s) not represented in the graph (top: (none) 6, .rego 2, .example 1)

## Summary
- 2498 nodes · 6150 edges · 151 communities (108 shown, 43 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 456 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `38fe955d`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- with
- agent/views.py
- agent/tests.py
- ChatToolPermissionTests
- db
- BaseAdapter
- .ask
- Runbook
- AgentOPSYN
- buttonClass
- package.json
- UserManager
- django_apps
- compilerOptions
- Notice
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
- agent/tests.py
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
- accounts/views.py
- APIKey
- UserSerializer
- graph.py
- _now
- executor.py
- client.py
- dashboard/page.tsx
- approvals/views.py
- runbooks/page.tsx
- db
- frontend
- os
- .make_action
- McpServerSerializer
- services
- web
- scheduler
- worker
- ServerCard.tsx
- LlmTests
- healthcheck
- runbooks/tasks.py
- opa
- audit_anchor.py
- actions.py
- vscode-extension/package.json
- AgentTestCase
- frontend/AGENTS.md
- lock.sh
- WebhookEndpoint
- integrations/views.py
- SignInTests
- AlertTests
- Invite
- Operations
- screen_arguments
- django_db
- Scene.tsx
- EmbeddingTaskTests
- alerts/page.tsx
- IdentifyTests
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
- Event
- _look_up_names
- FakeProvider
- TitleLookupTests
- api.ts
- AgentAction
- services
- integrations/tests.py
- agent
- backup
- db
- healthcheck
- web
- frontend
- oauth.py
- requests
- check-contrast.mjs
- worker
- steps
- Team
- HealthTests
- APIKeySerializer
- Slack app
- RegisterSerializer
- KubernetesTests
- verify_restore.sh
- AgentOPSYN for VS Code
- backup.sh
- restore.sh
- execute_action
- AuditLog
- errors.py
- HasCustomHeader
- AllowlistTests
- ManualIngestTests
- APIView
- result_text
- create_draft_from_action

## God Nodes (most connected - your core abstractions)
1. `User` - 57 edges
2. `Organization` - 56 edges
3. `McpTool` - 51 edges
4. `Notice()` - 50 edges
5. `said()` - 48 edges
6. `buttonClass()` - 46 edges
7. `GatewayError` - 43 edges
8. `errorText()` - 43 edges
9. `AgentRun` - 40 edges
10. `api()` - 35 edges

## Surprising Connections (you probably didn't know these)
- `Checked on 2026-12-09 (Docker, owner's machine)` --references--> `ChatToolPermissionTests`  [INFERRED]
  PROGRESS.md → backend/agent/tests.py
- `Code map` --references--> `_read()`  [INFERRED]
  AGENTS.md → backend/agent/graph.py
- `Open` --references--> `undo_problem()`  [INFERRED]
  docs/KNOWN_ISSUES.md → backend/gateway/service.py
- `Accepted limits` --references--> `choose()`  [INFERRED]
  docs/KNOWN_ISSUES.md → backend/agent/tools.py
- `Accepted limits` --references--> `Integration`  [INFERRED]
  docs/KNOWN_ISSUES.md → backend/integrations/models.py

## Import Cycles
- 2-file cycle: `backend/backend/__init__.py -> backend/backend/celery.py -> backend/backend/__init__.py`

## Communities (151 total, 43 thin omitted)

### Community 0 - "with"
Cohesion: 0.05
Nodes (46): environment, if, needs, runs-on, steps, env, REGISTRY, build_args (+38 more)

### Community 1 - "agent/views.py"
Cohesion: 0.07
Nodes (20): AgentRunSerializer, Meta, QueryLogSerializer, Meta, RunActionSerializer, RunSummarySerializer, Meta, ToolRequestSerializer (+12 more)

### Community 2 - "agent/tests.py"
Cohesion: 0.07
Nodes (17): User, Migration, AgentRun, Meta, QueryLog, RunStep, Meta, ToolRequest (+9 more)

### Community 4 - "db"
Cohesion: 0.20
Nodes (10): container_name, environment, image, ports, restart, volumes, POSTGRES_DB, POSTGRES_PASSWORD (+2 more)

### Community 5 - "BaseAdapter"
Cohesion: 0.07
Nodes (8): BaseAdapter, DatadogAdapter, GitHubAdapter, JiraAdapter, NotionAdapter, SlackAdapter, chunk_text(), simple_token_count()

### Community 6 - ".ask"
Cohesion: 0.13
Nodes (4): LimitReached, InjectionTests, QuestionTests, said()

### Community 7 - "Runbook"
Cohesion: 0.11
Nodes (17): IsAdmin, IsAdminOrEngineer, Runbook, Meta, RunbookVersion, Meta, RunbookSerializer, Meta (+9 more)

### Community 8 - "AgentOPSYN"
Cohesion: 0.22
Nodes (9): Connect tools (MCP), Contribution, Notes, Project docs, RunWISE, Slack and VS Code, Start, Status (+1 more)

### Community 9 - "buttonClass"
Cohesion: 0.21
Nodes (22): ConnectorCallbackPage(), ConnectorsPage(), Runbook, RunbookPage(), Version, FILTERS, Runbook, RunbooksPage() (+14 more)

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
Cohesion: 0.16
Nodes (24): ApprovalsPage(), asRunAction(), QueuedAction, PageError(), ToolRow(), AlertIcon, InfoIcon, RefreshIcon (+16 more)

### Community 16 - "Progress"
Cohesion: 0.17
Nodes (12): Checked on 2026-12-08 (Docker, owner's machine), Checked on 2026-12-09 (Docker, owner's machine), Checked on 2026-12-13 (Docker, owner's machine), Continue from here, Keep this file true, Open questions, Progress, What is not tested yet (+4 more)

### Community 17 - "service.py"
Cohesion: 0.08
Nodes (17): span(), NeedsApproval, NotAllowed, mark_needs_sign_in(), approval_problem(), call_tool(), log(), can_ask() (+9 more)

### Community 18 - "gateway/views.py"
Cohesion: 0.05
Nodes (30): record(), anchor(), redact(), as_list(), Connector, NeedsSignIn, AuditEntrySerializer, Meta (+22 more)

### Community 19 - "frontend/README.md"
Cohesion: 0.50
Nodes (3): Deploy on Vercel, Getting Started, Learn More

### Community 28 - "webhooks/page.tsx"
Cohesion: 0.14
Nodes (34): ApiKey, ApiKeysPage(), Invite, inviteState(), ROLE_HELP, Team, TeamSettings(), TeamSettingsPage() (+26 more)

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
Nodes (6): Adding a decision, Conflicts in the diagram, Decided by the owner, Decisions, Open questions, Set by the builder, for owner review

### Community 36 - "Development"
Cohesion: 0.33
Nodes (6): Checks, Common problems, Daily commands, Development, First setup, Settings

### Community 37 - "retriever.py"
Cohesion: 0.08
Nodes (18): score(), Command, hybrid(), keyword(), cosine_similarity(), hybrid_search(), _keyword_candidates(), keyword_search() (+10 more)

### Community 39 - "agent/tests.py"
Cohesion: 0.07
Nodes (19): Migration, Migration, Migration, Migration, Migration, Migration, Migration, Migration (+11 more)

### Community 40 - "TitleLookupTests"
Cohesion: 0.27
Nodes (3): RepoNameTests, TitleLookupRunTests, read()

### Community 41 - "llm.py"
Cohesion: 0.16
Nodes (13): AgentStop, check_org_limits(), _check_run_limits(), complete(), _error_code(), is_configured(), _litellm(), _refusal() (+5 more)

### Community 42 - "ci.yml"
Cohesion: 0.18
Nodes (10): runs-on, jobs, containers, name, on, pull_request, push, permissions (+2 more)

### Community 43 - "net.py"
Cohesion: 0.07
Nodes (7): _GuardedBackend, GuardedTransport, _is_dev_host(), is_public_ip(), _LimitedStream, make_client(), UnsafeAddress

### Community 45 - "server.py"
Cohesion: 0.31
Nodes (8): create_jira_issue(), get_deployment_status(), main(), restart_deployment(), rollback_deployment(), _safe(), scale_deployment(), send_slack_message()

### Community 46 - "icons.tsx"
Cohesion: 0.12
Nodes (27): SignedInLayout(), AuthLayout(), NotFound(), AppShell(), isCurrent(), NAV, NavItem, NavLinks() (+19 more)

### Community 47 - "Fixed on 2026-12-09"
Cohesion: 0.10
Nodes (13): _arguments(), _last_failure(), _wanted(), FailedCallRecoveryTests, NullInputTests, Accepted limits, Fixed earlier, Fixed on 2026-12-04 (+5 more)

### Community 48 - "tools.py"
Cohesion: 0.09
Nodes (20): clean_citations(), SmallTextTests, actor_for(), _allow_null(), choose(), closeness(), describe(), _clip() (+12 more)

### Community 50 - "LearnTests"
Cohesion: 0.23
Nodes (3): LearnTests, RunbookTestCase, VersionTests

### Community 51 - "accounts/views.py"
Cohesion: 0.13
Nodes (7): _clear_refresh_cookie(), LoginEmailThrottle, LoginView, LogoutView, RefreshView, _session_response(), _set_refresh_cookie()

### Community 53 - "UserSerializer"
Cohesion: 0.25
Nodes (6): UpdateProfileSerializer, Meta, UserSerializer, Meta, AssignUserTeamView, MeView

### Community 54 - "graph.py"
Cohesion: 0.12
Nodes (26): _after_investigate(), answer(), approval(), _ask(), on_wait(), _ask_person(), ask_tools(), build() (+18 more)

### Community 55 - "_now"
Cohesion: 0.15
Nodes (12): _audit(), _begin(), _fail(), _final_failure(), _now(), page_on_call(), recover_stuck_actions(), _resume_run() (+4 more)

### Community 56 - "executor.py"
Cohesion: 0.16
Nodes (15): ActionFailed, _actor(), _as_json(), _before_state(), _call_check(), CheckFailed, _deployment_check(), _find_tool() (+7 more)

### Community 57 - "client.py"
Cohesion: 0.11
Nodes (14): FakeGateway, call_tool(), work(), _leaf_errors(), _limit_result(), _list_all(), list_tools(), _session() (+6 more)

### Community 58 - "dashboard/page.tsx"
Cohesion: 0.11
Nodes (31): data(), isReady(), Loaded, Metric(), OverviewPage(), Question, Runbook, SERVER_STATUS (+23 more)

### Community 59 - "approvals/views.py"
Cohesion: 0.15
Nodes (9): ApproveActionView, _recheck_for_approval(), _risk_for(), _tool_for(), UndoActionView, _write_audit_log(), check_arguments(), decide() (+1 more)

### Community 60 - "runbooks/page.tsx"
Cohesion: 0.11
Nodes (22): nextConfig, LoginPage(), MODES, RegisterPage(), CopyIcon, EyeIcon, EyeOffIcon, PasswordField() (+14 more)

### Community 61 - "db"
Cohesion: 0.19
Nodes (16): depends_on, condition, db, opa, redis, condition, condition, depends_on (+8 more)

### Community 62 - "frontend"
Cohesion: 0.20
Nodes (10): NEXT_PUBLIC_API_URL, build, container_name, depends_on, environment, ports, stdin_open, tty (+2 more)

### Community 64 - ".make_action"
Cohesion: 0.22
Nodes (4): _retry_safe(), ActionTestCase, ApproveTests, RejectTests

### Community 65 - "McpServerSerializer"
Cohesion: 0.28
Nodes (3): McpServerSerializer, Meta, connection_status()

### Community 66 - "services"
Cohesion: 0.22
Nodes (8): container_name, image, ports, services, redis, volumes, model_cache, postgres_data

### Community 67 - "web"
Cohesion: 0.25
Nodes (8): web, build, command, container_name, env_file, extra_hosts, ports, volumes

### Community 68 - "scheduler"
Cohesion: 0.29
Nodes (7): build, command, container_name, env_file, extra_hosts, volumes, scheduler

### Community 69 - "worker"
Cohesion: 0.29
Nodes (7): worker, build, command, container_name, env_file, extra_hosts, volumes

### Community 70 - "ServerCard.tsx"
Cohesion: 0.19
Nodes (16): Props, Props, ServerCard(), STATUS, Catalog, Connector, Server, Tool (+8 more)

### Community 71 - "LlmTests"
Cohesion: 0.09
Nodes (7): LlmTests, main(), main(), one(), percentile(), call(), main()

### Community 72 - "healthcheck"
Cohesion: 0.53
Nodes (6): healthcheck, interval, retries, test, timeout, healthcheck

### Community 73 - "runbooks/tasks.py"
Cohesion: 0.18
Nodes (5): restart_stuck_runs(), run_agent(), build_runbook_prompt_from_query(), generate_runbook_content(), generate_runbook()

### Community 74 - "opa"
Cohesion: 0.40
Nodes (5): command, container_name, image, volumes, opa

### Community 75 - "audit_anchor.py"
Cohesion: 0.08
Nodes (14): append(), _enabled(), _key(), _mac(), _path(), verify(), verify_all(), Command (+6 more)

### Community 76 - "actions.py"
Cohesion: 0.17
Nodes (18): create_jira_issue(), _deployment(), _env(), get_deployment_status(), _jira_auth(), _k8s_request(), OpsError, _replica_sets() (+10 more)

### Community 77 - "vscode-extension/package.json"
Cohesion: 0.09
Nodes (22): activationEvents, default, description, type, categories, properties, title, contributes (+14 more)

### Community 78 - "AgentTestCase"
Cohesion: 0.21
Nodes (3): AgentTestCase, ApprovalTests, fake_opa()

### Community 83 - "WebhookEndpoint"
Cohesion: 0.15
Nodes (6): WebhookEndpoint, Meta, WebhookEndpointSerializer, Meta, SlackCommandTests, WebhookEndpointView

### Community 84 - "integrations/views.py"
Cohesion: 0.10
Nodes (11): SlackUser, Meta, EventSerializer, Meta, EventDetailView, EventListView, _ingest(), SignedWebhookView (+3 more)

### Community 86 - "AlertTests"
Cohesion: 0.32
Nodes (3): is_alert(), start(), AlertTests

### Community 87 - "Invite"
Cohesion: 0.18
Nodes (5): Invite, hash_token(), InviteSerializer, Meta, InviteListCreateView

### Community 88 - "Operations"
Cohesion: 0.11
Nodes (19): Audit anchor, Backups and restore, Deploy and rollback, First production setup, GitHub Actions, Health and monitoring, Known gaps, Load, security, and recovery checks (+11 more)

### Community 89 - "screen_arguments"
Cohesion: 0.18
Nodes (4): screen_arguments(), _tainted(), _walk(), GuardTests

### Community 90 - "django_db"
Cohesion: 0.06
Nodes (19): Migration, record_version_snapshot(), _hash(), verify_chain(), Migration, AuditEntry, Meta, McpConnection (+11 more)

### Community 91 - "Scene.tsx"
Cohesion: 0.16
Nodes (18): buildScene(), canvas2d(), cloudSprite(), CROSS, disc(), DOLPHIN, FLAP, GULL (+10 more)

### Community 94 - "alerts/page.tsx"
Cohesion: 0.32
Nodes (10): AlertsPage(), AskPage(), SECTIONS, SettingsLayout(), PageHeader(), canDecide(), Session, SessionContext (+2 more)

### Community 96 - "execute"
Cohesion: 0.13
Nodes (7): _checkpointer(), execute(), _lock(), restart_stuck(), PrivacyTests, RestartTests, stop_then_read()

### Community 97 - "agent"
Cohesion: 0.29
Nodes (7): build, command, container_name, env_file, extra_hosts, volumes, agent

### Community 99 - "integrations/tasks.py"
Cohesion: 0.11
Nodes (18): Organization, Integration, Meta, IntegrationSerializer, Meta, exponential_backoff(), _finished_run(), get_notion_page_text() (+10 more)

### Community 100 - "scheduler"
Cohesion: 0.15
Nodes (13): environment, environment, AUDIT_ANCHOR_DIR, build, command, env_file, environment, image (+5 more)

### Community 101 - "env"
Cohesion: 0.15
Nodes (13): env, ALLOWED_HOSTS, BACKEND_URL, DB_HOST, DB_NAME, DB_PASSWORD, DB_PORT, DB_USER (+5 more)

### Community 102 - "x-backend"
Cohesion: 0.17
Nodes (11): volumes, audit_anchors, model_cache, postgres_data, x-backend, build, env_file, environment (+3 more)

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
Cohesion: 0.29
Nodes (9): activate(), apiKey(), ask(), baseUrl(), escapeHtml(), request(), showAnswer(), vscode (+1 more)

### Community 108 - "backend"
Cohesion: 0.18
Nodes (11): runs-on, services, env, image, options, ports, POSTGRES_DB, POSTGRES_PASSWORD (+3 more)

### Community 109 - "Event"
Cohesion: 0.07
Nodes (19): Event, Meta, extract_text_from_event(), Command, Embedding, Meta, EmbeddingSerializer, Meta (+11 more)

### Community 110 - "_look_up_names"
Cohesion: 0.14
Nodes (5): _best_match(), _logins(), _look_up_names(), _repo_match(), NameLookupTests

### Community 112 - "TitleLookupTests"
Cohesion: 0.19
Nodes (6): _id_fields(), _search_for(), _takes_only_query(), _title_lookup(), _with_searches(), TitleLookupTests

### Community 113 - "api.ts"
Cohesion: 0.31
Nodes (11): ApiError, BASE_URL, fetchWithAuth(), firstMessage(), goToLogin(), logout(), readReply(), refresh() (+3 more)

### Community 114 - "AgentAction"
Cohesion: 0.23
Nodes (8): AgentAction, Meta, AgentActionSerializer, Meta, ActionDetailView, ActionStatusView, PendingActionsView, RejectActionView

### Community 115 - "services"
Cohesion: 0.22
Nodes (9): command, image, restart, volumes, image, restart, services, opa (+1 more)

### Community 116 - "integrations/tests.py"
Cohesion: 0.08
Nodes (8): get_adapter(), _slack_answer_text(), AlertIntakeTests, SignatureTests, SlackAnswerTests, SlackReplyTaskTests, SlackUserAdminTests, WebhookEndpointTests

### Community 117 - "agent"
Cohesion: 0.25
Nodes (8): build, command, depends_on, env_file, image, restart, volumes, agent

### Community 118 - "backup"
Cohesion: 0.25
Nodes (8): build, command, env_file, image, profiles, restart, volumes, backup

### Community 119 - "db"
Cohesion: 0.25
Nodes (8): environment, image, restart, volumes, POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, db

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
Nodes (32): GatewayError, NeedsClientDetails, ServerUnavailable, check_url(), client_metadata(), client_metadata_url(), disconnect(), discover() (+24 more)

### Community 124 - "requests"
Cohesion: 0.27
Nodes (4): verify_github(), verify_jira(), verify_notion(), verify_slack()

### Community 125 - "check-contrast.mjs"
Cohesion: 0.22
Nodes (4): css, failures, luminance(), ratio()

### Community 126 - "worker"
Cohesion: 0.29
Nodes (7): worker, build, command, env_file, image, restart, volumes

### Community 127 - "steps"
Cohesion: 0.38
Nodes (7): steps, steps, steps, name, run, uses, working-directory

### Community 128 - "Team"
Cohesion: 0.31
Nodes (5): Team, Meta, TeamSerializer, Meta, TeamListCreateView

### Community 130 - "APIKeySerializer"
Cohesion: 0.31
Nodes (4): APIKeySerializer, Meta, CreateAPIKeySerializer, APIKeyListCreateView

### Community 131 - "Slack app"
Cohesion: 0.33
Nodes (6): 1. Create the app, 2. Link people, 3. What Slack sends, Not tested, Security notes, Slack app

### Community 135 - "AgentOPSYN for VS Code"
Cohesion: 0.50
Nodes (3): Develop, RunWISE for VS Code, Use it

### Community 143 - "AuditLog"
Cohesion: 0.28
Nodes (5): AuditLog, Meta, AuditLogSerializer, Meta, AuditLogView

### Community 144 - "errors.py"
Cohesion: 0.33
Nodes (3): PolicyUnavailable, decide(), PolicyClientTests

## Knowledge Gaps
- **3 isolated node(s):** `PGPASSWORD`, `PGPASSWORD`, `PGPASSWORD`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 924 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **43 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `User` connect `agent/tests.py` to `agent/views.py`, `RegisterSerializer`, `Runbook`, `AuditLog`, `ManualIngestTests`, `AccountTests`, `tools.py`, `LearnTests`, `accounts/views.py`, `UserSerializer`, `client.py`, `.make_action`, `LlmTests`, `audit_anchor.py`, `WebhookEndpoint`, `integrations/views.py`, `SignInTests`, `AlertTests`, `Invite`, `django_db`, `execute`, `Event`, `AgentAction`, `integrations/tests.py`?**
  _High betweenness centrality (0.053) - this node is a cross-community bridge._
- **Are the 35 inferred relationships involving `User` (e.g. with `RegisterSerializer` and `UpdateProfileSerializer`) actually correct?**
  _`User` has 35 INFERRED edges - model-reasoned connections that need verification._
- **What connects `PGPASSWORD`, `PGPASSWORD`, `PGPASSWORD` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `with` be split into smaller, more focused modules?**
  _Cohesion score 0.045328399629972246 - nodes in this community are weakly interconnected._
- **Why does `Organization` connect `integrations/tasks.py` to `agent/views.py`, `agent/tests.py`, `RegisterSerializer`, `Runbook`, `AuditLog`, `ManualIngestTests`, `retriever.py`, `llm.py`, `AccountTests`, `tools.py`, `LearnTests`, `client.py`, `.make_action`, `LlmTests`, `audit_anchor.py`, `WebhookEndpoint`, `integrations/views.py`, `SignInTests`, `Invite`, `django_db`, `EmbeddingTaskTests`, `Event`, `AgentAction`, `integrations/tests.py`?**
  _High betweenness centrality (0.041) - this node is a cross-community bridge._
- **Are the 35 inferred relationships involving `Organization` (e.g. with `RegisterSerializer` and `AccountTests`) actually correct?**
  _`Organization` has 35 INFERRED edges - model-reasoned connections that need verification._
- **Should `agent/views.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07312925170068027 - nodes in this community are weakly interconnected._