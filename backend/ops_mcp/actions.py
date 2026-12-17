"""The operations our own MCP server is allowed to perform.

Nothing here is reachable by the AI directly: the gateway asks a person to
approve the exact tool and inputs first. This module still checks its own
allowlists, so a mistake in the gateway cannot widen what the server does.
"""

import os
from datetime import datetime, timezone

import requests

TIMEOUT = 15


class OpsError(Exception):
    """Safe to show to the user. Never include a token or a raw reply."""


def _env(name: str, default: str = "") -> str:
    return os.getenv(name, default).strip()


def _set(name: str) -> set[str]:
    return {v.strip() for v in _env(name).split(",") if v.strip()}


def _require(name: str) -> str:
    value = _env(name)
    if not value:
        raise OpsError(f"{name} is not configured on the operations server.")
    return value


def _target(service: str, namespace: str) -> tuple[str, str]:
    if not service or not namespace:
        raise OpsError("A service and namespace are required.")
    if namespace not in _set("OPS_ALLOWED_NAMESPACES"):
        raise OpsError("This namespace is not allowed.")
    allowed = _set("OPS_ALLOWED_DEPLOYMENTS")
    if f"{namespace}/{service}" not in allowed:
        raise OpsError("This service is not allowed.")
    return service, namespace


def _k8s_request(method: str, path: str, body=None) -> dict:
    api = _env("KUBERNETES_API", "https://kubernetes.default.svc").rstrip("/")
    token_file = _env(
        "KUBERNETES_TOKEN_FILE",
        "/var/run/secrets/kubernetes.io/serviceaccount/token",
    )
    ca_file = _env(
        "KUBERNETES_CA_FILE",
        "/var/run/secrets/kubernetes.io/serviceaccount/ca.crt",
    )
    try:
        with open(token_file) as handle:
            token = handle.read().strip()
    except OSError:
        raise OpsError("The Kubernetes token is not available.") from None
    verify = ca_file if os.path.exists(ca_file) else True
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/json",
        "Content-Type": (
            "application/merge-patch+json" if method == "PATCH" else "application/json"
        ),
    }
    try:
        response = requests.request(
            method,
            f"{api}{path}",
            json=body,
            headers=headers,
            timeout=TIMEOUT,
            verify=verify,
        )
    except requests.RequestException as exc:
        raise OpsError(f"Kubernetes could not be reached ({type(exc).__name__}).")
    if response.status_code >= 400:
        raise OpsError(
            f"Kubernetes refused the request (HTTP {response.status_code})."
        )
    try:
        return response.json()
    except ValueError:
        raise OpsError("Kubernetes returned an unexpected reply.") from None


def _deployment(service: str, namespace: str) -> dict:
    return _k8s_request(
        "GET", f"/apis/apps/v1/namespaces/{namespace}/deployments/{service}"
    )


def _status_from(deployment: dict) -> dict:
    spec = deployment.get("spec") or {}
    status = deployment.get("status") or {}
    containers = (
        ((spec.get("template") or {}).get("spec") or {}).get("containers") or []
    )
    return {
        "name": (deployment.get("metadata") or {}).get("name", ""),
        "namespace": (deployment.get("metadata") or {}).get("namespace", ""),
        "replicas": spec.get("replicas", 0),
        "available_replicas": status.get("availableReplicas", 0),
        "ready_replicas": status.get("readyReplicas", 0),
        "updated_replicas": status.get("updatedReplicas", 0),
        "ready": (
            status.get("availableReplicas", 0) == spec.get("replicas", 0)
            and status.get("conditions") is not None
            and all(
                c.get("status") == "True"
                for c in status.get("conditions", [])
                if c.get("type") in ("Available", "Progressing")
            )
        ),
        "revision": int(
            (deployment.get("metadata") or {})
            .get("annotations", {})
            .get("deployment.kubernetes.io/revision", "0")
        ),
        "images": [c.get("image", "") for c in containers],
        # The same test as `kubectl rollout status`: the controller has seen the
        # latest change, and every pod is new and available.
        "rolled_out": _rolled_out(deployment),
        "rollout_failed": any(
            c.get("type") == "Progressing"
            and c.get("reason") == "ProgressDeadlineExceeded"
            for c in status.get("conditions") or []
        ),
    }


