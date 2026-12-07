"""Standing regression witness from #1176 round three (Findings 1, 3, and 4, cured).

1. Finding 1 (BLOCKING, cured): every Split #3 census and attack test passes
   identically when a console build (`web/dist` -> `console-assets` `/assets`
   mount + `/{spa_path:path}` catch-all) is mounted on `packages.spine.api.app.app`.
2. Findings 3 and 4 (OPEN, cured): the fail-closed route census refuses every
   mount other than the console build's single `/assets` `StaticFiles` mount,
   including repeated mounts of the same application and wrapped ASGI
   middleware mounts at an enrolled path (`/ask`). Both tests run unmarked as
   ordinary passing tests and assert the failure names their specific mounts.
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
from packages.spine.tests import test_accessibility_host_paths_attack_1176 as host_paths
from packages.spine.tests import test_accessibility_route_census as census

CENSUS = "test_live_app_route_census_passes_in_current_checkout_state"
SHELL = ('<!doctype html><html lang="en"><head><title>Fictional build</title></head>'
         '<body><div id="root"></div></body></html>')
#: Split #3's route-census and attack tests that build on the campus's own routes (no browser, no DB).
OWN_TESTS = (
    (census.BuiltConsoleRouteCensus, "test_baseline_app_passes_exact_enrolled_html_census"),
    (census.BuiltConsoleRouteCensus, "test_direct_unlisted_html_route_is_refused"),
    (census.BuiltConsoleRouteCensus, "test_included_router_unlisted_html_route_is_refused"),
    (census.BuiltConsoleRouteCensus,
     "test_declared_mixed_html_via_responses_openapi_extra_and_local_ref_is_refused"),
    (census.BuiltConsoleRouteCensus, "test_return_annotation_xhtml_wildcard_and_undeclared_api_html_are_refused"),
    (census.BuiltConsoleRouteCensus, "test_frontend_app_and_router_low_priority_routes_are_refused"),
    (census.BuiltConsoleRouteCensus, "test_duplicate_api_route_shadowing_enrolled_html_route_is_refused"),
    (census.BuiltConsoleRouteCensus, "test_prefixed_assets_mount_html_staticfiles_and_spoofed_spa_catchall_are_refused"),
    (census.BuiltConsoleRouteCensus,
     "test_non_route_asgi_seams_middleware_exception_handler_and_router_default_are_refused"),
    (census.BuiltConsoleRouteCensus, "test_non_default_fastapi_docs_url_is_refused"),
    (census.BuiltConsoleRouteCensus, "test_undeclared_non_machine_route_outside_api_prefix_is_refused"),
    (census.BuiltConsoleRouteCensus, "test_host_route_is_refused_even_when_colliding_with_enrolled_path"),
    (census.BuiltConsoleRouteCensus, "test_repeated_mount_of_same_sub_app_is_refused"),
    (census.BuiltConsoleRouteCensus, "test_wrapped_asgi_middleware_mount_is_refused"),
    (census.BuiltConsoleRouteCensus, "test_duplicate_assets_mount_and_unpaired_mount_are_refused"),
    (census.BuiltConsoleRouteCensus, "test_raw_starlette_route_and_unknown_base_route_subclass_are_refused"),
    (census.BuiltConsoleRouteCensus, "test_removed_enrolled_html_route_is_reported"),
    (census.BuiltConsoleRouteCensus, "test_debug_and_middleware_stack_and_router_middleware_stack_are_refused"),
    (census.BuiltConsoleRouteCensus, "test_api_endpoint_html_patterns_and_uninspectable_source_are_refused"),
    (census.BuiltConsoleRouteCensus, "test_parameterized_machine_route_shadowing_enrolled_html_route_is_refused"),
    (census.BuiltConsoleRouteCensus, "test_prefixed_mount_violation_reconstructs_full_mounted_path"),
    (census.BuiltConsoleRouteCensus,
     "test_post_construction_mutations_unpinned_response_class_and_fail_closed_headers_are_refused"),
    (census.BuiltConsoleRouteCensus,
     "test_cross_module_helpers_bound_self_partial_and_local_response_subclass_are_refused"),
    (census.BuiltConsoleRouteCensus, "test_build_middleware_stack_override_is_refused_even_when_stack_is_none"),
    (census.BuiltConsoleRouteCensus,
     "test_wraps_decorators_http_exception_headers_and_mutable_header_mutations_are_refused"),
    (census.BuiltConsoleRouteCensus, "test_non_route_di_call_startup_and_lifespan_entry_seams_are_refused"),
    (census.BuiltConsoleRouteCensus,
     "test_custom_response_subclasses_local_json_positional_fixed_point_and_p2_seams_are_refused"),
    (attack_1106.CensusOfEveryRegistrar, "test_a_member_page_registered_by_add_route_needs_an_audit_fixture"),
    (attack_1106.CensusOfEveryRegistrar,
     "test_a_member_page_served_by_a_mounted_application_needs_an_audit_fixture"),
    (attack_1176.CensusOfHostRouting, "test_a_member_page_served_under_host_routing_needs_an_audit_fixture"),
    (host_paths.CensusOfHostPaths, "test_the_host_serves_its_own_page_at_a_path_the_campus_serves_too"),
    (host_paths.CensusOfHostPaths, "test_a_host_routed_page_at_an_enrolled_path_needs_its_own_fixture"),
)


def campus_routes():
    """The campus's own routes, without a console build that this checkout may have."""
    return [route for route in census.api.app.router.routes
            if getattr(route, "path", None) != "/{spa_path:path}"
            and getattr(route, "name", None) != "console-assets"]


