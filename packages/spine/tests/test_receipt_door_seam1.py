"""Life-safety deflection, CRLF normalization, and queued non-emergency
contests on the receipt page (`POST /r/{receipt}`).

Drives the public FastAPI route `POST /r/{receipt}` without requiring a
database container (mocking `_conn`, `appeal.submit_appeal`,
`receipt_door.status`, and `access.seal_page`). Fictional campus, receipt
keys, and sentences only.
"""
from __future__ import annotations

import os
import re
import unittest
import uuid
from contextlib import contextmanager
from unittest import mock

import psycopg
from fastapi.testclient import TestClient

from packages.spine import access, appeal, ride_back
from packages.spine.api import app as api
from packages.spine.api import receipt_door as door

TENANT = "10000000-0000-4000-8000-000000000001"
REPORT_ID = "10000000-0000-4000-8000-000000000011"
CARD_ID = "10000000-0000-4000-8000-000000000012"
SECRET = "fictional-receipt-seam1-secret"


class _FakeCursor:
    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def execute(self, sql, params=None):
        return None


class _FakeConn:
    def cursor(self):
        return _FakeCursor()


@contextmanager
def _fake_conn():
    yield _FakeConn()


def _status(contests: tuple[str, ...] = ()) -> door.Status:
    return door.Status(
        key="received", card_id=CARD_ID, place=None, role=None,
        contests=contests, folds=False)


