"""Exercise the application's HTTP replies as a member's browser receives them."""
import importlib
import os
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

api = importlib.import_module("packages.spine.api.app")
HTML = {"Accept": "text/html,application/xhtml+xml;q=0.9"}


class MemberErrorWords(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(api.app, raise_server_exceptions=False)
        self.addCleanup(self.client.close)

    def assert_page(self, reply, status, headline, framework_words):
        self.assertEqual(reply.status_code, status)
        self.assertTrue(reply.headers["content-type"].startswith("text/html"), reply.text)
        self.assertIn(f"<h1>{headline}</h1>", reply.text)
        self.assertIn('href="/"', reply.text)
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
            patch.dict(os.environ, SPINE_TENANT_ID="fictional-campus"),
            patch.object(api.receipt_door, "read", side_effect=RuntimeError("Fictional read failure")),
        ):
            answer = self.client.get("/r/fictional-status-link", headers=HTML)
        self.assert_page(answer, 500, "Something went wrong here", "Internal Server Error")
        self.assertIn("This page cannot be shown right now. Please try again later.", answer.text)
        self.assertNotIn("Fictional read failure", answer.text)

    def test_receipt_refusal_keeps_its_specific_page(self):
        with (
            patch.dict(os.environ, SPINE_TENANT_ID="fictional-campus"),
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
