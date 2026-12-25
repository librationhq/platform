"""Slow-browser (>5s version check) end-to-end member-audit deadline test."""
import concurrent.futures
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.testclient import TestClient

from packages.spine.tests import test_accessibility_pages as pages


def _run_slow_member_audit_case(browser_path: str, required: str, out_path: str) -> None:
    routes = FastAPI()

    @routes.get("/fictional/directions", response_class=HTMLResponse)
    def directions():
        return ("<!doctype html><html lang=en><title>Fictional directions</title>"
                "<main><h1>Fictional directions</h1><a href=/fictional>Back</a></main></html>")

    class OnePage(pages.ServerAccessibilityPages):
        def collect(self):
            with TestClient(routes) as client:
                self.capture("fictional directions", client.get("/fictional/directions"), 200, "<h1>")

    env = {"LIBRATION_BROWSER_SHELL": browser_path, "LIBRATION_REQUIRE_BROWSER": required}
    with (patch.dict(os.environ, env),
          patch.object(subprocess, "Popen", wraps=subprocess.Popen) as run_driver):
        if required == "0":
            os.environ.pop("CI", None)
        os.environ.pop(pages.VERSION_DEADLINE_VARIABLE, None)
        os.environ.pop(pages.COMMAND_DEADLINE_VARIABLE, None)
        result = OnePage("test_member_route_accessibility_in_chromium").run()
        passed_env = run_driver.call_args.kwargs["env"] if run_driver.call_args else {}
        summary = {
            "skipped": [(str(test), reason) for test, reason in result.skipped],
            "errors": [(str(test), trace.splitlines()[-1]) for test, trace in result.errors],
            "failures": [(str(test), trace.splitlines()[-1]) for test, trace in result.failures],
            "call_count": run_driver.call_count,
            "version_deadline": passed_env.get(pages.VERSION_DEADLINE_VARIABLE),
            "command_deadline": passed_env.get(pages.COMMAND_DEADLINE_VARIABLE),
        }
    pathlib.Path(out_path).write_text(json.dumps(summary), encoding="utf-8")


class SlowBrowserReachesTheMemberAudit(unittest.TestCase):
    def test_the_member_audit_passes_its_cold_runner_limit_to_the_version_check(self):
        """The browser is audited, required or not, and the version check gets the cold-runner limit.

        That a browser needing 5.5 s passes under that limit is shown in test_accessibility_version_check_slow."""
        repo_root = str(pages.WEB.parent)
        with tempfile.TemporaryDirectory(prefix="libration-slow-browser-") as folder:
            browser = pathlib.Path(folder) / "fictional-chromium"
            browser.write_text(pages.FICTIONAL_AUDIT_BROWSER, encoding="utf-8")
            browser.chmod(0o700)

            def launch(required):
                out_file = pathlib.Path(folder) / f"summary-{required}.json"
                proc = subprocess.run(
                    [
                        sys.executable, "-B", "-c",
                        "import sys; "
                        "from packages.spine.tests.test_accessibility_slow_browser import _run_slow_member_audit_case; "
                        "_run_slow_member_audit_case(sys.argv[1], sys.argv[2], sys.argv[3])",
                        str(browser), required, str(out_file),
                    ],
                    cwd=repo_root, capture_output=True, text=True, timeout=60,
                )
                return required, proc, out_file

            with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
                outcomes = list(pool.map(launch, ("1", "0")))

            for required, proc, out_file in outcomes:
                with self.subTest(required=required):
                    self.assertEqual(proc.returncode, 0, proc.stderr or proc.stdout)
                    summary = json.loads(out_file.read_text(encoding="utf-8"))
                    self.assertEqual(summary["skipped"], [])
                    self.assertEqual(summary["errors"], [])
                    self.assertEqual(summary["failures"], [])
                    self.assertEqual(summary["call_count"], 1)
                    self.assertEqual(summary["version_deadline"], str(pages.COLD_RUNNER_VERSION_DEADLINE_MS))
                    self.assertEqual(summary["command_deadline"], str(pages.COLD_RUNNER_COMMAND_DEADLINE_MS))


if __name__ == "__main__":
    unittest.main()
