#!/usr/bin/env python3
"""road/test_attack_1684_v2.py: independent Ruling 9 attack (Verdict 2 of 3) on PR #1684 (#435 Merge Queue core).

Witness for one OPEN (non-blocking) defect in `road/decide.py` `cmd_plan()`:
  When `decide.py plan --event merge_group --for road --base B --head C` is invoked directly from the CLI
  with `--bound-head` omitted (`a.bound_head is None`), `cmd_plan()` skips its empty-`--bound-head` guard
  (`if a.bound_head is not None and not a.bound_head:`) and runs `what_lands(repo, B, C)` on the squashed
  candidate commit `C` itself. Because `C`'s sole parent is `B`, `what_lands(repo, B, C)` is a tautology
  (`diff(B, C) == diff(B, C)`) that exits 0 and prints the untrue claim that every path it changes is one
  of the pull request's own files, even when `C` was produced by a main-side rename into `WALL-RULE`
  (`road/decide.py`) or a criss-cross `TWO_BASES` history.

Why OPEN and not BLOCKING under REVIEW.md:
  In the supported way of running (`.github/workflows/road.yml`), `group` (`bind()`) runs first and
  unconditionally enforces `what_lands(".", B, H)` on the bound pull request head `H`, and `road.yml`
  unconditionally passes `--bound-head "$BOUND_HEAD"` (pinned by `road/test_checks.py`), so an empty
  `BOUND_HEAD` arrives as `""` and is refused (exit 1). `a.bound_head is None` is only reachable via
  standalone CLI invocation outside `road.yml`.

Fictional data only (repository `o/r`, pull request #7, logins `the-maker`, `reviewer-bot`, `approver-bot`,
emails at example.edu); no network, no database, no wall clock.     python3 road/test_attack_1684_v2.py"""
import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import test_checks as T  # noqa: E402

DECIDE = os.path.join(HERE, "decide.py")


def harness(test):
    g = T.MergeGroup("test_a_group_of_two_or_a_group_built_on_another_entry_is_refused")
    g.setUp()
    test.addCleanup(g.doCleanups)
    return g


class StandaloneMergeGroupPlanRequiresBoundHead(unittest.TestCase):
    @unittest.expectedFailure
    def test_omitted_bound_head_on_merge_group_road_plan_refuses_main_side_rename(self):
        """EXPECTED_FAILURE: issue 435, standalone `decide.py plan --event merge_group --for road` refuses an omitted `--bound-head` instead of evaluating Rule 1 on the squashed candidate commit
        EXPECTED_FAILURE_PATH: road/decide.py
        """
        g = harness(self)
        with open(DECIDE, encoding="utf-8") as fh:
            decide_src = fh.read()
        edited = decide_src + "\n# harmless comment edited at old path\n"
        cut = g.plumbed(
            T.git(g.work, "rev-parse", "refs/heads/main"),
            {"packages/spine/x.py": decide_src, "road/decide.py": None},
            "add file (#3)",
            ref="refs/heads/main",
        )
        head = g.plumbed(cut, {"packages/spine/x.py": edited}, "edit at old name", ref=f"refs/pull/{g.N}/head")
        tip = g.plumbed(
            cut,
            {"packages/spine/x.py": None, "road/decide.py": decide_src},
            "main renames into WALL-RULE (#4)",
            ref="refs/heads/main",
        )
        cand = g.squash(tip, head)
        # Controls: bound head H, empty --bound-head "", and end-to-end road.yml ALL refuse.
        g.serve(head, statuses={head: [T.status("success", "attacked", "reviewer-bot", head),
                                       T.approval("success", "approved", "approver-bot", head)]})
        e2e = g.road("merge_group", g.group(tip, cand))
        self.assertEqual(e2e.jobs["tier"][0], "failure", e2e.jobs["tier"][3])
        with_bound = subprocess.run(
            [sys.executable, DECIDE, "plan", "--event", "merge_group", "--for", "road",
             "--base", tip, "--head", cand, "--bound-head", head, "--repo", g.work],
            capture_output=True, text=True, env=T.own_env(),
        )
        self.assertEqual(with_bound.returncode, 1, with_bound.stdout + with_bound.stderr)
        with_empty = subprocess.run(
            [sys.executable, DECIDE, "plan", "--event", "merge_group", "--for", "road",
             "--base", tip, "--head", cand, "--bound-head", "", "--repo", g.work],
            capture_output=True, text=True, env=T.own_env(),
        )
        self.assertEqual(with_empty.returncode, 1, with_empty.stdout + with_empty.stderr)

        # Open defect: omitting --bound-head falls through to what_lands(repo, tip, cand) -> rc=0 and untrue claim.
        omitted = subprocess.run(
            [sys.executable, DECIDE, "plan", "--event", "merge_group", "--for", "road",
             "--base", tip, "--head", cand, "--repo", g.work],
            capture_output=True, text=True, env=T.own_env(),
        )
        self.assertNotEqual(
            omitted.returncode, 0,
            "standalone `decide.py plan --event merge_group --for road` passed with `--bound-head` omitted "
            "even though the candidate lands a main-side rename into `road/decide.py`:\n" + omitted.stdout,
        )
        self.assertNotIn("one of this pull request's own files", omitted.stdout)


if __name__ == "__main__":
    unittest.main()
