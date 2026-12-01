"""Attack on #1176, round three: the census knows a host-routed page by its path alone.

`_collect_html_routes` (test_accessibility_pages.py) now walks Starlette's `Host` as well as `Mount`, so a
host-routed page at a new path needs a fixture. Its key is still (method, path), with no host. Starlette takes
the first route that matches, so a `Host` registered before the campus's own routes serves its own page at a
path the census has already enrolled. That page is a different document, and the census credits the campus's
page for it: the host's page reaches no fixture and no browser.

No served page is registered that way today, so the census test is marked as an expected failure. The state it
needs is proved by an ordinary test beside it, so the mark covers the census and nothing else.
"""
import unittest
from unittest.mock import patch

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.testclient import TestClient

from packages.spine.tests import test_accessibility_pages as pages

HOST = "member.example.edu"
PATH = "/stop-email/{token}"
LINK = "/stop-email/fictional-link"
UNLABELED = "<textarea name=details></textarea>"


def app_with_a_host_first():
    """The campus's own routes, behind a host that serves another page at one of their paths."""
    member = FastAPI(openapi_url=None)

    @member.get(PATH, response_class=HTMLResponse)
    def directions(token: str):
        return ("<!doctype html><html lang=en><title>Fictional directions</title>"
                f"<main><h1>North ramp</h1><form>{UNLABELED}"
                "<button>Request directions</button></form></main></html>")

    app = FastAPI(openapi_url=None)
    app.host(HOST, member)
    app.router.routes.extend(pages.api.app.routes)
    return app


class CensusOfHostPaths(unittest.TestCase):
    def test_the_host_serves_its_own_page_at_a_path_the_campus_serves_too(self):
        app = app_with_a_host_first()
        enrolled = {path for _method, path in pages.html_route_inventory(pages.api.app)[0]}
        self.assertIn(PATH, enrolled, "the campus no longer serves a page at this path: choose another")
        with TestClient(app, base_url=f"http://{HOST}") as client:
            reply = client.get(LINK)
        self.assertEqual(reply.status_code, 200)
        self.assertTrue(pages.is_html(reply.headers["content-type"]))
        self.assertIn(UNLABELED, reply.text)

    @unittest.expectedFailure
    def test_a_host_routed_page_at_an_enrolled_path_needs_its_own_fixture(self):
        """EXPECTED_FAILURE: #454, the member census tells a host's page from the campus's page at the same path, so a host-routed page that shares an enrolled path needs its own fixture
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_accessibility_pages.py
        EXPECTED_FAILURE_PATH: packages/spine/api/app.py
        """
        case = pages.ServerAccessibilityPages("test_member_routes_serve_the_html_used_in_the_accessibility_audit")
        with patch.object(pages.api, "app", app_with_a_host_first()):
            result = case.run()
        self.assertFalse(result.wasSuccessful(), f"The census passed without reviewing {HOST}'s own page at {PATH}")


if __name__ == "__main__":
    unittest.main()
