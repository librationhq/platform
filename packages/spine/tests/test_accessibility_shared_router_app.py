"""A shared member router can serve different forms in two FastAPI applications."""
import concurrent.futures
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from fastapi import APIRouter, FastAPI, Request
from fastapi.responses import HTMLResponse

from packages.spine.tests import test_accessibility_pages as pages


class SharedMemberRouter(unittest.TestCase):
    def test_enrollment_keeps_the_app_when_two_apps_share_the_same_router(self):
        path = "/member/directions"
        router = APIRouter()

        @router.get(path, response_class=HTMLResponse)
        def directions(request: Request):
            label = '<label for="note">Directions note</label>' if request.app.state.has_label else ""
            return ("<!doctype html><html lang=en><title>Directions</title>"
                    f"<main><h1>Directions</h1><form>{label}<textarea id=note></textarea></form></main></html>")

        reviewed, other = FastAPI(), FastAPI()
        for app, has_label in ((reviewed, False), (other, True)):
            app.state.has_label = has_label
            app.include_router(router)

        with (pages.MemberRouteClient(reviewed, base_url="http://example.edu") as local_client,
              pages.MemberRouteClient(other, base_url="http://example.edu") as other_client):
            local_form = local_client.get(path)
            other_form = other_client.get(path)
        self.assertNotIn("<label", local_form.text)
        self.assertIn("<label", other_form.text)

        run = subprocess.run(
            ["node", "src/a11y.chromium.mjs", "--server"], cwd=pages.WEB,
            input=json.dumps({"reviewed": local_form.text, "other": other_form.text}),
            env={**os.environ, **pages.COLD_RUNNER_BROWSER_DEADLINES}, text=True, capture_output=True, timeout=120,
        )
        self.assertEqual(run.returncode, 0, run.stderr or run.stdout)
        observed = json.loads(run.stdout)
        if "unavailable" in observed:
            self.skipTest(observed["unavailable"])
        issues = observed["failures"]
        self.assertEqual(len(issues), 2, issues)
        for width in (320, 1280):
            self.assertTrue(any(issue.startswith(f"reviewed at {width} violation: label:") for issue in issues),
                            issues)

        for source in ("reviewed", "other"):
            with self.subTest(source=source):
                class FormAudit(pages.ServerAccessibilityPages):
                    def collect(self):
                        response = self.client.get(path) if source == "reviewed" else other_form
                        self.capture("directions", response, 200, "<textarea")
                        self.verify_served_by_reviewed_app()

                case = FormAudit("test_member_routes_serve_the_html_used_in_the_accessibility_audit")
                with patch.object(pages.api, "app", reviewed):
                    result = case.run()
                self.assertEqual(result.errors, [])
                self.assertEqual(result.wasSuccessful(), source == "reviewed",
                                 "The enrolled form must come from the application being reviewed.")


def _run_shared_router_slow_browser_case(browser_path: str, required: str, out_path: str) -> None:
    env = {"LIBRATION_BROWSER_SHELL": browser_path, "LIBRATION_REQUIRE_BROWSER": required}
    with (patch.dict(os.environ, env),
          patch.object(subprocess, "run", wraps=subprocess.run) as run_driver):
        if required == "0":
            os.environ.pop("CI", None)
        os.environ.pop(pages.VERSION_DEADLINE_VARIABLE, None)
        os.environ.pop(pages.COMMAND_DEADLINE_VARIABLE, None)
        result = SharedMemberRouter(
            "test_enrollment_keeps_the_app_when_two_apps_share_the_same_router").run()
        passed_env = run_driver.call_args.kwargs["env"] if run_driver.call_args else {}
        summary = {
            "skipped": [(str(test), reason) for test, reason in result.skipped],
            "issues": [(str(test), trace.splitlines()[-1]) for test, trace in result.errors + result.failures],
            "call_count": run_driver.call_count,
            "version_deadline": passed_env.get(pages.VERSION_DEADLINE_VARIABLE),
            "command_deadline": passed_env.get(pages.COMMAND_DEADLINE_VARIABLE),
        }
    pathlib.Path(out_path).write_text(json.dumps(summary), encoding="utf-8")


class SharedRouterWithASlowBrowser(unittest.TestCase):
    def test_the_shared_router_audit_passes_its_cold_runner_limit_to_the_version_check(self):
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
                        "from packages.spine.tests.test_accessibility_shared_router_app "
                        "import _run_shared_router_slow_browser_case; "
                        "_run_shared_router_slow_browser_case(sys.argv[1], sys.argv[2], sys.argv[3])",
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
                    self.assertEqual(summary["issues"], [])
                    self.assertEqual(summary["call_count"], 1)
                    self.assertEqual(summary["version_deadline"], str(pages.COLD_RUNNER_VERSION_DEADLINE_MS))
                    self.assertEqual(summary["command_deadline"], str(pages.COLD_RUNNER_COMMAND_DEADLINE_MS))


if __name__ == "__main__":
    unittest.main()
