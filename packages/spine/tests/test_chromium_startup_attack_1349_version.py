"""Attack on issue 1349's version-check change at 2378beb5 (round one): a version check that outlives its limit.

The fault: web/src/chromium.target.mjs, findChromium, line 72: the version check is
`spawnSync(command, ['--version'], { ..., timeout: versionDeadlineMs, ... })` with Node's default kill signal, SIGTERM.
At the passed limit Node sends SIGTERM once and then waits for the process to exit. A browser whose `--version`
process survives SIGTERM is never stopped, so the entry never ends: no `version-check-failed` line, no exit, until its
caller kills it, and the browser is left running. The change claims that the check uses the limit passed and that a
check that runs past it gives `version-check-failed` (exit 4) with its record; the charge asks for "the named deadline
outcome, in a time bounded by the passed limit".

The state is held by construction, never by the machine's speed: the fictional browser ignores SIGTERM from its first
statement. It ends itself after about 120 s, and the test stops it by the pid it writes, so nothing it starts outlives
the test.
"""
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
LIMIT_MS = 2000
# Fifteen times the passed limit: how long the caller waits before it calls the probe stuck.
CALLER_BOUND_S = 30

# A fictional browser: from its first statement it ignores SIGTERM (as do the `sleep` processes it waits on); asked for
# its version it prints nothing and ends itself after about 120 s; started any other way it exits at once.
FIXTURE = r'''#!/bin/sh
trap '' TERM
echo $$ > "$0.pid"
case " $* " in *" --version "*) ;; *) exit 9 ;; esac
i=0
while [ "$i" -lt 120 ]; do sleep 1; i=$((i + 1)); done
'''


def alive(pid):
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    return True


class VersionCheckEndsAtItsLimit(unittest.TestCase):
    def test_a_browser_that_survives_sigterm_still_ends_the_version_check_at_the_passed_limit(self):
        node = shutil.which("node")
        self.assertIsNotNone(node, "Node is required for Chromium startup qualification")
        with tempfile.TemporaryDirectory(prefix="startup-attack-version-") as directory:
            folder = Path(directory)
            browser = folder / "survives-sigterm"
            browser.write_text(FIXTURE, encoding="utf-8")
            browser.chmod(0o700)
            env = {"PATH": os.environ["PATH"], "TMPDIR": str(folder), "LIBRATION_BROWSER_SHELL": str(browser)}
            try:
                run = subprocess.run([node, ENTRY, "--deadline-ms=30000", f"--version-deadline-ms={LIMIT_MS}"],
                                     cwd=WEB, env=env, capture_output=True, text=True, timeout=CALLER_BOUND_S)
            except subprocess.TimeoutExpired:
                run = None
            pid_file = folder / "survives-sigterm.pid"
            pid = int(pid_file.read_text()) if pid_file.exists() else None
            left_running = pid is not None and alive(pid)
            if left_running:  # the fixture this test started, by the pid it wrote
                os.kill(pid, signal.SIGKILL)
        self.assertIsNotNone(run, f"the probe had not ended {CALLER_BOUND_S} s after a {LIMIT_MS} ms version-check limit")
        self.assertEqual((run.returncode, run.stderr), (4, ""), run.stdout)
        record = json.loads(run.stdout)
        self.assertEqual(record["outcome"], "version-check-failed", record)
        self.assertEqual([(check["command"], check["outcome"], check["versionDeadlineMs"]) for check in record["checks"]],
                         [(str(browser), "version-deadline", LIMIT_MS)], record)
        self.assertFalse(left_running, "the probe left the version check's process running")


if __name__ == "__main__":
    unittest.main()
