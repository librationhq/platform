"""Every credited HTML response needs a body in the native browser's input."""
import unittest
from unittest.mock import patch

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.testclient import TestClient

from packages.spine.tests import test_accessibility_pages as pages


class RetainedMemberPage(unittest.TestCase):
    def test_a_reused_display_name_cannot_erase_a_credited_response(self):
        app = FastAPI()
        path = "/r/{receipt}"
        form = "<main><h1>Directions help</h1><form><textarea name=note></textarea></form></main>"
        document = f"<!doctype html><html lang=en><title>Directions help</title>{form}</html>"

        @app.get(path, response_class=HTMLResponse, responses={406: {"content": {"text/html": {}}}})
        def receipt(receipt: str, need_help: bool = False):
            if need_help:
                return HTMLResponse(document, status_code=406)
            return pages.api.report_read(receipt)

        app.router.routes.extend(pages.campus_member_routes())
        address = f"/r/{pages.RECEIPT}"
        with TestClient(app, base_url="http://example.edu") as client:
            statuses = client.get("/openapi.json").json()["paths"][path]["get"]["responses"]
            self.assertIn("text/html", statuses["406"]["content"])
            reply = client.get(address, params={"need_help": True})
            self.assertEqual((reply.status_code, reply.text), (406, document))

        for name in ("receipt directions help", "receipt status"):
            with self.subTest(name=name):
                class WithHelp(pages.ServerAccessibilityPages):
                    def receipt_pages(self):
                        self.capture(name, self.client.get(address, params={"need_help": True}), 406, form)
                        super().receipt_pages()

                case = WithHelp("test_member_routes_serve_the_html_used_in_the_accessibility_audit")
                with patch.object(pages.api, "app", app):
                    result = case.run()
                if name == "receipt status" and not result.wasSuccessful():
                    # Explicitly rejecting the duplicate also protects the audit.
                    self.assertRegex(str(result.errors + result.failures), r"(?i)receipt status|duplicate")
                    continue
                self.assertTrue(result.wasSuccessful(), result.errors + result.failures)
                self.assertTrue(document in case.pages.values(),
                                "Census passed after dropping the 406 page with its unlabeled textarea")
