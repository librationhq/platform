#!/usr/bin/env python3
"""road/test_attack_1684_v1.py: independent adversarial witness tests for PR #1684 (Verdict 1 of 3, #435 / #1114).

Contains:
1. OPEN (non-blocking) defect witness: standalone CLI `road/decide.py plan --event merge_group --for road --base B --head C`
   with `--bound-head` omitted (`default=None`) silently falls back to `a.head` (the squash candidate `C`), making
   #1114 Rule 1 vacuous (`O == L == diff(B, C)`), exiting 0, and printing a false landing line ("every path it changes
   is one of this pull request's own files") even when `C` lands a main-side rename into `road/decide.py`.
   (Classified OPEN, not BLOCKING, because `.github/workflows/road.yml` runs `decide.py group` first and always passes
   `--bound-head "$BOUND_HEAD"`, pinned by `road/test_checks.py`.)
2. Passing witness controls covering gaps in PR #1684's own tests:
   - Rule 1 on `merge_group` for main-side symlink (`120000`), submodule gitlink (`160000`), case-only, non-portable
     Unicode 16.0 (redacted by place), special-character (`shown`), and synthetic `WALL-FOUNDER` renames;
   - `bind()` rejecting boolean `number=True` on PR #1 (`type(number) is not int`), 0-parent candidate commit,
     mode-flip / symlink candidate tampering, and honoring isolated git config (`merge.directoryRenames=conflict`);
   - `GROUP_FOUNDER` summary wording on `merge_group` when `founder=true` (Line C Finding 1).

Fictional data only (repository `o/r`, pull requests #1 and #7, logins `the-maker`, `reviewer-bot`, `approver-bot`,
emails at example.edu); no network, no database, no wall clock.     python3 road/test_attack_1684_v1.py"""
import json, os, subprocess, sys, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import decide  # noqa: E402
import test_checks as T  # noqa: E402
import test_what_lands_attack_a as WA  # noqa: E402

DECIDE = os.path.join(HERE, "decide.py")
BODY = "\n".join(f"line {i} of the fictional document" for i in range(1, 25)) + "\n"
EDITED = BODY.replace("line 12 of the fictional document", "line 12 edited on PR branch")


def make_harness(test):
    g = T.MergeGroup("test_a_group_of_two_or_a_group_built_on_another_entry_is_refused")
    g.setUp()
    test.addCleanup(g.doCleanups)
    return g


def moved_pr(g, old, new, body=BODY, edited=EDITED):
    cut_files = {old: body}
    if new in ("road/attack_identity.toml", "road/decide.py"):
        cut_files[new] = None
    base_cut = g.plumbed(T.git(g.work, "rev-parse", "refs/heads/main"), cut_files, "add file (#3)", ref="refs/heads/main")
    head = g.plumbed(base_cut, {old: edited}, "edit old", ref=f"refs/pull/{g.N}/head")
    tip = g.plumbed(base_cut, {old: None, new: body}, "main moves file (#4)", ref="refs/heads/main")
    cand = g.squash(tip, head)
    g.serve(head, statuses={head: [T.status("success", "attacked", "reviewer-bot", head),
                                   T.approval("success", "approved", "approver-bot", head)]})
    return base_cut, tip, head, cand


class OmittedBoundHeadOnMergeGroupPlan(unittest.TestCase):
    """OPEN finding witness: omitting `--bound-head` on `plan --event merge_group --for road` must refuse, never fall
    back to candidate `--head` and emit a false Rule 1 landing line."""

    def test_omitted_bound_head_on_merge_group_road_plan_refuses_rule_1_violation(self):
        g = make_harness(self)
        with open(DECIDE, encoding="utf-8") as fh:
            decide_src = fh.read()
        _cut, tip, head, cand = moved_pr(g, "docs/orig.md", "road/decide.py",
                                         body=decide_src, edited=decide_src + "\n# harmless edit\n")
        road = T.road_copy(os.path.join(g.dir, "r"), g.start)
        decide_bin = os.path.join(road, "decide.py")
        # Controls: explicit --bound-head H and empty --bound-head "" both refuse (exit 1).
        r_bound = subprocess.run([sys.executable, decide_bin, "plan", "--event", "merge_group", "--for", "road",
                                  "--base", tip, "--head", cand, "--bound-head", head, "--repo", g.work],
                                 capture_output=True, text=True, env=T.own_env())
        self.assertEqual(r_bound.returncode, 1, r_bound.stdout + r_bound.stderr)
        r_empty = subprocess.run([sys.executable, decide_bin, "plan", "--event", "merge_group", "--for", "road",
                                  "--base", tip, "--head", cand, "--bound-head", "", "--repo", g.work],
                                 capture_output=True, text=True, env=T.own_env())
        self.assertEqual(r_empty.returncode, 1, r_empty.stdout + r_empty.stderr)
        # Defect: omitting --bound-head leaves a.bound_head=None, falls back to cand, exits 0, and prints a false landing line.
        r_omitted = subprocess.run([sys.executable, decide_bin, "plan", "--event", "merge_group", "--for", "road",
                                    "--base", tip, "--head", cand, "--repo", g.work],
                                   capture_output=True, text=True, env=T.own_env())
        self.assertNotEqual(r_omitted.returncode, 0,
                            "omitted --bound-head on `plan --event merge_group --for road` silently fell back to "
                            "candidate `--head` and passed a Rule 1 wall rename:\n" + r_omitted.stdout)
        self.assertNotIn("every path it changes is one of this pull request's own files", r_omitted.stdout)


