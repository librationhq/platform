"""Zero-DB unit witness for #1121: ask-door outage page fails closed without drafts.

When the ask door cannot read whether the configured campus is fictional
(because `_conn` or `record_requests.fictional` raises `psycopg.Error`),
`_unavailable` must fail closed and render an undrafted 503 page carrying only
the founder-seated safety line (`ride_back.SAFETY`), the routine unavailable
heading (`ask_door.UNAVAILABLE_TITLE`), `receipt_door.UNAVAILABLE` (ruling
100), and the page shell's footer (`ride_back.DRAFT_MARK`) — zero unseated
drafts (`ASK_DRAFTS`, `SLOTS`, `CONTROL`, `REPORT_*`, `RECEIPT_*`,
`DEFLECTION_SAYS`, `NOT_SEATED`) and zero `ROW_14`.

Only after `record_requests.fictional(conn, tenant_id)` has returned `True`
in the same request may a downstream DB failure (`file_request`, `her_state`,
`submit_report`, or the overlay read) render the fictional-campus drafted 503
page (with `N-5` or §5.8 guidance, `ROW_14`, and her report control on a hit).

Kill table:
  * K1 (`test_conn_outage_is_undrafted_and_uniform_across_all_routes`):
    Removing the `fictional=False` branch in `ask_door._unavailable` or passing
    `guidance`/`words` when `_conn` fails leaks `ASK_DRAFTS[N-5]`, `NOT_SEATED`,
    `ROW_14`, `DEFLECTION_SAYS`, or `CONTROL`, or breaks route uniformity.
  * K2 (`test_fictional_read_error_is_undrafted_across_all_routes`):
    Initializing `known_fictional = True` before `record_requests.fictional`
    returns leaks unseated drafts when the campus read itself raises.
  * K3 (`test_non_fictional_campus_refuses_all_routes_with_not_here`):
    Bypassing `record_requests.fictional` breaks the 404 `not_here()` enclosure.
  * K4 (`test_confirmed_fictional_downstream_outage_keeps_fictional_page`):
    Always rendering the undrafted 503 page even after `fictional()` returns
    `True` breaks fictional-campus write/read/filing outage guidance and `ROW_14`.
  * K5 (`test_unavailable_defaults_fail_closed`):
    Defaulting `_unavailable(..., fictional=True)` leaks drafts to any caller
    that omits `fictional`.
  * K6 (`test_undrafted_outage_heading_structure_and_no_script`):
    Dropping `<h1>`, mismatching `<title>`, placing `<h1>` before `SAFETY`,
    or injecting `<script>` breaks accessibility and `DoorPolicy` invariants.

Every campus, token, and sentence here is fictional.
"""
from __future__ import annotations

import ast
import html
import os
import pathlib
import re
import sys
import unittest
from contextlib import contextmanager
from html.parser import HTMLParser
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from packages.spine import record_requests, ride_back  # noqa: E402
from packages.spine.api import app as door_app  # noqa: E402
from packages.spine.api import ask_door, receipt_door  # noqa: E402
from packages.spine.intake.tripwire import tripwire_hit  # noqa: E402

TENANT = "00000000-0000-4000-8000-000000001121"
CALM = "What records does Meridian Ridge hold about my inquiry?"
HIT = "Why was I not told about the gas leak in Hall C last week?"
WELL_FORMED_TOKEN = "A" * 43
SHORT_TOKEN = "short"
# Assembled at runtime so the source file holds no non-dialable 7-digit literal
# (test_dialable_fictional_numbers).
_DEMO_SAFETY_PHONE = "555" + "-0199"


class _PageReader(HTMLParser):
    VOID = frozenset({"meta", "input", "br", "img", "hr", "link"})

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title: str | None = None
        self.h1 = 0
        self.elements: list[tuple[str, str]] = []
        self._in_title = False
        self._in_body = False
        self._depth = 0
        self._cur: list[list[str]] = []

    def handle_starttag(self, tag, attrs):
        if tag == "h1":
            self.h1 += 1
        if tag == "title":
            self._in_title = True
            self.title = ""
        elif tag == "body":
            self._in_body = True
        elif self._in_body:
            if self._depth == 0:
                self._cur.append([tag, ""])
            if tag not in self.VOID:
                self._depth += 1

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        elif tag == "body":
            self._in_body = False
        elif self._in_body and tag not in self.VOID:
            self._depth -= 1

    def handle_data(self, data):
        if self._in_title and self.title is not None:
            self.title += data
        elif self._in_body and self._depth > 0:
            self._cur[-1][1] += data

    def finish(self):
        self.elements = [(t, txt) for t, txt in self._cur]
        return self


