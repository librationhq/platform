"""THE COMPLETION WALK, ATTACKED (#640): `EveryStepItsBreakThirdRun`, moved here
unchanged. The attack was one module of 106 tests that ran about 29 minutes,
and both hosted runners deal whole modules: it filled one suite job past its
30-minute limit and one oracle shard past its 1,800-second cap. Its classes
now sit in 10 modules, `test_completion_walk_attack.py` and
`test_completion_walk_attack_b.py` to `_j.py`, moved unchanged; what they
share, and the whole attack's description, is in `walk_attack_case.py`.
"""
import unittest
from unittest import mock

from packages.spine import worker
from packages.spine import page_delivery
from packages.spine.api import console_api
from packages.spine.api import session
from packages.spine.tests.walk_attack_case import (
    walk_under, during, Breaks, _pending, _verify, _signature_not_checked,
    _page_to_nobody, _understanding_left_behind, _read_stale, _open_appeals,
    _b_contest_not_listed)


class EveryStepItsBreakThirdRun(Breaks, unittest.TestCase):
    """Run three: the breaks whose failure spreads widest, kept apart from
    every step the first two runs' breaks name."""

    BREAKS = {
        "R2": "!= 401",
        "2.4": "no emergency_handoff page on card B or C reached",
        "8": "'understood': 0",
        "8x": "no open clock at the desk",
        "4b.1": "not enough values to unpack",
    }
    SPREAD = {
        # R2's break: the forged session approved card A's notice before
        # its approver, and what follows on card A cannot run as walked
        "1.5 / 5.1": "R2's break: card A's notice was already approved",
        "5.3": "R2's break, through 1.5: no first text to correct",
        "1.6": "R2's break, through 5.3: the notice was never ended as "
               "walked",
        "3": "R2's break, through 1.6: her page never says the fix held",
        "7": "R2's break, through 5.3: no correction on card A",
        # 8's break: card D was left in understanding
        "8b": "8's break: card D has no notice",
        "8c": "8's break: card D was left behind",
        "5.2a": "8's break: card D has no notice",
        "5.2": "8's break: the notices the walk caused moved",
        # 8x's break: no open clock
        "R5a": "8x's break: no open clock to resolve",
        "R5": "8x's break, through R5a",
        "1.5b": "8x's break: it stops before card B's draft is recorded",
        # 4b.1's break
        "4b": "4b.1's break: her contest was never listed",
        # (#640 with #651: the step after 4b, which answers her contest)
        "4b.2": "4b.1's break, through 4b: her contest was never listed, "
                "so no seat took it over",
    }

    @classmethod
    def setUpClass(cls):
        cls.run_ = walk_under([
            mock.patch.object(session, "_verify_token", during(
                "R2", _signature_not_checked, _verify)),
            mock.patch.object(page_delivery, "_attempt", _page_to_nobody()),
            mock.patch.object(worker, "_pending_cards", during(
                "8", _understanding_left_behind, _pending)),
            mock.patch.object(console_api, "read_stale_tasks", during(
                "8x", lambda conn, **kw: [], _read_stale)),
            mock.patch.object(console_api, "open_appeals", during(
                "4b.1", _b_contest_not_listed, _open_appeals)),
        ])

    def test_R2_a_session_whose_signature_is_not_checked(self):
        self.assertBroke("R2")

    def test_2_4_a_page_sent_to_nobody(self):
        self.assertBroke("2.4")

    def test_8_a_card_left_in_understanding_never_taken(self):
        self.assertBroke("8")

    def test_8x_no_open_clock_at_the_desk(self):
        self.assertBroke("8x")

    def test_4b_1_her_contest_not_listed(self):
        self.assertBroke("4b.1")


if __name__ == "__main__":
    unittest.main()
