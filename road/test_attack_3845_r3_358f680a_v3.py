#!/usr/bin/env python3
"""road/test_attack_3845_r3_358f680a_v3.py: independent adversarial witness for PR #3845 Round 3
(`358f680a95b4cdee894cb052f78b111d9b30491e`, speculative 1x2 merge queue hardening).

Fictional data only (repository `o/r`, pull requests #3-#7, logins `the-maker`, `reviewer-bot`,
`approver-bot`, emails at `example.edu`); zero network, zero database, zero wall-clock sleeps;
standard library only (Python 3.12 and 3.14).

Witnesses three blocking defects:
  1. Speculative trust-narrowing bypass on empty-diff `Defect-in:` / `Revert "..."` predecessors
     (`road/decide.py:419`): `tier_flags()` reads `trust_rev..base` via `trust.read_history()`,
     whose `git log ... -- . :(exclude)...` pathspec enables TREESAME pruning and silently drops
     any speculative predecessor commit whose tree equals its parent's tree. When PR #5 and PR #6
     (both non-empty on `main`, with PR #6 carrying `Defect-in: #4`, `Defect-in: <sha>`,
     `Defect-in: #5`, or `Revert "second product (#4)"`) apply identical edits and merge cleanly
     to an empty-diff speculative commit `P2` (which itself passes `road.yml`), an unattacked
     `PRODUCT` PR #7 queued behind `P2` bypasses monotone narrowing and passes `road.yml` with
     `attack=false, attack_after_merge=true` and zero `attack` status.
  2. False-positive refusal of valid `PRODUCT` speculative predecessor `Dockerfile`
     (`road/decide.py:596-603`): `_touches_wall_9()` passes `folded = tier.fold("Dockerfile")`
     (`"dockerfile"`) into `tier.measure()`, where case-sensitive `PRODUCT` rule `Dockerfile`
     falls through to `UNKNOWN` and triggers `predecessor_wall`, falsely refusing speculative
     queue entries behind an ordinary `Dockerfile` `PRODUCT` change.
  3. Untrue operator-facing diagnostics (`road/decide.py:191-195, 432`):
     (a) `SAY["predecessor_wall"]` unconditionally asserts the predecessor touches `` `road/` or
         `.github/` `` even for the 92 tracked non-`road/`/non-`.github/` wall/floor-test files
         (`evals/run_evals.py`, `3_Engineering.md`, `PROMPTS_RATIFICATION.md`, `README.md`,
         `db/apply_harness.py`, `sheets/...`) and `UNKNOWN` paths.
     (b) When a speculative defect signal narrows widened trust in `tier_flags()`, `answer["line"]`
         still prints `"may merge without the reviewer, an attack is owed after the merge"` on
         the same summary line where `road` requires pre-merge attack (`attack=true`).
"""
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
if os.path.isfile(os.path.join(HERE, "decide.py")) and HERE not in sys.path:
    sys.path.insert(0, HERE)
import decide  # noqa: E402
import test_checks as T  # noqa: E402
import tier  # noqa: E402


def _harness(test):
    g = T.MergeGroup("test_a_group_of_two_or_a_group_built_on_another_entry_is_refused")
    g.setUp()
    test.addCleanup(g.doCleanups)
    return g


def _ok_statuses(head):
    return {
        head: [
            T.status("success", "attacked", "reviewer-bot", head),
            T.approval("success", "approved", "approver-bot", head),
        ]
    }


