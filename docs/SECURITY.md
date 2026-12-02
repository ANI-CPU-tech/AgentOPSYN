# Security

**These are target rules. Today's code does not meet all of them.** See `KNOWN_ISSUES.md`.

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
| Audit record is changed | App cannot edit; linked hashes detect changes |
| AI runs too long | Time, call, and cost limits |

## Proposed risk tiers (Q7)

| Tier | Meaning | Example | Default |
|---|---|---|---|
| 0 | Read-only | Read logs | Run |
| 1 | Small, easy change | Add ticket comment | Ask |
| 2 | Service change | Restart or scale | Ask |
| 3 | Serious or hard to undo | Roll back or delete | Ask; extra control to be decided |

Unknown tools are tier 3. If the policy service is down, block the call. A server's "read-only" label is only a hint.

## Prompt injection

No guard catches every attack. The main protection is that the AI **cannot** give itself access.

- Investigation can call only tier 0 tools.
- Tool text cannot change rules or approvals.
- Approval screens show exact inputs, not only an AI summary.
- Tests include hostile documents, alerts, tool results, and tool descriptions.

## Secrets

- `FERNET_KEY` protects saved tokens. Losing it makes them unreadable.
- Back it up separately from the database.
- Support key changes before production.
- Replace the sample database password before production.
- Keep database and Redis off the public network.

## If a secret leaks

1. Revoke it at the provider.
2. Replace it.
3. Check audit and provider logs.
4. Find the cause and add a test.
5. Do not paste the secret into an issue or chat.