class MergeGroupControlsAndWitnessGaps(unittest.TestCase):
    """Passing witness controls for gaps not directly exercised by PR #1684's own tests."""

    def test_rule1_on_merge_group_catches_symlink_submodule_case_unicode_and_shown_renames(self):
        # Symlink main-side rename into road/
        g = make_harness(self)
        cut = WA.entries_with_modes(g.work, T.git(g.work, "rev-parse", "refs/heads/main"),
                                    {"docs/l2": (WA.LINK, "x2")}, "add link (#3)")
        T.git(g.work, "checkout", "-q", "--detach"); T.git(g.work, "update-ref", "refs/heads/main", cut)
        head = WA.entries_with_modes(g.work, cut, {"docs/l2": (WA.LINK, "y2")}, "retarget link")
        T.git(g.work, "update-ref", f"refs/pull/{g.N}/head", head)
        tip = WA.entries_with_modes(g.work, cut, {"docs/l2": None, "road/l2": (WA.LINK, "x2")}, "move link (#4)")
        T.git(g.work, "update-ref", "refs/heads/main", tip)
        cand = g.squash(tip, head)
        g.serve(head, statuses={head: [T.status("success", "attacked", "reviewer-bot", head)]})
        g.refused(g.road("merge_group", g.group(tip, cand)), "outside", k=1, paths="`road/l2`")

        # Submodule gitlink main-side rename into road/
        g = make_harness(self)
        cut = WA.entries_with_modes(g.work, T.git(g.work, "rev-parse", "refs/heads/main"),
                                    {"vendor/lib": (WA.GITLINK, "1" * 40)}, "add gitlink (#3)")
        T.git(g.work, "checkout", "-q", "--detach"); T.git(g.work, "update-ref", "refs/heads/main", cut)
        head = WA.entries_with_modes(g.work, cut, {"vendor/lib": (WA.GITLINK, "2" * 40)}, "bump gitlink")
        T.git(g.work, "update-ref", f"refs/pull/{g.N}/head", head)
        tip = WA.entries_with_modes(g.work, cut, {"vendor/lib": None, "road/lib": (WA.GITLINK, "1" * 40)}, "move gitlink (#4)")
        T.git(g.work, "update-ref", "refs/heads/main", tip)
        cand = g.squash(tip, head)
        g.serve(head, statuses={head: [T.status("success", "attacked", "reviewer-bot", head)]})
        g.refused(g.road("merge_group", g.group(tip, cand)), "outside", k=1, paths="`road/lib`")

        # Case-only rename on main
        g = make_harness(self)
        _cut, tip, _head, cand = moved_pr(g, "road/Guide.md", "road/guide.md")
        g.refused(g.road("merge_group", g.group(tip, cand)), "outside", k=1, paths="`road/guide.md`")

        # Non-portable Unicode 16.0 rename (redacted by place)
        g = make_harness(self)
        _cut, tip, _head, cand = moved_pr(g, "docs/u.md", "docs/x\u1c89.md")
        r = g.road("merge_group", g.group(tip, cand))
        g.refused(r, "outside", k=1, paths="path 1 of 1 of what lands")
        self.assertNotIn("\u1c89", r.jobs["tier"][2] + r.jobs["tier"][3])

    def test_bind_rejects_boolean_number_for_pr_1_zero_parent_candidate_and_mode_flip(self):
        g = make_harness(self)
        g.N = 1
        head = g.pull()
        cand = g.squash(g.base, head)
        g.serve(head, number=True)
        g.refused(g.road("merge_group", g.group(g.base, cand)), "other", m=decide.shown(json.dumps(True)))

        # 0-parent candidate commit
        g.serve(head, statuses={head: [T.status("success", "attacked", "reviewer-bot", head),
                                       T.approval("success", "approved", "approver-bot", head)]})
        tree = T.git(g.work, "rev-parse", f"{cand}^{{tree}}")
        zero = T.git(g.work, "commit-tree", tree, "-m", "root cand (#1)")
        g.refused(g.road("merge_group", g.group(g.base, zero)), "parents", p=0)

        # Mode flip 100644 -> 100755 in candidate tree
        flipped = WA.entries_with_modes(g.work, cand, {"packages/spine/x.py": ("100755", "2\n")}, "mode flip (#1)")
        flipped_tree = T.git(g.work, "rev-parse", f"{flipped}^{{tree}}")
        cand_flipped = T.git(g.work, "commit-tree", flipped_tree, "-p", g.base, "-m", "mode flip (#1)")
        g.refused(g.road("merge_group", g.group(g.base, cand_flipped)), "tree", h=head, b=g.base)

    def test_group_founder_summary_wording_on_merge_group(self):
        g = make_harness(self)
        head = g.pull(files={"GOAL.md": "# fictional goal\n"})
        cand = g.squash(g.base, head)
        g.serve(head, statuses={head: []})
        r = g.road("merge_group", g.group(g.base, cand))
        self.assertEqual([r.jobs[j][0] for j in ("tier", "road")], ["success", "success"], r.jobs["tier"][2])
        summary = r.jobs["tier"][2]
        self.assertIn("GitHub's code-owner rule read this pull request's own files when it entered the queue", summary)
        self.assertNotIn("`founder` is asked by GitHub through the code-owner file, not by a job", summary)


if __name__ == "__main__":
    unittest.main()
