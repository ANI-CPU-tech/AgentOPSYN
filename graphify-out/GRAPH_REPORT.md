# Graph Report - AgentOPSYN  (2026-12-17)

## Corpus Check
- 233 files · ~96,309 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 12 file(s) not represented in the graph (top: (none) 6, .rego 2, .example 1)

## Summary
- 2683 nodes · 6502 edges · 164 communities (117 shown, 47 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 378 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `add729d6`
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
- User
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
- agent/tests.py
- RepoNameTests
- llm.py
- ci.yml
- fake_provider.py
- AccountTests
- server.py
- icons.tsx
- Fixed on 2026-12-09
- tools.py
- copilot-instructions.md
- LearnTests
- accounts/views.py
- record
- agent/tests.py
- graph.py
- check_action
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
- WebhookTests
- LlmTests
- redis
- IsAdmin
- time
- audit_anchor.py
- actions.py
- vscode-extension/package.json
- .api
- frontend/AGENTS.md
- lock.sh
- SlackCommandTests
- integrations/views.py
- SignInTests
- AlertTests
- benchmark_search.py
- Operations
- GuardTests
- django_db
- Scene.tsx
- EmbeddingTaskTests
- backend/views.py
- alerts/page.tsx
- IdentifyTests
- execute
- agent
- guard.py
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
- investigate
- FakeProvider
- TitleLookupTests
- compact_schema
- AgentActionSerializer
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
- Integration
- HealthTests
- hybrid_search
- Slack app
- runbooks/page.tsx
- KubernetesTests
- verify_restore.sh
- AgentOPSYN for VS Code
- backup.sh
- restore.sh
- execute_action
- approvals/models.py
- PolicyClientTests
- knowledge/views.py
- AllowlistTests
- ManualIngestTests
- TestCase
- SmallTextTests
- backup
- .put
- HybridSearchTests
- HonestResultTests
- heartbeat.py
- EvidenceFitTests
- encrypt_credential
- call_tool
- _slack_answer_text
- AuditLogSerializer
- _GuardedBackend
- catalog.py
- _TokenRejected
- _begin

## God Nodes (most connected - your core abstractions)
1. `said()` - 58 edges
2. `Notice()` - 51 edges
3. `User` - 48 edges
4. `AgentRun` - 46 edges
5. `Organization` - 46 edges
6. `errorText()` - 43 edges
7. `buttonClass()` - 37 edges
8. `GatewayError` - 35 edges
9. `api()` - 35 edges
10. `Spinner()` - 31 edges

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
- None detected.

## Communities (164 total, 47 thin omitted)

### Community 0 - "with"
Cohesion: 0.05
Nodes (46): environment, if, needs, runs-on, steps, env, REGISTRY, build_args (+38 more)

### Community 1 - "agent/views.py"
Cohesion: 0.07
Nodes (24): is_alert(), is_configured(), AgentRun, Meta, QueryLog, AgentRunSerializer, Meta, QueryLogSerializer (+16 more)

### Community 2 - "runner.py"
Cohesion: 0.09
Nodes (18): Migration, RunStep, Meta, cancel(), _checkpointer(), create_tables(), enqueue(), execute() (+10 more)

### Community 4 - "db"
Cohesion: 0.20
Nodes (10): container_name, environment, image, ports, restart, volumes, POSTGRES_DB, POSTGRES_PASSWORD (+2 more)

### Community 5 - "BaseAdapter"
Cohesion: 0.09
Nodes (6): BaseAdapter, DatadogAdapter, GitHubAdapter, JiraAdapter, NotionAdapter, SlackAdapter

### Community 6 - ".ask"
Cohesion: 0.10
Nodes (4): ConversationTests, InjectionTests, QuestionTests, said()

### Community 7 - "User"
Cohesion: 0.08
Nodes (16): Organization, User, Runbook, Meta, RunbookVersion, Meta, RunbookSerializer, Meta (+8 more)

### Community 8 - "AgentOPSYN"
Cohesion: 0.22
Nodes (9): Connect tools (MCP), Contribution, Notes, Project docs, RunWISE, Slack and VS Code, Start, Status (+1 more)

### Community 9 - "Notice"
Cohesion: 0.18
Nodes (35): ConnectorCallbackPage(), ConnectorsPage(), PageError(), Runbook, RunbookPage(), Version, RunbooksPage(), RegisterPage() (+27 more)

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
Cohesion: 0.10
Nodes (35): Question, AgentChat(), chatOf(), EXAMPLES, Item, merge(), BookIcon, ExternalIcon (+27 more)

### Community 15 - ".ready_tool"
Cohesion: 0.12
Nodes (4): PolicyUnavailable, decide(), PermissionTests, ToolCallTests

### Community 16 - "Progress"
Cohesion: 0.14
Nodes (14): Checked on 2026-12-08 (Docker, owner's machine), Checked on 2026-12-09 (Docker, owner's machine), Checked on 2026-12-13 (Docker, owner's machine), Continue from here, End-to-end fix (branch `fix/end-to-end`, started 2026-12-17), Keep this file true, Open questions, Phase 0 results (+6 more)

### Community 17 - "service.py"
Cohesion: 0.10
Nodes (12): NotAllowed, ToolGrant, Meta, mark_needs_sign_in(), check_tool(), count_tools(), fingerprint(), review_tool() (+4 more)

### Community 18 - "gateway/views.py"
Cohesion: 0.08
Nodes (29): UsableTool, Command, McpServer, Meta, McpTool, Meta, AuditEntrySerializer, Meta (+21 more)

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
Nodes (6): Adding a decision, Conflicts in the diagram, Decided by the owner, Decisions, Open questions, Set by the builder, approved by the owner on 2026-12-17 (D36)

### Community 36 - "Development"
Cohesion: 0.33
Nodes (6): Checks, Common problems, Daily commands, Development, First setup, Settings

### Community 37 - "retriever.py"
Cohesion: 0.21
Nodes (9): cosine_similarity(), _keyword_candidates(), keyword_search(), mmr_rerank(), _row(), _runbook_filter(), shannon_entropy(), _vector() (+1 more)

### Community 39 - "agent/tests.py"
Cohesion: 0.08
Nodes (22): Migration, Migration, Migration, Migration, Migration, Migration, Migration, Migration (+14 more)

### Community 41 - "llm.py"
Cohesion: 0.13
Nodes (14): AgentStop, check_org_limits(), _check_run_limits(), complete(), _error_code(), LimitReached, _litellm(), _refusal() (+6 more)

### Community 42 - "ci.yml"
Cohesion: 0.18
Nodes (10): runs-on, jobs, containers, name, on, pull_request, push, permissions (+2 more)

### Community 43 - "fake_provider.py"
Cohesion: 0.15
Nodes (3): start(), loop(), _start_heartbeat()

### Community 45 - "server.py"
Cohesion: 0.24
Nodes (9): create_jira_issue(), get_deployment_status(), list_deployment_revisions(), main(), restart_deployment(), rollback_deployment(), _safe(), scale_deployment() (+1 more)

### Community 46 - "icons.tsx"
Cohesion: 0.09
Nodes (37): SignedInLayout(), AuthLayout(), NotFound(), AppShell(), isCurrent(), NAV, NavItem, NavLinks() (+29 more)

### Community 47 - "Fixed on 2026-12-09"
Cohesion: 0.12
Nodes (8): _arguments(), _best_match(), _last_failure(), _wanted(), FailedCallRecoveryTests, can_ask(), grant_for(), Fixed on 2026-12-09

### Community 48 - "tools.py"
Cohesion: 0.15
Nodes (15): choose(), closeness(), describe(), _dumps(), fit(), _fit_json(), _fit_text(), _main_list() (+7 more)

### Community 50 - "LearnTests"
Cohesion: 0.12
Nodes (6): create_draft_from_action(), DraftTests, LearnTests, RegenerateTests, RunbookTestCase, VersionTests

### Community 51 - "accounts/views.py"
Cohesion: 0.04
Nodes (34): APIKey, Invite, Team, Meta, APIKeySerializer, Meta, CreateAPIKeySerializer, hash_token() (+26 more)

### Community 52 - "record"
Cohesion: 0.11
Nodes (8): record(), redact(), NeedsSignIn, disconnect(), pick_auth_method(), save_manual_client(), AuditTests, AlertAccountView

### Community 53 - "agent/tests.py"
Cohesion: 0.13
Nodes (8): beat(), AgentTestCase, KnowledgeSearchRunTests, NameLookupTests, ResultLineTests, TitleLookupRunTests, TriageFailureTests, WorkerDownTests

### Community 54 - "graph.py"
Cohesion: 0.09
Nodes (27): _after_investigate(), answer(), approval(), _ask(), on_wait(), _ask_person(), ask_tools(), build() (+19 more)

### Community 55 - "check_action"
Cohesion: 0.17
Nodes (17): _actor(), _audit(), check_action(), _check_interval(), _check_later(), _fail(), _final_failure(), _now() (+9 more)

### Community 56 - "executor.py"
Cohesion: 0.12
Nodes (17): ActionFailed, _as_json(), _as_result(), _before_state(), _call_check(), CheckFailed, _deployment_check(), _find_tool() (+9 more)

### Community 57 - "client.py"
Cohesion: 0.13
Nodes (13): FakeGateway, call_tool(), work(), _leaf_errors(), _limit_result(), _list_all(), list_tools(), _session() (+5 more)

### Community 58 - "dashboard/page.tsx"
Cohesion: 0.25
Nodes (14): data(), isReady(), Loaded, Metric(), OverviewPage(), Runbook, SERVER_STATUS, Step() (+6 more)

### Community 59 - "approvals/views.py"
Cohesion: 0.22
Nodes (5): ActionStatusView, ApproveActionView, RejectActionView, UndoActionView, _write_audit_log()

### Community 60 - "runbooks/page.tsx"
Cohesion: 0.12
Nodes (19): nextConfig, LoginPage(), MODES, CopyIcon, EyeIcon, EyeOffIcon, PasswordField(), NOTICE_TONE (+11 more)

### Community 61 - "db"
Cohesion: 0.18
Nodes (17): depends_on, depends_on, condition, db, opa, redis, condition, condition (+9 more)

### Community 62 - "frontend"
Cohesion: 0.20
Nodes (10): NEXT_PUBLIC_API_URL, build, container_name, depends_on, environment, ports, stdin_open, tty (+2 more)

### Community 64 - ".make_action"
Cohesion: 0.16
Nodes (5): _retry_safe(), ActionTestCase, ApproveTests, PagingTests, RejectTests

### Community 65 - "McpServerSerializer"
Cohesion: 0.28
Nodes (3): McpServerSerializer, Meta, connection_status()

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
Cohesion: 0.13
Nodes (7): get_adapter(), sign(), SignatureTests, WebhookTests, _hmac_sha256(), _same(), verify_signature()

### Community 72 - "redis"
Cohesion: 0.21
Nodes (12): healthcheck, interval, retries, test, timeout, command, container_name, healthcheck (+4 more)

### Community 73 - "IsAdmin"
Cohesion: 0.20
Nodes (4): IsAdmin, IsAdminOrEngineer, _embed(), RunbookDetailView

### Community 74 - "time"
Cohesion: 0.21
Nodes (5): main(), one(), percentile(), call(), main()

### Community 75 - "audit_anchor.py"
Cohesion: 0.17
Nodes (9): append(), _enabled(), _key(), _mac(), _path(), verify(), verify_all(), anchor() (+1 more)

### Community 76 - "actions.py"
Cohesion: 0.14
Nodes (20): create_jira_issue(), _deployment(), _earlier_templates(), _env(), get_deployment_status(), _jira_auth(), _k8s_request(), list_deployment_revisions() (+12 more)

### Community 77 - "vscode-extension/package.json"
Cohesion: 0.09
Nodes (22): activationEvents, default, description, type, categories, properties, title, contributes (+14 more)

### Community 78 - ".api"
Cohesion: 0.21
Nodes (3): ApprovalTests, UsageTests, Item table

### Community 84 - "integrations/views.py"
Cohesion: 0.07
Nodes (19): Event, Meta, SlackUser, Meta, WebhookEndpoint, Meta, EventSerializer, Meta (+11 more)

### Community 85 - "SignInTests"
Cohesion: 0.12
Nodes (4): GatewayTestCase, SignInTests, decrypt_credential(), get_fernet()

### Community 86 - "AlertTests"
Cohesion: 0.29
Nodes (3): start(), AlertTests, fake_opa()

### Community 88 - "Operations"
Cohesion: 0.11
Nodes (19): Audit anchor, Backups and restore, Deploy and rollback, First production setup, GitHub Actions, Health and monitoring, Known gaps, Load, security, and recovery checks (+11 more)

### Community 90 - "django_db"
Cohesion: 0.07
Nodes (16): classify_risk(), _hash(), verify_chain(), Command, AuditEntry, Meta, McpConnection, Meta (+8 more)

### Community 91 - "Scene.tsx"
Cohesion: 0.16
Nodes (18): buildScene(), canvas2d(), cloudSprite(), CROSS, disc(), DOLPHIN, FLAP, GULL (+10 more)

### Community 94 - "alerts/page.tsx"
Cohesion: 0.18
Nodes (21): AlertsPage(), ApprovalsPage(), asRunAction(), QueuedAction, AskPage(), SECTIONS, SettingsLayout(), ApprovalIcon (+13 more)

### Community 96 - "execute"
Cohesion: 0.19
Nodes (3): PrivacyTests, RestartTests, stop_then_read()

### Community 97 - "agent"
Cohesion: 0.29
Nodes (7): build, command, container_name, env_file, extra_hosts, volumes, agent

### Community 98 - "guard.py"
Cohesion: 0.19
Nodes (6): _choices(), keep_unchanged(), screen_arguments(), _source(), _walk(), _warning()

### Community 99 - "integrations/tasks.py"
Cohesion: 0.13
Nodes (14): undo_problem(), exponential_backoff(), _finished_run(), get_notion_page_text(), normalize_and_embed(), _post_slack(), post_slack_answer(), post_slack_channel_answer() (+6 more)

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
Cohesion: 0.29
Nodes (9): activate(), apiKey(), ask(), baseUrl(), escapeHtml(), request(), showAnswer(), vscode (+1 more)

### Community 108 - "backend"
Cohesion: 0.18
Nodes (11): runs-on, services, env, image, options, ports, POSTGRES_DB, POSTGRES_PASSWORD (+3 more)

### Community 109 - "knowledge/tasks.py"
Cohesion: 0.07
Nodes (20): chunk_text(), extract_text_from_event(), simple_token_count(), Embedding, Meta, chunk_and_embed(), get_model(), _load() (+12 more)

### Community 110 - "investigate"
Cohesion: 0.15
Nodes (11): _call_key(), _fix_repos(), identify(), investigate(), _logins(), _look_up_names(), _read(), _repo_match() (+3 more)

### Community 112 - "TitleLookupTests"
Cohesion: 0.21
Nodes (3): _title_lookup(), read(), TitleLookupTests

### Community 113 - "compact_schema"
Cohesion: 0.16
Nodes (6): NullInputTests, _allow_null(), _clip(), _compact(), compact_schema(), _nullable()

### Community 114 - "AgentActionSerializer"
Cohesion: 0.43
Nodes (4): AgentActionSerializer, Meta, ActionDetailView, PendingActionsView

### Community 115 - "services"
Cohesion: 0.40
Nodes (5): command, image, restart, volumes, opa

### Community 116 - "integrations/tests.py"
Cohesion: 0.11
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
Nodes (29): as_list(), GatewayError, NeedsApproval, NeedsClientDetails, ServerUnavailable, check_url(), _is_dev_host(), is_public_ip() (+21 more)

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

### Community 128 - "Integration"
Cohesion: 0.15
Nodes (11): Integration, Meta, IntegrationSerializer, Meta, Accepted limits, Fixed earlier, Fixed on 2026-12-04, Fixed on 2026-12-08 (+3 more)

### Community 131 - "Slack app"
Cohesion: 0.33
Nodes (6): 1. Create the app, 2. Link people, 3. What Slack sends, Not tested, Security notes, Slack app

### Community 132 - "runbooks/page.tsx"
Cohesion: 0.17
Nodes (9): FILTERS, Runbook, SearchResult, RISK, RUN_STATUS, RUNBOOK_STATUS, RunStatus, Tone (+1 more)

### Community 135 - "AgentOPSYN for VS Code"
Cohesion: 0.50
Nodes (3): Develop, RunWISE for VS Code, Use it

### Community 142 - "execute_action"
Cohesion: 0.25
Nodes (3): execute_action(), run_action(), ExecuteTests

### Community 143 - "approvals/models.py"
Cohesion: 0.22
Nodes (5): line(), AgentAction, Meta, AuditLog, Meta

### Community 145 - "knowledge/views.py"
Cohesion: 0.20
Nodes (4): EmbeddingSerializer, Meta, ManualIngestView, SemanticSearchView

### Community 148 - "TestCase"
Cohesion: 0.22
Nodes (6): score(), hybrid(), keyword(), BenchmarkTests, BENCHMARKS_FOR(), search()

### Community 149 - "SmallTextTests"
Cohesion: 0.18
Nodes (3): clean_citations(), _source_url(), SmallTextTests

### Community 150 - "backup"
Cohesion: 0.18
Nodes (11): container_name, entrypoint, environment, image, restart, volumes, DB_HOST, DB_NAME (+3 more)

### Community 151 - ".put"
Cohesion: 0.24
Nodes (6): _recheck_for_approval(), _risk_for(), _tool_for(), check_arguments(), decide(), offerable()

### Community 153 - "HonestResultTests"
Cohesion: 0.42
Nodes (3): HonestResultTests, slow(), slow()

### Community 154 - "heartbeat.py"
Cohesion: 0.29
Nodes (3): alive(), last_seen(), waiting_for()

### Community 156 - "encrypt_credential"
Cohesion: 0.38
Nodes (3): get_access_token(), _token_fields(), encrypt_credential()

### Community 157 - "call_tool"
Cohesion: 0.33
Nodes (3): approval_problem(), call_tool(), log()

### Community 159 - "AuditLogSerializer"
Cohesion: 0.50
Nodes (3): AuditLogSerializer, Meta, AuditLogView

## Knowledge Gaps
- **3 isolated node(s):** `PGPASSWORD`, `PGPASSWORD`, `PGPASSWORD`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 980 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **47 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Continue from here (2026-12-17, end of session 1)` connect `executor.py` to `guard.py`, `runner.py`, `knowledge/tasks.py`, `RunView.tsx`, `Progress`, `graph.py`, `check_action`?**
  _High betweenness centrality (0.147) - this node is a cross-community bridge._
- **Are the 26 inferred relationships involving `User` (e.g. with `RegisterSerializer` and `UpdateProfileSerializer`) actually correct?**
  _`User` has 26 INFERRED edges - model-reasoned connections that need verification._
- **What connects `PGPASSWORD`, `PGPASSWORD`, `PGPASSWORD` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `with` be split into smaller, more focused modules?**
  _Cohesion score 0.045328399629972246 - nodes in this community are weakly interconnected._
- **Why does `Proposal()` connect `RunView.tsx` to `Notice`, `executor.py`, `dashboard/page.tsx`, `webhooks/page.tsx`, `alerts/page.tsx`?**
  _High betweenness centrality (0.144) - this node is a cross-community bridge._
- **Are the 33 inferred relationships involving `AgentRun` (e.g. with `start()` and `_after_investigate()`) actually correct?**
  _`AgentRun` has 33 INFERRED edges - model-reasoned connections that need verification._
- **Should `agent/views.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07205387205387205 - nodes in this community are weakly interconnected._