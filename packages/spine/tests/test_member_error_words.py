"""Exercise the application's HTTP replies as a member's browser receives them."""
import importlib
import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
from starlette.exceptions import HTTPException as StarletteHTTPException

from packages.spine.tests.test_member_error_next_step import ReportFormLinks

api = importlib.import_module("packages.spine.api.app")
HTML = {"Accept": "text/html,application/xhtml+xml;q=0.9"}
FICTIONAL_TENANT = "00000000-0000-4000-8000-000000000445"


class MemberErrorWords(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(api.app, raise_server_exceptions=False)
        self.addCleanup(self.client.close)

    def assert_page(self, reply, status, headline, framework_words):
        self.assertEqual(reply.status_code, status)
        self.assertTrue(reply.headers["content-type"].startswith("text/html"), reply.text)
        self.assertIn(f"<h1>{headline}</h1>", reply.text)
        self.assertEqual(reply.headers["referrer-policy"], "no-referrer")
        self.assertEqual(reply.headers["cache-control"], "no-store")
        self.assertIn('call <a href="tel:911">911</a>', reply.text)
        self.assertNotIn(framework_words, reply.text)

    def test_unmatched_browser_url_has_a_member_page(self):
        is_file = Path.is_file

        def no_spa_index(path):
            return path != api.CONSOLE_DIST / "index.html" and is_file(path)

        with patch.object(Path, "is_file", no_spa_index):
            answer = self.client.get("/no-server-page-445", headers=HTML)
        self.assert_page(answer, 404, "That page does not exist", "Not Found")

    def test_unsupported_member_page_method_keeps_allow(self):
        answer = self.client.put("/r/fictional-status-link", headers=HTML)
        self.assert_page(
            answer, 405, "This page does not support that action", "Method Not Allowed",
        )
        self.assertIn("GET", answer.headers["allow"])

    def test_member_page_crash_gives_available_next_steps(self):
        with (
            patch.dict(os.environ, SPINE_TENANT_ID=FICTIONAL_TENANT),
            patch.object(api.receipt_door, "read", side_effect=RuntimeError("Fictional read failure")),
        ):
            answer = self.client.get("/r/fictional-status-link", headers=HTML)
        self.assert_page(answer, 500, "Something went wrong here", "Internal Server Error")
        self.assertIn("This page cannot be shown right now. Please try again later.", answer.text)
        self.assertNotIn("Fictional read failure", answer.text)

    def test_report_form_links_follow_the_active_console_mount(self):
        # The Vite bundle, router and report API use origin-root paths.
        with TemporaryDirectory() as directory:
            dist = Path(directory)
            index = dist / "index.html"
            shell = "<!doctype html><title>Fictional report form fixture</title>"
            index.write_text(shell, encoding="utf-8")
            for mounted, has_index, prefix, expected in (
                (False, True, "", []), (True, True, "", ["/"]),
                (True, False, "", []), (True, True, "/campus", []),
            ):
                with self.subTest(mounted=mounted, index=has_index, prefix=prefix):
                    app = FastAPI(exception_handlers={
                        StarletteHTTPException: api.browser_http_error,
                        Exception: api.browser_server_error,
                    })

                    @app.get("/fictional-page")
                    def page():
                        raise HTTPException(status_code=404)

                    @app.get("/fictional-unavailable")
                    def unavailable():
                        raise RuntimeError("Fictional read failure")

                    if has_index:
                        index.write_text(shell, encoding="utf-8")
                    else:
                        index.unlink()
                    if mounted:
                        api.mount_console(app, dist)
                    with TestClient(app, root_path=prefix, raise_server_exceptions=False) as client:
                        for method, path, status in (
                            ("GET", "/fictional-page", 404), ("PUT", "/fictional-page", 405),
                            ("GET", "/fictional-unavailable", 500),
                        ):
                            with self.subTest(status=status):
                                reply = client.request(method, prefix + path, headers=HTML)
                                self.assertEqual(reply.status_code, status)
                                self.assertIn('<a href="tel:911">911</a>', reply.text)
                                links = ReportFormLinks()
                                links.feed(reply.text)
                                self.assertEqual(links.destinations, expected)
                                for destination in links.destinations:
                                    form = client.get(destination, headers=HTML)
                                    self.assertEqual((form.status_code, form.text), (200, shell))

    def test_receipt_refusal_keeps_its_specific_page(self):
        with (
            patch.dict(os.environ, SPINE_TENANT_ID=FICTIONAL_TENANT),
            patch.object(api.receipt_door, "read", return_value=None),
        ):
            answer = self.client.get("/r/fictional-status-link", headers=HTML)
        self.assertEqual(answer.status_code, 404)
        self.assertIn(api.receipt_door.REFUSED, answer.text)
        self.assertNotIn("That page does not exist", answer.text)

    def test_html_must_be_acceptable(self):
        answer = self.client.put("/r/fictional-status-link",
                                 headers={"Accept": "text/html;q=0, application/json"})
        self.assertEqual((answer.status_code, answer.json()),
                         (405, {"detail": "Method Not Allowed"}))

    def test_member_html_negotiates_against_the_default_representation(self):
        for accept, html in (
            ("TEXT/HTML ; Q=0.125", True), ("text/html;q=1.000", True),
            ('text/html;charset="UTF-8";', True), ("text/html;charset=us-ascii", False),
            ("text/html;q=0.25, application/*;q=0.75, application/json;q=0.125", True),
            ("text/html;q=0.5, */*;q=0.8", False), ("text/html;q=0.6;q=0.8", False),
            ("text/html;q=0.25, application/json;q=0.8", False),
            ("text/html;q=0.8, application/json;q=0.25", True),
            ("text/html;q=0, */*;q=1", False), ("*/*", False),
            ("text/html;q=1e-1", False), ("text/html;q=0.1234", False),
            ("text/html;q=1.1", False), ("text/html;q=", False),
        ):
            with self.subTest(accept=accept):
                answer = self.client.put("/r/fictional-status-link", headers={"Accept": accept})
                self.assertEqual(answer.status_code, 405)
                self.assertEqual(answer.headers["content-type"].startswith("text/html"), html)

    def test_api_framework_responses_keep_their_shape(self):
        missing = self.client.get("/api/no-server-page-445", headers=HTML)
        self.assertEqual((missing.status_code, missing.json()), (404, {"detail": "Not Found"}))
        refused = self.client.put("/api/reports", headers=HTML)
        self.assertEqual(
            (refused.status_code, refused.json()), (405, {"detail": "Method Not Allowed"}),
        )
        with patch.object(api, "_safety_line_elevated", side_effect=RuntimeError("Fictional failure")):
            crashed = self.client.get("/api/intake/safety-posture", headers=HTML)
        self.assertEqual((crashed.status_code, crashed.text), (500, "Internal Server Error"))

    def test_ask_framework_responses_stay_neutral_under_browser_accept(self):
        for method, path in (("PUT", "/ask"), ("DELETE", "/ask"), ("PUT", "/ask/report")):
            with self.subTest(method=method, path=path):
                reply = self.client.request(method, path, headers=HTML)
                self.assertEqual((reply.status_code, reply.json()), (405, {"detail": "Method Not Allowed"}))
                self.assertNotIn("tel:911", reply.text)
                self.assertNotIn("DRAFT, not locked", reply.text)

        is_file = Path.is_file

        def no_spa_index(path):
            return path != api.CONSOLE_DIST / "index.html" and is_file(path)

        with patch.object(Path, "is_file", no_spa_index):
            for path in ("/ask/a/b", "/ASK/a/b"):
                with self.subTest(path=path):
                    reply = self.client.get(path, headers=HTML)
                    self.assertEqual((reply.status_code, reply.json()), (404, {"detail": "Not Found"}))
                    self.assertNotIn("tel:911", reply.text)
                    self.assertNotIn("DRAFT, not locked", reply.text)

    def test_missing_console_assets_keep_json_404_under_root_and_prefixed_mounts(self):
        with TemporaryDirectory() as directory:
            dist = Path(directory)
            (dist / "assets").mkdir()
            (dist / "index.html").write_text("<!doctype html><title>Fictional shell</title>", encoding="utf-8")
            for prefix in ("", "/campus"):
                with self.subTest(prefix=prefix):
                    app = FastAPI(exception_handlers={
                        StarletteHTTPException: api.browser_http_error,
                        Exception: api.browser_server_error,
                    })
                    api.mount_console(app, dist)
                    with TestClient(app, root_path=prefix, raise_server_exceptions=False) as client:
                        for path in ("/assets/missing.js", "/assets/"):
                            with self.subTest(path=path):
                                reply = client.get(prefix + path, headers=HTML)
                                self.assertEqual(
                                    (reply.status_code, reply.json()),
                                    (404, {"detail": "Not Found"}),
                                )

    def test_report_form_availability_tracks_router_route_restoration(self):
        with TemporaryDirectory() as directory:
            dist = Path(directory)
            (dist / "assets").mkdir()
            (dist / "index.html").write_text("<!doctype html><title>Fictional shell</title>", encoding="utf-8")
            app = FastAPI(exception_handlers={
                StarletteHTTPException: api.browser_http_error,
                Exception: api.browser_server_error,
            })

            @app.get("/fictional-page")
            def page():
                raise HTTPException(status_code=404)

            saved = list(app.router.routes)
            api.mount_console(app, dist)
            self.assertFalse(hasattr(app.state, "console_index"))
            with TestClient(app, raise_server_exceptions=False) as client:
                mounted_reply = client.get("/fictional-page", headers=HTML)
                self.assertEqual(mounted_reply.status_code, 404)
                mounted_links = ReportFormLinks()
                mounted_links.feed(mounted_reply.text)
                self.assertEqual(mounted_links.destinations, ["/"])

                app.router.routes[:] = saved
                restored_reply = client.get("/fictional-page", headers=HTML)
                self.assertEqual(restored_reply.status_code, 404)
                restored_links = ReportFormLinks()
                restored_links.feed(restored_reply.text)
                self.assertEqual(restored_links.destinations, [])
