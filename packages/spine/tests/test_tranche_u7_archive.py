"""Ordinary overlapping resumes share one archive and only the unfinished provider work."""
import fcntl
import hashlib
import json
import os
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack, redirect_stdout
from datetime import datetime
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event, get_ident
from unittest import TestCase
from unittest.mock import MagicMock, patch

from evals.tranche import run_tranche as cli


class CheckpointArchive(TestCase):
    def setUp(self):
        self.cases = cli.load_cases(["packet_blanks.json"])[:2]
        self.path = Path(self.enterContext(TemporaryDirectory())) / "run.json"
        first, second = self.cases
        row = {"id": first["id"], "classes": first["classes"], "passed": True, "route": "continue",
               "disagreements": [], "carried": [], "spend_total_usd": 0}
        self.original = (json.dumps({"results": [row]}, indent=2) + "\r\n").encode()
        self.path.write_bytes(self.original)
        self.archive = Path(f"{self.path}.legacy-{hashlib.sha256(self.original).hexdigest()}")
        self.enterContext(patch.dict(os.environ, TRANCHE_OUT=str(self.path), TRANCHE_FILES="packet_blanks.json",
                                     SPINE_DATABASE_URL="fictional-unused"))
        self.enterContext(redirect_stdout(StringIO()))
        def connect(*args, **kwargs):
            conn = MagicMock()
            cursor = conn.cursor.return_value.__enter__.return_value
            cursor.fetchone.side_effect = [("tenant",), ("card-1",), ("card-2",)]
            cursor.fetchall.return_value = [("report", second["channel"], datetime.fromisoformat(second["tranche_u7_received_at"]))]
            return conn
        self.enterContext(patch.object(cli.psycopg, "connect", side_effect=connect))
        self.enterContext(patch.object(cli, "load_cases", return_value=self.cases))
        self.enterContext(patch.object(cli, "route_in_force", return_value=MagicMock()))
        self.enterContext(patch.object(cli, "wait_out_open_breaker"))
        self.seat = self.enterContext(patch.object(cli, "seat_the_case"))
        self.enterContext(patch.object(cli, "graph_release_in_force", return_value="fictional-graph"))
        self.enterContext(patch.object(cli.spend, "spend_this_month_usd", return_value=0))
        self.assemble = self.enterContext(patch.object(cli.worker, "assemble_understanding", return_value=MagicMock()))

    def test_preexisting_different_archive_stops_before_any_provider_work(self):
        for other in (self.original[:10], self.original + b"\n"):
            with self.subTest(length=len(other)):
                self.archive.write_bytes(other)
                with self.assertRaisesRegex(ValueError, "differs"):
                    cli.main()
                self.assertEqual(self.archive.read_bytes(), other)
                self.assertEqual(self.path.read_bytes(), self.original)
                self.assemble.assert_not_called()

    def test_failed_summary_retains_every_completed_case_for_the_next_caller(self):
        from packages.spine.tests.test_review_756_active_retry import limited_writes
        dumps = json.dumps
        captured = []
        def limit_after_tail(value, *args, **kwargs):
            if isinstance(value, dict) and "cases_run" in value:
                captured.append(self.path.read_bytes())
                self.assertEqual(len(json.loads(captured[-1])["results"]), len(self.cases))
                limits.enter_context(limited_writes(128))
            return dumps(value, *args, **kwargs)
        fields = cli._HARNESS.response_for(self.cases[1], "u7")
        with (patch.object(cli, "understand_and_route", return_value={"route": "continue", "claims": {"u7": fields}}),
              self.assertRaises(OSError), ExitStack() as limits, patch.object(json, "dumps", side_effect=limit_after_tail)):
            cli.main()
        self.assertEqual(self.path.read_bytes(), captured[0])
        self.assertEqual(self.archive.read_bytes(), self.original)
        self.assertEqual(cli.main(), 0)
        self.assertEqual(self.assemble.call_count, 1)
        self.assertEqual(json.loads(self.path.read_bytes())["results"], json.loads(captured[0])["results"])

    def test_waiter_spans_publications_and_the_first_creators_failed_summary(self):
        self.path.unlink()  # both commands use the same initially absent output
        second_case, contended = Event(), Event()
        owner = []
        calls = []
        def walk(*args, **kwargs):
            case = self.seat.call_args.args[1]
            calls.append(case["id"])
            if case == self.cases[1]:
                self.assertEqual(len(json.loads(self.path.read_bytes())["results"]), 1)
                second_case.set()
                self.assertTrue(contended.wait(5))
            fields = cli._HARNESS.response_for(case, "u7")
            return {"route": "continue", "claims": {"u7": fields}}
        lock = fcntl.flock
        def assert_shared_lock(fd, flags):
            if owner and get_ident() != owner[0]:
                try:
                    with self.assertRaises(BlockingIOError):
                        lock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                finally:
                    contended.set()
            return lock(fd, flags)
        def create():
            owner.append(get_ident())
            return cli.main()
        dumps = json.dumps
        def fail_first_summary(value, *args, **kwargs):
            if get_ident() == owner[0] and isinstance(value, dict) and "cases_run" in value:
                self.assertEqual(len(json.loads(self.path.read_bytes())["results"]), 2)
                raise OSError("summary interrupted")
            return dumps(value, *args, **kwargs)
        with (patch.object(cli, "understand_and_route", side_effect=walk),
              patch.object(json, "dumps", side_effect=fail_first_summary),
              patch.object(fcntl, "flock", side_effect=assert_shared_lock), ThreadPoolExecutor(2) as pool):
            first = pool.submit(create)
            self.assertTrue(second_case.wait(5))
            waiter = pool.submit(cli.main)
            with self.assertRaisesRegex(OSError, "summary interrupted"):
                first.result(timeout=8)
            self.assertEqual(waiter.result(timeout=8), 0)
        self.assertEqual(calls, [case["id"] for case in self.cases])
        self.assertEqual(json.loads(self.path.read_bytes())["cases_run"], 2)
        self.assertEqual(list(self.path.parent.glob("*.legacy-*")), [])

    def test_overlapping_resumes_execute_the_remaining_case_once(self):
        first_walk, second_arrival = Event(), Event()
        first_thread = []
        def walk(*args, **kwargs):
            if not first_thread:
                first_thread.append(get_ident())
                first_walk.set()
                self.assertTrue(second_arrival.wait(5))
            else:
                second_arrival.set()
            fields = cli._HARNESS.response_for(self.cases[1], "u7")
            fields["source_and_timestamp"] = "member_sms 2026-08-14T02:15:00Z"
            return {"route": "continue", "claims": {"u7": fields}}
        lock = fcntl.flock
        def observe_lock(fd, flags):
            if first_thread and get_ident() != first_thread[0]:
                second_arrival.set()
            return lock(fd, flags)
        with (patch.object(cli, "understand_and_route", side_effect=walk) as walked,
              patch.object(fcntl, "flock", side_effect=observe_lock), ThreadPoolExecutor(2) as pool):
            first = pool.submit(cli.main)
            self.assertTrue(first_walk.wait(5))
            second = pool.submit(cli.main)
            self.assertEqual((first.result(timeout=8), second.result(timeout=8)), (0, 0))
        self.assertEqual((self.assemble.call_count, walked.call_count), (1, 1))
        self.assertEqual(self.archive.read_bytes(), self.original)
        out = json.loads(self.path.read_bytes())
        self.assertEqual([row["passed"] for row in out["results"]], [None, True])
        self.assertEqual(out["u7_source"], {"correct": 1, "wrong": 0, "n": 1, "unavailable": 1})
