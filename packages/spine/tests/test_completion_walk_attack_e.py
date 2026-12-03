"""THE COMPLETION WALK, ATTACKED (#640): `EveryStepAnotherBreakThirdRun`, moved
here unchanged. The attack was one module of 106 tests that ran about 29
minutes, and both hosted runners deal whole modules: it filled one suite job
past its 30-minute limit and one oracle shard past its 1,800-second cap. Its
classes now sit in 10 modules, `test_completion_walk_attack.py` and
`test_completion_walk_attack_b.py` to `_j.py`, moved unchanged; what they
share, and the whole attack's description, is in `walk_attack_case.py`.
"""
import unittest
from unittest import mock

from packages.spine import appeal, worker
from packages.spine.api import console_api
from packages.spine.api import session
from packages.spine.tests.walk_attack_case import (
    walk_under, during, Breaks, _swap_words, _ack_page, _open_dispatch,
    _lane_names_another_assignee, _beat, _resolve_operator,
    _a_seat_of_another_campus_taken, _ack_not_written,
    _beat_hiding_a_dead_connection)


class EveryStepAnotherBreakThirdRun(Breaks, unittest.TestCase):
    """Part four, run three: the new breaks whose failure spreads widest."""

    BREAKS = {
        "R2": "!= 401",
        # (in this run because it fails before the acknowledgment, so 1.6
        # cannot attest: a spread run three already has from R2)
        "1.4": "!= 'r-okafor'",
        "2.4": "the lane still waits on an answered page",
        "8": "OperationalError not raised",
        # (#640 with #651: the step that answers her contest of B. Its one
        # break sits here because every other run breaks a step 4b.2
        # follows, which spreads into it: run one's 4b, run two's 2.1 and 6,
        # run three's 4b.1; part four's run one's 4b, run two's 2.3 and 6)
        "4b.2": "her page does not show the answer the seat that holds her "
                "contest gave",
    }
    SPREAD = {
        # R2's break: a seat of another campus approved card A's notice
        # before its approver, and what follows on card A cannot run as
        # walked
        "1.5 / 5.1": "R2's break: card A's notice was already approved",
        "5.3": "R2's break, through 1.5: no first text to correct",
        "3": "R2's break, through 1.5 and 1.6: her page never says the fix "
             "held",
        # 1.4's break: the step fails before the assignee acknowledges
        "1.6": "1.4's break: card A's work was never acknowledged, so the "
               "fix cannot be attested",
        # 8's break: the worker's connection is left cut and never
        # reconnected, so every later beat fails
        "8b": "8's break: card D was never carried on, so it has no notice",
        "8c": "8's break: card D was left behind",
        "7": "8's break: the beat before the export fails on the cut "
             "connection",
        "8x": "8's break: its beat fails on the cut connection",
        "R5a": "8's break, through 8x: no open clock recorded",
        "R5": "8's break, through 8x and R5a",
        "R3a": "8's break, through 8x: card E never drafted",
        "R3": "8's break, through 8x and R3a",
        "1.5b": "8's break, through 8x: card B's draft never recorded",
        "5.2a": "8's break, through 8b: D has no notice",
        "5.2": "8's break, through 8b and 5.2a",
        "0z": "8's break: its beat fails on the cut connection",
    }

    @classmethod
    def setUpClass(cls):
        cls.run_ = walk_under(_swap_words({
            # 4b.2: her page shows another answer than the one the seat
            # gave (#635, part two: ~~"covered" told as "should have been
            # covered"~~: "the handling was wrong" told in the two strings
            # of "the handling stands", so her page says "right" where the
            # seat said "wrong")
            "4b.2": [(appeal, name, appeal.HANDLING_WAS_WRONG,
                      getattr(appeal, name)[appeal.HANDLING_STANDS])
                     for name in ("OUTCOME_WORDS", "WHY_NOT")],
        }) + [
            mock.patch.object(session, "_resolve_operator", during(
                "R2", _a_seat_of_another_campus_taken, _resolve_operator)),
            mock.patch.object(console_api, "open_dispatch", during(
                "1.4", _lane_names_another_assignee, _open_dispatch)),
            mock.patch.object(console_api, "acknowledge_page", during(
                "2.4", _ack_not_written, _ack_page)),
            mock.patch.object(worker, "beat", during(
                "8", _beat_hiding_a_dead_connection, _beat)),
        ])

    def test_R2_a_seat_of_another_campus_taken(self):
        self.assertBroke("R2")

    def test_1_4_the_lane_names_another_assignee(self):
        self.assertBroke("1.4")

    def test_2_4_an_answer_to_a_page_never_written(self):
        self.assertBroke("2.4")

    def test_8_a_beat_hiding_a_dead_connection(self):
        self.assertBroke("8")

    def test_4b_2_her_page_shows_another_answer_than_the_one_given(self):
        self.assertBroke("4b.2")


if __name__ == "__main__":
    unittest.main()
