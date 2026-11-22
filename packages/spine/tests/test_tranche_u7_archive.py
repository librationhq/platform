"""Ordinary overlapping resumes share one archive and only the unfinished provider work."""
import fcntl
import hashlib
import json
import os
from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stdout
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
            cursor.fetchone.side_effect = [("tenant",), ("card",)]
            cursor.fetchall.return_value = [("report", second["channel"], datetime.fromisoformat(second["tranche_u7_received_at"]))]
            return conn
        self.enterContext(patch.object(cli.psycopg, "connect", side_effect=connect))
        self.enterContext(patch.object(cli, "load_cases", return_value=self.cases))
        self.enterContext(patch.object(cli, "route_in_force", return_value=MagicMock()))
        self.enterContext(patch.object(cli, "wait_out_open_breaker"))
        self.enterContext(patch.object(cli, "seat_the_case"))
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
