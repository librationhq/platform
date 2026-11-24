"""THE COMPLETION WALK, ATTACKED (#640):
`TheWalkWhenTheAppLoginHoldsTheOwnerRole`, moved here unchanged. The attack
was one module of 106 tests that ran about 29 minutes, and both hosted
runners deal whole modules: it filled one suite job past its 30-minute limit
and one oracle shard past its 1,800-second cap. Its classes now sit in 10
modules, `test_completion_walk_attack.py` and
`test_completion_walk_attack_b.py` to `_j.py`, moved unchanged; what they
share, and the whole attack's description, is in `walk_attack_case.py`.
"""
import pathlib
import subprocess
import unittest
from unittest import mock

from packages.spine.tests import test_completion_walk as walk
from packages.spine.tests import walk_case as case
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

    # (#482: ~~part three's witness, "1.3 passes under this break"~~: under
    # the Fold the application's socket refuses a login that can become a
    # superuser (admission's write closure), so no step the product serves
    # can pass here; the witness of part three is the class below)
    def test_nothing_walks_on_a_product_that_refuses_to_serve(self):
        # the two steps that ask nothing of the product (0s parses the
        # screens' source; F runs the floors' program) print as on a sound
        # walk; every step the product serves FAILED
        apart = {"0s": "WALKED", "F": "NOT BUILT #461"}
        walked = {step: state for step, state in self.states.items()
                  if step not in apart and not state.startswith("FAILED")}
        self.assertEqual(walked, {}, "a step walked while the application's "
                         "login can become the owner")
        self.assertEqual({s: self.states.get(s) for s in apart}, apart)
        self.assertIn(walk.OWNER, self.run_.tb.get("0", ""),
                      "step 0 does not name the role the login can become")
        self.assertResultSays(self.run_, ["0"])


#: The program #461 owes, standing in: it exists and prints every floor's
#: row, so step F's promise holds without #461's change landing.
_FLOORS = case.REPO / "road" / "floors.py"
_exists = pathlib.Path.exists
_run = subprocess.run


def _floors_exist(self, *args, **kwargs):
    return True if self == _FLOORS else _exists(self, *args, **kwargs)


def _floors_printed(argv, *args, **kwargs):
    if isinstance(argv, (list, tuple)) and str(_FLOORS) in map(str, argv):
        return subprocess.CompletedProcess(
            argv, 0, stdout="\n".join(f"| {g} | printed |"
                                       for g, _line in case.floors()),
            stderr="")
    return _run(argv, *args, **kwargs)


class AMarkThatPassesIsFailedNeverAnInstruction(ReadsTheResult,
                                                unittest.TestCase):
    """Part three (the cure's): a marked step whose promise holds without
    its issue's change prints FAILED, "passed without its issue's change:
    find out why", and the result never tells a reader to remove the mark.
    (#482 moved its witness here from the class above.)"""

    @classmethod
    def setUpClass(cls):
        run = walk_under([
            mock.patch.object(pathlib.Path, "exists", _floors_exist),
            mock.patch.object(subprocess, "run", _floors_printed)])
        cls.states, cls.result, cls.run_ = run.states, run.result, run

    def test_a_mark_that_passes_is_failed_never_an_instruction(self):
        self.assertEqual(self.states.get("F", "").split(" (")[0], "FAILED",
                         f"step F: {self.states.get('F')}")
        self.assertIn("passed without its issue's change: find out why",
                      self.states["F"])
        self.assertResultSays(self.run_, ["F"])


if __name__ == "__main__":
    unittest.main()
