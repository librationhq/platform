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
from unittest import mock

from packages.spine.tests import test_completion_walk as walk
from packages.spine.tests.walk_attack_case import (
    walk_under, Walked, ReadsTheResult, step_row,
    _the_owner_role_to_the_app_login, _undo_the_owner_role)


class _FakeLogins:
    step = "synthetic"

    def column(self, step):
        return "none"

    def wrong(self):
        return []


class MarkedStepUnexpectedSuccessTest(ReadsTheResult, unittest.TestCase):
    """Zero-DB unit witness for CompletionWalk.run's unexpectedSuccess branch:
    any marked step that unexpectedly passes must be recorded as FAILED with
    "passed without its issue's change: find out why", never WALKED and never
    instructing a reader to remove the mark."""

    def test_a_mark_that_passes_is_failed_never_an_instruction(self):
        step_method = "test_synthetic_marked_pass"

        def _passing_step(self):
            return None

        _passing_step.__doc__ = (
            "EXPECTED_FAILURE: #999 synthetic step that passes unexpectedly.\n"
        )
        def _simulate_unexpected_success(test_self, test_result=None):
            getattr(test_self, test_self._testMethodName)()
            test_result.addUnexpectedSuccess(test_self)
            return test_result

        synthetic_cls = type(
            "SyntheticMarkedPassWalk",
            (walk.CompletionWalk,),
            {
                "setUpClass": classmethod(lambda cls: None),
                "outcomes": [],
                "tracebacks": {},
                "drafts": {},
                "unseen": [],
                "uncounted": [],
                "logins": _FakeLogins(),
                step_method: _passing_step,
            },
        )
        result = unittest.TestResult()
        with (
            mock.patch.dict(walk.STEPS, {step_method: ("S99", "synthetic marked step")}),
            mock.patch.object(walk.case, "write"),
            mock.patch.object(
                unittest.TestCase,
                "run",
                side_effect=_simulate_unexpected_success,
                autospec=True,
            ),
        ):
            synthetic_cls(step_method).run(result)
            synthetic_cls.tearDownClass()
            walked = Walked(synthetic_cls, result)

        self.assertEqual(len(result.unexpectedSuccesses), 1)
        state = walked.states.get("S99", "")
        self.assertEqual(state.split(" (")[0], "FAILED", f"step S99: {state!r}")
        self.assertNotEqual(state, "WALKED")
        self.assertIn("#999", state)
        self.assertIn("passed without its issue's change: find out why", state)
        row = step_row(walked.text, "S99")
        self.assertIn("FAILED", row)
        self.assertIn("passed without its issue's change: find out why", row)
        self.assertNotIn("WALKED", row)
        self.assertNotIn("remove the mark", walked.text)
        self.assertResultSays(walked, ["S99"])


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
    def test_step_1_3_walks_under_app_role_and_owner_role_refusal_stays_separate(self):
        # (0z passed here too until #510 landed; 1.3 passed here too until
        # #464 landed; neither is marked now, and under this break both walk,
        # while step 0 still fails loudly naming the owner role)
        self.assertEqual(self.states.get("1.3"), "WALKED",
                         f"step 1.3: {self.states.get('1.3')}")
        self.assertIn(walk.OWNER, self.run_.tb.get("0", ""),
                      "step 0 does not name the role the login can become")
        self.assertResultSays(self.run_, ["0"])


if __name__ == "__main__":
    unittest.main()
