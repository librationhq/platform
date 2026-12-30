"""Post-#3325 API App 55H+55L (#3454, #3455, #3456, #3457, #3481, #3482, #3484)
zero-DB unit tests for `packages/spine/api/app.py`.

Fictional data only (`example.edu`, synthetic UUIDs, `+12015550141`).
"""
from __future__ import annotations

import asyncio
import contextlib
import html
import os
import pathlib
import re
import tempfile
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest import mock

import psycopg

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import PlainTextResponse, Response
from fastapi.testclient import TestClient
from starlette.datastructures import Headers
from starlette.exceptions import HTTPException as StarletteHTTPException

from packages.spine.api import app as api
from packages.spine.notify.send import (
    BrokenSeal,
    ForeignSeal,
    LegacySeal,
    MalformedSeal,
)

TENANT_A = "00000000-0000-4000-8000-000000005501"
CARD_A = "00000000-0000-4000-8000-000000005502"
DELIV_A = "00000000-0000-4000-8000-000000005503"
TOKEN_A = "00000000-0000-4000-8000-000000005504"
NOTICE_A = "00000000-0000-4000-8000-000000005505"
BASE_URL = "http://example.edu"
HTML_HDR = {"Accept": "text/html,application/xhtml+xml;q=0.9"}
JSON_HDR = {"Accept": "application/json"}
SHELL = (
    "<!doctype html><html lang=en><head><title>Fictional Console</title></head>"
    "<body><div id='root'>fictional-55h-shell</div></body></html>"
)


class _HostileRepr:
    def __repr__(self) -> str:
        raise AssertionError("untrusted __repr__ must never be invoked")

    def __str__(self) -> str:
        raise AssertionError("untrusted __str__ must never be invoked")


class _SpoofStopStr(str):
    def strip(self, chars=None):
        return "STOP"


class _StrSubclass(str):
    pass


class _UuidSubclass(uuid.UUID):
    pass


def _asgi_request(
    target_app,
    method: str,
    path: str,
    headers: list[tuple[bytes, bytes]] | None = None,
    *,
    root_path: str = "",
    req_body: bytes = b"",
) -> tuple[int, dict[str, str], bytes]:
    """Drive an ASGI app directly and capture exact status, headers, and raw body bytes."""
    scope = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": method,
        "scheme": "http",
        "path": path,
        "raw_path": path.encode("ascii"),
        "query_string": b"",
        "root_path": root_path,
        "headers": [(b"host", b"example.edu"), *(headers or [])],
        "client": ("127.0.0.1", 50000),
        "server": ("example.edu", 80),
    }
    sent: list[dict] = []

    async def receive():
        return {"type": "http.request", "body": req_body, "more_body": False}

    async def send(message):
        sent.append(message)

    async def _run():
        try:
            await target_app(scope, receive, send)
        except Exception:
            if not any(m["type"] == "http.response.start" for m in sent):
                raise

    asyncio.run(_run())
    start = next(m for m in sent if m["type"] == "http.response.start")
    body = b"".join(m.get("body", b"") for m in sent if m["type"] == "http.response.body")
    hdrs = {k.decode("latin-1").lower(): v.decode("latin-1") for k, v in start["headers"]}
    return start["status"], hdrs, body


class _FakeRecordFetchCursor:
    def __init__(self, conn):
        self._conn = conn
        self._row = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql, params=None):
        self._conn.executed.append((sql, params))
        low = " ".join(sql.split()).lower()
        if "select spine.current_tenant()" in low:
            self._row = (self._conn.session_tenant,)
        elif "from spine.delivery_projections d" in low and "for update" in low:
            self._row = (1,) if self._conn.lock_matches else None
        else:
            self._row = None

    def fetchone(self):
        return self._row


class _FakeRecordFetchConn:
    def __init__(self, *, session_tenant: str = TENANT_A, lock_matches: bool = False):
        self.session_tenant = session_tenant
        self.lock_matches = lock_matches
        self.executed: list[tuple[str, object]] = []

    @contextlib.contextmanager
    def transaction(self):
        yield

    def cursor(self):
        return _FakeRecordFetchCursor(self)


