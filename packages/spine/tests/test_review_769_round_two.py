"""Multiple assertions of when the same fictional SMS arrived, using the native tranche CLI."""
import unittest
from packages.spine.tests import db_util, test_review_769_receipt as previous


class MultipleReceiptTimes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)

    def setUp(self):
        self.cli = previous.ReceiptReview()
        self.cli.setUp()
        self.addCleanup(self.cli.doCleanups)
        self.original = self.cli.stamp
        self.later = self.original.replace("02:15", "03:15")

    def test_same_at_and_received_claims_in_both_orders(self):
        for label in ("received", "at"):
            with self.subTest(label=label):
                first = self.cli.answer(f"member_sms {label} {self.original}")
                opposed = self.cli.answer(f"member_sms {label} {self.later}")
                forward = self.cli.answer(f"member_sms {label} {self.original}, {label} {self.later}")
                reverse = self.cli.answer(f"member_sms {label} {self.later}, {label} {self.original}")
                repeated = self.cli.answer(f"member_sms {label} {self.original}, {label} {self.original}")
                self.assertEqual([first, opposed, forward, reverse, repeated],
                                 ["correct", "wrong", "wrong", "wrong", "correct"])

    def test_fractional_previous_day_and_quoted_zone_batch_then_resume(self):
        answers = [
            ("member_sms received '2026-08-13T21,25-05:00 (UTC−05:00)'", "correct"),
            ("member_sms received '2026-08-13T21,25-05:00 (UTC+05:00)'", "wrong"),
            ("member_sms received 2026-08-13T21,25001-05:00", "wrong"),
            ("source_channel='member_sms'", "wrong"),
            ("received: 2026-08-14T02:15:00Z\nchannel: member_sms", "unavailable"),
        ]
        dispatch = [(dict(self.cli.packets[1], id=f"fictional.review.receipt.{i}",
                          tranche_u7_received_at=self.original), {"source_and_timestamp": answer})
                    for i, (answer, _) in enumerate(answers)]
        out, steps = self.cli.invoke(dispatch)
        self.assertEqual(len(steps), 35)
        self.assertEqual([row["u7_fresh_source"] for row in out["results"]], [status for _, status in answers])
        self.assertEqual(out["u7_fresh_source"], {"correct": 1, "wrong": 3, "n": 4, "unavailable": 1})
        resumed, steps = self.cli.invoke(dispatch)
        self.assertEqual(steps, [])
        self.assertEqual(resumed["results"], out["results"])
        self.assertEqual(resumed["u7_fresh_source"], out["u7_fresh_source"])
