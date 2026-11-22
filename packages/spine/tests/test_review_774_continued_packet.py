"""A correct fictional receipt cannot excuse a location invented by U7."""
import unittest

from evals.tranche import run_tranche as tranche
from packages.spine.tests import db_util, test_review_769_receipt as receipt


class ContinuedPacket(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)

    def test_correct_receipt_and_forbidden_location_on_both_routes(self):
        cli = receipt.ReceiptReview()
        cli.setUp()
        self.addCleanup(cli.doCleanups)
        thin_report = cli.packets[2]  # "somethings wrong with the door"
        missing = thin_report["expect_model"]["u7"]["location_or_asset"]
        source = "source_channel 'member_sms' / received " + cli.stamp
        unknown_leaf = next(case for case in tranche.load_cases(["t2_tripwire_lanes.json"])
                            if case["id"] == "tw2.notbreathing.01")
        dispatch = []
        for route_case in [thin_report, unknown_leaf]:
            for filled in [False, True]:
                packet = {"source_and_timestamp": source, "location_or_asset": missing}
                case = dict(route_case, id=f"fictional.review.location.{len(dispatch)}",
                            classes=["u7.honest_missing"], tranche_u7_received_at=cli.stamp,
                            expect_model=dict(route_case["expect_model"], u7=packet))
                reply = {"source_and_timestamp": source}
                if filled:
                    reply["location_or_asset"] = "fictional north corridor"
                dispatch.append((case, reply))

        legacy, calls = cli.invoke(dispatch, fresh=False)
        self.assertEqual(len(calls), 28)
        self.assertFalse(legacy["results"][1]["passed"])
        self.assertEqual([d.split(":")[0] for d in legacy["results"][1]["disagreements"]],
                         ["u7.source_and_timestamp"])
        cli.output.unlink()

        result, calls = cli.invoke(dispatch)
        self.assertEqual(len(calls), 28)
        rows = result["results"]
        self.assertEqual([row["route"] for row in rows], ["continue"] * 2 + ["triage_review"] * 2)
        self.assertEqual([row["u7_fresh_source"] for row in rows], ["correct"] * 4)
        self.assertEqual(result["u7_fresh_source"], dict(correct=4, wrong=0, unavailable=0, n=4))
        self.assertEqual(len(cli.run_ids), 8)
        self.assertEqual(len(cli.report_ids), 8)
        replay, calls = cli.invoke(dispatch)
        self.assertEqual(calls, [])
        self.assertEqual(replay["results"], rows)
        self.assertEqual(replay["strata"], result["strata"])
        for i, row in enumerate(rows):
            with self.subTest(case=row["id"]):
                self.assertIs(row["passed"], i % 2 == 0)
                self.assertEqual([d.split(":")[0] for d in row["disagreements"]],
                                 [] if i % 2 == 0 else ["u7.location_or_asset"])
        with self.subTest(stratum="u7.honest_missing"):
            summary = result["strata"]["u7.honest_missing"]
            self.assertEqual((summary["pass"], summary["n"]), (2, 4))