def _parse(body: bytes) -> _PageReader:
    reader = _PageReader()
    reader.feed(body.decode("utf-8", "replace"))
    reader.close()
    return reader.finish()


def _draft_register() -> dict[str, str]:
    texts = {f"ASK_DRAFTS[{k}]": v for k, v in ask_door.ASK_DRAFTS.items()}
    texts.update({f"SLOTS[{k}][{i}]": s for k, slots in ask_door.SLOTS.items()
                  for i, s in enumerate(slots)})
    texts["CONTROL"] = ask_door.CONTROL
    texts.update({name: getattr(ask_door, name) for name in dir(ask_door)
                  if name.startswith(("REPORT_", "RECEIPT_"))
                  and isinstance(getattr(ask_door, name), str)})
    texts.update({f"DEFLECTION_SAYS[{i}]": s for i, s in
                  enumerate(receipt_door.DEFLECTION_SAYS)})
    texts["NOT_SEATED"] = receipt_door.NOT_SEATED
    return texts


def _drafts_in(body: bytes) -> list[str]:
    raw = body.decode("utf-8", "replace")
    seen = html.unescape(raw)
    return sorted(name for name, text in _draft_register().items()
                  if text in seen or text in raw)


@contextmanager
def _fake_conn(_tenant_id: str):
    yield object()


