"""THE COMPLETION WALK, ATTACKED (#640): `EveryStepAnotherBreakFirstRun`, moved
here unchanged. The attack was one module of 106 tests that ran about 29
minutes, and both hosted runners deal whole modules: it filled one suite job
past its 30-minute limit and one oracle shard past its 1,800-second cap. Its
classes now sit in 10 modules, `test_completion_walk_attack.py` and
`test_completion_walk_attack_b.py` to `_j.py`, moved unchanged; what they
share, and the whole attack's description, is in `walk_attack_case.py`.
"""
import os
import pathlib
import shutil
import unittest
from unittest import mock

from packages.spine import appeal, worker
from packages.spine.api import app as api
from packages.spine.api import console_api
from packages.spine.api import receipt_door as door
from packages.spine.console import queue as console_queue
from packages.spine.tests import walk_case as case
from packages.spine.tests.walk_attack_case import (
    walk_under, during, Breaks, _approve, _read_escalations, _submit,
    _swap_words, _read_notices, _issue_correction, _answer, _create_on_spine,
    _approve_posts_as_put, _seen_reports, _receipt_opens_nothing_then_hers,
    _role, _another_role, _draft_to_three, _assume, _queue_as_the_app_login,
    _refused_read_as_accepted, _apology_to_the_stopped, _read_holds,
    _holds_read_calm, RECEIVED_FIRST, _export_card,
    _export_without_her_contest, _answer_left_off_her_page,
    _filed_with_other_words, _approval_recorded_as_the_dispatcher,
    _approval_not_written, _answer_not_written, _in_flight_read_as_done,
    _follow_ups_under_another_member, _dispatch, _old_text_sent_again,
    _a_floor_dropped)


