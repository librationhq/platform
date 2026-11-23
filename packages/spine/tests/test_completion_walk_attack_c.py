"""THE COMPLETION WALK, ATTACKED (#640):
`TheWalkWhenTheAppLoginHoldsTheOwnerRole`, moved here unchanged. The attack
was one module of 106 tests that ran about 29 minutes, and both hosted
runners deal whole modules: it filled one suite job past its 30-minute limit
and one oracle shard past its 1,800-second cap. Its classes now sit in 10
modules, `test_completion_walk_attack.py` and
`test_completion_walk_attack_b.py` to `_j.py`, moved unchanged; what they
share, and the whole attack's description, is in `walk_attack_case.py`.
"""
import unittest

from packages.spine.tests import test_completion_walk as walk
from packages.spine.tests.walk_attack_case import (
    walk_under, ReadsTheResult, _the_owner_role_to_the_app_login,
    _undo_the_owner_role)


class TheWalkWhenTheAppLoginHoldsTheOwnerRole(ReadsTheResult,
                                              unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(_undo_the_owner_role)
        run = walk_under([], seed=_the_owner_role_to_the_app_login)
        cls.states, cls.result, cls.run_ = run.states, run.result, run

    def test_0_the_app_login_that_can_become_the_owner_is_noticed(self):
        self.assertTrue(self.states.get("0", "").startswith("FAILED"),
                        f"step 0 printed {self.states.get('0')!r} while the "
                        "application's login is a member of the owner's "
                        "role; the result instead reads "
                        f"1.3 {self.states.get('1.3')!r} and "
                        f"0z {self.states.get('0z')!r}")

    # part three (the cure's)
    def test_a_mark_that_passes_is_failed_never_an_instruction(self):
        # (0z passed here too until #510 landed; it is no longer marked,
        # and under this break it walks, as the drain needs no more right)
        for step in ("1.3",):
            self.assertEqual(self.states.get(step, "").split(" (")[0],
                             "FAILED", f"step {step}: {self.states.get(step)}")
            self.assertIn("passed without its issue's change: find out why",
                          self.states[step])
        self.assertIn(walk.OWNER, self.run_.tb.get("0", ""),
                      "step 0 does not name the role the login can become")
        self.assertResultSays(self.run_, ["0", "1.3"])


if __name__ == "__main__":
    unittest.main()