class TestSpeculativeEmptyDiffDefectNarrowing(unittest.TestCase):
    """Finding 1: an empty-diff speculative predecessor carrying `Defect-in:` or `Revert "..."`
    (e.g., two concurrently queued PRs that apply the same fix) must still narrow widened trust."""

    def _setup_widened_main(self, g):
        t1 = g.plumbed(g.base, {"packages/spine/one.py": "one = 1\n"}, "first product (#3)", ref="refs/heads/main")
        tip = g.plumbed(t1, {"packages/spine/two.py": "two = 2\n"}, "second product (#4)", ref="refs/heads/main")
        return tip

    def test_empty_diff_speculative_defect_in_and_revert_still_narrow_widened_product(self):
        g = _harness(self)
        tip = self._setup_widened_main(g)
        h7 = g.plumbed(tip, {"packages/spine/unattacked.py": "risk = 1\n"}, "unattacked product PR", ref="refs/pull/7/head")

        # Negative control: behind a clean non-defect speculative predecessor, widened PRODUCT passes with attack_after_merge=true.
        clean_p = g.plumbed(tip, {"docs/clean_pred.md": "clean\n"}, "clean pred (#5)")
        g.group(tip, clean_p, n=5)
        g.N = 7
        g.serve(h7, statuses={h7: []})
        r_ctrl = g.road("merge_group", g.group(clean_p, g.squash(clean_p, h7), n=7))
        self.assertEqual(r_ctrl.jobs["tier"][0], "success", r_ctrl.jobs["tier"][3])
        self.assertEqual((r_ctrl.jobs["tier"][1]["attack"], r_ctrl.jobs["tier"][1]["attack_after_merge"]), ("false", "true"))
        self.assertEqual(r_ctrl.jobs["road"][0], "success", r_ctrl.jobs["road"][2])

        # Positive control: non-empty Defect-in predecessor narrows widened PRODUCT and fails unattacked PR #7.
        p_ne = g.plumbed(tip, {"packages/spine/fix_ne.py": "fix = 1\n"}, "fix (#5)\n\nDefect-in: #4")
        g.group(tip, p_ne, n=5)
        r_pos = g.road("merge_group", g.group(p_ne, g.squash(p_ne, h7), n=7))
        self.assertEqual(r_pos.jobs["road"][0], "failure", r_pos.jobs["road"][2])
        self.assertEqual((r_pos.jobs["tier"][1]["attack"], r_pos.jobs["tier"][1]["attack_after_merge"]), ("true", "false"))

        # Attack 1a: PR #5 (Pos 1) and PR #6 (Pos 2, non-empty on main, carrying Defect-in) both apply the same fix,
        # so P2 = squash(P1, H6) has an empty tree diff against P1 and passes road.yml itself.
        h5 = g.plumbed(tip, {"packages/spine/two.py": "two = 2_fixed\n"}, "fix two (#5)", ref="refs/pull/5/head")
        tree_p1 = T.git(g.work, "merge-tree", "--write-tree", tip, h5).split("\n")[0]
        p1 = T.git(g.work, "commit-tree", tree_p1, "-p", tip, "-m", "fix two (#5)")
        g.group(tip, p1, n=5)
        g.N = 5
        g.serve(h5, statuses=_ok_statuses(h5))
        r5 = g.road("merge_group", g.group(tip, p1, n=5))
        self.assertEqual(r5.jobs["road"][0], "success", r5.jobs["tier"][3])

        defect_cases = (
            ("Defect-in #4 (main landing)", "defect fix (#6)\n\nDefect-in: #4"),
            ("Defect-in <sha> (main landing)", f"defect fix (#6)\n\nDefect-in: {tip[:10]}"),
            ("Defect-in #5 (speculative P1)", "defect fix (#6)\n\nDefect-in: #5"),
        )
        for label, msg in defect_cases:
            with self.subTest(case=label):
                h6 = g.plumbed(tip, {"packages/spine/two.py": "two = 2_fixed\n"}, msg, ref="refs/pull/6/head")
                self.assertEqual(tier.read_changes_git(tip, h6, g.work), [("M", "packages/spine/two.py")])
                tree_p2 = T.git(g.work, "merge-tree", "--write-tree", p1, h6).split("\n")[0]
                p2 = T.git(g.work, "commit-tree", tree_p2, "-p", p1, "-m", msg)
                self.assertEqual(tier.read_changes_git(p1, p2, g.work), [])
                g.N = 6
                g.serve(h6, statuses=_ok_statuses(h6))
                r6 = g.road("merge_group", g.group(p1, p2, n=6))
                self.assertEqual(r6.jobs["road"][0], "success", r6.jobs["tier"][3])

                g.N = 7
                g.serve(h7, statuses={h7: []})  # zero attack status
                c7 = g.squash(p2, h7)
                r7 = g.road("merge_group", g.group(p2, c7, n=7))
                self.assertEqual(
                    r7.jobs["road"][0], "failure",
                    f"unattacked PRODUCT PR #7 passed road.yml behind empty-diff {label}:\n"
                    f"tier_out={r7.jobs['tier'][1]}\nroad={r7.jobs['road'][2]}",
                )
                tier_res, tier_out, _summary, _log = r7.jobs["tier"]
                self.assertTrue(
                    tier_res == "failure" or (tier_out.get("attack") == "true" and tier_out.get("attack_after_merge") == "false"),
                    f"expected tier refusal or attack=true/attack_after_merge=false behind {label}, got {tier_res}, {tier_out}",
                )

        # Attack 1b: PR #5 deletes two.py without Revert subject; PR #6 is Revert "second product (#4)" (empty diff vs P1).
        h5_del = g.plumbed(tip, {"packages/spine/two.py": None}, "cleanup two (#5)", ref="refs/pull/5/head")
        tree_del = T.git(g.work, "merge-tree", "--write-tree", tip, h5_del).split("\n")[0]
        p1_del = T.git(g.work, "commit-tree", tree_del, "-p", tip, "-m", "cleanup two (#5)")
        h6_rev = g.plumbed(tip, {"packages/spine/two.py": None}, 'Revert "second product (#4)"', ref="refs/pull/6/head")
        tree_rev = T.git(g.work, "merge-tree", "--write-tree", p1_del, h6_rev).split("\n")[0]
        p2_rev = T.git(g.work, "commit-tree", tree_rev, "-p", p1_del, "-m", 'Revert "second product (#4)"')
        self.assertEqual(tier.read_changes_git(p1_del, p2_rev, g.work), [])
        g.group(tip, p1_del, n=5)
        g.group(p1_del, p2_rev, n=6)
        g.N = 7
        g.serve(h7, statuses={h7: []})
        r_rev = g.road("merge_group", g.group(p2_rev, g.squash(p2_rev, h7), n=7))
        self.assertEqual(
            r_rev.jobs["road"][0], "failure",
            f"unattacked PRODUCT PR #7 passed road.yml behind empty-diff Revert predecessor:\n"
            f"tier_out={r_rev.jobs['tier'][1]}\nroad={r_rev.jobs['road'][2]}",
        )
        tier_res, tier_out, _summary, _log = r_rev.jobs["tier"]
        self.assertTrue(
            tier_res == "failure" or (tier_out.get("attack") == "true" and tier_out.get("attack_after_merge") == "false"),
            f"expected tier refusal or attack=true/attack_after_merge=false behind empty-diff Revert, got {tier_res}, {tier_out}",
        )