class ReceiptDoorSeam1Test(unittest.TestCase):
    def setUp(self):
        env = {k: v for k, v in os.environ.items()
               if k not in ("SPINE_RECEIPT_KEY", "SPINE_RECEIPT_KEY_ACCEPTED")}
        env["SPINE_TENANT_ID"] = TENANT
        env["SPINE_SESSION_SECRET"] = SECRET
        self.enterContext(mock.patch.dict(os.environ, env, clear=True))
        self.client = TestClient(api.app, raise_server_exceptions=False)
        self.addCleanup(self.client.close)
        self.receipt = door.token(TENANT, REPORT_ID)

    def _headers(self, response):
        return {k: response.headers.get(k) for k in api._PAGE_HEADERS}

    def test_emergency_contest_shows_911_deflection_on_db_outage_503(self):
        def down():
            raise psycopg.OperationalError("fictional database unavailable")

        with mock.patch.object(api, "_conn", down), \
                self.assertLogs("packages.spine.api.app", level="WARNING") as logs:
            r = self.client.post(
                f"/r/{self.receipt}",
                data={"why": "Someone is trapped in the Loop Hall lift right now."})
        self.assertEqual(r.status_code, 503, r.text)
        self.assertEqual(self._headers(r), api._PAGE_HEADERS)
        self.assertNotIn(self.receipt, r.text)
        self.assertIn(f"<h1>{door.DEFLECTION_HEADING}</h1>", r.text)
        for line in door.DEFLECTION_SAYS:
            self.assertIn(line, r.text)
        self.assertIn(door.UNAVAILABLE, r.text)
        self.assertNotIn(door.CONTEST_RECEIVED, r.text)
        self.assertNotIn(door.CONTEST_QUEUED, r.text)
        joined_logs = "\n".join(logs.output)
        self.assertIn("OperationalError", joined_logs)
        self.assertNotIn(self.receipt, joined_logs)
        self.assertNotIn("trapped", joined_logs)

        # Control: non-emergency words on DB outage still return generic 503.
        with mock.patch.object(api, "_conn", down), \
                self.assertLogs("packages.spine.api.app", level="WARNING"):
            calm = self.client.post(
                f"/r/{self.receipt}",
                data={"why": "Nobody came to fix the Loop Hall light."})
        self.assertEqual(calm.status_code, 503)
        self.assertEqual(calm.text, door.unavailable_page())
        self.assertNotIn(door.DEFLECTION_HEADING, calm.text)

    def test_emergency_contest_shows_911_deflection_on_422_and_keeps_escaped_words(self):
        cases = [
            ("overlong", "There is smoke in Loop Hall. " + "x" * 20_000,
             "longer than 20,000"),
            ("nul", "Someone is trapped\x00in the Loop Hall lift.",
             "character this page cannot keep"),
            ("xss_and_nul",
             "There is smoke </textarea><script>alert(1)</script>\x00in Loop Hall.",
             "character this page cannot keep"),
        ]
        for name, words, expected_reason in cases:
            with self.subTest(case=name), \
                    mock.patch.object(api, "_conn", _fake_conn), \
                    mock.patch.object(appeal, "submit_appeal") as submit_mock, \
                    mock.patch.object(door, "status", return_value=_status()), \
                    mock.patch.object(access, "seal_page") as seal_mock:
                r = self.client.post(f"/r/{self.receipt}", data={"why": words})
                self.assertEqual(r.status_code, 422, r.text)
                self.assertEqual(self._headers(r), api._PAGE_HEADERS)
                submit_mock.assert_not_called()
                seal_mock.assert_not_called()
                self.assertNotIn(self.receipt, r.text)
                self.assertIn(f"<h1>{door.DEFLECTION_HEADING}</h1>", r.text)
                for line in door.DEFLECTION_SAYS:
                    self.assertIn(line, r.text)
                self.assertNotIn(door.CONTEST_RECEIVED, r.text)
                self.assertNotIn(door.CONTEST_QUEUED, r.text)
                self.assertIn(expected_reason, r.text)
                self.assertIn("<form method=post>", r.text)
                self.assertNotIn("\x00", r.text)
                if name == "xss_and_nul":
                    self.assertNotIn("<script>alert(1)</script>", r.text)
                    self.assertIn(
                        "&lt;/textarea&gt;&lt;script&gt;alert(1)&lt;/script&gt;",
                        r.text)
                else:
                    self.assertIn("Loop Hall", r.text)

    def test_non_fictional_or_unsigned_receipt_still_refuses_404_with_no_drafts(self):
        # Signed receipt whose report does not exist or campus is non-fictional (status=None).
        with mock.patch.object(api, "_conn", _fake_conn), \
                mock.patch.object(door, "status", return_value=None):
            r = self.client.post(
                f"/r/{self.receipt}",
                data={"why": "There is smoke in Loop Hall. " + "x" * 20_000})
        self.assertEqual((r.status_code, r.text), (404, door.refused_page()))
        self.assertNotIn(door.NOT_SEATED, r.text)

        # Unsigned receipt never opens a DB connection.
        def no_conn():
            raise AssertionError("unsigned receipt opened a DB connection")

        with mock.patch.object(api, "_conn", no_conn):
            bad = self.client.post(
                "/r/" + "A" * 43,
                data={"why": "There is smoke in Loop Hall."})
        self.assertEqual((bad.status_code, bad.text), (404, door.refused_page()))
        self.assertNotIn(door.NOT_SEATED, bad.text)

    def test_crlf_and_cr_normalized_before_20000_char_limit(self):
        # 500 lines of 39 'a' + '\n' = 20,000 normalized chars, 20,500 wire chars with CRLF.
        normalized = ("a" * 39 + "\n") * 500
        self.assertEqual(len(normalized), 20_000)
        crlf_wire = normalized.replace("\n", "\r\n")
        self.assertEqual(len(crlf_wire), 20_500)
        lone_cr_wire = normalized.replace("\n", "\r")

        for label, wire in (("crlf", crlf_wire), ("lone_cr", lone_cr_wire)):
            with self.subTest(ending=label), \
                    mock.patch.object(api, "_conn", _fake_conn), \
                    mock.patch.object(appeal, "submit_appeal", return_value={
                        "disposition": "appealed", "card_id": CARD_ID,
                        "report_id": REPORT_ID, "appeal_id": str(uuid.uuid4()),
                        "held_by": "ops-lead", "collapsed": False,
                    }) as submit_mock, \
                    mock.patch.object(door, "status", return_value=_status((appeal.HELD,))), \
                    mock.patch.object(access, "seal_page") as seal_mock:
                r = self.client.post(f"/r/{self.receipt}", data={"why": wire})
                self.assertEqual(r.status_code, 200, r.text)
                submit_mock.assert_called_once()
                sent_words = submit_mock.call_args.kwargs["words"]
                self.assertEqual(sent_words, normalized)
                self.assertNotIn("\r", sent_words)
                seal_mock.assert_called_once()

        # Emergency 20,000-char text expanded past 20,000 by CRLF validates, submits, and deflects.
        alarm_norm = "There is smoke in Loop Hall.\n" + ("b" * 39 + "\n") * 499 + "c" * 11
        self.assertEqual(len(alarm_norm), 20_000)
        alarm_wire = alarm_norm.replace("\n", "\r\n")
        self.assertGreater(len(alarm_wire), 20_000)
        with mock.patch.object(api, "_conn", _fake_conn), \
                mock.patch.object(appeal, "submit_appeal", return_value={
                    "disposition": "appealed", "card_id": CARD_ID,
                    "report_id": REPORT_ID, "appeal_id": str(uuid.uuid4()),
                    "held_by": "ops-lead", "collapsed": False,
                }) as submit_mock, \
                mock.patch.object(door, "status", return_value=_status((appeal.HELD,))), \
                mock.patch.object(api, "_seal_deflection") as seal_deflection:
            r = self.client.post(f"/r/{self.receipt}", data={"why": alarm_wire})
            self.assertEqual(r.status_code, 200, r.text)
            self.assertEqual(r.text, door.deflection_page(queued=False))
            submit_mock.assert_called_once()
            self.assertEqual(submit_mock.call_args.kwargs["words"], alarm_norm)
            seal_deflection.assert_called_once()

    def test_non_emergency_queued_contest_renders_CONTEST_QUEUED_leading(self):
        st = _status()
        with mock.patch.object(api, "_conn", _fake_conn), \
                mock.patch.object(appeal, "submit_appeal", return_value={
                    "disposition": "queued", "card_id": None,
                    "report_id": None, "appeal_id": None,
                    "held_by": None, "collapsed": False,
                }), \
                mock.patch.object(door, "status", return_value=st), \
                mock.patch.object(access, "seal_page") as seal_mock:
            r = self.client.post(
                f"/r/{self.receipt}",
                data={"why": "Nobody came to repair the Loop Hall light."})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._headers(r), api._PAGE_HEADERS)
        self.assertNotIn(self.receipt, r.text)
        self.assertIn(
            f"<p>{door.CONTEST_QUEUED} <small>{door.NOT_SEATED}</small></p>",
            r.text)
        self.assertLess(
            r.text.index(door.CONTEST_QUEUED),
            r.text.index(door.DRAFTS["received"]),
            "CONTEST_QUEUED must lead before the status text")
        self.assertNotIn(door.DEFLECTION_HEADING, r.text)
        seal_mock.assert_called_once()
        # Default render(st) for GET /r/{receipt} remains untouched.
        self.assertNotIn(door.CONTEST_QUEUED, door.render(st))

    def test_calm_invalid_422_preserves_floor_byte_equality(self):
        st = _status()
        expected = door.render(st)
        for words in ("x" * 25_000, "   ", "A contest\x00with a NUL."):
            with self.subTest(words=words[:20]), \
                    mock.patch.object(api, "_conn", _fake_conn), \
                    mock.patch.object(appeal, "submit_appeal",
                                      side_effect=ValueError("blank")), \
                    mock.patch.object(door, "status", return_value=st), \
                    mock.patch.object(access, "seal_page") as seal_mock:
                r = self.client.post(f"/r/{self.receipt}", data={"why": words})
                self.assertEqual((r.status_code, r.text), (422, expected))
                seal_mock.assert_called_once()

    def test_routine_error_sentences_are_short(self):
        for constant in (door.WHY_EMPTY, door.WHY_TOO_LONG,
                         door.WHY_UNKEEPABLE, door.WHY_NOT_SENT):
            sentences = [s.strip() for s in re.split(r"[.!?]+", constant) if s.strip()]
            self.assertTrue(sentences)
            for sentence in sentences:
                self.assertLessEqual(
                    len(sentence.split()), 20,
                    f"sentence exceeds 20 words: {sentence!r}")

    def test_why_refused_returns_neutral_fallback_for_short_storable_words(self):
        self.assertEqual(door._why_refused("fire"), door.WHY_NOT_SENT)
        self.assertNotEqual(door._why_refused("fire"), door.WHY_TOO_LONG)
        self.assertEqual(door._why_refused("   "), door.WHY_EMPTY)
        self.assertEqual(door._why_refused("fire\x00now"), door.WHY_UNKEEPABLE)
        self.assertEqual(door._why_refused("fire " + "x" * 20_000), door.WHY_TOO_LONG)

    def test_emergency_contest_caps_html_entity_amplification_in_422_textarea(self):
        from packages.spine.api import ask_door
        self.assertIs(ask_door._KEEPABLE_MAX_ESCAPED_BYTES, door._KEEPABLE_MAX_ESCAPED_BYTES)
        self.assertIs(ask_door._keepable, door._keepable)

        # Direct boundary: 262,000 quotes would amplify to >1.57 MiB escaped.
        import html as _html
        capped = door._keepable("fire " + '"' * 262_000)
        self.assertLessEqual(
            len(_html.escape(capped).encode("utf-8")),
            door._KEEPABLE_MAX_ESCAPED_BYTES)

        # HTTP boundary: 85,000 quotes URL-encoded (~255 KB, under 262 KiB cap)
        # would amplify to ~510 KB escaped without `_keepable`'s cap.
        with mock.patch.object(api, "_conn", _fake_conn), \
                mock.patch.object(appeal, "submit_appeal") as submit_mock, \
                mock.patch.object(door, "status", return_value=_status()), \
                mock.patch.object(access, "seal_page") as seal_mock:
            r = self.client.post(
                f"/r/{self.receipt}",
                data={"why": "fire " + '"' * 85_000})
        self.assertEqual(r.status_code, 422, r.text[:200])
        submit_mock.assert_not_called()
        seal_mock.assert_not_called()
        self.assertIn(f"<h1>{door.DEFLECTION_HEADING}</h1>", r.text)
        m = re.search(r"<textarea[^>]*>(.*)</textarea>", r.text, re.DOTALL)
        self.assertIsNotNone(m)
        echoed = m.group(1)
        self.assertTrue(echoed.startswith("fire &quot;"))
        self.assertLessEqual(
            len(echoed.encode("utf-8")),
            door._KEEPABLE_MAX_ESCAPED_BYTES)


if __name__ == "__main__":
    unittest.main()
