"""Regression tests for CI evidence and manual recovery trust boundaries."""

import copy
import unittest
from pathlib import Path
from unittest.mock import patch

import yaml

import validation as v

REPO = "example/project"
TREE = "a" * 40
SHA = "b" * 40
PREFIX = "wheel-proof"


class ValidationTests(unittest.TestCase):
    def setUp(self):
        self.run = {
            "status": "completed",
            "conclusion": "success",
            "event": "pull_request",
            "head_commit": {"tree_id": TREE},
            "head_repository": {"full_name": REPO},
            "repository": {"full_name": REPO},
            "path": v.WORKFLOW,
            "head_branch": "feature",
            "head_sha": SHA,
        }
        self.artifact = {"name": f"{PREFIX}-{TREE}", "expired": False, "workflow_run": {"id": 42}}
        self.required = v.WHEEL_JOBS | {"Record native wheel validation evidence"}
        self.jobs = [
            {"name": name, "status": "completed", "conclusion": "success"} for name in sorted(self.required)
        ]
        self.wheels = [{"name": name, "expired": False} for name in sorted(v.WHEEL_ARTIFACTS)]

    def api(self, path):
        if path.startswith("actions/artifacts?"):
            return {"artifacts": [self.artifact]}
        if path.endswith("/jobs?filter=latest&per_page=100"):
            return {"jobs": self.jobs}
        if path.endswith("/artifacts?per_page=100"):
            return {"artifacts": self.wheels}
        if path == "actions/runs/42":
            return self.run
        raise AssertionError(f"Unexpected API request: {path}")

    def reuse(self, event="push"):
        return v.find_reuse(
            self.api, repo=REPO, workflow=v.WORKFLOW, prefix=PREFIX,
            expected=self.required, tree=TREE, current_run="99", event=event,
        )

    def recovery(self):
        return v.validate_recovery(self.api, repo=REPO, sha=SHA, run_id="42")

    def setup_recovery(self, event="push"):
        self.run.update(event=event, head_branch="main")
        self.jobs.append({"name": "lint-build", "status": "completed", "conclusion": "success"})
        if event == "workflow_dispatch":
            self.jobs.append({"name": v.RECOVERY_JOB, "status": "completed", "conclusion": "success"})

    def test_reuse_success(self):
        self.assertEqual(self.reuse(), "42")

    def test_reverse_reuse_success(self):
        self.run.update(event="push", head_branch="main")
        self.assertEqual(self.reuse("pull_request"), "42")

    def test_reverse_reuse_rejects_other_branch(self):
        self.run["event"] = "push"
        self.assertEqual(self.reuse("pull_request"), "")

    def test_skips_lookup_for_schedule_and_dispatch(self):
        for event in ("schedule", "workflow_dispatch", "release"):
            with self.subTest(event=event):
                self.assertEqual(self.reuse(event), "")

    def test_rejects_invalid_runs(self):
        for key, value in (
            ("status", "in_progress"), ("conclusion", "failure"),
            ("event", "push"), ("head_commit", {"tree_id": "wrong"}),
            ("head_repository", {"full_name": "fork/project"}),
            ("repository", {"full_name": "other/project"}),
            ("path", ".github/workflows/other.yml"),
        ):
            with self.subTest(key=key):
                original = self.run[key]
                self.run[key] = value
                self.assertEqual(self.reuse(), "")
                self.run[key] = original

    def test_rejects_wrong_or_expired_artifact(self):
        for values in ({"name": "wrong"}, {"expired": True}, {"workflow_run": {"id": 99}},
                       {"workflow_run": {"id": "not-a-number"}}):
            with self.subTest(values=values):
                original = copy.deepcopy(self.artifact)
                self.artifact.update(values)
                self.assertEqual(self.reuse(), "")
                self.artifact = original

    def test_rejects_incomplete_or_failed_matrix(self):
        for state in ("skipped", "failure", "cancelled"):
            with self.subTest(state=state):
                self.jobs[0]["conclusion"] = state
                self.assertEqual(self.reuse(), "")
        self.jobs[0]["conclusion"] = "success"
        self.jobs.pop()
        self.assertEqual(self.reuse(), "")

    def test_recovery_accepts_valid_main_push(self):
        self.setup_recovery()
        self.recovery()

    def test_recovery_accepts_valid_build_only_dispatch(self):
        self.setup_recovery("workflow_dispatch")
        self.recovery()

    def test_recovery_rejects_dispatch_without_build_only_confirmation(self):
        self.setup_recovery("workflow_dispatch")
        self.jobs.pop()
        with self.assertRaises(ValueError):
            self.recovery()

    def test_recovery_rejects_wrong_sha_or_origin(self):
        self.setup_recovery()
        for key, value in (
            ("head_sha", "wrong"), ("head_branch", "feature"), ("event", "pull_request"),
            ("head_repository", {"full_name": "fork/project"}), ("status", "in_progress"),
            ("conclusion", "failure"), ("path", "other.yml"),
        ):
            with self.subTest(key=key):
                original = self.run[key]
                self.run[key] = value
                with self.assertRaises(ValueError):
                    self.recovery()
                self.run[key] = original

    def test_recovery_rejects_skipped_matrix_even_if_artifacts_exist(self):
        self.setup_recovery()
        job = next(job for job in self.jobs if job["name"] in v.WHEEL_JOBS)
        job["conclusion"] = "skipped"
        with self.assertRaises(ValueError):
            self.recovery()

    def test_recovery_rejects_missing_expired_or_duplicate_wheels(self):
        self.setup_recovery()
        original = copy.deepcopy(self.wheels)
        for wheels in ([], original[:-1], original + [original[0]], [{**w, "expired": True} for w in original]):
            with self.subTest(wheels=wheels):
                self.wheels = wheels
                with self.assertRaises(ValueError):
                    self.recovery()

    def test_api_refuses_request_after_total_deadline(self):
        with patch.object(v.time, "monotonic", side_effect=[0, 41]):
            api = v.make_api(REPO)
            with self.assertRaises(TimeoutError):
                api("actions/artifacts")

    def test_api_rejects_non_github_origin(self):
        with (
            patch.dict(v.os.environ, {"GITHUB_API_URL": "http://api.github.com"}),
            patch.object(v.http.client, "HTTPSConnection") as connect,
        ):
            with self.assertRaises(ValueError):
                v.make_api(REPO)("actions/artifacts")
            connect.assert_not_called()

    def test_api_rejects_redirect(self):
        with (
            patch.dict(v.os.environ, {
                "GITHUB_API_URL": "https://api.github.com",
                "GH_TOKEN": "test-token",
            }),
            patch.object(v.http.client, "HTTPSConnection") as connect,
        ):
            connection = connect.return_value
            connection.getresponse.return_value.__enter__.return_value.status = 302
            with self.assertRaises(ValueError):
                v.make_api(REPO)("actions/artifacts")
            connection.request.assert_called_once()
            connection.close.assert_called_once()

    def test_main_fails_closed_on_api_timeout(self):
        import os
        import tempfile
        from pathlib import Path

        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "out"
            env = {
                "GITHUB_REPOSITORY": REPO, "WORKFLOW_PATH": v.WORKFLOW,
                "PROOF_PREFIX": PREFIX, "EXPECTED_JOBS": "[]", "GITHUB_RUN_ID": "99",
                "GITHUB_EVENT_NAME": "push", "GITHUB_OUTPUT": str(output),
            }
            with (
                patch.dict(os.environ, env),
                patch.object(v.sys, "argv", ["validation.py"]),
                patch.object(v.subprocess, "check_output", return_value=TREE),
                patch.object(v, "make_api", return_value=self.api),
                patch.object(v, "find_reuse", side_effect=TimeoutError),
            ):
                v.main()
            self.assertEqual(output.read_text(), f"tree={TREE}\nreuse_run=\n")


class WorkflowConcurrencyTests(unittest.TestCase):
    def test_hosted_macos_jobs_share_serial_queue(self):
        root = Path(__file__).resolve().parents[2]
        unified = yaml.safe_load(
            (root / ".github/workflows/python-app.yml").read_text()
        )
        preview = yaml.safe_load(
            (root / ".github/workflows/cross-platform-preview.yml").read_text()
        )

        shared_group = "darkelf-hosted-macos-arm64"
        configs = (
            unified["jobs"]["native-build"]["concurrency"],
            unified["jobs"]["native-security"]["concurrency"],
            preview["jobs"]["preview"]["concurrency"],
        )

        for config in configs:
            with self.subTest(config=config):
                self.assertIn(shared_group, config["group"])
                self.assertIs(config["cancel-in-progress"], False)
                self.assertEqual(config["queue"], "max")


if __name__ == "__main__":
    unittest.main()