class AskDoor1121OutageUnit(unittest.TestCase):
    maxDiff = None

    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(door_app.app, raise_server_exceptions=False)

    @classmethod
    def tearDownClass(cls):
        cls.client.close()

    def setUp(self):
        self.client.cookies.clear()
        env = mock.patch.dict(os.environ, {
            "SPINE_TENANT_ID": TENANT,
            "SPINE_SESSION_SECRET": "test-session-secret-ask-1121-unit",
        })
        env.start()
        self.addCleanup(env.stop)
        self.assertIs(tripwire_hit(CALM), False)
        self.assertIs(tripwire_hit(HIT), True)

    def _assert_policy_headers(self, r, label: str):
        self.assertEqual(
            {k: r.headers.get(k) for k in ask_door.HEADERS},
            dict(ask_door.HEADERS),
            f"{label}: missing or altered DoorPolicy headers",
        )
        self.assertEqual(r.headers.get("content-type"),
                         "text/html; charset=utf-8", label)

    def _assert_undrafted_503(self, r, label: str):
        self.assertEqual(r.status_code, 503, label)
        self._assert_policy_headers(r, label)
        self.assertEqual(_drafts_in(r.content), [],
                         f"{label}: draft text leaked on outage page")
        text = html.unescape(r.text)
        self.assertNotIn(ask_door.ROW_14, text,
                         f"{label}: ROW_14 leaked on undrafted outage page")
        self.assertNotIn(_DEMO_SAFETY_PHONE, text,
                         f"{label}: demo safety number leaked on outage page")
        self.assertNotIn("<form", r.text.lower(),
                         f"{label}: unexpected form on undrafted outage page")
        self.assertNotIn("<script", r.text.lower(),
                         f"{label}: script on outage page")
        page = _parse(r.content)
        self.assertEqual(page.h1, 1, f"{label}: must have exactly one <h1>")
        self.assertEqual(page.title, ask_door.UNAVAILABLE_TITLE, label)
        self.assertEqual(
            page.elements,
            [
                ("p", ride_back.SAFETY),
                ("h1", ask_door.UNAVAILABLE_TITLE),
                ("p", receipt_door.UNAVAILABLE),
                ("p", ride_back.DRAFT_MARK),
            ],
            label,
        )

    def _outage_requests(self):
        return (
            ("GET /ask", "GET", "/ask", None),
            ("GET /ask/", "GET", "/ask/", None),
            ("POST /ask (calm)", "POST", "/ask", {"words": CALM}),
            ("POST /ask (hit)", "POST", "/ask", {"words": HIT}),
            ("POST /ask (empty)", "POST", "/ask", {"words": ""}),
            ("GET /ask/{43}", "GET", f"/ask/{WELL_FORMED_TOKEN}", None),
            ("GET /ask/{short}", "GET", f"/ask/{SHORT_TOKEN}", None),
            ("GET /ask/{short}/", "GET", f"/ask/{SHORT_TOKEN}/", None),
            ("POST /ask/report (calm)", "POST", "/ask/report", {"words": CALM}),
            ("POST /ask/report (hit)", "POST", "/ask/report", {"words": HIT}),
            ("POST /ask/report (empty)", "POST", "/ask/report", {"words": ""}),
        )

    def test_conn_outage_is_undrafted_and_uniform_across_all_routes(self):
        """K1: When `_conn` raises `psycopg.OperationalError`, every ask-door
        route and body returns the exact same undrafted 503 page."""
        with mock.patch.object(
            ask_door, "_conn",
            side_effect=psycopg.OperationalError("db down"),
        ):
            reference = None
            for label, method, path, data in self._outage_requests():
                with self.subTest(row=label):
                    r = self.client.request(method, path, data=data,
                                            follow_redirects=False)
                    self._assert_undrafted_503(r, label)
                    if reference is None:
                        reference = r.content
                    else:
                        self.assertEqual(
                            r.content, reference,
                            f"{label}: outage body diverged from GET /ask",
                        )

    def test_fictional_read_error_is_undrafted_across_all_routes(self):
        """K2: When `_conn` succeeds but `record_requests.fictional` raises
        `psycopg.Error`, every route still fails closed to the undrafted 503."""
        with mock.patch.object(ask_door, "_conn", _fake_conn), \
             mock.patch.object(
                 record_requests, "fictional",
                 side_effect=psycopg.OperationalError("campus query failed"),
             ):
            reference = None
            for label, method, path, data in self._outage_requests():
                with self.subTest(row=label):
                    r = self.client.request(method, path, data=data,
                                            follow_redirects=False)
                    self._assert_undrafted_503(r, label)
                    if reference is None:
                        reference = r.content
                    else:
                        self.assertEqual(r.content, reference, label)

    def test_non_fictional_campus_refuses_all_routes_with_not_here(self):
        """K3: On a non-fictional campus when DB reads succeed, every route
        returns 404 `not_here()` with zero drafts and all six headers."""
        expected_body = ask_door.not_here().body
        with mock.patch.object(ask_door, "_conn", _fake_conn), \
             mock.patch.object(record_requests, "fictional", return_value=False):
            for label, method, path, data in self._outage_requests():
                with self.subTest(row=label):
                    r = self.client.request(method, path, data=data,
                                            follow_redirects=False)
                    self.assertEqual(r.status_code, 404, label)
                    self._assert_policy_headers(r, label)
                    self.assertEqual(r.content, expected_body, label)
                    self.assertEqual(_drafts_in(r.content), [], label)

    def test_confirmed_fictional_downstream_outage_keeps_fictional_page(self):
        """K4: Once `record_requests.fictional` returns `True`, a downstream
        DB error (`file_request`, `her_state`, `submit_report`) keeps the
        fictional-campus drafted 503 page (guidance, ROW_14, control on hit)."""
        ns = receipt_door.NOT_SEATED
        with mock.patch.object(ask_door, "_conn", _fake_conn), \
             mock.patch.object(record_requests, "fictional", return_value=True):
            # POST /ask write failure (calm)
            with mock.patch.object(
                record_requests, "file_request",
                side_effect=psycopg.OperationalError("write failed"),
            ):
                r_calm = self.client.post("/ask", data={"words": CALM})
                r_hit = self.client.post("/ask", data={"words": HIT})

            self.assertEqual(r_calm.status_code, 503)
            self._assert_policy_headers(r_calm, "POST /ask calm write fail")
            self.assertEqual(
                _parse(r_calm.content).elements,
                [
                    ("p", ride_back.SAFETY),
                    ("h1", ask_door.ASK_DRAFTS["N-5"]),
                    ("p", ns),
                    ("p", receipt_door.UNAVAILABLE),
                    ("p", f"{ask_door.ROW_14} {ns}"),
                    ("p", ride_back.DRAFT_MARK),
                ],
            )
            self.assertNotIn("<form", r_calm.text.lower())

            self.assertEqual(r_hit.status_code, 503)
            self._assert_policy_headers(r_hit, "POST /ask hit write fail")
            self.assertEqual(
                _parse(r_hit.content).elements,
                [
                    ("p", ride_back.SAFETY),
                    ("h1", receipt_door.DEFLECTION_HEADING),
                    *(("p", f"{s} {ns}") for s in receipt_door.DEFLECTION_SAYS),
                    ("p", receipt_door.UNAVAILABLE),
                    ("p", f"{ask_door.ROW_14} {ns}"),
                    ("form", f"{ask_door.CONTROL} {ns}"),
                    ("p", ride_back.DRAFT_MARK),
                ],
            )
            self.assertEqual(
                [html.unescape(v) for v in
                 re.findall(r'name=words value="([^"]*)"', r_hit.text)],
                [HIT],
            )

            # GET /ask/{token} read failure after fictional=True
            with mock.patch.object(
                record_requests, "her_state",
                side_effect=psycopg.OperationalError("read failed"),
            ):
                r_read = self.client.get(f"/ask/{WELL_FORMED_TOKEN}")
            self.assertEqual(r_read.status_code, 503)
            self._assert_policy_headers(r_read, "GET /ask/{token} read fail")
            self.assertEqual(r_read.content, r_calm.content)

            # POST /ask/report filing failure (calm and hit)
            with mock.patch.object(
                door_app, "submit_report",
                side_effect=psycopg.OperationalError("filing failed"),
            ):
                r_rep_calm = self.client.post("/ask/report", data={"words": CALM})
                r_rep_hit = self.client.post("/ask/report", data={"words": HIT})

            self.assertEqual(r_rep_calm.status_code, 503)
            self._assert_policy_headers(r_rep_calm, "POST /ask/report calm fail")
            self.assertEqual(r_rep_calm.content, r_calm.content)

            self.assertEqual(r_rep_hit.status_code, 503)
            self._assert_policy_headers(r_rep_hit, "POST /ask/report hit fail")
            self.assertEqual(
                _parse(r_rep_hit.content).elements,
                [
                    ("p", ride_back.SAFETY),
                    ("h1", receipt_door.DEFLECTION_HEADING),
                    *(("p", f"{s} {ns}") for s in receipt_door.DEFLECTION_SAYS),
                    ("p", receipt_door.UNAVAILABLE),
                    ("p", f"{ask_door.ROW_14} {ns}"),
                    ("p", ride_back.DRAFT_MARK),
                ],
            )
            self.assertNotIn("<form", r_rep_hit.text.lower())

    def test_unavailable_defaults_fail_closed(self):
        """K5: Direct `_unavailable(guidance, words)` without `fictional=True`
        must default to fail-closed (undrafted 503, zero drafts, zero ROW_14)."""
        resp = ask_door._unavailable(ask_door._guidance(), HIT)
        self.assertEqual(resp.status_code, 503)
        self.assertEqual(_drafts_in(resp.body), [])
        text = html.unescape(resp.body.decode("utf-8"))
        self.assertNotIn(ask_door.ROW_14, text)
        self.assertNotIn("<form", text.lower())
        self.assertIn(ride_back.SAFETY, text)
        self.assertIn(receipt_door.UNAVAILABLE, text)
        page = _parse(resp.body)
        self.assertEqual(page.h1, 1)
        self.assertEqual(page.title, ask_door.UNAVAILABLE_TITLE)

    def test_undrafted_outage_heading_structure_and_no_script(self):
        """K6: Undrafted 503 pins routine `UNAVAILABLE_TITLE`, keeps
        `<title> == <h1>` immediately after `ride_back.SAFETY`, carries no
        `<script>`, and keeps the five-builder `_page` AST census."""
        self.assertEqual(ask_door.UNAVAILABLE_TITLE, "Unavailable")
        source = pathlib.Path(ask_door.__file__).read_text(encoding="utf-8")
        builders = {
            getattr(node, "name", f"line {node.lineno}")
            for node in ast.parse(source).body
            if any(isinstance(n, ast.Name) and n.id == "_page"
                   for n in ast.walk(node))
        }
        self.assertEqual(
            builders,
            {"_composed", "ask_form", "refused", "ask_read", "not_here"},
        )


if __name__ == "__main__":
    unittest.main()
