"""Standing regression witnesses from attack #564 on PR #1106: member accessibility audit and route census.

1. BLOCKING (cured). `test_the_newly_enrolled_alternative_reaches_chromium_at_both_widths`
   (test_accessibility_enrolled_body.py) previously expected `... violation: label:`, while
   `web/src/a11y.chromium.mjs --member-report` reports the axe rule ID only (`... violation: label`).
   The witness holds the browser's answer by construction via a fictional DevTools-pipe browser
   reporting axe's description of an unlabeled textarea, and runs the test in required mode.

2. OPEN (cured). The census (`html_route_inventory`, `require_enrollment`) previously read
   FastAPI's APIRoute declarations only, missing pages registered through Starlette's `add_route`
   or served by a mounted application. Both are now walked by the census, so both regression
   witnesses run as ordinary passing tests.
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

    def test_a_member_page_registered_by_add_route_needs_an_audit_fixture(self):
        """Standing witness (#564 OPEN, cured): the member census enrolls an HTML page
        registered through Starlette's add_route.
        """
        async def directions(_request):
            return HTMLResponse(UNLABELED_FORM)

        app = FastAPI(openapi_url=None)
        app.router.routes.extend(pages.api.app.routes)
        app.add_route(PATH, directions, methods=["GET"])
        self.census_reports(app)

    def test_a_member_page_served_by_a_mounted_application_needs_an_audit_fixture(self):
        """Standing witness (#564 OPEN, cured): the member census enrolls an HTML page
        served by a mounted application.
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
