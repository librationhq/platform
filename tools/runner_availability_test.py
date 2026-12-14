"""Public-entry fixtures for the read-only runner diagnostic."""

from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ENTRY = Path(__file__).with_name("runner_availability.py")
BASE = datetime(2026, 11, 24, 12, tzinfo=timezone.utc)
REPO = {"id": 19, "full_name": "example-org/fictional"}
CALLEE_SHA = "a" * 40
HEAD = "b" * 40
POLICY = {
    "repository": REPO,
    "workflow_id": 115,
    "workflow_path": ".github/workflows/runner-shadow.yml",
    "callee_path": f"example-org/fictional/.github/workflows/runner-heavy.yml@{CALLEE_SHA}",
    "runner_group": {"id": 11, "name": "fictional-group"},
    "runner": {"id": 43, "name": "fictional-mac", "label": "fictional-guest"},
}


def utc(seconds):
    return (BASE + timedelta(seconds=seconds)).strftime("%Y-%m-%dT%H:%M:%SZ")


def fixture(observed=600):
    run = {
        "id": 683, "run_attempt": 1, "status": "in_progress", "conclusion": None,
        "repository": REPO, "head_repository": REPO, "head_sha": HEAD,
        "event": "push", "head_branch": "main", "created_at": utc(-5),
        "workflow_id": 115, "path": POLICY["workflow_path"],
        "referenced_workflows": [{"path": POLICY["callee_path"], "sha": CALLEE_SHA}],
    }
    names = ["admission", "fixed"] + [f"suite {number} of 8" for number in range(1, 9)]
    jobs = [{
        "id": 300 + index, "run_id": 683, "run_attempt": 1, "head_sha": HEAD,
        "name": f"shadow / {name}", "status": "queued", "conclusion": None,
        "created_at": utc(0), "started_at": None, "completed_at": None,
        "runner_id": 0, "runner_name": None, "runner_group_id": None,
        "runner_group_name": None, "labels": ["fictional-guest"],
    } for index, name in enumerate(names)]
    jobs[0].update(
        status="completed", conclusion="success", created_at=utc(-4), started_at=utc(-3),
        completed_at=utc(-1), labels=["ubuntu-latest"], runner_id=1000000001,
        runner_name="GitHub Actions 1000000001", runner_group_id=0,
        runner_group_name="GitHub Actions",
    )
    return {
        "latest": {"at": utc(observed), "body": run},
        "jobs": {"at": utc(observed), "body": {"total_count": 10, "jobs": jobs}},
        "inventory": {
            "at": utc(observed),
            "endpoint": "/orgs/example-org/actions/runner-groups/11/runners",
            "body": {"total_count": 1, "runners": [{
                "id": 43, "name": "fictional-mac", "status": "offline", "busy": False,
                "labels": [{"name": "fictional-guest", "type": "custom"}],
            }]},
        },
    }


def jobs(receipt):
    return receipt["jobs"]["body"]["jobs"]


