"""THE COMPLETION WALK, ATTACKED (#640): `TheWalkOnABrokenProduct`, moved here
unchanged. The attack was one module of 106 tests that ran about 29 minutes,
and both hosted runners deal whole modules: it filled one suite job past its
30-minute limit and one oracle shard past its 1,800-second cap. Its classes
now sit in 10 modules, `test_completion_walk_attack.py` and
`test_completion_walk_attack_b.py` to `_j.py`, moved unchanged; what they
share, and the whole attack's description, is in `walk_attack_case.py`.
"""
import unittest

from packages.spine.tests import test_completion_walk as walk
from packages.spine.tests.walk_attack_case import (
    walk_under, step_row, ReadsTheResult, _breaks)


class TheWalkOnABrokenProduct(ReadsTheResult, unittest.TestCase):
    """One walk, eight breaks, each in a different step, none of which can
    hide another: each step below must be red, and on the candidate each
    prints as it prints on a sound product."""

    @classmethod
    def setUpClass(cls):
        run = walk_under(_breaks())
        cls.states, cls.result, cls.run_ = run.states, run.result, run

    def assertRed(self, step, said):
        self.assertTrue(self.states.get(step, "").startswith("FAILED"),
                        f"step {step} printed {self.states.get(step)!r}: "
                        f"{said}")

    def test_2_2_a_reply_to_danger_words_that_never_names_911(self):
        self.assertRed("2.2", "the texter's phone holds no 911 at all; the "
                       "walk compares her phone with the product's own "
                       "constant")

    def test_8b_a_reconcile_that_never_asks_the_carrier_list(self):
        self.assertRed("8b", "the in-flight send was marked accepted without "
                       "the carrier's message list being asked")

    def test_R5a_a_repeat_applied_again_and_answered_nothing_was_written(self):
        self.assertRed("R5a", "the repeat overwrote the first answer's record "
                       "and said nothing was written")

    def test_1_5b_a_refusal_after_the_approval_was_written(self):
        self.assertRed("1.5b", "the route answered 403 and the notice is "
                       "approved, to be sent: not #636's gap")

    def test_R3_a_refusal_after_the_approval_was_written(self):
        self.assertRed("R3", "the route answered 409 and the notice is "
                       "approved, to be sent: not #493's gap")

    def test_0_end_an_owner_connection_opened_through_the_thread_pool(self):
        self.assertRed("0 (end)", "the product opened a connection as the "
                       "owner and the walk counted it as its own")

    def test_0z_a_queued_report_the_sweep_destroys_as_poison(self):
        self.assertRed("0z", "her queued report has no channel and is "
                       "dead-lettered: not #510's gap")

    def test_5_2_the_desk_escalations_read_gone_calm(self):
        self.assertRed("5.2", "the desk's escalations read is empty for "
                       "everyone: not #483's gap")

    def test_R4_one_delivery_filed_twice(self):
        self.assertRed("R4", "one delivery made two reports: not #486's gap")

    # part three (the cure's): the printed result says what ran
    def test_the_result_names_the_owner_connection_the_product_opened(self):
        text = self.run_.text
        listed = text.split("## Connections the product opened that were "
                            "not the application's own login")[1].split(
                                "## ")[0]
        self.assertIn(f"as ['{walk.OWNER}', '{walk.OWNER}', True", listed,
                      "the connections list does not name the owner's "
                      "connection the product opened")
        row = step_row(text, "4")
        self.assertIn("NOT THE APPLICATION'S LOGIN", row,
                      "step 4's login column does not say it")
        [complete] = [ln for ln in text.splitlines()
                      if ln.startswith("complete: ")]
        self.assertNotIn(" 0 connections not on the application's login",
                         complete)
        self.assertResultSays(self.run_, ["2.2", "8b", "R5a", "1.5b", "R3",
                                          "0 (end)", "0z", "5.2", "R4"])


if __name__ == "__main__":
    unittest.main()
