"""Attack on #1352: a member form hidden whole at a narrow width passes the served-page audit.

`web/src/a11y.browser.scan.ts::auditFocus` asks for a rendered control only in forms that are themselves
rendered (`visibleForms`), and it asks for at least one rendered control on the page. A page whose only form
is hidden whole at 320 px, while a link outside that form stays visible, meets both: the audit passes at 320,
and a member on a narrow phone cannot use the form at all. `test_accessibility_missing_control` claims the
audit "identifies a form that loses its only operable control"; this is that loss by the form, not by its
button. Among the named member pages, "ask emergency filed" has this shape today: its form ("send this as a
report now") and, outside it, the link to the ask's status page.
"""
from collections.abc import Mapping
import json
import os
import shutil
import subprocess
import unittest
from unittest.mock import patch

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.testclient import TestClient

from packages.spine.tests import test_accessibility_pages as audit

NARROW_HIDES_THE_FORM = "@media (max-width: 600px) { form { display: none } }"
_PAGE_RENDER_FINDING_MARKERS = (
    "No rendered focus targets were found.",
    "The server page did not render at the requested width.",
    "Axe did not run target-size.",
    "Missing axe rules:",
    "Expected axe rules were missing.",
)


def _format_nested(entries) -> str:
    return "\n".join(
        f"{test} (params={getattr(test, 'params', {})!r})\n{trace}"
        for test, trace in entries
    )


def _is_page_accessibility_finding(params) -> bool:
    if not isinstance(params, Mapping) or not params:
        return False
    if "member_accessibility" in params:
        return True
    browser_error = params.get("browser_error")
    if isinstance(browser_error, str) and browser_error.startswith("ask emergency filed at "):
        return any(marker in browser_error for marker in _PAGE_RENDER_FINDING_MARKERS)
    return False


def emergency_filed_page(stylesheet: str) -> str:
    """The shape of the named page "ask emergency filed": a link outside the form, and the form."""
    return (
        '<!doctype html><html lang="en"><meta charset="utf-8">'
        "<style>a, button { display: inline-block; min-width: 44px; min-height: 44px }"
        + stylesheet + "</style>"
        "<title>Fictional urgent ask</title>"
        "<main><h1>Fictional urgent ask</h1>"
        '<p>Keep this link: <a href="/ask/fictional-ask">your fictional ask</a>.</p>'
        '<form method="post" action="/ask/report">'
        '<button type="submit">Send this as a report now</button></form></main></html>'
    )


