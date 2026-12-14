"""A quoted channel value stays a value when its spelling is also a field name."""
import unittest

from packages.spine.tests import db_util, test_review_773_receipt as first_round
from packages.spine.tests import test_tranche_u7_acquisition as acquisition


class QuotedChannelValue(unittest.TestCase):
    setUp = first_round.ReceiptReview.setUp
    run_case = first_round.ReceiptReview.run_case
    observed = first_round.ReceiptReview.observed

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)

    def test_channel_treats_quoted_reserved_words_as_supplied_values(self):
        clock = "received " + acquisition.STAMP
        for value in ("member_sms", "via", "at", "received"):
            valid_channel = value == "member_sms"
            expected = {
                "channels": [value] if valid_channel else [],
                "instants": [acquisition.STAMP],
                "invalid": not valid_channel,
                "coverage": "complete",
            }
            for delimiter in (": ", " "):
                channel = f'channel{delimiter}"{value}"'
                for pair in ((channel, clock), (clock, channel)):
                    answer = ", ".join(pair)
                    with self.subTest(answer=answer):
                        self.assertEqual(self.observed(answer), expected)
