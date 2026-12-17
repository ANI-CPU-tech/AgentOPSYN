# Graph Report - AgentOPSYN  (2026-12-17)

## Corpus Check
- 238 files · ~102,686 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 12 file(s) not represented in the graph (top: (none) 6, .rego 2, .example 1)

## Summary
- 2809 nodes · 6951 edges · 174 communities (115 shown, 59 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 465 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `5892fbc3`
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
- team/page.tsx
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
- runbooks/tasks.py
- ui.tsx
- approvals/views.py
- icons.tsx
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
- GatewayError
- integrations/views.py
- SignInTests
- AlertTests
- re
- Operations
- DraftTests
- Fixed on 2026-12-09
- Scene.tsx
- AuditEntry
- heartbeat.py
- approvals/page.tsx
- McpTool
- webhooks/page.tsx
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
- benchmark_search.py
- encrypt_credential
- Item table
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
- EmbeddedSearchTests
- Slack app
- verify_restore.sh
- AgentOPSYN for VS Code
- backup.sh
- restore.sh
- MemberTests
- RepoNameTests
- choose
- SignedWebhookView
- TestCase
- accounts/serializers.py
- WorkerDownTests
- backup
- AnchorTests
- HybridSearchTests
- webhooks.py
- AlertIntakeTests
- McpServerSerializer
- WebhookTests
- SlackReplyTaskTests
- SlackUserAdminTests
- TeamTests
- PolicyUnavailable
- OAuthState
- API
- _evidence
- RunStep
- RunbookVersion
- _slack_answer_text
- Command
- get_adapter
- WebhookEndpoint

## God Nodes (most connected - your core abstractions)
1. `said()` - 60 edges
2. `Notice()` - 58 edges
3. `McpTool` - 56 edges
4. `errorText()` - 52 edges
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
- `Item table` --references--> `ConversationTests`  [INFERRED]
  PROGRESS.md → backend/agent/tests.py

## Import Cycles
- 2-file cycle: `backend/backend/__init__.py -> backend/backend/celery.py -> backend/backend/__init__.py`

## Communities (174 total, 59 thin omitted)

### Community 0 - "with"
Cohesion: 0.05
Nodes (46): environment, if, needs, runs-on, steps, env, REGISTRY, build_args (+38 more)

### Community 1 - "QueryLogSerializer"
Cohesion: 0.11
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
Nodes (7): ConversationTests, InjectionTests, PrivacyTests, QuestionTests, RestartTests, stop_then_read(), said()

### Community 7 - "Runbook"
Cohesion: 0.13
Nodes (8): record_version_snapshot(), Runbook, Meta, create_draft_from_action(), publish(), snapshot(), update_runbook(), LearnTests

### Community 8 - "AgentOPSYN"
Cohesion: 0.22
Nodes (9): Connect tools (MCP), Contribution, Notes, Project docs, RunWISE, Slack and VS Code, Start, Status (+1 more)

### Community 9 - "Notice"
Cohesion: 0.18
Nodes (42): AlertsPage(), ConnectorCallbackPage(), ConnectorsPage(), PageError(), Runbook, RunbookPage(), Version, FILTERS (+34 more)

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
Cohesion: 0.11
Nodes (31): Question, AgentChat(), chatOf(), EXAMPLES, Item, merge(), BookIcon, InfoIcon (+23 more)

### Community 16 - "Progress"
Cohesion: 0.14
Nodes (14): Checked on 2026-12-08 (Docker, owner's machine), Checked on 2026-12-09 (Docker, owner's machine), Checked on 2026-12-13 (Docker, owner's machine), Continue from here, End-to-end fix (branch `fix/end-to-end`, started 2026-12-17), Keep this file true, Open questions, Phase 0 results (+6 more)

### Community 17 - "AgentRun"
Cohesion: 0.09
Nodes (22): is_alert(), Migration, AgentRun, Meta, ToolRequest, Meta, cancel(), _checkpointer() (+14 more)

### Community 18 - "gateway/views.py"
Cohesion: 0.07
Nodes (28): as_list(), Connector, AuditEntrySerializer, Meta, BulkReviewSerializer, BulkToolSerializer, CallbackSerializer, McpToolSerializer (+20 more)

### Community 19 - "frontend/README.md"
Cohesion: 0.50
Nodes (3): Deploy on Vercel, Getting Started, Learn More

### Community 28 - "team/page.tsx"
Cohesion: 0.18
Nodes (18): Member, Invite, inviteState(), MyTeam(), ROLE_HELP, Team, TeamSettings(), TeamSettingsPage() (+10 more)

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
Cohesion: 0.15
Nodes (13): hybrid(), keyword(), cosine_similarity(), encode_query(), hybrid_search(), _keyword_candidates(), keyword_search(), mmr_rerank() (+5 more)

### Community 39 - "uuid"
Cohesion: 0.07
Nodes (23): Migration, Migration, Migration, Migration, Migration, Migration, Migration, Migration (+15 more)

### Community 40 - "Fixed on 2026-12-09"
Cohesion: 0.14
Nodes (8): _id_fields(), _search_for(), _takes_only_query(), _title_lookup(), _with_searches(), TitleLookupRunTests, read(), TitleLookupTests

### Community 41 - "llm.py"
Cohesion: 0.16
Nodes (13): check_org_limits(), _check_run_limits(), complete(), _error_code(), is_configured(), _litellm(), _refusal(), _retry_wait() (+5 more)

### Community 42 - "ci.yml"
Cohesion: 0.18
Nodes (10): runs-on, jobs, containers, name, on, pull_request, push, permissions (+2 more)

### Community 43 - "client.py"
Cohesion: 0.08
Nodes (10): call_tool(), _leaf_errors(), _session(), _GuardedBackend, GuardedTransport, _is_dev_host(), is_public_ip(), _LimitedStream (+2 more)

### Community 45 - "APIKey"
Cohesion: 0.14
Nodes (6): APIKey, APIKeySerializer, Meta, CreateAPIKeySerializer, APIKeyListCreateView, APIKeyAuthentication

### Community 46 - "icons.tsx"
Cohesion: 0.12
Nodes (31): SignedInLayout(), SettingsLayout(), AuthLayout(), NotFound(), AppShell(), isCurrent(), NAV, NavItem (+23 more)

### Community 47 - "Known issues"
Cohesion: 0.13
Nodes (13): undo_problem(), Integration, Meta, IntegrationSerializer, Meta, Accepted limits, Fixed earlier, Fixed on 2026-12-04 (+5 more)

### Community 48 - "tools.py"
Cohesion: 0.11
Nodes (13): EvidenceFitTests, _allow_null(), _dumps(), fit(), _fit_json(), _fit_text(), _main_list(), _matches() (+5 more)

### Community 50 - "service.py"
Cohesion: 0.09
Nodes (12): _recheck_for_approval(), _tool_for(), McpConnection, Meta, ToolGrant, Meta, can_ask(), connection_status() (+4 more)

### Community 51 - "executor.py"
Cohesion: 0.05
Nodes (47): ActionFailed, _actor(), _as_json(), _as_result(), _audit(), _before_state(), _begin(), _call_check() (+39 more)

### Community 52 - "GuardTests"
Cohesion: 0.11
Nodes (8): _choices(), keep_unchanged(), screen_arguments(), _source(), _walk(), _warning(), GuardTests, screen()

### Community 53 - "AgentTestCase"
Cohesion: 0.13
Nodes (5): AgentTestCase, KnowledgeSearchRunTests, TriageFailureTests, UsageTests, fake_opa()

### Community 54 - "graph.py"
Cohesion: 0.11
Nodes (28): _after_investigate(), answer(), approval(), _ask(), on_wait(), _ask_person(), ask_tools(), build() (+20 more)

### Community 55 - "knowledge/tasks.py"
Cohesion: 0.13
Nodes (12): chunk_text(), extract_text_from_event(), simple_token_count(), chunk_and_embed(), get_model(), _load(), _load_in_background(), _mark() (+4 more)

### Community 56 - "Fixed on 2026-12-09"
Cohesion: 0.16
Nodes (5): _arguments(), NullInputTests, _clip(), _compact(), compact_schema()

### Community 57 - "runbooks/tasks.py"
Cohesion: 0.11
Nodes (5): _start_heartbeat(), _Noop, build_runbook_prompt_from_query(), generate_runbook_content(), generate_runbook()

### Community 58 - "ui.tsx"
Cohesion: 0.14
Nodes (24): data(), isReady(), Loaded, Metric(), OverviewPage(), Runbook, SERVER_STATUS, Step() (+16 more)

### Community 59 - "approvals/views.py"
Cohesion: 0.11
Nodes (15): AuditLog, Meta, AgentActionSerializer, Meta, AuditLogSerializer, Meta, ActionDetailView, ActionStatusView (+7 more)

### Community 60 - "icons.tsx"
Cohesion: 0.09
Nodes (30): nextConfig, AccountPage(), SECTIONS, LoginPage(), MODES, ResetForm(), ResetPage(), EyeIcon (+22 more)

### Community 61 - "db"
Cohesion: 0.18
Nodes (17): depends_on, depends_on, condition, db, opa, redis, condition, condition (+9 more)

### Community 62 - "frontend"
Cohesion: 0.20
Nodes (10): NEXT_PUBLIC_API_URL, build, container_name, depends_on, environment, ports, stdin_open, tty (+2 more)

### Community 64 - "ToolInfo"
Cohesion: 0.12
Nodes (13): FakeGateway, work(), _limit_result(), _list_all(), list_tools(), _tool_info(), ToolInfo, ToolResult (+5 more)

### Community 65 - "User"
Cohesion: 0.14
Nodes (8): Organization, User, McpServer, Meta, McpTool, Meta, SlackUser, Meta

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

### Community 71 - "LlmTests"
Cohesion: 0.16
Nodes (3): LlmTests, ResultLineTests, line()

### Community 72 - "redis"
Cohesion: 0.21
Nodes (12): healthcheck, interval, retries, test, timeout, command, container_name, healthcheck (+4 more)

### Community 73 - "RunbookSerializer"
Cohesion: 0.14
Nodes (11): IsAdmin, IsAdminOrEngineer, RunbookSerializer, Meta, visible_runbooks(), _embed(), RunbookDetailView, RunbookListView (+3 more)

### Community 74 - "record"
Cohesion: 0.09
Nodes (10): record(), anchor(), redact(), disconnect(), pick_auth_method(), save_manual_client(), suggested_tier(), sync_tools() (+2 more)

### Community 75 - "audit_anchor.py"
Cohesion: 0.32
Nodes (7): append(), _enabled(), _key(), _mac(), _path(), verify(), verify_all()

### Community 76 - "actions.py"
Cohesion: 0.05
Nodes (32): create_jira_issue(), _deployment(), _earlier_templates(), _env(), get_deployment_status(), _jira_auth(), _k8s_request(), list_deployment_revisions() (+24 more)

### Community 77 - "vscode-extension/package.json"
Cohesion: 0.07
Nodes (26): activationEvents, default, description, type, default, description, type, categories (+18 more)

### Community 78 - "ToolList.tsx"
Cohesion: 0.14
Nodes (20): Props, Props, ServerCard(), STATUS, Catalog, Connector, Server, Tool (+12 more)

### Community 83 - "GatewayError"
Cohesion: 0.14
Nodes (12): GatewayError, NeedsApproval, NeedsSignIn, NotAllowed, UnsafeAddress, mark_needs_sign_in(), call_tool(), log() (+4 more)

### Community 84 - "integrations/views.py"
Cohesion: 0.09
Nodes (10): EventSerializer, Meta, WebhookEndpointSerializer, Meta, EventDetailView, EventListView, SlackUserDetailView, SlackUserView (+2 more)

### Community 85 - "SignInTests"
Cohesion: 0.14
Nodes (4): GatewayTestCase, BulkReviewTests, FirstSignInTests, SignInTests

### Community 87 - "re"
Cohesion: 0.18
Nodes (4): clean_citations(), _fix_repos(), _logins(), _repo_match()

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
Cohesion: 0.16
Nodes (18): buildScene(), canvas2d(), cloudSprite(), CROSS, disc(), DOLPHIN, FLAP, GULL (+10 more)

### Community 92 - "AuditEntry"
Cohesion: 0.14
Nodes (6): _hash(), verify_chain(), Command, AuditEntry, Meta, ConcurrencyTests

### Community 93 - "heartbeat.py"
Cohesion: 0.15
Nodes (6): alive(), last_seen(), start(), HealthCheckMiddleware, health(), ready()

### Community 94 - "approvals/page.tsx"
Cohesion: 0.29
Nodes (11): ApprovalsPage(), asRunAction(), QueuedAction, AskPage(), ApprovalIcon, RefreshIcon, ArgumentWarning, RunAction (+3 more)

### Community 96 - "webhooks/page.tsx"
Cohesion: 0.20
Nodes (15): addressOf(), API_BASE, DatadogPayload(), Endpoint, SlackLink, Source, sourceLabel(), SOURCES (+7 more)

### Community 97 - "agent"
Cohesion: 0.29
Nodes (7): build, command, container_name, env_file, extra_hosts, volumes, agent

### Community 98 - "accounts/views.py"
Cohesion: 0.05
Nodes (27): end_access_token(), end_user_sessions(), EndableJWTAuthentication, UserSerializer, Meta, _admins_left(), APIKeyRevokeView, AssignUserTeamView (+19 more)

### Community 99 - "integrations/tasks.py"
Cohesion: 0.16
Nodes (11): _asking(), exponential_backoff(), _finished_run(), normalize_and_embed(), _permission_text(), _post_slack(), post_slack_answer(), post_slack_channel_answer() (+3 more)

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

### Community 110 - "AgentRunSerializer"
Cohesion: 0.15
Nodes (6): AgentRunSerializer, Meta, RunActionSerializer, ToolRequestSerializer, waiting_for(), AlertRunDetailView

### Community 113 - "encrypt_credential"
Cohesion: 0.21
Nodes (6): finish(), get_access_token(), _token_fields(), decrypt_credential(), encrypt_credential(), get_fernet()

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
Cohesion: 0.08
Nodes (24): NeedsClientDetails, ServerUnavailable, McpOAuthClient, Meta, check_url(), client_metadata(), client_metadata_url(), discover() (+16 more)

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
Cohesion: 0.18
Nodes (4): Event, Meta, Command, requeue_unembedded()

### Community 130 - "EmbeddedSearchTests"
Cohesion: 0.05
Nodes (11): ProductionHealthTests, score(), BenchmarkTests, BENCHMARKS_FOR(), search(), DocumentTests, EmbeddedSearchTests, EmbeddingTaskTests (+3 more)

### Community 131 - "Slack app"
Cohesion: 0.33
Nodes (6): 1. Create the app, 2. Link people, 3. What Slack sends, Not tested, Security notes, Slack app

### Community 135 - "AgentOPSYN for VS Code"
Cohesion: 0.50
Nodes (3): Develop, RunWISE for VS Code, Use it

### Community 145 - "choose"
Cohesion: 0.23
Nodes (7): _source_url(), SmallTextTests, choose(), closeness(), describe(), _tool_vector(), UsableTool

### Community 146 - "SignedWebhookView"
Cohesion: 0.26
Nodes (3): _ingest(), SignedWebhookView, TestAlertView

### Community 148 - "accounts/serializers.py"
Cohesion: 0.08
Nodes (13): Invite, Team, Meta, hash_token(), InviteSerializer, Meta, RegisterSerializer, TeamSerializer (+5 more)

### Community 149 - "WorkerDownTests"
Cohesion: 0.35
Nodes (3): beat(), loop(), WorkerDownTests

### Community 150 - "backup"
Cohesion: 0.18
Nodes (11): container_name, entrypoint, environment, image, restart, volumes, DB_HOST, DB_NAME (+3 more)

### Community 153 - "webhooks.py"
Cohesion: 0.31
Nodes (4): sign(), _hmac_sha256(), _same(), verify_signature()

### Community 160 - "PolicyUnavailable"
Cohesion: 0.36
Nodes (3): PolicyUnavailable, decide(), PolicyClientTests

### Community 163 - "OAuthState"
Cohesion: 0.29
Nodes (3): OAuthState, clean_old_sign_ins(), Data

### Community 164 - "API"
Cohesion: 0.50
Nodes (3): Added 2026-12-17 (branch `fix/end-to-end`), API, MCP gateway

### Community 165 - "_evidence"
Cohesion: 0.29
Nodes (3): _data(), _earlier_turns(), _evidence()

### Community 167 - "RunbookVersion"
Cohesion: 0.33
Nodes (4): RunbookVersion, Meta, RunbookVersionSerializer, Meta

## Knowledge Gaps
- **3 isolated node(s):** `PGPASSWORD`, `PGPASSWORD`, `PGPASSWORD`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1016 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **59 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Continue from here (2026-12-17, end of session 1)` connect `executor.py` to `Runbook`, `RunView.tsx`, `Progress`, `AgentRun`, `GuardTests`, `graph.py`, `runbooks/tasks.py`?**
  _High betweenness centrality (0.167) - this node is a cross-community bridge._
- **Are the 34 inferred relationships involving `McpTool` (e.g. with `_read()` and `risk_check()`) actually correct?**
  _`McpTool` has 34 INFERRED edges - model-reasoned connections that need verification._
- **What connects `PGPASSWORD`, `PGPASSWORD`, `PGPASSWORD` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `with` be split into smaller, more focused modules?**
  _Cohesion score 0.045328399629972246 - nodes in this community are weakly interconnected._
- **Why does `Proposal()` connect `RunView.tsx` to `Notice`, `ui.tsx`, `executor.py`, `approvals/page.tsx`?**
  _High betweenness centrality (0.164) - this node is a cross-community bridge._
- **Should `QueryLogSerializer` be split into smaller, more focused modules?**
  _Cohesion score 0.10526315789473684 - nodes in this community are weakly interconnected._
- **Why does `McpTool` connect `User` to `ChatToolPermissionTests`, `.ask`, `.ready_tool`, `RepoNameTests`, `choose`, `gateway/views.py`, `OAuthState`, `Fixed on 2026-12-09`, `Command`, `tools.py`, `service.py`, `executor.py`, `AgentTestCase`, `graph.py`, `approvals/views.py`, `ToolInfo`, `record`, `GatewayError`, `SignInTests`, `McpTool`, `Item table`?**
  _High betweenness centrality (0.053) - this node is a cross-community bridge._