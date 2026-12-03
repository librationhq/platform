"""Chromium launch diagnostics and profile cleanup checks for the accessibility driver."""
import concurrent.futures
import json
import os
import pathlib
import shutil
import subprocess
import tempfile
import unittest

from packages.spine.tests import accessibility_browser_fixtures as fixtures

_STARTUP_CASES = (
    ("No usable sandbox!", "sandbox unavailable"),
    ("Remote debugging pipe file descriptors are not open.", "DevTools pipe unavailable"),
    ("error while loading shared libraries: fictional.so", "browser library unavailable"),
    ("unexpected startup detail", "unclassified startup failure"),
)

_DISCONNECT_BODY = r'''
const { createReadStream, writeSync } = require("node:fs");
const commands = createReadStream(null, { fd: 3, encoding: "utf8" });
let input = "";
commands.on("data", chunk => {
  input += chunk;
  const end = input.indexOf("\0");
  if (end === -1) return;
  const command = JSON.parse(input.slice(0, end));
  input = input.slice(end + 1);
  if (command.method === "Target.getTargets") {
    writeSync(4, JSON.stringify({
      id: command.id,
      result: { targetInfos: [{ targetId: "fictional-target", type: "page", url: "about:blank" }] },
    }) + "\0");
  } else {
    process.exit(24);
  }
});
'''

_RENDERER_EXCEPTION_BODY = r'''
const { createReadStream, writeSync } = require("node:fs");
let input = "";
createReadStream(null, { fd: 3, encoding: "utf8" }).on("data", chunk => {
  input += chunk;
  let end;
  while ((end = input.indexOf("\0")) !== -1) {
    const { id, method, params } = JSON.parse(input.slice(0, end));
    input = input.slice(end + 1);
    let result = {};
    if (method === "Target.getTargets") {
      result = { targetInfos: [{ targetId: "fictional-target", type: "page", url: "about:blank" }] };
    }
    if (method === "Target.attachToTarget") result = { sessionId: "fictional-session" };
    if (method === "Page.getResourceContent") result = { content: "<title>Fictional page</title>" };
    if (method === "Runtime.evaluate") {
      result = params.expression.startsWith("window.auditServerPage")
        ? { result: {}, exceptionDetails: { exception: { description: "Error: Fictional rendering note." } } }
        : { result: { value: true } };
    }
    writeSync(4, JSON.stringify({ id, result }) + "\0");
    if (method === "Browser.close") process.exit(0);
  }
});
'''


class BrowserLaunchDiagnostics(unittest.TestCase):
    @staticmethod
    def _run_required_browser(node, body, *, member_report=False):
        with tempfile.TemporaryDirectory(prefix="libration-browser-fixture-") as directory:
            executable = pathlib.Path(directory) / "fictional-chromium"
            executable.write_text(
                "#!/usr/bin/env node\n"
                'if (process.argv.includes("--version")) {\n'
                '  console.log("Google Chrome for Testing 159.0.0.0");\n'
                '  process.exit(0);\n'
                '}\n' + body,
                encoding="utf-8",
            )
            executable.chmod(0o700)
            return subprocess.run(
                [node, "src/a11y.chromium.mjs", "--server", *(["--member-report"] if member_report else [])],
                cwd=fixtures.WEB, input=json.dumps({"fixture": "<!doctype html><title>Fictional page</title>"}),
                env={
                    "PATH": os.environ.get("PATH", ""),
                    "TMPDIR": directory,
                    "LIBRATION_BROWSER_SHELL": str(executable),
                    "LIBRATION_REQUIRE_BROWSER": "1",
                    **fixtures.COLD_RUNNER_BROWSER_DEADLINES,
                },
                encoding="utf-8", capture_output=True, timeout=60,
            )

    @classmethod
    def setUpClass(cls):
        node = shutil.which("node")
        cls._node = node
        if node is None:
            cls._results = {}
            return
        jobs = [
            *(
                (
                    f"startup:{category}",
                    lambda d=diagnostic: cls._run_required_browser(
                        node,
                        f"process.stderr.write({json.dumps(d + chr(10) + 'Fictional fixture path /not-for-output' + chr(10))}, "
                        "() => process.exit(23));",
                    ),
                )
                for diagnostic, category in _STARTUP_CASES
            ),
            ("disconnect", lambda: cls._run_required_browser(node, _DISCONNECT_BODY)),
            ("renderer", lambda: cls._run_required_browser(node, _RENDERER_EXCEPTION_BODY, member_report=True)),
            (
                "platform",
                lambda: subprocess.run(
                    [node, "--input-type=module", "-e",
                     "import {chromiumPlatformArguments} from './src/a11y.chromium.mjs';"
                     "console.log(JSON.stringify(['linux','darwin'].map(chromiumPlatformArguments)));"],
                    cwd=fixtures.WEB, text=True, capture_output=True, timeout=10,
                ),
            ),
        ]
        with concurrent.futures.ThreadPoolExecutor(max_workers=len(jobs)) as pool:
            futures = {name: pool.submit(fn) for name, fn in jobs}
            cls._results = {name: fut.result() for name, fut in futures.items()}

    def _check_required_browser(self, result, *, member_report=False):
        self.assertIsNotNone(self._node, "Node is required to run the accessibility audit")
        self.assertEqual(result.returncode, 1, result.stderr)
        if member_report:
            self.assertEqual(result.stderr, "")
            return json.loads(result.stdout)
        self.assertEqual(result.stdout, "")
        return result.stderr

    def test_chromium_profile_cleanup(self):
        self.assertIsNotNone(self._node, "Node is required to check Chromium profile cleanup")
        result = subprocess.run(
            [self._node, "--test", "src/a11y.profile.test.mjs"], cwd=fixtures.WEB,
            capture_output=True, text=True, timeout=120,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_required_chromium_classifies_startup_failure_without_raw_stderr(self):
        for _diagnostic, category in _STARTUP_CASES:
            with self.subTest(category=category):
                observed = self._check_required_browser(self._results[f"startup:{category}"])
                self.assertIn(
                    f"Chromium startup failed at Target.getTargets (exit 23): {category}.", observed
                )
                self.assertNotIn("/not-for-output", observed)

    def test_required_chromium_distinguishes_a_disconnect_after_its_first_reply(self):
        observed = self._check_required_browser(self._results["disconnect"])
        self.assertIn(
            "Chromium audit failed at Target.attachToTarget (exit 24): DevTools connection closed.",
            observed,
        )

    def test_unclassified_renderer_exception_preserves_only_requested_location(self):
        report = self._check_required_browser(self._results["renderer"], member_report=True)
        self.assertEqual(report, {
            "browserErrors": [{"pageIndex": 0, "width": 1280, "message": "Native Chromium audit failed."}],
            "failures": [],
        })

    def test_linux_uses_the_normal_process_model_and_browser_sandbox(self):
        self.assertIsNotNone(self._node, "Node is required to check the Chromium arguments")
        result = self._results["platform"]
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            json.loads(result.stdout), [[], ["--single-process", "--no-zygote", "--no-sandbox"]]
        )


if __name__ == "__main__":
    unittest.main()
