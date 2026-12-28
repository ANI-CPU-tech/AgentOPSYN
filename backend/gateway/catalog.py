"""
Ready-made connectors shown on the website.

Each address was probed on 2026-12-02: it answered as an MCP server, and its
published sign-in details support secure sign-in (PKCE S256). No real sign-in
was done. `needs_app` means the provider advertises no automatic registration
that works here, so an admin must create an app there first.
`scopes` narrows what we ask for; empty means use what the server suggests.
"""

from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class Connector:
    key: str
    name: str
    category: str
    description: str
    url: str
    needs_app: bool = False
    setup_url: str = ""
    scopes: str = ""
    note: str = ""


_CODE = "Code"
_PLAN = "Planning"
_TALK = "Docs and chat"
_WATCH = "Monitoring"
_CLOUD = "Cloud and data"
_LEARN = "Reference"

CONNECTORS = [
    Connector("github", "GitHub", _CODE, "Pull requests, commits, issues, and code", "https://api.githubcopilot.com/mcp/", True, "https://github.com/settings/developers", "repo read:org read:user", "Asks for repository access, because GitHub has no read-only choice for private code."),
    Connector("gitlab", "GitLab", _CODE, "Merge requests, issues, and pipelines", "https://gitlab.com/api/v4/mcp"),
    Connector("buildkite", "Buildkite", _CODE, "Build pipelines and logs", "https://mcp.buildkite.com/mcp"),
    Connector("launchdarkly", "LaunchDarkly", _CODE, "Feature flags", "https://mcp.launchdarkly.com/mcp/fm"),
    Connector("atlassian", "Atlassian", _PLAN, "Jira tickets and Confluence pages", "https://mcp.atlassian.com/v1/mcp"),
    Connector("linear", "Linear", _PLAN, "Issues and projects", "https://mcp.linear.app/mcp"),
    Connector("asana", "Asana", _PLAN, "Tasks and projects", "https://mcp.asana.com/v2/mcp", True, "https://app.asana.com/0/my-apps"),
    Connector("clickup", "ClickUp", _PLAN, "Tasks and docs", "https://mcp.clickup.com/mcp"),
    Connector("monday", "monday.com", _PLAN, "Boards and tasks", "https://mcp.monday.com/mcp"),
    Connector("notion", "Notion", _TALK, "Runbooks and docs", "https://mcp.notion.com/mcp"),
    Connector("slack", "Slack", _TALK, "Messages and threads", "https://mcp.slack.com/mcp", True, "https://api.slack.com/apps", "channels:history channels:read chat:write search:read.public search:read.users users:read", "Slack may require a public HTTPS address for sign-in."),
    Connector("miro", "Miro", _TALK, "Whiteboards and diagrams", "https://mcp.miro.com/"),
    Connector("figma", "Figma", _TALK, "Designs and components", "https://mcp.figma.com/mcp"),
    Connector("airtable", "Airtable", _TALK, "Tables and records", "https://mcp.airtable.com/mcp"),
    Connector("datadog", "Datadog", _WATCH, "Logs, metrics, and monitors (US1 region)", "https://mcp.datadoghq.com/v1/mcp"),
    Connector("sentry", "Sentry", _WATCH, "Errors and crash reports", "https://mcp.sentry.dev/mcp"),
    Connector("pagerduty", "PagerDuty", _WATCH, "Incidents and on-call", "https://mcp.pagerduty.com/mcp", True, "https://developer.pagerduty.com/", "", "Works without an app once RunWISE has a public HTTPS address."),
    Connector("newrelic", "New Relic", _WATCH, "Performance and alerts", "https://mcp.newrelic.com/mcp/"),
    Connector("honeycomb", "Honeycomb", _WATCH, "Traces and queries", "https://mcp.honeycomb.io/mcp"),
    Connector("incidentio", "incident.io", _WATCH, "Incidents and follow-ups", "https://mcp.incident.io/mcp"),
    Connector("posthog", "PostHog", _WATCH, "Product analytics", "https://mcp.posthog.com/mcp"),
    Connector("cloudflare", "Cloudflare", _CLOUD, "Workers, DNS, and settings", "https://mcp.cloudflare.com/mcp"),
    Connector("vercel", "Vercel", _CLOUD, "Deployments and logs", "https://mcp.vercel.com/"),
    Connector("netlify", "Netlify", _CLOUD, "Sites and deployments", "https://netlify-mcp.netlify.app/mcp"),
    Connector("railway", "Railway", _CLOUD, "Services and deployments", "https://mcp.railway.com"),
    Connector("supabase", "Supabase", _CLOUD, "Projects and databases", "https://mcp.supabase.com/mcp"),
    Connector("neon", "Neon", _CLOUD, "Postgres databases", "https://mcp.neon.tech/mcp"),
    Connector("context7", "Context7", _LEARN, "Current library documentation", "https://mcp.context7.com/mcp"),
    Connector("deepwiki", "DeepWiki", _LEARN, "Docs for public GitHub projects", "https://mcp.deepwiki.com/mcp"),
    Connector("microsoft-learn", "Microsoft Learn", _LEARN, "Microsoft documentation", "https://learn.microsoft.com/api/mcp"),
    Connector("aws-knowledge", "AWS Knowledge", _LEARN, "AWS documentation", "https://knowledge-mcp.global.api.aws"),
]

BY_KEY = {c.key: c for c in CONNECTORS}


def as_list():
    return [asdict(c) for c in CONNECTORS]
