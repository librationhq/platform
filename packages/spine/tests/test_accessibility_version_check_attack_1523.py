"""Attack on issue 1523, item 1: the audit driver's version check, with its limit passed in by its caller.

The change says "unavailable" now means only that every candidate's start ended in ENOENT ("not there") or EACCES
("there, not executable"), that only an unavailable browser may skip, and that a slow, silent or broken browser
fails the audit in optional mode too. Two cases it did not run, both through the driver's entry:

1. Starting a file that IS there and IS executable also ends in ENOENT when the interpreter it names is missing (a
   script's `#!` line; for a binary, its dynamic loader). `web/src/a11y.chromium.mjs::findChromium` passes over that
   candidate as if it were not there: a broken browser is reported "Chromium unavailable", and where no browser is
   required the audit skips.
2. A browser that prints its version and exits 0 at once, but leaves a process holding its output, holds the check
   until its limit. The head then says the browser "did not answer" and refuses it; main accepted its version.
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


def alive(pid):
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    return True


class VersionCheckOfAPresentBrowser(unittest.TestCase):
    def setUp(self):
        self.folder = pathlib.Path(self.enterContext(tempfile.TemporaryDirectory(prefix="libration-attack-1523-")))
        # Only node and the fictional browser are on this PATH: no browser the machine has can answer for it.
        self.bin = self.folder / "bin"
        self.bin.mkdir()
        node = shutil.which("node")
        self.assertIsNotNone(node, "Node is required to run the accessibility audit")
        (self.bin / "node").symlink_to(node)

    def audit(self, browser, *, required, member_report=False, limit=pages.COLD_RUNNER_VERSION_DEADLINE_MS):
        """Run the driver's entry; return (exit status, what it printed for the reader of that mode)."""
        env = {"PATH": str(self.bin), "TMPDIR": str(self.folder), "LIBRATION_BROWSER_SHELL": str(browser),
               pages.VERSION_DEADLINE_VARIABLE: str(limit)}
        if required:
            env["LIBRATION_REQUIRE_BROWSER"] = "1"
        try:
            run = subprocess.run(
                [str(self.bin / "node"), "src/a11y.chromium.mjs", "--server",
                 *(["--member-report"] if member_report else [])],
                cwd=pages.WEB, input=json.dumps({"fixture": "<!doctype html><title>Fictional page</title>"}),
                env=env, encoding="utf-8", capture_output=True, timeout=60)
        finally:
            # A process a fictional browser left is stopped here, by the pid it wrote.
            for pid_file in self.folder.glob("*.pid"):
                pid = int(pid_file.read_text())
                if alive(pid):
                    os.kill(pid, signal.SIGKILL)
        if member_report:
            self.assertEqual(run.stderr, "", "the driver ended on an uncaught error")
            return run.returncode, json.loads(run.stdout)
        return run.returncode, run.stdout + run.stderr

    def test_a_browser_that_is_there_and_executable_but_cannot_start_is_not_unavailable_and_never_skips(self):
        missing = self.folder / "missing-fictional-interpreter"
        browser = self.bin / "fictional-chromium"
        browser.write_text(f"#!{missing}\n", encoding="utf-8")
        browser.chmod(0o700)
        # The browser is there and executable; only the interpreter it names is not.
        self.assertTrue(browser.is_file() and os.access(browser, os.X_OK))
        self.assertFalse(missing.exists())
        with self.subTest(mode="optional"):
            code, said = self.audit(browser, required=False)
            self.assertEqual(code, 1, f"a broken browser skipped the audit: {said!r}")
        with self.subTest(mode="required"):
            code, said = self.audit(browser, required=True)
            self.assertEqual(code, 1)
            self.assertFalse(said.startswith("Chromium unavailable"), f"a browser that is there was called unavailable: {said!r}")
            self.assertIn(str(browser), said, "the words do not name the command")
        with self.subTest(mode="member report"):
            code, report = self.audit(browser, required=True, member_report=True)
            self.assertEqual(code, 1)
            self.assertNotEqual(report["browserErrors"], ["Chromium unavailable in required mode."])
            self.assertNotIn(str(self.folder), json.dumps(report))

    @unittest.expectedFailure
    def test_a_browser_that_answered_its_version_is_not_refused_for_a_process_it_left_holding_its_output(self):
        """The version check at its limit, when the browser answered at once and exited 0.

        EXPECTED_FAILURE: issue to be filed: the version check takes the version of a browser that answered and exited 0 although a process it left holds its output past the passed limit (no real browser is known to leave one on `--version`; main took the version)
        EXPECTED_FAILURE_PATH: web/src/a11y.chromium.mjs

        OPEN, not blocking: the condition (a browser whose `--version` leaves a process holding its output) is one
        nobody has said we support. On the head the check waits for the output to close, reaches the limit, and
        `versionCheckFailure` reads the limit's ETIMEDOUT as "did not answer within 3000 ms" though the browser
        answered "Chromium 159.0.0.0" and exited 0 within it; `findChromium` refuses it (`!result.error`).
        """
        helper = self.folder / "helper.pid"
        version = (
            'const helper = require("node:child_process").spawn(process.execPath, ["-e", "setInterval(() => {}, 1000)"],'
            ' { stdio: ["ignore", "inherit", "inherit"], detached: true });\n'
            f'require("node:fs").writeFileSync({json.dumps(str(helper))}, String(helper.pid));\n'
            'helper.unref();\nconsole.log("Chromium 159.0.0.0");\nprocess.exit(0);'
        )
        browser = self.bin / "fictional-chromium"
        browser.write_text("#!/usr/bin/env node\n"
                           f'if (process.argv.includes("--version")) {{\n{version}\n}} else {{\n{pages.LAUNCHED}\n}}\n',
                           encoding="utf-8")
        browser.chmod(0o700)
        self.assertEqual(self.audit(browser, required=True, limit=3000), (1, pages.STARTED + "\n"))
        self.assertTrue((self.bin / "fictional-chromium.launched").exists())


if __name__ == "__main__":
    unittest.main()
