"""Standing regression witness from #1176 round three (Finding 2, cured): host-path collisions fail closed.

A `starlette.routing.Host` registered ahead of the campus's own routes can serve
a different HTML document at an enrolled path (`/stop-email/{token}`). Because
the Split #3 route census refuses every `Host` route fail-closed, the census
test runs unmarked as an ordinary passing test and verifies the failure names
the refused host (`member.example.edu`).
"""
import unittest
from unittest.mock import patch

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.testclient import TestClient

from packages.spine.tests import test_accessibility_route_census as census

CENSUS = "test_live_app_route_census_passes_in_current_checkout_state"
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
    app.router.routes.extend(census.campus_routes())
    return app


class CensusOfHostPaths(unittest.TestCase):
    def test_the_host_serves_its_own_page_at_a_path_the_campus_serves_too(self):
        app = app_with_a_host_first()
        enrolled = {path for _method, path in census.html_route_inventory(census.api.app)[0]}
        self.assertIn(PATH, enrolled, "the campus no longer serves a page at this path: choose another")
        with TestClient(app, base_url=f"http://{HOST}") as client:
            reply = client.get(LINK)
        self.assertEqual(reply.status_code, 200)
        self.assertTrue(census.is_html(reply.headers["content-type"]))
        self.assertIn(UNLABELED, reply.text)

    def test_a_host_routed_page_at_an_enrolled_path_needs_its_own_fixture(self):
        """Cured (Finding 2): the fail-closed census refuses the colliding host by name."""
        case = census.LiveCheckoutRouteCensus(CENSUS)
        with patch.object(census.api, "app", app_with_a_host_first()):
            result = case.run()
        self.assertEqual(result.errors, [])
        self.assertEqual(
            len(result.failures), 1,
            f"The census passed without reviewing {HOST}'s own page at {PATH}",
        )
        self.assertIn(HOST, result.failures[0][1])


if __name__ == "__main__":
    unittest.main()
