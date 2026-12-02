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
# The first-reply deadline a test passes where a real browser starts cold on a shared hosted runner (issue 1349: a
# first reply at 8048 ms failed the product's 8000 ms). The product's own default stays 8000.
COLD_RUNNER_DEADLINE_MS = 30000

# A fictional browser for the passed-deadline tests. Its mode is its file name. Every start, `--version` included,
# goes to its trace, so a test can show that nothing started. Times are by its own clock, from its own start.
#   answers-at-8500  answers Target.createTarget 8500 ms after it started; on Browser.close it exits once that
#                    answer is written
#   answers-at-7000  answers Target.createTarget 7000 ms after it started; exits at once on Browser.close
#   answers-at-once  answers Target.createTarget at once and never answers a later request; on Browser.close it
#                    answers and exits
#   silent           answers nothing and stays alive until it is stopped
PASSED_DEADLINE_BROWSER = r'''#!/usr/bin/env node
const fs = require('node:fs');
const mode = require('node:path').basename(__filename);
fs.appendFileSync(__filename + '.trace', (process.argv.includes('--version') ? '--version' : 'launch') + '\n');
if (process.argv.includes('--version')) { console.log('Chromium 159.0.0.0'); process.exit(0); }
const write = (message) => fs.writeSync(4, JSON.stringify(message) + '\0');
const firstAt = {'answers-at-8500': 8500, 'answers-at-7000': 7000, 'answers-at-once': 0}[mode];
let input = '', firstWritten = false, closeId = null;
const close = (id) => { write({id, result: {}}); process.exit(0); };
fs.createReadStream(null, {fd: 3, encoding: 'utf8'}).on('data', (part) => {
  input += part;
  let end;
  while ((end = input.indexOf('\0')) !== -1) {
    const {id, method} = JSON.parse(input.slice(0, end));
    input = input.slice(end + 1);
    fs.appendFileSync(__filename + '.trace', method + '\n');
    if (mode === 'silent') continue;
    if (method === 'Target.createTarget') {
      setTimeout(() => {
        write({id, result: {targetId: 'fictional'}});
        firstWritten = true;
        if (closeId !== null) close(closeId);
      }, Math.max(0, firstAt - performance.now()));
    } else if (method === 'Browser.close') {
      if (mode === 'answers-at-7000') process.exit(0);
      if (mode === 'answers-at-8500' && !firstWritten) closeId = id;
      else close(id);
    }
  }
});
'''

# Loaded into the Node process under test (the entry, or the exported function's caller) with --require, never into a
# fictional browser: each timer that process arms with the global setTimeout (the module's request timers, and no
# other code of it uses that global) and each unref of one goes to <this file>.armed, one JSON line each. So the value
# a timer is armed with is read as it is armed, with no race against the clock.
TIMER_RECORDER = r'''const fs = require('node:fs')
const record = __filename + '.armed'
const arm = globalThis.setTimeout
let count = 0
globalThis.setTimeout = function setTimeout(callback, delay, ...rest) {
  const n = ++count
  const timer = arm(callback, delay, ...rest)
  fs.appendFileSync(record, JSON.stringify(['arm', n, delay]) + '\n')
  const unref = timer.unref
  timer.unref = function () {
    fs.appendFileSync(record, JSON.stringify(['unref', n]) + '\n')
    return unref.call(this)
  }
  return timer
}
'''

# The exported function, called as a module caller would: argv[1] is a JSON spec (command; deadlineMs when the call
# passes the option; second, a request the caller sends once the target is open). Prints one JSON line.
CALL_THE_FUNCTION = r'''
import { withChromiumTarget } from './src/chromium.target.mjs'
const spec = JSON.parse(process.argv[1])
const useTarget = async (_directory, send, _target, record) => {
  if (!spec.second) return { record }
  const sentAt = performance.now()
  try {
    await send(spec.second, {})
    return { record, second: 'answered' }
  } catch (error) {
    return { record, second: error.message, secondAfterMs: Math.round(performance.now() - sentAt) }
  }
}
try {
  const out = Object.hasOwn(spec, 'deadlineMs')
    ? await withChromiumTarget(spec.command, useTarget, { deadlineMs: spec.deadlineMs })
    : await withChromiumTarget(spec.command, useTarget)
  console.log(JSON.stringify({ result: 'resolved', ...out }))
} catch (error) {
  console.log(JSON.stringify({ result: 'rejected', name: error.constructor.name, message: error.message,
    startup: error.startup ?? null }))
}
'''


