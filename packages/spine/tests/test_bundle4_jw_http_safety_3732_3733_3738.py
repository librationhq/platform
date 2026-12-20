"""Regression witnesses for Bundle 4 (#3732, #3733, #3738).

Covers Floor-1 §5.1a(i) & §5.8 external-HTTP member-door parity:
  * #3733: `POST /ask` and `POST /ask/report` enforce
    `application/x-www-form-urlencoded` (optional `charset=utf-8`, HTTP 415),
    strict UTF-8 decoding (HTTP 400 on Latin-1 / invalid percent-encoding such
    as `violaci%F3n`, `agresi%F3n`, `explosi%F3n`), and reject duplicate `words=`
    HPP fields (HTTP 422), while valid UTF-8 Spanish crisis reports still
    reach §5.8 deflection.
  * #3732: `POST /r/{receipt}` (and `POST /ask`, `POST /ask/report`) return
    `receipt_door.browser_error_page(...)` HTML carrying the seated `tel:911`
    line for `Accept: text/html` browsers on `400`/`415`/`422`, while keeping
    JSON for non-browser `Accept` values.
  * #3738: `/ask*` is no longer excluded from `_wants_member_error_page()`, so
    `404`/`405`/`500` render `receipt_door.browser_error_page(...)` HTML with
    the seated `tel:911` line (and all six `ask_door.HEADERS` under `/ask*`)
    for `Accept: text/html` browsers, while preserving JSON/plain-text for
    non-browser callers and machine prefixes.

All data is fictional; no live database is required.
"""
from __future__ import annotations

import os
import unittest
from contextlib import contextmanager
from pathlib import Path
from unittest import mock

from fastapi.testclient import TestClient
import psycopg
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.routing import Mount

from packages.spine import record_requests
from packages.spine.api import app as api
from packages.spine.api import ask_door, receipt_door
from packages.spine.intake.tripwire import tripwire_hit

FICTIONAL_TENANT = "00000000-0000-4000-8000-000000003733"
FICTIONAL_REQUEST_ID = "00000000-0000-4000-8000-000000003738"
FICTIONAL_REPORT_ID = "00000000-0000-4000-8000-000000003732"
FICTIONAL_TOKEN = "A" * 43

HTML_ACCEPT = "text/html,application/xhtml+xml;q=0.9"
JSON_ACCEPT = "application/json"
FORM_CT = "application/x-www-form-urlencoded"
FORM_CT_UTF8 = 'APPLICATION/X-WWW-FORM-URLENCODED; charset="UTF-8"'


@contextmanager
def _fake_conn(_tenant_id: str):
    yield object()


def _clean_env():
    return mock.patch.dict(
        os.environ,
        {
            "SPINE_TENANT_ID": FICTIONAL_TENANT,
            "SPINE_PAGE_BASE_URL": "https://campus.example.edu",
        },
    )


