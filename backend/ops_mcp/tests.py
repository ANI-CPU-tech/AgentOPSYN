import asyncio
import os
from unittest import mock

from django.test import SimpleTestCase, override_settings

from ops_mcp import actions, server


class AllowlistTests(SimpleTestCase):
    def test_deployment_must_be_allowed(self):
        with mock.patch.dict(
            os.environ,
            {
                "OPS_ALLOWED_NAMESPACES": "prod",
                "OPS_ALLOWED_DEPLOYMENTS": "prod/api",
            },
            clear=False,
        ):
            with self.assertRaises(actions.OpsError):
                actions.get_deployment_status("web", "prod")
            with self.assertRaises(actions.OpsError):
                actions.get_deployment_status("api", "dev")

    def test_jira_project_and_slack_channel_are_checked(self):
        with mock.patch.dict(
            os.environ,
            {"JIRA_ALLOWED_PROJECTS": "OPS", "SLACK_ALLOWED_CHANNELS": "#ops"},
            clear=False,
        ):
            with self.assertRaises(actions.OpsError):
                actions.create_jira_issue("OTHER", "Do the thing")
            with self.assertRaises(actions.OpsError):
                actions.send_slack_message("#random", "hello")


class KubernetesTests(SimpleTestCase):
    def deployment(self):
        return {
            "metadata": {
                "name": "api",
                "namespace": "prod",
                "annotations": {"deployment.kubernetes.io/revision": "4"},
            },
            "spec": {
                "replicas": 3,
                "selector": {"matchLabels": {"app": "api"}},
                "template": {
                    "spec": {"containers": [{"image": "api:4"}]}
                },
            },
            "status": {
                "availableReplicas": 3,
                "readyReplicas": 3,
                "updatedReplicas": 3,
                "conditions": [
                    {"type": "Available", "status": "True"},
                    {"type": "Progressing", "status": "True"},
                ],
            },
        }

    def test_status_is_plain_and_has_no_token(self):
        with mock.patch.dict(
            os.environ,
            {
                "OPS_ALLOWED_NAMESPACES": "prod",
                "OPS_ALLOWED_DEPLOYMENTS": "prod/api",
            },
            clear=False,
        ), mock.patch.object(
            actions, "_k8s_request", return_value=self.deployment()
        ) as request:
            result = actions.get_deployment_status("api", "prod")
        self.assertEqual(result["replicas"], 3)
        self.assertTrue(result["ready"])
        self.assertEqual(result["revision"], 4)
        self.assertNotIn("token", str(result).lower())
        request.assert_called_once_with(
            "GET", "/apis/apps/v1/namespaces/prod/deployments/api"
        )

    def test_rollout_is_done_only_when_every_pod_is_new(self):
        done = self.deployment()
        done["metadata"]["generation"] = 5
        done["status"].update(observedGeneration=5, replicas=3)
        self.assertTrue(actions._status_from(done)["rolled_out"])
        for change in (
            {"observedGeneration": 4},  # The controller has not seen the change.
            {"updatedReplicas": 1},  # Old pods still run.
            {"replicas": 4},  # An old pod is still stopping.
            {"availableReplicas": 2},
        ):
            state = self.deployment()
            state["metadata"]["generation"] = 5
            state["status"].update({"observedGeneration": 5, "replicas": 3, **change})
            self.assertFalse(actions._status_from(state)["rolled_out"], change)
        stuck = self.deployment()
        stuck["status"]["conditions"][1]["reason"] = "ProgressDeadlineExceeded"
        self.assertTrue(actions._status_from(stuck)["rollout_failed"])

    def test_restart_uses_a_merge_patch(self):
        with mock.patch.dict(
            os.environ,
            {
                "OPS_ALLOWED_NAMESPACES": "prod",
                "OPS_ALLOWED_DEPLOYMENTS": "prod/api",
            },
            clear=False,
        ), mock.patch.object(
            actions, "_k8s_request", side_effect=[{}, self.deployment()]
        ) as request:
            result = actions.restart_deployment("api", "prod")
        self.assertTrue(result["restarted"])
        self.assertEqual(request.call_args_list[0].args[0], "PATCH")
        self.assertIn("restartedAt", str(request.call_args_list[0].args[2]))

    def test_scale_checks_the_number_and_the_result(self):
        with mock.patch.dict(
            os.environ,
            {
                "OPS_ALLOWED_NAMESPACES": "prod",
                "OPS_ALLOWED_DEPLOYMENTS": "prod/api",
            },
            clear=False,
        ), mock.patch.object(
            actions, "_k8s_request", side_effect=[{}, self.deployment()]
        ):
            with self.assertRaises(actions.OpsError):
                actions.scale_deployment("api", 101, "prod")
            self.assertTrue(actions.scale_deployment("api", 3, "prod")["scaled"])

    def test_rollback_uses_an_earlier_revision_template(self):
        current = self.deployment()
        old = {
            "metadata": {
                "name": "api-old",
                "annotations": {"deployment.kubernetes.io/revision": "3"},
            },
            "spec": {
                "template": {
                    "metadata": {"labels": {"app": "api"}},
                    "spec": {"containers": [{"image": "api:3"}]},
                }
            },
        }
        calls = []

        def fake(method, path, body=None):
            calls.append((method, path, body))
            if method == "GET" and "replicasets" in path:
                return {"items": [old]}
            if method == "PATCH":
                return {}
            return current

        with mock.patch.dict(
            os.environ,
            {
                "OPS_ALLOWED_NAMESPACES": "prod",
                "OPS_ALLOWED_DEPLOYMENTS": "prod/api",
            },
            clear=False,
        ), mock.patch.object(actions, "_k8s_request", side_effect=fake):
            result = actions.rollback_deployment("api", None, "prod")
        self.assertTrue(result["rolled_back"])
        patch = [c for c in calls if c[0] == "PATCH"][0]
        self.assertEqual(
            patch[2]["spec"]["template"]["spec"]["containers"][0]["image"], "api:3"
        )
        # 2.8: the earlier revisions can be read first, so a rollback can name one.
        with mock.patch.dict(
            os.environ,
            {"OPS_ALLOWED_NAMESPACES": "prod", "OPS_ALLOWED_DEPLOYMENTS": "prod/api"},
            clear=False,
        ), mock.patch.object(actions, "_k8s_request", side_effect=fake):
            listed = actions.list_deployment_revisions("api", "prod")
        self.assertEqual(
            listed, {"current_revision": 4, "earlier": [{"revision": 3, "images": ["api:3"]}]}
        )