class ChromiumStartup(unittest.TestCase):
    def fictional_browser(self, folder, mode):
        browser = folder / mode
        browser.write_text(PASSED_DEADLINE_BROWSER, encoding="utf-8")
        browser.chmod(0o700)
        return browser

    def started(self, browser):
        """What the fictional browser recorded of its starts and requests; [] when it never started."""
        trace = browser.parent / (browser.name + ".trace")
        return trace.read_text().splitlines() if trace.exists() else []

    def timer_recorder(self, folder):
        recorder = folder / "timers.cjs"
        recorder.write_text(TIMER_RECORDER, encoding="utf-8")
        return recorder

    def armed(self, recorder):
        """The timers the process under test armed, in order: [milliseconds, unref'd]; [] when it armed none."""
        record = recorder.parent / (recorder.name + ".armed")
        armed = []
        for line in (record.read_text().splitlines() if record.exists() else []):
            entry = json.loads(line)
            if entry[0] == "arm":
                self.assertEqual(entry[1], len(armed) + 1, line)
                armed.append([entry[2], False])
            else:
                self.assertEqual(entry[0], "unref", line)
                armed[entry[1] - 1][1] = True
        return armed

    def assert_deadline_record(self, startup, passed, message):
        """The checks every record of this module gets: the deadline it reports, and a timer that never fired
        early (a timer cannot fire before its time, so load cannot reverse this; 1 ms allows for rounding)."""
        self.assertEqual(startup["method"], "Target.createTarget", message)
        self.assertEqual(startup["deadlineMs"], 8000 if passed is None else passed, message)
        if startup["deadlineExpired"]:
            self.assertGreaterEqual(startup["elapsedMs"], startup["deadlineMs"] - 1, message)

    def call_the_function(self, folder, spec, timeout=18):
        """Returns the caller's one line and the timers its process armed."""
        node = shutil.which("node")
        self.assertIsNotNone(node, "Node is required for Chromium startup qualification")
        env = {"PATH": os.environ["PATH"], "TMPDIR": str(folder)}
        recorder = self.timer_recorder(folder)
        run = subprocess.run([node, "--require", str(recorder), "--input-type=module", "-e", CALL_THE_FUNCTION,
                              json.dumps(spec)], cwd=WEB, env=env, capture_output=True, text=True, timeout=timeout)
        self.assertEqual(run.stderr, "", "Unexpected output from the exported function's caller")
        self.assertEqual(run.returncode, 0, run.stdout)
        lines = run.stdout.splitlines()
        self.assertEqual(len(lines), 1, run.stdout)
        out = json.loads(lines[0])
        if out.get("startup") or out.get("record"):
            self.assert_deadline_record(out.get("startup") or out["record"], spec.get("deadlineMs"), out)
        self.assertEqual(list(folder.glob("libration-wcag-*")), [], "Owned profile remained after the call")
        return out, self.armed(recorder)

    def probe(self, folder, executable=None, deadline=None, closes=True):
        """Runs the entry. With a fictional browser, the entry's process also records each timer it arms: through the
        entry the requests are Target.createTarget and, while the browser still runs at shutdown (`closes`),
        Browser.close, whose timer alone is unref'd; each is armed at exactly the deadline the record reports."""
        node = shutil.which("node")
        self.assertIsNotNone(node, "Node is required for Chromium startup qualification")
        env = {k: os.environ[k] for k in ("PATH", "CI", "LIBRATION_REQUIRE_BROWSER", "LIBRATION_BROWSER_SHELL",
               "CHROME_BIN", "PLAYWRIGHT_BROWSERS_PATH") if k in os.environ}
        env["TMPDIR"] = str(folder)
        recorder = None
        if executable:
            env["LIBRATION_BROWSER_SHELL"] = str(executable)
            recorder = self.timer_recorder(folder)
        # Passed nothing, the bound stays 18 s: a default that silently grew turns red. Passed a value, the bound
        # leaves 30 s beyond it for the version probes (5 s each), the three 1 s shutdown waits and the profile's
        # removal, so a hung browser still ends in the module's own record.
        arguments, timeout = ([], 18) if deadline is None else ([f"--deadline-ms={deadline}"], deadline / 1000 + 30)
        preload = ["--require", str(recorder)] if recorder else []
        run = subprocess.run([node, *preload, ENTRY, *arguments], cwd=WEB, env=env, capture_output=True, text=True,
                             timeout=timeout)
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
        self.assertTrue(startup["method"] == "Target.createTarget"
                        and startup["deadlineMs"] == (8000 if deadline is None else deadline), record)
        self.assert_deadline_record(startup, deadline, record)
        self.assertTrue(startup["outcome"] in {"reply", "deadline", "reply-pipe-closed", "launch-failed",
                                              "unreadable-reply", "command-rejected", "invalid-reply",
                                              "process-exited", "startup-error"})
        print("CHROMIUM-STARTUP " + json.dumps(record, sort_keys=True))
        if recorder:
            expected = 8000 if deadline is None else deadline
            self.assertEqual(self.armed(recorder), [[expected, False]] + ([[expected, True]] if closes else []), record)
        self.assertEqual(list(folder.glob("libration-wcag-*")), [], "Owned profile remained after startup")
        self.assertEqual(record["cleanup"], "complete", record)
        return run.returncode, startup

    def test_installed_chromium_opens_a_target_and_removes_its_profile(self):
        with tempfile.TemporaryDirectory(prefix="startup-real-") as directory:
            code, startup = self.probe(Path(directory), deadline=COLD_RUNNER_DEADLINE_MS)
        self.assertEqual(code, 0, startup)
        self.assertEqual(startup["deadlineMs"], COLD_RUNNER_DEADLINE_MS, startup)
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
            # The browser has exited before shutdown, so no Browser.close is sent: one timer.
            code, startup = self.probe(folder, browser, deadline=COLD_RUNNER_DEADLINE_MS, closes=False)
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
                code, startup = self.probe(folder, shell,
                                           deadline=COLD_RUNNER_DEADLINE_MS if mode == "timely" else None)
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

    def test_the_deadline_the_caller_passes_governs_the_first_reply(self):
        # Rows 1 and 2 are the only real-time races of this module. Row 1's gap: a reply about 8.5 s after the
        # browser started against 30 s, about 21 s. Row 2's: a 1 s timer against a reply about 7 s after the
        # browser started, about 6 s. Row 3 is the real test's own setting on a browser that never answers.
        rows = (("answers-at-8500", COLD_RUNNER_DEADLINE_MS), ("answers-at-7000", 1000),
                ("silent", COLD_RUNNER_DEADLINE_MS))
        for mode, deadline in rows:
            with self.subTest(mode=mode), tempfile.TemporaryDirectory(prefix="startup-passed-") as directory:
                folder = Path(directory)
                browser = self.fictional_browser(folder, mode)
                code, startup = self.probe(folder, browser, deadline=deadline)
                self.assertEqual(startup["deadlineMs"], deadline, startup)
                if mode == "answers-at-8500":
                    self.assertEqual((code, startup["outcome"], startup["deadlineExpired"]), (0, "reply", False), startup)
                    self.assertGreater(startup["firstReplyMs"], 8000, startup)
                    self.assertIsNone(startup["replyPipe"]["lateFirstReplyMs"], startup)
                    self.assertEqual(self.started(browser), ["--version", "launch", "Target.createTarget",
                                                             "Browser.close"])
                elif mode == "answers-at-7000":
                    self.assertEqual((code, startup["outcome"], startup["deadlineExpired"]), (1, "deadline", True), startup)
                    self.assertIsNone(startup["firstReplyMs"], startup)
                else:
                    self.assertEqual((code, startup["outcome"], startup["deadlineExpired"]), (1, "deadline", True), startup)
                    self.assertEqual((startup["firstReplyMs"], startup["replyPipeClosedMs"], startup["exitCode"]),
                                     (None, None, None), startup)
                    self.assertEqual(startup["replyPipe"], {"beforeOutcome": {"receivedBytes": False, "parsedFrames": 0},
                                                            "duringShutdown": {"receivedBytes": False, "parsedFrames": 0},
                                                            "lateFirstReplyMs": None})
                    trace = self.started(browser)
                    self.assertEqual((trace.count("launch"), trace.count("Target.createTarget")), (1, 1), trace)

    def test_the_probe_refuses_an_argument_it_cannot_honour_and_starts_nothing(self):
        # Each refusal the entry declares, its whole sentence, and the arguments that must earn it. A refusal the
        # entry adds later fails here until its row is written.
        refusals = {
            "unknown-argument": (
                "The startup probe takes no argument other than --deadline-ms=N.",
                (["--deadline"], ["--deadline-ms-extra=5"], ["30000"], ["--DEADLINE-MS=30000"], [""],
                 ["-deadline-ms=30000"], ["--deadline_ms=30000"], ["--deadline-ms=30000", "--verbose"],
                 ["--verbose", "--deadline-ms=30000"], ["--deadline-ms=30000", "--deadline-ms=30000", "--x"])),
            "repeated-argument": (
                "The startup probe takes --deadline-ms=N once at most.",
                (["--deadline-ms=30000", "--deadline-ms=30000"], ["--deadline-ms=30000", "--deadline-ms=abc"],
                 ["--deadline-ms=1", "--deadline-ms"], ["--deadline-ms", "--deadline-ms"])),
            "invalid-deadline": (
                "A first-reply deadline is a whole number of milliseconds from 1 to 120000, in plain decimal digits.",
                tuple([f"--deadline-ms={value}"] for value in (
                    "0", "00", "-1", "+1", "1.5", "3e4", "1e3", "030000", "abc", "", "120001", str(2 ** 31),
                    "99999999999999999999", " 30000", "30000 ", "0x10", "30_000", "\uff13\uff10\uff10\uff10\uff10",
                    "30000\n")) + (["--deadline-ms"],)),
        }
        node = shutil.which("node")
        self.assertIsNotNone(node, "Node is required for Chromium startup qualification")
        declared = subprocess.run(
            [node, "--input-type=module", "-e", "import { probeRefusals } from './src/chromium.target.mjs';"
             " console.log(JSON.stringify(probeRefusals))"], cwd=WEB, capture_output=True, text=True, timeout=18)
        self.assertEqual((declared.returncode, declared.stderr), (0, ""), declared.stdout)
        self.assertEqual(json.loads(declared.stdout), {key: sentence for key, (sentence, _) in refusals.items()})
        for refusal, (sentence, cases) in refusals.items():
            for arguments in cases:
                with self.subTest(refusal=refusal, arguments=arguments), \
                        tempfile.TemporaryDirectory(prefix="startup-refused-") as directory:
                    folder = Path(directory)
                    browser = self.fictional_browser(folder, "answers-at-once")
                    env = {"PATH": os.environ["PATH"], "TMPDIR": str(folder), "LIBRATION_BROWSER_SHELL": str(browser)}
                    run = subprocess.run([node, ENTRY, *arguments], cwd=WEB, env=env, capture_output=True,
                                         text=True, timeout=18)
                    self.assertEqual(run.stderr, "")
                    self.assertEqual(run.stdout, json.dumps({"outcome": "arguments-refused", "refusal": refusal,
                                                             "reason": sentence}, separators=(",", ":")) + "\n")
                    self.assertEqual(run.returncode, 2)
                    self.assertEqual(self.started(browser), [], "A refusal started the browser")
                    self.assertEqual(sorted(p.name for p in folder.iterdir()), [browser.name],
                                     "A refusal wrote into its folder")

    def test_an_accepted_bound_is_reported_as_passed(self):
        # Witnessed by the reported deadline and by both timers armed at it (the probe reads them as they are armed),
        # never by an outcome. At 1 ms the entry shuts the browser down about a second after it starts it, so a
        # browser that starts late (a loaded runner) may be stopped before its first statement: only the version
        # probe, which the entry waits for, is sure to be in its trace, and the rest is a prefix of the whole.
        whole = ["--version", "launch", "Target.createTarget", "Browser.close"]
        for deadline in (1, 120000):
            with self.subTest(deadline=deadline), tempfile.TemporaryDirectory(prefix="startup-bound-") as directory:
                folder = Path(directory)
                browser = self.fictional_browser(folder, "answers-at-once")
                code, startup = self.probe(folder, browser, deadline=deadline)
                trace = self.started(browser)
                self.assertEqual(startup["deadlineMs"], deadline, startup)
                self.assertEqual(code, 0 if startup["outcome"] == "reply" else 1, startup)
                if deadline == 1:
                    self.assertIn(startup["outcome"], ("reply", "deadline"), startup)
                    self.assertEqual(trace[:1], ["--version"], trace)
                    self.assertEqual(trace, whole[:len(trace)], trace)
                else:
                    self.assertEqual((code, startup["outcome"], trace), (0, "reply", whole), startup)

    def test_the_exported_function_refuses_a_deadline_before_it_makes_its_folder(self):
        sentence = ("A first-reply deadline is a whole number of milliseconds from 1 to 120000, "
                    "in plain decimal digits.")
        for value in (0, -1, 1.5, 120001, 2 ** 31, 1e21, None, True, "30000", "030000", [30000], {}):
            with self.subTest(value=value), tempfile.TemporaryDirectory(prefix="startup-call-") as directory:
                folder = Path(directory)
                browser = self.fictional_browser(folder, "answers-at-once")
                out, armed = self.call_the_function(folder, {"command": str(browser), "deadlineMs": value})
                self.assertEqual(out, {"result": "rejected", "name": "RangeError", "message": sentence,
                                       "startup": None})
                self.assertEqual(armed, [], "A refused deadline armed a timer")
                self.assertEqual(self.started(browser), [], "A refused deadline started the browser")
                self.assertEqual(sorted(p.name for p in folder.iterdir()), sorted([browser.name, "timers.cjs"]),
                                 "A refused deadline made a folder")

    def test_the_exported_function_without_the_option_keeps_the_products_default(self):
        with tempfile.TemporaryDirectory(prefix="startup-call-") as directory:
            folder = Path(directory)
            browser = self.fictional_browser(folder, "answers-at-once")
            out, armed = self.call_the_function(folder, {"command": str(browser)})
        record = out.get("record") or out["startup"]
        self.assertEqual(record["deadlineMs"], 8000, out)
        self.assertEqual(armed, [[8000, False], [8000, True]], out)

    def test_a_passed_deadline_governs_every_request_of_its_session(self):
        # Passed 9000 ms, more than the product's 8000, so the browser has longer for its first reply than any test
        # gives it on main. It answers that request at once and never answers Page.navigate. Each request's timer is
        # read as it is armed, and Page.navigate is rejected no sooner than 9000 ms after it was sent: a timer never
        # fires early, so load cannot reverse this, and a timer that kept 8000 for later requests fails it.
        passed = 9000
        with tempfile.TemporaryDirectory(prefix="startup-call-") as directory:
            folder = Path(directory)
            browser = self.fictional_browser(folder, "answers-at-once")
            out, armed = self.call_the_function(folder, {"command": str(browser), "deadlineMs": passed,
                                                         "second": "Page.navigate"}, timeout=passed / 1000 + 30)
            trace = self.started(browser)
        self.assertEqual(out["result"], "resolved", out)
        self.assertEqual((out["record"]["outcome"], out["record"]["deadlineMs"]), ("reply", passed), out)
        self.assertEqual(armed, [[passed, False], [passed, False], [passed, True]], out)
        self.assertEqual(out["second"], "Chromium did not answer Page.navigate.", out)
        self.assertGreaterEqual(out["secondAfterMs"], passed - 1, out)
        self.assertEqual(trace, ["launch", "Target.createTarget", "Page.navigate", "Browser.close"])
