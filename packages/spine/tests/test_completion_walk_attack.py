"""THE COMPLETION WALK, ATTACKED (#640): `TheCureAttackedRoundThree`, moved here
unchanged. The attack was one module of 106 tests that ran about 29 minutes,
and both hosted runners deal whole modules: it filled one suite job past its
30-minute limit and one oracle shard past its 1,800-second cap. Its classes
now sit in 10 modules, `test_completion_walk_attack.py` and
`test_completion_walk_attack_b.py` to `_j.py`, moved unchanged; what they
share, and the whole attack's description, is in `walk_attack_case.py`.
"""
import pathlib
import unittest
from unittest import mock

from packages.spine.api import app as api
from packages.spine.api import receipt_door as door
from packages.spine.tests.walk_attack_case import (
    walk_under, during, _swap_words, _APPLIED3, _refused_page,
    _refused_page_carrying_her_status, _SHOWN_INSTEAD, _submit_r4,
    _R4_DELIVERIES, _second_delivery_answered_queued,
    _confirm_shown_never_called)


class TheCureAttackedRoundThree(unittest.TestCase):
    """One walk, four breaks in four steps, none spreading into another's:
    each a class the cure claims (A: an expected value read from the
    product; C: the parse; D: a failure that is not a mark's promise)."""

    @classmethod
    def setUpClass(cls):
        _APPLIED3.clear()
        _R4_DELIVERIES.clear()
        cls.run_ = walk_under(_swap_words({"4c": _SHOWN_INSTEAD}) + [
            mock.patch.object(door, "refused_page", during(
                "R1", _refused_page_carrying_her_status, _refused_page)),
            mock.patch.object(api, "submit_report", during(
                "R4", _second_delivery_answered_queued, _submit_r4)),
            mock.patch.object(pathlib.Path, "read_text",
                              _confirm_shown_never_called),
        ])

    def assertRed(self, step, said):
        state = self.run_.states.get(step, "")
        self.assertTrue(state.startswith("FAILED"),
                        f"step {step} printed {state!r}: {said}")

    @unittest.expectedFailure
    def test_R1_a_refused_page_that_carries_her_status(self):
        """EXPECTED_FAILURE: #812, the walk holds in its own words what a refused page may show, so a refusal that carries her report's status fails step R1.
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_completion_walk.py
        EXPECTED_FAILURE_PATH: packages/spine/tests/walk_case.py
        """
        self.assertIn("R1", _APPLIED3, "the break did not reach the door")
        self.assertRed("R1", "a stranger reads her report's status on the "
                       "refused page; the walk compares each refusal only "
                       "with the product's own refused page")

    @unittest.expectedFailure
    def test_4c_her_page_shows_another_answer_than_the_one_given(self):
        """EXPECTED_FAILURE: #812, outside #635's mark, step 4c asserts that the answer her page shows is the answer the seat gave.
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_completion_walk.py
        EXPECTED_FAILURE_PATH: packages/spine/tests/walk_case.py
        """
        # (2026-11-26, #635's first slice: ~~"you should have been
        # covered"~~; ~~"the seat answered covered and her page tells her a
        # correction follows; that is not #635's gap"~~: step 4c answers
        # `handling_stands` and asserts the answer her page shows is it)
        self.assertIn("the way your report was handled was wrong",
                      self.run_.tb.get("4c", ""),
                      "the break did not reach her page")
        self.assertRed("4c", "the seat answered that her report was handled "
                       "right and her page tells her it was handled wrong")

    @unittest.expectedFailure
    def test_R4_a_filed_delivery_answered_not_yet_processed(self):
        """EXPECTED_FAILURE: #812, outside #486's mark, step R4 compares each delivery's reply with what was filed.
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_completion_walk.py
        EXPECTED_FAILURE_PATH: packages/spine/tests/walk_case.py
        """
        self.assertIn("R4", _APPLIED3, "the break did not reach the webhook")
        self.assertRed("R4", "the second delivery was filed and its reply "
                       "says it is queued, not yet processed: an answer "
                       "untrue of the state it leaves, not #486's gap")

    @unittest.expectedFailure
    def test_0s_a_route_named_only_in_a_display_prop(self):
        """EXPECTED_FAILURE: #812, step 0s counts a url prop as a call only where the component that receives it fetches it.
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_completion_walk.py
        EXPECTED_FAILURE_PATH: packages/spine/tests/walk_case.py
        """
        self.assertIn("0s", _APPLIED3, "the break did not reach the screens")
        self.assertRed("0s", "the confirm form posts to the contact route; "
                       "the confirm route is only a display prop nothing "
                       "fetches, and the parse counts it as a call")


if __name__ == "__main__":
    unittest.main()
