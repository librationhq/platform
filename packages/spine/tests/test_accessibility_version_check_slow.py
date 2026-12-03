"""Real >5s slow-browser version-check deadline tests."""
import concurrent.futures
import json
import pathlib
import shutil
import subprocess
import tempfile
import unittest

from packages.spine.tests import accessibility_browser_fixtures as fixtures


class SlowBrowserVersionCheck(unittest.TestCase):
    """A browser slower than five seconds passes both within a passed limit and with no limit."""

    @classmethod
    def setUpClass(cls):
        cls._tempdir = tempfile.TemporaryDirectory(prefix="libration-slow-version-check-")
        cls.folder = pathlib.Path(cls._tempdir.name)
        cls.bin = cls.folder / "bin"
        cls.bin.mkdir()
        node = shutil.which("node")
        if node is None:
            cls._tempdir.cleanup()
            raise AssertionError("Node is required to run the accessibility audit")
        (cls.bin / "node").symlink_to(node)

        def make_browser(name):
            path = cls.bin / name
            path.write_text(
                "#!/usr/bin/env node\n"
                f'if (process.argv.includes("--version")) {{\n{fixtures.SLOW}\n}} else {{\n{fixtures.LAUNCHED}\n}}\n',
                encoding="utf-8",
            )
            path.chmod(0o700)
            return path

        cls._cases = {
            "required": (make_browser("fictional-chromium-required"), True, fixtures.COLD_RUNNER_VERSION_DEADLINE_MS),
            "optional": (make_browser("fictional-chromium-optional"), False, fixtures.COLD_RUNNER_VERSION_DEADLINE_MS),
            "default_limit": (make_browser("fictional-chromium-default"), True, None),
        }

        def run_case(item):
            key, (browser, required, limit) = item
            env = {
                "PATH": str(cls.bin),
                "TMPDIR": str(cls.folder),
                "LIBRATION_BROWSER_SHELL": str(browser),
            }
            if required:
                env["LIBRATION_REQUIRE_BROWSER"] = "1"
            if limit is not None:
                env[fixtures.VERSION_DEADLINE_VARIABLE] = str(limit)
            run = subprocess.run(
                [str(cls.bin / "node"), str(fixtures.WEB / "src/a11y.chromium.mjs"), "--server"],
                cwd=fixtures.WEB,
                input=json.dumps({"fixture": "<!doctype html><title>Fictional page</title>"}),
                env=env,
                encoding="utf-8",
                capture_output=True,
                timeout=60,
            )
            return key, (run.returncode, run.stdout + run.stderr), (cls.bin / f"{browser.name}.launched").exists()

        try:
            with concurrent.futures.ThreadPoolExecutor(max_workers=len(cls._cases)) as pool:
                cls._outcomes = {key: (observed, launched) for key, observed, launched in pool.map(run_case, cls._cases.items())}
        except BaseException:
            cls._tempdir.cleanup()
            raise

    @classmethod
    def tearDownClass(cls):
        cls._tempdir.cleanup()

    def test_a_browser_slower_than_five_seconds_passes_within_the_passed_limit(self):
        for required, key in ((True, "required"), (False, "optional")):
            with self.subTest(required=required):
                observed, launched = self._outcomes[key]
                self.assertEqual(observed, (1, fixtures.STARTED + "\n"))
                self.assertTrue(launched)

    def test_a_browser_slower_than_five_seconds_passes_when_no_limit_is_passed(self):
        observed, launched = self._outcomes["default_limit"]
        self.assertEqual(observed, (1, fixtures.STARTED + "\n"))
        self.assertTrue(launched)


if __name__ == "__main__":
    unittest.main()
