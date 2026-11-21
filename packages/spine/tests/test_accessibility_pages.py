"""Accessibility inputs from the served member routes, with fictional storage."""
import html
import json
import os
import pathlib
import shutil
import subprocess
import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock, patch

import psycopg
from fastapi.testclient import TestClient

from packages.spine import ride_back
from packages.spine.api import app as api
from packages.spine.api import receipt_door

WEB = pathlib.Path(__file__).resolve().parents[3] / "web"
FIXTURE_ID = "20000000-0000-4000-8000-000000000054"
RECEIPT = "fictional-accessibility-receipt"
STOP = "fictional-accessibility-email-link"
PLACE = "Fictional north ramp"
REPLY = "The fictional ramp light is still out."


class ServerAccessibilityPages(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.dict(os.environ, {"SPINE_TENANT_ID": FIXTURE_ID}))
        self.client = self.enterContext(TestClient(api.app, base_url="http://example.edu"))
        self.conn = MagicMock()
        self.conn.__enter__.return_value = self.conn
        self.cursor = self.conn.cursor.return_value.__enter__.return_value
        self.connect = self.enterContext(patch.object(api, "_conn", return_value=self.conn))
        self.pages = {}

    def capture(self, name, response, status, *markers):
        self.assertEqual(response.status_code, status, name)
        self.assertTrue(response.headers["content-type"].startswith("text/html"), name)
        for marker in markers:
            self.assertIn(marker, response.text, name)
        self.pages[name] = response.text

    def receipt_pages(self):
        state = receipt_door.Status("received", FIXTURE_ID, PLACE, None)
        with (patch.object(receipt_door, "read", side_effect=lambda value, *_:
                           FIXTURE_ID if value == RECEIPT else None),
              patch.object(receipt_door, "status", return_value=state) as read_status,
              patch.object(api.appeal, "submit_appeal", return_value={"disposition": "appealed"}) as submit):
            self.capture("receipt status", self.client.get(f"/r/{RECEIPT}"), 200,
                         PLACE, "for=why", "id=why", "<button type=submit>")
            self.capture("receipt contest empty", self.client.post(f"/r/{RECEIPT}", data={"why": ""}),
                         422, PLACE, "id=why")
            submit.assert_not_called()
            read_status.return_value = state._replace(contest=REPLY)
            self.capture("receipt contest accepted",
                         self.client.post(f"/r/{RECEIPT}", data={"why": REPLY}), 200,
                         REPLY, "id=why")
            self.assertEqual(submit.call_args.kwargs["words"], REPLY)
            self.capture("receipt refused", self.client.get("/r/fictional-unknown"), 404,
                         html.escape(receipt_door.REFUSED))
            self.connect.side_effect = psycopg.OperationalError("fictional storage outage")
            try:
                self.capture("receipt unavailable", self.client.get(f"/r/{RECEIPT}"), 503,
                             html.escape(receipt_door.UNAVAILABLE))
            finally:
                self.connect.side_effect = None

    def notice_pages(self):
        now = datetime.now(timezone.utc)
        def delivery(expiry, state):
            return (FIXTURE_ID, "Fictional facilities desk", expiry, state,
                    "Fictional reviewer", now, FIXTURE_ID)

        with patch.object(api, "_record_fetch", return_value=True) as record:
            self.cursor.fetchone.return_value = delivery(now + timedelta(days=1), "notice_active")
            self.capture("notice active", self.client.get(f"/n/{FIXTURE_ID}"), 200,
                         "<h1>Campus notice</h1>", "This notice is valid until")
            record.assert_called_once()
            self.cursor.fetchone.return_value = delivery(now - timedelta(days=1), "notice_active")
            self.capture("notice expired", self.client.get(f"/n/{FIXTURE_ID}"), 200,
                         "This notice has expired")
            record.assert_called_once()

        # The first lookup misses a delivery and the actual ride-back renderer
        # reads the fictional ask from its own persistence boundary.
        leaf = next(iter(ride_back.QUESTIONS))
        self.cursor.fetchone.side_effect = [None, (FIXTURE_ID, FIXTURE_ID, leaf)]
        try:
            with (patch.object(ride_back, "assert_session_tenant"),
                  patch.object(ride_back, "receivable", return_value=(True, None)),
                  patch.object(ride_back, "_place_of", return_value=PLACE)):
                self.capture("notice reply form", self.client.get(f"/n/{FIXTURE_ID}"), 200,
                             "<legend>", PLACE,
                             *(f"formaction='/n/{FIXTURE_ID}/{word}'" for word in ride_back.BUTTONS))
        finally:
            self.cursor.fetchone.side_effect = None

        with patch.object(ride_back, "answer", side_effect=[True, False]) as answer:
            self.capture("notice reply recorded", self.client.post(f"/n/{FIXTURE_ID}/no"), 200,
                         html.escape(ride_back.THANKS))
            refused = self.client.post(f"/n/{FIXTURE_ID}/no")
            self.assertEqual((refused.status_code, refused.json()), (404, {"detail": "no such notice page"}))
            self.assertEqual(answer.call_args.kwargs["word"], "no")

    def email_pages(self):
        stopped = False

        def store(_cursor, *, record, **_values):
            nonlocal stopped
            if stopped:
                return False
            stopped = record
            return True

        with (patch.object(api, "read_email_stop_token", return_value=FIXTURE_ID),
              patch.object(api, "assert_session_tenant"),
              patch.object(api, "stop_email_by_link", side_effect=store)):
            self.capture("email opt-out confirmation", self.client.get(f"/stop-email/{STOP}"), 200,
                         "<h1>Stop routine email</h1>", "<form method=post>", "Opening this page changed nothing")
            self.assertFalse(stopped)
            self.capture("email opt-out recorded", self.client.post(f"/stop-email/{STOP}"), 200,
                         "<h1>Routine email stopped</h1>")
            self.assertTrue(stopped)
            refused = self.client.get(f"/stop-email/{STOP}")
            self.assertEqual((refused.status_code, refused.json()), (404, {"detail": api.EMAIL_STOP_REFUSED}))

    def collect(self):
        self.receipt_pages()
        self.notice_pages()
        self.email_pages()

    def test_member_routes_serve_the_html_used_in_the_accessibility_audit(self):
        self.collect()

    def test_member_route_accessibility_in_chromium(self):
        self.collect()
        node = shutil.which("node")
        self.assertIsNotNone(node, "Node is required to run the accessibility audit")
        run = subprocess.run(
            [node, "src/a11y.chromium.mjs", "--server"],
            input=json.dumps(self.pages), cwd=WEB, encoding="utf-8", capture_output=True,
            timeout=50,
        )
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        result = json.loads(run.stdout)
        if "unavailable" in result:
            self.skipTest(result["unavailable"])
        self.assertEqual(list(result["pages"]), list(self.pages))
        print(result["diagnostics"])
        self.assertEqual(result["failures"], [], result["diagnostics"])


if __name__ == "__main__":
    unittest.main()