class HiddenFormAtNarrowWidth(unittest.TestCase):
    def test_the_member_audit_reports_a_form_hidden_whole_at_320(self):
        def reported(label, stylesheet):
            routes = FastAPI()

            @routes.get("/fictional/ask-emergency-filed", response_class=HTMLResponse)
            def filed():
                return emergency_filed_page(stylesheet)

            class EmergencyFiled(audit.ServerAccessibilityPages):
                def collect(self):
                    with TestClient(routes) as client:
                        self.capture("ask emergency filed", client.get("/fictional/ask-emergency-filed"),
                                     200, "<form")

            result = EmergencyFiled("test_member_route_accessibility_in_chromium").run()
            if result.errors:
                self.fail(
                    f"Nested member audit for {label} raised errors:\n{_format_nested(result.errors)}"
                )
            if result.skipped:
                self.skipTest(result.skipped[0][1])
            findings = set()
            infra_failures = []
            for test, trace in result.failures:
                params = getattr(test, "params", {})
                if _is_page_accessibility_finding(params):
                    findings.add(str(dict(params)))
                else:
                    infra_failures.append((test, trace))
            if infra_failures:
                self.fail(
                    f"Nested member audit for {label} failed due to driver/infrastructure error:\n"
                    f"{_format_nested(infra_failures)}"
                )
            return findings, _format_nested(result.failures)

        shown, _ = reported("shown page", "")
        hidden, hidden_detail = reported("hidden page", NARROW_HIDES_THE_FORM)
        # Whatever the shown page reports is not this finding; the hidden page must add one at 320.
        added = sorted(item for item in hidden - shown if "320" in item)
        self.assertTrue(
            added,
            "The audit passed a member page whose only form is hidden at 320 px "
            f"(shown: {sorted(shown)}, hidden: {sorted(hidden)})\n{hidden_detail}",
        )

    def test_nested_driver_errors_and_exceptions_surface_instead_of_cancelling_out(self):
        class SyntheticSubTest:
            def __init__(self, params):
                self.params = params

            def __str__(self):
                return f"EmergencyFiled (synthetic {self.params})"

        with self.subTest(kind="driver-browser-error"):
            synthetic = unittest.TestResult()
            synthetic.failures.append((
                SyntheticSubTest({"browser_error": "Chromium startup failed at Target.getTargets (exit 23): sandbox unavailable."}),
                "AssertionError: Native member audit failed\n",
            ))
            with patch.object(audit.ServerAccessibilityPages, "run", return_value=synthetic):
                with self.assertRaises(AssertionError) as raised:
                    self.test_the_member_audit_reports_a_form_hidden_whole_at_320()
            message = str(raised.exception)
            self.assertIn("sandbox unavailable", message)
            self.assertIn("driver/infrastructure error", message)
            self.assertNotIn("The audit passed a member page whose only form is hidden at 320 px", message)

        with self.subTest(kind="uncaught-error"):
            synthetic = unittest.TestResult()
            synthetic.errors.append((
                SyntheticSubTest({}),
                "RuntimeError: synthetic driver crash\n",
            ))
            with patch.object(audit.ServerAccessibilityPages, "run", return_value=synthetic):
                with self.assertRaises(AssertionError) as raised:
                    self.test_the_member_audit_reports_a_form_hidden_whole_at_320()
            message = str(raised.exception)
            self.assertIn("synthetic driver crash", message)
            self.assertNotIn("The audit passed a member page whose only form is hidden at 320 px", message)

        with self.subTest(kind="error-not-masked-by-skip"):
            synthetic = unittest.TestResult()
            synthetic.skipped.append((SyntheticSubTest({}), "Chromium unavailable."))
            synthetic.errors.append((
                SyntheticSubTest({}),
                "RuntimeError: synthetic cleanup crash\n",
            ))
            with patch.object(audit.ServerAccessibilityPages, "run", return_value=synthetic):
                with self.assertRaises(AssertionError) as raised:
                    self.test_the_member_audit_reports_a_form_hidden_whole_at_320()
            self.assertIn("synthetic cleanup crash", str(raised.exception))

        with self.subTest(kind="real-subtest-page-finding"):
            class RealSubTestPageFinding(unittest.TestCase):
                def run_shown(self):
                    pass

                def run_hidden(self):
                    with self.subTest(
                        browser_error="ask emergency filed at 320: No rendered focus targets were found."
                    ):
                        self.fail("Native member audit failed")

            shown_result = RealSubTestPageFinding("run_shown").run()
            hidden_result = RealSubTestPageFinding("run_hidden").run()
            self.assertEqual(len(hidden_result.failures), 1)
            self.assertIsInstance(hidden_result.failures[0][0].params, Mapping)
            with patch.object(audit.ServerAccessibilityPages, "run", side_effect=[shown_result, hidden_result]):
                self.test_the_member_audit_reports_a_form_hidden_whole_at_320()

        with self.subTest(kind="real-subtest-driver-error"):
            class RealSubTestDriverError(unittest.TestCase):
                def run_driver_error(self):
                    with self.subTest(
                        browser_error="Chromium startup failed at Target.getTargets (exit 23): sandbox unavailable."
                    ):
                        self.fail("Native member audit failed")

            driver_result = RealSubTestDriverError("run_driver_error").run()
            self.assertEqual(len(driver_result.failures), 1)
            self.assertIsInstance(driver_result.failures[0][0].params, Mapping)
            with patch.object(audit.ServerAccessibilityPages, "run", return_value=driver_result):
                with self.assertRaises(AssertionError) as raised:
                    self.test_the_member_audit_reports_a_form_hidden_whole_at_320()
            message = str(raised.exception)
            self.assertIn("sandbox unavailable", message)
            self.assertIn("driver/infrastructure error", message)
            self.assertNotIn("The audit passed a member page whose only form is hidden at 320 px", message)

    def test_the_scan_does_not_pass_a_form_with_no_box_at_320(self):
        node = shutil.which("node")
        self.assertIsNotNone(node, "Node is required to run the accessibility scan")
        script = r"""
import { readFileSync } from 'node:fs'
import { createRequire } from 'node:module'
import { join } from 'node:path'
import { pathToFileURL } from 'node:url'
const require = createRequire(join(process.cwd(), 'package.json'))
const ts = require('typescript')
const axe = require('axe-core')
const { JSDOM } = require('jsdom')
const source = readFileSync(join(process.cwd(), 'src', 'a11y.browser.scan.ts'), 'utf8')
const { outputText } = ts.transpileModule(source, {
  compilerOptions: { target: ts.ScriptTarget.ES2022, module: ts.ModuleKind.ESNext },
})
const axeUrl = pathToFileURL(require.resolve('axe-core')).href
const compiled = outputText.replace(/from ['"]axe-core['"]/g, `from ${JSON.stringify(axeUrl)}`)
const { auditDocument } = await import(`data:text/javascript;base64,${Buffer.from(compiled, 'utf8').toString('base64')}`)
const tags = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22a', 'wcag22aa']
const rules = axe.getRules(tags)
  .filter(rule => !rule.tags.includes('experimental') && !rule.tags.includes('deprecated'))
  .map(rule => ({ id: rule.ruleId, nodes: [] }))
const engine = { run: async () => ({ violations: [], incomplete: [], passes: rules, inapplicable: [] }) }
async function scan(formHasBoxes) {
  const { window } = new JSDOM(process.env.PAGE)
  Object.defineProperty(window, 'innerWidth', { value: 320, configurable: true })
  Object.defineProperty(window, 'innerHeight', { value: 900, configurable: true })
  const box = [{ left: 10, top: 10, right: 120, bottom: 54 }]
  for (const element of window.document.querySelectorAll('*')) {
    element.getClientRects = () => (formHasBoxes || !element.closest('form') ? box : [])
  }
  window.document.elementFromPoint = () => window.document.activeElement
  try {
    const result = await auditDocument('ask emergency filed', window.document, engine, true)
    return { clean: !result.focus.failures.length, targets: result.focus.targets }
  } catch (error) {
    return { clean: false, category: error.category ?? 'thrown' }
  }
}
console.log(JSON.stringify({ shown: await scan(true), hidden: await scan(false) }))
"""
        run = subprocess.run(
            [node, "--input-type=module", "-e", script], cwd=audit.WEB, text=True, capture_output=True,
            timeout=60, env={"PATH": os.environ["PATH"], "PAGE": emergency_filed_page(NARROW_HIDES_THE_FORM)},
        )
        self.assertEqual(run.returncode, 0, run.stderr)
        outcome = json.loads(run.stdout)
        self.assertEqual(outcome["shown"], {"clean": True, "targets": 2}, "the form shown at 320 is not a finding")
        self.assertFalse(outcome["hidden"]["clean"],
                         f"The scan passed the page at 320 with its only form not rendered: {outcome['hidden']}")


if __name__ == "__main__":
    unittest.main()