class Issue3454ReportContestEmailAndSmsKeywordTest(unittest.TestCase):
    """[P2] #3454: report_contest strict form/UTF-8/single-why, email_events
    ASCII-only space/tab stripping, and _sms_keyword exact `type(text) is str`."""

    def setUp(self):
        self.client = TestClient(api.app, base_url=BASE_URL, raise_server_exceptions=False)
        self.addCleanup(self.client.close)

    def _assert_page_headers(self, resp_headers):
        for k, v in api._PAGE_HEADERS.items():
            self.assertEqual(
                resp_headers.get(k.lower()),
                v,
                f"missing/mismatched security header {k!r}: {dict(resp_headers)!r}",
            )

    def test_report_contest_rejects_non_form_content_type(self):
        for label, headers in (
            ("text_plain", {"Content-Type": "text/plain"}),
            ("json", {"Content-Type": "application/json"}),
            ("missing", {}),
            ("bad_charset", {"Content-Type": "application/x-www-form-urlencoded; charset=latin-1"}),
            ("dup_charset", {"Content-Type": "application/x-www-form-urlencoded; charset=utf-8; charset=utf-8"}),
            ("comma_folded_extra_param", {"Content-Type": "application/x-www-form-urlencoded; foo=bar, text/plain"}),
            ("empty_key_val_param", {"Content-Type": "application/x-www-form-urlencoded; ="}),
            ("empty_semicolon_segments", {"Content-Type": "application/x-www-form-urlencoded;;;"}),
            ("trailing_semicolon", {"Content-Type": "application/x-www-form-urlencoded;"}),
            ("ows_around_equals", {"Content-Type": "application/x-www-form-urlencoded; charset = utf-8"}),
            ("ows_after_equals", {"Content-Type": "application/x-www-form-urlencoded; charset= utf-8"}),
            ("ows_before_equals", {"Content-Type": "application/x-www-form-urlencoded; charset =utf-8"}),
            ("unknown_param", {"Content-Type": "application/x-www-form-urlencoded; foo=bar"}),
        ):
            with self.subTest(case=label):
                with mock.patch.object(api, "_contest_from_page") as handler:
                    resp = self.client.post(
                        "/r/fictional-receipt",
                        content=b"why=Help+please",
                        headers=headers,
                    )
                self.assertEqual(resp.status_code, 415, resp.text)
                self._assert_page_headers(resp.headers)
                handler.assert_not_called()

    def test_report_contest_rejects_c0_and_del_control_chars_in_content_type(self):
        bad_cts = (
            ("vt_before_charset", "application/x-www-form-urlencoded;\x0bcharset=latin-1"),
            ("nul_in_param", "application/x-www-form-urlencoded; charset=utf-8\x00"),
            ("del_in_param", "application/x-www-form-urlencoded; charset=utf-8\x7f"),
            ("ff_in_media", "application/x-www-form-urlencoded\x0c"),
            ("us_in_param", "application/x-www-form-urlencoded; foo=bar\x1f"),
            ("cr_in_param", "application/x-www-form-urlencoded;\rcharset=utf-8"),
            ("lf_in_param", "application/x-www-form-urlencoded;\ncharset=utf-8"),
        )
        for label, bad_ct in bad_cts:
            with self.subTest(helper_case=label):
                hdrs = Headers(raw=[(b"content-type", bad_ct.encode("latin-1"))])
                self.assertFalse(api._is_form_urlencoded_utf8(hdrs))
        for label, bad_ct in bad_cts[:3]:
            with self.subTest(asgi_case=label):
                with mock.patch.object(api, "_contest_from_page") as handler:
                    status, _hdrs, _body = _asgi_request(
                        api.app,
                        "POST",
                        "/r/fictional-receipt",
                        headers=[(b"content-type", bad_ct.encode("latin-1"))],
                        req_body=b"why=Help+please",
                    )
                self.assertEqual(status, 415)
                handler.assert_not_called()

    def test_report_contest_rejects_invalid_utf8_without_ufffd_corruption(self):
        for label, raw_body in (
            ("raw_invalid_utf8", b"why=\xff\xfe"),
            ("percent_invalid_utf8", b"why=%ff%fe"),
        ):
            with self.subTest(case=label):
                with mock.patch.object(api, "_contest_from_page") as handler:
                    resp = self.client.post(
                        "/r/fictional-receipt",
                        content=raw_body,
                        headers={"Content-Type": "application/x-www-form-urlencoded"},
                    )
                self.assertEqual(resp.status_code, 400, resp.text)
                self._assert_page_headers(resp.headers)
                handler.assert_not_called()

    def test_report_contest_rejects_duplicate_why_parameters(self):
        for label, raw_body in (
            ("two_values", b"why=first&why=second+emergency"),
            ("blank_then_value", b"why=&why=second+emergency"),
            ("value_then_blank", b"why=first&why="),
        ):
            with self.subTest(case=label):
                with mock.patch.object(api, "_contest_from_page") as handler:
                    resp = self.client.post(
                        "/r/fictional-receipt",
                        content=raw_body,
                        headers={"Content-Type": "application/x-www-form-urlencoded"},
                    )
                self.assertEqual(resp.status_code, 422, resp.text)
                self._assert_page_headers(resp.headers)
                handler.assert_not_called()

    def test_report_contest_accepts_valid_form_and_utf8_charset(self):
        for ct in (
            "application/x-www-form-urlencoded",
            "application/x-www-form-urlencoded; charset=utf-8",
            'APPLICATION/X-WWW-FORM-URLENCODED; charset="UTF-8"',
        ):
            with self.subTest(ct=ct):
                with mock.patch.object(
                    api,
                    "_contest_from_page",
                    return_value=PlainTextResponse("ok", status_code=200),
                ) as handler:
                    resp = self.client.post(
                        "/r/fictional-receipt",
                        content=b"why=Still+broken",
                        headers={"Content-Type": ct},
                    )
                self.assertEqual(resp.status_code, 200, resp.text)
                handler.assert_called_once_with("fictional-receipt", "Still broken")

    def test_email_events_rejects_c0_control_and_unicode_whitespace(self):
        bad_events = (
            "\x0bDelivery",
            "Delivery\x0c",
            "\x1fBounce",
            "\u2028Delivery",
            "Delivery\u2029",
            "\u3000Complaint",
            "\xa0Delivery",
            "\nDelivery",
            "Delivery\r",
        )
        with (
            mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_A}),
            mock.patch.object(api, "_conn") as conn_mock,
        ):
            for ev in bad_events:
                with self.subTest(event=ev):
                    resp = self.client.post(
                        "/webhooks/email/events",
                        json={"provider_ref": "esp-ref-55h", "event": ev},
                    )
                    self.assertEqual(resp.status_code, 422, resp.text)
            conn_mock.assert_not_called()

    def test_email_events_accepts_exact_and_ascii_space_tab(self):
        fake_conn = mock.MagicMock()
        fake_conn.__enter__.return_value = fake_conn
        for ev in ("Delivery", " \tDelivery\t ", "Bounce", "Complaint"):
            with self.subTest(event=ev):
                with (
                    mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_A}),
                    mock.patch.object(api, "_conn", return_value=fake_conn),
                    mock.patch.object(api, "record_dlr") as rec,
                ):
                    resp = self.client.post(
                        "/webhooks/email/events",
                        json={"provider_ref": "esp-ref-55h", "event": ev},
                    )
                self.assertEqual(resp.status_code, 200, resp.text)
                self.assertEqual(resp.json(), {"disposition": "accepted"})
                rec.assert_called_once()

    def test_sms_keyword_enforces_exact_str_type(self):
        for bad in (None, 123, b"STOP", ["STOP"], _SpoofStopStr("Emergency help me")):
            with self.subTest(bad=type(bad).__name__):
                self.assertEqual(api._sms_keyword(bad), "")
        self.assertEqual(api._sms_keyword("  \tstop\n "), "STOP")
        self.assertEqual(api._sms_keyword("help"), "HELP")
        self.assertEqual(api._sms_keyword("  \u2028stop"), "")


