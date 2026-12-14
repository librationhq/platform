"""Regression witnesses for #2707: security headers on early 400/413 responses
from `packages.spine.api.body_limit`.

Zero-DB tests driving the real FastAPI/ASGI public entry point
(`packages.spine.api.app.app`) and standalone `console_api.router` with
fictional data only (`example.edu`).
"""
from __future__ import annotations

import asyncio
import json
import pathlib
import sys
import unittest
from collections import Counter
from contextlib import contextmanager

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from fastapi import FastAPI, HTTPException, Request  # noqa: E402

from packages.spine.api import app as api  # noqa: E402
from packages.spine.api import ask_door, body_limit, console_api, session  # noqa: E402

TENANT_ID = "00000000-0000-4000-8000-000000000001"
FICTIONAL_UUID = "00000000-0000-4000-8000-0000000000aa"
FICTIONAL_RECEIPT = "A" * 43
FICTIONAL_STOP_TOKEN = "stop-token-fictional-2707"

GENERAL_CAP = body_limit.DEFAULT_MAX_BODY_BYTES
HANDOFF_CAP = body_limit.HANDOFF_MAX_BODY_BYTES

EXPECTED_BASE_HEADERS = {
    b"cache-control": b"no-store",
    b"referrer-policy": b"no-referrer",
    b"x-content-type-options": b"nosniff",
    b"x-robots-tag": b"noindex, nofollow, noarchive",
}

FICTIONAL_OPERATOR = session.WitnessedOperator(
    operator_id="00000000-0000-4000-8000-000000000002",
    handle="dean-rivera",
    display_name="Dean Rivera (fictional)",
    tenant_id=TENANT_ID,
    campus="Meridian Ridge",
)


def _run_asgi_raw(
    asgi_app,
    method: str,
    path: str,
    *,
    headers: list[tuple[bytes, bytes]] | None = None,
    chunks: list[bytes] | None = None,
    root_path: str = "",
) -> tuple[int, list[tuple[bytes, bytes]], bytes, int, int]:
    """Drive an ASGI app directly and return the raw wire header list so tests
    can verify both exact header values and zero duplicate headers."""
    raw_headers = list(headers or [])
    stream_chunks = list(chunks) if chunks is not None else [b""]
    receive_calls = 0
    bytes_read = 0
    idx = 0

    async def receive():
        nonlocal receive_calls, bytes_read, idx
        receive_calls += 1
        if idx < len(stream_chunks):
            piece = stream_chunks[idx]
            idx += 1
            bytes_read += len(piece)
            return {
                "type": "http.request",
                "body": piece,
                "more_body": idx < len(stream_chunks),
            }
        return {"type": "http.request", "body": b"", "more_body": False}

    status = 0
    resp_headers: list[tuple[bytes, bytes]] = []
    body_parts: list[bytes] = []

    async def send(message):
        nonlocal status
        if message["type"] == "http.response.start":
            status = message["status"]
            resp_headers.extend(
                (k.lower(), v) for k, v in message.get("headers", [])
            )
        elif message["type"] == "http.response.body":
            body_parts.append(message.get("body", b""))

    scope = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": method,
        "scheme": "http",
        "path": path,
        "raw_path": path.encode("ascii"),
        "root_path": root_path,
        "query_string": b"",
        "headers": raw_headers,
        "client": ("127.0.0.1", 50000),
        "server": ("example.edu", 80),
    }
    asyncio.run(asgi_app(scope, receive, send))
    return status, resp_headers, b"".join(body_parts), receive_calls, bytes_read


@contextmanager
def _with_operator(target_app: FastAPI):
    prev = target_app.dependency_overrides.get(session.require_operator)
    target_app.dependency_overrides[session.require_operator] = lambda: FICTIONAL_OPERATOR
    try:
        yield
    finally:
        if prev is None:
            target_app.dependency_overrides.pop(session.require_operator, None)
        else:
            target_app.dependency_overrides[session.require_operator] = prev


