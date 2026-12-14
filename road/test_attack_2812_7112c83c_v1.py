"""Adversarial attack witnesses for PR #2812 (head 7112c83c1d8cbe43e7ee50ac1c55b15c21c68977).

Defect 1 (road/tier.py:322-328, `_folded_parts`):
  `_folded_parts` calls `fold(seg)` before splitting on NFKD-introduced `/`. Because `fold(seg)`
  strips trailing `. ` across the whole raw segment (`s.rstrip(". ") or s`), any parent-traversal
  segment (`..`, `\u2025`, `.\u200b.`, `.. `) immediately following an NFKD `/` at the end of a
  raw `/`-delimited segment (e.g. `briefs\uff0f../APPROVAL.md`) is silently stripped to `""`
  (`"briefs/.."` -> `"briefs/"` -> `["briefs", ""]`). This breaks `_folded_norm`, `_through`,
  and `twins` directly (without any patching), and breaks PR #2812's own defense-in-depth contract
  across `measure`, `codeowners.unseen`, and `road/check-fast`'s `needs_road_tests`.

Defect 2 (road/tier.py:444, `twins`):
  `twins()` computes folder ancestors solely by splitting on literal ASCII `/` (`p.split("/")`),
  so a file colliding with an NFKD-introduced folder prefix (e.g. `APPROVAL.md` vs
  `APPROVAL.md\uff0fnote.md`, or `briefs/guide.md` vs `briefs/guide.md\uff0fsub`) returns `[]`.

Standard library only; runs on Python 3.12 and Python 3.14.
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
    loader = importlib.machinery.SourceFileLoader("check_fast_attack_2812_v1", path)
    spec = importlib.util.spec_from_loader("check_fast_attack_2812_v1", loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


fast = _load_check_fast()
MAP = tier.load_map()


class Attack2812NfkdSlashFoldingTests(unittest.TestCase):
    def test_nfkd_slash_dotdot_preserved_in_folded_norm_through_and_twins(self):
        cases = [
            ("briefs\uff0f../APPROVAL.md", ("approval.md",), "APPROVAL.md", "WALL-LAW", True),
            ("briefs\uff0f\u2025/APPROVAL.md", ("approval.md",), "APPROVAL.md", "WALL-LAW", True),
            ("briefs\uff0f.\u200b./APPROVAL.md", ("approval.md",), "APPROVAL.md", "WALL-LAW", True),
            ("briefs\uff0f.. /APPROVAL.md", ("approval.md",), "APPROVAL.md", "WALL-LAW", True),
            ("briefs/\uff0f../APPROVAL.md", ("approval.md",), "APPROVAL.md", "WALL-LAW", True),
            ("briefs\uff0f../REVIEW.md", ("review.md",), "REVIEW.md", "WALL-RULE", True),
            ("briefs/sub\uff0f../..\uff0froad/tier.py", ("road", "tier.py"), "road/tier.py", "WALL-RULE", False),
            ("road/sub\uff0f../tier.py", ("road", "tier.py"), "road/tier.py", "WALL-RULE", False),
        ]
        for path, want_norm, twin_target, want_class, exact_pair in cases:
            with self.subTest(path=ascii(path)):
                self.assertEqual(tier._folded_norm(path), want_norm)
                through_classes = [r["class"] for r in tier._through(path, MAP)]
                self.assertIn(want_class, through_classes)
                found_twins = tier.twins([twin_target, path])
                self.assertTrue(found_twins, f"twins missed collision between {twin_target!r} and {path!r}")
                if exact_pair:
                    self.assertIn(sorted([twin_target, path]), found_twins)

    def test_defense_in_depth_measure_unseen_and_needs_road_tests_on_nfkd_slash_dotdot(self):
        cases = [
            ("briefs\uff0f../APPROVAL.md", "WALL-LAW", "founder", True),
            ("briefs\uff0f\u2025/APPROVAL.md", "WALL-LAW", "founder", True),
            ("briefs\uff0f.\u200b./APPROVAL.md", "WALL-LAW", "founder", True),
            ("briefs\uff0f../REVIEW.md", "WALL-RULE", "founder", True),
            ("briefs/sub\uff0f../..\uff0froad/tier.py", "WALL-RULE", "founder", True),
            ("briefs\uff0f../PRODUCT_RULINGS.md", "WALL-WORDS", "approval", False),
        ]
        with patch.object(tier, "require_writable", return_value=None):
            for path, want_class, want_need, expect_unseen in cases:
                with self.subTest(path=ascii(path)):
                    klass, _rule, needs = tier.measure(path, MAP)
                    self.assertEqual(klass, want_class)
                    self.assertIn(want_need, needs)
                    if expect_unseen:
                        self.assertEqual(codeowners.unseen([path], MAP), [path])
                    self.assertTrue(fast.needs_road_tests([("A", path)], event_name="pull_request"))

            # Non-wall road-test trigger files must also remain detected after NFKD-slash + dotdot folding.
            for trigger in (
                "briefs/sub\uff0f../..\uff0fDockerfile",
                "briefs/sub\uff0f../..\uff0fdb/bootstrap.py",
                "briefs\uff0f../ROUTINE_OPERATIONS.md",
            ):
                with self.subTest(trigger=ascii(trigger)):
                    self.assertTrue(fast.needs_road_tests([("A", trigger)], event_name="pull_request"))

    def test_twins_catches_file_vs_nfkd_slash_folder_collision(self):
        for file_path, nested_path in (
            ("APPROVAL.md", "APPROVAL.md\uff0fnote.md"),
            ("road/tier.py", "road/tier.py\uff0fx"),
            ("briefs/guide.md", "briefs/guide.md\uff0fsub"),
            ("briefs/guide.md", "briefs/GUIDE.md\uff0fsub"),
        ):
            with self.subTest(pair=(file_path, ascii(nested_path))):
                self.assertTrue(
                    tier.twins([file_path, nested_path]),
                    f"twins missed file-vs-NFKD-folder collision: {file_path!r} vs {nested_path!r}",
                )
        # Negative control: clean distinct paths remain twin-free.
        self.assertEqual(tier.twins(["briefs/guide.md", "briefs/other.md", "road/tier.py"]), [])


if __name__ == "__main__":
    unittest.main()
