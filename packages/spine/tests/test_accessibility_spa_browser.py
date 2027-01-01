"""Headless Chromium WCAG 2.2 A/AA audit of the bundled member & console SPA (#454, #750).

Runs `node src/a11y.chromium.mjs --spa` across 1280/640/320 light and 1280 dark
viewports covering all 26 fictional SPA surfaces. Under `CI=true` or
`LIBRATION_REQUIRE_BROWSER=1`, missing Chromium fails closed; locally without
Chromium installed, skips explicitly via `self.skipTest` (matching
`test_accessibility_pages.py`). Broken browsers and invalid deadlines fail
closed in every mode.
"""
import json
import os
import pathlib
import shutil
import signal
import subprocess
import unittest

from packages.spine.tests.accessibility_browser_fixtures import (
    COLD_RUNNER_BROWSER_DEADLINES,
    COMMAND_DEADLINE_VARIABLE,
)

REPO = pathlib.Path(__file__).resolve().parents[3]
WEB = REPO / "web"

AUDIT_DEADLINE_SECONDS = 240
TERMINATION_GRACE_SECONDS = 4

CONSOLE_SURFACES = frozenset({
    "/console",
    "populated console and selected card",
    "/console out",
    "sandbox sign-in refused",
    "retired sign-in campus handoff",
    "/console degraded",
})

# All 68 console sRGB contrast pairs across every gradient stop in both themes
# are mathematically verified >= 4.5:1 by packages/spine/tests/test_console_design.py.
ALLOWED_CONSOLE_CONTRAST_INCOMPLETE_REASONS = frozenset({
    "Element's background color could not be determined due to a background gradient",
    "Element content is too short to determine if it is actual text content",
})

LEDGER_TIME_ARIA_REASON = "aria-label attribute is not well supported on a time with no valid role attribute."


def _signal_process_group(pid: int, sig: int) -> None:
    if hasattr(os, "killpg"):
        try:
            os.killpg(pid, sig)
            return
        except ProcessLookupError:
            return
    try:
        os.kill(pid, sig)
    except ProcessLookupError:
        pass


def _run_spa_driver(
    command: list[str],
    *,
    env: dict[str, str],
    timeout: float = AUDIT_DEADLINE_SECONDS,
    grace_seconds: float = TERMINATION_GRACE_SECONDS,
) -> subprocess.CompletedProcess[str]:
    proc = subprocess.Popen(
        command,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        cwd=WEB,
        encoding="utf-8",
        env=env,
        start_new_session=True,
    )
    try:
        stdout, stderr = proc.communicate(timeout=timeout)
        return subprocess.CompletedProcess(command, proc.returncode, stdout, stderr)
    except subprocess.TimeoutExpired:
        _signal_process_group(proc.pid, signal.SIGTERM)
        try:
            proc.communicate(timeout=grace_seconds)
        except subprocess.TimeoutExpired:
            _signal_process_group(proc.pid, signal.SIGKILL)
            proc.communicate()
        raise


