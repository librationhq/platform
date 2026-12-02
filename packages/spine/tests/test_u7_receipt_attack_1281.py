"""Attack on #1281: a value listed under an unsupported label is not a receipt claim.

`recognize` binds exactly one value to a label it does not support (`via`,
`utc`, a dotted or indexed key, a channel word used as a key). The items that
follow in the same list, after a comma, a slash or a space, are then read as
claims of their own. So a field that names its channel and its time, and lists
other channels or times only under `via`, is recorded as also claiming those.
The pairing below is the same as the change's own spoof tests: a known receipt
beside an unsupported field must keep exactly the known claims.
"""
import unittest

from evals.tranche import u7_receipt
from packages.spine.tests import db_util, test_review_773_receipt as first_round
from packages.spine.tests import test_tranche_u7_acquisition as acquisition
from packages.spine.tests.corpus_harness import CHANNELS

STAMP = "2026-08-14T02:15:00Z"
LATER = "2026-08-14T03:15:00Z"
LATEST = "2026-08-14T04:15:00Z"
KNOWN = f"channel: member_sms, received: {STAMP}"

LISTED_UNDER_AN_UNSUPPORTED_LABEL = (
    "via: member_sms, member_web",
    "via: member_sms / member_web",
    "via member_sms member_web",
    'via: "member_sms", "member_web"',
    "'via': member_sms, member_web",
    "via.channel: member_sms, member_web",
    "utc: member_sms, member_web",
    "member_web: member_sms, member_web",
    "via coordinator_relay, campus_email",
    f"via: {LATER}, {LATEST}",
    f"via {LATER} {LATEST}",
    f'via: "{LATER}", "{LATEST}"',
)


class UnsupportedLabelList(unittest.TestCase):
    def test_items_listed_under_an_unsupported_label_supply_no_claim(self):
        for listed in LISTED_UNDER_AN_UNSUPPORTED_LABEL:
            with self.subTest(listed=listed):
                self.assertEqual(u7_receipt.recognize(listed, CHANNELS), {
                    "coverage": "partial", "channels": [], "instants": [], "invalid": False,
                })
                for answer, channels in ((f"{KNOWN}, {listed}", ["member_sms"]),
                                         (f"member_sms received {STAMP} {listed}", [])):
                    self.assertEqual(u7_receipt.recognize(answer, CHANNELS), {
                        "coverage": "partial", "channels": channels,
                        "instants": [STAMP], "invalid": False,
                    }, answer)


class UnsupportedLabelListThroughTheRun(unittest.TestCase):
    setUp = first_round.ReceiptReview.setUp
    run_case = first_round.ReceiptReview.run_case
    observed = first_round.ReceiptReview.observed

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)

    def test_the_recorded_observation_keeps_only_the_fields_known_claims(self):
        for listed in ("via: member_sms, member_web", f"via: {LATER}, {LATEST}"):
            answer = f"{KNOWN}, {listed}"
            with self.subTest(answer=answer):
                self.assertEqual(self.observed(answer), {
                    "coverage": "partial", "channels": ["member_sms"],
                    "instants": [acquisition.STAMP], "invalid": False,
                })


if __name__ == "__main__":
    unittest.main()
