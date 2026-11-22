"""A declared alternate must reach the native audit with its own response bytes."""
import unittest
from unittest.mock import patch

from fastapi import APIRouter, FastAPI
from fastapi.responses import HTMLResponse
from fastapi.testclient import TestClient

from packages.spine.tests import test_accessibility_pages as pages


class NativeEnrollment(unittest.TestCase):
    def test_a_matching_url_from_another_app_cannot_enroll_its_body(self):
        app, other = FastAPI(), FastAPI()
        path = "/fictional-member/directions"

        @app.get(path, response_class=HTMLResponse)
        def directions():
            return "<title>Member directions</title>"

        @other.get(path, response_class=HTMLResponse)
        def other_directions():
            return "<title>Other directions</title>"

        with TestClient(other) as other_client, patch.object(pages.api, "app", app):
            for local in (False, True):
                with self.subTest(local=local):
                    class OneDocument(pages.ServerAccessibilityPages):
                        def collect(self):
                            client = self.client if local else other_client
                            self.capture("directions", client.get(path), 200, "directions</title>")
                            self.require_enrollment(set())

                    result = OneDocument("test_member_routes_serve_the_html_used_in_the_accessibility_audit").run()
                    self.assertEqual(result.errors, [])
                    self.assertEqual(result.wasSuccessful(), local, result.failures)
                    if not local:
                        self.assertIn("directions", result.failures[0][1])

    def test_the_newly_enrolled_alternative_reaches_chromium_at_both_widths(self):
        app = FastAPI()
        router = APIRouter()

        @router.get("/directions/{room:int}", response_class=HTMLResponse,
                    responses={406: {"content": {"text/html": {}}}})
        def directions(room: int, help_page: bool = False):
            form = '<form><textarea name="note"></textarea></form>' if help_page else ""
            return HTMLResponse(
                f"<!doctype html><html lang=en><title>Directions</title><main><h1>Directions</h1>{form}</main></html>",
                status_code=406 if help_page else 200)

        app.include_router(router, prefix="/fictional-member")

        class TwoDocuments(pages.ServerAccessibilityPages):
            def collect(self):
                url = "/fictional-member/directions/7"
                self.capture("directions", self.client.get(url), 200, "<h1>Directions</h1>")
                self.capture("directions help", self.client.get(url, params={"help_page": True}), 406, "textarea")
                self.require_enrollment(set())

        case = TwoDocuments("test_member_route_accessibility_in_chromium")
        with patch.object(pages.api, "app", app):
            result = case.run()
        if result.skipped:
            self.skipTest(result.skipped[0][1])
        self.assertEqual(result.errors, [])
        problems = [subtest.params.get("member_accessibility", "") for subtest, _ in result.failures]
        self.assertEqual(len(problems), 2, problems)
        for width in (1280, 320):
            self.assertTrue(any(issue.startswith(f"directions help at {width} violation: label:") for issue in problems),
                            problems)
