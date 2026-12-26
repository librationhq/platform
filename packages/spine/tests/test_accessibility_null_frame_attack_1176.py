"""Attack on #1176: a DevTools frame that parses, but not to an object, against the member audit's driver.

`web/src/a11y.chromium.mjs` previously read `id` from every frame it could parse. JSON `null` parses, so the
read threw inside the pipe's listener, where nothing caught it; non-object primitives and arrays parsed without
an `id` and stalled instead of failing as unreadable frames. The driver now rejects every non-object DevTools
frame like an unreadable one: it reports `browserErrors`, stops the browser, and removes its profile.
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

# A fictional browser. It answers the first request with a non-object JSON frame, and stays up until something
# stops it. The timer only ends a browser that nothing stopped.
def _browser_script(frame_json: str) -> str:
    return (
        "#!/usr/bin/env node\n"
        "const fs = require('node:fs')\n"
        "if (process.argv.includes('--version')) { console.log('Chromium 159.0.0.0'); process.exit(0) }\n"
        "fs.writeFileSync(__filename + '.pid', String(process.pid))\n"
        "setTimeout(() => process.exit(97), 90000)\n"
        "let answered = false\n"
        "fs.createReadStream(null, { fd: 3, encoding: 'utf8' }).on('error', () => {}).on('data', () => {\n"
        f"  if (!answered) {{ answered = true; fs.writeSync(4, {frame_json!r} + '\\0') }}\n"
        "})\n"
    )


def alive(pid):
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    return True


class NullFrame(unittest.TestCase):
    def _run_frame(self, name: str, frame_json: str):
        node = shutil.which("node")
        self.assertIsNotNone(node, "Node is required to run the accessibility audit")
        with tempfile.TemporaryDirectory(prefix="libration-null-frame-") as directory:
            folder = pathlib.Path(directory)
            browser = folder / name
            browser.write_text(_browser_script(frame_json), encoding="utf-8")
            browser.chmod(0o700)
            run = subprocess.run(
                [node, "src/a11y.chromium.mjs", "--server", "--member-report"], cwd=pages.WEB, text=True,
                input=json.dumps({"fixture": "<!doctype html><title>Fictional page</title>"}),
                env={"PATH": os.environ["PATH"], "TMPDIR": str(folder), "LIBRATION_BROWSER_SHELL": str(browser),
                     "LIBRATION_REQUIRE_BROWSER": "1"},
                capture_output=True, timeout=60)
            pid_file = folder / f"{name}.pid"
            pid = int(pid_file.read_text()) if pid_file.exists() else None
            still_running = pid is not None and alive(pid)
            if still_running:  # the browser this test started, by the pid it wrote
                os.kill(pid, signal.SIGKILL)
            profiles = [p.name for p in folder.glob("libration-wcag-*")]
        self.assertIsNotNone(pid, "the fictional browser never started")
        self.assertEqual(run.stderr, "", "the driver ended on an uncaught error")
        self.assertEqual(run.returncode, 1)
        # The exact words: a driver that ignored the frame would end at its command limit, with other words.
        self.assertEqual(json.loads(run.stdout)["browserErrors"], ["Chromium returned an unreadable DevTools message."])
        self.assertEqual(profiles, [], "the driver left its profile")
        self.assertFalse(still_running, "the driver left the browser running")

    def test_a_frame_that_parses_to_null_is_reported_and_the_browser_is_stopped(self):
        self._run_frame("answers-null", "null")

    def test_non_null_non_object_frames_are_reported_and_the_browser_is_stopped(self):
        for label, payload in (
            ("string", '"frame"'),
            ("number", "42"),
            ("boolean", "true"),
            ("array", "[]"),
        ):
            with self.subTest(frame=label):
                self._run_frame(f"answers-{label}", payload)


if __name__ == "__main__":
    unittest.main()
