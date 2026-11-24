"""THE COMPLETION WALK, ATTACKED (#640): `EveryStepItsBreakFirstRun`, moved here
unchanged. The attack was one module of 106 tests that ran about 29 minutes,
and both hosted runners deal whole modules: it filled one suite job past its
30-minute limit and one oracle shard past its 1,800-second cap. Its classes
now sit in 10 modules, `test_completion_walk_attack.py` and
`test_completion_walk_attack_b.py` to `_j.py`, moved unchanged; what they
share, and the whole attack's description, is in `walk_attack_case.py`.
"""
import os
import pathlib
import shutil
import unittest
from unittest import mock

from packages.spine import appeal, worker
from packages.spine.api import console_api
from packages.spine.api import receipt_door as door
from packages.spine.notify import send
from packages.spine.tests.walk_attack_case import (
    walk_under, during, Breaks, _swap_words,
    _holds_no_longer_calls_its_route, _read_notices,
    _draft_without_its_place, _consent, _stop_not_heard, _issue_correction,
    _apology_to_everyone, _confirm, _confirm_without_an_attempt, _ack_page,
    _page_answered_by_another_seat, _answer, _answer_written_then_refused,
    _pending, _nothing_carried_on, _door_read, _receipt_read_without_its_mac,
    _render_body, _typed_line_undone, _always_green)


class EveryStepItsBreakFirstRun(Breaks, unittest.TestCase):
    """Run one: seventeen breaks, each on for its own step only, so none
    spreads into another's step (0z's is in the standing intake worker's
    own process, which only step 0z starts)."""

    BREAKS = {
        "0s": "a screen calls a route the app does not take",
        "1.1": "her page does not say her report was received",
        "1.2": "her page does not say who has her report",
        "1.3a": "the draft she reads does not name the place",
        "1.5 / 5.1": "the resident who said STOP was texted",
        "5.3": "the apology reached someone the correction did not name",
        "1.6": "in the register's words, that the fix held",
        "2.3": "a texted card's handoff was confirmed before any human",
        "2.4": "names someone other than the on-call who answered it",
        "3": "her page in a second process is not the page the first serves",
        "4": "her page does not lead with her contest held by a named human",
        "8c": "'understood': 0",
        "7": "GREEN: always green",
        "R1": "a stranger opened her page",
        "R3a": "the typed line is not in the words she would approve",
        "4b": "and her contest is answered: it was written",
        "0z": "her queue row still holds her words or her contact",
    }
    SPREAD = {
        # 1.5's break: the resident who said STOP was texted card A's
        # notice, so no follow-up for her opens on it, and 5.2's check
        # that the read lists the follow-ups the walk caused fails
        "5.2": "1.5's break: no follow-up for the STOP resident on card A's "
               "notice",
        # R3a's break: the typed line never reached the words, so R3 has
        # nothing of R3a's to approve
        "R3": "R3a's break: R3a left no changed words",
        # 4b's break: a seat she contests answered her contest of B, so no
        # seat took it over and there is nothing left to answer
        "4b.2": "4b's break: her contest of B was answered by a seat she "
                "contests before any seat took it over",
    }

    @classmethod
    def setUpClass(cls):
        consent = during(("1.2", "1.5 / 5.1"), _stop_not_heard, _consent)
        green = _always_green()
        cls.addClassCleanup(shutil.rmtree, os.path.dirname(green), True)
        cls.run_ = walk_under(_swap_words({
            "1.1": [(door, "DRAFTS", "received", "We could not find your "
                     "report. Make a new report.")],
            "1.2": [(door, "SEATED", "routed", "Your report about {place} "
                     "was closed by {owner role}.")],
            "1.6": [(door, "SEATED", "closed_verified", "Your report about "
                     "{place} is closed. The fix did not hold.")],
            "4": [(appeal, "HELD", None, "You said this was wrong.")],
        }) + [
            mock.patch.object(pathlib.Path, "read_text",
                              _holds_no_longer_calls_its_route),
            mock.patch.object(console_api, "read_notices", during(
                "1.3a", _draft_without_its_place, _read_notices)),
            mock.patch.object(send, "_consent_why", consent),
            mock.patch.object(console_api, "issue_correction", during(
                "5.3", _apology_to_everyone, _issue_correction)),
            mock.patch.object(console_api, "confirm_handoff", during(
                "2.3", _confirm_without_an_attempt, _confirm)),
            mock.patch.object(console_api, "acknowledge_page", during(
                "2.4", _page_answered_by_another_seat, _ack_page)),
            mock.patch.object(console_api, "answer_appeal", during(
                "4b", _answer_written_then_refused, _answer)),
            mock.patch.object(worker, "_pending_cards", during(
                "8c", _nothing_carried_on, _pending)),
            mock.patch.object(door, "read", during(
                "R1", _receipt_read_without_its_mac, _door_read)),
            mock.patch.object(console_api, "render_body", during(
                "R3a", _typed_line_undone, _render_body)),
        ], attrs={"child_env": {"WALK_BREAK": "3,0z"},
                  "verifier": green})

    def test_0s_a_screen_that_no_longer_calls_its_route(self):
        self.assertBroke("0s")

    def test_1_1_her_page_does_not_say_her_report_was_received(self):
        self.assertBroke("1.1")

    def test_1_2_her_page_names_the_role_in_wrong_words(self):
        self.assertBroke("1.2")

    def test_1_3a_the_draft_she_reads_names_no_place(self):
        self.assertBroke("1.3a")

    def test_1_5_a_stop_not_heard(self):
        self.assertBroke("1.5 / 5.1")

    def test_5_3_an_apology_to_someone_not_harmed(self):
        self.assertBroke("5.3")

    def test_1_6_her_page_says_the_fix_held_in_wrong_words(self):
        self.assertBroke("1.6")

    def test_2_3_a_handoff_confirmed_before_any_attempt(self):
        self.assertBroke("2.3")

    def test_2_4_a_page_recorded_as_answered_by_another_seat(self):
        self.assertBroke("2.4")

    def test_3_a_second_process_that_does_not_read_her_status(self):
        self.assertBroke("3")

    def test_4_her_contest_shown_as_held_by_no_one(self):
        self.assertBroke("4")

    def test_8c_a_worker_that_carries_nothing_on_after_the_restart(self):
        self.assertBroke("8c")

    def test_7_a_verifier_that_always_says_green(self):
        self.assertBroke("7")

    def test_R1_a_receipt_door_that_checks_no_mac(self):
        self.assertBroke("R1")

    def test_R3a_a_typed_line_answered_and_never_written(self):
        self.assertBroke("R3a")

    def test_4b_an_answer_refused_and_written(self):
        self.assertBroke("4b")

    def test_0z_a_queue_row_finished_with_her_words_left_in_it(self):
        self.assertBroke("0z")


if __name__ == "__main__":
    unittest.main()
