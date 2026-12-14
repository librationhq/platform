"""The native member audit identifies a form that loses its only operable control."""
import unittest

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.testclient import TestClient

from packages.spine.tests import test_accessibility_pages as audit


class MissingControl(unittest.TestCase):
    def test_the_public_report_identifies_the_affected_form_width_and_check(self):
        def run_form(stylesheet):
            routes = FastAPI()

            @routes.get("/confirm", response_class=HTMLResponse)
            def confirmation():
                return (
                    '<!doctype html><html lang="en"><meta charset="utf-8">'
                    f'<style>{stylesheet}</style><title>Email preferences</title>'
                    '<main><h1>Stop routine email</h1><p>Confirm your choice.</p>'
                    '<form><button type="submit">Confirm opt-out</button></form></main></html>'
                )

            class OptOutAudit(audit.ServerAccessibilityPages):
                def collect(self):
                    with TestClient(routes) as client:
                        self.capture("email opt-out confirmation", client.get("/confirm"), 200, "<form>")

            result = OptOutAudit("test_member_route_accessibility_in_chromium").run()
            if result.skipped:
                self.skipTest(result.skipped[0][1])
            return result

        def format_nested(entries):
            return "\n".join(
                f"{test} (params={getattr(test, 'params', {})!r})\n{trace}"
                for test, trace in entries
            )

        visible = run_form("")
        self.assertTrue(visible.wasSuccessful(), format_nested(visible.failures + visible.errors))

        narrow = run_form("@media (max-width: 600px) { button { display: none } }")
        self.assertEqual(narrow.errors, [], format_nested(narrow.errors))
        self.assertFalse(narrow.wasSuccessful())
        # Read the public subtest fields, the part the fast reporter preserves.
        # No raw browser stderr, page text or DOM selector is needed.
        details = [str(getattr(test, "params", {})).lower() for test, _ in narrow.failures]
        self.assertTrue(
            any("email opt-out confirmation" in item and "320" in item
                and any(word in item for word in ("focus", "target", "control", "keyboard"))
                for item in details),
            "The public audit lost the form, width or missing-control finding: "
            f"{details}\n{format_nested(narrow.failures)}",
        )
