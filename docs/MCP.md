# MCP gateway

**Status: built in `backend/gateway/`. A real GitHub sign-in worked on 2026-12-03; others are not tested.** Facts were checked on 2026-12-02; check again before relying on them.

## Current MCP rules

The current spec is [2026-07-28](https://modelcontextprotocol.io/specification/2026-07-28). Important changes:

- There is no connection handshake or protocol session.
- HTTP+SSE is deprecated. Use Streamable HTTP.
- Dynamic Client Registration (DCR, automatic app registration) is deprecated but allowed as a fallback.
- The preferred automatic method is a Client ID Metadata Document (CIMD): a public HTTPS file that describes our app.
- Sampling, roots, and protocol logging are deprecated. Do not build on them.
- A server may reply "input required". Our gateway must ask the user or stop safely.

Official Python SDK seen: `mcp` 2.3.0. Its `Client` supports both old and new servers; four real public servers worked. SDK v2 renamed its `FastMCP` class to `MCPServer`. The separate `fastmcp` package is not used (D13).

## Our operations server

`backend/ops_mcp/` is our own server (D13), built with the SDK's `MCPServer`.
It offers six reviewed tools: deployment status, restart, scale, rollback, Jira
issue creation, and a Slack message. It repeats its own namespace, deployment,
project, and channel allowlists, so a policy mistake in the gateway cannot
widen it. Register it with `python manage.py register_ops_server`; the command
refuses tools it does not know and every call still passes through the gateway,
policy, approval, and audit path.

## Sign-in choice order

1. App details registered by the owner
2. CIMD, if supported
3. DCR, if supported
4. Ask an admin for app details

CIMD needs a public HTTPS address, so it does not work with a local-only setup. For local DCR, send `application_type: "native"`.

## Provider facts

The full list of 31 is in `backend/gateway/catalog.py`. All 31 answered our gateway's check on 2026-12-02. Only a GitHub sign-in was tested for real. Microsoft Learn, DeepWiki, Context7, and AWS Knowledge need no sign-in; loading their tools worked, and a Microsoft Learn search ran.

| Provider | Address checked | CIMD advertised | DCR advertised | Likely work |
|---|---|---|---|---|
| GitHub | `https://api.githubcopilot.com/mcp/` | No | No | Create an app |
| Atlassian | `https://mcp.atlassian.com/v1/mcp` | No | Yes | Sign in |
| Notion | `https://mcp.notion.com/mcp` | Yes | Yes | Sign in |
| Slack | `https://mcp.slack.com/mcp` | No | No | Create an app |
| Datadog | `https://mcp.datadoghq.com/v1/mcp` | No | Yes | Sign in; US1 region |
| Asana | `https://mcp.asana.com/v2/mcp` | No | No | Create an app |
| PagerDuty | `https://mcp.pagerduty.com/mcp` | Yes | No | Create an app locally; sign in once online |
| Grafana Cloud | `https://mcp.grafana.com/mcp` | Yes | Yes | Not in the catalogue (D14, Q12) |
| Grafana | Self-hosted `mcp-grafana` | Not standard MCP sign-in | Not standard MCP sign-in | D14 |

`mcp-grafana` has a per-user mode, but each request must already carry a Grafana login or token. Its refusal does not start a standard sign-in. It also has `--disable-write` for read-only use.

## Tool-call path

```text
Request
-> check user and organization
-> check server and tool are allowed
-> check tool description has not changed
-> check inputs
-> OPA decides risk and permission
-> use the correct person's token
-> write "started" audit record
-> call server with time and size limits
-> write result to audit log
-> return it as untrusted text
```

If policy, audit, or sign-in fails, **do not run the tool**.

## Data

| Record | Purpose |
|---|---|
| `McpServer` | Organization, name, address, status |
| `McpOAuthClient` | App details, tied to the exact sign-in issuer |
| `McpConnection` | One person's encrypted sign-in to one server |
| `McpTool` | Tool details, fingerprint, allowed flag, risk |
| `OAuthState` | Short-lived, one-use sign-in attempt |
| `AuditEntry` | History without secrets; linked hashes, no edits |

## Sign-in rules

- Use PKCE (`S256`) and a one-use `state` tied to the user's session.
- Send `resource`, so the token is for that server.
- If the reply includes `iss`, check that it matches.
- Tie saved app details to their issuer. Never use them with another issuer.
- Encrypt tokens and refresh them under a lock.
- Never send an AgentOPSYN token to an MCP server.
- On disconnect, delete the token and revoke it when supported.

## Custom server rules

- HTTPS only, with normal certificate checks
- Block private, local, link-local, and cloud-metadata addresses
- Check every DNS result; connect only to the checked address
- Follow no redirects; limit time (30 s) and result size (5 MB)
- Do not allow users to enter commands (`stdio`)
- New or changed tools stay off until an admin reviews them

## Sources

- [MCP changes](https://modelcontextprotocol.io/specification/2026-07-28/changelog)
- [App registration](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization/client-registration)
- [Sign-in security](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization/security-considerations)
- [Python SDK changes](https://py.sdk.modelcontextprotocol.io/whats-new/)
- [Grafana MCP](https://github.com/grafana/mcp-grafana)
