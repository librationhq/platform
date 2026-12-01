"""Attack on #1176 after round three: a built console, and two kinds of mount, against the member census.

1. BLOCKING. The change's own tests fail wherever the console has been built. `REHEARSAL.md` tells a person to
   start the fictional campus with `python -m tools.fictional_journey`. That command builds `web/dist` in the
   checkout and leaves it there. `packages/spine/api/app.py` then mounts the build when it is imported, and
   main's own tests are written for both states (`test_health_seam.py`, `test_journey_1_member_reports.py`).
   Here the census reports the build's `/assets` mount as a page that needs a fixture. The build's catch-all
   route also answers first for the pages that other tests add after the campus's own routes. These tests are
   among the ones `road/check-fast` runs.
   The state is made by construction, as `test_health_seam.py` makes it: a fictional build is mounted last on
   the real application, and the application's routes are put back afterwards.

2. OPEN. The census skips an application it has already seen, wherever it is mounted next. It also cannot read
   the routes of a wrapped application, and it records such a mount only by its own path. Where the first path
   is already enrolled, an unreviewed page is served and the census passes. No served page is mounted either
   way today, so the two census tests are marked as expected failures. An ordinary test beside them proves
   that each page is served.
"""
import pathlib
import tempfile
import unittest
from unittest.mock import patch

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.testclient import TestClient

from packages.spine.tests import test_accessibility_attack_1106 as attack_1106
from packages.spine.tests import test_accessibility_attack_1176 as attack_1176
from packages.spine.tests import test_accessibility_declared_html as declared_html
from packages.spine.tests import test_accessibility_pages as pages
from packages.spine.tests import test_accessibility_retained_page as retained_page
from packages.spine.tests import test_accessibility_route_census as route_census

CENSUS = "test_member_routes_serve_the_html_used_in_the_accessibility_audit"
SHELL = ('<!doctype html><html lang="en"><head><title>Fictional build</title></head>'
         '<body><div id="root"></div></body></html>')
#: The change's other tests that build on the campus's own routes. None needs a browser or a database.
OWN_TESTS = (
    (pages.ResolvedAccessibilityRoutes, "test_existing_receipt_needs_a_fixture_for_a_new_published_html_status"),
    (declared_html.DeclaredMemberHtml, "test_both_public_declarations_for_the_same_html_response"),
    (retained_page.RetainedMemberPage, "test_a_reused_display_name_cannot_erase_a_credited_response"),
    (route_census.MemberRouteCensus, "test_direct_member_page_requires_an_audit_fixture"),
    (route_census.MemberRouteCensus, "test_included_member_page_requires_an_audit_fixture"),
    (attack_1106.CensusOfEveryRegistrar, "test_a_member_page_registered_by_add_route_needs_an_audit_fixture"),
    (attack_1106.CensusOfEveryRegistrar,
     "test_a_member_page_served_by_a_mounted_application_needs_an_audit_fixture"),
    (attack_1176.CensusOfHostRouting, "test_a_member_page_served_under_host_routing_needs_an_audit_fixture"),
)


def campus_routes():
    """The campus's own routes, without a console build that this checkout may have."""
    return [route for route in pages.api.app.router.routes
            if getattr(route, "path", None) != "/{spa_path:path}"
            and getattr(route, "name", None) != "console-assets"]


class ConsoleBuiltOnDisk(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix="libration-fictional-build-")
        self.addCleanup(folder.cleanup)
        dist = pathlib.Path(folder.name)
        (dist / "assets").mkdir()
        (dist / "index.html").write_text(SHELL, encoding="utf-8")
        app = pages.api.app
        saved = list(app.router.routes)

        def restore():
            app.router.routes[:] = saved

        self.addCleanup(restore)
        app.router.routes[:] = campus_routes()
        pages.api.mount_console(app, dist)
        with TestClient(app, base_url="http://example.edu") as client:
            self.assertEqual(client.get("/console").text, SHELL, "the fictional build is not the one served")

    def test_the_member_census_passes_where_the_console_is_built(self):
        result = pages.ServerAccessibilityPages(CENSUS).run()
        self.assertEqual(result.errors, [])
        self.assertEqual(result.failures, [], "a console build alone makes the member census fail")

    def test_the_changes_own_route_tests_pass_where_the_console_is_built(self):
        for case, name in OWN_TESTS:
            with self.subTest(test=name):
                result = case(name).run()
                self.assertEqual(result.skipped, [])
                self.assertEqual(result.errors + result.failures, [], "red only because the console is built")


PAGE = ("<!doctype html><html lang=en><title>Fictional directions</title><main><h1>North ramp</h1>"
        "<form><textarea name=details></textarea><button>Request directions</button></form></main></html>")


def unreviewed(path):
    app = FastAPI(openapi_url=None)

    @app.get(path, response_class=HTMLResponse)
    def directions():
        return PAGE

    return app


class Wrapped:
    """A plain ASGI middleware around an application. It has no `routes` to read."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        await self.app(scope, receive, send)


def mounted_twice():
    """One application at `/ask`, where its page shares an enrolled path, and again at `/west`."""
    app, member = FastAPI(openapi_url=None), unreviewed("/")
    app.router.routes.extend(campus_routes())
    app.mount("/ask", member)
    app.mount("/west", member)
    return app


def wrapped_at_an_enrolled_path():
    """A wrapped application at `/ask`, an enrolled path. Its own page is deeper than any of the campus's."""
    app = FastAPI(openapi_url=None)
    app.router.routes.extend(campus_routes())
    app.mount("/ask", Wrapped(unreviewed("/new/page")))
    return app


class CensusOfRepeatedAndWrappedMounts(unittest.TestCase):
    def assert_the_census_reports_it(self, app):
        with patch.object(pages.api, "app", app):
            result = pages.ServerAccessibilityPages(CENSUS).run()
        self.assertFalse(result.wasSuccessful(), "the census passed without reviewing a served page")

    def test_each_unreviewed_page_is_served(self):
        enrolled = {path for _method, path in pages.html_route_inventory(pages.api.app)[0]}
        self.assertIn("/ask", enrolled, "the campus no longer serves a page at /ask: choose another path")
        for name, app, path in (("mounted twice", mounted_twice(), "/west/"),
                                ("wrapped", wrapped_at_an_enrolled_path(), "/ask/new/page")):
            with self.subTest(case=name), TestClient(app, base_url="http://example.edu") as client:
                reply = client.get(path)
                self.assertEqual((reply.status_code, reply.text), (200, PAGE))

    @unittest.expectedFailure
    def test_an_application_mounted_twice_needs_a_fixture_at_each_path(self):
        """EXPECTED_FAILURE: #454, the member census lists a mounted application's pages at every path where it is mounted, so a second mount needs its own fixtures
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_accessibility_pages.py
        EXPECTED_FAILURE_PATH: packages/spine/api/app.py
        """
        self.assert_the_census_reports_it(mounted_twice())

    @unittest.expectedFailure
    def test_a_wrapped_application_at_an_enrolled_path_is_not_passed_over(self):
        """EXPECTED_FAILURE: #454, the member census refuses a mounted application whose routes it cannot read, even where the mount's own path is already enrolled
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_accessibility_pages.py
        EXPECTED_FAILURE_PATH: packages/spine/api/app.py
        """
        self.assert_the_census_reports_it(wrapped_at_an_enrolled_path())


if __name__ == "__main__":
    unittest.main()
