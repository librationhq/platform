"""Attack on #1176, round two of #1106: the census walks routes and mounts, and not host routing.

`html_route_inventory` (test_accessibility_pages.py, `_collect_html_routes`) now walks FastAPI's APIRoute,
Starlette's Route and Mount, recursively. A member HTML page served under Starlette's host routing
(`app.host(...)`, a `starlette.routing.Host`) is none of the three, so it reaches no fixture and the census
still passes. No served page is registered that way today, so the test is marked as an expected failure.
"""
import unittest
from unittest.mock import patch

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.testclient import TestClient

from packages.spine.tests import test_accessibility_pages as pages

UNLABELED_FORM = ("<!doctype html><html lang=en><title>Fictional directions</title>"
                  "<main><h1>North ramp</h1><form><textarea name=details></textarea>"
                  "<button>Request directions</button></form></main></html>")
PATH = "/fictional-member/directions"


class CensusOfHostRouting(unittest.TestCase):
    @unittest.expectedFailure
    def test_a_member_page_served_under_host_routing_needs_an_audit_fixture(self):
        """EXPECTED_FAILURE: The member census enrolls an HTML page that Starlette's host routing serves.
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_accessibility_pages.py
        EXPECTED_FAILURE_PATH: packages/spine/api/app.py
        """
        member = FastAPI(openapi_url=None)

        @member.get(PATH, response_class=HTMLResponse)
        def directions():
            return UNLABELED_FORM

        app = FastAPI(openapi_url=None)
        app.router.routes.extend(pages.api.app.routes)
        app.host("member.example.edu", member)
        with TestClient(app, base_url="http://member.example.edu") as client:
            reply = client.get(PATH)
            self.assertEqual(reply.status_code, 200)
            self.assertTrue(pages.is_html(reply.headers["content-type"]))
            self.assertIn("<textarea name=details></textarea>", reply.text)
        case = pages.ServerAccessibilityPages("test_member_routes_serve_the_html_used_in_the_accessibility_audit")
        with patch.object(pages.api, "app", app):
            result = case.run()
        self.assertEqual(result.errors, [])
        self.assertEqual(len(result.failures), 1, f"The census passed without reviewing {PATH} under host routing")


if __name__ == "__main__":
    unittest.main()