class ConsoleBuiltOnDisk(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix="libration-fictional-build-")
        self.addCleanup(folder.cleanup)
        dist = pathlib.Path(folder.name)
        (dist / "assets").mkdir()
        (dist / "index.html").write_text(SHELL, encoding="utf-8")
        app = census.api.app
        saved = list(app.router.routes)
        saved_schema = app.openapi_schema

        def restore():
            app.router.routes[:] = saved
            app.openapi_schema = saved_schema

        self.addCleanup(restore)
        app.router.routes[:] = campus_routes()
        census.api.mount_console(app, dist)
        app.openapi_schema = None
        with TestClient(app, base_url="http://example.edu") as client:
            self.assertEqual(client.get("/console").text, SHELL, "the fictional build is not the one served")

    def test_the_member_census_passes_where_the_console_is_built(self):
        result = census.LiveCheckoutRouteCensus(CENSUS).run()
        self.assertEqual(result.errors, [])
        self.assertEqual(result.failures, [], "a console build alone makes the member census fail")

    def test_the_changes_own_route_tests_pass_where_the_console_is_built(self):
        for case, name in OWN_TESTS:
            with self.subTest(test=f"{case.__name__}.{name}"):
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
    def assert_the_census_reports_it(self, app, *expected_tokens):
        with patch.object(census.api, "app", app):
            result = census.LiveCheckoutRouteCensus(CENSUS).run()
        self.assertEqual(result.errors, [])
        self.assertEqual(len(result.failures), 1, "the census passed without reviewing a served page")
        failure_msg = result.failures[0][1]
        for token in expected_tokens:
            self.assertIn(token, failure_msg)

    def test_each_unreviewed_page_is_served(self):
        enrolled = {path for _method, path in census.html_route_inventory(census.api.app)[0]}
        self.assertIn("/ask", enrolled, "the campus no longer serves a page at /ask: choose another path")
        for name, app, path in (("mounted twice", mounted_twice(), "/west/"),
                                ("wrapped", wrapped_at_an_enrolled_path(), "/ask/new/page")):
            with self.subTest(case=name), TestClient(app, base_url="http://example.edu") as client:
                reply = client.get(path)
                self.assertEqual((reply.status_code, reply.text), (200, PAGE))

    def test_an_application_mounted_twice_needs_a_fixture_at_each_path(self):
        """Cured (Finding 3): the fail-closed census refuses both repeated mounts by path."""
        self.assert_the_census_reports_it(mounted_twice(), "'/ask'", "'/west'")

    def test_a_wrapped_application_at_an_enrolled_path_is_not_passed_over(self):
        """Cured (Finding 4): the fail-closed census refuses the wrapped mount at `/ask`."""
        self.assert_the_census_reports_it(wrapped_at_an_enrolled_path(), "'/ask'", "Wrapped")


if __name__ == "__main__":
    unittest.main()
