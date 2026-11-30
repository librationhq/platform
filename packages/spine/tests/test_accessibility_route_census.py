"""A served HTML route must be audited whichever public routing API registered it."""
import unittest
from unittest.mock import patch

from fastapi import APIRouter, FastAPI
from fastapi.responses import HTMLResponse
from fastapi.testclient import TestClient

from packages.spine.tests import test_accessibility_pages as pages


class MemberRouteCensus(unittest.TestCase):
    def assert_unaudited_page_is_reported(self, *, included):
        path = "/fictional-member/directions"
        app = FastAPI(openapi_url=None)
        app.router.routes.extend(pages.api.app.routes)
        registrar = APIRouter() if included else app

        @registrar.get(path, response_class=HTMLResponse)
        def directions():
            return ("<!doctype html><html lang=en><title>Fictional directions</title>"
                    "<main><h1>North ramp</h1><form><textarea name=details></textarea>"
                    "<button>Request directions</button></form></main></html>")

        if included:
            app.include_router(registrar)

        with TestClient(app, base_url="http://example.edu") as client:
            response = client.get(path)
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.headers["content-type"].split(";")[0], "text/html")
            self.assertIn("<textarea name=details></textarea>", response.text)

        case = pages.ServerAccessibilityPages("test_member_routes_serve_the_html_used_in_the_accessibility_audit")
        with patch.object(pages.api, "app", app):
            result = case.run()
        self.assertEqual(result.errors, [])
        self.assertEqual(len(result.failures), 1, f"Accessibility census passed without reviewing {path}")
        self.assertIn(path, result.failures[0][1])

    def test_direct_member_page_requires_an_audit_fixture(self):
        self.assert_unaudited_page_is_reported(included=False)

    def test_included_member_page_requires_an_audit_fixture(self):
        self.assert_unaudited_page_is_reported(included=True)
