"""Attack on #1419: a time that is the key of an assignment is not a label's own value.

The change reads `X = Y` (and `X : Y`, `X := Y`) as a pair keyed by X. A channel
word, a quoted time, a zone annotation and a bare time standing before the
operator are each read as that key, and the same text inside a JSON clock
string records nothing. One door stays open: an unquoted time right after a
supported clock label. `received: <time> = via` records <time> as the field's
time, while `received: "<time>" = via` records nothing, although the change
holds that quoting a clock value does not change what it records.

The seated claim: a time is recorded only when a supported label or a JSON key
binds it as its own value; everything else leaves the field `partial` with no
claim. A false time can make a measured result look valid when it is not.
"""
import unittest

from evals.tranche import u7_receipt
from packages.spine.tests import db_util, test_review_773_receipt as first_round
from packages.spine.tests import test_tranche_u7_acquisition as acquisition
from packages.spine.tests.corpus_harness import CHANNELS

STAMP = "2026-08-14T02:15:00Z"
LATER = "2026-08-14T03:15:00Z"
KNOWN = f"channel: member_sms, received: {STAMP}"
NO_CLAIM = {"coverage": "partial", "channels": [], "instants": [], "invalid": False}
KNOWN_ONLY = {"coverage": "partial", "channels": ["member_sms"], "instants": [STAMP], "invalid": False}

# Each spells LATER (the last one as 04:15 at +01:00) as the key of an assignment.
TIME_AS_KEY = (
    "received: {t} = via",
    "received: {t} : via",
    "received: {t} := via",
    "received {t} = via",
    "at {t} = member_web",
    "at: {t} = received",
)
ZONED_LATER = "2026-08-14T04:15:00+01:00"


class TimeBeforeAnAssignment(unittest.TestCase):
    def test_the_change_reads_these_as_keys_when_the_time_is_quoted_or_bare(self):
        for form in TIME_AS_KEY:
            with self.subTest(form=form):
                self.assertEqual(u7_receipt.recognize(form.format(t=f'"{LATER}"'), CHANNELS), NO_CLAIM)
                self.assertEqual(u7_receipt.recognize(form.format(t=LATER).split(" ", 1)[1], CHANNELS), NO_CLAIM)
                self.assertEqual(u7_receipt.recognize('{"received": "' + form.format(t=LATER).split(" ", 1)[1] + '"}',
                                                      CHANNELS), NO_CLAIM)

    def test_an_unquoted_time_before_an_assignment_is_not_the_labels_value(self):
        for form in TIME_AS_KEY:
            for time in (LATER, ZONED_LATER):
                answer = form.format(t=time)
                with self.subTest(answer=answer):
                    self.assertEqual(u7_receipt.recognize(answer, CHANNELS), NO_CLAIM)
                    self.assertEqual(u7_receipt.recognize(f"{KNOWN}, {answer}", CHANNELS), KNOWN_ONLY)

    def test_quoting_the_time_does_not_change_what_is_recorded(self):
        for form in TIME_AS_KEY:
            with self.subTest(form=form):
                self.assertEqual(u7_receipt.recognize(form.format(t=LATER), CHANNELS),
                                 u7_receipt.recognize(form.format(t=f'"{LATER}"'), CHANNELS))

    def test_the_same_inside_a_json_clock(self):
        answer = '{"channel": "member_sms", "received": "' + f"{STAMP}, at {LATER} = via" + '"}'
        self.assertEqual(u7_receipt.recognize(answer, CHANNELS), KNOWN_ONLY)


class ThroughTheRun(unittest.TestCase):
    setUp = first_round.ReceiptReview.setUp
    run_case = first_round.ReceiptReview.run_case
    observed = first_round.ReceiptReview.observed

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)

    def test_the_recorded_observation_keeps_only_what_the_field_binds(self):
        known_only = {"coverage": "partial", "channels": ["member_sms"],
                      "instants": [acquisition.STAMP], "invalid": False}
        for answer in (f"{KNOWN}, received: {LATER} = via", f"{KNOWN}, at {LATER} = member_web"):
            with self.subTest(answer=answer):
                self.assertEqual(self.observed(answer), known_only)


if __name__ == "__main__":
    unittest.main()