class Issue3455SubAppMountRootPathTest(unittest.TestCase):
    """[P1] #3455: FastAPI().mount('/campus', sub) sets app_root_path='' while
    Mount sets root_path='/campus'; _app_root_path must not mask root_path or crash on None."""

    def test_sub_app_mount_preserves_all_ten_exclusions_and_omits_broken_root_link(self):
        with tempfile.TemporaryDirectory(prefix="spine-3455-") as tmp:
            dist = pathlib.Path(tmp)
            (dist / "assets").mkdir()
            (dist / "index.html").write_text(SHELL, encoding="utf-8")

            sub = FastAPI(
                exception_handlers={
                    StarletteHTTPException: api.browser_http_error,
                    Exception: api.browser_server_error,
                }
            )

            @sub.get("/api/ping")
            def ping():
                return {"ok": True}

            @sub.get("/api/boom")
            def api_boom():
                raise RuntimeError("fictional api boom")

            @sub.get("/boom")
            def member_boom():
                raise RuntimeError("fictional member boom")

            api.mount_console(sub, dist)
            outer = FastAPI()
            outer.mount("/campus", sub)

            with TestClient(outer, base_url=BASE_URL, raise_server_exceptions=False) as client:
                for prefix in (
                    "api",
                    "webhooks",
                    "assets",
                    "console",
                    "docs",
                    "redoc",
                    "openapi.json",
                    "healthz",
                ):
                    with self.subTest(exclusion=prefix):
                        resp = client.post(f"/campus/{prefix}/missing", headers=HTML_HDR)
                        expected_status = 405 if prefix == "assets" else 404
                        self.assertEqual(resp.status_code, expected_status, resp.text)
                        self.assertTrue(
                            resp.headers["content-type"].startswith("application/json"),
                            resp.headers,
                        )
                        self.assertNotIn("tel:911", resp.text)
                ask_404 = client.post("/campus/ask/missing", headers=HTML_HDR)
                self.assertEqual(ask_404.status_code, 404, ask_404.text)
                self.assertIn("<h1>That page does not exist</h1>", ask_404.text)
                self.assertIn('call <a href="tel:911">911</a>', ask_404.text)
                self.assertNotIn('href="/"', ask_404.text)
                asset_get_404 = client.get("/campus/assets/missing.js", headers=HTML_HDR)
                self.assertEqual(asset_get_404.status_code, 404)
                self.assertTrue(
                    asset_get_404.headers["content-type"].startswith("application/json")
                )
                self.assertNotIn("tel:911", asset_get_404.text)

                api_500 = client.get("/campus/api/boom", headers=HTML_HDR)
                self.assertEqual(api_500.status_code, 500)
                self.assertTrue(api_500.headers["content-type"].startswith("text/plain"))
                self.assertNotIn("tel:911", api_500.text)

                member_404 = client.post("/campus/no-such-page", headers=HTML_HDR)
                self.assertEqual(member_404.status_code, 404)
                self.assertIn("<h1>That page does not exist</h1>", member_404.text)
                self.assertNotIn('href="/"', member_404.text)

                member_500 = client.get("/campus/boom", headers=HTML_HDR)
                self.assertEqual(member_500.status_code, 500)
                self.assertIn("<h1>Something went wrong here</h1>", member_500.text)
                self.assertNotIn('href="/"', member_500.text)

    def test_app_root_path_coerces_none_and_non_str_safely(self):
        cases = (
            ({"root_path": "/campus", "app_root_path": ""}, "/campus"),
            ({"root_path": "/org/campus", "app_root_path": "/org"}, "/org/campus"),
            ({"root_path": "", "app_root_path": "/campus/"}, "/campus"),
            ({"root_path": None, "app_root_path": None}, ""),
            ({"root_path": 123, "app_root_path": "/campus"}, "/campus"),
            ({"root_path": _StrSubclass("/campus"), "app_root_path": None}, ""),
            ({"root_path": "/", "app_root_path": ""}, ""),
            ({}, ""),
        )
        for scope_extra, expected in cases:
            with self.subTest(scope=scope_extra):
                req = Request({"type": "http", "method": "GET", "path": "/", "headers": [], **scope_extra})
                self.assertEqual(api._app_root_path(req), expected)

    def test_sub_app_mount_matching_route_and_api_mount_prefixes_do_not_strip_root_path(self):
        with tempfile.TemporaryDirectory(prefix="spine-3455-r1-") as tmp:
            dist = pathlib.Path(tmp)
            (dist / "assets").mkdir()
            (dist / "index.html").write_text(SHELL, encoding="utf-8")

            # 1. Sub-app at /campus that defines a normal @sub.get("/campus") route:
            # GET /campus/api/missing MUST stay flat JSON 404 (not strip /campus).
            sub_with_same_route = FastAPI(
                exception_handlers={
                    StarletteHTTPException: api.browser_http_error,
                    Exception: api.browser_server_error,
                }
            )

            @sub_with_same_route.get("/campus")
            def campus_route():
                return {"ok": True}

            outer_same = FastAPI()
            outer_same.mount("/campus", sub_with_same_route)
            with TestClient(outer_same, base_url=BASE_URL, raise_server_exceptions=False) as client:
                resp = client.get("/campus/api/missing", headers=HTML_HDR)
                self.assertEqual(resp.status_code, 404, resp.text)
                self.assertTrue(
                    resp.headers["content-type"].startswith("application/json"),
                    resp.headers,
                )
                self.assertNotIn("tel:911", resp.text)

            # 2. API-only sub-app (with /healthz, /docs, /redoc) mounted under
            # prefixes matching those route names: GET <prefix>/no-such-page MUST
            # serve the member 911 HTML 404 page, not flat JSON 404.
            for mount_prefix in ("/healthz", "/docs", "/redoc", "/campus/healthz", "/campus/docs"):
                with self.subTest(api_mount_prefix=mount_prefix):
                    api_sub = FastAPI(
                        exception_handlers={
                            StarletteHTTPException: api.browser_http_error,
                            Exception: api.browser_server_error,
                        }
                    )

                    @api_sub.get("/healthz")
                    def healthz():
                        return {"ok": True}

                    outer_api = FastAPI()
                    outer_api.mount(mount_prefix, api_sub)
                    with TestClient(
                        outer_api, base_url=BASE_URL, raise_server_exceptions=False
                    ) as client:
                        resp = client.get(f"{mount_prefix}/no-such-page", headers=HTML_HDR)
                        self.assertEqual(resp.status_code, 404, resp.text)
                        self.assertTrue(
                            resp.headers["content-type"].startswith("text/html"),
                            resp.headers,
                        )
                        self.assertIn("<h1>That page does not exist</h1>", resp.text)
                        self.assertIn('call <a href="tel:911">911</a>', resp.text)

            # 3. Sub-app with Mount("/assets", StaticFiles) mounted at /campus/assets:
            # /campus/assets/no-such-page -> member HTML 404; /campus/assets/assets/missing.js -> JSON 404.
            sub_assets = FastAPI(
                exception_handlers={
                    StarletteHTTPException: api.browser_http_error,
                    Exception: api.browser_server_error,
                }
            )
            api.mount_console(sub_assets, dist)
            outer_assets = FastAPI()
            outer_assets.mount("/campus/assets", sub_assets)
            with TestClient(outer_assets, base_url=BASE_URL, raise_server_exceptions=False) as client:
                member_404 = client.post("/campus/assets/no-such-page", headers=HTML_HDR)
                self.assertEqual(member_404.status_code, 404, member_404.text)
                self.assertTrue(
                    member_404.headers["content-type"].startswith("text/html"),
                    member_404.headers,
                )
                self.assertIn("<h1>That page does not exist</h1>", member_404.text)
                self.assertIn('call <a href="tel:911">911</a>', member_404.text)

                asset_404 = client.get("/campus/assets/assets/missing.js", headers=HTML_HDR)
                self.assertEqual(asset_404.status_code, 404, asset_404.text)
                self.assertTrue(
                    asset_404.headers["content-type"].startswith("application/json"),
                    asset_404.headers,
                )
                self.assertNotIn("tel:911", asset_404.text)

            # 4. Segment-boundary guard + nested /proxy + /campus mount.
            sub_nested = FastAPI(
                exception_handlers={
                    StarletteHTTPException: api.browser_http_error,
                    Exception: api.browser_server_error,
                }
            )
            api.mount_console(sub_nested, dist)
            mid = FastAPI()
            mid.mount("/campus", sub_nested)
            outer_proxy = FastAPI()
            outer_proxy.mount("/proxy", mid)
            with TestClient(outer_proxy, base_url=BASE_URL, raise_server_exceptions=False) as client:
                api_miss = client.get("/proxy/campus/api/missing", headers=HTML_HDR)
                self.assertEqual(api_miss.status_code, 404)
                self.assertTrue(api_miss.headers["content-type"].startswith("application/json"))
                self.assertNotIn("tel:911", api_miss.text)

                asset_miss = client.get("/proxy/campus/assets/missing.js", headers=HTML_HDR)
                self.assertEqual(asset_miss.status_code, 404)
                self.assertTrue(asset_miss.headers["content-type"].startswith("application/json"))
                self.assertNotIn("tel:911", asset_miss.text)

                member_miss = client.post("/proxy/campus/no-such-page", headers=HTML_HDR)
                self.assertEqual(member_miss.status_code, 404)
                self.assertIn("<h1>That page does not exist</h1>", member_miss.text)
                self.assertNotIn('href="/"', member_miss.text)


