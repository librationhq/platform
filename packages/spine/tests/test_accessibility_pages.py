"""Accessibility inputs from the served member routes, with fictional storage."""
import hashlib
import html
import json
import os
import pathlib
import shutil
import signal
import subprocess
import tempfile
import unittest
from contextvars import ContextVar
from datetime import datetime, timedelta, timezone
from tempfile import TemporaryDirectory
from unittest.mock import MagicMock, patch
from urllib.parse import parse_qs, urlsplit

import psycopg
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.routing import APIRoute, iter_route_contexts
from fastapi.testclient import TestClient
from starlette.routing import Mount, get_route_path

from packages.spine import record_requests, ride_back
from packages.spine.api import app as api
from packages.spine.api import ask_door, receipt_door, session

WEB = pathlib.Path(__file__).resolve().parents[3] / "web"
FIXTURE_ID = "20000000-0000-4000-8000-000000000054"
RECEIPT = "fictional-accessibility-receipt"
STOP = "fictional-accessibility-email-link"
PLACE = "Fictional north ramp"
REPLY = "The fictional ramp light is still out."
APPEAL = "fictional-accessibility-appeal-receipt"
ASK_TOKEN = "a" * record_requests.TOKEN_LENGTH
ISSUER = "https://campus-login.example.edu"

# The driver asks each candidate browser `--version` before it starts one, within the limit its caller passes in this
# variable (whole milliseconds). A real browser can start cold on a shared hosted runner well past five seconds (issue
# 1523); every test here that starts the driver for a real browser passes 30000 ms, the cold-runner budget the start-up
# probe's own real-browser test passes for the same check (issue 1349) and the first-reply time issue 1523's audit
# names for such a runner.
VERSION_DEADLINE_VARIABLE = "LIBRATION_BROWSER_VERSION_DEADLINE_MS"
COLD_RUNNER_VERSION_DEADLINE_MS = 30000
COLD_RUNNER_VERSION_DEADLINE = {VERSION_DEADLINE_VARIABLE: str(COLD_RUNNER_VERSION_DEADLINE_MS)}
COMMAND_DEADLINE_VARIABLE = "LIBRATION_BROWSER_COMMAND_DEADLINE_MS"
COLD_RUNNER_COMMAND_DEADLINE_MS = 30000
COLD_RUNNER_COMMAND_DEADLINE = {COMMAND_DEADLINE_VARIABLE: str(COLD_RUNNER_COMMAND_DEADLINE_MS)}
COLD_RUNNER_BROWSER_DEADLINES = {**COLD_RUNNER_VERSION_DEADLINE, **COLD_RUNNER_COMMAND_DEADLINE}

# A fictional browser that answers `--version` only after 5.5 s (the audit of issue 1523 reproduced the hosted failures
# with 5.2 s), then serves the native audit: it reports `label` for a textarea without a label, and nothing else.
SLOW_FICTIONAL_AUDIT_BROWSER = r"""#!/usr/bin/env node
const { createReadStream, readFileSync, writeSync } = require('node:fs')
const { fileURLToPath } = require('node:url')
if (process.argv.includes('--version')) {
  setTimeout(() => { console.log('Chromium 159.0.0.0'); process.exit(0) }, 5500)
} else {
  let url = null
  let input = ''
  createReadStream(null, { fd: 3, encoding: 'utf8' }).on('data', chunk => {
    input += chunk
    let end
    while ((end = input.indexOf('\0')) !== -1) {
      const { id, method, params } = JSON.parse(input.slice(0, end))
      input = input.slice(end + 1)
      let result = {}
      if (method === 'Target.getTargets') {
        result = { targetInfos: [{ targetId: 'fictional-target', type: 'page', url: 'about:blank' }] }
      }
      if (method === 'Target.createTarget') result = { targetId: 'fictional-target' }
      if (method === 'Target.attachToTarget') result = { sessionId: 'fictional-session' }
      if (method === 'Page.navigate') { url = params.url; result = { frameId: 'fictional-frame' } }
      if (method === 'Page.getResourceContent') result = { content: readFileSync(fileURLToPath(url), 'utf8') }
      if (method === 'Page.createIsolatedWorld') result = { executionContextId: 1 }
      if (method === 'Runtime.evaluate') {
        const call = /^window\.auditServerPage\((.*), (\d+)\)$/.exec(params.expression)
        if (!call) {
          result = { result: { value: true } }
        } else {
          const page = readFileSync(fileURLToPath(url), 'utf8')
          const violations = page.includes('<textarea') && !page.includes('<label') ? ['label: ["textarea"]'] : []
          result = { result: { value: { surface: JSON.parse(call[1]), width: Number(call[2]), violations,
            incomplete: [], targetSize: 'passes', passes: 1, inapplicable: 0, focus: { targets: 1, failures: [] },
            horizontalOverflow: 0 } } }
        }
      }
      writeSync(4, JSON.stringify({ id, result }) + '\0')
      if (method === 'Browser.close') process.exit(0)
    }
  })
}
"""


# Named responses from the 32 receipt/notice/email states (including
# dispatch_expired) plus the 8 `/ask` member-door states (40 pages / 80 audits).
KNOWN_MEMBER_PAGES = {
    "receipt status", "receipt contest empty", "receipt contest accepted", "receipt with two contests",
    "receipt unrouted", "receipt routed", "receipt done", "receipt closed_verified",
    "receipt closed_unverified", "receipt not_campus", "receipt reopened", "receipt unknown",
    "receipt returned", "receipt missing place", "receipt refused", "receipt unavailable",
    "unanchored appeal receipt", "receipt emergency contest admitted", "receipt emergency contest queued",
    "report API appeal refusal", "notice active", "notice expired", "notice state notice_resolved",
    "notice state expired", "notice state withdrawn", "notice state rejected",
    "notice state dispatch_expired", "notice state unknown",
    "notice reply form", "notice reply recorded", "email opt-out confirmation", "email opt-out recorded",
    "ask form", "ask empty refusal", "ask filed", "ask emergency filed",
    "ask status waiting", "ask refused", "ask report empty refusal", "ask report sent",
}


def is_html(media_type: str | None) -> bool:
    return bool(media_type and media_type.split(";", 1)[0].strip().lower() == "text/html")


def _is_console_build_route(route) -> bool:
    if isinstance(route, APIRoute) and route.path == "/{spa_path:path}" and route.name == "console_spa":
        return True
    if isinstance(route, Mount) and route.path == "/assets" and route.name == "console-assets":
        return True
    return False


def campus_member_routes(app: FastAPI | None = None):
    """Copy the application's routes without the console build's catch-all mount."""
    source = api.app if app is None else app
    return [route for route in source.routes if not _is_console_build_route(route)]


