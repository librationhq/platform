"""Fictional data for the protected shadow workflow's hosted admission."""

import json
import os
from pathlib import Path
import re
import tempfile
import textwrap
import unittest
from unittest import mock


Callee = Path(__file__).resolve().parents[2] / ".github/workflows/runner-guest-jobs.yml"
Base, Head, Merge, Before = "a" * 40, "b" * 40, "c" * 40, "d" * 40
Blob, Changed = "e" * 40, "f" * 40
Config = "2" * 64
Repo = {"id": 1315624832, "full_name": "librationhq/platform", "private": True}


class Admission(unittest.TestCase):
    def setUp(self):
        contents = Callee.read_text()
        embedded = re.search(r"python3 -I - <<'PY'\n(.*?)\n          PY", contents, flags=re.S)
        self.assertIsNotNone(embedded)
        self.admission = {}
        exec(compile(textwrap.dedent(embedded[1]), str(Callee), "exec"), self.admission)
        self.env = {
            "GITHUB_SHA": Merge, "GITHUB_REF": "refs/pull/42/merge",
            "GITHUB_WORKFLOW_REF": "librationhq/platform/.github/workflows/runner-shadow.yml@refs/pull/42/merge",
            "CALLER_WORKFLOW_REF": "librationhq/platform/.github/workflows/runner-shadow.yml@refs/pull/42/merge",
            "GITHUB_WORKFLOW_SHA": Merge, "GITHUB_EVENT_NAME": "pull_request",
            "GITHUB_REPOSITORY": Repo["full_name"], "GITHUB_REPOSITORY_ID": str(Repo["id"]),
            "GITHUB_BASE_REF": "main", "GITHUB_REF_PROTECTED": "false",
            "BRIDGE_SHA256": "1" * 64, "EXPECTED_INSTALLATION_CONFIG_SHA256": Config,
        }
        self.pr = {
            "number": 42, "base": {"ref": "main", "sha": Base, "repo": Repo.copy()},
            "head": {"sha": Head, "repo": Repo.copy()}, "merge_commit_sha": Merge,
        }
        self.event = {"repository": Repo.copy(), "number": 42, "action": "opened", "pull_request": self.pr}
        self.blobs = {Base: Blob, Merge: Blob}
        self.parents = [Base, Head]
        self.requests = []

    def api(self, kind, sha):
        self.requests.append((kind, sha))
        if kind == "commits":
            return {"sha": sha, "tree": {"sha": {"a": "1", "c": "2"}[sha[0]] * 40},
                    "parents": [{"sha": parent} for parent in self.parents] if sha == Merge else []}
        if sha in ("1" * 40, "2" * 40):
            return {"sha": sha, "truncated": False, "tree": [
                {"path": ".github", "type": "tree", "mode": "040000", "sha": {"1": "3", "2": "4"}[sha[0]] * 40},
            ]}
        if sha in ("3" * 40, "4" * 40):
            return {"sha": sha, "truncated": False, "tree": [
                {"path": "workflows", "type": "tree", "mode": "040000", "sha": {"3": "5", "4": "6"}[sha[0]] * 40}
            ]}
        return {"sha": sha, "truncated": False, "tree": [
            {"path": "runner-shadow.yml", "type": "blob", "mode": "100644",
             "sha": self.blobs[{"5": Base, "6": Merge}[sha[0]]]}
        ]}

    def check(self):
        return self.admission["admit"](self.env, self.event, self.api)

    def test_same_repository_prospective_merge_matches_protected_caller(self):
        self.assertEqual(self.check(), (Merge, Config))
        self.assertEqual(len(self.requests), 8)

    def test_main_push_uses_its_exact_sha(self):
        self.env.update(
            GITHUB_REF="refs/heads/main", GITHUB_REF_PROTECTED="true", GITHUB_EVENT_NAME="push",
            GITHUB_WORKFLOW_REF="librationhq/platform/.github/workflows/runner-shadow.yml@refs/heads/main",
            CALLER_WORKFLOW_REF="librationhq/platform/.github/workflows/runner-shadow.yml@refs/heads/main",
        )
        self.event = {"repository": Repo.copy(), "ref": "refs/heads/main", "after": Merge,
                      "before": Before, "deleted": False, "forced": False}
        self.assertEqual(self.check(), (Merge, Config))
        self.env["GITHUB_REF_PROTECTED"] = "false"
        with self.assertRaisesRegex(ValueError, "main push"):
            self.check()

    def test_fork_or_other_workflow_or_event_cannot_request_the_runner(self):
        self.pr["head"]["repo"]["id"] += 1
        with self.assertRaisesRegex(ValueError, "same-repository"):
            self.check()
        self.pr["head"]["repo"] = Repo.copy()
        self.env["CALLER_WORKFLOW_REF"] = self.env["GITHUB_WORKFLOW_REF"].replace("runner-shadow", "other")
        self.env["GITHUB_WORKFLOW_REF"] = self.env["CALLER_WORKFLOW_REF"]
        with self.assertRaisesRegex(ValueError, "caller workflow"):
            self.check()
        for event_name in ("workflow_dispatch", "merge_group"):
            with self.subTest(event_name=event_name):
                self.env["GITHUB_EVENT_NAME"] = event_name
                with self.assertRaisesRegex(ValueError, "event"):
                    self.check()

    def test_changed_caller_wrong_parents_and_other_checkout_fail(self):
        self.blobs[Merge] = Changed
        with self.assertRaisesRegex(ValueError, "caller bytes"):
            self.check()
        self.blobs[Merge] = Blob
        self.parents.reverse()
        with self.assertRaisesRegex(ValueError, "parents"):
            self.check()
        self.env["GITHUB_WORKFLOW_SHA"] = Head
        with self.assertRaisesRegex(ValueError, "workflow SHA"):
            self.check()

    def test_entry_publishes_sha_only_after_admission(self):
        with tempfile.TemporaryDirectory() as temporary:
            event, output = (Path(temporary) / name for name in ("event.json", "output"))
            event.write_text(json.dumps(self.event))
            self.env.update(GITHUB_EVENT_PATH=str(event), GITHUB_OUTPUT=str(output))
            self.admission["git_metadata"] = self.api
            with mock.patch.dict(os.environ, self.env, clear=True):
                self.admission["main"]()
                self.assertEqual(output.read_text(), f"sha={Merge}\ninstallation_config_sha256={Config}\n")
                output.unlink()
                self.blobs[Merge] = Changed
                with self.assertRaisesRegex(SystemExit, "caller bytes"):
                    self.admission["main"]()
            self.assertFalse(output.exists())

    def test_missing_or_non_literal_shape_cannot_select_configuration(self):
        key = "EXPECTED_INSTALLATION_CONFIG_SHA256"
        del self.env[key]
        with self.assertRaisesRegex(ValueError, "configuration SHA-256"):
            self.check()
        for value in ("", "NOT_MATERIALIZED", "0" * 64, "A" * 64, "example.edu/config"):
            with self.subTest(value=value):
                self.env[key] = value
                with self.assertRaisesRegex(ValueError, "configuration SHA-256"):
                    self.check()
        self.assertEqual(self.requests, [])

    def test_unmaterialized_host_pin_refuses_admission_without_api_access(self):
        self.env["BRIDGE_SHA256"] = "NOT_MATERIALIZED"
        with self.assertRaisesRegex(ValueError, "bridge pin"):
            self.check()
        self.assertEqual(self.requests, [])


if __name__ == "__main__":
    unittest.main()