class Issue3456HeadSpaAndErrorBodiesTest(unittest.TestCase):
    """[P2] #3456: HEAD on mounted SPA returns 200 with empty body; browser error
    handlers emit empty ASGI body bytes on HEAD (RFC 9110 §9.3.2)."""

    def test_head_on_mounted_spa_and_browser_errors_has_empty_asgi_body(self):
        with tempfile.TemporaryDirectory(prefix="spine-3456-") as tmp:
            dist = pathlib.Path(tmp)
            (dist / "assets").mkdir()
            (dist / "index.html").write_text(SHELL, encoding="utf-8")

            target = FastAPI(
                exception_handlers={
                    StarletteHTTPException: api.browser_http_error,
                    Exception: api.browser_server_error,
                }
            )

            @target.post("/only-post")
            def only_post():
                return {"ok": True}

            @target.api_route("/member-boom", methods=["GET", "HEAD"])
            def member_boom():
                raise RuntimeError("fictional member 500")

            @target.api_route("/api/machine-boom", methods=["GET", "HEAD"])
            def machine_boom():
                raise RuntimeError("fictional machine 500")

            api.mount_console(target, dist)

            # Live SPA routes answer 200 on HEAD with empty ASGI body.
            for path in ("/", "/console", "/emergency-help"):
                with self.subTest(spa_head=path):
                    status, hdrs, body = _asgi_request(
                        target, "HEAD", path, [(b"accept", b"text/html")]
                    )
                    self.assertEqual(status, 200)
                    self.assertTrue(hdrs["content-type"].startswith("text/html"))
                    self.assertEqual(body, b"")

            # browser_http_error 404 (machine JSON) -> empty ASGI body.
            status, hdrs, body = _asgi_request(
                target, "HEAD", "/api/nonexistent", [(b"accept", b"application/json")]
            )
            self.assertEqual(status, 404)
            self.assertTrue(hdrs["content-type"].startswith("application/json"))
            self.assertEqual(body, b"")

            # browser_http_error 405 (member HTML) on mounted target -> empty ASGI body, keeps Allow.
            status, hdrs, body = _asgi_request(
                target, "HEAD", "/only-post", [(b"accept", b"text/html")]
            )
            self.assertEqual(status, 405)
            self.assertTrue(hdrs["content-type"].startswith("text/html"))
            self.assertEqual(hdrs.get("allow"), "POST")
            self.assertEqual(body, b"")

            # browser_server_error 500 (member HTML) -> empty ASGI body.
            status, hdrs, body = _asgi_request(
                target, "HEAD", "/member-boom", [(b"accept", b"text/html")]
            )
            self.assertEqual(status, 500)
            self.assertTrue(hdrs["content-type"].startswith("text/html"))
            self.assertEqual(body, b"")

            # browser_server_error 500 (machine text/plain) -> empty ASGI body.
            status, hdrs, body = _asgi_request(
                target, "HEAD", "/api/machine-boom", [(b"accept", b"text/html")]
            )
            self.assertEqual(status, 500)
            self.assertTrue(hdrs["content-type"].startswith("text/plain"))
            self.assertEqual(body, b"")

            # Missing index.html -> HEAD 404 member HTML has empty ASGI body.
            (dist / "index.html").unlink()
            status, hdrs, body = _asgi_request(
                target, "HEAD", "/no-such-page", [(b"accept", b"text/html")]
            )
            self.assertEqual(status, 404)
            self.assertTrue(hdrs["content-type"].startswith("text/html"))
            self.assertNotIn("allow", hdrs)
            self.assertEqual(body, b"")

    def test_head_on_mounted_real_app_does_not_shadow_existing_routes(self):
        with tempfile.TemporaryDirectory(prefix="spine-3456-real-") as tmp:
            dist = pathlib.Path(tmp)
            (dist / "assets").mkdir()
            (dist / "index.html").write_text(SHELL, encoding="utf-8")

            saved_routes = list(api.app.router.routes)
            saved_schema = api.app.openapi_schema
            try:
                api.app.router.routes[:] = [
                    r for r in saved_routes
                    if getattr(r, "path", None) != "/{spa_path:path}"
                    and getattr(r, "name", None) != "console-assets"
                ]
                api.mount_console(api.app, dist)
                api.app.openapi_schema = None

                for path, expected_allow in (
                    ("/healthz", "GET"),
                    ("/api/reports", "POST"),
                    ("/api/console/queue", "GET"),
                    ("/webhooks/email/events", "POST"),
                    ("/r/bogus", "GET, POST"),
                    (f"/n/{TOKEN_A}", "GET"),
                    ("/stop-email/bogus", "GET, POST"),
                    ("/ask/bogus", "GET"),
                ):
                    with self.subTest(route_head=path):
                        status, hdrs, body = _asgi_request(
                            api.app, "HEAD", path, [(b"accept", b"text/html")]
                        )
                        self.assertEqual(status, 405, f"HEAD {path} got {status}")
                        self.assertEqual(hdrs.get("allow"), expected_allow, path)
                        self.assertEqual(body, b"", path)

                for spa_path in ("/", "/console", "/emergency-help"):
                    with self.subTest(spa_head=spa_path):
                        status, hdrs, body = _asgi_request(
                            api.app, "HEAD", spa_path, [(b"accept", b"text/html")]
                        )
                        self.assertEqual(status, 200, spa_path)
                        self.assertTrue(
                            hdrs["content-type"].startswith("text/html"), hdrs
                        )
                        self.assertEqual(body, b"", spa_path)
            finally:
                api.app.router.routes[:] = saved_routes
                api.app.openapi_schema = saved_schema

    def test_head_response_preserves_multi_valued_headers_verbatim(self):
        orig = Response(b"fictional body bytes", status_code=405, media_type="text/plain")
        orig.headers.append("set-cookie", "a=1; HttpOnly; Path=/")
        orig.headers.append("set-cookie", "b=2; HttpOnly; Path=/")
        orig.headers.append("vary", "Accept")
        orig.headers.append("vary", "Accept-Encoding")
        req = Request({"type": "http", "method": "HEAD", "path": "/", "headers": []})
        head = api._head_response(req, orig)
        self.assertEqual(head.status_code, 405)
        self.assertEqual(head.body, b"")
        self.assertEqual(head.raw_headers, orig.raw_headers)
        cookies = [v for k, v in head.raw_headers if k.lower() == b"set-cookie"]
        varies = [v for k, v in head.raw_headers if k.lower() == b"vary"]
        self.assertEqual(
            cookies,
            [b"a=1; HttpOnly; Path=/", b"b=2; HttpOnly; Path=/"],
        )
        self.assertEqual(varies, [b"Accept", b"Accept-Encoding"])