class ServerTests(SimpleTestCase):
    def test_tools_have_reviewable_risk_hints(self):
        tools = {t.name: t for t in asyncio.run(server.server.list_tools())}
        self.assertEqual(
            set(tools),
            {
                "get_deployment_status",
                "list_deployment_revisions",
                "restart_deployment",
                "scale_deployment",
                "rollback_deployment",
                "create_jira_issue",
                "send_slack_message",
            },
        )
        self.assertTrue(tools["get_deployment_status"].annotations.read_only_hint)
        self.assertTrue(tools["list_deployment_revisions"].annotations.read_only_hint)
        self.assertTrue(tools["restart_deployment"].annotations.destructive_hint)

    def test_refused_action_is_safe(self):
        from mcp.server.mcpserver.exceptions import ToolError

        with mock.patch.dict(
            os.environ,
            {"OPS_ALLOWED_NAMESPACES": "prod", "OPS_ALLOWED_DEPLOYMENTS": ""},
            clear=False,
        ):
            with self.assertRaises(ToolError) as raised:
                asyncio.run(
                    server.server.call_tool(
                        "get_deployment_status",
                        {"service": "api", "namespace": "prod"},
                    )
                )
        self.assertIn("not allowed", str(raised.exception))
        self.assertNotIn("token", str(raised.exception).lower())
