"""THE COMPLETION WALK, ATTACKED (#640): `EveryStepItsBreakSecondRun`, moved
here unchanged. The attack was one module of 106 tests that ran about 29
minutes, and both hosted runners deal whole modules: it filled one suite job
past its 30-minute limit and one oracle shard past its 1,800-second cap. Its
classes now sit in 10 modules, `test_completion_walk_attack.py` and
`test_completion_walk_attack_b.py` to `_j.py`, moved unchanged; what they
share, and the whole attack's description, is in `walk_attack_case.py`.
"""
import unittest
from unittest import mock

from packages.spine import worker
from packages.spine.api import console_api
from packages.spine.intake import damper
from packages.spine.intake import intake
from packages.spine.tests.walk_attack_case import (
    walk_under, during, Breaks, _ack_assignment, _real_verdicts,
    _hold_not_placed, _assign, _a_clock_that_never_runs_out, _fold,
    _fold_stops_part_way, _expire, _nothing_expires, _ack_not_written)


class EveryStepItsBreakSecondRun(Breaks, unittest.TestCase):
    """Run two: the breaks whose failure spreads into later steps that run
    one's breaks name (so they cannot share it), and step 8c under a CRASH
    in place of the clean restart, which must still walk."""

    BREAKS = {
        "1.4": "the lane still waits on an acknowledged assignment",
        # the web door's flag is read from the card's hold itself
        # (api/app.py submit_report: overlay == 'engaged'), so a hold not
        # placed shows first as the flag gone
        "2.1": "the door does not tell danger words from others",
        "6": "one-minute clock runs out in",
        "7": "card A's record is not all folded",
        # (#483: ~~"'expired'"~~: since EX1 a row still in flight at the
        # apology's own expiry ends it `dispatch_expired`; with nothing
        # expiring it stays `dispatching`, the falsified assertion)
        "5.2a": "'dispatching' != 'dispatch_expired'",
        "0z.1": "the burst never queued a report",
    }
    SPREAD = {
        "2.3": "2.1's break: card B was never held, so its handoff cannot "
               "be confirmed",
        "1.6": "1.4's break: card A's work was never acknowledged, so the "
               "fix cannot be attested",
        "3": "1.4's break, through 1.6: no closed words to read again",
        "0z": "0z.1's break: no report was queued",
        "0 (end)": "0z.1's break, through 0z: the intake worker never ran",
        # (#483) 5.2 reads the follow-ups the apology's clock-ended dispatch
        # leaves; with nothing expiring the dispatch never ends, so nobody
        # is owed under `dispatch_expired`
        "5.2": "5.2a's break: the apology's dispatch never ended, so no "
               "follow-up opens under dispatch_expired",
        # (#640 with #651) 2.1's and 6's breaks change card B's history:
        # B is never held, so the approver's handoff on B is refused (2.3);
        # step 6 stops before the on-call answers B's escalation page and
        # before the approver is handed B's work. The on-call then has no
        # act on B, so the product routes her contest of B to it, truly,
        # and the walk's "nobody holds it" fails.
        "4b.1": "2.1's and 6's breaks: the on-call never acted on card B, "
                "so her contest of B is routed to it",
        "4b": "2.1's and 6's breaks, through 4b.1: her contest of B is "
              "held by the on-call",
        "4b.2": "2.1's and 6's breaks, through 4b: no seat took her contest "
                "of B over",
    }

    @classmethod
    def setUpClass(cls):
        cls.run_ = walk_under([
            mock.patch.object(console_api, "acknowledge_assignment", during(
                "1.4", _ack_not_written, _ack_assignment)),
            mock.patch.object(intake, "_verdicts", during(
                "2.1", _hold_not_placed, _real_verdicts)),
            mock.patch.object(console_api, "assign_card", during(
                "6", _a_clock_that_never_runs_out, _assign)),
            mock.patch.object(worker, "fold_staging", during(
                ("4", "6", "8", "8b", "8c", "7"), _fold_stops_part_way,
                _fold)),
            mock.patch.object(worker, "_expire", during(
                "5.2a", _nothing_expires, _expire)),
            mock.patch.dict(damper.ADMISSION,
                            {"unverified_per_window": 10 ** 6}),
            mock.patch.dict(damper.BURST, {"identical_tolerance": 10 ** 6}),
        ], attrs={"restart": "crash"})

    def test_1_4_an_acknowledgment_answered_and_never_written(self):
        self.assertBroke("1.4")

    def test_2_1_a_hold_not_placed(self):
        self.assertBroke("2.1")

    def test_6_a_clock_that_never_runs_out(self):
        self.assertBroke("6")

    def test_7_a_fold_that_stops_part_way(self):
        self.assertBroke("7")

    def test_5_2a_a_notice_that_never_expires(self):
        self.assertBroke("5.2a")

    def test_0z_1_a_burst_that_never_queues(self):
        self.assertBroke("0z.1")

    def test_8c_under_a_crash_the_worker_still_carries_on(self):
        # the walk's 8c, on `restart = "crash"`, asserts the crash itself:
        # the postmaster lived and the crash recovery discarded the
        # server's statistics; and then everything 8c claims
        self.assertEqual(self.run_.states.get("8c"), "WALKED",
                         f"step 8c under a crash: {self.run_.why.get('8c')}")


if __name__ == "__main__":
    unittest.main()
