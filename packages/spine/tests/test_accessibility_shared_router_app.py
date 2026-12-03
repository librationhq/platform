"""A shared member router can serve different forms in two FastAPI applications."""
import json
import os
import pathlib
import subprocess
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


class SharedRouterWithASlowBrowser(unittest.TestCase):
    def test_the_shared_router_audit_passes_its_cold_runner_limit_to_the_version_check(self):
        """A browser that answers `--version` after 5.5 s is audited, required or not: neither failed nor skipped."""
        with tempfile.TemporaryDirectory(prefix="libration-slow-browser-") as folder:
            browser = pathlib.Path(folder) / "fictional-chromium"
            browser.write_text(pages.SLOW_FICTIONAL_AUDIT_BROWSER, encoding="utf-8")
            browser.chmod(0o700)
            for required in ("1", "0"):
                env = {"LIBRATION_BROWSER_SHELL": str(browser), "LIBRATION_REQUIRE_BROWSER": required}
                with (self.subTest(required=required),
                      patch.dict(os.environ, env),
                      patch.object(subprocess, "run", wraps=subprocess.run) as run_driver):
                    if required == "0":
                        os.environ.pop("CI", None)  # put back with the rest when the patch ends
                    os.environ.pop(pages.VERSION_DEADLINE_VARIABLE, None)
                    os.environ.pop(pages.COMMAND_DEADLINE_VARIABLE, None)
                    result = SharedMemberRouter(
                        "test_enrollment_keeps_the_app_when_two_apps_share_the_same_router").run()
                    self.assertEqual(result.skipped, [])
                    self.assertEqual([(str(test), trace.splitlines()[-1]) for test, trace in result.errors + result.failures],
                                     [])
                    self.assertEqual(run_driver.call_count, 1)
                    passed_env = run_driver.call_args.kwargs["env"]
                    self.assertEqual(
                        passed_env.get(pages.VERSION_DEADLINE_VARIABLE),
                        str(pages.COLD_RUNNER_VERSION_DEADLINE_MS),
                    )
                    self.assertEqual(
                        passed_env.get(pages.COMMAND_DEADLINE_VARIABLE),
                        str(pages.COLD_RUNNER_COMMAND_DEADLINE_MS),
                    )


if __name__ == "__main__":
    unittest.main()
