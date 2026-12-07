"""Standing regression witness from attack #564 on PR #1106: member browser audit report format.

Extracted from `test_accessibility_attack_1106.py` (`EnrolledBodyWithABrowser`) into this
served-page audit file so Split #2 stays disjoint from Split #3's route-census witness
(`CensusOfEveryRegistrar` in `test_accessibility_attack_1106.py`). Keeps `NativeEnrollment`,
the Chromium driver command & `LIBRATION_BROWSER_SHELL`/`LIBRATION_REQUIRE_BROWSER` variables,
both widths (1280 and 320), and rule-ID-only member reports (`... violation: label`), while
`NativeEnrollment.test_the_newly_enrolled_alternative_reaches_chromium_at_both_widths` runs
without the route census call.
"""
import os
import pathlib
import tempfile
import unittest
from unittest.mock import patch

from packages.spine.tests import test_accessibility_enrolled_body as enrolled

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


if __name__ == "__main__":
    unittest.main()
