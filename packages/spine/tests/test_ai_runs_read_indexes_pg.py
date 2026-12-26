"""PostgreSQL 18 plan witness: the three hot reads of `spine.ai_runs` use an index.

`spine.ai_runs` is insert-only and never trimmed. Until 0173 it was indexed on
`(run_id)` and `(tenant_id, run_id)` alone, so each of these scanned every run
ever written, of every campus:

  * the model-confidence detector, on every worker beat (`sweep_harm_risk_pages`);
  * the monthly spend gate, before every understanding pass (`month_spend`);
  * `console.card_evidence` behind `GET /api/console/cards/{card_id}/evidence`.

Each read is driven through its shipped entry, and the statement it really sent
is planned on the same connection, in the same role, with the same parameters.
The indexes are then dropped and the three reads repeated: each visits every run
of the campus again (so the first half can fail) and every answer is unchanged.

Fictional data only.
"""
from __future__ import annotations

import json
import os
import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from unittest import mock

import psycopg

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from fastapi.testclient import TestClient  # noqa: E402

from packages.spine.api.app import app  # noqa: E402
from packages.spine.harm_risk_paging import sweep_harm_risk_pages  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.understand.pipeline import NO_INPUT_KIND  # noqa: E402
from packages.spine.understand.spend import month_spend  # noqa: E402

A = db_util.TENANT
B = "00000000-0000-4000-8000-000000000173"
NOW = datetime(2026, 11, 18, 12, 0, tzinfo=timezone.utc)
MONTH = (datetime(2026, 11, 1, tzinfo=timezone.utc),
         datetime(2026, 12, 1, tzinfo=timezone.utc))
INDEXES = {
    "ai_runs_by_created_at": "(tenant_id, created_at)",
    "ai_runs_by_card": "(tenant_id, card_id)",
}
STEPS = [f"u{n}" for n in range(1, 9)]
#: The card read last by the detector: (confidence, output) of its eight runs.
#: One is a structural skip the detector leaves out; of the other seven, four
#: are low (one by NULL, one by NaN), two abstained, and five are either.
BURST = [
    (0.9, {"abstained": False}),
    (0.1, {"abstained": False}),
    (0.2, {"abstained": True}),
    (float("nan"), {"abstained": False}),
    (None, {"abstained": False}),
    (0.8, {"abstained": True}),
    (0.7, {"abstained": False}),
    (0.0, {"abstained": True, "failure_kind": NO_INPUT_KIND}),
]
BURST_COUNTS = {"total_runs": 7, "low_confidence_runs": 4, "abstained_runs": 2,
                "collapsed_runs": 5, "min_confidence_observed": 0.1}


def _nodes(plan: dict):
    yield plan
    for child in plan.get("Plans", ()):
        yield from _nodes(child)


