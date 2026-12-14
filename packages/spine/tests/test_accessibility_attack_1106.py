"""Standing route-census regression witnesses from attack #564 on PR #1106.

Split #3 (route census alone) carries `CensusOfEveryRegistrar` from the #1106
attack witness: the fail-closed route census refuses HTML pages registered via
Starlette's `add_route` or served by a mounted application, reporting a clean
unittest failure (0 errors, 1 failure) that names `/fictional-member`.

`EnrolledBodyWithABrowser` (from the full #1106 witness) exercises the Node /
Chromium served-page audit harness (`test_accessibility_enrolled_body.py`,
`web/src/a11y.chromium.mjs`) and is deferred to Split #2 (served-page audit).
"""
import unittest
from unittest.mock import patch

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.testclient import TestClient

from packages.spine.tests import test_accessibility_route_census as census

CENSUS = "test_live_app_route_census_passes_in_current_checkout_state"
UNLABELED_FORM = ("<!doctype html><html lang=en><title>Fictional directions</title>"
                  "<main><h1>North ramp</h1><form><textarea name=details></textarea>"
                  "<button>Request directions</button></form></main></html>")
PATH = "/fictional-member/directions"


class CensusOfEveryRegistrar(unittest.TestCase):
    def census_reports(self, app):
        with TestClient(app, base_url="http://example.edu") as client:
            reply = client.get(PATH)
            self.assertEqual(reply.status_code, 200)
            self.assertTrue(census.is_html(reply.headers["content-type"]))
            self.assertIn("<textarea name=details></textarea>", reply.text)
        case = census.LiveCheckoutRouteCensus(CENSUS)
        with patch.object(census.api, "app", app):
            result = case.run()
        self.assertEqual(result.errors, [])
        self.assertEqual(len(result.failures), 1, f"The census passed without reviewing {PATH}")
        self.assertIn("/fictional-member", result.failures[0][1])

    def test_a_member_page_registered_by_add_route_needs_an_audit_fixture(self):
        """Standing witness (#564 OPEN, cured): the fail-closed census refuses an HTML page
        registered through Starlette's add_route.
        """
        async def directions(_request):
            return HTMLResponse(UNLABELED_FORM)

        app = FastAPI(openapi_url=None)
        app.router.routes.extend(census.campus_routes())
        app.add_route(PATH, directions, methods=["GET"])
        self.census_reports(app)

    def test_a_member_page_served_by_a_mounted_application_needs_an_audit_fixture(self):
        """Standing witness (#564 OPEN, cured): the fail-closed census refuses an HTML page
        served by a mounted application.
        """
        member = FastAPI(openapi_url=None)

        @member.get("/directions", response_class=HTMLResponse)
        def directions():
            return UNLABELED_FORM

        app = FastAPI(openapi_url=None)
        app.router.routes.extend(census.campus_routes())
        app.mount("/fictional-member", member)
        self.census_reports(app)


if __name__ == "__main__":
    unittest.main()
