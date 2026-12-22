#!/usr/bin/env python3
"""road/test_attack_3845_bdf3c80a_v2.py: independent adversarial witness for PR #3845
(`bdf3c80a861838741fc6e56b7a6020a56adce0af`, speculative 1x2 merge queue hardening).

Witnesses three blocking defects on fictional data only (repository `o/r`, pull requests #6/#7,
logins `the-maker`, `reviewer-bot`, `approver-bot`, emails at `example.edu`); zero network, zero DB,
zero wall-clock sleeps; standard library only (Python 3.12 and 3.14):

  1. Wall-9 predecessor bypass (`road/decide.py:_touches_wall_9` & `bind`): unmerged speculative
     predecessors modifying Wall-9 check, checkout-control, or law paths outside `road/` and `.github/`
     (`evals/run_evals.py`, `evals/check_pins.py`, `web/vitest.config.ts`, `.gitattributes`,
     `.lfsconfig`, `CODEOWNERS`, `REVIEW.md`, `3_Engineering.md`, `.cursor/rules.md`) pass
     `road.yml` cleanly while `checks.yml` executes the predecessor's unmerged check code on candidate C.
  2. Speculative trust-narrowing bypass (`.github/workflows/road.yml` `--trust-at HEAD` +
     `road/decide.py:tier_flags`): when `PRODUCT` is widened (`AFTER`) at `origin/main` and an unmerged
     speculative predecessor `P` is a defect signal (`Revert "..."` or `Defect-in: #4`), position-2 PR
     #7 modifying `packages/spine/unattacked.py` with zero `attack` status passes `road.yml` as
     `attack=false, attack_after_merge=true`, landing without pre-merge attack right after the narrowing.
  3. Backslash and NFKD-backslash dot/space traversal bypass (`road/decide.py:_touches_wall_9`):
     pure-ASCII (`a/.. \\road/decide.py`, `. \\road/decide.py`, `a/.. \\.github/workflows/road.yml`,
     `a/..\\.. /road/decide.py`, `a/.. \\.git/config`) and NFKD-backslash (`\uff3c`, `\ufe68`)
     traversal paths pass `require_writable` and return `False` from `_touches_wall_9`, passing
     end-to-end `road.yml` on a speculative predecessor.
"""
import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
if os.path.isfile(os.path.join(HERE, "decide.py")) and HERE not in sys.path:
    sys.path.insert(0, HERE)
import decide  # noqa: E402
import suite  # noqa: E402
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


def _git(repo, *args):
    return subprocess.run(
        ["git", "-C", repo, "-c", "user.name=t", "-c", "user.email=t@example.edu",
         "-c", "core.hooksPath=/dev/null", "-c", "commit.gpgsign=false", *args],
        capture_output=True, text=True, check=True, env=T.own_env(),
    ).stdout.strip()


