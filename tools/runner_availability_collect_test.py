"""Ordinary off-runner collection from a fictional authenticated transport through the public CLIs."""

from datetime import datetime, timedelta, timezone
from email.utils import format_datetime
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import runner_availability_test as fixture

ENTRY = Path(__file__).with_name("runner_availability_collect.py")
REPO = "librationhq/platform"
GROUP = "orgs/librationhq/actions/runner-groups/11/runners"
RUN = "repos/librationhq/platform/actions/runs/683"
JOBS = RUN + "/attempts/1/jobs"
PAGE = "?per_page=100&page=1"


class Collection(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.folder = Path(work.name)
        self.app = self.folder / "fictional-app"
        self.app.write_text(
            f"#!{sys.executable}\n"
            + """from pathlib import Path
import json, subprocess, sys
root = Path(__file__).parent
assert sys.argv[1:7] == ["api","--method","GET","--include","--header","Cache-Control: no-cache"]
assert len(sys.argv) == 10 and sys.argv[8] == "--jq"
path = sys.argv[7]
with (root/"seen").open("a") as stream: print(path,file=stream)
record=json.loads((root/"responses").read_text())[path]
if record.get("denied"):
    print("fictional transport detail",file=sys.stderr)
    sys.exit(1)
print("HTTP/2.0 " + record.get("status","200 OK"))
print("Date: " + record["date"])
if record.get("duplicate_date"): print("Date: " + record["date"])
if record.get("next"): print('Link: <https://example.edu/next>; rel="next"')
print(flush=True)
subprocess.run(["jq","-c",sys.argv[9]],input=json.dumps(record["body"]).encode(),check=True)
""",
            encoding="utf-8",
        )
        self.app.chmod(0o700)
        policy = json.loads(json.dumps(fixture.POLICY).replace(fixture.REPO["full_name"], REPO))
        (self.folder / "policy.json").write_text(json.dumps(policy))

    def records(self, waited=600):
        now = datetime.now(timezone.utc).replace(microsecond=0)
        sample = fixture.fixture(waited)

        def convert(value):
            if isinstance(value, dict):
                return {k: convert(v) for k, v in value.items()}
            if isinstance(value, list):
                return [convert(v) for v in value]
            if isinstance(value, str):
                if value.startswith("2026-11-24T"):
                    value = now + (datetime.fromisoformat(value) - fixture.BASE) - timedelta(seconds=waited)
                    return value.strftime("%Y-%m-%dT%H:%M:%SZ")
                return value.replace(fixture.REPO["full_name"], REPO)
            return value

        sample = convert(sample)
        sample["latest"]["body"]["ordinary_unused"] = "discard this fictional field"
        sample["latest"]["body"]["repository"]["ordinary_unused"] = "discard"
        sample["jobs"]["body"]["jobs"][0]["steps"] = [{"name": "discard"}]
        sample["inventory"]["body"]["runners"][0]["labels"][0]["id"] = 100
        return {
            path: {"date": format_datetime(now, usegmt=True), "body": sample[k]["body"]}
            for path, k in ((GROUP + PAGE, "inventory"), (JOBS + PAGE, "jobs"), (RUN, "latest"))
        }

    def collect(self, responses, inventory=True):
        (self.folder / "responses").write_text(json.dumps(responses))
        (self.folder / "seen").write_text("")
        args = [
            sys.executable,
            "-I",
            str(ENTRY),
            "--policy",
            str(self.folder / "policy.json"),
            "--gh-app",
            str(self.app),
            "--run-id",
            "683",
            "--attempt",
            "1",
        ]
        if inventory:
            args.extend(["--inventory-app", str(self.app)])
        return subprocess.run(
            args,
            cwd=self.folder,
            env={"PATH": os.defpath, "HOME": str(self.folder)},
            capture_output=True,
            text=True,
            timeout=15,
        )

    def diagnosis(self, got, code, text=""):
        self.assertEqual(got.returncode, 0, got.stderr)
        receipt = json.loads(got.stdout)
        path = self.folder / "sample.json"
        path.write_text(got.stdout)
        args = [
            sys.executable,
            "-I",
            str(fixture.ENTRY),
            "--policy",
            str(self.folder / "policy.json"),
            "--run-id",
            "683",
            "--attempt",
            "1",
            "--evaluated-at",
            receipt["evaluated_at"],
            str(path),
        ]
        verdict = subprocess.run(args, capture_output=True, text=True, timeout=5)
        self.assertEqual(verdict.returncode, code, verdict.stderr)
        self.assertEqual(verdict.stderr, "")
        self.assertIn(text, verdict.stdout)
        if not text:
            self.assertEqual(verdict.stdout, "")
        return receipt

    def test_stalled_at_threshold_uses_only_named_gets_and_fields(self):
        records = self.records()
        receipt = self.diagnosis(self.collect(records), 1, "scoped runner offline")
        self.assertEqual((self.folder / "seen").read_text().splitlines(), [GROUP + PAGE, JOBS + PAGE, RUN])
        self.assertEqual(receipt["inventory"]["endpoint"], "/" + GROUP)
        self.assertNotIn("ordinary_unused", str(receipt))
        self.assertNotIn("steps", receipt["jobs"]["body"]["jobs"][0])
        self.assertEqual(
            receipt["inventory"]["body"]["runners"][0]["labels"][0],
            {"type": "custom", "name": "fictional-guest"},
        )
        self.diagnosis(self.collect(self.records(599)), 0)

    def test_latest_cancellation_supersession_and_job_progress_are_silent(self):
        for action in ("cancel", "retry", "progress"):
            with self.subTest(action=action):
                records = self.records()
                if action == "cancel":
                    records[RUN]["body"].update(status="completed", conclusion="cancelled")
                elif action == "retry":
                    records[RUN]["body"]["run_attempt"] = 2
                else:
                    job = records[JOBS + PAGE]["body"]["jobs"][1]
                    job.update(
                        status="in_progress",
                        runner_id=43,
                        runner_name="fictional-mac",
                        runner_group_id=11,
                        runner_group_name="fictional-group",
                    )
                self.diagnosis(self.collect(records), 0)

    def test_no_inventory_authority_or_ambiguous_inventory_preserves_queue_observation(self):
        for action in ("omit", "denied", "stale", "wrong-runner", "incomplete"):
            with self.subTest(action=action):
                records = self.records()
                inventory = records[GROUP + PAGE]
                if action == "denied":
                    inventory["denied"] = True
                elif action == "stale":
                    inventory["date"] = format_datetime(
                        datetime.now(timezone.utc) - timedelta(minutes=3), usegmt=True
                    )
                elif action == "wrong-runner":
                    inventory["body"]["runners"][0]["id"] = 12
                elif action == "incomplete":
                    inventory["next"] = True
                got = self.collect(records, inventory=action != "omit")
                receipt = self.diagnosis(got, 1, "runner state was unknown")
                self.assertIsNone(receipt["inventory"])
                self.assertNotIn("transport detail", got.stderr)
                if action == "omit":
                    self.assertEqual((self.folder / "seen").read_text().splitlines(), [JOBS + PAGE, RUN])

    def test_queue_requires_fresh_ordered_complete_200_records(self):
        for action in (
            "stale",
            "future",
            "older-latest",
            "status",
            "no-field",
            "duplicate-date",
            "next",
            "missing-latest",
            "wrong-completed-attempt",
        ):
            with self.subTest(action=action):
                records = self.records()
                now = datetime.now(timezone.utc).replace(microsecond=0)
                if action == "stale":
                    records[JOBS + PAGE]["date"] = format_datetime(now - timedelta(seconds=65), usegmt=True)
                elif action == "future":
                    records[RUN]["date"] = format_datetime(now + timedelta(minutes=2), usegmt=True)
                elif action == "older-latest":
                    records[RUN]["date"] = format_datetime(now - timedelta(seconds=2), usegmt=True)
                elif action == "status":
                    records[JOBS + PAGE]["status"] = "304 Not Modified"
                elif action == "no-field":
                    del records[JOBS + PAGE]["body"]["jobs"][1]["runner_id"]
                elif action == "duplicate-date":
                    records[RUN]["duplicate_date"] = True
                elif action == "missing-latest":
                    del records[RUN]["body"]["created_at"]
                    records[RUN]["body"].update(status="completed", conclusion="cancelled")
                elif action == "wrong-completed-attempt":
                    records[JOBS + PAGE]["body"]["jobs"][0]["run_attempt"] = 2
                    records[RUN]["body"].update(status="completed", conclusion="cancelled")
                else:
                    records[JOBS + PAGE]["next"] = True
                got = self.collect(records)
                self.assertNotEqual(got.returncode, 0)
                self.assertEqual(got.stdout, "")
                self.assertIn("could not be collected", got.stderr)


if __name__ == "__main__":
    unittest.main()