def _rolled_out(deployment: dict) -> bool:
    metadata = deployment.get("metadata") or {}
    spec = deployment.get("spec") or {}
    status = deployment.get("status") or {}
    wanted = spec.get("replicas", 1)
    # Kubernetes leaves out fields whose value is 0.
    return (
        status.get("observedGeneration", 0) >= metadata.get("generation", 0)
        and status.get("updatedReplicas", 0) == wanted
        and status.get("replicas", 0) == wanted
        and status.get("availableReplicas", 0) == wanted
    )


def get_deployment_status(service: str, namespace: str = "default") -> dict:
    """Read a Kubernetes deployment's current state. Changes nothing."""
    service, namespace = _target(service, namespace)
    return _status_from(_deployment(service, namespace))


def restart_deployment(service: str, namespace: str = "default") -> dict:
    """Restart a deployment with a rolling update."""
    service, namespace = _target(service, namespace)
    stamp = datetime.now(timezone.utc).isoformat()
    body = {
        "spec": {
            "template": {
                "metadata": {
                    "annotations": {"kubectl.kubernetes.io/restartedAt": stamp}
                }
            }
        }
    }
    _k8s_request(
        "PATCH",
        f"/apis/apps/v1/namespaces/{namespace}/deployments/{service}",
        body,
    )
    return {"restarted": True, **get_deployment_status(service, namespace)}


def scale_deployment(
    service: str, replicas: int, namespace: str = "default"
) -> dict:
    """Set a deployment's replica count."""
    service, namespace = _target(service, namespace)
    if not isinstance(replicas, int) or not 0 <= replicas <= 100:
        raise OpsError("Replicas must be a whole number from 0 to 100.")
    _k8s_request(
        "PATCH",
        f"/apis/apps/v1/namespaces/{namespace}/deployments/{service}/scale",
        {"spec": {"replicas": replicas}},
    )
    return {"scaled": True, **get_deployment_status(service, namespace)}


def _replica_sets(service: str, namespace: str, deployment: dict) -> list[dict]:
    labels = ((deployment.get("spec") or {}).get("selector") or {}).get(
        "matchLabels"
    ) or {}
    if not labels:
        return []
    selector = ",".join(f"{key}={value}" for key, value in sorted(labels.items()))
    data = _k8s_request(
        "GET",
        f"/apis/apps/v1/namespaces/{namespace}/replicasets"
        f"?labelSelector={requests.utils.quote(selector)}",
    )
    return data.get("items") or []


def _earlier_templates(service: str, namespace: str, deployment: dict, current: int):
    """(revision, template) for each earlier ReplicaSet, newest first."""
    sets = []
    for item in _replica_sets(service, namespace, deployment):
        annotations = (item.get("metadata") or {}).get("annotations") or {}
        try:
            number = int(annotations.get("deployment.kubernetes.io/revision", "0"))
        except ValueError:
            continue
        template = (item.get("spec") or {}).get("template")
        if number and template and number != current:
            sets.append((number, template))
    return sorted(sets, key=lambda pair: pair[0], reverse=True)


def list_deployment_revisions(service: str, namespace: str = "default") -> dict:
    """The current revision and the earlier ones a rollback can go to. Changes nothing."""
    service, namespace = _target(service, namespace)
    deployment = _deployment(service, namespace)
    current = _status_from(deployment)["revision"]
    earlier = _earlier_templates(service, namespace, deployment, current)[:10]
    return {
        "current_revision": current,
        "earlier": [
            {
                "revision": number,
                "images": [
                    c.get("image", "")
                    for c in ((template.get("spec") or {}).get("containers") or [])
                ],
            }
            for number, template in earlier
        ],
    }