class BodyLimit2707SecurityHeadersTests(unittest.TestCase):
    """Issue #2707: early 400/413 body-limit rejections outside DoorPolicy must
    carry full security headers, Vary: Cookie on console/session paths, and
    never duplicate headers on /ask."""

    def _assert_no_duplicate_headers(
        self, raw_headers: list[tuple[bytes, bytes]], context: str,
    ) -> dict[bytes, bytes]:
        counts = Counter(k for k, _v in raw_headers)
        dups = {k.decode("latin-1"): n for k, n in counts.items() if n > 1}
        self.assertEqual(dups, {}, f"{context}: duplicate response headers: {dups}")
        return dict(raw_headers)

    def _assert_base_security_headers(
        self,
        raw_headers: list[tuple[bytes, bytes]],
        context: str,
        *,
        expect_vary_cookie: bool,
    ) -> dict[bytes, bytes]:
        hdrs = self._assert_no_duplicate_headers(raw_headers, context)
        for name, expected in EXPECTED_BASE_HEADERS.items():
            self.assertEqual(
                hdrs.get(name),
                expected,
                f"{context}: expected {name.decode()}={expected.decode()!r}, got {hdrs.get(name)!r}",
            )
        if expect_vary_cookie:
            self.assertEqual(
                hdrs.get(b"vary"),
                b"Cookie",
                f"{context}: expected Vary: Cookie, got {hdrs.get(b'vary')!r}",
            )
        else:
            self.assertNotIn(
                b"vary",
                hdrs,
                f"{context}: unexpected Vary header on non-console/non-session path: {hdrs.get(b'vary')!r}",
            )
        return hdrs

    def test_header_values_match_app_page_and_ask_door_parity(self):
        expected_from_app = {
            k.lower().encode("ascii"): v.encode("ascii")
            for k, v in api._PAGE_HEADERS.items()
        }
        expected_from_app[b"x-robots-tag"] = api._NOTICE_PAGE_HEADERS["X-Robots-Tag"].encode("ascii")
        expected_from_ask = {
            k.lower().encode("ascii"): ask_door.HEADERS[k].encode("ascii")
            for k in ("Cache-Control", "Referrer-Policy", "X-Content-Type-Options", "X-Robots-Tag")
        }
        self.assertEqual(EXPECTED_BASE_HEADERS, expected_from_app)
        self.assertEqual(EXPECTED_BASE_HEADERS, expected_from_ask)

    def test_capability_doors_400_and_413_content_length_carry_security_headers(self):
        capability_cases = (
            ("POST", f"/r/{FICTIONAL_RECEIPT}"),
            ("GET", f"/r/{FICTIONAL_RECEIPT}"),
            ("POST", f"/n/{FICTIONAL_UUID}/yes"),
            ("GET", f"/n/{FICTIONAL_UUID}"),
            ("POST", f"/stop-email/{FICTIONAL_STOP_TOKEN}"),
            ("GET", f"/stop-email/{FICTIONAL_STOP_TOKEN}"),
            ("HEAD", f"/r/{FICTIONAL_RECEIPT}"),
        )
        error_inputs = (
            ("400_malformed", 400, [(b"content-length", b"not-a-number")]),
            ("400_duplicate", 400, [(b"content-length", b"10"), (b"content-length", b"10")]),
            ("413_oversized", 413, [(b"content-length", str(GENERAL_CAP + 1).encode("ascii"))]),
        )
        for method, path in capability_cases:
            for label, expected_status, cl_hdrs in error_inputs:
                ctx = f"{method} {path} [{label}]"
                with self.subTest(case=ctx):
                    status, raw_hdrs, body, calls, _ = _run_asgi_raw(
                        api.app,
                        method,
                        path,
                        headers=[(b"content-type", b"application/x-www-form-urlencoded"), *cl_hdrs],
                        chunks=[b"why=never-read"],
                    )
                    self.assertEqual(status, expected_status, f"{ctx}: body={body!r}")
                    self.assertEqual(calls, 0, f"{ctx}: receive() must not run")
                    if method == "HEAD":
                        self.assertEqual(body, b"")
                    else:
                        self.assertIn("detail", json.loads(body))
                    self._assert_base_security_headers(
                        raw_hdrs, ctx, expect_vary_cookie=False,
                    )

    def test_console_and_session_400_and_413_content_length_include_vary_cookie(self):
        auth_cases = (
            ("POST", "/api/console/emergency-handoff/artifacts", "", HANDOFF_CAP + 1),
            ("POST", "/api/console/emergency-handoff/artifacts", "/spine", HANDOFF_CAP + 1),
            ("POST", "/api/console/session/login", "", GENERAL_CAP + 1),
            ("POST", "/session/login", "", GENERAL_CAP + 1),
            ("POST", "/session/login", "/spine", GENERAL_CAP + 1),
            ("HEAD", "/api/console/session/login", "", GENERAL_CAP + 1),
        )
        for method, path, root_path, oversized_len in auth_cases:
            wire_path = f"{root_path}{path}" if root_path else path
            for label, expected_status, cl_hdrs in (
                ("400_malformed", 400, [(b"content-length", b"-5")]),
                ("413_oversized", 413, [(b"content-length", str(oversized_len).encode("ascii"))]),
            ):
                ctx = f"{method} {wire_path} (root={root_path!r}) [{label}]"
                with self.subTest(case=ctx):
                    status, raw_hdrs, body, calls, _ = _run_asgi_raw(
                        api.app,
                        method,
                        wire_path,
                        root_path=root_path,
                        headers=[(b"content-type", b"application/json"), *cl_hdrs],
                        chunks=[b"{}"],
                    )
                    self.assertEqual(status, expected_status, f"{ctx}: body={body!r}")
                    self.assertEqual(calls, 0, f"{ctx}: receive() must not run")
                    self._assert_base_security_headers(
                        raw_hdrs, ctx, expect_vary_cookie=True,
                    )

        # Sibling prefixes that are NOT /api/console or /session must NOT get Vary: Cookie.
        for path in ("/api/console-other", "/sessions", "/api/reports"):
            ctx = f"POST {path} [413_non_console]"
            with self.subTest(case=ctx):
                status, raw_hdrs, _body, calls, _ = _run_asgi_raw(
                    api.app,
                    "POST",
                    path,
                    headers=[
                        (b"content-type", b"application/json"),
                        (b"content-length", str(GENERAL_CAP + 1).encode("ascii")),
                    ],
                    chunks=[b"{}"],
                )
                self.assertEqual(status, 413)
                self.assertEqual(calls, 0)
                self._assert_base_security_headers(
                    raw_hdrs, ctx, expect_vary_cookie=False,
                )

    def test_chunked_streaming_413_carries_security_headers_across_doors(self):
        # 1) /r/{receipt} chunked > 256 KiB via FastAPI route reading req.body()
        chunk_16k = [b"a" * 16_384 for _ in range(20)]
        status_r, hdrs_r, body_r, calls_r, bytes_r = _run_asgi_raw(
            api.app,
            "POST",
            f"/r/{FICTIONAL_RECEIPT}",
            headers=[
                (b"content-type", b"application/x-www-form-urlencoded"),
                (b"transfer-encoding", b"chunked"),
            ],
            chunks=chunk_16k,
        )
        self.assertEqual(status_r, 413, body_r)
        self.assertLessEqual(bytes_r, GENERAL_CAP + 16_384)
        self.assertLess(calls_r, len(chunk_16k))
        self._assert_base_security_headers(
            hdrs_r, "chunked POST /r/{receipt}", expect_vary_cookie=False,
        )

        # 2) /api/console/emergency-handoff/artifacts chunked > 16 KiB
        chunk_4k = [b" " * 4_096 for _ in range(10)]
        with _with_operator(api.app):
            status_h, hdrs_h, body_h, calls_h, bytes_h = _run_asgi_raw(
                api.app,
                "POST",
                "/api/console/emergency-handoff/artifacts",
                headers=[
                    (b"content-type", b"application/json"),
                    (b"transfer-encoding", b"chunked"),
                ],
                chunks=chunk_4k,
            )
        self.assertEqual(status_h, 413, body_h)
        self.assertLessEqual(bytes_h, HANDOFF_CAP + 4_096)
        self.assertLess(calls_h, len(chunk_4k))
        self._assert_base_security_headers(
            hdrs_h,
            "chunked POST /api/console/emergency-handoff/artifacts",
            expect_vary_cookie=True,
        )

        # 3) /api/console/session/login chunked > 256 KiB
        status_s, hdrs_s, body_s, calls_s, bytes_s = _run_asgi_raw(
            api.app,
            "POST",
            "/api/console/session/login",
            headers=[
                (b"content-type", b"application/json"),
                (b"transfer-encoding", b"chunked"),
            ],
            chunks=chunk_16k,
        )
        self.assertEqual(status_s, 413, body_s)
        self.assertLessEqual(bytes_s, GENERAL_CAP + 16_384)
        self.assertLess(calls_s, len(chunk_16k))
        self._assert_base_security_headers(
            hdrs_s,
            "chunked POST /api/console/session/login",
            expect_vary_cookie=True,
        )

        # 4) Bare ASGI fallback (_send_json_error after catching StarletteHTTPException)
        #    for capability and session paths that stream past the cap.
        async def raw_reader(_scope, receive, send):
            while True:
                msg = await receive()
                if not msg.get("more_body", False):
                    break
            await send({"type": "http.response.start", "status": 200, "headers": []})
            await send({"type": "http.response.body", "body": b"ok"})

        wrapped = body_limit.RequestBodyLimitMiddleware(
            raw_reader, default_max_bytes=1024, handoff_max_bytes=1024,
        )
        for path, want_vary in (
            (f"/n/{FICTIONAL_UUID}/yes", False),
            (f"/stop-email/{FICTIONAL_STOP_TOKEN}", False),
            ("/session/login", True),
            ("/api/console/emergency-handoff/artifacts", True),
        ):
            ctx = f"standalone chunked POST {path}"
            with self.subTest(case=ctx):
                st, hdrs, raw_b, _, _ = _run_asgi_raw(
                    wrapped,
                    "POST",
                    path,
                    chunks=[b"x" * 512 for _ in range(10)],
                )
                self.assertEqual(st, 413, raw_b)
                self._assert_base_security_headers(
                    hdrs, ctx, expect_vary_cookie=want_vary,
                )

    def test_ask_door_400_and_413_have_all_six_door_policy_headers_with_zero_duplicates(self):
        expected_ask = {
            k.lower().encode("latin-1"): v.encode("latin-1")
            for k, v in ask_door.HEADERS.items()
        }
        cases = (
            ("POST", "/ask", "400_malformed", 400, [(b"content-length", b"bad")], [b"words=a"]),
            ("POST", "/ask", "413_oversized", 413, [(b"content-length", str(GENERAL_CAP + 1).encode("ascii"))], [b"words=a"]),
            ("POST", "/ask/report", "400_malformed", 400, [(b"content-length", b"10"), (b"content-length", b"20")], [b"words=a"]),
            ("POST", "/ask/report", "413_oversized", 413, [(b"content-length", str(GENERAL_CAP + 1).encode("ascii"))], [b"words=a"]),
            ("POST", "/ask", "413_chunked", 413, [(b"transfer-encoding", b"chunked")], [b"w" * 16_384 for _ in range(20)]),
            ("POST", "/ask/report", "413_chunked", 413, [(b"transfer-encoding", b"chunked")], [b"w" * 16_384 for _ in range(20)]),
        )
        for method, path, label, expected_status, extra_hdrs, chunks in cases:
            ctx = f"{method} {path} [{label}]"
            with self.subTest(case=ctx):
                status, raw_hdrs, body, _, _ = _run_asgi_raw(
                    api.app,
                    method,
                    path,
                    headers=[
                        (b"content-type", b"application/x-www-form-urlencoded"),
                        *extra_hdrs,
                    ],
                    chunks=chunks,
                )
                self.assertEqual(status, expected_status, f"{ctx}: body={body!r}")
                hdrs = self._assert_no_duplicate_headers(raw_hdrs, ctx)
                for name, expected in expected_ask.items():
                    self.assertEqual(
                        hdrs.get(name),
                        expected,
                        f"{ctx}: missing/mismatched DoorPolicy header {name.decode()}",
                    )
                self.assertNotIn(b"vary", hdrs, f"{ctx}: /ask must not emit Vary: Cookie")

    def test_read_bounded_body_standalone_400_and_413_carry_security_headers(self):
        bare = FastAPI()
        bare.include_router(console_api.router)
        path = "/api/console/emergency-handoff/artifacts"

        with _with_operator(bare):
            # 1) Malformed Content-Length -> 400 via read_bounded_body
            st_400, hdrs_400, body_400, _, _ = _run_asgi_raw(
                bare,
                "POST",
                path,
                headers=[
                    (b"content-type", b"application/json"),
                    (b"content-length", b"not-int"),
                ],
                chunks=[b"{}"],
            )
            self.assertEqual(st_400, 400, body_400)
            self._assert_base_security_headers(
                hdrs_400, "standalone read_bounded_body 400", expect_vary_cookie=True,
            )

            # 2) Oversized Content-Length -> 413 via read_bounded_body
            st_413_cl, hdrs_413_cl, body_413_cl, _, _ = _run_asgi_raw(
                bare,
                "POST",
                path,
                headers=[
                    (b"content-type", b"application/json"),
                    (b"content-length", str(HANDOFF_CAP + 1).encode("ascii")),
                ],
                chunks=[b"{}"],
            )
            self.assertEqual(st_413_cl, 413, body_413_cl)
            self._assert_base_security_headers(
                hdrs_413_cl, "standalone read_bounded_body 413 CL", expect_vary_cookie=True,
            )

            # 3) Chunked streaming > 16 KiB -> 413 via read_bounded_body
            st_413_ch, hdrs_413_ch, body_413_ch, _, _ = _run_asgi_raw(
                bare,
                "POST",
                path,
                headers=[
                    (b"content-type", b"application/json"),
                    (b"transfer-encoding", b"chunked"),
                ],
                chunks=[b" " * 4_096 for _ in range(10)],
            )
            self.assertEqual(st_413_ch, 413, body_413_ch)
            self._assert_base_security_headers(
                hdrs_413_ch, "standalone read_bounded_body 413 stream", expect_vary_cookie=True,
            )

        # 4) Cached req._body > max_bytes raises HTTPException(413) with headers
        req = Request({
            "type": "http",
            "method": "POST",
            "path": path,
            "headers": [],
        })
        req._body = b"x" * (HANDOFF_CAP + 1)
        with self.assertRaises(HTTPException) as cm:
            asyncio.run(body_limit.read_bounded_body(req, max_bytes=HANDOFF_CAP))
        self.assertEqual(cm.exception.status_code, 413)
        exc_hdrs = {
            k.lower().encode("ascii"): v.encode("ascii")
            for k, v in (cm.exception.headers or {}).items()
        }
        for name, expected in EXPECTED_BASE_HEADERS.items():
            self.assertEqual(exc_hdrs.get(name), expected)
        self.assertEqual(exc_hdrs.get(b"vary"), b"Cookie")


if __name__ == "__main__":
    unittest.main()