class Bundle4HttpSafetyTests(unittest.TestCase):
    def setUp(self) -> None:
        self.client = TestClient(api.app, raise_server_exceptions=False)
        self.addCleanup(self.client.close)

    def _assert_ask_headers(self, headers) -> None:
        self.assertEqual(
            {k: headers.get(k) for k in ask_door.HEADERS},
            dict(ask_door.HEADERS),
        )

    def _assert_page_headers(self, headers) -> None:
        self.assertEqual(
            {k: headers.get(k) for k in api._PAGE_HEADERS},
            dict(api._PAGE_HEADERS),
        )

    def _assert_html_911(self, resp, expected_status: int, *, ask: bool) -> None:
        self.assertEqual(resp.status_code, expected_status, resp.text)
        self.assertTrue(
            resp.headers.get("content-type", "").startswith("text/html"),
            f"expected text/html, got {resp.headers.get('content-type')!r}: {resp.text!r}",
        )
        self.assertIn('call <a href="tel:911">911</a>', resp.text)
        if ask:
            self._assert_ask_headers(resp.headers)
        else:
            self._assert_page_headers(resp.headers)

    def _assert_json_error(self, resp, expected_status: int, *, ask: bool) -> None:
        self.assertEqual(resp.status_code, expected_status, resp.text)
        self.assertTrue(
            resp.headers.get("content-type", "").startswith("application/json"),
            f"expected application/json, got {resp.headers.get('content-type')!r}: {resp.text!r}",
        )
        body = resp.json()
        self.assertIsInstance(body.get("detail"), str)
        self.assertTrue(body["detail"])
        if ask:
            self._assert_ask_headers(resp.headers)
        else:
            self._assert_page_headers(resp.headers)

    # ── #3733 (+ #3732 browser parity on /ask and /ask/report) ──────────────

    def test_ask_doors_reject_wrong_content_type_with_415(self) -> None:
        bad_types = (
            ("text_plain", "text/plain"),
            ("application_json", "application/json"),
            ("multipart", "multipart/form-data; boundary=fictional"),
            ("latin1_charset", "application/x-www-form-urlencoded; charset=latin-1"),
            ("missing", None),
        )
        for path in ("/ask", "/ask/report"):
            for label, ct in bad_types:
                for accept, is_html in ((HTML_ACCEPT, True), (JSON_ACCEPT, False)):
                    headers = {"Accept": accept}
                    if ct is not None:
                        headers["Content-Type"] = ct
                    with self.subTest(path=path, ct=label, accept=accept):
                        with (
                            _clean_env(),
                            mock.patch.object(ask_door, "_require_fictional", return_value=None),
                            mock.patch.object(ask_door, "_file") as file_mock,
                            mock.patch.object(ask_door, "_report") as report_mock,
                        ):
                            resp = self.client.post(
                                path,
                                content=b"words=active+shooter",
                                headers=headers,
                            )
                        if is_html:
                            self._assert_html_911(resp, 415, ask=True)
                        else:
                            self._assert_json_error(resp, 415, ask=True)
                        file_mock.assert_not_called()
                        report_mock.assert_not_called()

    def test_ask_doors_reject_invalid_utf8_and_latin1_with_400(self) -> None:
        bad_bodies = (
            ("latin1_violacion", b"words=violaci%F3n"),
            ("latin1_agresion", b"words=agresi%F3n+sexual"),
            ("latin1_explosion", b"words=explosi%F3n"),
            ("raw_invalid_utf8", b"words=\xff\xfe"),
        )
        for path in ("/ask", "/ask/report"):
            for label, raw_body in bad_bodies:
                for accept, is_html in ((HTML_ACCEPT, True), (JSON_ACCEPT, False)):
                    with self.subTest(path=path, body=label, accept=accept):
                        with (
                            _clean_env(),
                            mock.patch.object(ask_door, "_require_fictional", return_value=None),
                            mock.patch.object(ask_door, "_file") as file_mock,
                            mock.patch.object(ask_door, "_report") as report_mock,
                        ):
                            resp = self.client.post(
                                path,
                                content=raw_body,
                                headers={"Content-Type": FORM_CT, "Accept": accept},
                            )
                        if is_html:
                            self._assert_html_911(resp, 400, ask=True)
                        else:
                            self._assert_json_error(resp, 400, ask=True)
                        file_mock.assert_not_called()
                        report_mock.assert_not_called()

    def test_ask_doors_reject_duplicate_words_hpp_with_422(self) -> None:
        dup_bodies = (
            ("two_values", b"words=calm+question&words=gas+leak"),
            ("blank_then_value", b"words=&words=gas+leak"),
            ("value_then_blank", b"words=calm+question&words="),
        )
        for path in ("/ask", "/ask/report"):
            for label, raw_body in dup_bodies:
                for accept, is_html in ((HTML_ACCEPT, True), (JSON_ACCEPT, False)):
                    with self.subTest(path=path, body=label, accept=accept):
                        with (
                            _clean_env(),
                            mock.patch.object(ask_door, "_require_fictional", return_value=None),
                            mock.patch.object(ask_door, "_file") as file_mock,
                            mock.patch.object(ask_door, "_report") as report_mock,
                        ):
                            resp = self.client.post(
                                path,
                                content=raw_body,
                                headers={"Content-Type": FORM_CT, "Accept": accept},
                            )
                        if is_html:
                            self._assert_html_911(resp, 422, ask=True)
                        else:
                            self._assert_json_error(resp, 422, ask=True)
                        file_mock.assert_not_called()
                        report_mock.assert_not_called()

    def test_ask_doors_valid_utf8_spanish_crisis_still_deflects_911(self) -> None:
        phrases = (
            ("violacion", "violación", b"words=violaci%C3%B3n"),
            ("agresion_sexual", "agresión sexual", b"words=agresi%C3%B3n+sexual"),
            ("explosion", "explosión", b"words=explosi%C3%B3n"),
        )
        for label, text, raw_body in phrases:
            self.assertTrue(tripwire_hit(text), f"fixture must trip wire: {text!r}")
            for ct in (FORM_CT, FORM_CT_UTF8):
                with self.subTest(route="/ask", phrase=label, ct=ct):
                    with (
                        _clean_env(),
                        mock.patch.object(ask_door, "_conn", _fake_conn),
                        mock.patch.object(record_requests, "fictional", return_value=True),
                        mock.patch.object(
                            record_requests,
                            "file_request",
                            return_value=(FICTIONAL_TOKEN, FICTIONAL_REQUEST_ID),
                        ),
                        mock.patch.object(record_requests, "ref", return_value="REQ-3733"),
                    ):
                        resp = self.client.post(
                            "/ask",
                            content=raw_body,
                            headers={"Content-Type": ct, "Accept": HTML_ACCEPT},
                        )
                    self.assertEqual(resp.status_code, 200, resp.text)
                    self.assertIn(receipt_door.DEFLECTION_HEADING, resp.text)
                    self.assertIn("911", resp.text)
                    self._assert_ask_headers(resp.headers)

                with self.subTest(route="/ask/report", phrase=label, ct=ct):
                    with (
                        _clean_env(),
                        mock.patch.object(ask_door, "_conn", _fake_conn),
                        mock.patch.object(record_requests, "fictional", return_value=True),
                        mock.patch.object(
                            api,
                            "submit_report",
                            return_value={
                                "disposition": "overflowed",
                                "card_id": None,
                                "report_id": FICTIONAL_REPORT_ID,
                            },
                        ),
                    ):
                        resp = self.client.post(
                            "/ask/report",
                            content=raw_body,
                            headers={"Content-Type": ct, "Accept": HTML_ACCEPT},
                        )
                    self.assertEqual(resp.status_code, 200, resp.text)
                    self.assertIn(receipt_door.DEFLECTION_HEADING, resp.text)
                    self.assertIn("911", resp.text)
                    self._assert_ask_headers(resp.headers)

    # ── #3732 (POST /r/{receipt} 415/400/422 HTML+911 for browsers) ─────────

    def test_receipt_contest_form_errors_render_911_html_for_browsers_and_json_otherwise(
        self,
    ) -> None:
        cases = (
            ("wrong_ct_text_plain", {"Content-Type": "text/plain"}, b"why=gas+leak", 415),
            ("wrong_ct_json", {"Content-Type": "application/json"}, b'{"why":"gas leak"}', 415),
            ("wrong_ct_latin1", {"Content-Type": "application/x-www-form-urlencoded; charset=latin-1"}, b"why=gas+leak", 415),
            ("missing_ct", {}, b"why=gas+leak", 415),
            ("invalid_utf8_violacion", {"Content-Type": FORM_CT}, b"why=violaci%F3n", 400),
            ("invalid_utf8_agresion", {"Content-Type": FORM_CT}, b"why=agresi%F3n+sexual", 400),
            ("invalid_utf8_explosion", {"Content-Type": FORM_CT}, b"why=explosi%F3n", 400),
            ("raw_invalid_utf8", {"Content-Type": FORM_CT}, b"why=\xff\xfe", 400),
            ("dup_why_hpp", {"Content-Type": FORM_CT}, b"why=calm&why=gas+leak", 422),
            ("dup_why_blank_first", {"Content-Type": FORM_CT}, b"why=&why=gas+leak", 422),
        )
        for label, base_headers, raw_body, expected_status in cases:
            for accept, is_html in ((HTML_ACCEPT, True), (JSON_ACCEPT, False)):
                headers = {**base_headers, "Accept": accept}
                with self.subTest(case=label, accept=accept):
                    with mock.patch.object(api, "_contest_from_page") as handler:
                        resp = self.client.post(
                            "/r/fictional-receipt",
                            content=raw_body,
                            headers=headers,
                        )
                    if is_html:
                        self._assert_html_911(resp, expected_status, ask=False)
                        self.assertNotIn("{" , resp.text.split("<h1>", 1)[0])
                    else:
                        self._assert_json_error(resp, expected_status, ask=False)
                    handler.assert_not_called()

    # ── #3738 (/ask* 404/405/500 HTML+911 for browsers) ─────────────────────

    def test_ask_404_renders_911_html_for_browsers_and_json_otherwise(self) -> None:
        is_file = Path.is_file

        def no_spa_index(path: Path) -> bool:
            return path != api.CONSOLE_DIST / "index.html" and is_file(path)

        with mock.patch.object(Path, "is_file", no_spa_index):
            for path, under_ask in (("/ask/a/b", True), ("/ASK/a/b", False)):
                with self.subTest(path=path, accept="html"):
                    reply = self.client.get(path, headers={"Accept": HTML_ACCEPT})
                    self._assert_html_911(reply, 404, ask=under_ask)
                    self.assertIn("<h1>That page does not exist</h1>", reply.text)
                with self.subTest(path=path, accept="json"):
                    reply = self.client.get(path, headers={"Accept": JSON_ACCEPT})
                    if under_ask:
                        self._assert_json_error(reply, 404, ask=True)
                    else:
                        self.assertEqual(reply.status_code, 404)
                        self.assertTrue(
                            reply.headers.get("content-type", "").startswith("application/json")
                        )
                    self.assertEqual(reply.json(), {"detail": "Not Found"})
            with self.subTest(method="HEAD", path="/ask/a/b"):
                reply = self.client.head("/ask/a/b", headers={"Accept": HTML_ACCEPT})
                self.assertEqual(reply.status_code, 404)
                self.assertTrue(reply.headers.get("content-type", "").startswith("text/html"))
                self.assertEqual(reply.content, b"")
                self._assert_ask_headers(reply.headers)

    def test_ask_405_renders_911_html_for_browsers_and_json_otherwise(self) -> None:
        cases = (
            ("POST", f"/ask/{FICTIONAL_TOKEN}"),
            ("DELETE", "/ask"),
            ("PUT", "/ask"),
            ("PUT", "/ask/report"),
        )
        for method, path in cases:
            with self.subTest(method=method, path=path, accept="html"):
                reply = self.client.request(method, path, headers={"Accept": HTML_ACCEPT})
                self._assert_html_911(reply, 405, ask=True)
                self.assertIn("<h1>This page does not support that action</h1>", reply.text)
                self.assertTrue(reply.headers.get("allow"))
            with self.subTest(method=method, path=path, accept="json"):
                reply = self.client.request(method, path, headers={"Accept": JSON_ACCEPT})
                self._assert_json_error(reply, 405, ask=True)
                self.assertEqual(reply.json(), {"detail": "Method Not Allowed"})
                self.assertTrue(reply.headers.get("allow"))

    def test_ask_unhandled_500_renders_911_html_for_browsers_and_plain_otherwise(
        self,
    ) -> None:
        cases = (
            ("GET", "/ask", None),
            ("POST", "/ask", b"words=fictional+question"),
            ("GET", f"/ask/{FICTIONAL_TOKEN}", None),
            ("POST", "/ask/report", b"words=fictional+question"),
        )
        for method, path, body in cases:
            with self.subTest(method=method, path=path, accept="html"):
                headers = {"Accept": HTML_ACCEPT}
                if body is not None:
                    headers["Content-Type"] = FORM_CT
                with mock.patch.object(
                    ask_door, "_tenant", side_effect=RuntimeError("fictional secret boom")
                ):
                    reply = self.client.request(method, path, content=body, headers=headers)
                self._assert_html_911(reply, 500, ask=True)
                self.assertIn("<h1>Something went wrong here</h1>", reply.text)
                self.assertIn(receipt_door.UNAVAILABLE, reply.text)
                self.assertNotIn("fictional secret boom", reply.text)

            with self.subTest(method=method, path=path, accept="json"):
                headers = {"Accept": JSON_ACCEPT}
                if body is not None:
                    headers["Content-Type"] = FORM_CT
                with mock.patch.object(
                    ask_door, "_tenant", side_effect=RuntimeError("fictional secret boom")
                ):
                    reply = self.client.request(method, path, content=body, headers=headers)
                self.assertEqual(reply.status_code, 500)
                self.assertEqual(reply.headers.get("content-type"), "text/plain; charset=utf-8")
                self.assertEqual(reply.text, "Internal Server Error")
                self.assertNotIn("fictional secret boom", reply.text)
                self._assert_ask_headers(reply.headers)

    def test_machine_api_prefixes_stay_json_under_html_accept(self) -> None:
        missing = self.client.get("/api/missing-bundle4-route", headers={"Accept": HTML_ACCEPT})
        self.assertEqual((missing.status_code, missing.json()), (404, {"detail": "Not Found"}))
        wrong_method = self.client.put("/api/reports", headers={"Accept": HTML_ACCEPT})
        self.assertEqual(
            (wrong_method.status_code, wrong_method.json()),
            (405, {"detail": "Method Not Allowed"}),
        )

    # ── R2 cures: Ruling 201 gate-first, mounted DoorPolicy, header merge ───

    def test_ruling_201_gate_runs_before_words_on_ask_and_ask_report(self) -> None:
        malformed = (
            ("wrong_ct", {"Content-Type": "text/plain"}, b"words=gas+leak"),
            ("invalid_utf8", {"Content-Type": FORM_CT}, b"words=violaci%F3n"),
            ("dup_hpp", {"Content-Type": FORM_CT}, b"words=calm&words=gas+leak"),
        )
        not_here_body = ask_door.not_here().body
        outage_body = ask_door._unavailable_seated().body

        for path in ("/ask", "/ask/report"):
            for label, base_headers, raw_body in malformed:
                for accept in (HTML_ACCEPT, JSON_ACCEPT):
                    headers = {**base_headers, "Accept": accept}
                    with self.subTest(gate="non_fictional", path=path, case=label, accept=accept):
                        with (
                            _clean_env(),
                            mock.patch.object(ask_door, "_conn", _fake_conn),
                            mock.patch.object(
                                record_requests, "fictional", return_value=False
                            ) as fic_mock,
                            mock.patch.object(
                                ask_door, "_parse_words"
                            ) as parse_mock,
                            mock.patch.object(ask_door, "_file") as file_mock,
                            mock.patch.object(ask_door, "_report") as report_mock,
                        ):
                            resp = self.client.post(path, content=raw_body, headers=headers)
                        self.assertEqual(resp.status_code, 404, resp.text)
                        self.assertEqual(resp.content, not_here_body)
                        self.assertNotIn(ask_door.ASK_DRAFTS["N-5"], resp.text)
                        self._assert_ask_headers(resp.headers)
                        fic_mock.assert_called_once()
                        parse_mock.assert_not_called()
                        file_mock.assert_not_called()
                        report_mock.assert_not_called()

                    with self.subTest(gate="db_outage", path=path, case=label, accept=accept):
                        with (
                            _clean_env(),
                            mock.patch.object(
                                ask_door,
                                "_conn",
                                side_effect=psycopg.OperationalError("down"),
                            ),
                            mock.patch.object(
                                ask_door, "_parse_words"
                            ) as parse_mock,
                            mock.patch.object(ask_door, "_file") as file_mock,
                            mock.patch.object(ask_door, "_report") as report_mock,
                        ):
                            resp = self.client.post(path, content=raw_body, headers=headers)
                        self.assertEqual(resp.status_code, 503, resp.text)
                        self.assertEqual(resp.content, outage_body)
                        self.assertNotIn("DRAFT", resp.text)
                        self._assert_ask_headers(resp.headers)
                        parse_mock.assert_not_called()
                        file_mock.assert_not_called()
                        report_mock.assert_not_called()

        # Direct callers of `_file` / `_report` remain guarded by `_require_fictional`.
        with (
            _clean_env(),
            mock.patch.object(ask_door, "_conn", _fake_conn),
            mock.patch.object(record_requests, "fictional", return_value=False) as fic_mock,
        ):
            r_file = ask_door._file("hello", "https://campus.example.edu")
            r_report = ask_door._report("hello")
        self.assertEqual((r_file.status_code, r_file.body), (404, not_here_body))
        self.assertEqual((r_report.status_code, r_report.body), (404, not_here_body))
        self.assertEqual(fic_mock.call_count, 2)

    def test_chunked_over_256kib_ask_and_ask_report_413_before_fictional_gate(self) -> None:
        import asyncio

        chunks = [b"a" * 16_384 for _ in range(32)]  # 512 KiB > 256 KiB cap

        async def _send_chunked(path: str) -> tuple[int, dict[str, str]]:
            status = 0
            headers: dict[str, str] = {}
            idx = 0

            async def receive():
                nonlocal idx
                if idx < len(chunks):
                    chunk = chunks[idx]
                    idx += 1
                    return {
                        "type": "http.request",
                        "body": chunk,
                        "more_body": idx < len(chunks),
                    }
                return {"type": "http.request", "body": b"", "more_body": False}

            async def send(message):
                nonlocal status, headers
                if message["type"] == "http.response.start":
                    status = message["status"]
                    headers = {
                        k.decode("latin-1").lower(): v.decode("latin-1")
                        for k, v in message.get("headers", [])
                    }

            scope = {
                "type": "http",
                "asgi": {"version": "3.0"},
                "http_version": "1.1",
                "method": "POST",
                "scheme": "http",
                "path": path,
                "raw_path": path.encode("ascii"),
                "query_string": b"",
                "headers": [
                    (b"content-type", b"application/x-www-form-urlencoded"),
                    (b"transfer-encoding", b"chunked"),
                ],
                "server": ("127.0.0.1", 8000),
            }
            await api.app(scope, receive, send)
            return status, headers

        for path in ("/ask", "/ask/report"):
            with self.subTest(path=path):
                env_without_tenant = dict(os.environ)
                env_without_tenant.pop("SPINE_TENANT_ID", None)
                with (
                    mock.patch.dict(os.environ, env_without_tenant, clear=True),
                    mock.patch.object(
                        ask_door,
                        "_require_fictional",
                        side_effect=AssertionError("must not call _require_fictional"),
                    ) as gate_mock,
                    mock.patch.object(
                        ask_door,
                        "_parse_words",
                        side_effect=AssertionError("must not call _parse_words"),
                    ) as parse_mock,
                ):
                    status, resp_headers = asyncio.run(_send_chunked(path))
                self.assertEqual(status, 413)
                gate_mock.assert_not_called()
                parse_mock.assert_not_called()
                self.assertEqual(
                    {k: resp_headers.get(k.lower()) for k in ask_door.HEADERS},
                    dict(ask_door.HEADERS),
                )

    def test_door_policy_mounted_root_path_and_trailing_slash(self) -> None:
        # Unmounted trailing-slash baseline: no 307, no Location, all 6 headers.
        with (
            _clean_env(),
            mock.patch.object(ask_door, "_conn", _fake_conn),
            mock.patch.object(record_requests, "fictional", return_value=True),
            mock.patch.object(record_requests, "hash_of", return_value=None),
        ):
            plain = self.client.get(
                f"/ask/{FICTIONAL_TOKEN}/",
                headers={"Accept": HTML_ACCEPT},
                follow_redirects=False,
            )
        self.assertEqual(plain.status_code, 404, plain.text)
        self.assertNotIn("location", plain.headers)
        self._assert_ask_headers(plain.headers)

        mounted = Starlette(routes=[Mount("/campus", app=api.app)])
        is_file = Path.is_file

        def no_spa_index(path: Path) -> bool:
            return path != api.CONSOLE_DIST / "index.html" and is_file(path)

        with (
            TestClient(mounted, raise_server_exceptions=False) as mount_client,
            TestClient(api.app, root_path="/campus", raise_server_exceptions=False) as root_client,
        ):
            for mode, client in (("starlette_mount", mount_client), ("root_path", root_client)):
                with self.subTest(mode=mode, case="token_trailing_slash"):
                    with (
                        _clean_env(),
                        mock.patch.object(ask_door, "_conn", _fake_conn),
                        mock.patch.object(record_requests, "fictional", return_value=True),
                        mock.patch.object(record_requests, "hash_of", return_value=None),
                    ):
                        resp = client.get(
                            f"/campus/ask/{FICTIONAL_TOKEN}/",
                            headers={"Accept": HTML_ACCEPT},
                            follow_redirects=False,
                        )
                    self.assertEqual(resp.status_code, 404, resp.text)
                    self.assertNotIn("location", resp.headers)
                    self.assertIn(ask_door.ASK_DRAFTS["N-12"], resp.text)
                    self._assert_ask_headers(resp.headers)

                with self.subTest(mode=mode, case="ask_trailing_slash"):
                    with (
                        _clean_env(),
                        mock.patch.object(ask_door, "_conn", _fake_conn),
                        mock.patch.object(record_requests, "fictional", return_value=True),
                    ):
                        resp = client.get(
                            "/campus/ask/",
                            headers={"Accept": HTML_ACCEPT},
                            follow_redirects=False,
                        )
                    self.assertEqual(resp.status_code, 200, resp.text)
                    self.assertNotIn("location", resp.headers)
                    self._assert_ask_headers(resp.headers)

                with self.subTest(mode=mode, case="html_404"):
                    with mock.patch.object(Path, "is_file", no_spa_index):
                        resp = client.get("/campus/ask/a/b", headers={"Accept": HTML_ACCEPT})
                    self._assert_html_911(resp, 404, ask=True)
                    self.assertIn("<h1>That page does not exist</h1>", resp.text)

                with self.subTest(mode=mode, case="html_405"):
                    resp = client.put("/campus/ask", headers={"Accept": HTML_ACCEPT})
                    self._assert_html_911(resp, 405, ask=True)
                    self.assertIn("<h1>This page does not support that action</h1>", resp.text)
                    self.assertTrue(resp.headers.get("allow"))

                with self.subTest(mode=mode, case="html_500"):
                    with mock.patch.object(
                        ask_door, "_tenant", side_effect=RuntimeError("fictional secret boom")
                    ):
                        resp = client.get(
                            f"/campus/ask/{FICTIONAL_TOKEN}",
                            headers={"Accept": HTML_ACCEPT},
                        )
                    self._assert_html_911(resp, 500, ask=True)
                    self.assertIn("<h1>Something went wrong here</h1>", resp.text)
                    self.assertIn(receipt_door.UNAVAILABLE, resp.text)
                    self.assertNotIn("fictional secret boom", resp.text)

    def test_merge_page_headers_is_case_insensitive_and_preserves_allow(self) -> None:
        merged = api._merge_page_headers(
            {
                "cache-control": "public, max-age=3600",
                "referrer-policy": "unsafe-url",
                "x-content-type-options": "sniff",
                "Allow": "GET, HEAD",
            }
        )
        self.assertEqual(merged, {**api._PAGE_HEADERS, "Allow": "GET, HEAD"})
        self.assertEqual(
            [k for k in merged if k.lower() == "cache-control"],
            ["Cache-Control"],
        )
        self.assertEqual(
            [k for k in merged if k.lower() == "referrer-policy"],
            ["Referrer-Policy"],
        )
        self.assertEqual(
            [k for k in merged if k.lower() == "x-content-type-options"],
            ["X-Content-Type-Options"],
        )

        # Verify through `browser_http_error` directly (with lowercase overrides).
        import asyncio
        from starlette.exceptions import HTTPException as StarletteHTTPException

        scope = {
            "type": "http",
            "method": "PUT",
            "path": "/r/fictional-status-link",
            "root_path": "",
            "headers": [(b"accept", HTML_ACCEPT.encode("latin-1"))],
            "app": api.app,
            "endpoint": api.report_contest,
        }
        exc = StarletteHTTPException(
            status_code=405,
            headers={
                "cache-control": "public",
                "referrer-policy": "unsafe-url",
                "x-content-type-options": "sniff",
                "Allow": "GET, HEAD",
            },
        )
        resp = asyncio.run(api.browser_http_error(Request(scope), exc))
        self.assertEqual(resp.status_code, 405)
        self.assertEqual(resp.headers.get("allow"), "GET, HEAD")
        for key, expected in api._PAGE_HEADERS.items():
            self.assertEqual(resp.headers.getlist(key), [expected])

        # And under DoorPolicy on `/ask*`, lowercase CSP/X-Frame-Options cannot win.
        async def _conflict_app(_scope, _receive, send):
            await send(
                {
                    "type": "http.response.start",
                    "status": 405,
                    "headers": [
                        (b"content-type", b"text/html; charset=utf-8"),
                        (b"x-frame-options", b"ALLOWALL"),
                        (b"content-security-policy", b"default-src *"),
                        (b"cache-control", b"public"),
                        (b"allow", b"GET, HEAD"),
                    ],
                }
            )
            await send({"type": "http.response.body", "body": b"ok"})

        captured: list[dict] = []

        async def _send(message):
            captured.append(message)

        async def _receive():
            return {"type": "http.request", "body": b"", "more_body": False}

        asyncio.run(
            ask_door.DoorPolicy(_conflict_app)(
                {"type": "http", "method": "GET", "path": "/ask", "root_path": ""},
                _receive,
                _send,
            )
        )
        raw_hdrs = [(k.decode("latin-1"), v.decode("latin-1")) for k, v in captured[0]["headers"]]
        for key, expected in ask_door.HEADERS.items():
            vals = [v for k, v in raw_hdrs if k.lower() == key.lower()]
            self.assertEqual(vals, [expected], f"{key}: {raw_hdrs}")
        self.assertEqual([v for k, v in raw_hdrs if k.lower() == "allow"], ["GET, HEAD"])


if __name__ == "__main__":
    unittest.main()
