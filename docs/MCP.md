# MCP gateway

**Status: proposed design. Nothing here is built.** Facts were checked on 2026-12-02; check again before coding.

## Current MCP rules

The current spec is [2026-07-28](https://modelcontextprotocol.io/specification/2026-07-28). Important changes:

- There is no connection handshake or protocol session.
- HTTP+SSE is deprecated. Use Streamable HTTP.
- Dynamic Client Registration (DCR, automatic app registration) is deprecated but allowed as a fallback.
- The preferred automatic method is a Client ID Metadata Document (CIMD): a public HTTPS file that describes our app.
- Sampling, roots, and protocol logging are deprecated. Do not build on them.
- A server may reply "input required". Our gateway must ask the user or stop safely.

Official Python SDK seen: `mcp` 2.3.0. Its `Client` says it supports both old and new servers; test this with each provider. SDK v2 renamed its `FastMCP` class to `MCPServer`. The separate `fastmcp` package is 4.2.6 (Q9).

## Sign-in choice order

1. App details registered by the owner
2. CIMD, if supported
3. DCR, if supported
4. Ask an admin for app details

CIMD needs a public HTTPS address, so it does not work with a local-only setup. For local DCR, send `application_type: "native"`.

## Provider facts

We read public sign-in details. **No real sign-in was tested.**

| Provider | Address checked | CIMD advertised | DCR advertised | Likely work |
|---|---|---|---|---|
| GitHub | `https://api.githubcopilot.com/mcp/` | No | No | Create an app |
| Atlassian | `https://mcp.atlassian.com/v1/mcp` | No | Yes | Sign in |
| Notion | `https://mcp.notion.com/mcp` | Yes | Yes | Sign in |
| Slack | `https://mcp.slack.com/mcp` | No | No | Create an app |
| Datadog | `https://mcp.datadoghq.com/api/unstable/mcp-server/mcp` | No | Yes | Sign in; address says "unstable" and region may matter |
| Grafana | Self-hosted `mcp-grafana` | Not standard MCP sign-in | Not standard MCP sign-in | Q10 |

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

## Proposed data

| Record | Purpose |
|---|---|
| `McpServer` | Organization, name, address, status |
| `McpOAuthClient` | App details, tied to the exact sign-in issuer |
| `McpConnection` | One person's encrypted sign-in to one server |
| `McpTool` | Tool details, fingerprint, allowed flag, risk |
| `OAuthState` | Short-lived, one-use sign-in attempt |
| `ToolCall` | Audit record without secrets |

## Sign-in rules

- Use PKCE (`S256`) and a one-use `state` tied to the user's session.
- Send `resource`, so the token is for that server.
- If the reply includes `iss`, check that it matches.
- Tie saved app details to their issuer. Never use them with another issuer.
- Encrypt tokens and refresh them under a lock.
- Never send an AgentOPSYN token to an MCP server.
- On disconnect, delete the token and revoke it when supported.

## Custom server rules (if Q4 = A)

- HTTPS only, with normal certificate checks
- Block private, local, link-local, and cloud-metadata addresses
- Check every DNS result and redirect; connect only to the checked address
- Limit redirects, time, and result size
- Do not allow users to enter commands (`stdio`)
- New or changed tools stay off until an admin reviews them

## Sources

- [MCP changes](https://modelcontextprotocol.io/specification/2026-07-28/changelog)
- [App registration](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization/client-registration)
- [Sign-in security](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization/security-considerations)
- [Python SDK changes](https://py.sdk.modelcontextprotocol.io/whats-new/)
- [Grafana MCP](https://github.com/grafana/mcp-grafana)
