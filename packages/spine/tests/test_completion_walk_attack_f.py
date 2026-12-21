"""THE COMPLETION WALK, ATTACKED (#640): `TheCureAttackedRoundTwo`, moved here
unchanged. The attack was one module of 106 tests that ran about 29 minutes,
and both hosted runners deal whole modules: it filled one suite job past its
30-minute limit and one oracle shard past its 1,800-second cap. Its classes
now sit in 10 modules, `test_completion_walk_attack.py` and
`test_completion_walk_attack_b.py` to `_j.py`, moved unchanged; what they
share, and the whole attack's description, is in `walk_attack_case.py`.
"""
import contextlib
import os
import pathlib
import shutil
import tempfile
import unittest
from unittest import mock

from packages.spine.api import console_api
from packages.spine.console import queue as console_queue
from packages.spine.tests.walk_attack_case import (
    walk_under, during, _APPLIED, WRONG_READER, _old_route_left_in_a_comment,
    _approval_recorded_as_the_approver, _allow_approver_precheck,
    _require_any_notice_approver)


class TheCureAttackedRoundTwo(unittest.TestCase):
    """One walk, four breaks, one per step, none of which can spread into
    another's step: each is a different break of a behaviour the maker's own
    table breaks, and each step must be red. On 91f6b1c9 each step prints as
    on a sound product: 1.3 NOT BUILT #464, 0z WALKED, 0s WALKED, 1.5b NOT
    BUILT #636."""

    @classmethod
    def setUpClass(cls):
        _APPLIED.clear()
        folder = tempfile.mkdtemp(prefix="libration-walk-attack-r2-")
        cls.addClassCleanup(shutil.rmtree, folder, True)
        cls.child_seen = os.path.join(folder, "child.txt")
        cls.run_ = walk_under([
            mock.patch.object(console_queue, "READER_ROLE", WRONG_READER),
            mock.patch.object(pathlib.Path, "read_text",
                              _old_route_left_in_a_comment),
            mock.patch.object(console_api, "_require_any_notice_approver",
                              during("1.5b", _allow_approver_precheck,
                                     _require_any_notice_approver)),
            mock.patch.object(console_api, "record_approval",
                              _approval_recorded_as_the_approver),
        ], attrs={"child_env": {"WALK_BREAK": "0z-another",
                                "WALK_BREAK_SEEN": cls.child_seen}})
        with contextlib.suppress(FileNotFoundError):
            with open(cls.child_seen, encoding="utf-8") as f:
                cls.child_said = f.read()
        cls.child_said = getattr(cls, "child_said", "")

    def assertRed(self, step, said):
        state = self.run_.states.get(step, "")
        self.assertTrue(state.startswith("FAILED"),
                        f"step {step} printed {state!r}: {said}")

    def test_1_3_the_queue_assumes_the_view_definer_not_its_reader(self):
        self.assertIn(WRONG_READER, self.run_.tb.get("1.3", ""),
                      "the break did not reach the queue")
        self.assertRed("1.3", "the queue tried to drop to the view's definer, "
                       "which reads the member columns, and the walk gave it "
                       "to #464 because it builds #464's error from the "
                       "product's own constant")

    def test_0z_her_report_lands_under_another_members_contact(self):
        self.assertIn("another member's contact", self.child_said,
                      "the break did not reach the standing intake worker")
        self.assertRed("0z", "her queued report landed as another member's; "
                       "the ledger withholds every member's ref, so the "
                       "walk's 'her contact withheld' reads the same")

    def test_0s_a_screen_whose_route_survives_only_in_a_comment(self):
        self.assertIn("0s", _APPLIED, "the break did not reach the screens")
        self.assertRed("0s", "the holds panel posts to a route the app does "
                       "not have; its old route is a comment, and the walk's "
                       "check is a substring")

    def test_1_5b_an_approval_recorded_under_another_seat(self):
        self.assertIn("1.5b", _APPLIED, "the break did not reach the approval")
        self.assertRed("1.5b", "the route answered approved_by the assignee "
                       "while the record names the approver: an answer "
                       "untrue of the state it leaves, not #636's gap")


if __name__ == "__main__":
    unittest.main()