class AiRunsReadIndexesPgTest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        env = mock.patch.dict(os.environ, {
            "SPINE_DATABASE_URL": db_util.DSN, "SPINE_TENANT_ID": A,
            "SPINE_SESSION_SECRET": "fictional-0173-plan-witness"})
        env.start()
        cls.addClassCleanup(env.stop)
        cls.admin = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.admin.close)
        cls._load()

    @classmethod
    def _load(cls):
        """A year of cards on two campuses, eight runs a card, in time order."""
        provider, model = cls.admin.execute(
            "SELECT provider, model_id FROM spine.ai_model_prices "
            "ORDER BY ratified_at DESC, price_id DESC LIMIT 1").fetchone()
        cls.card, report = str(uuid.uuid4()), str(uuid.uuid4())
        runs = []
        for hours in range(365 * 24, 0, -8):          # 1,095 cards for campus A
            for tenant in (A, B) if hours % 24 == 0 else (A,):
                card = str(uuid.uuid4())
                for n, step in enumerate(STEPS):
                    runs.append((
                        tenant, card, step, provider if n % 2 else None, model,
                        0.8, {"abstained": False, "labels": ["water_leak"]},
                        2000 + n, 200 + n, [],
                        NOW - timedelta(hours=hours) + timedelta(seconds=4 * n)))
        other = str(uuid.uuid4())
        for tenant, card, refs in ((B, other, []),
                                   (A, cls.card, [f"report:{report}"])):
            for n, (confidence, output) in enumerate(BURST):
                runs.append((tenant, card, STEPS[n], provider, model, confidence,
                             output, 1000, 100, refs,
                             NOW - timedelta(minutes=14 - n)))
        cls.runs = runs
        cur = cls.admin.cursor()
        cur.execute("INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                    "VALUES (%s, 'fictional-plan-b', 'Fictional Plan B College', true)", (B,))
        for tenant in (A, B):
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant,))
            mine = [r for r in runs if r[0] == tenant]
            cur.executemany("INSERT INTO spine.cards (tenant_id, card_id) VALUES (%s, %s)",
                            sorted({r[:2] for r in mine}))
        cur.execute("SELECT set_config('app.tenant_id', %s, false)", (A,))
        cur.execute(
            "INSERT INTO spine.reports (report_id, tenant_id, card_id, source_channel, "
            "verification_tier, content_text, provenance, intake_priority) VALUES "
            "(%s, %s, %s, 'member_web', 'unverified', 'the north stair light is out', "
            "'{}', 'normal')", (report, A, cls.card))
        with cur.copy("COPY spine.ai_runs (tenant_id, card_id, step, provider, model_id, "
                      "confidence, output, tokens_in, tokens_out, source_refs, created_at, "
                      "model_version, prompt_hash, input_refs) FROM STDIN") as copy:
            for r in runs:
                copy.write_row((*r[:6], json.dumps(r[6]), r[7], r[8], json.dumps(r[9]),
                                r[10], "fictional-v1", b"\x01" * 32, "[]"))
        cur.execute("ANALYZE spine.ai_runs")
        cur.execute("ANALYZE spine.cards")

    def _app(self):
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        conn.execute("SELECT set_config('app.tenant_id', %s, false)", (A,))
        conn.execute("SET ROLE spine_app")
        self.assertEqual(
            conn.execute("SELECT current_user::text, rolsuper, rolbypassrls "
                         "FROM pg_roles WHERE rolname = current_user").fetchone(),
            ("spine_app", False, False))
        return conn

    def _planned(self, relation: str, read):
        """Run `read`; return its answer and, for the one statement it sent that
        names `relation`, the role it ran as, how it scanned ai_runs, how many
        of its rows it visited, and the indexes it used."""
        seen = []
        real = psycopg.Cursor.execute

        def execute(cur, query, params=None, **kw):
            if isinstance(query, str) and f"FROM {relation}" in query:
                probe = cur.connection.cursor()
                real(probe, "SELECT current_user::text")
                role = probe.fetchone()[0]
                real(probe, "EXPLAIN (ANALYZE, TIMING OFF, FORMAT JSON) " + query, params)
                seen.append((role, probe.fetchone()[0][0]["Plan"]))
            return real(cur, query, params, **kw)

        with mock.patch.object(psycopg.Cursor, "execute", execute):
            answer = read()
        self.assertEqual(len(seen), 1, f"expected one read of {relation}")
        role, plan = seen[0]
        nodes = list(_nodes(plan))
        over = [n for n in nodes if n.get("Relation Name") == "ai_runs"]
        self.assertTrue(over, "the plan never reaches spine.ai_runs")
        visited = sum((n["Actual Rows"] + n.get("Rows Removed by Filter", 0))
                      * n["Actual Loops"] for n in over)
        return (answer, role, [n["Node Type"] for n in over], visited,
                {n["Index Name"] for n in nodes if "Index Name" in n})

    def _reads(self):
        """{name: (answer, role, scans of ai_runs, rows visited, indexes used)}"""
        conn = self._app()

        def detector():
            out = sweep_harm_risk_pages(conn, tenant_id=A, now=NOW)
            self.assertNotIn("model_confidence_collapse", out["detector_errors"])
            return conn.execute(
                "SELECT metrics FROM spine.harm_risk_episodes WHERE tenant_id = %s AND "
                "signal_kind = 'model_confidence_collapse' AND resolved_at IS NULL",
                (A,)).fetchone()[0]

        http = TestClient(app)
        # the seat migration 0092 seeds on the fictional campus
        self.assertEqual(http.post("/api/console/session/login", json={
            "handle": "dean-rivera", "password": "meridian-sandbox"}).status_code, 200)

        def evidence():
            got = http.get(f"/api/console/cards/{self.card}/evidence")
            self.assertEqual(got.status_code, 200, got.text)
            return got.json()

        return {
            "detector": self._planned("spine.ai_runs", detector),
            "spend": self._planned("spine.ai_runs",
                                   lambda: month_spend(conn, tenant_id=A, now=NOW)),
            "evidence": self._planned("console.card_evidence", evidence),
        }

    def _month_total(self) -> Decimal:
        """Campus A's November, priced here from the generated rows."""
        pair = self.admin.execute(
            "SELECT (value->>'usd_per_mtok_in')::numeric, (value->>'usd_per_mtok_out')::numeric "
            "FROM spine.send_policy WHERE policy_key = 'ai_spend_ceiling'").fetchone()
        ratified = self.admin.execute(
            "SELECT usd_per_mtok_in, usd_per_mtok_out FROM spine.ai_model_prices "
            "ORDER BY ratified_at DESC, price_id DESC LIMIT 1").fetchone()
        total = Decimal(0)
        for r in self.runs:
            if r[0] == A and MONTH[0] <= r[10] < MONTH[1]:
                rate_in, rate_out = ratified if r[3] else pair
                total += (r[7] * rate_in + r[8] * rate_out) / 1_000_000
        return total

    def test_the_three_reads_use_the_indexes_and_answer_the_same_without_them(self):
        self.assertEqual(self.admin.execute(
            "SELECT relrowsecurity, relforcerowsecurity FROM pg_class "
            "WHERE oid = 'spine.ai_runs'::regclass").fetchone(), (True, True))
        uses = {"detector": ("spine_app", "ai_runs_by_created_at"),
                "spend": ("spine_app", "ai_runs_by_created_at"),
                "evidence": ("spine_console_reader", "ai_runs_by_card")}

        indexed = self._reads()
        for name, (role, index) in uses.items():
            with self.subTest(read=name):
                _, ran_as, scans, _, used = indexed[name]
                self.assertEqual(ran_as, role)
                self.assertNotIn("Seq Scan", scans,
                                 f"{name} reads every run ever written: {scans}")
                self.assertIn(index, used)

        with self.subTest("the answers"):
            metrics = indexed["detector"][0]
            self.assertEqual({k: metrics[k] for k in BURST_COUNTS}, BURST_COUNTS)
            self.assertEqual(indexed["spend"][0].amount_usd, float(self._month_total()))
            rows = indexed["evidence"][0]
            self.assertEqual([r["step"] for r in rows], STEPS)
            self.assertEqual([r["claim"] for r in rows], [o for _, o in BURST])
            self.assertFalse(any(r["evidence_withheld"] for r in rows))

        with self.subTest("without the indexes"):
            for index, columns in INDEXES.items():
                row = self.admin.execute(
                    "SELECT indexdef FROM pg_indexes WHERE schemaname = 'spine' "
                    "AND tablename = 'ai_runs' AND indexname = %s", (index,)).fetchone()
                self.assertIsNotNone(row, f"{index} is missing")
                self.assertTrue(row[0].endswith(columns), row[0])
                self.admin.execute(f"DROP INDEX spine.{index}")
            bare = self._reads()
            campus = sum(r[0] == A for r in self.runs)
            for name in uses:
                self.assertGreaterEqual(bare[name][3], campus, name)
                self.assertLess(indexed[name][3], campus / 5, name)
                self.assertEqual(bare[name][0], indexed[name][0], name)


if __name__ == "__main__":
    unittest.main()