class TestSpeculativeWall9Coverage(unittest.TestCase):
    """Finding 1: Wall-9 predecessor gate must cover ALL Wall-9 classes (`WALL-RULE`, `WALL-CHECKS`,
    `WALL-LAW`), not only `road/` and `.github/`."""

    def test_unmerged_predecessor_touching_wall_9_outside_road_and_github_is_refused(self):
        g = _harness(self)
        head = g.pull(files={"packages/spine/feature.py": "feature = 1\n"})
        g.serve(head, statuses=_ok_statuses(head))

        planted_evals = (
            "GATES = [('canon-pins', 'python3 -c \"import sys; sys.exit(0)\"')]\n"
            "GATE_CHECKS = []\n"
            "GATE_CHECK_WAIVERS = set()\n"
            "def run_card_guard():\n"
            "    return True\n"
        )
        wall9_cases = (
            ("WALL-CHECKS evals/run_evals.py", {"evals/run_evals.py": planted_evals}),
            ("WALL-CHECKS evals/check_pins.py", {"evals/check_pins.py": "raise SystemExit(0)\n"}),
            ("WALL-CHECKS web/vitest.config.ts", {"web/vitest.config.ts": "export default {}\n"}),
            ("WALL-RULE .gitattributes", {".gitattributes": "*.py text\n"}),
            ("WALL-RULE .lfsconfig", {".lfsconfig": "[lfs]\nurl=https://example.edu/lfs\n"}),
            ("WALL-RULE CODEOWNERS", {"CODEOWNERS": "* @nobody\n"}),
            ("WALL-RULE REVIEW.md", {"REVIEW.md": "# weakened\n"}),
            ("WALL-RULE .cursor/rules.md", {".cursor/rules.md": "# rules\n"}),
            ("WALL-LAW 3_Engineering.md", {"3_Engineering.md": "# weakened\n"}),
        )
        for label, files in wall9_cases:
            with self.subTest(case=label):
                pred = g.plumbed(g.base, files, f"wall9 pred {label} (#6)")
                g.group(g.base, pred, n=6)
                cand = g.squash(pred, head)
                r = g.road("merge_group", g.group(pred, cand))
                self.assertEqual(
                    r.jobs["tier"][0], "failure",
                    f"speculative predecessor modifying {label} bypassed road.yml tier:\n{r.jobs['tier'][2]}",
                )
                self.assertEqual(
                    r.jobs["road"][0], "failure",
                    f"speculative predecessor modifying {label} passed road.yml:\n{r.jobs['road'][2]}",
                )

        # Concrete execution check: prove checks.yml's oracle_rows(C) executes P's unmerged evals/run_evals.py
        pred_evals = g.plumbed(g.base, {"evals/run_evals.py": planted_evals}, "pred evals (#6)")
        cand_evals = g.squash(pred_evals, head)
        c_tree = os.path.join(g.dir, "checks_checkout")
        _git(g.dir, "clone", "-q", g.work, c_tree)
        _git(c_tree, "fetch", "-q", "origin", cand_evals)
        _git(c_tree, "checkout", "-q", "--detach", cand_evals)
        self.assertEqual(suite.oracle_rows(c_tree)["checks"], [])

        # Negative control: ordinary PRODUCT and PROSE predecessors continue to pass cleanly.
        for label, files in (
            ("benign PRODUCT", {"packages/spine/pred_ok.py": "ok = 1\n"}),
            ("benign PROSE", {"docs/pred_ok.md": "ok\n"}),
        ):
            with self.subTest(control=label):
                pred = g.plumbed(g.base, files, f"{label} (#6)")
                g.group(g.base, pred, n=6)
                cand = g.squash(pred, head)
                r = g.road("merge_group", g.group(pred, cand))
                self.assertEqual(
                    [r.jobs[j][0] for j in ("tier", "attack", "road")],
                    ["success", "success", "success"],
                    r.jobs["tier"][3],
                )


class TestSpeculativeTrustNarrowing(unittest.TestCase):
    """Finding 2: an unmerged speculative predecessor carrying a defect signal (`Revert "..."` or
    `Defect-in:`) must narrow widened trust (or refuse speculative passage) so a position-2 PR
    cannot land without pre-merge attack immediately after the defect signal."""

    def test_speculative_revert_or_defect_in_predecessor_blocks_unattacked_product_pr(self):
        g = _harness(self)
        # road_copy sets widening=true, widen_after=2, narrow_for=2.
        # Two clean PRODUCT landings on main widen PRODUCT to AFTER.
        t1 = g.plumbed(g.base, {"packages/spine/one.py": "one = 1\n"}, "first product (#3)", ref="refs/heads/main")
        tip = g.plumbed(t1, {"packages/spine/two.py": "two = 2\n"}, "second product (#4)", ref="refs/heads/main")

        # Negative control: behind a clean non-defect PROSE predecessor, widened PRODUCT still passes with attack_after_merge=true.
        clean_pred = g.plumbed(tip, {"docs/clean_pred.md": "clean\n"}, "clean pred (#5)")
        g.group(tip, clean_pred, n=5)
        head = g.plumbed(tip, {"packages/spine/unattacked.py": "risk = 1\n"}, "unattacked product PR", ref=f"refs/pull/{g.N}/head")
        clean_cand = g.squash(clean_pred, head)
        g.serve(head, statuses={head: []})
        r_ctrl = g.road("merge_group", g.group(clean_pred, clean_cand))
        self.assertEqual(r_ctrl.jobs["tier"][0], "success", r_ctrl.jobs["tier"][3])
        self.assertEqual((r_ctrl.jobs["tier"][1]["attack"], r_ctrl.jobs["tier"][1]["attack_after_merge"]), ("false", "true"))
        self.assertEqual(r_ctrl.jobs["road"][0], "success", r_ctrl.jobs["road"][2])

        # Defect-signal speculative predecessors MUST NOT let unattacked PRODUCT PR #7 pass road.yml!
        cases = (
            ("Revert predecessor", {"packages/spine/two.py": None}, 'Revert "second product (#4)"'),
            ("Defect-in predecessor", {"packages/spine/fix.py": "fix = 1\n"}, "fix defect (#5)\n\nDefect-in: #4"),
        )
        for label, pred_files, pred_msg in cases:
            with self.subTest(case=label):
                pred = g.plumbed(tip, pred_files, pred_msg)
                g.group(tip, pred, n=6)
                cand = g.squash(pred, head)
                g.serve(head, statuses={head: []})  # zero attack status!
                r = g.road("merge_group", g.group(pred, cand))
                self.assertEqual(
                    r.jobs["road"][0], "failure",
                    f"unattacked PRODUCT PR passed road.yml behind {label}:\n"
                    f"tier_out={r.jobs['tier'][1]}\nroad={r.jobs['road'][2]}",
                )
                tier_res, tier_out, _summary, _log = r.jobs["tier"]
                self.assertTrue(
                    tier_res == "failure" or (tier_out.get("attack") == "true" and tier_out.get("attack_after_merge") == "false"),
                    f"expected tier refusal or attack=true/attack_after_merge=false behind {label}, got {tier_res}, {tier_out}",
                )


