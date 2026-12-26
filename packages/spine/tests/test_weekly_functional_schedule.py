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
    def page(self, fixtures=(), *, since=DAY, read_at="2026-01-08T00:00:00Z",
             coverage=None):
        runs = [run for run, _ in fixtures]
        snapshot = {
            "repo": "example.edu/fictional", "read_at": read_at, "runs_from": "2026-01-01",
            "runs_through": "2026-01-08",
            "calls": 0, "runs": runs, "prs": [],
            "commits": {run["sha"]: facts for run, facts in fixtures if facts is not None},
        }
        if coverage is not None:
            snapshot.update(coverage)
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

    def test_offset_job_finishes_at_deadline_or_one_nanosecond_later(self):
        for finish, status, on_time in (
            ("2026-01-07T09:07:00+05:30", 0, 1),
            ("2026-01-06T22:37:00.000000001-05:00", 1, 0),
        ):
            with self.subTest(finish=finish):
                code, page = self.page([scheduled(finished=finish)])
                self.assertEqual(code, status)
                self.assertIn(f"1 started, {on_time} passed on time", page)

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
        self.assertEqual(snapshot["runs_through"], "2026-01-08")
        self.assertIn("created=2026-01-06..2026-01-08", read.call_args.args[0][0])

    def test_a_replay_can_only_infer_a_missed_run_inside_complete_inventory(self):
        for coverage in (
            {"runs_from": "2026-01-10", "runs_through": "2026-01-12"},
            {"runs_through": "2026-01-06"},
            {"runs_through": None},
            {"runs_incomplete": [["2026-01-07", "2026-01-07"]]},
        ):
            with self.subTest(coverage=coverage):
                status, page = self.page(coverage=coverage)
                self.assertEqual(status, 2)
                self.assertIn("2026-01-06 run evidence unavailable", page)
                self.assertNotIn("2026-01-06 missing", page)
                self.assertNotIn("functional checks overdue: 1", page)

        # A retained passing result is evidence even in a legacy reading
        # without an upper bound on the original catalog query.
        status, page = self.page([scheduled()], coverage={"runs_through": None})
        self.assertEqual(status, 0)
        self.assertIn("1 passed on time", page)

    def test_an_incomplete_catalog_reply_is_saved_as_incomplete(self):
        empty_prs = {"repository": {"pullRequests": {
            "nodes": [], "pageInfo": {"hasNextPage": False},
        }}}
        with patch.object(weekly, "graphql", return_value=empty_prs), patch.object(
            weekly, "gh", return_value={"total_count": 1, "workflow_runs": []},
        ):
            snapshot = weekly.fetch(
                datetime.datetime(2026, 1, 7, tzinfo=datetime.timezone.utc),
                datetime.datetime(2026, 1, 8, tzinfo=datetime.timezone.utc),
            )
        self.assertEqual(snapshot["runs_incomplete"], [["2026-01-06", "2026-01-08"]])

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