class Issue3457BadSpineTenantIdFailClosedTest(unittest.TestCase):
    """[P1] #3457: empty/malformed/urn:uuid/padded SPINE_TENANT_ID fails closed
    HTTP 500 in email_events() and anchored _appeal()."""

    BAD_TENANTS = (
        "",
        "not-a-uuid",
        f"urn:uuid:{TENANT_A}",
        f" {TENANT_A} ",
    )

    def setUp(self):
        self.client = TestClient(api.app, base_url=BASE_URL, raise_server_exceptions=False)
        self.addCleanup(self.client.close)

    def test_email_events_fails_closed_500_on_bad_spine_tenant_id(self):
        for bad in self.BAD_TENANTS:
            with self.subTest(tenant=bad):
                with (
                    mock.patch.dict(os.environ, {"SPINE_TENANT_ID": bad}),
                    mock.patch.object(api, "_conn") as conn_mock,
                ):
                    resp = self.client.post(
                        "/webhooks/email/events",
                        json={"provider_ref": "esp-ref-3457", "event": "Delivery"},
                    )
                self.assertEqual(resp.status_code, 500, resp.text)
                conn_mock.assert_not_called()

    def test_anchored_appeal_fails_closed_500_on_bad_spine_tenant_id(self):
        for bad in self.BAD_TENANTS:
            with self.subTest(tenant=bad):
                with (
                    mock.patch.dict(os.environ, {"SPINE_TENANT_ID": bad}),
                    mock.patch.object(api, "_conn") as conn_mock,
                ):
                    resp = self.client.post(
                        "/api/reports",
                        json={
                            "content_text": "The repair did not hold at North Hall.",
                            "appeal": {"receipt": "fictional-receipt-3457"},
                        },
                    )
                self.assertEqual(resp.status_code, 500, resp.text)
                conn_mock.assert_not_called()