class EveryStepAnotherBreakFirstRun(Breaks, unittest.TestCase):
    """Part four, run one: a new break for each step whose failure spreads
    into no other step this run breaks (marked steps broken NOT on their
    promise, each printing FAILED inside its mark)."""

    # (#482: ~~"0": "schemas it can create in"~~: step 0's break has a walk of
    # its own, `TheAppLoginMayCreateInSpine` below)
    BREAKS = {
        "0s": "a screen calls a route the app does not take",
        "1.1": "404 != 200",
        "1.2": "her page does not say who has her report",
        "1.3a": "the draft is not addressed to the people who use",
        "1.3": "the queue's view was read as another role",
        "R1": "another report's receipt opened her report",
        "1.5 / 5.1": "!= {'gateway_accepted': 2, 'failed': 1",
        "5.3": "the apology did not reach the person harmed",
        "2.1": "the card is not held",
        "2.2": "the reply's first sentence does not name 911",
        "3": "her page in a second process is not the page the first serves",
        # the published verifier itself refuses an export missing an event
        "7": "RED [chain]",
        "R4": "did not make exactly one report",
        "R3": "the notice's approval names",
        "1.5b": "and the notice is still a draft: nothing was written",
        "4c": "her page does not show the answer given",
        # (#640 with #651: ~~"her page does not show her contest held"~~:
        # nobody holds her contest of B, so the break swaps the words for
        # a contest nobody holds)
        "4b.1": "her page does not show her contest unheld",
        "4b": "and her contest is still open: nothing was written",
        "5.2a": "no row was still in flight",
        "5.2": "does not list the follow-ups the walk caused",
        "0z": "her queue row still holds her words or her contact",
        "F": "the floors' file names",
        "8c": "the restart sent to a phone of the case",
    }
    #: (#640 with #651: ~~"4b"~~: no longer marked)
    #: (#482: ~~"1.3"~~: 1.3 walks under the Fold, #464's cure)
    MARKED = {"R4", "R3", "1.5b", "4c", "5.2", "F"}
    SPREAD = {
        # 4b's break: the first answer by a seat she contests was answered
        # and never written, so the step stops before any seat takes her
        # contest of B over
        "4b.2": "4b's break: no seat took her contest of B over",
    }

    @classmethod
    def setUpClass(cls):
        _seen_reports.clear()
        floors = _a_floor_dropped()
        cls.addClassCleanup(shutil.rmtree, os.path.dirname(floors), True)
        cls.run_ = walk_under(_swap_words({
            # (#640 with #651: ~~(appeal, "HELD", None, "You said this was
            # wrong.")~~: her page now says, of a contest nobody holds, that
            # a named human holds it)
            "4b.1": [(appeal, "UNHELD", None, "You said this was wrong. A "
                      "named human holds that.")],
        }, after={"4c": _answer_left_off_her_page}) + [
            mock.patch.object(pathlib.Path, "read_text", _approve_posts_as_put),
            mock.patch.object(door, "read", _receipt_opens_nothing_then_hers),
            mock.patch.object(door, "_role", during("1.2", _another_role,
                                                    _role)),
            mock.patch.object(console_api, "read_notices", during(
                ("1.3a",), _draft_to_three, during(
                    ("1.5 / 5.1",), _refused_read_as_accepted, during(
                        ("5.2a",), _in_flight_read_as_done,
                        _read_notices)))),
            mock.patch.object(console_queue, "_assume_reader", during(
                "1.3", _queue_as_the_app_login, _assume)),
            mock.patch.object(console_api, "issue_correction", during(
                "5.3", _apology_to_the_stopped, _issue_correction)),
            mock.patch.object(console_api, "read_holds", during(
                "2.1", _holds_read_calm, _read_holds)),
            mock.patch.object(api, "SMS_EMERGENCY_REDIRECT", RECEIVED_FIRST),
            mock.patch.object(console_api, "export_card", during(
                "7", _export_without_her_contest, _export_card)),
            mock.patch.object(api, "submit_report", during(
                "R4", _filed_with_other_words, _submit)),
            mock.patch.object(console_api, "record_approval", during(
                "R3", _approval_recorded_as_the_dispatcher, during(
                    "1.5b", _approval_not_written, _approve))),
            mock.patch.object(console_api, "answer_appeal", during(
                "4b", _answer_not_written, _answer)),
            mock.patch.object(console_api, "read_escalations", during(
                "5.2", _follow_ups_under_another_member, _read_escalations)),
            mock.patch.object(worker, "_dispatch", during(
                "8c", _old_text_sent_again, _dispatch)),
            mock.patch.object(case, "FLOORS", floors),
        ],
            attrs={"child_env": {"WALK_BREAK": "3-unavailable,0z-contact"}})

    def test_0s_a_call_sent_with_a_method_the_route_does_not_take(self):
        self.assertBroke("0s")

    def test_1_1_her_receipt_opens_nothing(self):
        self.assertBroke("1.1")

    def test_1_2_her_page_names_a_role_that_does_not_have_it(self):
        self.assertBroke("1.2")

    def test_1_3a_the_draft_addressed_to_three(self):
        self.assertBroke("1.3a")

    def test_1_3_the_queue_read_as_the_app_login(self):
        self.assertBroke("1.3")

    def test_R1_another_reports_receipt_opens_hers(self):
        self.assertBroke("R1")

    def test_1_5_a_refused_send_read_as_accepted(self):
        self.assertBroke("1.5 / 5.1")

    def test_5_3_the_apology_addressed_to_the_stopped(self):
        self.assertBroke("5.3")

    def test_2_1_the_holds_read_calm(self):
        self.assertBroke("2.1")

    def test_2_2_received_before_911(self):
        self.assertBroke("2.2")

    def test_3_her_status_unavailable_in_a_second_process(self):
        self.assertBroke("3")

    def test_7_the_export_without_her_contest(self):
        self.assertBroke("7")

    def test_R4_filed_with_other_words(self):
        self.assertBroke("R4")

    def test_R3_approval_recorded_as_the_dispatcher(self):
        self.assertBroke("R3")

    def test_1_5b_approval_answered_never_written(self):
        self.assertBroke("1.5b")

    def test_4c_her_page_drops_the_answer(self):
        self.assertBroke("4c")

    def test_4b_1_her_page_shows_her_contest_held_by_no_one(self):
        self.assertBroke("4b.1")

    def test_4b_an_answer_answered_never_written(self):
        self.assertBroke("4b")

    def test_5_2a_nothing_read_in_flight(self):
        self.assertBroke("5.2a")

    def test_5_2_follow_ups_under_another_member(self):
        self.assertBroke("5.2")

    def test_0z_her_contact_kept_on_the_done_row(self):
        self.assertBroke("0z")

    def test_F_a_floor_dropped(self):
        self.assertBroke("F")

    def test_8c_an_old_text_sent_again_after_the_restart(self):
        self.assertBroke("8c")


class TheAppLoginMayCreateInSpine(unittest.TestCase):
    """Part four's break of step 0, in a walk of its own (#482): the Fold's
    admission refuses every socket of a login that may CREATE in spine, so
    the product serves nothing and no other step can be broken beside it
    (~~one run with the other breaks~~). Step 0 must still name it, and
    every step the product serves must fail."""

    @classmethod
    def setUpClass(cls):
        cls.run_ = walk_under([], seed=_create_on_spine)

    def test_0_the_app_login_may_create_in_spine(self):
        state = self.run_.states.get("0", "")
        self.assertTrue(state.startswith("FAILED"),
                        f"step 0 printed {state!r} under its break")
        self.assertIn("schemas it can create in", self.run_.tb.get("0", ""),
                      f"step 0 failed, but not on the assertion its break "
                      f"falsifies: {self.run_.why.get('0')!r}")

    def test_nothing_walks_on_a_product_that_refuses_to_serve(self):
        # the two steps that ask nothing of the product (0s parses the
        # screens' source; F runs the floors' program) print as on a sound
        # walk; every step the product serves FAILED
        apart = {"0s": "WALKED", "F": "NOT BUILT #461"}
        walked = {step: state for step, state in self.run_.states.items()
                  if step not in apart and not state.startswith("FAILED")}
        self.assertEqual(walked, {}, "a step walked while the application's "
                         "login may CREATE in spine")
        self.assertEqual({s: self.run_.states.get(s) for s in apart}, apart)


if __name__ == "__main__":
    unittest.main()
