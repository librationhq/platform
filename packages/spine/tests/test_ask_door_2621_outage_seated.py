"""Issue #2621 — DB outage 503 handlers on all 4 `/ask` routes never leak unseated DRAFT prose or demo numbers before `synthetic=true` is proven.

Rulings 69 & 201 forbid rendering unseated DRAFT prose (`ASK_DRAFTS`,
`DEFLECTION_SAYS`, `ROW_14`, `NOT_SEATED`, `ride_back.DRAFT_MARK`, or the
fictional `(demo)` safety number) on a non-fictional (`synthetic=false`)
campus. When a database error occurs before `record_requests.fictional()`
returns `True`, the campus's `synthetic` flag is unproven, so every `/ask`
route must fail closed to a seated-only HTTP 503 page carrying only
`ride_back.SAFETY` and `receipt_door.UNAVAILABLE` (with intact heading
hierarchy and all six `DoorPolicy` headers).

Once `record_requests.fictional(conn, tenant_id)` HAS returned `True` in the
same request, a subsequent mid-request database failure on that proven
fictional campus keeps the fictional unavailable page (`_unavailable`, with
tripwire deflection on emergency submissions).

Kill table:
  * K1 (`test_db_connection_failure_all_four_routes_return_seated_only_503`):
    Returning `_unavailable(guidance, ...)` when `_conn()` raises
    `psycopg.OperationalError` leaks `ASK_DRAFTS["N-5"]`, `DEFLECTION_SAYS`,
    `(demo)`, `ROW_14`, `NOT_SEATED`, `DRAFT_MARK`, and `/ask/report` form.
  * K2 (`test_mid_query_failure_before_fictional_succeeds_returns_seated_only_503`):
    Setting `is_synthetic = True` before `fictional()` returns `True`, or
    evaluating `guidance = _guidance()` before `fictional()` and passing it
    to `_unavailable()` when `set_config` or `fictional()` raises
    `psycopg.Error`, leaks unseated prose and `(demo)`.
  * K3 (`test_real_campus_close_error_after_fictional_false_returns_seated_only_503`):
    Setting `is_synthetic = True` even when `fictional()` returns `False`
    leaks unseated prose when `conn.close()` raises `psycopg.Error`.
  * K4 (`test_proven_fictional_mid_request_db_error_keeps_fictional_503_and_deflection`):
    Unconditionally returning `_unavailable_seated()` even after
    `fictional()` returned `True` breaks mid-request outage deflection on a
    proven fictional campus.
  * K5 (`test_non_boolean_fictional_return_fails_closed`):
    Using truthiness (`not fictional(...)`) instead of strict `is not True`
    would admit non-boolean truthy values as synthetic.
  * K6 (`test_real_campus_normal_path_still_returns_404_not_here`):
    Regressing the normal `synthetic=false` path on any of the four routes.

All data, campuses, tokens, and words here are fictional.
"""
from __future__ import annotations

import contextlib
import html
import os
import pathlib
import re
import sys
import unittest
from html.parser import HTMLParser
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from packages.spine import record_requests, ride_back  # noqa: E402
from packages.spine.api import app as api_app  # noqa: E402
from packages.spine.api import ask_door, receipt_door  # noqa: E402
from packages.spine.intake.tripwire import tripwire_hit  # noqa: E402

TENANT = "00000000-0000-4000-8000-000000002621"
VALID_TOKEN = "A" * record_requests.TOKEN_LENGTH
SHORT_TOKEN = "short"
CALM_WORDS = "What does the fictional campus hold about me at Loop Hall?"
EMERGENCY_WORDS = "Why was I not told about the gas leak in Hall C last week?"