class SpaBrowserAccessibilityTest(unittest.TestCase):
    def test_spa_driver_refuses_invalid_command_deadline(self):
        node = shutil.which("node")
        self.assertIsNotNone(node, "Node is required to run the SPA accessibility audit")
        env = {**os.environ, COMMAND_DEADLINE_VARIABLE: "0"}
        env.pop("CI", None)
        env.pop("LIBRATION_REQUIRE_BROWSER", None)
        run = _run_spa_driver([node, "src/a11y.chromium.mjs", "--spa"], env=env, timeout=30)
        self.assertNotEqual(run.returncode, 0, f"expected non-zero exit, got stdout={run.stdout!r}")
        self.assertIn("must be a whole number", run.stderr)

    def test_spa_driver_refuses_broken_browser_without_skipping(self):
        node = shutil.which("node")
        self.assertIsNotNone(node, "Node is required to run the SPA accessibility audit")
        false_bin = shutil.which("false") or "/usr/bin/false"
        env = {
            **os.environ,
            **COLD_RUNNER_BROWSER_DEADLINES,
            "CHROME_BIN": false_bin,
        }
        env.pop("CI", None)
        env.pop("LIBRATION_REQUIRE_BROWSER", None)
        env.pop("LIBRATION_BROWSER_SHELL", None)
        run = _run_spa_driver([node, "src/a11y.chromium.mjs", "--spa"], env=env, timeout=30)
        self.assertNotEqual(run.returncode, 0, f"broken browser must fail closed, got stdout={run.stdout!r}")
        self.assertNotIn("unavailable", run.stdout)

    def test_spa_wcag22_browser_checks_in_chromium(self):
        stage = "node"
        try:
            node = shutil.which("node")
            self.assertIsNotNone(node, "Node is required to run the SPA accessibility audit")
            stage = "driver"
            run = _run_spa_driver(
                [node, "src/a11y.chromium.mjs", "--spa"],
                env={**os.environ, **COLD_RUNNER_BROWSER_DEADLINES},
                timeout=AUDIT_DEADLINE_SECONDS,
            )
            stage = "report JSON"
            result = json.loads(run.stdout) if run.stdout.strip() else {}
            stage = "browser availability"
            if "unavailable" in result and run.returncode == 0:
                if os.environ.get("CI") or os.environ.get("LIBRATION_REQUIRE_BROWSER") == "1":
                    self.fail(f"Chromium unavailable in required mode: {result['unavailable']}")
                self.skipTest(result["unavailable"])
            stage = "driver exit"
            self.assertEqual(
                run.returncode,
                0,
                f"a11y.chromium.mjs --spa exited {run.returncode}: {run.stderr.strip() or run.stdout.strip()}",
            )
            stage = "runs list"
            runs = result.get("runs")
            self.assertIsInstance(runs, list)
            stage = "viewport sequence"
            self.assertEqual(
                [(entry["width"], entry["theme"]) for entry in runs],
                [(1280, "light"), (640, "light"), (320, "light"), (1280, "dark")],
            )
        except unittest.SkipTest:
            raise
        except Exception as error:
            # Only fixed labels belong in the failure heading retained by check-fast.
            if stage == "driver" and isinstance(error, subprocess.TimeoutExpired):
                stage = "driver timeout"
            elif stage == "driver exit" and isinstance(error, self.failureException):
                stage = {
                    "Chromium did not finish loading the audit page.": "page load timeout",
                    "Chromium did not return a completed accessibility audit.": "audit timeout",
                    "Chromium did not close before the shutdown deadline. Its profile was retained.": "shutdown timeout",
                    f"{COMMAND_DEADLINE_VARIABLE} must be a whole number of milliseconds.": "command limit refused",
                    "LIBRATION_BROWSER_VERSION_DEADLINE_MS must be a whole number of milliseconds.": "version limit refused",
                }.get(run.stderr.strip(), stage)
            with self.subTest(stage=stage):
                raise
            return  # A recorded subtest failure resumes here. Do not inspect a failed run.
        for entry in runs:
            width = entry["width"]
            theme = entry["theme"]
            try:
                report = entry["report"]
            except KeyError:
                with self.subTest(stage="viewport report"):
                    raise
                return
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
                self.assertEqual(
                    report["readErrors"],
                    [],
                    f"unexpected SPA readErrors: {report['readErrors']!r}",
                )
                self.assertTrue(
                    (report.get("retiredFocus") or {}).get("visibleCampusLink"),
                    f"retired sign-in moves focus to the visible campus link: {report.get('retiredFocus')!r}",
                )
                self.assertTrue(
                    (report.get("pendingContest") or {}).get("focusRetained"),
                    f"pending contest status has visible focus: {report.get('pendingContest')!r}",
                )
                for row in report["surfaces"]:
                    surface = row["surface"]
                    with self.subTest(width=width, theme=theme, surface=surface):
                        self.assertGreater(row["passes"], 0, f"{surface}: no applicable passing axe rule")
                        self.assertEqual(row["violations"], [], f"{surface}: WCAG violations")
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
                        details = row.get("incompleteDetails", [])
                        if surface not in CONSOLE_SURFACES:
                            self.assertEqual(row["incomplete"], [], f"{surface}: unresolved axe results")
                            self.assertEqual(details, [], f"{surface}: unexpected incomplete details")
                        else:
                            self.assertEqual(
                                [item["id"] for item in details],
                                [item.split(":", 1)[0] for item in row["incomplete"]],
                                f"{surface}: incompleteDetails rule IDs diverged from incomplete",
                            )
                            for item in details:
                                rule_id = item["id"]
                                self.assertTrue(item["nodes"], f"{surface}: empty nodes for incomplete {rule_id}")
                                for node in item["nodes"]:
                                    reasons = node["reasons"]
                                    self.assertTrue(reasons, f"{surface}: missing reasons for {rule_id} on {node['target']}")
                                    if rule_id == "color-contrast":
                                        self.assertTrue(
                                            set(reasons).issubset(ALLOWED_CONSOLE_CONTRAST_INCOMPLETE_REASONS),
                                            f"{surface}: unexpected color-contrast incomplete on {node['target']}: {reasons}",
                                        )
                                    elif (
                                        surface == "populated console and selected card"
                                        and rule_id == "aria-prohibited-attr"
                                    ):
                                        self.assertEqual(
                                            node["target"],
                                            ["time"],
                                            f"{surface}: unexpected aria-prohibited-attr target {node['target']}",
                                        )
                                        self.assertEqual(
                                            reasons,
                                            [LEDGER_TIME_ARIA_REASON],
                                            f"{surface}: unexpected aria-prohibited-attr reasons {reasons}",
                                        )
                                    else:
                                        self.fail(
                                            f"{surface}: unexpected incomplete axe rule {rule_id} "
                                            f"on {node['target']}: {reasons}"
                                        )


if __name__ == "__main__":
    unittest.main()
