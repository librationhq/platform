"""Standing regression witness from #1176 round two: host-routed pages fail closed in the route census.

Adapted for Split #3 (route census alone): the fail-closed census refuses every
`starlette.routing.Host` as a clean unittest failure naming the refused host,
and leaves out any console-build catch-all when copying campus routes.
"""
import unittest
from unittest.mock import patch

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.testclient import TestClient

from packages.spine.tests import test_accessibility_route_census as census

CENSUS = "test_live_app_route_census_passes_in_current_checkout_state"
HOST = "member.example.edu"
UNLABELED_FORM = ("<!doctype html><html lang=en><title>Fictional directions</title>"
                  "<main><h1>North ramp</h1><form><textarea name=details></textarea>"
                  "<button>Request directions</button></form></main></html>")
PATH = "/fictional-member/directions"


class CensusOfHostRouting(unittest.TestCase):
    def test_a_member_page_served_under_host_routing_needs_an_audit_fixture(self):
        """The fail-closed census refuses an HTML page served under Starlette host routing."""
        member = FastAPI(openapi_url=None)

        @member.get(PATH, response_class=HTMLResponse)
        def directions():
            return UNLABELED_FORM

        app = FastAPI(openapi_url=None)
        app.router.routes.extend(census.campus_routes())
        app.host(HOST, member)
        with TestClient(app, base_url=f"http://{HOST}") as client:
            reply = client.get(PATH)
            self.assertEqual(reply.status_code, 200)
            self.assertTrue(census.is_html(reply.headers["content-type"]))
            self.assertIn("<textarea name=details></textarea>", reply.text)
        case = census.LiveCheckoutRouteCensus(CENSUS)
        with patch.object(census.api, "app", app):
            result = case.run()
        self.assertEqual(result.errors, [])
        self.assertEqual(len(result.failures), 1, f"The census passed without reviewing {PATH} under host routing")
        self.assertIn(HOST, result.failures[0][1])


if __name__ == "__main__":
    unittest.main()