class TestDockerfileAndTruthfulDiagnostics(unittest.TestCase):
    """Findings 2 & 3: valid PRODUCT predecessor `Dockerfile` must not be falsely refused;
    `SAY["predecessor_wall"]` and narrowed `tier` headlines must be truthful of the state shown."""

    def test_dockerfile_product_predecessor_is_not_falsely_blocked(self):
        m = tier.load_map()
        self.assertEqual(tier.measure("Dockerfile", m)[0], "PRODUCT")
        self.assertFalse(
            decide._touches_wall_9("Dockerfile", m),
            "_touches_wall_9('Dockerfile') falsely returned True for a PRODUCT path",
        )

        # Negative security controls: lowercase/trailing-space UNKNOWN variants and real walls MUST stay blocked.
        for hostile in (
            "dockerfile",
            "Dockerfile ",
            "road/decide.py",
            "Road/evil.py",
            "evals/run_evals.py",
            "3_Engineering.md",
            "README.md",
            "sheets/secret.txt",
            "unmapped/weird.xyz",
            "a/.. \\road/decide.py",
            "a/.. \uff3croad/decide.py",
        ):
            with self.subTest(control=ascii(hostile)):
                blocked = False
                try:
                    blocked = bool(decide._touches_wall_9(hostile, m))
                except tier.PortableNameError:
                    blocked = True
                self.assertTrue(blocked, f"security control {hostile!r} must remain blocked")

        # End-to-end road.yml: speculative PR #7 behind Dockerfile PRODUCT predecessor PR #6 passes cleanly.
        g = _harness(self)
        head = g.pull(files={"packages/spine/feature.py": "feature = 1\n"})
        g.serve(head, statuses=_ok_statuses(head))
        pred = g.plumbed(g.base, {"Dockerfile": "FROM python:3.14-slim\n"}, "update Dockerfile (#6)")
        g.group(g.base, pred, n=6)
        cand = g.squash(pred, head)
        r = g.road("merge_group", g.group(pred, cand))
        self.assertEqual(
            [r.jobs[j][0] for j in ("tier", "attack", "road")],
            ["success", "success", "success"],
            f"speculative PR behind valid PRODUCT Dockerfile predecessor was falsely refused:\n{r.jobs['tier'][2]}",
        )

    def test_predecessor_wall_refusal_is_truthful_for_non_road_non_github_paths(self):
        g = _harness(self)
        head = g.pull(files={"packages/spine/feature.py": "feature = 1\n"})
        g.serve(head, statuses=_ok_statuses(head))
        cases = (
            ("WALL-CHECKS evals/run_evals.py", {"evals/run_evals.py": "# edit\n"}, False),
            ("WALL-LAW 3_Engineering.md", {"3_Engineering.md": "# edit\n"}, False),
            ("WALL-WORDS PROMPTS_RATIFICATION.md", {"PROMPTS_RATIFICATION.md": "# edit\n"}, False),
            ("FLOOR-TEST README.md", {"README.md": "# edit\n"}, False),
            ("FLOOR-TEST db/apply_harness.py", {"db/apply_harness.py": "# edit\n"}, False),
            ("WALL-FOUNDER sheets/secret.txt", {"sheets/secret.txt": "founder\n"}, True),
            ("UNKNOWN unmapped/weird.xyz", {"unmapped/weird.xyz": "unknown\n"}, False),
        )
        for label, files, is_founder in cases:
            with self.subTest(case=label):
                pred = g.plumbed(g.base, files, f"pred {label} (#6)")
                g.group(g.base, pred, n=6)
                cand = g.squash(pred, head)
                r = g.road("merge_group", g.group(pred, cand))
                self.assertEqual(r.jobs["tier"][0], "failure", r.jobs["tier"][3])
                self.assertEqual(r.jobs["road"][0], "failure", r.jobs["road"][2])
                summary = r.jobs["tier"][2]
                self.assertNotRegex(
                    summary,
                    r"(?i)that\s+touches\s+`road/`\s+or\s+`\.github/`\.",
                    f"refusal for {label} falsely claims predecessor touches `road/` or `.github/`:\n{summary}",
                )
                self.assertNotRegex(
                    summary,
                    r"(?i)behind\s+an\s+unmerged\s+`road/`\s+or\s+`\.github/`\s+change",
                    f"refusal for {label} falsely narrows rule to `road/` or `.github/`:\n{summary}",
                )
                if is_founder:
                    self.assertNotIn("secret.txt", summary + r.jobs["tier"][3])

    def test_narrowed_speculative_tier_headline_does_not_claim_may_merge_without_reviewer(self):
        g = _harness(self)
        t1 = g.plumbed(g.base, {"packages/spine/one.py": "one = 1\n"}, "first product (#3)", ref="refs/heads/main")
        tip = g.plumbed(t1, {"packages/spine/two.py": "two = 2\n"}, "second product (#4)", ref="refs/heads/main")
        pred = g.plumbed(tip, {"packages/spine/fix.py": "fix = 1\n"}, "fix (#6)\n\nDefect-in: #4")
        g.group(tip, pred, n=6)
        head = g.plumbed(tip, {"packages/spine/unattacked.py": "risk = 1\n"}, "unattacked PR", ref=f"refs/pull/{g.N}/head")
        cand = g.squash(pred, head)
        g.serve(head, statuses={head: []})
        r = g.road("merge_group", g.group(pred, cand))
        self.assertEqual(r.jobs["tier"][0], "success", r.jobs["tier"][3])
        self.assertEqual((r.jobs["tier"][1]["attack"], r.jobs["tier"][1]["attack_after_merge"]), ("true", "false"))
        self.assertEqual(r.jobs["road"][0], "failure", r.jobs["road"][2])
        self.assertNotIn(
            "may merge without the reviewer",
            r.jobs["tier"][2],
            f"tier summary falsely claims 'may merge without the reviewer' even though attack=true:\n{r.jobs['tier'][2]}",
        )


if __name__ == "__main__":
    unittest.main()
