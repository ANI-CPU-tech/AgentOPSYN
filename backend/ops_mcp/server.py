"""RunWISE's own MCP server for a small, reviewed set of operations.

Run it with `python -m ops_mcp.server`. The gateway is still the only door the
AI uses; this server is another MCP server from the gateway's point of view.
"""

import asyncio
import logging
import os

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

from . import actions

logger = logging.getLogger(__name__)

server = MCPServer(
    name="RunWISE Operations",
    title="RunWISE Operations",
    description="Approved restarts, scaling, rollbacks, Jira issues, and Slack messages.",
    version="1.0",
    instructions=(
        "Every change needs a person's approval in RunWISE. Use the read-only "
        "status tool to check the result."
    ),
)

READ_ONLY = {"readOnlyHint": True, "openWorldHint": False}
CHANGE = {"destructiveHint": True, "openWorldHint": False}
OUTSIDE = {"destructiveHint": False, "openWorldHint": True}


def _safe(work, *args, **kwargs):
    try:
        return work(*args, **kwargs)
    except actions.OpsError as exc:
        # A deliberate failure: the call returns isError with this safe message.
        raise ToolError(str(exc)) from None
    except Exception:
        logger.exception("Operations tool failed")
        raise ToolError("The operation failed unexpectedly.") from None


@server.tool(
    description=(
        "Read a Kubernetes deployment's status: replicas, readiness, revision and "
        "images. This changes nothing."
    ),
    annotations=READ_ONLY,
)
def get_deployment_status(service: str, namespace: str = "default") -> dict:
    return _safe(actions.get_deployment_status, service, namespace)


@server.tool(
    description=(
        "List a Kubernetes deployment's current revision and the earlier "
        "revisions (with their images) that a rollback can go back to. "
        "Changes nothing."
    ),
    annotations=READ_ONLY,
)
def list_deployment_revisions(service: str, namespace: str = "default") -> dict:
    return _safe(actions.list_deployment_revisions, service, namespace)


@server.tool(
    description=(
        "Restart a Kubernetes deployment with a rolling update. Causes brief "
        "downtime while pods are replaced."
    ),
    annotations=CHANGE,
)
def restart_deployment(service: str, namespace: str = "default") -> dict:
    return _safe(actions.restart_deployment, service, namespace)


@server.tool(
    description="Change how many replicas a Kubernetes deployment runs.",
    annotations=CHANGE,
)
def scale_deployment(
    service: str, replicas: int, namespace: str = "default"
) -> dict:
    return _safe(actions.scale_deployment, service, replicas, namespace)


@server.tool(
    description=(
        "Roll a Kubernetes deployment back to an earlier revision. Without a "
        "revision, the previous one is used."
    ),
    annotations=CHANGE,
)
def rollback_deployment(
    service: str, revision: int | None = None, namespace: str = "default"
) -> dict:
    return _safe(actions.rollback_deployment, service, revision, namespace)


@server.tool(
    description="Create a Jira issue in an allowed project.",
    annotations=OUTSIDE,
)
def create_jira_issue(
    project: str,
    summary: str,
    description: str = "",
    issue_type: str = "Task",
) -> dict:
    return _safe(
        actions.create_jira_issue, project, summary, description, issue_type
    )


@server.tool(
    description="Send a plain message to an allowed Slack channel.",
    annotations=OUTSIDE,
)
def send_slack_message(channel: str, text: str) -> dict:
    return _safe(actions.send_slack_message, channel, text)


def main():
    logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"))
    host = os.getenv("OPS_MCP_HOST", "0.0.0.0")
    port = int(os.getenv("OPS_MCP_PORT", "8000"))
    asyncio.run(
        server.run_streamable_http_async(
            host=host,
            port=port,
            streamable_http_path="/mcp",
            stateless_http=True,
            json_response=True,
        )
    )


if __name__ == "__main__":
    main()
