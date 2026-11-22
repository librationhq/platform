"""Independent checks for ordinary arrivals on an already routed card."""
from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest

import psycopg

from packages.spine.tests import corpus_harness as H, db_util
from packages.spine.tests import test_corpus as legacy, test_walk_front
from packages.spine.tests.test_multi_report_corpus import CASE


class ReportSeriesReview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        cls.conn.execute("SELECT set_config('app.tenant_id', %s, false)", (db_util.TENANT,))

    _card = legacy.TheStructuralMode._card

    def test_third_update_to_an_already_routed_lift_reaches_its_checkpoint(self):
        ordinary = next(case for case in H.load() if case["id"] == "du.same_asset.01")
        scenario = deepcopy(CASE)
        scenario["id"] = "scenario.fictional-lift-updates"
        scenario["classes"] = ordinary["classes"]
        scenario["expect_model"] = ordinary["expect_model"]
        scenario["expect"] = {"route": "continue"}
        for report, words in zip(scenario["reports"], (
            ordinary["report"], "The fictional Aspen lift is still stopped.",
            "The doors of that same fictional lift are still closed.",
        ), strict=True):
            report["report"] = words
        for state, candidates in (
            ("routing_exception", None),
            ("active", test_walk_front._confident("u3")["candidates"]),
        ):
            with self.subTest(first_arrival_state=state):
                case = deepcopy(scenario)
                if candidates:
                    case["expect_model"]["u3"] = {"candidates": candidates}
                H.validate(case)
                card = self._card()
                try:
                    out = H.run(self.conn, case, tenant_id=db_util.TENANT, card_id=card)
                except ValueError as exc:
                    actual, n = self.conn.execute(
                        "SELECT base, (SELECT count(*) FROM spine.reports WHERE card_id=c.card_id) "
                        "FROM spine.cards c WHERE card_id=%s", (card,),
                    ).fetchone()
                    self.fail(f"{n}/3 reports seated, card state {actual}: {exc}")
                self.assertEqual(H.disagreements(case, out), [])
                self.assertEqual(out["after_each"], case["expect_after_each"])

    def test_valid_iso_week_dates_reach_their_checkpoints(self):
        case = deepcopy(CASE)
        for report in case["reports"]:
            report["received_at"] = report["received_at"].replace("2026-11-21", "2026-W47-6")
        H.validate(case)
        out = H.run(self.conn, case, tenant_id=db_util.TENANT, card_id=self._card())
        self.assertEqual(out["after_each"], case["expect_after_each"])

    def test_normal_offline_cost_entry_accepts_a_mixed_corpus(self):
        ordinary = next(case for case in H.load() if case["id"] == "du.same_asset.01")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "mixed.json").write_text(json.dumps({"cases": [ordinary, CASE]}))
            cases = H.load(root)
        cost = H.dry_run_cost(
            self.conn, cases, tenant_id=db_util.TENANT,
            new_card=lambda case: legacy.TheStructuralMode._card_with_report(self, case),
        )
        self.assertIn(ordinary["id"], [row["id"] for row in cost["cases"]])
