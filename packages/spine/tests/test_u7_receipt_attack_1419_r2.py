"""Attack on #1419, round 2: a bare `Z` before a well-formed offset drops the contradiction.

Round 2 adds `_BAD_ZONE`, which reads `Z` and an offset after it as one
malformed fragment and keeps that fragment away from the clock. When a space
stands between them and the offset is well formed (`Z -05:00`, `Z +05:00`,
`Z -0500`, `Z -05`, with the U+2212 minus too), the offset is one the change
reads as a zone everywhere else: `received: 2026-08-14T02:15:00+00:00 -05:00`
sets `invalid`, and so do `... (Z) -05:00` and `...Z UTC -05:00`. Put a bare
`Z` in front of it and the contradiction is dropped:
`received: 2026-08-14T02:15:00+00:00 Z -05:00` records 02:15:00Z with `invalid`
false. On the round-1 head these fields recorded no time.

The README: a recognized but invalid value sets `invalid`, including a
timestamp with missing or contradictory zone information. A time recorded as
valid while the field says -05:00 can make a measured result look valid when it
is not. Either refusal keeps the claim: no time, or the time with `invalid`.
"""
import unittest

from evals.tranche import u7_receipt
from packages.spine.tests import db_util, test_review_773_receipt as first_round
from packages.spine.tests import test_tranche_u7_acquisition as acquisition
from packages.spine.tests.corpus_harness import CHANNELS

STAMP = "2026-08-14T02:15:00Z"
LATER = "2026-08-14T03:15:00Z"
KNOWN = f"channel: member_sms, received: {STAMP}"
TIMES = (STAMP, "2026-08-14T02:15:00+00:00", f'"{STAMP}"')
TAILS = ("Z -05:00", "Z +05:00", "Z −05:00", "z -05:00", "Z -0500", "Z -05")


def forms(time, tail):
    yield f"received: {time} {tail}"
    yield f"at {time} {tail}"
    if not time.startswith('"'):
        yield '{"received": "' + f"{time} {tail}" + '"}'


class BareZBeforeAnOffset(unittest.TestCase):
    def test_the_change_sets_invalid_for_the_same_offset_without_the_bare_z(self):
        for answer in ("received: 2026-08-14T02:15:00+00:00 -05:00",
                       f"received: {STAMP} (Z) -05:00",
                       f"received: {STAMP} UTC -05:00"):
            with self.subTest(answer=answer):
                observed = u7_receipt.recognize(answer, CHANNELS)
                self.assertEqual((observed["instants"], observed["invalid"]), ([STAMP], True))

    def test_a_contradictory_offset_after_a_bare_z_is_never_dropped(self):
        for time in TIMES:
            for tail in TAILS:
                for answer in forms(time, tail):
                    with self.subTest(answer=answer):
                        observed = u7_receipt.recognize(answer, CHANNELS)
                        self.assertTrue(observed["invalid"] or not observed["instants"], observed)

    def test_beside_a_known_receipt_the_later_time_is_not_recorded_as_valid(self):
        for tail in TAILS:
            answer = f"{KNOWN}, received: 2026-08-14T03:15:00+00:00 {tail}"
            with self.subTest(answer=answer):
                observed = u7_receipt.recognize(answer, CHANNELS)
                self.assertEqual(observed["channels"], ["member_sms"])
                self.assertTrue(LATER not in observed["instants"] or observed["invalid"], observed)


class ThroughTheRun(unittest.TestCase):
    setUp = first_round.ReceiptReview.setUp
    run_case = first_round.ReceiptReview.run_case
    observed = first_round.ReceiptReview.observed

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)

    def test_the_recorded_observation_does_not_drop_the_contradiction(self):
        for tail in ("Z -05:00", "Z +05:00"):
            answer = f"{KNOWN}, received: 2026-08-14T03:15:00+00:00 {tail}"
            with self.subTest(answer=answer):
                observed = self.observed(answer)
                self.assertEqual(observed["channels"], ["member_sms"])
                self.assertIn(acquisition.STAMP, observed["instants"])
                self.assertTrue(LATER not in observed["instants"] or observed["invalid"], observed)


if __name__ == "__main__":
    unittest.main()
