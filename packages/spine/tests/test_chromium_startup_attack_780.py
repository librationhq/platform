"""Attack on #780 at 72ac8a2a: the startup probe given a DevTools frame that parses, but not to an object."""
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import tempfile
import unittest

WEB = Path(__file__).resolve().parents[3] / "web"
ENTRY = "src/chromium.target.mjs"

# A fictional browser: it answers the first request with the frame `null`, then stays alive (it ignores the
# DevTools pipe closing) until something stops it. The timer only bounds a fixture that nothing stopped.
FIXTURE = r'''#!/usr/bin/env node
const fs = require('node:fs');
if (process.argv.includes('--version')) { console.log('Chromium 159.0.0.0'); process.exit(0); }
fs.writeFileSync(__filename + '.pid', String(process.pid));
setTimeout(() => process.exit(97), 20000);
let input = '';
fs.createReadStream(null, {fd: 3, encoding: 'utf8'}).on('data', (part) => {
  input += part;
  let end;
  while ((end = input.indexOf('\0')) !== -1) {
    const {method} = JSON.parse(input.slice(0, end));
    input = input.slice(end + 1);
    if (method === 'Target.createTarget') fs.writeSync(4, 'null\0');
  }
});
'''


def alive(pid):
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    return True


class ChromiumStartupNonObjectFrame(unittest.TestCase):
    @unittest.expectedFailure
    def test_a_frame_that_parses_to_null_is_reported_and_the_browser_is_stopped(self):
        """EXPECTED_FAILURE: #1278, Waits for the probe to treat a DevTools frame that parses to a non-object (JSON null) like an unreadable reply, print its record, stop the browser and remove its profile; Chromium sends only objects, so no supported browser reaches this today.
        EXPECTED_FAILURE_PATH: web/src/chromium.target.mjs
        """
        node = shutil.which("node")
        self.assertIsNotNone(node, "Node is required for Chromium startup qualification")
        with tempfile.TemporaryDirectory(prefix="startup-attack-") as directory:
            folder = Path(directory)
            browser = folder / "answers-null"
            browser.write_text(FIXTURE, encoding="utf-8")
            browser.chmod(0o700)
            env = {"PATH": os.environ["PATH"], "TMPDIR": str(folder), "LIBRATION_BROWSER_SHELL": str(browser)}
            run = subprocess.run([node, ENTRY], cwd=WEB, env=env, capture_output=True, text=True, timeout=30)
            pid_file = folder / "answers-null.pid"
            pid = int(pid_file.read_text()) if pid_file.exists() else None
            still_running = pid is not None and alive(pid)
            if still_running:  # the fixture this test started, by the pid it wrote
                os.kill(pid, signal.SIGKILL)
            profiles = [p.name for p in folder.glob("libration-wcag-*")]
        self.assertIsNotNone(pid, "the fictional browser never started")
        self.assertEqual(run.stderr, "", "the probe ended on an uncaught error")
        record = json.loads(run.stdout)
        self.assertEqual(run.returncode, 1)
        self.assertNotEqual(record["startup"]["outcome"], "reply")
        self.assertEqual(record["cleanup"], "complete")
        self.assertEqual(profiles, [], "the probe left its profile")
        self.assertFalse(still_running, "the probe left the browser running")
