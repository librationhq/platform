"""The weekly page's daily functional reporting, using fictional run records."""
import contextlib
import datetime
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from road import weekly

DAY = "2026-01-06"
DEADLINE = "2026-01-07T03:37:00Z"
WORKFLOW = ".github/workflows/daily-functional.yml"
JOB = "functional-checks"


def scheduled(
    id=1,
    *,
    created=f"{DAY}T03:37:00Z",
    started=f"{DAY}T03:38:00Z",
    finished=f"{DAY}T03:40:00Z",
    conclusion="success",
    path=WORKFLOW,
    event="schedule",
    branch="main",
    job=JOB,
    attempt=1,
):
    sha = f"fictional-{id:03}"
    run = {
        "id": id,
        "workflow": "Daily functional checks",
        "workflow_path": path,
        "event": event,
        "branch": branch,
        "sha": sha,
        "created": created,
        "started": started or created,
        "updated": finished or created,
        "conclusion": conclusion,
        "attempt": attempt,
    }
    jobs = {str(id): [[job, started, finished, conclusion.upper() if conclusion else None]]}
    return run, {"jobs": jobs, "statuses": []}


class FunctionalSchedulePage(unittest.TestCase):
    def page(self, fixtures=(), *, since=DAY, read_at="2026-01-08T00:00:00Z"):
        runs = [run for run, _ in fixtures]
        snapshot = {
            "repo": "example.edu/fictional", "read_at": read_at, "runs_from": "2026-01-01",
            "calls": 0, "runs": runs, "prs": [],
            "commits": {run["sha"]: facts for run, facts in fixtures if facts is not None},
        }
        with tempfile.TemporaryDirectory() as folder:
            saved = Path(folder) / "week.json"
            saved.write_text(json.dumps(snapshot), encoding="utf-8")
            args = ["--from", str(saved), "--days", "1", "--end", "2026-01-08"]
            if since:
                args += ["--functional-since", since]
            with contextlib.redirect_stdout(io.StringIO()) as page:
                status = weekly.main(args)
        return status, page.getvalue()

    def test_a_current_poll_says_whether_the_schedule_was_configured(self):
        status, page = self.page(since=None)
        self.assertEqual(status, 0)
        self.assertIn("activation date unavailable", page)

    def test_a_completed_run_on_time_is_quiet(self):
        status, page = self.page([scheduled(finished=DEADLINE)])
        self.assertEqual(status, 0)
        self.assertIn("1 scheduled, 1 created, 1 started, 1 passed on time", page)
        self.assertIn("functional checks overdue: 0", page)
        self.assertIn("no landing whose day ran out this week needed attack", page)

    def test_late_previous_slot_uses_UTC_and_fires(self):
        status, page = self.page([
            scheduled(finished="2026-01-07T03:37:01Z"),
            scheduled(2, created=DEADLINE, started="2026-01-07T03:38:00Z",
                      finished="2026-01-07T03:50:00Z"),
        ])
        self.assertEqual(status, 1)
        self.assertIn("2026-01-06 late pass", page)
        self.assertIn("functional checks overdue: 1 (limit 0): FIRED", page)

    def test_stale_or_wrong_source_success_does_not_fill_this_slot(self):
        status, page = self.page([
            scheduled(1, created="2026-01-06T03:36:59Z"),
            scheduled(2, event="workflow_dispatch"),
            scheduled(3, branch="other"),
            scheduled(4, path=".github/workflows/lookalike.yml"),
        ])
        self.assertEqual(status, 1)
        self.assertIn("1 scheduled, 0 created, 0 started, 0 passed on time", page)
        self.assertIn("2026-01-06 missing", page)

    def test_duplicate_runs_cover_only_one_day_and_a_timely_pass_counts(self):
        status, page = self.page([scheduled(1, conclusion="failure"), scheduled(2)])
        self.assertEqual(status, 0)
        self.assertIn("1 scheduled, 1 created, 1 started, 1 passed on time", page)

    def test_queued_running_error_and_unavailable_result_are_distinct(self):
        run, _ = scheduled()
        fixtures = [
            (scheduled(started=None, finished=None, conclusion=None), "queued", 0),
            (scheduled(finished=None, conclusion=None), "incomplete", 1),
            (scheduled(conclusion="failure"), "error", 1),
            ((run, None), "job evidence unavailable", 0),
            (scheduled(job="unrelated"), "job evidence unavailable", 0),
        ]
        for fixture, reason, starts in fixtures:
            with self.subTest(reason=reason):
                status, page = self.page([fixture])
                self.assertEqual(status, 1)
                self.assertIn(f"1 scheduled, 1 created, {starts} started, 0 passed on time", page)
                self.assertIn(f"2026-01-06 {reason}", page)

    def test_an_unelapsed_window_is_pending_in_a_snapshot(self):
        status, page = self.page(read_at="2026-01-07T03:36:59Z")
        self.assertEqual(status, 0)
        self.assertIn("2026-01-06 pending deadline", page)

    def test_the_reader_includes_the_day_before_the_report_starts(self):
        empty_prs = {"repository": {"pullRequests": {
            "nodes": [], "pageInfo": {"hasNextPage": False},
        }}}
        with patch.object(weekly, "graphql", return_value=empty_prs), patch.object(
            weekly, "gh", return_value={"total_count": 0, "workflow_runs": []},
        ) as read:
            snapshot = weekly.fetch(
                datetime.datetime(2026, 1, 7, tzinfo=datetime.timezone.utc),
                datetime.datetime(2026, 1, 8, tzinfo=datetime.timezone.utc),
            )
        self.assertEqual(snapshot["runs_from"], DAY)
        self.assertIn("created=2026-01-06..2026-01-08", read.call_args.args[0][0])

    def test_an_ambiguous_or_retimed_job_never_passes_on_the_run_alone(self):
        run, facts = scheduled(attempt=2)
        facts["jobs"][str(run["id"])].append(facts["jobs"][str(run["id"])][0])
        status, page = self.page([(run, facts)])
        self.assertEqual(status, 1)
        self.assertIn("2026-01-06 job evidence unavailable", page)
        status, page = self.page([scheduled(
            attempt=2, started=DEADLINE, finished="2026-01-07T03:39:00Z",
        )])
        self.assertEqual(status, 1)
        self.assertIn("2026-01-06 late pass", page)


    def test_a_future_activation_does_not_fire_old_pages(self):
        status, page = self.page(since="2026-01-07")
        self.assertEqual(status, 0)
        self.assertIn("0 scheduled, 0 created, 0 started, 0 passed on time", page)


if __name__ == "__main__":
    unittest.main()
