"""A completed fictional job observed later in the same UTC second."""
import contextlib
import datetime
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from road import weekly


class ObservedFraction(unittest.TestCase):
    def test_on_time_finish_already_observed_in_the_same_second(self):
        self.check_observed("2026-01-07T03:36:59.250Z")

    def test_on_time_finish_observed_in_a_later_second(self):
        self.check_observed("2026-01-07T03:36:58.999Z")

    def check_observed(self, finish):
        clock = datetime.datetime(2026, 1, 7, 3, 36, 59, 750000, tzinfo=datetime.timezone.utc)
        start = "2026-01-07T03:34:00Z"
        created = "2026-01-07T03:32:00Z"
        sha = "c" * 40

        class FixedClock(datetime.datetime):
            @classmethod
            def now(cls, tz=None):
                return clock.astimezone(tz)

        def read(args, _description):
            if args[0] == "graphql":
                query = args[-1]
                if "pullRequests(first:50" in query:
                    result = {"pullRequests": {"nodes": [], "pageInfo": {"hasNextPage": False}}}
                elif "fragment C on Commit" in query:
                    result = {"c0": {"checkSuites": {"totalCount": 1, "nodes": [{
                        "workflowRun": {"url": "https://github.com/example/fixture/actions/runs/7"},
                        "checkRuns": {"totalCount": 1, "nodes": [{
                            "name": weekly.FUNCTIONAL_JOB, "startedAt": start,
                            "completedAt": finish, "conclusion": "SUCCESS"}]},
                    }]}, "status": None}}
                else:
                    self.fail("Unexpected fictional GraphQL request")
                return {"data": {"repository": result}}
            if "/actions/runs?" in args[0]:
                return {"total_count": 1, "workflow_runs": [{
                    "id": 7, "name": "Daily functional checks", "path": weekly.FUNCTIONAL_WORKFLOW,
                    "event": "schedule", "head_branch": "main", "head_sha": sha,
                    "conclusion": "success", "created_at": created,
                    "run_started_at": start, "updated_at": finish,
                }]}
            if "/commits?sha=main" in args[0]:
                return []
            self.fail("Unexpected fictional REST request")

        with tempfile.TemporaryDirectory() as folder:
            saved = Path(folder, "read.json")
            args = ["--days", "1", "--end", "2026-01-08", "--functional-since", "2026-01-06"]
            with (patch.object(weekly, "gh", side_effect=read),
                  patch.object(weekly.datetime, "datetime", FixedClock),
                  contextlib.redirect_stdout(io.StringIO()) as live):
                status = weekly.main([*args, "--data", str(saved)])
            with (patch.object(weekly, "gh", side_effect=AssertionError("offline")),
                  contextlib.redirect_stdout(io.StringIO()) as replay):
                self.assertEqual(weekly.main([*args, "--from", str(saved)]), status)
            self.assertEqual(live.getvalue(), replay.getvalue())
            line = next(line for line in live.getvalue().splitlines() if line.startswith("Daily functional checks"))
            captured = json.loads(saved.read_text())["read_at"]
            self.assertIn("1 scheduled, 1 created, 1 started, 1 passed on time", line,
                          f"observed at {clock.isoformat()}, saved {captured}, finished {finish}, report {line}")
