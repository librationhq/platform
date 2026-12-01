"""Attack on #1215 at 7dff7919 (judge-1215-7dff791): one execution graded as three, and the seat the collector adds.

`ReplayedExecution` (BLOCKING, unmarked, no database). AC-5 asks for three runs, the worst one graded (ruling 307,
#461, #577). The grader tells executions apart by their names alone. One execution written under three names, with the
same report ids and the same arrival and landing times in each, exits 0 with 780 timings and no failure, though only
260 reports were ever timed. The grader already refuses a report id used twice inside one execution; it never compares
one execution with another. The control, three executions that share no report, must still pass.

`WhatIsTimed` (passing, no database). The collector gets three things right that no other test in this change holds,
each shown by a break that left all of them green: a report the queue shows but nobody can act on yet is not a landing,
the time starts before the intake call, and it ends after the operator's page has been read.

`CollectorSeat` (real PostgreSQL). `collect_database_run` refuses a campus that is not fictional; that restraint holds
and two passing tests witness it. Its two OPEN defects were found on #1170 by judge-1170-66fa87b; this change carries
the same code and not their tests, so they are brought here, re-run on this head, and marked.

Fictional data only: the rehearsal's reports, the 0001 campus or a fresh fictional one, and the tool's own password.
"""
import json
import os
import subprocess
import sys
import unittest
import uuid
from contextlib import contextmanager
from dataclasses import replace
from importlib import import_module
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

import psycopg
from fastapi.testclient import TestClient

from packages.spine.tests import db_util
from packages.spine.tests.test_ac5_provider_silence import fictional_site
from packages.spine.tests.test_ac5_qualification import rehearsal
from tools import ac5_collector as collector, ac5_qualification as grader

api = import_module("packages.spine.api.app")
ONE_REPORT = tuple(f for f in grader.fixtures() if f.key == "breaker_blocked-001")
SEAT_HANDLE = "ac5-fictional-observer"
SEAT_PASSWORD = "fictional-ac5-seat"  # the value tools/ac5_collector.py hashes into the seat it inserts
SSO = ("SPINE_OIDC_ISSUER", "SPINE_OIDC_CLIENT_ID", "SPINE_OIDC_CLIENT_SECRET", "SPINE_OIDC_REQUIRED")


class ReplayedExecution(unittest.TestCase):
    def grade(self, runs):
        """The public entry: the transcript the collector writes, read by the real command."""
        with TemporaryDirectory() as directory:
            path = Path(directory) / "campaign.json"
            collector.write_transcript(path, runs)
            reply = subprocess.run([sys.executable, grader.__file__, "--observations", str(path)],
                                   text=True, capture_output=True)
        if not reply.stdout:  # a cure may refuse the whole transcript with no report
            return reply.returncode, 0, [reply.stderr]
        report = json.loads(reply.stdout)
        return reply.returncode, sum(g["timed"] for g in report["statistics"]), report["failures"]

    def test_three_separate_executions_pass(self):
        runs = [rehearsal(f"fictional-run-{i}") for i in (1, 2, 3)]
        self.assertEqual(len({row.intake_id for run in runs for row in run.observations}), 780)
        self.assertEqual(self.grade(runs), (0, 780, []))

    def test_one_execution_under_three_names_is_not_three_executions(self):
        one, other = rehearsal("fictional-run-1"), rehearsal("fictional-run-2")
        for title, runs in (
            ("one execution, three names", [one, replace(one, run_id="second"), replace(one, run_id="third")]),
            ("two executions, one of them twice", [one, other, replace(one, run_id="third")]),
        ):
            receipts = {(row.intake_id, row.arrival_ns, row.visible_ns) for run in runs for row in run.observations}
            with self.subTest(title):
                self.assertLess(len(receipts), 780)  # the transcript itself shows the repeat
                status, timed, failures = self.grade(runs)
                self.assertNotEqual(status, 0,
                                    f"graded clean: {timed} timings from {len(receipts)} timed reports, "
                                    f"failures {failures}")


class WhatIsTimed(unittest.TestCase):
    def test_a_report_the_queue_shows_but_nobody_can_act_on_yet_is_not_a_landing(self):
        with fictional_site() as site:
            [row] = collector.collect_run(
                site.client, "fictional-not-actionable", lambda *_: {"causes": ()}, roster=ONE_REPORT,
                observation_seconds=0.0, poll_seconds=0.001).observations
            shown = site.client.get(collector.QUEUE).json()["rows"]
        self.assertEqual([(r["report_id"], r["base"]) for r in shown], [(row.intake_id, "received")])
        self.assertIsNone(row.visible_ns)

    def test_the_time_covers_the_intake_call_and_the_page_read(self):
        second, clock = 1_000_000_000, [1_000_000_000_000]
        with fictional_site() as site:
            intake, page = site.submit, site.read_queue

            def slow_intake(conn, **kwargs):  # one second in the intake; the card is actionable when it answers
                clock[0] += second
                receipt = intake(conn, **kwargs)
                site.rows[receipt["card_id"]]["base"] = "triage_review"
                return receipt

            def slow_page(conn, *, tenant_id):  # two seconds in the operator's page read
                clock[0] += 2 * second
                return page(conn, tenant_id=tenant_id)

            # Only the fictional site moves this clock, so the machine's speed cannot change the answer.
            with (patch.object(api, "submit_report", side_effect=slow_intake),
                  patch.object(api, "read_queue", side_effect=slow_page),
                  patch.object(collector, "time", SimpleNamespace(
                      monotonic=lambda: clock[0] / second, monotonic_ns=lambda: clock[0], sleep=lambda _: None))):
                [row] = collector.collect_run(site.client, "fictional-clock", lambda *_: {"causes": ()},
                                              roster=ONE_REPORT).observations
        self.assertEqual(row.visible_ns - row.arrival_ns, 3 * second)


