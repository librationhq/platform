"""Scratch probes: #1101's spend evidence and #1071's source capture in one row, through run_tranche.main()."""
import json, os, subprocess, sys, unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import psycopg

from evals.tranche import run_tranche as tranche
from evals.tranche import u7_capture
from packages.spine.tests import db_util
from packages.spine.tests.test_pipeline import _claim
from packages.spine.understand.client import CallResult

STAMP, FIELD = "2026-08-14T02:15:00Z", "source_and_timestamp"
HAS_SPEND = hasattr(tranche, "capture_report")


class BrokenRead:
    """The runner's own connection, whose next cursor read fails in a chosen way."""
    def __init__(self, conn, close):
        self.conn, self.close = conn, close

    def cursor(self):
        if self.close:
            self.conn.close()
        outer = self

        class Cursor:
            def __enter__(self):
                self.real = outer.conn.cursor(); return self
            def __exit__(self, *exc):
                self.real.close()
            def execute(self, sql, args=None):
                return self.real.execute("SELECT no_such_column FROM spine.ai_runs")
            def fetchall(self):
                return self.real.fetchall()
        return Cursor()


class Joined(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)

    def setUp(self):
        d = Path(self.enterContext(TemporaryDirectory()))
        self.corpus, self.out = d / "cases.json", d / "results.json"
        with psycopg.connect(db_util.DSN, autocommit=True) as conn:
            self.route = tranche.route_in_force(conn, None)
        self.called = []

    def case(self, name, stamp=None):
        c = {"id": name, "report": f"Fixture {name}. A light in the hall flickers.",
             "classes": ["lighting"], "expect": {"route": "continue"}}
        if stamp is not None:
            c[u7_capture.DECLARATION] = stamp
        return c

    def run_main(self, cases):
        self.corpus.write_text(json.dumps(cases))

        def build(**kwargs):
            def call(step, prompt, on_progress):
                on_progress()
                self.called.append(step)
                claim = _claim(step)
                if step == "u7":
                    claim = {**claim, FIELD: "member_web"}
                return CallResult(claim, 1000, 200, kwargs["model"])
            return call

        env = {"TRANCHE_FILES": str(self.corpus), "TRANCHE_OUT": str(self.out), "SPINE_DATABASE_URL": db_util.DSN}
        ingredients = lambda *a, **k: ([], tranche._HARNESS.TAXONOMY_RELEASE, self.route)
        with (patch.dict(os.environ, env), patch.object(tranche.worker, "_ingredients", side_effect=ingredients),
              patch.object(tranche.worker, "build_call", side_effect=build), redirect_stdout(StringIO())):
            return tranche.main()

    def rows(self):
        return {r["id"]: r for r in json.loads(self.out.read_text())["results"]}

    # -- both features in one row -------------------------------------------------------------------------
    def test_01_both_observed_and_bound_to_the_same_card(self):
        saved, real = [], tranche.checkpoint.save
        def save(path, value):
            saved.append(json.loads(json.dumps(value, default=str))); return real(path, value)
        with patch.object(tranche.checkpoint, "save", side_effect=save):
            self.assertEqual(self.run_main([self.case("both", STAMP), self.case("plain"),
                                            self.case("unzoned", "2026-08-14T02:15:00")]), 0)
        rows = self.rows()
        for name in rows:
            self.assertEqual(rows[name]["report_spend_evidence"]["status"], "observed", name)
            self.assertEqual(len(rows[name]["report_spend_evidence"]["calls"]), 7, name)
        self.assertEqual(rows["both"]["u7_source_capture"]["status"], "observed")
        self.assertEqual(rows["both"]["u7_source_capture"][FIELD], "member_web")
        self.assertNotIn("u7_source_capture", rows["plain"])
        self.assertEqual(rows["unzoned"]["u7_source_capture"],
                         {"status": "unavailable", "reason": "invalid_fixture_time"})
        u7 = next(c for c in rows["both"]["report_spend_evidence"]["calls"] if c["step"] == "u7")
        with psycopg.connect(db_util.DSN) as conn:
            (at, ins), = conn.execute("SELECT created_at, tokens_in FROM spine.ai_runs WHERE run_id = %s",
                                      (rows["both"]["u7_source_capture"]["run_id"],)).fetchall()
        self.assertEqual((u7["sealed_at"], u7["input_tokens"]), (at.astimezone(__import__("datetime").timezone.utc).isoformat(), ins))
        self.assertLessEqual({"report_spend_evidence", "u7_source_capture"}, set(saved[0]["results"][0]))

    def test_02_verbatim_resume_dispatches_nothing_and_keeps_the_bytes(self):
        cases = [self.case("both", STAMP), self.case("plain")]
        self.assertEqual(self.run_main(cases), 0)
        before, n = self.out.read_bytes(), len(self.called)
        self.assertEqual(self.run_main(cases), 0)
        self.assertEqual((self.out.read_bytes(), len(self.called)), (before, n))

    def test_03_each_evidence_is_identity_on_an_audited_resume(self):
        legacy = {"id": "earlier", "classes": ["lighting"], "passed": True, "route": "continue", "spend_total_usd": 1}
        self.out.write_text(json.dumps({"results": [legacy]}))
        cases = [self.case("both", STAMP)]
        self.assertEqual(self.run_main(cases), 0)
        good = self.out.read_bytes()
        saved = json.loads(good)
        self.assertIn("report_spend_evidence", saved["recorded_results"][1])
        self.assertIn("u7_source_capture", saved["recorded_results"][1])
        for key in ("report_spend_evidence", "u7_source_capture"):
            with self.subTest(tampered=key):
                bad = json.loads(good); bad["results"][1][key] = {"status": "observed"}
                self.out.write_text(json.dumps(bad)); held = self.out.read_bytes()
                self.assertEqual(self.run_main(cases), 2)
                self.assertEqual(self.out.read_bytes(), held)
        self.out.write_bytes(good)
        self.assertEqual(self.run_main(cases), 0)
        self.assertEqual(json.loads(self.out.read_bytes())["results"][1], saved["results"][1])

    def test_04_a_run_stopped_between_cases_keeps_both_and_finishes(self):
        cases = [self.case("both", STAMP), self.case("second", STAMP)]
        real, count = tranche.seat_the_case, []
        def seat(*a, **k):
            count.append(1)
            if len(count) == 2:
                raise KeyboardInterrupt
            return real(*a, **k)
        with patch.object(tranche, "seat_the_case", side_effect=seat), self.assertRaises(KeyboardInterrupt):
            self.run_main(cases)
        first = self.rows()["both"]
        self.assertLessEqual({"report_spend_evidence", "u7_source_capture"}, set(first))
        self.assertEqual(self.run_main(cases), 0)
        rows = self.rows()
        recorded = {r["id"]: r for r in json.loads(self.out.read_text())["recorded_results"]}
        self.assertEqual(recorded["both"], first)
        self.assertEqual(rows["second"]["report_spend_evidence"]["status"], "observed")
        self.assertEqual(rows["second"]["u7_source_capture"]["status"], "observed")

    # -- failed walks ---------------------------------------------------------------------------------------
    def test_05_a_walk_that_fails_before_or_after_its_calls_is_saved_and_never_priced(self):
        real = tranche.understand_and_route
        def before(*a, **k):
            raise RuntimeError("fictional failure")
        def after(*a, **k):
            real(*a, **k); raise RuntimeError("fictional failure")
        for label, walk, u7 in (("before", before, "unavailable"), ("after", after, "observed")):
            with self.subTest(failure=label):
                self.out.unlink(missing_ok=True)
                with patch.object(tranche, "understand_and_route", side_effect=walk):
                    self.assertEqual(self.run_main([self.case("f-" + label, STAMP)]), 0)
                row = self.rows()["f-" + label]
                self.assertTrue(row["route"].startswith("RUNNER_ERROR"))
                self.assertEqual(row["report_spend_evidence"], {"status": "pending", "reason": "no_completed_pass"})
                self.assertEqual(row["u7_source_capture"]["status"], u7)

    # -- a failed read --------------------------------------------------------------------------------------
    def test_06_a_refused_spend_statement_leaves_the_source_capture_whole(self):
        real = tranche.capture_report
        with patch.object(tranche, "capture_report", side_effect=lambda c, **k: real(BrokenRead(c, False), **k)):
            self.assertEqual(self.run_main([self.case("both", STAMP)]), 0)
        row = self.rows()["both"]
        self.assertEqual(row["report_spend_evidence"], {"status": "pending", "reason": "usage_read_unavailable"})
        self.assertEqual(row["u7_source_capture"]["status"], "observed")

    def _connection_lost_after_the_spend_total(self, stamp):
        real = tranche.spend.spend_this_month_usd
        def total(conn, **k):
            value = real(conn, **k); conn.close(); return value
        with patch.object(tranche.spend, "spend_this_month_usd", side_effect=total):
            try:
                rc = self.run_main([self.case("lost", stamp)])
            except psycopg.Error as exc:
                rc = type(exc).__name__
        return rc, self.out.exists() and "lost" in self.rows()

    def test_07_MEASURE_connection_lost_before_the_captures(self):
        print("MEASURE spend_in_runner=%s enrolled=%r unenrolled=%r" % (
            HAS_SPEND, self._connection_lost_after_the_spend_total(STAMP),
            (self.out.unlink(missing_ok=True), self._connection_lost_after_the_spend_total(None))[1]), file=sys.stderr)

    def test_08_MEASURE_source_read_raises(self):
        def boom(*a, **k):
            raise psycopg.errors.UndefinedColumn("fictional")
        with patch.object(u7_capture.SourceCapture, "attributed", side_effect=boom):
            try:
                rc = self.run_main([self.case("srcfail", STAMP)])
            except psycopg.Error as exc:
                rc = type(exc).__name__
        print("MEASURE source-read-raises spend_in_runner=%s rc=%r row_saved=%r" % (
            HAS_SPEND, rc, self.out.exists() and "srcfail" in self.rows()), file=sys.stderr)

    # -- the reader of the saved file -------------------------------------------------------------------------
    def test_09_the_spend_command_reads_rows_that_also_carry_a_source(self):
        self.assertEqual(self.run_main([self.case("both", STAMP), self.case("plain")]), 0)
        month = self.rows()["both"]["report_spend_evidence"]["completed_at"][:7]
        cli = subprocess.run([sys.executable, "-m", "evals.tranche.spend_calibration", str(self.out), "--month", month],
                             capture_output=True, text=True)
        self.assertEqual(cli.returncode, 0, cli.stderr)
        got = json.loads(cli.stdout)
        self.assertEqual((got["observed_reports"], got["unattributed_reports"]), (2, 0))


if __name__ == "__main__":
    unittest.main()
