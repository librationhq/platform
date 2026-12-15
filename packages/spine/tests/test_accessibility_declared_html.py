"""A mixed member route publicly declaring HTML must be covered by the accessibility census."""
import unittest
from unittest.mock import patch

from fastapi import APIRouter, FastAPI
from fastapi.responses import HTMLResponse
from fastapi.testclient import TestClient

from packages.spine.tests import test_accessibility_pages as pages


class DeclaredMemberHtml(unittest.TestCase):
    def check_alternate_page(self, declaration):
        app = FastAPI()
        app.router.routes.extend(pages.api.app.routes)
        member = APIRouter(prefix="/fictional-member")
        path = "/fictional-member/directions"

        @member.get("/directions", **declaration)
        def directions(need_help: bool = False):
            if need_help:
                return HTMLResponse(
                    "<!doctype html><html lang=en><title>Fictional directions</title>"
                    "<main><h1>North ramp</h1><textarea name=details></textarea></main></html>",
                    status_code=406,
                )
            return {"ready": True}

        app.include_router(member)
        with TestClient(app, base_url="http://example.edu") as client:
            self.assertEqual(client.get(path).json(), {"ready": True})
            reply = client.get(path, params={"need_help": "true"})
            self.assertEqual(reply.status_code, 406)
            self.assertEqual(reply.headers["content-type"].split(";")[0], "text/html")
            self.assertIn("<textarea name=details></textarea>", reply.text)
            responses = client.get("/openapi.json").json()["paths"][path]["get"]["responses"]
            self.assertIn("text/html", responses["406"]["content"])

        audit = pages.ServerAccessibilityPages("test_member_routes_serve_the_html_used_in_the_accessibility_audit")
        with patch.object(pages.api, "app", app):
            result = audit.run()
        self.assertEqual(result.errors, [])
        self.assertEqual(len(result.failures), 1, f"Declared HTML reached {path} without an audit fixture")
        self.assertIn(path, result.failures[0][1])

    def test_both_public_declarations_for_the_same_html_response(self):
        alternative = {"description": "Fictional directions help", "content": {"text/html": {}}}
        for name, declaration in [
            ("responses", {"responses": {406: alternative}}),
            ("openapi_extra", {"openapi_extra": {"responses": {"406": alternative}}}),
        ]:
            with self.subTest(declaration=name):
                self.check_alternate_page(declaration)
