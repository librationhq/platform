"""Attack on #1351 at e480fff7: machine-path routes that serve a member a page the route census never sees.

The census says that every route under `/api/`, `/webhooks/` and `/healthz` is "a non-HTML machine route ...
declaring and returning no HTML", and that "everything else FAILS CLOSED". `/api/` is not only for machines:
`POST /api/reports` already answers a member with an HTML page, so a page served there is a page a member reads.

1. BLOCKING. The body scan follows a call only when it can resolve the callee at the call site. A function that
   renders the page and is reached any other way is read as "not HTML" (`_inspect_single_layer`: no candidate,
   then `continue`; helpers are recursed into only as callees). The app's own member pages hand their rendering to
   the thread pool (`ask_door.py:355` and `:455`, `app.py:754`). A new machine-path route written the same way, or
   one that takes its renderer from a table or from a dependency, serves `text/html` and the census passes.

2. BLOCKING. A `Response` that carries a page and no media type is read as "not HTML" (`_check_response_call`),
   although the census's own class rule (`_response_class_is_html_capable`) holds that a `Response` with no media
   type can carry HTML. It is served with no `Content-Type`, and a browser sniffs the document as HTML (WHATWG
   MIME Sniffing, "rules for identifying an unknown MIME type"; no `nosniff` is set outside the member pages).

Each test first proves the page is served, then runs the census test itself on the campus's own routes with the
new route added, after a control in which the same routes without it pass. Fictional data only.
"""
import unittest
from unittest.mock import patch

from fastapi import Depends, FastAPI
from fastapi.responses import HTMLResponse, JSONResponse, Response
from fastapi.testclient import TestClient
from starlette.concurrency import run_in_threadpool

from packages.spine.tests import test_accessibility_route_census as census

CENSUS = "test_live_app_route_census_passes_in_current_checkout_state"
UNLABELLED = "<textarea name=details></textarea>"
PAGE = ("<!doctype html><html lang=en><title>Fictional directions</title><main><h1>North ramp</h1>"
        f"<form>{UNLABELLED}<button>Request directions</button></form></main></html>")


def render_page(words):
    """A first-party renderer, the shape of `ask_door._report` and `app._contest_from_page`."""
    return HTMLResponse(PAGE.replace("North ramp", words))


def render_json(words):
    return JSONResponse({"words": words})


RENDERERS = {"page": render_page, "json": render_json}


def page_renderer():
    """A dependency that hands the route its renderer."""
    return render_page


def campus_app():
    app = FastAPI(openapi_url=None)
    app.router.routes.extend(census.campus_routes())
    return app


def by_the_thread_pool(app):
    @app.post("/api/fictional-directions")
    async def directions(words: str = "North ramp"):
        return await run_in_threadpool(render_page, words)


def from_a_table(app):
    @app.post("/api/fictional-directions")
    def directions(kind: str = "page"):
        return RENDERERS[kind]("North ramp")


def from_a_dependency(app):
    @app.post("/api/fictional-directions")
    def directions(render=Depends(page_renderer)):
        return render("North ramp")


def with_no_media_type(app):
    @app.post("/api/fictional-directions")
    def directions():
        return Response(PAGE)


class MachinePathMemberPages(unittest.TestCase):
    path = "/api/fictional-directions"

    def census_of(self, app):
        with patch.object(census.api, "app", app):
            return census.LiveCheckoutRouteCensus(CENSUS).run()

    def assert_the_census_reports(self, register, *, content_type):
        control = self.census_of(campus_app())
        self.assertEqual(control.errors + control.failures, [], "the campus's own routes no longer pass the census")
        app = campus_app()
        register(app)
        with TestClient(app, base_url="http://example.edu") as client:
            reply = client.post(self.path)
        self.assertEqual(reply.status_code, 200)
        self.assertEqual(reply.headers.get("content-type"), content_type)
        self.assertTrue(reply.text.startswith("<!doctype html>"), reply.text[:80])
        self.assertIn(UNLABELLED, reply.text)
        result = self.census_of(app)
        self.assertEqual(result.errors, [])
        self.assertEqual(len(result.failures), 1, f"The census passed without reviewing POST {self.path}")
        self.assertIn(self.path, result.failures[0][1])

    def test_a_page_rendered_in_the_thread_pool_needs_review(self):
        """BLOCKING (finding 1): the app's own idiom for its member pages, on a machine path."""
        self.assert_the_census_reports(by_the_thread_pool, content_type="text/html; charset=utf-8")

    def test_a_page_whose_renderer_comes_from_a_table_needs_review(self):
        """BLOCKING (finding 1): a renderer chosen by key from a module-level table."""
        self.assert_the_census_reports(from_a_table, content_type="text/html; charset=utf-8")

    def test_a_page_whose_renderer_comes_from_a_dependency_needs_review(self):
        """BLOCKING (finding 1): a renderer handed to the route by `Depends`."""
        self.assert_the_census_reports(from_a_dependency, content_type="text/html; charset=utf-8")

    def test_a_page_sent_with_no_media_type_needs_review(self):
        """BLOCKING (finding 2): a page in a `Response` with no media type, sniffed as HTML by a browser."""
        self.assert_the_census_reports(with_no_media_type, content_type=None)


if __name__ == "__main__":
    unittest.main()
