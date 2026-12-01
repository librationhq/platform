"""Attack on #1176: a DevTools frame that parses, but not to an object, against the member audit's driver.

`web/src/a11y.chromium.mjs` reads `id` from every frame it can parse. JSON `null` parses, so the read throws
inside the pipe's listener, where nothing catches it. Node ends on an uncaught error, so the driver prints no
report, never asks the browser to close, and leaves its profile. The audit still fails. Main's startup probe has
the same fault (issue 1278, `web/src/chromium.target.mjs`). Chromium is not known to send such a frame.
"""
import json
import os
import pathlib
import shutil
import signal
import subprocess
import tempfile
import unittest

from packages.spine.tests import test_accessibility_pages as pages

# A fictional browser. It answers the first request with `null`, and stays up until something stops it. The
# timer only ends a browser that nothing stopped.
BROWSER = r'''#!/usr/bin/env node
const fs = require('node:fs')
if (process.argv.includes('--version')) { console.log('Chromium 159.0.0.0'); process.exit(0) }
fs.writeFileSync(__filename + '.pid', String(process.pid))
setTimeout(() => process.exit(97), 20000)
let answered = false
fs.createReadStream(null, { fd: 3, encoding: 'utf8' }).on('error', () => {}).on('data', () => {
  if (!answered) { answered = true; fs.writeSync(4, 'null\0') }
})
'''


def alive(pid):
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    return True


class NullFrame(unittest.TestCase):
    @unittest.expectedFailure
    def test_a_frame_that_parses_to_null_is_reported_and_the_browser_is_stopped(self):
        """EXPECTED_FAILURE: #1335, the member audit's driver treats a DevTools frame that parses to a non-object like an unreadable one: it reports it, stops the browser and removes its profile
        EXPECTED_FAILURE_PATH: web/src/a11y.chromium.mjs
        """
        node = shutil.which("node")
        self.assertIsNotNone(node, "Node is required to run the accessibility audit")
        with tempfile.TemporaryDirectory(prefix="libration-null-frame-") as directory:
            folder = pathlib.Path(directory)
            browser = folder / "answers-null"
            browser.write_text(BROWSER, encoding="utf-8")
            browser.chmod(0o700)
            run = subprocess.run(
                [node, "src/a11y.chromium.mjs", "--server", "--member-report"], cwd=pages.WEB, text=True,
                input=json.dumps({"fixture": "<!doctype html><title>Fictional page</title>"}),
                env={"PATH": os.environ["PATH"], "TMPDIR": str(folder), "LIBRATION_BROWSER_SHELL": str(browser),
                     "LIBRATION_REQUIRE_BROWSER": "1"},
                capture_output=True, timeout=60)
            pid_file = folder / "answers-null.pid"
            pid = int(pid_file.read_text()) if pid_file.exists() else None
            still_running = pid is not None and alive(pid)
            if still_running:  # the browser this test started, by the pid it wrote
                os.kill(pid, signal.SIGKILL)
            profiles = [p.name for p in folder.glob("libration-wcag-*")]
        self.assertIsNotNone(pid, "the fictional browser never started")
        self.assertEqual(run.stderr, "", "the driver ended on an uncaught error")
        self.assertEqual(run.returncode, 1)
        self.assertTrue(json.loads(run.stdout)["browserErrors"])
        self.assertEqual(profiles, [], "the driver left its profile")
        self.assertFalse(still_running, "the driver left the browser running")


if __name__ == "__main__":
    unittest.main()