class Issue3481HtmlEscapingSaidAndMountConsoleTest(unittest.TestCase):
    """[P2] #3481: escape over_by_state & _email_stop_html, _said_html KeyError(None),
    forward _mounted_console_index scan, and mount_console 500 handler registration."""

    def test_notice_html_escapes_over_by_state(self):
        markup = api._notice_html(
            "owner@example.edu",
            None,
            None,
            None,
            over_by_state="<img src=x onerror=alert(1)>",
            expired_by_clock=False,
            counted=False,
            said=api._Said(withheld="cannot"),
        )
        self.assertNotIn("<img", markup)
        self.assertIn("&lt;img src=x onerror=alert(1)&gt;", markup)

    def test_email_stop_html_escapes_title_and_lines(self):
        resp = api._email_stop_html(
            "<script>title()</script>",
            "<b>line1</b> & 'quotes'",
            '<img src="x" onerror="y">',
            button=False,
        )
        body = resp.body.decode("utf-8")
        self.assertNotIn("<script>", body)
        self.assertNotIn("<b>", body)
        self.assertNotIn("<img", body)
        self.assertIn("&lt;script&gt;title()&lt;/script&gt;", body)
        self.assertIn("&lt;b&gt;line1&lt;/b&gt; &amp; &#x27;quotes&#x27;", body)

    def test_said_html_defaults_unknown_or_none_withheld_to_cannot(self):
        for withheld in (None, "unexpected_reason", []):
            with self.subTest(withheld=withheld):
                rendered = api._said_html(api._Said(fictional=True, withheld=withheld))
                self.assertIn(api.NOTICE_DRAFTS["cannot"], html.unescape(rendered))

    def test_mounted_console_index_scans_forward_matching_starlette_dispatch(self):
        with tempfile.TemporaryDirectory(prefix="spine-3481-") as tmp:
            root = pathlib.Path(tmp)
            dist_empty = root / "empty"
            dist_empty.mkdir()
            (dist_empty / "assets").mkdir()

            dist_present = root / "present"
            dist_present.mkdir()
            (dist_present / "assets").mkdir()
            (dist_present / "index.html").write_text(SHELL, encoding="utf-8")

            target = FastAPI()
            api.mount_console(target, dist_empty)
            api.mount_console(target, dist_present)

            # Starlette dispatches mount 1 (dist_empty -> 404), so _mounted_console_index
            # must return mount 1's index path and omit broken `<a href="/">` on 404.
            self.assertEqual(api._mounted_console_index(target), dist_empty / "index.html")
            with TestClient(target, base_url=BASE_URL, raise_server_exceptions=False) as client:
                resp = client.get("/", headers=HTML_HDR)
                self.assertEqual(resp.status_code, 404)
                self.assertNotIn('href="/"', resp.text)

    def test_mount_console_registers_browser_server_error_on_custom_app(self):
        with tempfile.TemporaryDirectory(prefix="spine-3481-500-") as tmp:
            dist = pathlib.Path(tmp)
            (dist / "assets").mkdir()
            (dist / "index.html").write_text(SHELL, encoding="utf-8")

            target = FastAPI()

            @target.get("/crash-member")
            def crash_member():
                raise RuntimeError("fictional crash")

            # Pre-build middleware stack to confirm mount_console invalidates it.
            with TestClient(target, base_url=BASE_URL, raise_server_exceptions=False) as pre:
                self.assertEqual(pre.get("/crash-member", headers=HTML_HDR).status_code, 500)

            api.mount_console(target, dist)
            self.assertIs(target.exception_handlers.get(Exception), api.browser_server_error)
            with TestClient(target, base_url=BASE_URL, raise_server_exceptions=False) as post:
                resp = post.get("/crash-member", headers=HTML_HDR)
                self.assertEqual(resp.status_code, 500)
                self.assertIn("<h1>Something went wrong here</h1>", resp.text)
                self.assertIn('call <a href="tel:911">911</a>', resp.text)


