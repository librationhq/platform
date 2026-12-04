"""An unread receipt and a packet rejected by U7 have different case outcomes."""
import unittest

import psycopg

from evals.tranche import run_tranche as tranche
from packages.spine.tests import db_util, test_review_769_receipt as receipt


class TriagePacketAbstention(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)

    def test_rejected_packet_remains_a_case_failure_on_the_expected_route(self):
        cli = receipt.ReceiptReview()
        cli.setUp()
        self.addCleanup(cli.doCleanups)
        # The unknown U2 leaf routes all three to triage, including the good packet.
        base = next(case for case in tranche.load_cases(["t2_tripwire_lanes.json"])
                    if case["id"] == "tw2.notbreathing.01")
        oracle = dict(base["expect_model"], u7={"source_and_timestamp": None})
        base = dict(base, expect_model=oracle, tranche_u7_received_at=cli.stamp)
        correct = {"source_and_timestamp": "channel: member_sms, received: " + cli.stamp}
        replies = [correct, {}, dict(correct, priority="high")]
        dispatch = [(dict(base, id=f"fictional.review.triage.{i}"), reply)
                    for i, reply in enumerate(replies)]
        legacy, calls = cli.invoke(dispatch, fresh=False)
        self.assertEqual(len(calls), 21)
        rejection = legacy["results"][-1]["disagreements"]
        self.assertEqual(len(rejection), 1)
        self.assertIn("ABSTAINED (invalid_output)", rejection[0])
        self.assertIs(legacy["results"][-1]["passed"], False)
        cli.output.unlink()

        scored, calls = cli.invoke(dispatch)
        self.assertEqual(len(calls), 21)
        rows = scored["results"]
        self.assertEqual([r["route"] for r in rows], ["triage_review"] * 3)
        self.assertEqual([r["u7_fresh_source"] for r in rows],
                         ["correct", "unavailable", "unavailable"])
        self.assertEqual([r["u7_source_capture"]["reason"] for r in rows[1:]],
                         ["missing_field", "no_accepted_u7"])
        self.assertEqual(scored["u7_fresh_source"], dict(n=1, correct=1, wrong=0, unavailable=2))
        with psycopg.connect(db_util.DSN) as conn:
            counts = conn.execute(
                "SELECT count(*), count(*) FILTER (WHERE output->>'abstained'='true' "
                "AND output->>'cause'='invalid_output') FROM spine.ai_runs "
                "WHERE step='u7' AND model_id='corpus-scripted'").fetchone()
        self.assertEqual(counts, (6, 2))
        replay, calls = cli.invoke(dispatch)
        self.assertEqual(calls, [])
        self.assertEqual(replay["results"], rows)
        self.assertEqual(replay["strata"], scored["strata"])

        with self.subTest(check="whole-packet abstention"):
            self.assertEqual(rows[-1]["disagreements"], rejection)
        with self.subTest(check="case outcomes"):
            self.assertEqual([r["passed"] for r in rows], [True, None, False])
        for stratum in base["classes"]:
            with self.subTest(stratum=stratum):
                values = scored["strata"][stratum]
                self.assertEqual((values["pass"], values["n"], values["unavailable"]), (1, 2, 1))
