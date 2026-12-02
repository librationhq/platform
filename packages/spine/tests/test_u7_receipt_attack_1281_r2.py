"""Attack on #1281, round 2: a label spelled with no value of its own ends an unsupported list.

The round-2 cure keeps the unlabeled values after an unsupported label (`via`)
bound to it until the next supported label or key. A supported spelling that
binds nothing counts as that next label: a quoted or bare `channel`, `source`,
`source_channel`, `at` or `received` followed by a separator. The list ends
there, and the items after it are recorded as the field's own channel and time
claims. So `via: "member_sms", "channel", "member_web"`, three values listed
under `via`, is observed as claiming `member_web`.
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
NO_CLAIM = {"coverage": "partial", "channels": [], "instants": [], "invalid": False}
KNOWN_ONLY = {"coverage": "partial", "channels": ["member_sms"], "instants": [STAMP], "invalid": False}

LISTED_PAST_AN_EMPTY_LABEL = (
    'via: "member_sms", "channel", "member_web"',
    "via: member_sms, 'source', member_web",
    'via: member_sms, " Channel ", member_web',
    "via: member_sms, channel, member_web",
    "via: member_sms / source_channel / member_web",
    f'via: "{LATER}", "at", "{LATEST}"',
    f"via: {LATER}, 'received', {LATEST}",
    f"via: {LATER} / at / {LATEST}",
)


class EmptyLabelInsideAnUnsupportedList(unittest.TestCase):
    def test_a_label_spelling_with_no_value_does_not_release_the_list(self):
        for listed in LISTED_PAST_AN_EMPTY_LABEL:
            with self.subTest(listed=listed):
                self.assertEqual(u7_receipt.recognize(listed, CHANNELS), NO_CLAIM)
                for answer, expected in ((f"{KNOWN}, {listed}", KNOWN_ONLY),
                                         (f"member_sms received {STAMP} {listed}", {**KNOWN_ONLY, "channels": []})):
                    self.assertEqual(u7_receipt.recognize(answer, CHANNELS), expected, answer)

    def test_the_same_list_inside_a_json_clock(self):
        clock = f"{STAMP}, via: {LATER}, 'at', {LATEST}"
        answer = '{"channel": "member_sms", "received": "' + clock + '"}'
        self.assertEqual(u7_receipt.recognize(answer, CHANNELS), KNOWN_ONLY)


class EmptyLabelInsideAnUnsupportedListThroughTheRun(unittest.TestCase):
    setUp = first_round.ReceiptReview.setUp
    run_case = first_round.ReceiptReview.run_case
    observed = first_round.ReceiptReview.observed

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)

    def test_the_recorded_observation_keeps_only_the_fields_known_claims(self):
        for listed in ('via: "member_sms", "channel", "member_web"', f'via: "{LATER}", "at", "{LATEST}"'):
            answer = f"{KNOWN}, {listed}"
            with self.subTest(answer=answer):
                self.assertEqual(self.observed(answer), {
                    "coverage": "partial", "channels": ["member_sms"],
                    "instants": [acquisition.STAMP], "invalid": False,
                })


if __name__ == "__main__":
    unittest.main()