class FunctionalScheduleActivation(unittest.TestCase):
    def observation(self, *, merged="2026-01-06T03:38:00Z", registered="2026-01-06T03:00:00Z",
                    on_main=True, prior_history=False, state="active", default="main",
                    associated_base="main", api_available=True):
        revision = "a" * 40
        introduction = "b" * 40
        path_history = [{
            "oid": introduction,
            "associatedPullRequests": {"pageInfo": {"hasNextPage": False}, "nodes": [{
                "number": 42, "baseRefName": associated_base, "mergedAt": merged,
                "mergeCommit": {"oid": introduction},
            }]},
        }] if on_main or prior_history else []
        graphql = {"data": {"repository": {
            "defaultBranchRef": {"name": default, "target": {"oid": revision, "history": {
                "pageInfo": {"hasNextPage": False}, "nodes": path_history,
            }}},
            "object": {"__typename": "Blob", "oid": "c" * 40} if on_main else None,
        }}}
        workflow = {"id": 18, "path": WORKFLOW, "state": state, "created_at": registered}

        def get(args, _description):
            if args[0] == "graphql":
                self.assertIn("defaultBranchRef", args[-1])
                self.assertIn("main:" + WORKFLOW, args[-1])
                return graphql
            self.assertEqual(args, [f"repos/{weekly.REPO}/actions/workflows/daily-functional.yml"])
            if not api_available:
                raise RuntimeError("fictional workflow metadata is unavailable")
            return workflow

        return get

    def command(self, *, reading=None, api=None, end="2026-01-08", fixtures=(), since=None):
        snapshot = {"repo": "example.edu/fictional", "read_at": "2026-01-10T00:00:00Z",
                    "runs_from": "2026-01-01", "runs_through": "2026-01-10", "calls": 0, "prs": [],
                    "runs": [run for run, _ in fixtures],
                    "commits": {run["sha"]: facts for run, facts in fixtures}}
        with tempfile.TemporaryDirectory() as folder:
            log = Path(folder) / "reading.json"
            if reading is None:
                args = ["--data", str(log)]
            else:
                log.write_text(json.dumps(reading), encoding="utf-8")
                args = ["--from", str(log)]
            if since:
                args += ["--functional-since", since]
            with (patch.object(weekly, "fetch", return_value=snapshot),
                  patch.object(weekly, "fetch_expected_failure_counts", return_value={}),
                  patch.object(weekly, "gh", side_effect=api) as requests,
                  contextlib.redirect_stdout(io.StringIO()) as out):
                status = weekly.main(["--end", end, "--days", "1", *args])
            return status, out.getvalue(), json.loads(log.read_text()), requests.call_count

    def test_fresh_and_saved_pages_keep_both_metrics_at_each_utc_boundary(self):
        run, jobs = scheduled()
        snapshot = {"repo": "example.edu/fictional", "read_at": "2026-01-10T00:00:00Z",
                    "runs_from": "2026-01-01", "runs_through": "2026-01-10", "calls": 0, "prs": [],
                    "runs": [run], "commits": {run["sha"]: jobs}}
        first_head, second_head, blob = "d" * 40, "e" * 40, "f" * 40
        mark = (
            'class Receipt(unittest.TestCase):\n'
            '    @unittest.expectedFailure\n'
            '    def test_receipt(self):\n'
            '        """EXPECTED_FAILURE: The fictional writer produces a receipt.\n'
            '        EXPECTED_FAILURE_PATH: packages/spine/writer.py\n'
            '        """\n'
        )
        activate = self.observation(merged="2026-01-06T03:00:00Z")

        def read(args, description):
            weekly.CALLS += 1
            if "until=2026-01-07T23:59:59Z&" in args[-1]:
                return [{"sha": first_head}]
            if "until=2026-01-08T23:59:59Z&" in args[-1]:
                return [{"sha": second_head}]
            if args[0] == "graphql" and first_head + ":packages/spine/tests" in args[-1]:
                return {"data": {"repository": {"object": {"entries": [
                    {"name": "test_fictional_receipt.py", "mode": 0o100644, "oid": blob},
                ]}}}}
            if args[0] == "graphql" and second_head + ":packages/spine/tests" in args[-1]:
                return {"data": {"repository": {"object": {"entries": []}}}}
            if args[0] == "graphql" and blob in args[-1]:
                return {"data": {"repository": {"b0": {"text": mark, "isTruncated": False}}}}
            return activate(args, description)

        with tempfile.TemporaryDirectory() as folder:
            log = Path(folder) / "reading.json"
            args = ["--end", "2026-01-09", "--days", "1", "--weeks", "2"]
            with (patch.object(weekly, "fetch", return_value=snapshot),
                  patch.object(weekly, "gh", side_effect=read), patch.object(weekly, "CALLS", 0),
                  contextlib.redirect_stdout(io.StringIO()) as live):
                status = weekly.main([*args, "--data", str(log)])

            self.assertEqual(status, 1)
            first, second = live.getvalue().strip().split(
                "(7 calls to GitHub for the whole reading)", 1)
            self.assertIn("test methods marked expected failure at week end  1", first)
            self.assertIn("1 scheduled, 1 created, 1 started, 1 passed on time", first)
            self.assertIn("functional checks overdue: 0", first)
            self.assertIn("test methods marked expected failure at week end  0", second)
            self.assertIn("2026-01-07 missing", second)
            self.assertIn("functional checks overdue: 1 (limit 0): FIRED", second)
            saved = json.loads(log.read_text())
            self.assertEqual(saved["expected_failure_counts"], {"2026-01-08": 1, "2026-01-09": 0})
            self.assertEqual(saved["calls"], 7)
            with (patch.object(weekly, "gh", side_effect=AssertionError("replay must be offline")),
                  contextlib.redirect_stdout(io.StringIO()) as replay):
                self.assertEqual(weekly.main([*args, "--from", str(log)]), status)
            self.assertEqual(replay.getvalue(), live.getvalue())

    def test_main_activation_after_the_slot_keeps_that_slot_inactive(self):
        result, page, saved, calls = self.command(api=self.observation())
        self.assertEqual((result, calls), (0, 2))
        self.assertIn("0 scheduled, 0 created, 0 started, 0 passed on time", page)
        activation = saved["functional_activation"]
        self.assertEqual(activation["active_from"], "2026-01-06T03:38:00Z")
        self.assertEqual(activation["workflow_created_at"], "2026-01-06T03:00:00Z")
        self.assertEqual(activation["default_head"], "a" * 40)
        self.assertEqual(activation["landing_pr"], 42)

    def test_offset_and_fraction_determine_the_first_slot_on_capture_and_replay(self):
        for registered, merged, active_from, scheduled_count in (
            ("2026-01-06T09:07:00.000+05:30", "2026-01-06T03:36:59Z",
             "2026-01-06T03:37:00Z", 1),
            ("2026-01-06T09:07:00.000000001+05:30", "2026-01-06T03:37:00Z",
             "2026-01-06T03:37:00.000000001Z", 0),
            ("2026-01-05T22:37:00.12-05:00", "2026-01-06T03:37:00.125Z",
             "2026-01-06T03:37:00.125Z", 0),
        ):
            with self.subTest(registered=registered, merged=merged):
                result, page, saved, calls = self.command(api=self.observation(
                    registered=registered, merged=merged))
                self.assertEqual((result, calls), (int(scheduled_count > 0), 2))
                self.assertEqual(saved["functional_activation"]["active_from"], active_from)
                self.assertIn(f"{scheduled_count} scheduled", page)
                self.assertIn(f"(active from {active_from})", page)
                replay, replay_page, _, calls = self.command(reading=saved)
                self.assertEqual((replay, replay_page, calls), (result, page, 0))

    def test_the_first_slot_can_be_overdue_without_any_run_and_survives_replay(self):
        result, page, saved, calls = self.command(api=self.observation(), end="2026-01-09")
        self.assertEqual((result, calls), (1, 2))
        self.assertIn("1 scheduled, 0 created, 0 started, 0 passed on time", page)
        self.assertIn("2026-01-07 missing", page)
        self.assertIn("functional checks overdue: 1 (limit 0): FIRED", page)
        replay, replay_page, _, calls = self.command(reading=saved, end="2026-01-09")
        self.assertEqual((replay, calls), (1, 0))
        self.assertIn("2026-01-07 missing", replay_page)

    def test_branch_only_proposal_has_no_active_schedule_on_main(self):
        result, page, snapshot, calls = self.command(api=self.observation(on_main=False))
        self.assertEqual((result, calls), (0, 1))
        self.assertEqual(snapshot["functional_activation"]["state"], "inactive")
        self.assertIn("inactive on main", page)
        self.assertNotIn("functional checks overdue", page)

    def test_unknown_or_inconsistent_metadata_is_visible_and_cannot_cover_a_slot(self):
        for responses in (self.observation(api_available=False),
                          self.observation(registered="2026-01-06T03:36:00.100"),
                          self.observation(merged="2026-01-06T03:37:00"),
                          self.observation(associated_base="release"),
                          self.observation(default="preview")):
            with self.subTest(responses=responses):
                result, page, saved, _ = self.command(api=responses)
                self.assertEqual(result, 2)
                self.assertIn("Daily functional checks: UNKNOWN", page)
                self.assertNotIn("functional checks overdue", page)
                self.assertEqual(saved["functional_activation"]["state"], "unknown")

    def test_later_registration_controls_an_earlier_main_landing(self):
        result, page, snapshot, _ = self.command(api=self.observation(
            merged="2026-01-06T03:00:00Z", registered="2026-01-06T03:38:00Z"))
        self.assertEqual(result, 0)
        self.assertIn("0 scheduled", page)
        self.assertEqual(snapshot["functional_activation"]["active_from"], "2026-01-06T03:38:00Z")

    def test_disabled_schedule_preserves_due_slots_after_a_proven_activation(self):
        for turned_off in ("disabled_manually", "disabled_inactivity"):
            with self.subTest(state=turned_off):
                observe = self.observation(state=turned_off)
                before, early, _, _ = self.command(api=observe, end="2026-01-08")
                self.assertEqual(before, 0)
                self.assertIn("0 scheduled", early)
                self.assertIn("interrupted", early)
                after, page, saved, _ = self.command(api=observe, end="2026-01-09")
                self.assertEqual(after, 1)
                self.assertEqual(saved["functional_activation"]["state"], "interrupted")
                self.assertIn("2026-01-07 missing", page)
                self.assertIn("functional checks overdue: 1 (limit 0): FIRED", page)

    def test_disabling_does_not_erase_evidence_of_a_prior_timely_pass(self):
        observe = self.observation(merged="2026-01-06T03:00:00Z", state="disabled_manually")
        result, page, saved, _ = self.command(api=observe, fixtures=[scheduled()])
        self.assertEqual(result, 0)
        self.assertIn("1 scheduled, 1 created, 1 started, 1 passed on time", page)
        self.assertIn("interrupted", page)
        following, next_page, _, _ = self.command(reading=saved, end="2026-01-09")
        self.assertEqual(following, 1)
        self.assertIn("2026-01-07 missing", next_page)

    def test_removal_cannot_rewrite_prior_activation_and_current_timing_is_unknown(self):
        old_status, _, old, _ = self.command(api=self.observation(), end="2026-01-09")
        self.assertEqual(old_status, 1)
        result, page, _, _ = self.command(api=self.observation(
            on_main=False, prior_history=True), end="2026-01-09")
        self.assertEqual(result, 2)
        self.assertIn("Daily functional checks: UNKNOWN", page)
        replay_status, replay, _, calls = self.command(reading=old, end="2026-01-09")
        self.assertEqual((replay_status, calls), (1, 0))
        self.assertIn("2026-01-07 missing", replay)

    def test_explicit_activation_is_saved_and_applied_on_offline_replay(self):
        status, page, saved, calls = self.command(since=DAY)
        self.assertEqual((status, calls), (1, 0))
        self.assertEqual(saved["functional_since"], DAY)
        self.assertIn("2026-01-06 missing", page)
        replay, replay_page, _, calls = self.command(reading=saved)
        self.assertEqual((replay, replay_page, calls), (status, page, 0))
        override, override_page, _, calls = self.command(reading=saved, since="2026-01-07")
        self.assertEqual((override, calls), (0, 0))
        self.assertIn("0 scheduled", override_page)


if __name__ == "__main__":
    unittest.main()