class BrowserLaunchDiagnostics(unittest.TestCase):
    def required_browser(self, body, *, member_report=False):
        node = shutil.which("node")
        self.assertIsNotNone(node, "Node is required to run the accessibility audit")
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
            result = subprocess.run(
                [node, "src/a11y.chromium.mjs", "--server", *(["--member-report"] if member_report else [])],
                cwd=WEB, input=json.dumps({"fixture": "<!doctype html><title>Fictional page</title>"}),
                env={
                    "PATH": os.environ.get("PATH", ""),
                    "TMPDIR": directory,
                    "LIBRATION_BROWSER_SHELL": str(executable),
                    "LIBRATION_REQUIRE_BROWSER": "1",
                    **COLD_RUNNER_BROWSER_DEADLINES,
                },
                encoding="utf-8", capture_output=True, timeout=60,
            )
        self.assertEqual(result.returncode, 1, result.stderr)
        if member_report:
            self.assertEqual(result.stderr, "")
            return json.loads(result.stdout)
        self.assertEqual(result.stdout, "")
        return result.stderr

    def test_chromium_profile_cleanup(self):
        node = shutil.which("node")
        self.assertIsNotNone(node, "Node is required to check Chromium profile cleanup")
        result = subprocess.run(
            [node, "--test", "src/a11y.profile.test.mjs"], cwd=WEB,
            capture_output=True, text=True, timeout=120,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_required_chromium_classifies_startup_failure_without_raw_stderr(self):
        cases = (
            ("No usable sandbox!", "sandbox unavailable"),
            ("Remote debugging pipe file descriptors are not open.", "DevTools pipe unavailable"),
            ("error while loading shared libraries: fictional.so", "browser library unavailable"),
            ("unexpected startup detail", "unclassified startup failure"),
        )
        for diagnostic, category in cases:
            with self.subTest(category=category):
                message = json.dumps(diagnostic + "\nFictional fixture path /not-for-output\n")
                observed = self.required_browser(
                    f"process.stderr.write({message}, () => process.exit(23));"
                )
                self.assertIn(
                    f"Chromium startup failed at Target.getTargets (exit 23): {category}.", observed
                )
                self.assertNotIn("/not-for-output", observed)

    def test_required_chromium_distinguishes_a_disconnect_after_its_first_reply(self):
        observed = self.required_browser(r'''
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
''')
        self.assertIn(
            "Chromium audit failed at Target.attachToTarget (exit 24): DevTools connection closed.",
            observed,
        )

    def test_unclassified_renderer_exception_preserves_only_requested_location(self):
        report = self.required_browser(r'''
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
''', member_report=True)
        self.assertEqual(report, {
            "browserErrors": [{"pageIndex": 0, "width": 1280, "message": "Native Chromium audit failed."}],
            "failures": [],
        })

    def test_linux_uses_the_normal_process_model_and_browser_sandbox(self):
        node = shutil.which("node")
        self.assertIsNotNone(node, "Node is required to check the Chromium arguments")
        arguments = subprocess.check_output(
            [node, "--input-type=module", "-e",
             "import {chromiumPlatformArguments} from './src/a11y.chromium.mjs';"
             "console.log(JSON.stringify(['linux','darwin'].map(chromiumPlatformArguments)));"],
            cwd=WEB, text=True, timeout=10,
        )
        self.assertEqual(
            json.loads(arguments), [[], ["--single-process", "--no-zygote", "--no-sandbox"]]
        )


# What a fictional browser does when it is started for the audit, once its version check has passed: it writes a mark
# beside itself and exits 23, so the driver's words show that the version check passed and this browser was started.
LAUNCHED = 'require("node:fs").writeFileSync(__filename + ".launched", "");\n' \
           'process.stderr.write("fictional launch\\n", () => process.exit(23));'
STARTED = "Chromium startup failed at Target.getTargets (exit 23): unclassified startup failure."
NEVER_ANSWERS = ('require("node:fs").writeFileSync(__filename + ".pid", String(process.pid));\n'
                 'process.on("SIGTERM", () => {});\nsetInterval(() => {}, 1000);')
EXITS_3 = ('process.stderr.write("error while loading shared libraries: libfictional.so\\n/not-for-output/fictional\\n",'
           ' () => process.exit(3));')
KILLED = 'process.kill(process.pid, "SIGHUP");\nsetInterval(() => {}, 1000);'
NO_VERSION = 'console.log("Fictional Browser build seven");\nprocess.exit(0);'
ANSWERS = 'console.log("Google Chrome for Testing 159.0.0.0");\nprocess.exit(0);'
SLOW = 'setTimeout(() => { console.log("Google Chrome for Testing 159.0.0.0"); process.exit(0) }, 5500);'


def alive(pid):
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    return True


class BrowserVersionCheck(unittest.TestCase):
    """The driver's version check: its limit comes from its caller, and each way it ends has its own words."""

    def setUp(self):
        self.folder = pathlib.Path(self.enterContext(tempfile.TemporaryDirectory(prefix="libration-version-check-")))
        # Only node and the fictional browsers are on this PATH: no browser the machine has can answer for them.
        self.bin = self.folder / "bin"
        self.bin.mkdir()
        node = shutil.which("node")
        self.assertIsNotNone(node, "Node is required to run the accessibility audit")
        (self.bin / "node").symlink_to(node)

    def browser(self, name, version, mode=0o700):
        path = self.bin / name
        path.write_text(
            "#!/usr/bin/env node\n"
            f'if (process.argv.includes("--version")) {{\n{version}\n}} else {{\n{LAUNCHED}\n}}\n',
            encoding="utf-8")
        path.chmod(mode)
        return path

    def audit(self, *, browser=None, required=True, member_report=False, limit=COLD_RUNNER_VERSION_DEADLINE_MS,
              command_limit=None, path=None, cwd=WEB, timeout=60):
        """Run the driver's entry; return (exit status, what it printed for the reader of that mode)."""
        env = {"PATH": str(self.bin) if path is None else path, "TMPDIR": str(self.folder)}
        if browser is not None:
            env["LIBRATION_BROWSER_SHELL"] = str(browser)
        if required:
            env["LIBRATION_REQUIRE_BROWSER"] = "1"
        if limit is not None:
            env[VERSION_DEADLINE_VARIABLE] = str(limit)
        if command_limit is not None:
            env[COMMAND_DEADLINE_VARIABLE] = str(command_limit)
        try:
            run = subprocess.run(
                [str(self.bin / "node"), str(WEB / "src/a11y.chromium.mjs"), "--server",
                 *(["--member-report"] if member_report else [])],
                cwd=cwd, input=json.dumps({"fixture": "<!doctype html><title>Fictional page</title>"}),
                env=env, encoding="utf-8", capture_output=True, timeout=timeout)
        finally:
            # A browser left by a check that did not end is stopped here, by the pid it wrote.
            for pid_file in self.bin.glob("*.pid"):
                pid = int(pid_file.read_text())
                if alive(pid):
                    os.kill(pid, signal.SIGKILL)
        if member_report:
            self.assertEqual(run.stderr, "", "the driver ended on an uncaught error")
            return run.returncode, json.loads(run.stdout)
        return run.returncode, run.stdout + run.stderr

    def test_a_browser_slower_than_five_seconds_passes_within_the_passed_limit(self):
        slow = self.browser("fictional-chromium", SLOW)
        for required in (True, False):
            with self.subTest(required=required):
                (self.bin / "fictional-chromium.launched").unlink(missing_ok=True)
                code, said = self.audit(browser=slow, required=required)
                self.assertEqual((code, said), (1, STARTED + "\n"))
                self.assertTrue((self.bin / "fictional-chromium.launched").exists())

    def test_a_browser_that_never_answers_ends_at_the_passed_limit_with_its_command_and_limit(self):
        silent = self.browser("fictional-chromium", NEVER_ANSWERS)
        words = f"Chromium version check ran past its limit: {silent} --version did not answer within 1500 ms.\n"
        for required in (True, False):
            with self.subTest(required=required):
                self.assertEqual(self.audit(browser=silent, required=required, limit=1500, timeout=30), (1, words))
        with self.subTest(member_report=True):
            self.assertEqual(self.audit(browser=silent, member_report=True, limit=1500, timeout=30), (1, {
                "browserErrors": ["Chromium version check ran past its limit of 1500 ms."], "failures": []}))
        self.assertFalse(list(self.bin.glob("*.launched")))

    def test_each_other_end_of_the_version_check_fails_with_its_own_words_and_never_skips(self):
        rows = (
            ("exits-3", EXITS_3, 'exited with status 3 (stderr "error while loading shared libraries: '
                                 'libfictional.so\\n/not-for-output/fictional\\n", stdout "")',
             "Chromium version check exited with status 3: browser library unavailable."),
            ("killed", KILLED, "was killed by SIGHUP", "Chromium version check was killed by SIGHUP."),
            ("no-version", NO_VERSION, 'answered without a version: "Fictional Browser build seven\\n"',
             "Chromium version check answered without a version."),
        )
        for name, version, detail, diagnostic in rows:
            browser = self.browser(name, version)
            for required in (True, False):
                with self.subTest(browser=name, required=required):
                    self.assertEqual(self.audit(browser=browser, required=required),
                                     (1, f"Chromium version check failed: {browser} --version {detail}.\n"))
            with self.subTest(browser=name, member_report=True):
                code, report = self.audit(browser=browser, member_report=True)
                self.assertEqual((code, report), (1, {"browserErrors": [diagnostic], "failures": []}))
                self.assertNotIn("not-for-output", json.dumps(report))
        self.assertFalse(list(self.bin.glob("*.launched")))

    def test_a_candidate_that_is_not_there_is_passed_over_for_one_that_answers(self):
        # google-chrome is the first candidate on PATH and is not there; chromium answers.
        self.browser("chromium", ANSWERS)
        self.assertEqual(self.audit(), (1, STARTED + "\n"))
        self.assertTrue((self.bin / "chromium.launched").exists())

    def test_only_no_startable_browser_at_all_is_unavailable_and_only_that_skips(self):
        # A candidate that is there but cannot be executed cannot be started either.
        self.browser("chromium", ANSWERS, mode=0o600)
        tried = "(tried google-chrome, chromium, chromium-browser)"
        code, said = self.audit(required=False)
        self.assertEqual((code, json.loads(said)), (0, {"unavailable": f"Chromium unavailable {tried}"}))
        self.assertEqual(self.audit(), (1, f"Chromium unavailable {tried}\n"))
        self.assertEqual(self.audit(member_report=True),
                         (1, {"browserErrors": ["Chromium unavailable in required mode."], "failures": []}))

    def test_a_limit_that_is_not_a_whole_number_of_milliseconds_is_refused_before_any_browser_is_asked(self):
        browser = self.browser("fictional-chromium", 'require("node:fs").writeFileSync(__filename + ".asked", "");\n'
                               + ANSWERS)
        overflow_limit = str(0x80000000)
        words = f"{VERSION_DEADLINE_VARIABLE} must be a whole number of milliseconds.\n"
        for limit in ("", "0", "-1", "1.5", "5s", " 30000", overflow_limit, "9007199254740992", "99999999999999999999"):
            with self.subTest(limit=limit):
                self.assertEqual(self.audit(browser=browser, required=False, limit=limit, timeout=30), (1, words))
        for limit in ("0", overflow_limit):
            with self.subTest(member_report=True, limit=limit):
                self.assertEqual(self.audit(browser=browser, member_report=True, limit=limit, timeout=30), (1, {
                    "browserErrors": ["Chromium version check limit was refused."], "failures": []}))
        cmd_words = f"{COMMAND_DEADLINE_VARIABLE} must be a whole number of milliseconds.\n"
        with self.subTest(command_limit=overflow_limit):
            self.assertEqual(
                self.audit(browser=browser, required=False, command_limit=overflow_limit, timeout=30),
                (1, cmd_words),
            )
        with self.subTest(member_report=True, command_limit=overflow_limit):
            self.assertEqual(
                self.audit(browser=browser, member_report=True, command_limit=overflow_limit, timeout=30),
                (1, {"browserErrors": ["Chromium command limit was refused."], "failures": []}),
            )
        self.assertEqual(list(self.bin.glob("*.asked")) + list(self.bin.glob("*.launched")), [])

    def test_max_32bit_timeout_limits_are_accepted_without_overflow_warning(self):
        browser = self.browser("fictional-chromium", ANSWERS)
        max_limit = 0x7FFFFFFF
        with self.subTest(mode="required"):
            code, said = self.audit(
                browser=browser, required=True, limit=max_limit, command_limit=max_limit, timeout=30
            )
            self.assertEqual((code, said), (1, STARTED + "\n"))
            self.assertNotIn("TimeoutOverflowWarning", said)
            self.assertTrue((self.bin / "fictional-chromium.launched").exists())
        with self.subTest(mode="member-report"):
            code, report = self.audit(
                browser=browser, member_report=True, limit=max_limit, command_limit=max_limit, timeout=30
            )
            self.assertEqual((code, report), (1, {"browserErrors": [STARTED], "failures": []}))

    def test_present_executable_failing_with_eacces_or_empty_path_segment_never_skips(self):
        # (a) 0o700 script whose #! interpreter is 0o600 (EACCES) must fail in all modes.
        interp = self.folder / "fictional-interpreter"
        interp.write_text("#!/bin/sh\n", encoding="utf-8")
        interp.chmod(0o600)
        script = self.bin / "chromium"
        script.write_text(f"#!{interp}\n", encoding="utf-8")
        script.chmod(0o700)
        self.assertTrue(script.is_file() and os.access(script, os.X_OK))
        self.assertFalse(os.access(interp, os.X_OK))
        for browser_arg, label in ((script, str(script)), (None, "chromium")):
            expected = f"Chromium version check failed: {label} --version could not run (EACCES).\n"
            for required in (False, True):
                with self.subTest(case="eacces-interpreter", via=label, required=required):
                    self.assertEqual(self.audit(browser=browser_arg, required=required), (1, expected))
            with self.subTest(case="eacces-interpreter", via=label, member_report=True):
                self.assertEqual(
                    self.audit(browser=browser_arg, member_report=True),
                    (1, {"browserErrors": ["Chromium version check could not run (EACCES)."], "failures": []}),
                )

        # (b) PATH collision: 0o600 file before OR after a 0o700 missing-#! file.
        dir_nonexec = self.folder / "path-nonexec"
        dir_nonexec.mkdir()
        nonexec = dir_nonexec / "chromium"
        nonexec.write_text("#!/usr/bin/env node\n" + ANSWERS + "\n", encoding="utf-8")
        nonexec.chmod(0o600)

        dir_missing = self.folder / "path-missing-interp"
        dir_missing.mkdir()
        missing_interp = self.folder / "missing-fictional-interpreter"
        broken = dir_missing / "chromium"
        broken.write_text(f"#!{missing_interp}\n", encoding="utf-8")
        broken.chmod(0o700)

        for order, path_value in (
            ("nonexec-first", f"{dir_nonexec}{os.pathsep}{dir_missing}"),
            ("broken-first", f"{dir_missing}{os.pathsep}{dir_nonexec}"),
        ):
            for required in (False, True):
                with self.subTest(case="path-collision", order=order, required=required):
                    code, said = self.audit(required=required, path=path_value)
                    self.assertEqual(code, 1, f"broken PATH candidate skipped: {said!r}")
                    self.assertFalse(said.startswith("Chromium unavailable"), said)
                    self.assertIn("chromium --version could not run (", said)
            with self.subTest(case="path-collision", order=order, member_report=True):
                code, report = self.audit(member_report=True, path=path_value)
                self.assertEqual(code, 1)
                self.assertEqual(report["failures"], [])
                self.assertEqual(len(report["browserErrors"]), 1)
                self.assertRegex(report["browserErrors"][0], r"^Chromium version check could not run \((?:EACCES|ENOENT)\)\.$")

        # (c) Empty PATH segment (meaning CWD `.` on POSIX) with present 0o700 ./chromium missing #!.
        cwd_dir = self.folder / "cwd-with-broken-chromium"
        cwd_dir.mkdir()
        cwd_chromium = cwd_dir / "chromium"
        cwd_chromium.write_text(f"#!{missing_interp}\n", encoding="utf-8")
        cwd_chromium.chmod(0o700)
        empty_bin = self.folder / "empty-bin"
        empty_bin.mkdir()
        empty_segment_path = f"{os.pathsep}{empty_bin}"
        expected_enoent = "Chromium version check failed: chromium --version could not run (ENOENT).\n"
        for required in (False, True):
            with self.subTest(case="empty-path-segment", required=required):
                self.assertEqual(
                    self.audit(required=required, path=empty_segment_path, cwd=cwd_dir),
                    (1, expected_enoent),
                )
        with self.subTest(case="empty-path-segment", member_report=True):
            self.assertEqual(
                self.audit(member_report=True, path=empty_segment_path, cwd=cwd_dir),
                (1, {"browserErrors": ["Chromium version check could not run (ENOENT)."], "failures": []}),
            )

    def test_all_candidate_failures_are_kept_in_driver_output_and_member_report(self):
        self.browser("google-chrome", EXITS_3)
        self.browser("chromium", NO_VERSION)
        code, said = self.audit(required=True)
        self.assertEqual(code, 1)
        self.assertIn("google-chrome --version exited with status 3", said)
        self.assertIn("chromium --version answered without a version", said)
        code, report = self.audit(member_report=True)
        self.assertEqual((code, report), (1, {
            "browserErrors": [
                "Chromium version check exited with status 3: browser library unavailable.",
                "Chromium version check answered without a version.",
            ],
            "failures": [],
        }))

    def test_search_continues_past_a_failed_candidate_to_one_that_answers(self):
        self.browser("google-chrome", EXITS_3)
        self.browser("chromium", ANSWERS)
        self.assertEqual(self.audit(), (1, STARTED + "\n"))
        self.assertTrue((self.bin / "chromium.launched").exists())
        self.assertFalse((self.bin / "google-chrome.launched").exists())

    def test_a_browser_slower_than_five_seconds_passes_when_no_limit_is_passed(self):
        slow = self.browser("fictional-chromium", SLOW)
        self.assertEqual(self.audit(browser=slow, required=True, limit=None), (1, STARTED + "\n"))
        self.assertTrue((self.bin / "fictional-chromium.launched").exists())

    def test_long_version_stderr_is_cut_to_bounded_length(self):
        long_stderr = "A" * 200 + "TAIL_MUST_BE_CUT"
        noisy = self.browser(
            "noisy-chromium",
            f'process.stderr.write({json.dumps(long_stderr)}, () => process.exit(1));',
        )
        code, said = self.audit(browser=noisy, required=True)
        self.assertEqual(code, 1)
        self.assertIn("A" * 200 + "...", said)
        self.assertNotIn("TAIL_MUST_BE_CUT", said)

    def test_a_version_string_is_not_taken_when_the_check_exits_nonzero_or_times_out(self):
        nonzero = self.browser(
            "version-then-exit-1",
            'process.stdout.write("Chromium 159.0.0.0\\n", () => process.exit(1));',
        )
        with self.subTest(case="nonzero-exit"):
            code, said = self.audit(browser=nonzero, required=True)
            self.assertEqual(code, 1)
            self.assertIn("exited with status 1", said)
        hangs = self.browser(
            "version-then-hangs",
            'require("node:fs").writeFileSync(__filename + ".pid", String(process.pid));\n'
            'process.on("SIGTERM", () => {});\n'
            'process.stdout.write("Chromium 159.0.0.0\\n");\n'
            'setInterval(() => {}, 1000);',
        )
        with self.subTest(case="timeout-after-printing-version"):
            code, said = self.audit(browser=hangs, required=True, limit=1000, timeout=30)
            self.assertEqual(code, 1)
            self.assertIn("did not answer within 1000 ms", said)
        self.assertFalse(list(self.bin.glob("*.launched")))


class MemberRouteClient(TestClient):
    """Keep the serving application and route alongside the final response's bytes."""

    def __init__(self, app, **options):
        self.handled = ContextVar("member_audit_routes")

        async def record(scope, receive, send):
            await app(scope, receive, send)
            if scope["type"] == "http":
                # A mount can dispatch to a different app with its own route paths.
                self.handled.get().append((scope.get("app"), scope.get("route"), get_route_path(scope)))

        super().__init__(record, **options)

    def send(self, request, **options):
        routes = []
        token = self.handled.set(routes)
        try:
            response = super().send(request, **options)
        finally:
            self.handled.reset(token)
        # A redirect may have produced earlier responses in the same call.
        if routes:
            response.extensions["member_audit_route"] = routes[-1]
        return response


class ServerAccessibilityPages(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.dict(os.environ, {"SPINE_TENANT_ID": FIXTURE_ID}))
        self.client = self.enterContext(MemberRouteClient(api.app, base_url="http://example.edu"))
        self.conn = MagicMock()
        self.conn.__enter__.return_value = self.conn
        self.cursor = self.conn.cursor.return_value.__enter__.return_value
        self.connect = self.enterContext(patch.object(api, "_conn", return_value=self.conn))
        self.responses = {}

    @property
    def pages(self):
        return {name: response.content.decode("utf-8") for name, response in self.responses.items()}

    def capture(self, name, response, status, *markers):
        self.assertEqual(response.status_code, status, name)
        self.assertTrue(is_html(response.headers["content-type"]), name)
        for marker in markers:
            self.assertIn(marker, response.text, name)
        self.assertNotIn(name, self.responses, f"Duplicate member-page fixture: {name}")
        self.responses[name] = response

    def receipt_pages(self):
        state = receipt_door.Status("received", FIXTURE_ID, PLACE, None)
        with (patch.object(receipt_door, "read", side_effect=lambda value, *_:
                           FIXTURE_ID if value == RECEIPT else None),
              patch.object(receipt_door, "status", return_value=state) as read_status,
              patch.object(api.appeal, "submit_appeal", return_value={"disposition": "appealed"}) as submit):
            self.capture("receipt status", self.client.get(f"/r/{RECEIPT}"), 200,
                         PLACE, "for=why", "id=why", "<button type=submit>")
            self.capture("receipt contest empty", self.client.post(f"/r/{RECEIPT}", data={"why": ""}),
                         422, PLACE, "id=why")
            submit.assert_not_called()
            read_status.return_value = state._replace(contests=(REPLY,))
            self.capture("receipt contest accepted",
                         self.client.post(f"/r/{RECEIPT}", data={"why": REPLY}), 200,
                         REPLY, "id=why")
            self.assertEqual(submit.call_args.kwargs["words"], REPLY)
            another = "The fictional ramp sign is also difficult to read."
            read_status.return_value = state._replace(contests=(REPLY, another))
            self.capture("receipt with two contests", self.client.get(f"/r/{RECEIPT}"), 200,
                         REPLY, another, "id=contests", "aria-labelledby=contests")
            for key in (*receipt_door.DRAFTS, "returned"):
                if key == "received":
                    continue
                read_status.return_value = state._replace(key=key, role="Fictional facilities desk")
                sentence = (receipt_door.REENTERED_TRIAGE if key == "returned" else
                            receipt_door.SEATED.get(key, receipt_door.DRAFTS[key])
                            .replace("{place}", PLACE).replace("{owner role}", "Fictional facilities desk"))
                self.capture(f"receipt {key}", self.client.get(f"/r/{RECEIPT}"), 200,
                             html.escape(sentence), "id=why")
            read_status.return_value = state._replace(place=None)
            self.capture("receipt missing place", self.client.get(f"/r/{RECEIPT}"), 200,
                         html.escape(receipt_door.DRAFTS["received"]), "id=why")
            self.capture("receipt refused", self.client.get("/r/fictional-unknown"), 404,
                         html.escape(receipt_door.REFUSED))
            self.connect.side_effect = psycopg.OperationalError("fictional storage outage")
            try:
                self.capture("receipt unavailable", self.client.get(f"/r/{RECEIPT}"), 503,
                             html.escape(receipt_door.UNAVAILABLE))
            finally:
                self.connect.side_effect = None

        with (patch.object(receipt_door, "read", side_effect=lambda value, _, domain=None:
                           FIXTURE_ID if value == APPEAL and domain == receipt_door.APPEAL_DOMAIN else None),
              patch.object(receipt_door, "appeal_said", return_value=REPLY)):
            self.capture("unanchored appeal receipt", self.client.get(f"/r/{APPEAL}"), 200,
                         REPLY, html.escape(receipt_door.ANYONE_WITH_THE_APPEAL_LINK))
            self.assertNotIn("<form", self.pages["unanchored appeal receipt"])

        with (patch.object(receipt_door, "read", return_value=FIXTURE_ID),
              patch.object(receipt_door, "status", return_value=state),
              patch.object(api, "tripwire_hit", return_value=True),
              patch.object(api, "_seal_deflection") as seal,
              patch.object(api.appeal, "submit_appeal") as submit):
            for queued in (False, True):
                submit.return_value = {"disposition": "queued" if queued else "appealed"}
                name = "queued" if queued else "admitted"
                marker = receipt_door.CONTEST_QUEUED if queued else receipt_door.CONTEST_RECEIVED
                self.capture(f"receipt emergency contest {name}",
                             self.client.post(f"/r/{RECEIPT}", data={"why": REPLY}), 200,
                             html.escape(receipt_door.DEFLECTION_HEADING), html.escape(marker))
            seal.assert_called_once()

        with patch.object(api.appeal, "submit_appeal", side_effect=api.appeal.NotYours):
            self.capture("report API appeal refusal", self.client.post("/api/reports", json={
                "content_text": REPLY, "appeal": {"receipt": RECEIPT},
            }), 404, html.escape(receipt_door.REFUSED))

    def notice_pages(self):
        now = datetime(2026, 11, 22, 12, tzinfo=timezone.utc)
        def delivery(expiry, state):
            return (FIXTURE_ID, "Fictional facilities desk", expiry, state,
                    "Fictional reviewer", now, FIXTURE_ID)

        with (patch.object(api, "datetime", wraps=datetime) as clock,
              patch.object(api, "_record_fetch", return_value=True) as record):
            clock.now.return_value = now
            self.cursor.fetchone.return_value = delivery(now + timedelta(days=1), "notice_active")
            self.capture("notice active", self.client.get(f"/n/{FIXTURE_ID}"), 200,
                         "<h1>Campus notice</h1>", "This notice is valid until")
            record.assert_called_once()
            self.cursor.fetchone.return_value = delivery(now - timedelta(days=1), "notice_active")
            self.capture("notice expired", self.client.get(f"/n/{FIXTURE_ID}"), 200,
                         "This notice has expired")
            record.assert_called_once()
            for state, message in (*api.OVER_STATES.items(), ("unknown", api.UNKNOWN_STATE)):
                self.cursor.fetchone.return_value = delivery(now + timedelta(days=1), state)
                self.capture(f"notice state {state}", self.client.get(f"/n/{FIXTURE_ID}"),
                             200, html.escape(message))
            record.assert_called_once()

        # The first lookup misses a delivery and the actual ride-back renderer
        # reads the fictional ask from its own persistence boundary.
        leaf = next(iter(ride_back.QUESTIONS))
        self.cursor.fetchone.side_effect = [None, (FIXTURE_ID, FIXTURE_ID, leaf)]
        try:
            with (patch.object(ride_back, "assert_session_tenant"),
                  patch.object(ride_back, "receivable", return_value=(True, None)),
                  patch.object(ride_back, "_place_of", return_value=PLACE)):
                self.capture("notice reply form", self.client.get(f"/n/{FIXTURE_ID}"), 200,
                             "<legend>", PLACE,
                             *(f"formaction='/n/{FIXTURE_ID}/{word}'" for word in ride_back.BUTTONS))
        finally:
            self.cursor.fetchone.side_effect = None

        with patch.object(ride_back, "answer", side_effect=[True, False]) as answer:
            self.capture("notice reply recorded", self.client.post(f"/n/{FIXTURE_ID}/no"), 200,
                         html.escape(ride_back.THANKS))
            refused = self.client.post(f"/n/{FIXTURE_ID}/no")
            self.assertEqual((refused.status_code, refused.json()), (404, {"detail": "no such notice page"}))
            self.assertEqual(answer.call_args.kwargs["word"], "no")

    def email_pages(self):
        stopped = False

        def store(_cursor, *, record, **_values):
            nonlocal stopped
            if stopped:
                return False
            stopped = record
            return True

        with (patch.object(api, "read_email_stop_token", return_value=FIXTURE_ID),
              patch.object(api, "assert_session_tenant"),
              patch.object(api, "stop_email_by_link", side_effect=store)):
            self.capture("email opt-out confirmation", self.client.get(f"/stop-email/{STOP}"), 200,
                         "<h1>Stop routine email</h1>", "<form method=post>", "Opening this page changed nothing")
            self.assertFalse(stopped)
            self.capture("email opt-out recorded", self.client.post(f"/stop-email/{STOP}"), 200,
                         "<h1>Routine email stopped</h1>")
            self.assertTrue(stopped)
            refused = self.client.get(f"/stop-email/{STOP}")
            self.assertEqual((refused.status_code, refused.json()), (404, {"detail": api.EMAIL_STOP_REFUSED}))

    def ask_pages(self):
        short = record_requests.ref(FIXTURE_ID)
        with (patch.object(ask_door, "_conn", return_value=self.conn),
              patch.object(record_requests, "fictional", return_value=True),
              patch.object(record_requests, "file_request", return_value=(ASK_TOKEN, FIXTURE_ID)) as filed,
              patch.object(record_requests, "her_state", side_effect=lambda _c, *, token, **_:
                           (short, "waiting") if token == ASK_TOKEN else None),
              patch.object(api, "submit_report", return_value={
                  "disposition": "admitted", "card_id": FIXTURE_ID, "report_id": FIXTURE_ID,
              }) as submit,
              patch.object(receipt_door, "token", return_value=RECEIPT)):
            self.capture("ask form", self.client.get("/ask"), 200,
                         html.escape(ask_door.ASK_DRAFTS["N-5"]), "for=words", "id=words", "<button type=submit>")
            self.capture("ask empty refusal", self.client.post("/ask", data={"words": ""}), 422,
                         html.escape(ask_door.WHY_EMPTY), "id=words")
            filed.assert_not_called()
            with patch.object(ask_door, "tripwire_hit", return_value=False):
                self.capture("ask filed", self.client.post("/ask", data={"words": REPLY}), 200,
                             short, f"/ask/{ASK_TOKEN}", html.escape(ask_door.ASK_DRAFTS["N-9"]))
            with patch.object(ask_door, "tripwire_hit", return_value=True):
                self.capture("ask emergency filed", self.client.post("/ask", data={"words": REPLY}), 200,
                             html.escape(receipt_door.DEFLECTION_HEADING), f"/ask/{ASK_TOKEN}",
                             html.escape(ask_door.CONTROL))
            self.capture("ask status waiting", self.client.get(f"/ask/{ASK_TOKEN}"), 200,
                         short, html.escape(ask_door.ASK_DRAFTS["N-10"]))
            self.capture("ask refused", self.client.get("/ask/fictional-unknown"), 404,
                         html.escape(ask_door.ASK_DRAFTS["N-12"]))
            self.capture("ask report empty refusal", self.client.post("/ask/report", data={"words": ""}), 422,
                         html.escape(ask_door.REPORT_REFUSED), 'href="/ask"')
            submit.assert_not_called()
            self.cursor.fetchone.return_value = ("none",)
            with patch.object(ask_door, "tripwire_hit", return_value=False):
                self.capture("ask report sent", self.client.post("/ask/report", data={"words": REPLY}), 200,
                             html.escape(ask_door.REPORT_SENT), f"/r/{RECEIPT}",
                             html.escape(ask_door.RECEIPT_LABEL))
            submit.assert_called_once()

    def collect(self):
        self.receipt_pages()
        self.notice_pages()
        self.email_pages()
        self.ask_pages()
        missing = KNOWN_MEMBER_PAGES.difference(self.responses)
        self.assertFalse(missing, f"Missing known member pages: {sorted(missing)}")
        self.verify_served_by_reviewed_app()

    def verify_served_by_reviewed_app(self):
        contexts = list(iter_route_contexts(api.app.routes))
        for name, response in self.responses.items():
            method = response.request.method
            app, handler, path = response.extensions.get("member_audit_route", (None, None, None))
            self.assertIs(app, api.app, f"{name}: body was not served by the reviewed application")
            route = next((entry for entry in contexts
                          if isinstance(handler, APIRoute) and entry.original_route is handler
                          and method in (entry.methods or ()) and entry.path_regex.fullmatch(path)), None)
            self.assertIsNotNone(route, f"{name}: no registered {method} route for the served body")

    def test_served_page_audit_works_when_console_build_is_mounted(self):
        shell = (WEB / "index.html").read_bytes()
        fake_browser = (
            "#!/usr/bin/env node\n"
            "const { createReadStream, readFileSync, writeSync } = require('node:fs')\n"
            "const { fileURLToPath } = require('node:url')\n"
            "if (process.argv.includes('--version')) { console.log('Chromium 159.0.0.0'); process.exit(0) }\n"
            "let url = null, input = ''\n"
            "createReadStream(null, { fd: 3, encoding: 'utf8' }).on('data', chunk => {\n"
            "  input += chunk\n"
            "  let end\n"
            "  while ((end = input.indexOf('\\0')) !== -1) {\n"
            "    const { id, method, params } = JSON.parse(input.slice(0, end))\n"
            "    input = input.slice(end + 1)\n"
            "    let result = {}\n"
            "    if (method === 'Target.getTargets') {\n"
            "      result = { targetInfos: [{ targetId: 'fictional-target', type: 'page', url: 'about:blank' }] }\n"
            "    }\n"
            "    if (method === 'Target.createTarget') result = { targetId: 'fictional-target' }\n"
            "    if (method === 'Target.attachToTarget') result = { sessionId: 'fictional-session' }\n"
            "    if (method === 'Page.navigate') { url = params.url; result = { frameId: 'fictional-frame' } }\n"
            "    if (method === 'Page.getResourceContent') result = { content: readFileSync(fileURLToPath(url), 'utf8') }\n"
            "    if (method === 'Page.createIsolatedWorld') result = { executionContextId: 1 }\n"
            "    if (method === 'Runtime.evaluate') {\n"
            "      const call = /^window\\.auditServerPage\\((.*), (\\d+)\\)$/.exec(params.expression)\n"
            "      result = call ? { result: { value: { surface: JSON.parse(call[1]), width: Number(call[2]),\n"
            "        violations: [], incomplete: [], targetSize: 'passes', passes: 1, inapplicable: 0,\n"
            "        focus: { targets: 1, failures: [] }, horizontalOverflow: 0 } } } : { result: { value: true } }\n"
            "    }\n"
            "    writeSync(4, JSON.stringify({ id, result }) + '\\0')\n"
            "    if (method === 'Browser.close') process.exit(0)\n"
            "  }\n"
            "})\n"
        )
        with TemporaryDirectory(prefix="libration-built-dist-") as folder:
            root = pathlib.Path(folder)
            dist = root / "dist"
            (dist / "assets").mkdir(parents=True)
            (dist / "index.html").write_bytes(shell)
            (dist / "assets" / "fictional.js").write_text("export {}\n", encoding="utf-8")

            mounted = FastAPI()
            mounted.router.routes.extend(campus_member_routes())
            api.mount_console(mounted, dist)
            self.assertTrue(any(_is_console_build_route(route) for route in mounted.routes))
            self.assertFalse(any(_is_console_build_route(route) for route in campus_member_routes(mounted)))
            with TestClient(mounted, base_url="https://example.edu") as client:
                spa = client.get("/console")
                self.assertEqual(spa.status_code, 200)
                self.assertTrue(is_html(spa.headers["content-type"]))
                self.assertEqual(spa.content, shell)

            browser = root / "fictional-chromium"
            browser.write_text(fake_browser, encoding="utf-8")
            browser.chmod(0o700)
            env = {"LIBRATION_BROWSER_SHELL": str(browser), "LIBRATION_REQUIRE_BROWSER": "1"}
            with patch.object(api, "app", mounted), patch.dict(os.environ, env):
                html_case = ServerAccessibilityPages("test_member_routes_serve_the_html_used_in_the_accessibility_audit")
                html_result = html_case.run()
                self.assertEqual(html_result.errors, [])
                self.assertEqual(html_result.failures, [])
                self.assertTrue(KNOWN_MEMBER_PAGES.issubset(html_case.responses))

                browser_case = ServerAccessibilityPages("test_member_route_accessibility_in_chromium")
                browser_result = browser_case.run()
                self.assertEqual(browser_result.skipped, [])
                self.assertEqual(browser_result.errors, [])
                self.assertEqual(browser_result.failures, [])

    def test_server_mount_serves_the_same_shell_for_every_spa_entry(self):
        shell = (WEB / "index.html").read_bytes()
        with TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            (root / "index.html").write_bytes(shell)
            app = FastAPI()
            api.mount_console(app, root)
            self.assertTrue(any(
                route.path == "/{spa_path:path}" and route.methods == {"GET"}
                for route in iter_route_contexts(app.routes)
            ))
            with TestClient(app, base_url="https://example.edu") as client:
                for path in ("/", "/emergency-help", "/console", "/n/malformed/link", "/missing"):
                    with self.subTest(path=path):
                        response = client.get(path)
                        self.assertEqual(response.status_code, 200)
                        self.assertTrue(is_html(response.headers["content-type"]))
                        self.assertEqual(response.content, shell)
                for path in ("/api/missing", "/webhooks/missing"):
                    refused = client.get(path)
                    self.assertEqual(refused.status_code, 404)
                    self.assertTrue(refused.headers["content-type"].startswith("application/json"))

    def test_campus_sign_in_start_and_return_are_redirects_with_json_failures(self):
        prefix = "/api/console/session"
        provider = session.oidc.Provider(ISSUER, "fictional-console", "fictional-client")
        discovery = {"authorization_endpoint": f"{ISSUER}/authorize"}
        operator = session.WitnessedOperator(
            operator_id=FIXTURE_ID, tenant_id=FIXTURE_ID, handle="fictional-operator",
            display_name="Fictional Operator", campus="Fictional Campus", seat="dean")
        with (TestClient(api.app, base_url="https://example.edu", follow_redirects=False) as client,
              patch.object(session, "_secret", return_value=b"fictional-accessibility-cookie-fixture"),
              patch.dict(os.environ, {"SPINE_OIDC_REDIRECT_URI": ""}),
              patch.object(session.oidc, "provider", return_value=provider) as configured,
              patch.object(session.oidc, "required", return_value=False) as required,
              patch.object(session.oidc, "discover", return_value=discovery) as discover,
              patch.object(session.oidc, "exchange_code", return_value="fictional-id-result") as exchange,
              patch.object(session.oidc, "fetch_jwks", return_value={}),
              patch.object(session.oidc, "validate_id_token", return_value="fictional-subject"),
              patch.object(session, "_resolve_by_subject", return_value=operator),
              patch.object(session, "_resolve_operator", return_value=operator) as seat,
              patch.object(session, "_session_is_open", return_value=True)):
            retired = client.post(f"{prefix}/login", json={"handle": "fictional", "password": "fictional"})
            self.assertEqual((retired.status_code, retired.json()),
                             (410, {"detail": session._PASSWORD_RETIRED.detail}))
            start = client.get(f"{prefix}/oidc/start")
            self.assertEqual(start.status_code, 307)
            target = urlsplit(start.headers["location"])
            self.assertEqual(f"{target.scheme}://{target.netloc}", ISSUER)
            query = parse_qs(target.query)
            self.assertEqual(query["redirect_uri"], [f"https://example.edu{prefix}/oidc/callback"])
            self.assertIn(session.OIDC_FLOW_COOKIE, client.cookies)

            missing = client.get(f"{prefix}/oidc/callback", params={"state": query["state"][0]})
            self.assertEqual((missing.status_code, missing.json()),
                             (401, {"detail": session._OIDC_REFUSED.detail}))
            exchange.assert_not_called()

            returned = client.get(f"{prefix}/oidc/callback", params={
                "state": query["state"][0], "code": "fictional-code",
            })
            self.assertEqual((returned.status_code, returned.headers["location"]),
                             (303, session.OIDC_LANDING))
            self.assertIn(session.SESSION_COOKIE, client.cookies)
            self.assertNotIn(session.OIDC_FLOW_COOKIE, client.cookies)
            exchange.assert_called_once()
            who = client.get(f"{prefix}/whoami")
            self.assertEqual(who.status_code, 200)
            self.assertEqual(who.json()["operator_id"], FIXTURE_ID)
            seat.assert_called_once_with(FIXTURE_ID, FIXTURE_ID)

            discover.side_effect = session.oidc.IssuerMismatch("fictional mismatch")
            mismatch = client.get(f"{prefix}/oidc/start")
            self.assertEqual((mismatch.status_code, mismatch.json()),
                             (503, {"detail": session._IDP_ISSUER_MISMATCH.detail}))
            discover.side_effect = OSError("fictional provider unavailable")
            inaccessible = client.get(f"{prefix}/oidc/start")
            self.assertEqual((inaccessible.status_code, inaccessible.json()),
                             (503, {"detail": session._IDP_UNREACHABLE.detail}))

            configured.return_value = None
            for required_flag, detail in ((False, session._NO_IDP.detail),
                                          (True, session._OIDC_MISCONFIGURED.detail)):
                required.return_value = required_flag
                for endpoint in ("start", "callback"):
                    refusal = client.get(f"{prefix}/oidc/{endpoint}")
                    self.assertEqual((refusal.status_code, refusal.json()), (503, {"detail": detail}))

    def test_member_routes_serve_the_html_used_in_the_accessibility_audit(self):
        self.collect()

    def test_member_route_accessibility_in_chromium(self):
        self.collect()
        node = shutil.which("node")
        self.assertIsNotNone(node, "Node is required to run the accessibility audit")
        # 80 real document audits (40 pages at two widths) share a browser. Leave
        # room for them on the two-core hosted fast runner, while bounding both
        # the process and CDP calls.
        try:
            run = subprocess.run(
                [node, "src/a11y.chromium.mjs", "--server", "--member-report"],
                input=json.dumps(self.pages), cwd=WEB, encoding="utf-8", capture_output=True,
                env={**os.environ, **COLD_RUNNER_BROWSER_DEADLINES}, timeout=150,
            )
        except subprocess.TimeoutExpired:
            with self.subTest(stage="native member audit", deadline_seconds=150):
                self.fail("The complete native member audit exceeded its deadline")
            return
        # The native reporter screens rule IDs, runtime failures and cleanup separately.
        # Keep one subtest per finding; neither browser stderr nor DOM selectors belong here.
        try:
            result = json.loads(run.stdout)
        except json.JSONDecodeError:
            self.fail(f"Native member audit returned no readable report (exit {run.returncode})")
        if "unavailable" in result and not run.returncode:
            self.skipTest(result["unavailable"])
        if run.returncode:
            surfaces = list(self.responses)
            for diagnostic in result.get("browserErrors") or [f"exit {run.returncode}"]:
                if isinstance(diagnostic, dict):
                    index, width = diagnostic["pageIndex"], diagnostic["width"]
                    if type(index) is int and 0 <= index < len(surfaces) and width in (1280, 320):
                        diagnostic = f"{surfaces[index]} at {width}: {diagnostic['message']}"
                    else:
                        diagnostic = "Unrecognized native audit page or width."
                with self.subTest(browser_error=diagnostic):
                    self.fail("Native member audit failed")
        for finding in result["failures"]:
            surface, width = finding["surface"], finding["width"]
            if surface not in self.responses or width not in (1280, 320):
                with self.subTest(evidence="member finding belongs to a requested page and width"):
                    self.fail("Unexpected member page or width")
                continue
            issue = f"{surface} at {width} {finding['kind']}: {finding['detail']}"
            with self.subTest(member_accessibility=issue):
                self.fail(issue)
        if run.returncode:
            return
        self.assertEqual(list(result["pages"]), list(self.responses))
        expected = [(name, width, hashlib.sha256(response.content).hexdigest())
                    for name, response in self.responses.items() for width in (1280, 320)]
        observed = [(row["surface"], row["width"], row["sha256"]) for row in result["observations"]]
        with self.subTest(evidence="served body SHA-256 at each width"):
            self.assertEqual(observed, expected)
        print(result["diagnostics"])


class SlowBrowserReachesTheMemberAudit(unittest.TestCase):
    def test_the_member_audit_passes_its_cold_runner_limit_to_the_version_check(self):
        """A browser that answers `--version` after 5.5 s is audited, required or not: neither failed nor skipped."""
        routes = FastAPI()

        @routes.get("/fictional/directions", response_class=HTMLResponse)
        def directions():
            return ("<!doctype html><html lang=en><title>Fictional directions</title>"
                    "<main><h1>Fictional directions</h1><a href=/fictional>Back</a></main></html>")

        class OnePage(ServerAccessibilityPages):
            def collect(self):
                with TestClient(routes) as client:
                    self.capture("fictional directions", client.get("/fictional/directions"), 200, "<h1>")

        with tempfile.TemporaryDirectory(prefix="libration-slow-browser-") as folder:
            browser = pathlib.Path(folder) / "fictional-chromium"
            browser.write_text(SLOW_FICTIONAL_AUDIT_BROWSER, encoding="utf-8")
            browser.chmod(0o700)
            for required in ("1", "0"):
                env = {"LIBRATION_BROWSER_SHELL": str(browser), "LIBRATION_REQUIRE_BROWSER": required}
                with (self.subTest(required=required),
                      patch.dict(os.environ, env),
                      patch.object(subprocess, "run", wraps=subprocess.run) as run_driver):
                    if required == "0":
                        os.environ.pop("CI", None)  # put back with the rest when the patch ends
                    os.environ.pop(VERSION_DEADLINE_VARIABLE, None)
                    os.environ.pop(COMMAND_DEADLINE_VARIABLE, None)
                    result = OnePage("test_member_route_accessibility_in_chromium").run()
                    self.assertEqual(result.skipped, [])
                    self.assertEqual(result.errors, [])
                    self.assertEqual([(str(test), trace.splitlines()[-1]) for test, trace in result.failures], [])
                    self.assertEqual(run_driver.call_count, 1)
                    passed_env = run_driver.call_args.kwargs["env"]
                    self.assertEqual(passed_env.get(VERSION_DEADLINE_VARIABLE), str(COLD_RUNNER_VERSION_DEADLINE_MS))
                    self.assertEqual(passed_env.get(COMMAND_DEADLINE_VARIABLE), str(COLD_RUNNER_COMMAND_DEADLINE_MS))


if __name__ == "__main__":
    unittest.main()