class _PageStructure(HTMLParser):
    """Parse `<title>`, `<h1>` count, and top-level `<body>` elements."""

    VOID = frozenset({"meta", "input", "br", "img", "hr", "link"})

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.title: str | None = None
        self.h1_count = 0
        self.elements: list[tuple[str, str]] = []
        self._in_title = False
        self._in_body = False
        self._depth = 0
        self._current: list[list[str]] = []

    def handle_starttag(self, tag: str, attrs) -> None:
        if tag == "h1":
            self.h1_count += 1
        if tag == "title":
            self._in_title = True
            self.title = ""
        elif tag == "body":
            self._in_body = True
        elif self._in_body:
            if self._depth == 0:
                self._current.append([tag, ""])
            if tag not in self.VOID:
                self._depth += 1

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self._in_title = False
        elif tag == "body":
            self._in_body = False
        elif self._in_body and tag not in self.VOID:
            self._depth -= 1

    def handle_data(self, data: str) -> None:
        if self._in_title and self.title is not None:
            self.title += data
        elif self._in_body and self._depth > 0 and self._current:
            self._current[-1][1] += data

    def parse_html(self, markup: str) -> "_PageStructure":
        self.feed(markup)
        self.close()
        self.elements = [(tag, text) for tag, text in self._current]
        return self


def _unseated_forbidden_strings() -> dict[str, str]:
    """Every unseated DRAFT string and marker that MUST NOT appear before `synthetic=true`."""
    forbidden: dict[str, str] = {
        "NOT_SEATED": receipt_door.NOT_SEATED,
        "DRAFT_MARK": ride_back.DRAFT_MARK,
        "DEFLECTION_HEADING": receipt_door.DEFLECTION_HEADING,
        "ROW_14": ask_door.ROW_14,
        "CONTROL": ask_door.CONTROL,
        "DEMO_TAG": "(demo)",
        "REPORT_ACTION": "/ask/report",
        "FORM_TAG": "<form",
        "SCRIPT_TAG": "<script",
    }
    for key, text in ask_door.ASK_DRAFTS.items():
        forbidden[f"ASK_DRAFTS[{key}]"] = text
    for idx, text in enumerate(receipt_door.DEFLECTION_SAYS):
        forbidden[f"DEFLECTION_SAYS[{idx}]"] = text
    for key, slots in ask_door.SLOTS.items():
        for idx, slot in enumerate(slots):
            forbidden[f"SLOTS[{key}][{idx}]"] = slot
    for name in ("REPORT_SENT", "REPORT_QUEUED", "RECEIPT_SAID",
                 "RECEIPT_LABEL", "REPORT_REFUSED"):
        forbidden[name] = getattr(ask_door, name)
    return forbidden


