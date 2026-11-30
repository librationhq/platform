"""THE COMPLETION WALK, ATTACKED (#640): `EveryStepAnotherBreakSecondRun`, moved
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
from packages.spine import page_delivery
from packages.spine.api import app as api
from packages.spine.api import console_api
from packages.spine.tests.walk_attack_case import (
    walk_under, during, Breaks, _reconcile, _resolve, _submit, _read_notices,
    _confirm, _page_to_nobody, _open_appeals, _contest_held_by_no_one,
    _terminal, _no_terminal, _confirm_calls, _first_confirm_not_written,
    _reconcile_dropping_answers, _read_in_8x, _b_draft_read_as_approved,
    _resolve_calls, _repeat_applied_again, _typed_line_read_away,
    _queued_with_other_words, _beat, _beat_beside_a_reader_connection,
    _derive_unreached, _clocks_end_hands_nobody)
from packages.spine.notify import restore_reach


class EveryStepAnotherBreakSecondRun(Breaks, unittest.TestCase):
    """Part four, run two: the new breaks whose failure spreads into later
    steps, kept apart from run one's steps and run three's."""

    BREAKS = {
        "1.6": "('resolved', 'verified_resolved', 'protect_complete')",
        "2.3": "!= 'handoff_confirmed'",
        "6": "the on-call was not paged once",
        "8b": "found and not found did not part",
        "8x": "card B holds no draft",
        "R5a": "a repeat of one act was applied again",
        "R3a": "the typed line is not in the words she would approve",
        "0z.1": "is not waiting in the queue",
        "0 (end)": "were not the application's own login",
        # (in this run because, with her contest held by no seat, 4c has no
        # seat to answer as: a spread run one cannot have)
        "4": "no seat holds it",
        # (#483) EX1's promise itself, broken while 5.2a's beats run the
        # sweep: the read and its STOP precondition stay sound, so 5.2 fails
        # on its promise and on nothing before it
        "5.2": "'dispatch_expired' not found in",
    }
    #: R5's non-promise break is R5a's: its observations are R5a's, and
    #: with none left it must print FAILED inside its mark, never NOT BUILT
    MARKED = {"R5"}
    SPREAD = {
        "R5": "R5a's break: R5a left nothing (R5's own non-promise break, "
              "asserted to print FAILED inside its mark)",
        "R3": "R3a's break: R3a left no changed words",
        "1.5b": "8x's break: card B's draft was never recorded",
        "0z": "0z.1's break: her report was queued under other words",
        "4c": "4's break: her contest is held by no seat, so no seat "
              "answers it",
        # (#640 with #651) 2.3's and 6's breaks change card B's history:
        # the approver's handoff on B is answered and never written (2.3),
        # and step 6 stops before the on-call answers B's escalation page
        # and before the approver is handed B's work. The on-call then has
        # no act on B, so the product routes her contest of B to it, truly,
        # and the walk's "nobody holds it" fails.
        "4b.1": "2.3's and 6's breaks: the on-call never acted on card B, "
                "so her contest of B is routed to it",
        "4b": "2.3's and 6's breaks, through 4b.1: her contest of B is "
              "held by the on-call",
        "4b.2": "2.3's and 6's breaks, through 4b: no seat took her contest "
                "of B over",
    }

    @classmethod
    def setUpClass(cls):
        _confirm_calls.clear()
        _resolve_calls.clear()
        _read_in_8x.clear()
        cls.run_ = walk_under([
            mock.patch.object(worker, "_terminal", during(
                "1.6", _no_terminal, _terminal)),
            mock.patch.object(console_api, "confirm_handoff", during(
                "2.3", _first_confirm_not_written, _confirm)),
            mock.patch.object(page_delivery, "_attempt", _page_to_nobody(
                "6")),
            mock.patch.object(worker, "beat", during(
                "6", _beat_beside_a_reader_connection, _beat)),
            mock.patch.object(worker, "reconcile_ambiguous", during(
                "8b", _reconcile_dropping_answers, _reconcile)),
            mock.patch.object(console_api, "read_notices", during(
                "8x", _b_draft_read_as_approved, during(
                    "R3a", _typed_line_read_away, _read_notices))),
            mock.patch.object(console_api, "resolve_stale_task", during(
                "R5a", _repeat_applied_again, _resolve)),
            mock.patch.object(api, "submit_report", during(
                "0z.1", _queued_with_other_words, _submit)),
            mock.patch.object(console_api, "open_appeals", during(
                "4", _contest_held_by_no_one, _open_appeals)),
            mock.patch.object(restore_reach, "derive_unreached", during(
                "5.2a", _clocks_end_hands_nobody, _derive_unreached)),
        ])

    def test_1_6_the_terminal_never_resolves(self):
        self.assertBroke("1.6")

    def test_2_3_a_confirmation_never_written(self):
        self.assertBroke("2.3")

    def test_6_the_page_to_nobody(self):
        self.assertBroke("6")

    def test_8b_the_found_send_treated_as_lost(self):
        self.assertBroke("8b")

    def test_8x_card_b_draft_read_as_approved(self):
        self.assertBroke("8x")

    def test_R5a_the_repeat_answered_as_taken(self):
        self.assertBroke("R5a")

    def test_R5_without_R5a_prints_failed_inside_its_mark(self):
        state = self.run_.states.get("R5", "")
        self.assertTrue(state.startswith("FAILED (inside the mark of #619"),
                        f"R5 printed {state!r}")

    def test_R3a_the_typed_line_read_away(self):
        self.assertBroke("R3a")

    def test_0z_1_queued_with_other_words(self):
        self.assertBroke("0z.1")

    def test_0_end_a_reader_connection_the_worker_opened(self):
        self.assertBroke("0 (end)")

    def test_4_her_contest_held_by_no_one(self):
        self.assertBroke("4")

    def test_5_2_the_clocks_end_hands_nobody_to_a_human(self):
        self.assertBroke("5.2")


if __name__ == "__main__":
    unittest.main()