def rollback_deployment(
    service: str, revision: int | None = None, namespace: str = "default"
) -> dict:
    """Roll a deployment back to an earlier ReplicaSet template."""
    service, namespace = _target(service, namespace)
    deployment = _deployment(service, namespace)
    current = _status_from(deployment)["revision"]
    sets = _earlier_templates(service, namespace, deployment, current)
    if revision is not None:
        wanted = [(n, t) for n, t in sets if n == revision]
    else:
        wanted = sets[:1]
    if not wanted:
        raise OpsError("That earlier version is not available to roll back to.")
    number, template = wanted[0]
    template = {**template}
    # Keep the pod labels so the deployment's selector still matches.
    template["metadata"] = {
        "labels": ((template.get("metadata") or {}).get("labels") or {})
    }
    _k8s_request(
        "PATCH",
        f"/apis/apps/v1/namespaces/{namespace}/deployments/{service}",
        {"spec": {"template": template}},
    )
    return {
        "rolled_back": True,
        "from_revision": current,
        "to_revision": number,
        **get_deployment_status(service, namespace),
    }


def _jira_auth() -> tuple[str, tuple[str, str]]:
    base = _require("JIRA_BASE_URL").rstrip("/")
    email = _require("JIRA_EMAIL")
    token = _require("JIRA_API_TOKEN")
    return base, (email, token)


def create_jira_issue(
    project: str,
    summary: str,
    description: str = "",
    issue_type: str = "Task",
) -> dict:
    """Create a Jira issue in an allowed project."""
    if project not in _set("JIRA_ALLOWED_PROJECTS"):
        raise OpsError("This Jira project is not allowed.")
    summary = " ".join(summary.split())[:200]
    if not summary:
        raise OpsError("A summary is required.")
    if len(description) > 20_000:
        raise OpsError("The description is too long.")
    base, auth = _jira_auth()
    body = {
        "fields": {
            "project": {"key": project},
            "summary": summary,
            "description": {
                "type": "doc",
                "version": 1,
                "content": [
                    {
                        "type": "paragraph",
                        "content": [{"type": "text", "text": description or summary}],
                    }
                ],
            },
            "issuetype": {"name": issue_type},
        }
    }
    try:
        response = requests.post(
            f"{base}/rest/api/3/issue", json=body, auth=auth, timeout=TIMEOUT
        )
    except requests.RequestException as exc:
        raise OpsError(f"Jira could not be reached ({type(exc).__name__}).")
    if response.status_code >= 400:
        raise OpsError(f"Jira refused the request (HTTP {response.status_code}).")
    try:
        data = response.json()
    except ValueError:
        raise OpsError("Jira returned an unexpected reply.") from None
    key = str(data.get("key") or "")
    return {"key": key, "url": f"{base}/browse/{key}" if key else base}


def _slack_channel(channel: str) -> str:
    channel = channel.strip()
    if channel not in _set("SLACK_ALLOWED_CHANNELS"):
        raise OpsError("This Slack channel is not allowed.")
    return channel


def send_slack_message(channel: str, text: str) -> dict:
    """Send a plain message to an allowed Slack channel."""
    channel = _slack_channel(channel)
    text = text.strip()
    if not text or len(text) > 3_000:
        raise OpsError("The message must be between 1 and 3,000 characters.")
    webhook = _env("SLACK_WEBHOOK_URL")
    token = _env("SLACK_BOT_TOKEN")
    try:
        if token:
            response = requests.post(
                "https://slack.com/api/chat.postMessage",
                json={"channel": channel, "text": text},
                headers={"Authorization": f"Bearer {token}"},
                timeout=TIMEOUT,
            )
            if response.status_code >= 400:
                raise OpsError(
                    f"Slack refused the request (HTTP {response.status_code})."
                )
            try:
                data = response.json()
            except ValueError:
                raise OpsError("Slack returned an unexpected reply.") from None
            if not data.get("ok"):
                raise OpsError("Slack did not accept the message.")
            return {"sent": True, "channel": data.get("channel", channel)}
        if webhook:
            response = requests.post(
                webhook, json={"channel": channel, "text": text}, timeout=TIMEOUT
            )
            if response.status_code >= 400:
                raise OpsError(
                    f"Slack refused the request (HTTP {response.status_code})."
                )
            return {"sent": True, "channel": channel}
    except requests.RequestException as exc:
        raise OpsError(f"Slack could not be reached ({type(exc).__name__}).")
    raise OpsError("Slack is not configured on the operations server.")
