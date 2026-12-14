"""Browser version-check diagnostics, PATH resolution, and deadline validation."""
import concurrent.futures
import json
import os
import pathlib
import shutil
import signal
import subprocess
import tempfile
import unittest

from packages.spine.tests import accessibility_browser_fixtures as fixtures


class _ScenarioDir:
    """Isolated temp folder + bin/ with only symlinked node and fictional browsers."""

    def __init__(self, root: pathlib.Path, name: str, node: str):
        self.folder = root / name
        self.bin = self.folder / "bin"
        self.bin.mkdir(parents=True)
        (self.bin / "node").symlink_to(node)

    def browser(self, name: str, version: str, mode: int = 0o700) -> pathlib.Path:
        path = self.bin / name
        path.write_text(
            "#!/usr/bin/env node\n"
            f'if (process.argv.includes("--version")) {{\n{version}\n}} else {{\n{fixtures.LAUNCHED}\n}}\n',
            encoding="utf-8",
        )
        path.chmod(mode)
        return path

    def reap_pid(self, pid_file: pathlib.Path) -> None:
        if not pid_file.exists():
            return
        try:
            pid = int(pid_file.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return
        if fixtures.alive(pid):
            try:
                os.kill(pid, signal.SIGKILL)
            except ProcessLookupError:
                pass

    def reap_all(self) -> None:
        for pid_file in self.bin.glob("*.pid"):
            self.reap_pid(pid_file)

    def run_driver(self, *, browser=None, required=True, member_report=False,
                   limit=fixtures.COLD_RUNNER_VERSION_DEADLINE_MS,
                   command_limit=None, path=None, cwd=fixtures.WEB, timeout=60):
        env = {"PATH": str(self.bin) if path is None else path, "TMPDIR": str(self.folder)}
        if browser is not None:
            env["LIBRATION_BROWSER_SHELL"] = str(browser)
        if required:
            env["LIBRATION_REQUIRE_BROWSER"] = "1"
        if limit is not None:
            env[fixtures.VERSION_DEADLINE_VARIABLE] = str(limit)
        if command_limit is not None:
            env[fixtures.COMMAND_DEADLINE_VARIABLE] = str(command_limit)
        try:
            return subprocess.run(
                [str(self.bin / "node"), str(fixtures.WEB / "src/a11y.chromium.mjs"), "--server",
                 *(["--member-report"] if member_report else [])],
                cwd=cwd, input=json.dumps({"fixture": "<!doctype html><title>Fictional page</title>"}),
                env=env, encoding="utf-8", capture_output=True, timeout=timeout,
            )
        finally:
            if browser is not None:
                self.reap_pid(pathlib.Path(f"{browser}.pid"))


class BrowserVersionCheck(unittest.TestCase):
    """The driver's version check: its limit comes from its caller, and each way it ends has its own words."""

    @classmethod
    def setUpClass(cls):
        node = shutil.which("node")
        if node is None:
            raise AssertionError("Node is required to run the accessibility audit")
        cls._tempdir = tempfile.TemporaryDirectory(prefix="libration-version-check-")
        root = pathlib.Path(cls._tempdir.name)
        cls._scenarios = {}
        cls._meta = {}
        jobs = []

        def scenario(name: str) -> _ScenarioDir:
            sc = _ScenarioDir(root, name, node)
            cls._scenarios[name] = sc
            return sc

        def enqueue(key, sc, **kw):
            jobs.append((key, sc, kw))

        # Schedule the two timed-wait scenarios first so they overlap completely with the fast checks.
        sc_silent = scenario("never_answers")
        silent_req = sc_silent.browser("fictional-chromium-required", fixtures.NEVER_ANSWERS)
        silent_opt = sc_silent.browser("fictional-chromium-optional", fixtures.NEVER_ANSWERS)
        silent_mem = sc_silent.browser("fictional-chromium-member", fixtures.NEVER_ANSWERS)
        cls._meta["never_answers"] = (silent_req, silent_opt, silent_mem)
        enqueue(("never_answers", True), sc_silent, browser=silent_req, required=True, limit=1500, timeout=30)
        enqueue(("never_answers", False), sc_silent, browser=silent_opt, required=False, limit=1500, timeout=30)
        enqueue(("never_answers", "member"), sc_silent, browser=silent_mem, member_report=True, limit=1500, timeout=30)

        sc_nonzero = scenario("nonzero_or_timeout")
        nonzero = sc_nonzero.browser(
            "version-then-exit-1",
            'process.stdout.write("Chromium 159.0.0.0\\n", () => process.exit(1));',
        )
        hangs = sc_nonzero.browser(
            "version-then-hangs",
            'require("node:fs").writeFileSync(__filename + ".pid", String(process.pid));\n'
            'process.on("SIGTERM", () => {});\n'
            'process.stdout.write("Chromium 159.0.0.0\\n");\n'
            'setInterval(() => {}, 1000);',
        )
        enqueue(("nonzero_or_timeout", "timeout"), sc_nonzero, browser=hangs, required=True, limit=1000, timeout=30)
        enqueue(("nonzero_or_timeout", "nonzero"), sc_nonzero, browser=nonzero, required=True)

        # Other version-check failure ends.
        sc_other = scenario("other_ends")
        other_rows = (
            ("exits-3", fixtures.EXITS_3, 'exited with status 3 (stderr "error while loading shared libraries: '
                                          'libfictional.so\\n/not-for-output/fictional\\n", stdout "")',
             "Chromium version check exited with status 3: browser library unavailable."),
            ("killed", fixtures.KILLED, "was killed by SIGHUP", "Chromium version check was killed by SIGHUP."),
            ("no-version", fixtures.NO_VERSION, 'answered without a version: "Fictional Browser build seven\\n"',
             "Chromium version check answered without a version."),
        )
        other_browsers = {}
        for name, version, detail, diagnostic in other_rows:
            browser = sc_other.browser(name, version)
            other_browsers[name] = (browser, detail, diagnostic)
            for required in (True, False):
                enqueue(("other_ends", name, required), sc_other, browser=browser, required=required)
            enqueue(("other_ends", name, "member"), sc_other, browser=browser, member_report=True)
        cls._meta["other_ends"] = other_browsers

        # Missing candidate skipped for answering one.
        sc_passover = scenario("passover")
        sc_passover.browser("chromium", fixtures.ANSWERS)
        enqueue(("passover",), sc_passover)

        # No startable browser at all.
        sc_unavail = scenario("unavailable")
        sc_unavail.browser("chromium", fixtures.ANSWERS, mode=0o600)
        enqueue(("unavailable", False), sc_unavail, required=False)
        enqueue(("unavailable", True), sc_unavail, required=True)
        enqueue(("unavailable", "member"), sc_unavail, member_report=True)

        # Invalid limits refused before asking any browser.
        sc_badlimit = scenario("bad_limits")
        bad_browser = sc_badlimit.browser(
            "fictional-chromium",
            'require("node:fs").writeFileSync(__filename + ".asked", "");\n' + fixtures.ANSWERS,
        )
        overflow_limit = str(0x80000000)
        bad_limits = ("", "0", "-1", "1.5", "5s", " 30000", overflow_limit, "9007199254740992", "99999999999999999999")
        member_limits = ("0", overflow_limit)
        cls._meta["bad_limits"] = (overflow_limit, bad_limits, member_limits)
        for limit in bad_limits:
            enqueue(("bad_limits", "plain", limit), sc_badlimit, browser=bad_browser, required=False, limit=limit, timeout=30)
        for limit in member_limits:
            enqueue(("bad_limits", "member", limit), sc_badlimit, browser=bad_browser, member_report=True, limit=limit, timeout=30)
        enqueue(("bad_limits", "cmd_plain"), sc_badlimit, browser=bad_browser, required=False, command_limit=overflow_limit, timeout=30)
        enqueue(("bad_limits", "cmd_member"), sc_badlimit, browser=bad_browser, member_report=True, command_limit=overflow_limit, timeout=30)

        # Max 32-bit timeout limits accepted without overflow warning.
        sc_max32 = scenario("max32")
        max32_browser = sc_max32.browser("fictional-chromium", fixtures.ANSWERS)
        max_limit = 0x7FFFFFFF
        enqueue(("max32", "required"), sc_max32, browser=max32_browser, required=True, limit=max_limit, command_limit=max_limit, timeout=30)
        enqueue(("max32", "member"), sc_max32, browser=max32_browser, member_report=True, limit=max_limit, command_limit=max_limit, timeout=30)

        # Present executable failing with EACCES / PATH collision / empty PATH segment.
        sc_eacces = scenario("eacces_path")
        interp = sc_eacces.folder / "fictional-interpreter"
        interp.write_text("#!/bin/sh\n", encoding="utf-8")
        interp.chmod(0o600)
        script = sc_eacces.bin / "chromium"
        script.write_text(f"#!{interp}\n", encoding="utf-8")
        script.chmod(0o700)

        dir_nonexec = sc_eacces.folder / "path-nonexec"
        dir_nonexec.mkdir()
        nonexec = dir_nonexec / "chromium"
        nonexec.write_text("#!/usr/bin/env node\n" + fixtures.ANSWERS + "\n", encoding="utf-8")
        nonexec.chmod(0o600)

        dir_missing = sc_eacces.folder / "path-missing-interp"
        dir_missing.mkdir()
        missing_interp = sc_eacces.folder / "missing-fictional-interpreter"
        broken = dir_missing / "chromium"
        broken.write_text(f"#!{missing_interp}\n", encoding="utf-8")
        broken.chmod(0o700)

        cwd_dir = sc_eacces.folder / "cwd-with-broken-chromium"
        cwd_dir.mkdir()
        cwd_chromium = cwd_dir / "chromium"
        cwd_chromium.write_text(f"#!{missing_interp}\n", encoding="utf-8")
        cwd_chromium.chmod(0o700)
        empty_bin = sc_eacces.folder / "empty-bin"
        empty_bin.mkdir()
        empty_segment_path = f"{os.pathsep}{empty_bin}"

        cls._meta["eacces_path"] = (script, interp)
        for browser_arg, label in ((script, str(script)), (None, "chromium")):
            for required in (False, True):
                enqueue(("eacces", label, required), sc_eacces, browser=browser_arg, required=required)
            enqueue(("eacces", label, "member"), sc_eacces, browser=browser_arg, member_report=True)
        for order, path_value in (
            ("nonexec-first", f"{dir_nonexec}{os.pathsep}{dir_missing}"),
            ("broken-first", f"{dir_missing}{os.pathsep}{dir_nonexec}"),
        ):
            for required in (False, True):
                enqueue(("collision", order, required), sc_eacces, required=required, path=path_value)
            enqueue(("collision", order, "member"), sc_eacces, member_report=True, path=path_value)
        for required in (False, True):
            enqueue(("empty_path", required), sc_eacces, required=required, path=empty_segment_path, cwd=cwd_dir)
        enqueue(("empty_path", "member"), sc_eacces, member_report=True, path=empty_segment_path, cwd=cwd_dir)

        # All candidate failures kept.
        sc_allfail = scenario("all_failures")
        sc_allfail.browser("google-chrome", fixtures.EXITS_3)
        sc_allfail.browser("chromium", fixtures.NO_VERSION)
        enqueue(("all_failures", "required"), sc_allfail, required=True)
        enqueue(("all_failures", "member"), sc_allfail, member_report=True)

        # Search continues past failed candidate.
        sc_continue = scenario("search_continues")
        sc_continue.browser("google-chrome", fixtures.EXITS_3)
        sc_continue.browser("chromium", fixtures.ANSWERS)
        enqueue(("search_continues",), sc_continue)

        # Long stderr bounded.
        sc_long = scenario("long_stderr")
        long_stderr = "A" * 200 + "TAIL_MUST_BE_CUT"
        noisy = sc_long.browser(
            "noisy-chromium",
            f'process.stderr.write({json.dumps(long_stderr)}, () => process.exit(1));',
        )
        enqueue(("long_stderr",), sc_long, browser=noisy, required=True)

        try:
            with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
                futures = {key: (pool.submit(sc.run_driver, **kw), kw.get("member_report", False))
                           for key, sc, kw in jobs}
                cls._runs = {key: (fut.result(), is_member) for key, (fut, is_member) in futures.items()}
        except BaseException:
            for sc in cls._scenarios.values():
                sc.reap_all()
            cls._tempdir.cleanup()
            raise

    @classmethod
    def tearDownClass(cls):
        for sc in cls._scenarios.values():
            sc.reap_all()
        cls._tempdir.cleanup()

    def _result(self, key):
        run, member_report = self._runs[key]
        if member_report:
            self.assertEqual(run.stderr, "", "the driver ended on an uncaught error")
            return run.returncode, json.loads(run.stdout)
        return run.returncode, run.stdout + run.stderr

    def test_a_browser_that_never_answers_ends_at_the_passed_limit_with_its_command_and_limit(self):
        silent_req, silent_opt, _silent_mem = self._meta["never_answers"]
        for required, browser in ((True, silent_req), (False, silent_opt)):
            with self.subTest(required=required):
                words = f"Chromium version check ran past its limit: {browser} --version did not answer within 1500 ms.\n"
                self.assertEqual(self._result(("never_answers", required)), (1, words))
        with self.subTest(member_report=True):
            self.assertEqual(self._result(("never_answers", "member")), (1, {
                "browserErrors": ["Chromium version check ran past its limit of 1500 ms."], "failures": []}))
        self.assertFalse(list(self._scenarios["never_answers"].bin.glob("*.launched")))

    def test_each_other_end_of_the_version_check_fails_with_its_own_words_and_never_skips(self):
        for name, (browser, detail, diagnostic) in self._meta["other_ends"].items():
            for required in (True, False):
                with self.subTest(browser=name, required=required):
                    self.assertEqual(
                        self._result(("other_ends", name, required)),
                        (1, f"Chromium version check failed: {browser} --version {detail}.\n"),
                    )
            with self.subTest(browser=name, member_report=True):
                code, report = self._result(("other_ends", name, "member"))
                self.assertEqual((code, report), (1, {"browserErrors": [diagnostic], "failures": []}))
                self.assertNotIn("not-for-output", json.dumps(report))
        self.assertFalse(list(self._scenarios["other_ends"].bin.glob("*.launched")))

    def test_a_candidate_that_is_not_there_is_passed_over_for_one_that_answers(self):
        # google-chrome is the first candidate on PATH and is not there; chromium answers.
        self.assertEqual(self._result(("passover",)), (1, fixtures.STARTED + "\n"))
        self.assertTrue((self._scenarios["passover"].bin / "chromium.launched").exists())

    def test_only_no_startable_browser_at_all_is_unavailable_and_only_that_skips(self):
        # A candidate that is there but cannot be executed cannot be started either.
        tried = "(tried google-chrome, chromium, chromium-browser)"
        code, said = self._result(("unavailable", False))
        self.assertEqual((code, json.loads(said)), (0, {"unavailable": f"Chromium unavailable {tried}"}))
        self.assertEqual(self._result(("unavailable", True)), (1, f"Chromium unavailable {tried}\n"))
        self.assertEqual(
            self._result(("unavailable", "member")),
            (1, {"browserErrors": ["Chromium unavailable in required mode."], "failures": []}),
        )

    def test_a_limit_that_is_not_a_whole_number_of_milliseconds_is_refused_before_any_browser_is_asked(self):
        overflow_limit, bad_limits, member_limits = self._meta["bad_limits"]
        words = f"{fixtures.VERSION_DEADLINE_VARIABLE} must be a whole number of milliseconds.\n"
        cmd_words = f"{fixtures.COMMAND_DEADLINE_VARIABLE} must be a whole number of milliseconds.\n"
        for limit in bad_limits:
            with self.subTest(limit=limit):
                self.assertEqual(self._result(("bad_limits", "plain", limit)), (1, words))
        for limit in member_limits:
            with self.subTest(member_report=True, limit=limit):
                self.assertEqual(self._result(("bad_limits", "member", limit)), (1, {
                    "browserErrors": ["Chromium version check limit was refused."], "failures": []}))
        with self.subTest(command_limit=overflow_limit):
            self.assertEqual(self._result(("bad_limits", "cmd_plain")), (1, cmd_words))
        with self.subTest(member_report=True, command_limit=overflow_limit):
            self.assertEqual(self._result(("bad_limits", "cmd_member")), (1, {
                "browserErrors": ["Chromium command limit was refused."], "failures": []}))
        sc_bin = self._scenarios["bad_limits"].bin
        self.assertEqual(list(sc_bin.glob("*.asked")) + list(sc_bin.glob("*.launched")), [])

    def test_max_32bit_timeout_limits_are_accepted_without_overflow_warning(self):
        with self.subTest(mode="required"):
            code, said = self._result(("max32", "required"))
            self.assertEqual((code, said), (1, fixtures.STARTED + "\n"))
            self.assertNotIn("TimeoutOverflowWarning", said)
            self.assertTrue((self._scenarios["max32"].bin / "fictional-chromium.launched").exists())
        with self.subTest(mode="member-report"):
            code, report = self._result(("max32", "member"))
            self.assertEqual((code, report), (1, {"browserErrors": [fixtures.STARTED], "failures": []}))

    def test_present_executable_failing_with_eacces_or_empty_path_segment_never_skips(self):
        script, interp = self._meta["eacces_path"]
        self.assertTrue(script.is_file() and os.access(script, os.X_OK))
        self.assertFalse(os.access(interp, os.X_OK))
        for label in (str(script), "chromium"):
            expected = f"Chromium version check failed: {label} --version could not run (EACCES).\n"
            for required in (False, True):
                with self.subTest(case="eacces-interpreter", via=label, required=required):
                    self.assertEqual(self._result(("eacces", label, required)), (1, expected))
            with self.subTest(case="eacces-interpreter", via=label, member_report=True):
                self.assertEqual(
                    self._result(("eacces", label, "member")),
                    (1, {"browserErrors": ["Chromium version check could not run (EACCES)."], "failures": []}),
                )

        for order in ("nonexec-first", "broken-first"):
            for required in (False, True):
                with self.subTest(case="path-collision", order=order, required=required):
                    code, said = self._result(("collision", order, required))
                    self.assertEqual(code, 1, f"broken PATH candidate skipped: {said!r}")
                    self.assertFalse(said.startswith("Chromium unavailable"), said)
                    self.assertIn("chromium --version could not run (", said)
            with self.subTest(case="path-collision", order=order, member_report=True):
                code, report = self._result(("collision", order, "member"))
                self.assertEqual(code, 1)
                self.assertEqual(report["failures"], [])
                self.assertEqual(len(report["browserErrors"]), 1)
                self.assertRegex(
                    report["browserErrors"][0],
                    r"^Chromium version check could not run \((?:EACCES|ENOENT)\)\.$",
                )

        expected_enoent = "Chromium version check failed: chromium --version could not run (ENOENT).\n"
        for required in (False, True):
            with self.subTest(case="empty-path-segment", required=required):
                self.assertEqual(self._result(("empty_path", required)), (1, expected_enoent))
        with self.subTest(case="empty-path-segment", member_report=True):
            self.assertEqual(
                self._result(("empty_path", "member")),
                (1, {"browserErrors": ["Chromium version check could not run (ENOENT)."], "failures": []}),
            )

    def test_all_candidate_failures_are_kept_in_driver_output_and_member_report(self):
        code, said = self._result(("all_failures", "required"))
        self.assertEqual(code, 1)
        self.assertIn("google-chrome --version exited with status 3", said)
        self.assertIn("chromium --version answered without a version", said)
        self.assertEqual(self._result(("all_failures", "member")), (1, {
            "browserErrors": [
                "Chromium version check exited with status 3: browser library unavailable.",
                "Chromium version check answered without a version.",
            ],
            "failures": [],
        }))

    def test_search_continues_past_a_failed_candidate_to_one_that_answers(self):
        self.assertEqual(self._result(("search_continues",)), (1, fixtures.STARTED + "\n"))
        sc_bin = self._scenarios["search_continues"].bin
        self.assertTrue((sc_bin / "chromium.launched").exists())
        self.assertFalse((sc_bin / "google-chrome.launched").exists())

    def test_long_version_stderr_is_cut_to_bounded_length(self):
        code, said = self._result(("long_stderr",))
        self.assertEqual(code, 1)
        self.assertIn("A" * 200 + "...", said)
        self.assertNotIn("TAIL_MUST_BE_CUT", said)

    def test_a_version_string_is_not_taken_when_the_check_exits_nonzero_or_times_out(self):
        with self.subTest(case="nonzero-exit"):
            code, said = self._result(("nonzero_or_timeout", "nonzero"))
            self.assertEqual(code, 1)
            self.assertIn("exited with status 1", said)
        with self.subTest(case="timeout-after-printing-version"):
            code, said = self._result(("nonzero_or_timeout", "timeout"))
            self.assertEqual(code, 1)
            self.assertIn("did not answer within 1000 ms", said)
        self.assertFalse(list(self._scenarios["nonzero_or_timeout"].bin.glob("*.launched")))


if __name__ == "__main__":
    unittest.main()
