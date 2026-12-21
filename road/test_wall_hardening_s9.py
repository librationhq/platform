"""Positive, adversarial, and negative-control tests for section 9 road/ core hardening.

Covers Unicode path hardening (`road/tier.py`, `road/codeowners.py`), `road/check-fast` triggers and
test discovery, nested harness globs (`road/path_map.toml`, `.github/CODEOWNERS`), and creator login
validation in `road/attack_status.py`.

Standard library only; runs on Python 3.12 and Python 3.14.
"""
import importlib.machinery
import importlib.util
import json
import os
import sys
import tempfile
import unittest
from unittest.mock import patch

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import attack_status  # noqa: E402
import codeowners  # noqa: E402
import tier  # noqa: E402


def _load_check_fast():
    path = os.path.join(HERE, "check-fast")
    loader = importlib.machinery.SourceFileLoader("check_fast_s9", path)
    spec = importlib.util.spec_from_loader("check_fast_s9", loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


fast = _load_check_fast()
MAP = tier.load_map()
SHA = "a" * 40


class Item1UnicodePathHardeningTests(unittest.TestCase):
    def test_require_writable_refuses_folded_empty_dot_dotdot_and_nfkd_slash_segments(self):
        hostile = [
            "\u200b",
            ".\u200b",
            "\ufe52",
            ".\u200b.",
            "\ufe52\ufe52",
            ".\u200b/APPROVAL.md",
            "\u200b/APPROVAL.md",
            "docs/.\u200b./APPROVAL.md",
            "docs/.\u200b./.\u200b./APPROVAL.md",
            "packages/spine/.\u200b./.\u200b./road/tier.py",
            ".\u200b/REVIEW.md",
            ".\u200b/PRODUCT_RULINGS.md",
            ".\u200b /APPROVAL.md",
            ".\u200b/../APPROVAL.md",
            "road\uff0ftier.py",
            ".\uff0fAPPROVAL.md",
            "briefs\uff0fguide.md",
            "notes/item\u2100file.md",
            "notes/item\u2101file.md",
            "notes/item\u2105file.md",
            "notes/item\u2106file.md",
            "notes/.git\u200b/config",
            "notes/GIT~1/config",
        ]
        for path in hostile:
            with self.subTest(path=ascii(path)):
                with self.assertRaises(tier.UnwritablePathError) as ctx:
                    tier.require_writable(path)
                self.assertNotIn(path, str(ctx.exception))
                computed = tier.compute([("A", path)], MAP)
                self.assertTrue(computed["needs"]["suite"])
                self.assertTrue(computed["needs"]["attack"])
                self.assertTrue(computed["needs"]["founder"])
                self.assertNotIn(path, json.dumps(computed, ensure_ascii=False))

    def test_require_writable_negative_controls_allow_ordinary_and_normalized_paths(self):
        for path in (
            "docs/guide.md",
            "packages/spine/walk.py",
            "./APPROVAL.md",
            "road//tier.py",
            "web/../docs/note.md",
            "notes/Re\u0301sume\u0301.md",
            "",
            "../outside",
        ):
            with self.subTest(path=ascii(path)):
                tier.require_writable(path)

    def test_through_and_measure_preserve_wall_classes_after_folded_renormalization(self):
        cases = [
            (".\u200b/APPROVAL.md", "WALL-LAW", "founder"),
            ("\u200b/APPROVAL.md", "WALL-LAW", "founder"),
            ("docs/.\u200b./APPROVAL.md", "WALL-LAW", "founder"),
            ("docs/.\u200b./.\u200b./APPROVAL.md", "WALL-LAW", "founder"),
            (".\uff0fAPPROVAL.md", "WALL-LAW", "founder"),
            (".\u200b/REVIEW.md", "WALL-RULE", "founder"),
            (".\u200b/PRODUCT_RULINGS.md", "WALL-WORDS", "approval"),
            ("packages/spine/.\u200b./.\u200b./road/tier.py", "WALL-RULE", "founder"),
            ("road\uff0ftier.py", "WALL-RULE", "founder"),
            ("road.\uff0ftier.py", "WALL-RULE", "founder"),
            ("APPROVAL.md/.\u200b./notes.md", "WALL-LAW", "founder"),
            ("road/.\u200b./notes.md", "WALL-RULE", "founder"),
            (".\u200b/road", "WALL-RULE", "founder"),
        ]
        for path, expected_class, expected_need in cases:
            with self.subTest(path=ascii(path)):
                rules = tier._through(path, MAP)
                self.assertIn(expected_class, [r["class"] for r in rules])
                # Defense-in-depth: even if require_writable were bypassed, measure() must keep the wall class.
                with patch.object(tier, "require_writable", return_value=None):
                    klass, _rule, needs = tier.measure(path, MAP)
                self.assertEqual(klass, expected_class)
                self.assertIn(expected_need, needs)

    def test_twins_catches_nfkd_slash_and_dot_folded_collisions_without_decoy_masking(self):
        decoy_case = tier.twins(["briefs/guide.md", "briefs/Guide.md", "briefs\uff0fguide.md"])
        self.assertEqual(decoy_case, [["briefs/Guide.md", "briefs/guide.md", "briefs\uff0fguide.md"]])

        dot_case = tier.twins(["APPROVAL.md", ".\u200b/APPROVAL.md"])
        self.assertEqual(dot_case, [[".\u200b/APPROVAL.md", "APPROVAL.md"]])

        parent_dotdot_case = tier.twins(["APPROVAL.md", "docs/.\u200b./APPROVAL.md"])
        self.assertEqual(parent_dotdot_case, [["APPROVAL.md", "docs/.\u200b./APPROVAL.md"]])

        slash_case = tier.twins(["road/tier.py", "road\uff0ftier.py"])
        self.assertEqual(slash_case, [["road/tier.py", "road\uff0ftier.py"]])

        mixed_folder_and_sibling = tier.twins(["Briefs/guide.md", "Briefs/Guide.md", "briefs/guide.md"])
        self.assertEqual(mixed_folder_and_sibling, [["Briefs", "briefs"], ["Briefs/Guide.md", "Briefs/guide.md"]])

        mixed_folder_and_decoy = tier.twins(["Briefs/guide.md", "briefs/guide.md", "briefs\uff0fguide.md"])
        self.assertEqual(
            mixed_folder_and_decoy,
            [["Briefs", "briefs"], ["Briefs/guide.md", "briefs/guide.md", "briefs\uff0fguide.md"]],
        )

        # Negative controls: first-meeting folder twins do not duplicate child matches; clean trees return [].
        self.assertEqual(tier.twins(["Briefs/a.md", "briefs/a.md"]), [["Briefs", "briefs"]])
        self.assertEqual(tier.twins(["briefs/guide.md", "briefs/notes.md", "road/tier.py"]), [])

    def test_codeowners_unseen_and_check_fast_needs_road_tests_cover_folded_wall_paths(self):
        hostile = [
            ".\u200b/REVIEW.md",
            ".\u200b/APPROVAL.md",
            "\u200b/APPROVAL.md",
            "docs/.\u200b./APPROVAL.md",
            ".\uff0fAPPROVAL.md",
            ".\u200b/PRODUCT_RULINGS.md",
            "packages/spine/.\u200b./.\u200b./road/tier.py",
            "road\uff0ftier.py",
        ]
        for path in hostile:
            with self.subTest(path=ascii(path)):
                self.assertTrue(fast.needs_road_tests([("A", path)], event_name="pull_request"))
                with self.assertRaises(tier.UnwritablePathError):
                    codeowners.unseen([path], MAP)

        # Defense-in-depth on codeowners.unseen even if require_writable were bypassed.
        founder_hostile = [
            ".\u200b/APPROVAL.md",
            ".\uff0fAPPROVAL.md",
            ".\u200b/REVIEW.md",
            "packages/spine/.\u200b./.\u200b./road/tier.py",
            "road\uff0ftier.py",
        ]
        with patch.object(tier, "require_writable", return_value=None):
            self.assertEqual(codeowners.unseen(founder_hostile, MAP), founder_hostile)
        self.assertFalse(fast.needs_road_tests([("M", "docs/plain_note.md")], event_name="pull_request"))


class Item3CheckFastTriggerAndDiscoveryTests(unittest.TestCase):
    def test_floor_test_and_extra_files_trigger_road_tests(self):
        for path in (
            "README.md",
            "readme.md",
            "packages/spine/tests/test_policy_floors.py",
            "web/src/review_response_words.json",
            "exchange/DERIVED-FLOORS-PACKET-r2.md",
            "db/bootstrap.py",
            "DB/Bootstrap.py",
            "db/__init__.py",
            "Dockerfile",
            "dockerfile",
            "ROUTINE_OPERATIONS.md",
            "routine_operations.md",
        ):
            with self.subTest(path=path):
                self.assertTrue(fast.needs_road_tests([("M", path)], event_name="pull_request"))

        # Negative controls: ordinary non-walled product/test/prose changes remain fast on pull_request.
        for skipped in (
            "packages/spine/walk.py",
            "packages/spine/tests/test_plain.py",
            "docs/plain_note.md",
            "web/src/App.tsx",
        ):
            with self.subTest(skipped=skipped):
                self.assertFalse(fast.needs_road_tests([("M", skipped)], event_name="pull_request"))

    def test_road_tests_ignores_directories_matching_test_glob(self):
        with tempfile.TemporaryDirectory() as tmp:
            road_dir = os.path.join(tmp, "road")
            os.makedirs(os.path.join(road_dir, "test_fake.py"))
            with open(os.path.join(road_dir, "test_real.py"), "w", encoding="utf-8") as fh:
                fh.write("import unittest\n")
            self.assertEqual(fast.road_tests(tmp), ["road/test_real.py"])


class Item4HarnessGlobsAndAttackStatusHardeningTests(unittest.TestCase):
    def test_nested_cursor_devin_windsurf_are_wall_rule_and_codeowned(self):
        for path in (
            ".cursor/rules.md",
            "packages/spine/.cursor/rules.md",
            ".devin/config.json",
            "web/.devin/config.json",
            ".windsurf/rules.md",
            "a/b/.windsurf/rules.md",
            "web/.CURSOR/rules.md",
            "web/.Devin/config.json",
            "web/.WindSurf/rules.md",
        ):
            with self.subTest(path=path):
                klass, _rule, needs = tier.measure(path, MAP)
                self.assertEqual(klass, "WALL-RULE")
                self.assertEqual(needs, ("suite", "attack", "founder"))

        rendered = codeowners.render(MAP)
        with open(os.path.join(ROOT, ".github", "CODEOWNERS"), encoding="utf-8") as fh:
            actual = fh.read()
        self.assertEqual(actual, rendered)
        for pattern in ("**/.cursor/", "**/.devin/", "**/.windsurf/"):
            self.assertIn(pattern, rendered)
        self.assertEqual(
            codeowners.unseen(["packages/spine/.cursor/x", "web/.devin/x", "a/b/.windsurf/x"], MAP),
            [],
        )
        self.assertEqual(codeowners.unseen(["web/.Cursor/x"], MAP), ["web/.Cursor/x"])

    def test_attack_status_counting_rejects_missing_empty_or_invalid_creator_even_when_unbound(self):
        url = f"https://api.github.com/repos/o/r/statuses/{SHA}"
        base = {"context": "attack", "state": "success", "url": url}
        bad_statuses = [
            dict(base),
            {**base, "creator": None},
            {**base, "creator": {}},
            {**base, "creator": {"login": None}},
            {**base, "creator": {"login": ""}},
            {**base, "creator": {"login": "   "}},
            {**base, "creator": "not-a-dict"},
            {**base, "creator": {"login": 42}},
            {**base, "creator": {"login": "github-actions[bot]"}},
            {**base, "creator": {"login": " github-actions[bot] "}},
        ]
        for ctx in ("attack", "approval"):
            with self.subTest(context=ctx):
                items = [{**s, "context": ctx} for s in bad_statuses]
                self.assertEqual(attack_status.counting(items, ("", True), SHA, context=ctx), [])
                good = {**base, "context": ctx, "creator": {"login": "fictional-reviewer"}}
                self.assertEqual(attack_status.counting([*items, good], ("", True), SHA, context=ctx), [good])
                self.assertEqual(
                    attack_status.counting([good], ("fictional-reviewer", False), SHA, context=ctx),
                    [good],
                )
                self.assertEqual(
                    attack_status.counting([good], ("other-reviewer", False), SHA, context=ctx),
                    [],
                )

    def test_nfkd_slash_dotdot_and_file_vs_nfkd_folder_twins_r2(self):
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
                self.assertIn(want_class, [r["class"] for r in tier._through(path, MAP)])
                found = tier.twins([twin_target, path])
                self.assertTrue(found)
                if exact_pair:
                    self.assertIn(sorted([twin_target, path]), found)

        with patch.object(tier, "require_writable", return_value=None):
            for path, want_class, want_need, expect_unseen in (
                ("briefs\uff0f../APPROVAL.md", "WALL-LAW", "founder", True),
                ("briefs\uff0f\u2025/APPROVAL.md", "WALL-LAW", "founder", True),
                ("briefs\uff0f.\u200b./APPROVAL.md", "WALL-LAW", "founder", True),
                ("briefs\uff0f../REVIEW.md", "WALL-RULE", "founder", True),
                ("briefs/sub\uff0f../..\uff0froad/tier.py", "WALL-RULE", "founder", True),
                ("briefs\uff0f../PRODUCT_RULINGS.md", "WALL-WORDS", "approval", False),
            ):
                with self.subTest(defense=ascii(path)):
                    klass, _rule, needs = tier.measure(path, MAP)
                    self.assertEqual(klass, want_class)
                    self.assertIn(want_need, needs)
                    if expect_unseen:
                        self.assertEqual(codeowners.unseen([path], MAP), [path])
                    self.assertTrue(fast.needs_road_tests([("A", path)], event_name="pull_request"))
            for trigger in (
                "briefs/sub\uff0f../..\uff0fDockerfile",
                "briefs/sub\uff0f../..\uff0fdb/bootstrap.py",
                "briefs\uff0f../ROUTINE_OPERATIONS.md",
            ):
                with self.subTest(trigger=ascii(trigger)):
                    self.assertTrue(fast.needs_road_tests([("A", trigger)], event_name="pull_request"))

        for file_path, nested_path in (
            ("APPROVAL.md", "APPROVAL.md\uff0fnote.md"),
            ("road/tier.py", "road/tier.py\uff0fx"),
            ("briefs/guide.md", "briefs/guide.md\uff0fsub"),
            ("briefs/guide.md", "briefs/GUIDE.md\uff0fsub"),
            ("APPROVAL.md", "briefs\uff0f../APPROVAL.md\uff0fnote.md"),
        ):
            with self.subTest(nfkd_folder=(file_path, ascii(nested_path))):
                self.assertTrue(tier.twins([file_path, nested_path]))
        self.assertEqual(tier.twins(["briefs/guide.md", "briefs/other.md", "road/tier.py"]), [])


if __name__ == "__main__":
    unittest.main()
