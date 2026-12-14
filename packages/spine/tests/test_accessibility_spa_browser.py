"""Headless Chromium WCAG 2.2 A/AA audit of the bundled member & console SPA (#454, #750).

Runs `node src/a11y.chromium.mjs --spa` across 1280/640/320 light and 1280 dark
viewports covering all 24 fictional SPA surfaces. Under `CI=true` or
`LIBRATION_REQUIRE_BROWSER=1`, missing Chromium fails closed; locally without
Chromium installed, skips explicitly via `self.skipTest` (matching
`test_accessibility_pages.py`).
"""
import json
import os
import pathlib
import shutil
import subprocess
import unittest

from packages.spine.tests.accessibility_browser_fixtures import COLD_RUNNER_BROWSER_DEADLINES

REPO = pathlib.Path(__file__).resolve().parents[3]


class SpaBrowserAccessibilityTest(unittest.TestCase):
    def test_spa_wcag22_browser_checks_in_chromium(self):
        node = shutil.which("node")
        self.assertIsNotNone(node, "Node is required to run the SPA accessibility audit")
        run = subprocess.run(
            [node, "src/a11y.chromium.mjs", "--spa"],
            cwd=REPO / "web",
            capture_output=True,
            text=True,
            env={**os.environ, **COLD_RUNNER_BROWSER_DEADLINES},
            timeout=240,
            check=False,
        )
        result = json.loads(run.stdout) if run.stdout.strip() else {}
        if "unavailable" in result and run.returncode == 0:
            self.skipTest(result["unavailable"])
        self.assertEqual(
            run.returncode,
            0,
            f"a11y.chromium.mjs --spa exited {run.returncode}: {run.stderr.strip() or run.stdout.strip()}",
        )
        runs = result.get("runs")
        self.assertIsInstance(runs, list)
        self.assertEqual(
            [(entry["width"], entry["theme"]) for entry in runs],
            [(1280, "light"), (640, "light"), (320, "light"), (1280, "dark")],
        )
        for entry in runs:
            width = entry["width"]
            theme = entry["theme"]
            report = entry["report"]
            with self.subTest(width=width, theme=theme):
                self.assertEqual(report["viewport"], width)
                self.assertEqual(report["colorScheme"], theme)
                self.assertEqual(
                    report["controls"],
                    {"sized": True, "undersized": True, "uncovered": True, "covered": True},
                )
                paths = report["paths"]
                self.assertTrue({"/", "/console", "/emergency-help"}.issubset(set(paths)), paths)
                expected_surfaces = [
                    "served help before scripts",
                    *paths,
                    "intake guidance elevated",
                    "report sending",
                    "report failed",
                    "report admitted without receipt",
                    "report queued",
                    "report admitted with receipt",
                    "contest sending",
                    "contest request failed",
                    "contest reply",
                    "deflection queued",
                    "deflection without receipt",
                    "deflection seal pending",
                    "deflection seal failed",
                    "deflection seal retrying",
                    "appeal deflection confirmed",
                    "populated console and selected card",
                    "/console out",
                    "sandbox sign-in refused",
                    "retired sign-in campus handoff",
                    "/console degraded",
                    "router not found",
                    "registered render error",
                ]
                self.assertEqual([row["surface"] for row in report["surfaces"]], expected_surfaces)
                self.assertEqual(report["readErrors"], [])
                self.assertTrue(
                    (report.get("retiredFocus") or {}).get("visibleCampusLink"),
                    "retired sign-in moves focus to the visible campus link",
                )
                self.assertTrue(
                    (report.get("pendingContest") or {}).get("focusRetained"),
                    "pending contest status has visible focus",
                )
                for row in report["surfaces"]:
                    surface = row["surface"]
                    with self.subTest(width=width, theme=theme, surface=surface):
                        self.assertGreater(row["passes"], 0, f"{surface}: no applicable passing axe rule")
                        self.assertEqual(row["violations"], [], f"{surface}: WCAG violations")
                        self.assertEqual(row["incomplete"], [], f"{surface}: unresolved axe results")
                        self.assertEqual(
                            row["focus"]["failures"],
                            [],
                            f"{surface}: focus target missing or fully covered",
                        )
                        if width == 320:
                            self.assertEqual(
                                row["horizontalOverflow"],
                                0,
                                f"{surface}: horizontal overflow at 320 CSS px",
                            )


if __name__ == "__main__":
    unittest.main()
