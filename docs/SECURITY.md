# Security

These rules apply to the code that is built. Remaining gaps are in
`KNOWN_ISSUES.md`.

## What to protect

Tokens, company data, outside systems, approval records, and the AI's instructions.

## Main dangers

| Danger | Required protection |
|---|---|
| One company sees another's data | Organization filter and tests on every path |
| Malicious text tricks the AI | Treat text as untrusted; policy limits tools |
| MCP server changes a tool | Save a fingerprint; turn it off until reviewed |
| Custom server reaches our network | Block unsafe addresses and redirects |
| Token leaks | Encrypt, hide from logs, use smallest permissions |
| Fake webhook | Provider signature and time check |
| Action runs twice | Database lock and one-use action key |
| Approved action is changed | Bind approval to exact tool and inputs |
| Audit record is changed | App cannot edit; linked hashes plus an outside anchor detect changes |
| AI runs too long | Time, call, and cost limits |
| A personal key is stolen | Hash at rest, revoke individually, keep the person's own role |

## Login session and personal keys

- The login token lives in page memory for 15 minutes.
- The renewal token is in an HttpOnly, SameSite=Strict cookie. It works once, then is replaced.
- Renewal and logout need the `X-Requested-With` header, so other websites cannot call them.
- People join an organization with a one-use invite code that expires after 7 days.
- Anyone may create a personal API key for VS Code. Only its SHA-256 hash is stored, it can be revoked, and it acts as that person's own role. Admins can see company keys; other people see only their own.

## Slack and signed webhooks

- Slack requests need a valid signature and a timestamp within five minutes.
- Retries with `X-Slack-Retry-Num` never start a second question.
- A Slack member must be linked to an active person in the same company before any work starts.
- GitHub, Jira, and Datadog use a per-company address and a secret. Datadog's custom header is compared in constant time.
- The old unsigned `<source>/` API-key address no longer exists (D12).

## Risk tiers (D11)

| Tier | Meaning | Example | Default |
|---|---|---|---|
| 0 | Read-only | Read logs | Run |
| 1 | Small, easy change | Add ticket comment | Ask |
| 2 | Service change | Restart or scale | Ask |
| 3 | Serious or hard to undo | Roll back or delete | Ask; extra control to be decided |

Unknown tools are tier 3. If the policy service is down, block the call. A server's "read-only" label is only a hint.

## Prompt injection

No guard catches every attack. The main protection is that the AI **cannot** give itself access.

- Investigation can call only tier 0 tools. The tool list, the gateway, and the OPA policy each check this.
- Outside text sits inside random tags and never in the system message.
- AI-written tool inputs are at most 4,000 bytes, which limits what hostile text could carry out.
- Answers are shown as plain text, so they cannot load images or run code.
- Before a proposed change is saved, inputs copied from tool results must be plain identifiers; free text and instructions from another system are refused (S18).
- Tool text cannot change rules or approvals.
- Approval screens show exact inputs, not only an AI summary.
- Tests include hostile documents, alerts, tool results, and tool descriptions.

## Audit anchor

The database hash chain detects edits made in the table. A database owner could
rewrite the whole chain, so each entry is also appended to a keyed file outside
the database (`AUDIT_ANCHOR_DIR`). `python manage.py verify_audit` checks both.
Losing the anchor is itself detectable; treat a mismatch as an incident, not as
a reason to rewrite it.

## Approved actions

- The approval is bound to the exact tool fingerprint and inputs.
- The executor takes a row lock and a one-use transition, so two people cannot
  run the same action twice.
- Risk and permission are checked again after an edit and immediately before
  the call.
- The call goes through the gateway with the approver's own sign-in (D10).
- Repeatable actions may be retried up to the configured limit; others fail
  once and page.
- Undo and undo failure are audited. A sent message is not always reversible,
  so the UI labels it; do not promise a perfect reverse.

## Data sent to the AI model

The question, parts of tool results, and saved knowledge go to Groq (D6). Do not allow tools that read data Groq must not see. A local model comes later.

## Secrets

- `FERNET_KEY` protects saved tokens. Losing it makes them unreadable.
- Back it up separately from the database.
- `SECRET_KEY`, `FERNET_KEY`, `AUDIT_ANCHOR_KEY`, and database passwords are
  different long random values.
- There is no sample database password in the repository; Compose refuses to
  start without `DB_PASSWORD`.
- Keep database and Redis off the public network.
- `SLACK_BOT_TOKEN`, Jira tokens, and `KUBERNETES_TOKEN_FILE` are read on the
  server and never returned by an API or written to logs.

## If a secret leaks

1. Revoke it at the provider.
2. Replace it.
3. Check audit and provider logs.
4. Find the cause and add a test.
5. Do not paste the secret into an issue or chat.
