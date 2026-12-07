"""Attack on #1281, round 3: an ASCII `UTC-hh:mm` zone, and three more doors into the round-1 class.

1. `UTC-05:00` written with the ASCII hyphen-minus is read as the key `utc-05` (a dotted
   name may hold `-`, and `key` is tried before `annotation`). A contradictory zone is
   then dropped: `2026-08-14T02:15:00+00:00 UTC-05:00` claims `02:15:00Z` with `invalid`
   false, while the same field with `+05:00` or the Unicode minus sets `invalid`. The
   README says a contradictory zone sets `invalid`.
2. An unsupported label with no value of its own opens no list: in `via: , member_web`
   and `via / member_web`, `member_web` is recorded as the field's claim.
3. A supported label that binds a value it cannot read ends the list: in
   `via: member_sms, channel: (via), member_web`, `member_web` is recorded.
4. A word glued to an unclosed quote is a claim (`member_web"via`), while the same word
   glued to a closed quote is not (`member_web"via"`, the change's own rule).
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

CONTRADICTORY_ASCII_ZONES = (
    "2026-08-14T02:15:00+00:00 UTC-05:00",
    "2026-08-14T02:15:00-05:00 UTC-04:00",
    'received: "2026-08-14T02:15:00Z" UTC-05:00',
    'channel: member_sms, received: "2026-08-14T02:15:00Z" UTC-05:00',
)
ASCII_NEGATIVE_ZONES = CONTRADICTORY_ASCII_ZONES + (
    "2026-08-14T02:15:00Z UTC-05:00",
    'received: "2026-08-14T02:15:00" UTC-05:00',
)

LISTED_UNDER_AN_UNSUPPORTED_LABEL = (
    "via: , member_web",
    "via: / member_web",
    "via / member_web",
    f"via: , {LATEST}",
    "via: member_sms :, campus_email",
    "via: member_sms, channel: (via), member_web",
    'via: member_sms, "received" "channel", member_web',
    f"via: {LATER}, 'at' 'channel', {LATEST}",
    'member_web"via',
    "member_web'via",
)


class AsciiNegativeZone(unittest.TestCase):
    def test_an_ascii_minus_zone_reads_as_the_unicode_minus_one_does(self):
        for answer in ASCII_NEGATIVE_ZONES:
            with self.subTest(answer=answer):
                self.assertEqual(u7_receipt.recognize(answer, CHANNELS),
                                 u7_receipt.recognize(answer.replace("UTC-", "UTC−"), CHANNELS))

    def test_a_contradictory_ascii_minus_zone_sets_invalid(self):
        for answer in CONTRADICTORY_ASCII_ZONES:
            with self.subTest(answer=answer):
                observed = u7_receipt.recognize(answer, CHANNELS)
                if answer in CONTRADICTORY_ASCII_ZONES[:2]:
                    self.assertEqual(observed, NO_CLAIM)
                else:
                    self.assertIs(observed["invalid"], True)


class UnsupportedListDoors(unittest.TestCase):
    def test_items_listed_under_an_unsupported_label_supply_no_claim(self):
        for listed in LISTED_UNDER_AN_UNSUPPORTED_LABEL:
            with self.subTest(listed=listed):
                self.assertEqual(u7_receipt.recognize(listed, CHANNELS), NO_CLAIM)
                self.assertEqual(u7_receipt.recognize(f"{KNOWN}, {listed}", CHANNELS), KNOWN_ONLY)

    def test_the_same_inside_a_json_clock(self):
        clock = f"{STAMP}, via: {LATER}, 'at' 'channel', {LATEST}"
        answer = '{"channel": "member_sms", "received": "' + clock + '"}'
        self.assertEqual(u7_receipt.recognize(answer, CHANNELS), KNOWN_ONLY)


class ThroughTheRun(unittest.TestCase):
    setUp = first_round.ReceiptReview.setUp
    run_case = first_round.ReceiptReview.run_case
    observed = first_round.ReceiptReview.observed

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)

    def test_the_recorded_observation_keeps_only_what_the_field_says(self):
        known_only = {"coverage": "partial", "channels": ["member_sms"],
                      "instants": [acquisition.STAMP], "invalid": False}
        for answer, expected in (
            ('channel: member_sms, received: "2026-08-14T02:15:00Z" UTC-05:00',
             {"coverage": "complete", "channels": ["member_sms"], "instants": [acquisition.STAMP], "invalid": True}),
            (f"{KNOWN}, via: , member_web", known_only),
            (f"{KNOWN}, via: member_sms, channel: (via), member_web", known_only),
        ):
            with self.subTest(answer=answer):
                self.assertEqual(self.observed(answer), expected)


if __name__ == "__main__":
    unittest.main()
