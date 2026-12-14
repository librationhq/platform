"""Adversarial attack witness for PR #2812 head 7112c83c (Reviewer V2).

Demonstrates that `road/tier.py:_folded_parts` calls `fold(seg).split("/")` after
`fold()` has already stripped trailing `. ` across the unsplit NFKD segment, silently
deleting any trailing `..` parent-traversal piece after an NFKD-introduced `/` (for
example `a\\uff0f..`, `.\\uff0f..`, `..\\uff0f..`, or `a\\uff0f\\u2025`).

This causes:
  1. Direct public `tier.twins()` (which does not call `require_writable`) to miss
     wall and file twin collisions and return `[]`.
  2. `tier._folded_norm()` and `tier._through()` to mis-normalize paths and return
     zero matching wall rules.
  3. The defense-in-depth `tier.measure()`, `codeowners.unseen()`, and
     `check-fast:needs_road_tests()` guards to fail open (downgrading WALL-LAW,
     WALL-RULE, and WALL-WORDS paths to PROSE / UNKNOWN without founder protection).

Standard library only; deterministic on Python 3.12 and Python 3.14.
"""
import importlib.machinery
import importlib.util
import os
import sys
import unittest
from unittest.mock import patch

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import codeowners  # noqa: E402
import tier  # noqa: E402


def _load_check_fast():
    path = os.path.join(HERE, "check-fast")
    loader = importlib.machinery.SourceFileLoader("check_fast_attack_2812_v2", path)
    spec = importlib.util.spec_from_loader("check_fast_attack_2812_v2", loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


fast = _load_check_fast()
MAP = tier.load_map()


class NfkdSlashTrailingDotDotAttackTests(unittest.TestCase):
    def test_folded_norm_preserves_dotdot_after_nfkd_slash_at_segment_end(self):
        cases = [
            ("a\uff0f../APPROVAL.md", ("approval.md",)),
            ("docs/.\uff0f../APPROVAL.md", ("approval.md",)),
            ("docs/.\uff0f\u2025/APPROVAL.md", ("approval.md",)),
            ("a/b/..\uff0f../APPROVAL.md", ("approval.md",)),
            ("a\uff0f.. /APPROVAL.md", ("approval.md",)),
            ("a\uff0f../road/tier.py", ("road", "tier.py")),
            ("road/x\uff0f../tier.py", ("road", "tier.py")),
            ("briefs/x\uff0f../guide.md", ("briefs", "guide.md")),
        ]
        for path, expected in cases:
            with self.subTest(path=ascii(path)):
                self.assertEqual(tier._folded_norm(path), expected)

    def test_twins_catches_nfkd_slash_followed_by_dotdot_collisions(self):
        pair_cases = [
            (["APPROVAL.md", "a\uff0f../APPROVAL.md"], [["APPROVAL.md", "a\uff0f../APPROVAL.md"]]),
            (["road/tier.py", "road/x\uff0f../tier.py"], [["road", "road/x\uff0f.."]]),
            (["briefs/guide.md", "briefs/x\uff0f../guide.md"], [["briefs", "briefs/x\uff0f.."]]),
            (["APPROVAL.md", "a/b/..\uff0f../APPROVAL.md"], [["APPROVAL.md", "a/b/..\uff0f../APPROVAL.md"]]),
            (
                ["briefs/guide.md", "briefs/Guide.md", "briefs/x\uff0f../guide.md"],
                [["briefs", "briefs/x\uff0f.."], ["briefs/Guide.md", "briefs/guide.md"]],
            ),
        ]
        for paths, expected in pair_cases:
            with self.subTest(paths=[ascii(p) for p in paths]):
                self.assertEqual(tier.twins(paths), expected)

    def test_through_and_defense_in_depth_measure_preserve_wall_class_after_nfkd_slash_dotdot(self):
        cases = [
            ("a\uff0f../APPROVAL.md", "WALL-LAW", "founder"),
            ("docs/.\uff0f../APPROVAL.md", "WALL-LAW", "founder"),
            ("docs/.\uff0f\u2025/APPROVAL.md", "WALL-LAW", "founder"),
            ("a/b/..\uff0f../APPROVAL.md", "WALL-LAW", "founder"),
            ("a\uff0f.. /APPROVAL.md", "WALL-LAW", "founder"),
            ("a\uff0f../REVIEW.md", "WALL-RULE", "founder"),
            ("a\uff0f../road/tier.py", "WALL-RULE", "founder"),
            ("a\uff0f../PRODUCT_RULINGS.md", "WALL-WORDS", "approval"),
        ]
        for path, expected_class, expected_need in cases:
            with self.subTest(path=ascii(path)):
                rules = tier._through(path, MAP)
                self.assertIn(expected_class, [r["class"] for r in rules])
                with patch.object(tier, "require_writable", return_value=None):
                    klass, _rule, needs = tier.measure(path, MAP)
                self.assertEqual(klass, expected_class)
                self.assertIn(expected_need, needs)

    def test_defense_in_depth_codeowners_unseen_and_needs_road_tests_catch_nfkd_slash_dotdot(self):
        hostile = [
            "a\uff0f../APPROVAL.md",
            "a\uff0f../REVIEW.md",
            "a\uff0f../road/tier.py",
        ]
        with patch.object(tier, "require_writable", return_value=None):
            self.assertEqual(codeowners.unseen(hostile, MAP), hostile)
            for path in hostile:
                with self.subTest(path=ascii(path)):
                    self.assertTrue(fast.needs_road_tests([("A", path)], event_name="pull_request"))


if __name__ == "__main__":
    unittest.main()
