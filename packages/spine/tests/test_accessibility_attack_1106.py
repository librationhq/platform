"""Attack on #1106: two findings against the member accessibility audit and its route census.

1. BLOCKING. `test_the_newly_enrolled_alternative_reaches_chromium_at_both_widths`
   (test_accessibility_enrolled_body.py) expects the unlabeled textarea of the newly enrolled 406 page to be
   reported as `... violation: label:` at both widths. The member report (`web/src/a11y.chromium.mjs
   --member-report`, `serverFindings` with `reportRules`) reduces every finding to its axe rule ID, so the
   report says `... violation: label` and the expectation is never met. Without a browser the test skips; in
   CI (`CI` is set, so the browser is required) it fails every time.
   The witness holds the browser's answer by construction: a fictional browser that answers the DevTools pipe
   commands the harness sends and reports axe's own description of an unlabeled textarea. It then runs the
   change's own test in required mode. It passes once the change's test and its member report agree.

2. OPEN. The census (`html_route_inventory`, `require_enrollment`) reads FastAPI's APIRoute declarations
   only. A member HTML page registered through Starlette's `add_route`, or served by a mounted application,
   reaches no fixture and the census still passes. No served page is registered that way today, so the
   tests are marked as expected failures.
"""
import os
import pathlib
import tempfile
import unittest
from unittest.mock import patch

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.testclient import TestClient

from packages.spine.tests import test_accessibility_enrolled_body as enrolled
from packages.spine.tests import test_accessibility_pages as pages

FICTIONAL_BROWSER = r"""#!/usr/bin/env node
const { createReadStream, readFileSync, writeSync } = require('node:fs')
const { fileURLToPath } = require('node:url')
if (process.argv.includes('--version')) {
  console.log('Chromium 159.0.0.0')
  process.exit(0)
}
let url = null
let input = ''
createReadStream(null, { fd: 3, encoding: 'utf8' }).on('data', chunk => {
  input += chunk
  let end
  while ((end = input.indexOf('\0')) !== -1) {
    const { id, method, params } = JSON.parse(input.slice(0, end))
    input = input.slice(end + 1)
    let result = {}
    if (method === 'Target.createTarget') result = { targetId: 'fictional-target' }
    if (method === 'Target.attachToTarget') result = { sessionId: 'fictional-session' }
    if (method === 'Page.navigate') {
      url = params.url
      result = { frameId: 'fictional-frame' }
    }
    if (method === 'Page.getResourceContent') result = { content: readFileSync(fileURLToPath(url), 'utf8') }
    if (method === 'Page.createIsolatedWorld') result = { executionContextId: 1 }
    if (method === 'Runtime.evaluate') {
      const call = /^window\.auditServerPage\((.*), (\d+)\)$/.exec(params.expression)
      if (!call) {
        result = { result: { value: true } }
      } else {
        const page = readFileSync(fileURLToPath(url), 'utf8')
        // axe-core describes a rule as its ID, a colon, then the node targets.
        const violations = page.includes('<textarea') && !page.includes('<label') ? ['label: ["textarea"]'] : []
        result = { result: { value: {
          surface: JSON.parse(call[1]), width: Number(call[2]), violations, incomplete: [],
          targetSize: 'passes', passes: 1, inapplicable: 0, focus: { targets: 1, failures: [] },
          horizontalOverflow: 0,
        } } }
      }
    }
    writeSync(4, JSON.stringify({ id, result }) + '\0')
    if (method === 'Browser.close') process.exit(0)
  }
})
"""


class EnrolledBodyWithABrowser(unittest.TestCase):
    def test_the_changes_enrolled_body_audit_passes_when_the_browser_reports_the_unlabeled_field(self):
        with tempfile.TemporaryDirectory(prefix="libration-attack-1106-") as folder:
            browser = pathlib.Path(folder) / "fictional-chromium"
            browser.write_text(FICTIONAL_BROWSER, encoding="utf-8")
            browser.chmod(0o700)
            required = {"LIBRATION_BROWSER_SHELL": str(browser), "LIBRATION_REQUIRE_BROWSER": "1"}
            with patch.dict(os.environ, required):
                case = enrolled.NativeEnrollment(
                    "test_the_newly_enrolled_alternative_reaches_chromium_at_both_widths")
                result = case.run()
        self.assertEqual(result.skipped, [], "A required browser must not skip")
        self.assertEqual(result.errors, [])
        self.assertEqual(result.failures, [],
                         "The member report names the rule ID only; the change's own test expects more")


UNLABELED_FORM = ("<!doctype html><html lang=en><title>Fictional directions</title>"
                  "<main><h1>North ramp</h1><form><textarea name=details></textarea>"
                  "<button>Request directions</button></form></main></html>")
PATH = "/fictional-member/directions"


class CensusOfEveryRegistrar(unittest.TestCase):
    def census_reports(self, app):
        with TestClient(app, base_url="http://example.edu") as client:
            reply = client.get(PATH)
            self.assertEqual(reply.status_code, 200)
            self.assertTrue(pages.is_html(reply.headers["content-type"]))
            self.assertIn("<textarea name=details></textarea>", reply.text)
        case = pages.ServerAccessibilityPages("test_member_routes_serve_the_html_used_in_the_accessibility_audit")
        with patch.object(pages.api, "app", app):
            result = case.run()
        self.assertEqual(result.errors, [])
        self.assertEqual(len(result.failures), 1, f"The census passed without reviewing {PATH}")
        self.assertIn("/fictional-member", result.failures[0][1])

    @unittest.expectedFailure
    def test_a_member_page_registered_by_add_route_needs_an_audit_fixture(self):
        """EXPECTED_FAILURE: The member census enrolls an HTML page registered through Starlette's add_route.
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_accessibility_pages.py
        EXPECTED_FAILURE_PATH: packages/spine/api/app.py
        """
        async def directions(_request):
            return HTMLResponse(UNLABELED_FORM)

        app = FastAPI(openapi_url=None)
        app.router.routes.extend(pages.api.app.routes)
        app.add_route(PATH, directions, methods=["GET"])
        self.census_reports(app)

    @unittest.expectedFailure
    def test_a_member_page_served_by_a_mounted_application_needs_an_audit_fixture(self):
        """EXPECTED_FAILURE: The member census enrolls an HTML page that a mounted application serves.
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_accessibility_pages.py
        EXPECTED_FAILURE_PATH: packages/spine/api/app.py
        """
        member = FastAPI(openapi_url=None)

        @member.get("/directions", response_class=HTMLResponse)
        def directions():
            return UNLABELED_FORM

        app = FastAPI(openapi_url=None)
        app.router.routes.extend(pages.api.app.routes)
        app.mount("/fictional-member", member)
        self.census_reports(app)


if __name__ == "__main__":
    unittest.main()