class Issue3482RecordFetchValidationAndJoinTest(unittest.TestCase):
    """[P1] #3482: _record_fetch rejects forged object.__new__(uuid.UUID) and
    locks delivery_projections JOIN notices on card_id with page_token IS NOT NULL."""

    def test_record_fetch_rejects_forged_uuid_and_hostile_repr_before_sql(self):
        uninit = object.__new__(uuid.UUID)
        neg_int = object.__new__(uuid.UUID)
        object.__setattr__(neg_int, "int", -1)
        huge_int = object.__new__(uuid.UUID)
        object.__setattr__(huge_int, "int", 1 << 128)
        bool_int = object.__new__(uuid.UUID)
        object.__setattr__(bool_int, "int", True)
        str_int = object.__new__(uuid.UUID)
        object.__setattr__(str_int, "int", "not-an-int")
        sub_uuid = _UuidSubclass(CARD_A)
        hostile = _HostileRepr()

        for bad in (uninit, neg_int, huge_int, bool_int, str_int, sub_uuid, hostile):
            for idx in range(3):
                args = [TENANT_A, DELIV_A, CARD_A]
                args[idx] = bad
                conn = _FakeRecordFetchConn()
                with self.subTest(bad=type(bad).__name__, arg_index=idx):
                    with self.assertRaises(ValueError):
                        api._record_fetch(conn, *args)
                    self.assertEqual(conn.executed, [])

    def test_record_fetch_locks_with_notices_card_id_join_and_page_token_not_null(self):
        conn = _FakeRecordFetchConn(lock_matches=False)
        counted = api._record_fetch(conn, TENANT_A, DELIV_A, CARD_A)
        self.assertFalse(counted)
        lock_sqls = [
            (sql, params)
            for sql, params in conn.executed
            if "from spine.delivery_projections d" in sql.lower()
        ]
        self.assertEqual(len(lock_sqls), 1)
        lock_sql, lock_params = lock_sqls[0]
        low = " ".join(lock_sql.split()).lower()
        self.assertIn("join spine.notices n", low)
        self.assertIn("n.card_id = %s", low)
        self.assertIn("d.page_token is not null", low)
        self.assertIn("for update of d", low)
        self.assertEqual(lock_params, (CARD_A, TENANT_A, DELIV_A))
        # No UPDATE or INSERT may execute when lock matches zero rows.
        self.assertFalse(
            any(
                s.lstrip().lower().startswith(("update ", "with ", "insert "))
                for s, _ in conn.executed
            )
        )


