"""Qualify the first DevTools request; each control starts exactly one browser session."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest

WEB = Path(__file__).resolve().parents[3] / "web"
ENTRY = "src/chromium.target.mjs"


class ChromiumStartup(unittest.TestCase):
    def probe(self, folder, executable=None):
        node = shutil.which("node")
        self.assertIsNotNone(node, "Node is required for Chromium startup qualification")
        env = {k: os.environ[k] for k in ("PATH", "CI", "LIBRATION_REQUIRE_BROWSER", "LIBRATION_BROWSER_SHELL",
               "CHROME_BIN", "PLAYWRIGHT_BROWSERS_PATH") if k in os.environ}
        env["TMPDIR"] = str(folder)
        if executable:
            env["LIBRATION_BROWSER_SHELL"] = str(executable)
        run = subprocess.run([node, ENTRY], cwd=WEB, env=env, capture_output=True, text=True, timeout=18)
        self.assertFalse(bool(run.stderr), "Unexpected Chromium startup output")
        record = json.loads(run.stdout)
        if run.returncode == 3:
            self.assertTrue(record == {"outcome": "browser-unavailable"}, "Unexpected missing-browser report")
            if env.get("CI") or env.get("LIBRATION_REQUIRE_BROWSER") == "1":
                self.fail("Chromium unavailable in required mode")
            self.skipTest("Chromium unavailable on this machine")
        self.assertTrue(set(record) == {"browser", "startup", "cleanup"}, "Unexpected startup report fields")
        self.assertTrue(bool(re.fullmatch(r"(?:(?:Google )?Chrome(?: for Testing)?|Chromium) [0-9.]+",
                                          record["browser"])), "Expected a screened browser version")
        self.assertTrue(record["cleanup"] in ("complete", "failed", "not-started"), "Unexpected cleanup outcome")
        startup = record["startup"]
        clocks = ("elapsedMs", "spawnMs", "requestSentMs", "firstReplyMs", "replyPipeClosedMs")
        self.assertTrue(set(startup) == {*clocks, "method", "deadlineMs", "outcome", "deadlineExpired",
                                          "exitCode", "signal", "replyPipe"}, "Unexpected first-request report fields")
        self.assertTrue(all(startup[k] is None or (type(startup[k]) is int and startup[k] >= 0) for k in clocks))
        self.assertTrue(startup["exitCode"] is None or type(startup["exitCode"]) is int)
        self.assertTrue(startup["signal"] is None or bool(re.fullmatch(r"SIG[A-Z0-9]{1,12}", startup["signal"])))
        self.assertIs(type(startup["deadlineExpired"]), bool)
        pipe = startup["replyPipe"]
        self.assertEqual(set(pipe), {"beforeOutcome", "duringShutdown", "lateFirstReplyMs"})
        for phase in (pipe["beforeOutcome"], pipe["duringShutdown"]):
            self.assertEqual(set(phase), {"receivedBytes", "parsedFrames"})
            self.assertIs(type(phase["receivedBytes"]), bool)
            self.assertTrue(type(phase["parsedFrames"]) is int and phase["parsedFrames"] >= 0)
        late = pipe["lateFirstReplyMs"]
        self.assertTrue(late is None or (type(late) is int and late >= 0))
        self.assertTrue(startup["method"] == "Target.createTarget" and startup["deadlineMs"] == 8000)
        self.assertTrue(startup["outcome"] in {"reply", "deadline", "reply-pipe-closed", "launch-failed",
                                              "unreadable-reply", "command-rejected", "invalid-reply",
                                              "process-exited", "startup-error"})
        print("CHROMIUM-STARTUP " + json.dumps(record, sort_keys=True))
        self.assertEqual(list(folder.glob("libration-wcag-*")), [], "Owned profile remained after startup")
        self.assertEqual(record["cleanup"], "complete", record)
        return run.returncode, startup

    def test_installed_chromium_opens_a_target_and_removes_its_profile(self):
        with tempfile.TemporaryDirectory(prefix="startup-real-") as directory:
            code, startup = self.probe(Path(directory))
        self.assertEqual(code, 0, startup)
        self.assertEqual(startup["outcome"], "reply")
        self.assertTrue(startup["replyPipe"]["beforeOutcome"]["receivedBytes"])
        self.assertGreaterEqual(startup["replyPipe"]["beforeOutcome"]["parsedFrames"], 1)
        self.assertIsNone(startup["replyPipe"]["lateFirstReplyMs"])
        self.assertIsNotNone(startup["spawnMs"])
        self.assertIsNotNone(startup["requestSentMs"])
        self.assertIsNotNone(startup["firstReplyMs"])
        self.assertIsNone(startup["replyPipeClosedMs"])
        self.assertFalse(startup["deadlineExpired"])

    def test_first_request_distinguishes_silence_from_a_closed_reply_pipe(self):
        for mode, expected in (("silent", "deadline"), ("close-pipe", "reply-pipe-closed")):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory(prefix="startup-control-") as directory:
                folder = Path(directory)
                shell = folder / mode
                shell.write_text(
                    '#!/usr/bin/env node\n'
                    'const fs = require("node:fs");\n'
                    'if (process.argv.includes("--version")) { console.log("Chromium 159.0.0.0"); process.exit(0) }\n'
                    'fs.appendFileSync(__filename + ".trace", "launch\\n");\n'
                    'let data = "";\n'
                    'fs.createReadStream(null, {fd: 3, encoding: "utf8"}).on("data", part => {\n'
                    '  data += part; let end;\n'
                    '  while ((end = data.indexOf("\\0")) !== -1) {\n'
                    '    const cmd = JSON.parse(data.slice(0, end)); data = data.slice(end + 1);\n'
                    '    fs.appendFileSync(__filename + ".trace", cmd.method + "\\n");\n'
                    '    if (cmd.method === "Target.createTarget" && __filename.endsWith("close-pipe")) fs.closeSync(4);\n'
                    '  }\n'
                    '});\n', encoding="utf-8",
                )
                shell.chmod(0o700)
                code, startup = self.probe(folder, shell)
                self.assertEqual(code, 1, startup)
                self.assertEqual(startup["outcome"], expected)
                self.assertIsNone(startup["firstReplyMs"])
                self.assertEqual(startup["replyPipeClosedMs"] is None, mode == "silent")
                self.assertIsNone(startup["exitCode"])
                self.assertTrue(startup["deadlineExpired"])
                self.assertEqual(startup["replyPipe"]["beforeOutcome"], {"receivedBytes": False, "parsedFrames": 0})
                self.assertIsNone(startup["replyPipe"]["lateFirstReplyMs"])
                trace = (folder / (mode + ".trace")).read_text().splitlines()
                self.assertEqual(trace.count("launch"), 1)
                self.assertEqual(trace.count("Target.createTarget"), 1)
                self.assertNotIn("Page.navigate", trace)

    def test_browser_process_exiting_before_its_reply_is_reported_as_exited(self):
        with tempfile.TemporaryDirectory(prefix="startup-exit-") as directory:
            folder = Path(directory)
            browser = folder / "exits-on-first-request"
            browser.write_text(
                '#!/usr/bin/env node\n'
                'const fs = require("node:fs");\n'
                'if (process.argv.includes("--version")) { console.log("Chromium 159.0.0.0"); process.exit(0) }\n'
                'let input = "";\n'
                'fs.createReadStream(null, {fd: 3, encoding: "utf8"}).on("data", part => {\n'
                '  input += part; const end = input.indexOf("\\0");\n'
                '  if (end !== -1) {\n'
                '    const {method} = JSON.parse(input.slice(0, end));\n'
                '    process.exit(method === "Target.createTarget" ? 19 : 20);\n'
                '  }\n'
                '});\n',
                encoding="utf-8",
            )
            browser.chmod(0o700)
            code, startup = self.probe(folder, browser)
        self.assertEqual(code, 1)
        self.assertEqual(startup["exitCode"], 19)
        self.assertFalse(startup["deadlineExpired"])
        self.assertIsNone(startup["firstReplyMs"])
        self.assertEqual(startup["outcome"], "process-exited")

    def test_reply_pipe_observations_preserve_the_first_request_outcome(self):
        fixture = r'''#!/usr/bin/env node
const fs = require('node:fs');
const mode = require('node:path').basename(__filename);
if (process.argv.includes('--version')) { console.log('Chromium 159.0.0.0'); process.exit(0); }
const write = (message) => fs.writeSync(4, JSON.stringify(message) + '\0');
let pendingId, input = '';
fs.createReadStream(null, {fd: 3, encoding: 'utf8'}).on('data', (part) => {
  input += part;
  let end;
  while ((end = input.indexOf('\0')) !== -1) {
    const {id, method} = JSON.parse(input.slice(0, end));
    input = input.slice(end + 1);
    fs.appendFileSync(__filename + '.trace', method + '\n');
    if (method === 'Target.createTarget') {
      pendingId = id;
      if (mode === 'unmatched') write({method: 'Target.targetCreated', params: {}});
      if (mode === 'partial') fs.writeSync(4, '{"id":');
      if (mode === 'timely') write({id, result: {targetId: 'fictional'}});
    } else if (method === 'Browser.close') {
      if (mode === 'late') write({id: pendingId, result: {targetId: 'fictional'}});
      if (mode !== 'partial') write({id, result: {}});
      process.exit(0);
    }
  }
});
'''
        for mode, before, after in (("unmatched", (True, 1), (True, 1)), ("partial", (True, 0), (False, 0)),
                                    ("late", (False, 0), (True, 2)), ("timely", (True, 1), (True, 1))):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory(prefix="startup-observation-") as directory:
                folder = Path(directory)
                shell = folder / mode
                shell.write_text(fixture, encoding="utf-8")
                shell.chmod(0o700)
                code, startup = self.probe(folder, shell)
                pipe = startup["replyPipe"]
                for phase, expected in (("beforeOutcome", before), ("duringShutdown", after)):
                    self.assertEqual((pipe[phase]["receivedBytes"], pipe[phase]["parsedFrames"]), expected)
                self.assertEqual(code, 0 if mode == "timely" else 1)
                self.assertEqual(startup["outcome"], "reply" if mode == "timely" else "deadline")
                self.assertEqual(startup["deadlineExpired"], mode != "timely")
                self.assertEqual(startup["firstReplyMs"] is None, mode != "timely")
                if mode == "late":
                    self.assertGreaterEqual(pipe["lateFirstReplyMs"], startup["elapsedMs"])
                else:
                    self.assertIsNone(pipe["lateFirstReplyMs"])
                self.assertEqual((folder / (mode + ".trace")).read_text().splitlines(),
                                 ["Target.createTarget", "Browser.close"])
