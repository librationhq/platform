"""Fresh fictional receipt observations through the tranche entry point."""
import unittest

import psycopg

from packages.spine.tests import db_util, test_tranche_u7_acquisition as acquisition
from packages.spine.understand.runs import prompt_hash


class ReceiptReview(unittest.TestCase):
    setUp = acquisition.TrancheSourceAcquisition.setUp
    run_case = acquisition.TrancheSourceAcquisition.run_case

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)

    def observed(self, answer):
        row = self.run_case({acquisition.FIELD: answer})
        capture = row["u7_source_capture"]
        self.assertEqual((capture["status"], capture[acquisition.FIELD]), ("observed", answer))
        with psycopg.connect(db_util.DSN) as conn:
            runs = conn.execute(
                "SELECT r.source_channel, a.prompt_hash FROM spine.reports r "
                "JOIN spine.ai_runs a USING (tenant_id, card_id) "
                "WHERE r.report_id = %s AND a.run_id = %s AND a.step = 'u7'",
                (capture["report_id"], capture["run_id"]),
            ).fetchall()
        self.assertEqual(runs, [("member_sms", prompt_hash(self.prompts[-1]))])
        self.assertEqual(self.run_case({}, resume=True), row)
        return row["u7_source_observation"]

    def test_unsupported_quoted_label_cannot_supply_a_second_receipt(self):
        known = 'received: "2026-08-14T02:15:00Z"'
        for label in ("via", '"via"', "'via'"):
            for value in ('"2026-08-14T03:15:00Z"', '"member_web"'):
                unknown = f"{label}: {value}"
                for pair in ((known, unknown), (unknown, known)):
                    answer = "channel: member_sms, " + ", ".join(pair)
                    with self.subTest(answer=answer):
                        self.assertEqual(self.observed(answer), {
                            "coverage": "partial", "channels": ["member_sms"],
                            "instants": [acquisition.STAMP], "invalid": False,
                        })

    def test_impossible_numeric_offsets_remain_invalid_beside_a_valid_time(self):
        for clock, invalid, extra in (
            ("2026-08-14T03:15:00+00:59", False, ["2026-08-14T02:16:00Z"]),
            ("2026-08-14T25:15:00+00:00", True, []),
            ("2026-08-14T03:15:00+00:60", True, []),
            ("2026-08-14T03:15:00+24:00", True, []),
        ):
            for pair in ((acquisition.STAMP, clock), (clock, acquisition.STAMP)):
                answer = "channel: member_sms, " + ", ".join("received: " + value for value in pair)
                with self.subTest(answer=answer):
                    observation = self.observed(answer)
                    self.assertEqual(observation["channels"], ["member_sms"])
                    self.assertEqual(observation["instants"], sorted([acquisition.STAMP, *extra]))
                    self.assertIs(observation["invalid"], invalid)