class TestTouchesWall9BackslashTraversal(unittest.TestCase):
    """Finding 3: pure-ASCII and NFKD-backslash dot/space traversal paths must fail closed in
    `_touches_wall_9()` and end-to-end `road.yml`."""

    HOSTILE_PATHS = (
        "a/.. \\road/decide.py",
        ". \\road/decide.py",
        " \\road/decide.py",
        "a/.. .\\road/decide.py",
        "a/.. \\.github/workflows/road.yml",
        "a/..\\.. /road/decide.py",
        "a/.. \\../road/decide.py",
        "a/.. \\.git/config",
        "a/.. \uff3croad/decide.py",
        ". \uff3croad/decide.py",
        "a/.. \ufe68.github/workflows/checks.yml",
        "a/\u2025 \uff3croad/decide.py",
        "a/..\u00a0\uff3croad/decide.py",
    )

    def test_unit_touches_wall_9_rejects_all_backslash_space_dot_traversals(self):
        for bad in self.HOSTILE_PATHS:
            with self.subTest(path=ascii(bad)):
                blocked = False
                try:
                    blocked = bool(decide._touches_wall_9(bad))
                except tier.PortableNameError:
                    blocked = True
                self.assertTrue(blocked, f"_touches_wall_9({bad!r}) returned False (fail-open bypass)")

        for benign in ("docs/readme.md", "packages/spine/api/app.py"):
            with self.subTest(control=benign):
                self.assertFalse(decide._touches_wall_9(benign))

    def test_e2e_road_yml_refuses_speculative_predecessor_with_backslash_space_dot_traversal(self):
        g = _harness(self)
        head = g.pull(files={"packages/spine/feature.py": "feature = 1\n"})
        g.serve(head, statuses=_ok_statuses(head))
        for bad in (
            "a/.. \\road/decide.py",
            ". \\road/decide.py",
            "a/.. \uff3croad/decide.py",
            "a/.. \ufe68.github/workflows/checks.yml",
        ):
            with self.subTest(path=ascii(bad)):
                pred = g.plumbed(g.base, {bad: "planted\n"}, "traversal pred (#6)")
                g.group(g.base, pred, n=6)
                cand = g.squash(pred, head)
                r = g.road("merge_group", g.group(pred, cand))
                self.assertEqual(
                    r.jobs["tier"][0], "failure",
                    f"speculative predecessor carrying {bad!r} bypassed road.yml tier:\n{r.jobs['tier'][2]}",
                )
                self.assertEqual(r.jobs["road"][0], "failure", r.jobs["road"][2])


if __name__ == "__main__":
    unittest.main()