class Diagnostic(unittest.TestCase):
    def check(self, receipt, code, line="", *, evaluated_at=None):
        with TemporaryDirectory() as folder:
            policy = Path(folder, "policy.json")
            evidence = Path(folder, "sample.json")
            policy.write_text(json.dumps(POLICY), encoding="utf-8")
            evidence.write_text(json.dumps(receipt), encoding="utf-8")
            result = subprocess.run([
                sys.executable, "-I", str(ENTRY), "--policy", str(policy),
                "--run-id", "683", "--attempt", "1",
                "--evaluated-at", evaluated_at or receipt["latest"]["at"], str(evidence),
            ], text=True, capture_output=True, check=False)
        self.assertEqual(result.returncode, code, result)
        if line:
            self.assertIn(line, result.stdout)
            self.assertEqual(len(result.stdout.splitlines()), 1)
            self.assertIn("No runner had taken the suite", result.stdout)
        else:
            self.assertEqual(result.stdout, "")
        if code != 2:
            self.assertEqual(result.stderr, "")

    def test_ten_minutes_from_jobs_not_workflow_creation(self):
        self.check(fixture(599), 0)
        self.check(fixture(600), 1, "GitHub reported the scoped runner offline")

    def test_admission_completion_can_be_later_than_job_creation(self):
        receipt = fixture(600)
        jobs(receipt)[0]["completed_at"] = utc(1)
        self.check(receipt, 0)
        receipt = fixture(601)
        jobs(receipt)[0]["completed_at"] = utc(1)
        self.check(receipt, 1, "offline")

    def test_successful_admission_needs_the_github_hosted_runner(self):
        receipt = fixture()
        jobs(receipt)[0].update(runner_id=43, runner_name="fictional-mac", runner_group_id=11,
                                runner_group_name="fictional-group", labels=["fictional-guest"])
        self.check(receipt, 2)
        for field, value in [("runner_id", 0), ("runner_group_id", False), ("runner_group_name", "Default"),
                             ("runner_name", "GitHub Actions 11"), ("labels", ["ubuntu-24.04"])]:
            with self.subTest(field=field):
                receipt = fixture()
                jobs(receipt)[0][field] = value
                self.check(receipt, 2)

    def test_queued_and_skipped_admission_are_silent_without_a_runner(self):
        for status, conclusion, completed in [("queued", None, None), ("completed", "skipped", utc(0))]:
            with self.subTest(status=status):
                receipt = fixture()
                jobs(receipt)[0].update(status=status, conclusion=conclusion, completed_at=completed,
                                        started_at=None, runner_id=0, runner_name=None,
                                        runner_group_id=None, runner_group_name=None)
                self.check(receipt, 0)

    def test_reports_online_busy_and_online_idle_as_observations(self):
        for busy, state in [(True, "busy"), (False, "idle")]:
            with self.subTest(state=state):
                receipt = fixture()
                receipt["inventory"]["body"]["runners"][0].update(status="online", busy=busy)
                self.check(receipt, 1, f"GitHub reported the scoped runner online and {state}")

    def test_unavailable_stale_or_wrong_inventory_means_unknown(self):
        receipt = fixture()
        del receipt["inventory"]
        self.check(receipt, 1, "after at least ten minutes, and the GitHub runner state was unknown.")
        changes = [
            lambda sample: None,
            lambda sample: {**sample, "body": {"total_count": 0, "runners": []}},
            lambda sample: {**sample, "endpoint": "/orgs/example-org/actions/runner-groups/12/runners"},
            lambda sample: {**sample, "at": utc(599)},
            lambda sample: {**sample, "at": utc(601)},
            lambda sample: {**sample, "body": {**sample["body"], "total_count": 2}},
        ]
        for change in changes:
            with self.subTest(change=change):
                receipt = fixture()
                receipt["inventory"] = change(receipt["inventory"])
                self.check(receipt, 1, "runner state was unknown")
        for field, value in [("id", 99), ("name", "other-mac"), ("labels", []),
                             ("status", "unrecognized"), ("busy", "false")]:
            with self.subTest(field=field):
                receipt = fixture()
                receipt["inventory"]["body"]["runners"][0][field] = value
                self.check(receipt, 1, "runner state was unknown")

    def test_remaining_shards_are_silent_once_this_attempt_has_progress(self):
        for index, status, conclusion in [(1, "in_progress", None), (2, "in_progress", None),
                                           (3, "completed", "success"), (4, "completed", "failure")]:
            with self.subTest(index=index, status=status):
                receipt = fixture(900)
                jobs(receipt)[index].update(
                    status=status, conclusion=conclusion, runner_id=43, runner_name="fictional-mac",
                    runner_group_id=11, runner_group_name="fictional-group", started_at=utc(12),
                    completed_at=utc(300) if conclusion else None,
                )
                self.check(receipt, 0)

    def test_canceled_and_superseded_attempts_are_silent(self):
        receipt = fixture()
        receipt["latest"]["body"].update(status="completed", conclusion="cancelled")
        del receipt["latest"]["body"]["referenced_workflows"]
        del receipt["jobs"]  # The final run read can end the observation before any job data is available.
        self.check(receipt, 0)
        receipt = fixture()
        jobs(receipt)[4].update(status="completed", conclusion="cancelled", completed_at=utc(598))
        self.check(receipt, 0)
        receipt = fixture()
        receipt["latest"]["body"]["run_attempt"] = 2
        self.check(receipt, 0)

    def test_refuses_cross_attempt_jobs_duplicate_jobs_and_wrong_scope(self):
        cases = [
            lambda sample: jobs(sample)[2].update(run_attempt=2),
            lambda sample: jobs(sample)[3].update(id=jobs(sample)[4]["id"]),
            lambda sample: jobs(sample)[3].update(name=jobs(sample)[4]["name"]),
            lambda sample: jobs(sample)[3].update(head_sha="c" * 40),
            lambda sample: jobs(sample)[3].update(labels=["ubuntu-latest"]),
            lambda sample: sample["jobs"]["body"].update(total_count=11),
            lambda sample: sample["latest"]["body"].update(workflow_id=116),
            lambda sample: sample["latest"]["body"].update(path=".github/workflows/checks.yml"),
            lambda sample: sample["latest"]["body"].update(repository={"id": 4, "full_name": REPO["full_name"]}),
            lambda sample: sample["latest"]["body"].update(referenced_workflows=[]),
        ]
        for change in cases:
            with self.subTest(change=change):
                receipt = fixture()
                change(receipt)
                self.check(receipt, 2)

    def test_delayed_reads_cannot_reuse_an_earlier_job_or_inventory_sample(self):
        receipt = fixture(599)
        self.check(receipt, 0, evaluated_at=utc(600))
        receipt = fixture()
        self.check(receipt, 2, evaluated_at=utc(661))
        receipt = fixture(800)
        receipt["inventory"]["at"] = utc(601)
        self.check(receipt, 1, "runner state was unknown")
        receipt["jobs"]["at"] = utc(801)
        self.check(receipt, 2)

    def test_assignment_and_queued_started_at_placeholder_are_distinct(self):
        receipt = fixture()
        jobs(receipt)[2].update(started_at=utc(0), runner_id=None, runner_name="")
        self.check(receipt, 1, "offline")
        jobs(receipt)[2].update(runner_id=43, runner_name="fictional-mac",
                                runner_group_id=11, runner_group_name="fictional-group")
        self.check(receipt, 0)
        jobs(receipt)[2]["runner_id"] = 44
        self.check(receipt, 2)

    def test_late_inventory_is_described_as_a_sample_and_allowed_for_a_pr(self):
        receipt = fixture(900)
        receipt["latest"]["body"].update(event="pull_request", head_branch="fictional-trial",
                                         path=POLICY["workflow_path"] + "@fictional-trial")
        self.check(receipt, 1, "after at least ten minutes")
        receipt["latest"]["body"]["head_repository"] = {"id": 7, "full_name": "other/repo"}
        self.check(receipt, 2)


if __name__ == "__main__":
    unittest.main()