@contextmanager
def _campus_env(tenant):
    with patch.dict(os.environ, {"SPINE_DATABASE_URL": db_util.DSN, "SPINE_TENANT_ID": tenant}):
        for key in SSO:
            os.environ.pop(key, None)
        yield


class CollectorSeat(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)

    def setUp(self):
        self.conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(self.conn.close)

    def as_campus(self, tenant):
        self.conn.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant,))

    def new_campus(self, *, synthetic):
        tenant = str(uuid.uuid4())
        self.as_campus(tenant)
        self.conn.execute(
            "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) VALUES (%s, %s, %s, %s)",
            (tenant, "fictional-" + uuid.uuid4().hex[:12], "Fictional Attack Campus", synthetic))
        return tenant

    def count(self, table, tenant, extra=""):
        self.as_campus(tenant)
        return self.conn.execute(f"SELECT count(*) FROM spine.{table} WHERE tenant_id = %s{extra}",
                                 (tenant,)).fetchone()[0]

    def collect(self, tenant):
        with _campus_env(tenant):
            return collector.collect_database_run("fictional-attack-1215", taxonomy_release="issue-taxonomy/v0",
                                                  pace_seconds=0.0, roster=ONE_REPORT)

    def test_a_campus_that_is_not_fictional_is_refused_before_any_seat_or_report(self):
        tenant = self.new_campus(synthetic=False)
        with self.assertRaisesRegex(ValueError, "fictional test tenant"):
            self.collect(tenant)
        self.assertEqual((self.count("operators", tenant), self.count("reports", tenant)), (0, 0))

    def test_a_campus_with_no_row_is_refused_before_any_seat(self):
        tenant = str(uuid.uuid4())
        with self.assertRaisesRegex(ValueError, "fictional test tenant"):
            self.collect(tenant)
        self.assertEqual(self.count("operators", tenant), 0)

    @unittest.expectedFailure
    def test_a_run_leaves_no_active_seat_the_campus_did_not_have(self):
        """OPEN (first found by judge-1170-66fa87b): the seat the collector inserts stays active, its password in the source.
        EXPECTED_FAILURE: #577, a collector run on a fictional campus that outlives it, as the approved-host qualification does; today's runs use a disposable database whose campus already has seats.
        EXPECTED_FAILURE_PATH: tools/ac5_collector.py
        """
        tenant = db_util.TENANT  # the 0001 fictional campus, with every seeded seat disabled
        self.as_campus(tenant)
        self.conn.execute("UPDATE spine.operators SET active = false WHERE tenant_id = %s", (tenant,))
        self.assertEqual(self.count("operators", tenant, " AND active"), 0)
        try:
            self.collect(tenant)
        except (ValueError, RuntimeError):
            pass  # a cure may refuse a campus with no seat
        with _campus_env(tenant), TestClient(api.app, raise_server_exceptions=False) as client:
            login = client.post("/api/console/session/login", json={"handle": SEAT_HANDLE, "password": SEAT_PASSWORD})
            acted = (client.post("/api/console/send-posture/freeze",
                                 json={"reason": "fictional attack 1215"}).status_code
                     if login.status_code == 200 else None)
        self.assertEqual((self.count("operators", tenant, " AND active"), login.status_code), (0, 401),
                         f"(active seats, sign-in) after the run; its session on the send freeze answered {acted}")

    @unittest.expectedFailure
    def test_a_campus_made_real_between_the_check_and_the_seat_gets_no_seat(self):
        """OPEN (first found by judge-1170-66fa87b): the fictional flag is read on one statement, the seat written on a later one.
        EXPECTED_FAILURE: #577, a collector run on a kept database, where a campus's fictional flag can change while the run is open (the flip 0137 discloses); a disposable database is never activated.
        EXPECTED_FAILURE_PATH: tools/ac5_collector.py
        """
        tenant = self.new_campus(synthetic=True)
        real_conn, opened, flipped = api._conn, [], []

        def make_real():
            # A cure that holds the campus row until its seat is written makes this wait out its lock: then the
            # campus could not turn real in between, and the test passes.
            with psycopg.connect(db_util.DSN, autocommit=True) as other:
                other.execute("SET lock_timeout = '2s'")
                other.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant,))
                try:
                    other.execute("UPDATE spine.tenants SET synthetic = false WHERE tenant_id = %s", (tenant,))
                    flipped.append(True)
                except psycopg.errors.LockNotAvailable:
                    pass

        class Cursor(psycopg.Cursor):
            def execute(self, query, params=None, **kwargs):
                if isinstance(query, str) and "insert into spine.operators" in " ".join(query.lower().split()):
                    make_real()
                return super().execute(query, params, **kwargs)

        @contextmanager
        def activation_lands_after_the_check():
            with real_conn() as conn:
                opened.append(1)
                if len(opened) == 1:  # the collector's own first connection; every later one is the product's
                    conn.cursor_factory = Cursor
                yield conn

        with patch.object(api, "_conn", activation_lands_after_the_check):
            try:
                self.collect(tenant)
            except (ValueError, RuntimeError):
                pass  # a cure may refuse here
        self.assertTrue(opened)
        if flipped:
            self.assertEqual(self.count("operators", tenant), 0,
                             "the collector seated an operator on a campus that was real when the seat was written")


if __name__ == "__main__":
    unittest.main()