class AskDoorOutageSeatedTest(unittest.TestCase):
    maxDiff = None

    @classmethod
    def setUpClass(cls) -> None:
        cls.client = TestClient(api_app.app, raise_server_exceptions=False)

    @classmethod
    def tearDownClass(cls) -> None:
        cls.client.close()

    def setUp(self) -> None:
        self.assertFalse(tripwire_hit(CALM_WORDS), "fixture: calm words tripped wire")
        self.assertTrue(tripwire_hit(EMERGENCY_WORDS), "fixture: emergency words did not trip wire")
        env = mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT})
        env.start()
        self.addCleanup(env.stop)

    def _send(self, method: str, path: str, words: str | None = None):
        self.client.cookies.clear()
        if words is None:
            return self.client.request(method, path, follow_redirects=False)
        return self.client.request(method, path, data={"words": words},
                                   follow_redirects=False)

    def _assert_seated_only_503(self, resp, label: str) -> None:
        """Verify HTTP 503 carries ONLY seated strings, intact heading hierarchy,
        all six DoorPolicy headers, and ZERO unseated DRAFT prose or demo numbers."""
        self.assertEqual(resp.status_code, 503, label)
        self.assertEqual(resp.headers.get("content-type"),
                         "text/html; charset=utf-8", label)
        self.assertEqual(
            {k: resp.headers.get(k) for k in ask_door.HEADERS},
            dict(ask_door.HEADERS),
            f"{label}: missing or altered DoorPolicy security headers",
        )
        self.assertEqual(resp.headers.get("cache-control"), "no-store", label)
        self.assertTrue(resp.text.startswith("<!doctype html>"), label)

        parsed = _PageStructure().parse_html(resp.text)
        self.assertEqual(parsed.h1_count, 1, f"{label}: must have exactly one <h1>")
        self.assertEqual(
            parsed.elements,
            [("p", ride_back.SAFETY), ("h1", receipt_door.UNAVAILABLE)],
            f"{label}: body elements must be ONLY seated SAFETY + UNAVAILABLE",
        )
        self.assertEqual(
            parsed.title, receipt_door.UNAVAILABLE,
            f"{label}: <title> must match the sole <h1>",
        )

        raw = resp.text
        decoded = html.unescape(raw)
        self.assertNotIn("draft", decoded.lower(),
                         f"{label}: word 'draft' leaked onto seated 503 page")
        leaked = [
            name for name, needle in _unseated_forbidden_strings().items()
            if needle in raw or needle in decoded
        ]
        self.assertEqual(leaked, [],
                         f"{label}: unseated strings leaked onto 503 page: {leaked}")

    def _all_route_probes(self) -> tuple[tuple[str, str, str, str | None], ...]:
        return (
            ("GET /ask", "GET", "/ask", None),
            ("GET /ask/", "GET", "/ask/", None),
            ("POST /ask (calm)", "POST", "/ask", CALM_WORDS),
            ("POST /ask (emergency)", "POST", "/ask", EMERGENCY_WORDS),
            ("POST /ask (empty)", "POST", "/ask", ""),
            ("GET /ask/{valid_token}", "GET", f"/ask/{VALID_TOKEN}", None),
            ("GET /ask/{short_token}", "GET", f"/ask/{SHORT_TOKEN}", None),
            ("GET /ask/{short_token}/", "GET", f"/ask/{SHORT_TOKEN}/", None),
            ("POST /ask/report (calm)", "POST", "/ask/report", CALM_WORDS),
            ("POST /ask/report (emergency)", "POST", "/ask/report", EMERGENCY_WORDS),
            ("POST /ask/report (empty)", "POST", "/ask/report", ""),
        )

    def test_db_connection_failure_all_four_routes_return_seated_only_503(self):
        """K1: when DB connection fails before `fictional()` runs, all 4 `/ask`
        routes (calm & emergency) return byte-identical seated-only HTTP 503."""
        bodies: set[bytes] = set()
        with mock.patch.object(
            ask_door, "_conn",
            side_effect=psycopg.OperationalError("fictional db unreachable"),
        ):
            for label, method, path, words in self._all_route_probes():
                with self.subTest(probe=label):
                    resp = self._send(method, path, words)
                    self._assert_seated_only_503(resp, label)
                    bodies.add(resp.content)
        self.assertEqual(
            len(bodies), 1,
            "all 4 routes must answer identical seated-only 503 bytes during DB outage",
        )

    def test_mid_query_failure_before_fictional_succeeds_returns_seated_only_503(self):
        """K2: when DB connects but `set_config` or `fictional()` raises any
        `psycopg.Error` before `synthetic=true` is proven, all 4 routes return
        seated-only HTTP 503 with zero unseated prose or demo number."""
        @contextlib.contextmanager
        def _stub_conn(_tenant_id: str):
            yield mock.MagicMock(name="conn")

        for exc_cls in (psycopg.OperationalError, psycopg.InterfaceError,
                        psycopg.DatabaseError):
            with (
                mock.patch.object(ask_door, "_conn", _stub_conn),
                mock.patch.object(
                    record_requests, "fictional",
                    side_effect=exc_cls("fictional campus read fault"),
                ),
            ):
                for label, method, path, words in self._all_route_probes():
                    sub = f"{exc_cls.__name__} / {label}"
                    with self.subTest(probe=sub):
                        resp = self._send(method, path, words)
                        self._assert_seated_only_503(resp, sub)

        # Also test failure inside _conn during set_config (after psycopg.connect).
        fake_conn = mock.MagicMock(name="set_config_fail_conn")
        fake_cur = fake_conn.cursor.return_value.__enter__.return_value
        fake_cur.execute.side_effect = psycopg.OperationalError("set_config failed")
        with (
            mock.patch.dict(os.environ, {"SPINE_DATABASE_URL": "postgresql://fictional"}),
            mock.patch.object(psycopg, "connect", return_value=fake_conn),
        ):
            for label, method, path, words in (
                ("GET /ask", "GET", "/ask", None),
                ("POST /ask (emergency)", "POST", "/ask", EMERGENCY_WORDS),
                ("GET /ask/{token}", "GET", f"/ask/{VALID_TOKEN}", None),
                ("POST /ask/report (emergency)", "POST", "/ask/report", EMERGENCY_WORDS),
            ):
                with self.subTest(probe=f"set_config / {label}"):
                    resp = self._send(method, path, words)
                    self._assert_seated_only_503(resp, f"set_config / {label}")

    def test_real_campus_close_error_after_fictional_false_returns_seated_only_503(self):
        """K3: on a real campus (`fictional()` returns False), if `conn.close()`
        raises `psycopg.Error` while exiting `_conn`, `is_synthetic` is still
        False so the 503 stays strictly seated-only."""
        @contextlib.contextmanager
        def _close_fails_conn(_tenant_id: str):
            try:
                yield mock.MagicMock(name="real_conn")
            finally:
                raise psycopg.OperationalError("fictional close failure")

        with (
            mock.patch.object(ask_door, "_conn", _close_fails_conn),
            mock.patch.object(record_requests, "fictional", return_value=False),
        ):
            for label, method, path, words in (
                ("GET /ask", "GET", "/ask", None),
                ("POST /ask (emergency)", "POST", "/ask", EMERGENCY_WORDS),
                ("GET /ask/{token}", "GET", f"/ask/{VALID_TOKEN}", None),
                ("POST /ask/report (emergency)", "POST", "/ask/report", EMERGENCY_WORDS),
            ):
                with self.subTest(probe=label):
                    resp = self._send(method, path, words)
                    self._assert_seated_only_503(resp, label)

    def test_proven_fictional_mid_request_db_error_keeps_fictional_503_and_deflection(self):
        """K4: once `fictional()` HAS returned `True` in the request, a later DB
        failure still renders the proven-fictional `_unavailable(...)` page
        (including emergency deflection and control on `POST /ask`)."""
        @contextlib.contextmanager
        def _stub_conn(_tenant_id: str):
            yield mock.MagicMock(name="fictional_conn")

        with (
            mock.patch.object(ask_door, "_conn", _stub_conn),
            mock.patch.object(record_requests, "fictional", return_value=True),
        ):
            # POST /ask: file_request fails -> emergency keeps deflection + control
            with mock.patch.object(
                record_requests, "file_request",
                side_effect=psycopg.OperationalError("fictional write fault"),
            ):
                r_hit = self._send("POST", "/ask", EMERGENCY_WORDS)
                self.assertEqual(r_hit.status_code, 503)
                self.assertIn(ride_back.SAFETY, r_hit.text)
                self.assertIn(receipt_door.DEFLECTION_HEADING, r_hit.text)
                self.assertIn(receipt_door.UNAVAILABLE, r_hit.text)
                self.assertIn(ask_door.ROW_14, r_hit.text)
                self.assertIn(ask_door.CONTROL, r_hit.text)
                self.assertEqual(
                    [html.unescape(v) for v in
                     re.findall(r'name=words value="([^"]*)"', r_hit.text)],
                    [EMERGENCY_WORDS],
                )

                r_calm = self._send("POST", "/ask", CALM_WORDS)
                self.assertEqual(r_calm.status_code, 503)
                self.assertIn(ask_door.ASK_DRAFTS["N-5"], r_calm.text)
                self.assertIn(receipt_door.UNAVAILABLE, r_calm.text)
                self.assertIn(ask_door.ROW_14, r_calm.text)
                self.assertNotIn(receipt_door.DEFLECTION_HEADING, r_calm.text)
                self.assertNotIn("<form", r_calm.text)

            # GET /ask/{token}: her_state fails -> proven-fictional 503
            with mock.patch.object(
                record_requests, "her_state",
                side_effect=psycopg.OperationalError("fictional read fault"),
            ):
                r_tok = self._send("GET", f"/ask/{VALID_TOKEN}")
                self.assertEqual(r_tok.status_code, 503)
                self.assertIn(ask_door.ASK_DRAFTS["N-5"], r_tok.text)
                self.assertIn(receipt_door.UNAVAILABLE, r_tok.text)
                self.assertIn(ask_door.ROW_14, r_tok.text)

            # POST /ask/report: submit_report fails -> emergency keeps deflection, no form
            with mock.patch.object(
                api_app, "submit_report",
                side_effect=psycopg.OperationalError("fictional submit fault"),
            ):
                r_rep_hit = self._send("POST", "/ask/report", EMERGENCY_WORDS)
                self.assertEqual(r_rep_hit.status_code, 503)
                self.assertIn(receipt_door.DEFLECTION_HEADING, r_rep_hit.text)
                self.assertIn(receipt_door.UNAVAILABLE, r_rep_hit.text)
                self.assertIn(ask_door.ROW_14, r_rep_hit.text)
                self.assertNotIn("<form", r_rep_hit.text)

                r_rep_calm = self._send("POST", "/ask/report", CALM_WORDS)
                self.assertEqual(r_rep_calm.status_code, 503)
                self.assertIn(ask_door.ASK_DRAFTS["N-5"], r_rep_calm.text)
                self.assertIn(receipt_door.UNAVAILABLE, r_rep_calm.text)
                self.assertIn(ask_door.ROW_14, r_rep_calm.text)
                self.assertNotIn(receipt_door.DEFLECTION_HEADING, r_rep_calm.text)
                self.assertNotIn("<form", r_rep_calm.text)

    def test_non_boolean_fictional_return_fails_closed(self):
        """K5: a non-boolean truthy return from `fictional()` is never treated
        as proven `synthetic=true`."""
        @contextlib.contextmanager
        def _stub_conn(_tenant_id: str):
            yield mock.MagicMock(name="conn")

        with (
            mock.patch.object(ask_door, "_conn", _stub_conn),
            mock.patch.object(record_requests, "fictional", return_value="yes"),
        ):
            for label, method, path, words in (
                ("GET /ask", "GET", "/ask", None),
                ("POST /ask (emergency)", "POST", "/ask", EMERGENCY_WORDS),
                ("GET /ask/{token}", "GET", f"/ask/{VALID_TOKEN}", None),
                ("POST /ask/report (emergency)", "POST", "/ask/report", EMERGENCY_WORDS),
            ):
                with self.subTest(probe=label):
                    resp = self._send(method, path, words)
                    self.assertEqual(resp.status_code, 404, label)
                    self.assertEqual(resp.content, ask_door.not_here().body, label)

    def test_real_campus_normal_path_still_returns_404_not_here(self):
        """K6: with DB healthy on a non-fictional campus, all 4 routes keep
        returning 404 `not_here()` with zero unseated drafts."""
        @contextlib.contextmanager
        def _stub_conn(_tenant_id: str):
            yield mock.MagicMock(name="real_conn")

        expected = ask_door.not_here().body
        with (
            mock.patch.object(ask_door, "_conn", _stub_conn),
            mock.patch.object(record_requests, "fictional", return_value=False),
        ):
            for label, method, path, words in self._all_route_probes():
                with self.subTest(probe=label):
                    resp = self._send(method, path, words)
                    self.assertEqual(resp.status_code, 404, label)
                    self.assertEqual(resp.content, expected, label)


if __name__ == "__main__":
    unittest.main()