class Issue3484NoticePageUnverifiedApprovalTest(unittest.TestCase):
    """[P1] #3484: GET /n/{token} must never display 'Approved by ...' when
    _notice_words fails seal verification (BrokenSeal/ForeignSeal/LegacySeal/MalformedSeal)."""

    def test_notice_page_hides_approver_when_seal_verification_fails(self):
        future = datetime.now(timezone.utc) + timedelta(days=2)
        approved_at = datetime(2026, 12, 16, 12, 0, tzinfo=timezone.utc)
        for exc_cls, state, validity in [
            (e, s, v)
            for e in (BrokenSeal, ForeignSeal, LegacySeal, MalformedSeal)
            for s, v in (("notice_active", "This notice is valid until"),
                         ("notice_resolved", "Its recorded expiry was"))
        ]:
            with self.subTest(seal_error=exc_cls.__name__, state=state):
                cur = mock.MagicMock()
                cur.__enter__.return_value = cur
                last_sql = [""]

                def _exec(sql, params=None):
                    last_sql[0] = " ".join(str(sql).split()).lower()

                def _fetchone():
                    if "select spine.current_tenant()" in last_sql[0]:
                        return (TENANT_A,)
                    if "select synthetic from spine.tenants" in last_sql[0]:
                        return (True,)
                    if "from spine.delivery_projections d" in last_sql[0] and "a.approver_ref" in last_sql[0]:
                        return (
                            DELIV_A,
                            "safety-desk@example.edu",
                            future,
                            state,
                            "chief-approver@example.edu",
                            approved_at,
                            CARD_A,
                        )
                    return (
                        NOTICE_A,
                        False,
                        {"rendered_body": "Fictional notice"},
                        b"\x00" * 32,
                        "rel-1",
                        "tpl-1",
                        {},
                        "Fictional instruction",
                        [],
                    )

                cur.execute.side_effect = _exec
                cur.fetchone.side_effect = _fetchone

                conn = mock.MagicMock()
                conn.__enter__.return_value = conn
                conn.cursor.return_value = cur
                conn.transaction.return_value = contextlib.nullcontext()
                conn.info = SimpleNamespace(
                    transaction_status=psycopg.pq.TransactionStatus.IDLE
                )

                client = TestClient(api.app, base_url=BASE_URL, raise_server_exceptions=False)
                self.addCleanup(client.close)
                with (
                    mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_A}),
                    mock.patch.object(api, "_conn", return_value=conn),
                    mock.patch.object(api, "_record_fetch", return_value=False),
                    mock.patch.object(api, "verified_signed_words", side_effect=exc_cls("fictional")),
                ):
                    resp = client.get(f"/n/{TOKEN_A}")
                self.assertEqual(resp.status_code, 200, resp.text)
                self.assertNotIn("Approved by", resp.text)
                self.assertNotIn("chief-approver@example.edu", resp.text)
                # The approval is neither shown nor denied.
                self.assertIn("<p>Owner: safety-desk@example.edu.</p>"
                              f"<p>{validity} ", resp.text)

    def test_notice_page_hides_approver_on_withdrawn_rejected_and_unknown_states(self):
        future = datetime.now(timezone.utc) + timedelta(days=2)
        approved_at = datetime(2026, 12, 16, 12, 0, tzinfo=timezone.utc)
        expected_admitted = set(api.LIVE_STATES | api.SHOWN_WHEN_OVER)
        for state in ("withdrawn", "rejected", "unknown_future_state"):
            with self.subTest(notice_state=state):
                cur = mock.MagicMock()
                cur.__enter__.return_value = cur
                last_sql = [""]
                seen_join_sql: list[str] = []

                def _exec(sql, params=None):
                    low = " ".join(str(sql).split()).lower()
                    last_sql[0] = low
                    if "from spine.delivery_projections d" in low and "a.approver_ref" in low:
                        seen_join_sql.append(low)

                def _fetchone(st=state):
                    if "select spine.current_tenant()" in last_sql[0]:
                        return (TENANT_A,)
                    if "select synthetic from spine.tenants" in last_sql[0]:
                        return (True,)
                    if "from spine.delivery_projections d" in last_sql[0] and "a.approver_ref" in last_sql[0]:
                        match = re.search(
                            r"left join spine\.approvals\b.*?and n\.state in \(([^)]+)\)",
                            last_sql[0],
                        )
                        admitted = (
                            set(re.findall(r"'([^']+)'", match.group(1)))
                            if match is not None
                            else None
                        )
                        join_matched = admitted is None or st in admitted
                        return (
                            DELIV_A,
                            "safety-desk@example.edu",
                            future,
                            st,
                            "chief-approver@example.edu" if join_matched else None,
                            approved_at if join_matched else None,
                            CARD_A,
                        )
                    return None

                cur.execute.side_effect = _exec
                cur.fetchone.side_effect = _fetchone

                conn = mock.MagicMock()
                conn.__enter__.return_value = conn
                conn.cursor.return_value = cur
                conn.transaction.return_value = contextlib.nullcontext()
                conn.info = SimpleNamespace(
                    transaction_status=psycopg.pq.TransactionStatus.IDLE
                )

                client = TestClient(api.app, base_url=BASE_URL, raise_server_exceptions=False)
                self.addCleanup(client.close)
                with (
                    mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_A}),
                    mock.patch.object(api, "_conn", return_value=conn),
                    mock.patch.object(api, "_record_fetch", return_value=False),
                ):
                    resp = client.get(f"/n/{TOKEN_A}")
                self.assertEqual(len(seen_join_sql), 1)
                match = re.search(
                    r"left join spine\.approvals\b.*?and n\.state in \(([^)]+)\)",
                    seen_join_sql[0],
                )
                self.assertIsNotNone(match, seen_join_sql[0])
                admitted = set(re.findall(r"'([^']+)'", match.group(1)))
                self.assertEqual(admitted, expected_admitted)
                self.assertNotIn("withdrawn", admitted)
                self.assertNotIn("rejected", admitted)
                self.assertEqual(resp.status_code, 200, resp.text)
                self.assertNotIn("Approved by", resp.text)
                self.assertNotIn("chief-approver@example.edu", resp.text)
                self.assertIn("carries no recorded approval", resp.text)

    def test_notice_page_hides_approver_on_corrected_notice_with_invalid_seal(self):
        future = datetime.now(timezone.utc) + timedelta(days=2)
        approved_at = datetime(2026, 12, 16, 12, 0, tzinfo=timezone.utc)
        correction_id = "00000000-0000-4000-8000-000000005599"

        def _make_conn():
            cur = mock.MagicMock()
            cur.__enter__.return_value = cur
            last_sql = [""]

            def _exec(sql, params=None):
                last_sql[0] = " ".join(str(sql).split()).lower()

            def _fetchone():
                if "select spine.current_tenant()" in last_sql[0]:
                    return (TENANT_A,)
                if "select synthetic from spine.tenants" in last_sql[0]:
                    return (True,)
                if "from spine.delivery_projections d" in last_sql[0] and "a.approver_ref" in last_sql[0]:
                    return (
                        DELIV_A,
                        "safety-desk@example.edu",
                        future,
                        "notice_active",
                        "chief-approver@example.edu",
                        approved_at,
                        CARD_A,
                    )
                return (
                    NOTICE_A,
                    False,
                    {"rendered_body": "Fictional notice"},
                    b"\x00" * 32,
                    "rel-1",
                    "tpl-1",
                    {},
                    "Fictional instruction",
                    [correction_id],
                )

            cur.execute.side_effect = _exec
            cur.fetchone.side_effect = _fetchone
            conn = mock.MagicMock()
            conn.__enter__.return_value = conn
            conn.cursor.return_value = cur
            conn.transaction.return_value = contextlib.nullcontext()
            conn.info = SimpleNamespace(
                transaction_status=psycopg.pq.TransactionStatus.IDLE
            )
            return conn

        client = TestClient(api.app, base_url=BASE_URL, raise_server_exceptions=False)
        self.addCleanup(client.close)

        for exc_cls, expected_cls in (
            (BrokenSeal, "(seal)"),
            (ForeignSeal, "(belt)"),
            (LegacySeal, "(legacy)"),
            (MalformedSeal, "(malformed)"),
        ):
            with self.subTest(corrected_seal_error=exc_cls.__name__):
                with (
                    mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_A}),
                    mock.patch.object(api, "_conn", return_value=_make_conn()),
                    mock.patch.object(api, "_record_fetch", return_value=False),
                    mock.patch.object(api, "verified_signed_words", side_effect=exc_cls("fictional")),
                    self.assertLogs("packages.spine.api.app", level="ERROR") as log_cm,
                ):
                    resp = client.get(f"/n/{TOKEN_A}")
                self.assertTrue(
                    any(f"were withheld {expected_cls}" in msg for msg in log_cm.output),
                    log_cm.output,
                )
                self.assertEqual(resp.status_code, 200, resp.text)
                body = html.unescape(resp.text)
                self.assertIn(api.NOTICE_DRAFTS["corrected"], body)
                self.assertNotIn("Approved by", body)
                self.assertNotIn("chief-approver@example.edu", body)
                self.assertIn("<p>Owner: safety-desk@example.edu.</p>"
                              "<p>This notice is valid until ", body)

        # Positive control: valid seal on corrected notice preserves approver attribution.
        with (
            mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_A}),
            mock.patch.object(api, "_conn", return_value=_make_conn()),
            mock.patch.object(api, "_record_fetch", return_value=False),
            mock.patch.object(api, "verified_signed_words", return_value="Fictional notice"),
        ):
            resp_ok = client.get(f"/n/{TOKEN_A}")
        self.assertEqual(resp_ok.status_code, 200, resp_ok.text)
        body_ok = html.unescape(resp_ok.text)
        self.assertIn(api.NOTICE_DRAFTS["corrected"], body_ok)
        self.assertIn("Approved by chief-approver@example.edu on ", body_ok)


if __name__ == "__main__":
    unittest.main()
