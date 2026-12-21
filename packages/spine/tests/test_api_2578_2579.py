"""Regression witnesses for #2579 (streaming ASGI request-body cap & bounded
emergency-handoff reads) and #2578 (ASCII-only SMS consent/help keyword law).

Zero-DB tests driving the real FastAPI/ASGI public entry point
(`packages.spine.api.app.app`) and `console_api.router` with fictional data
only (`example.edu`, `+12015550140`, `555-01xx`).
"""
from __future__ import annotations

import asyncio
import hashlib
import hmac
import json
import os
import pathlib
import sys
import unittest
from contextlib import contextmanager
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from fastapi import FastAPI  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from packages.spine import consent_commands  # noqa: E402
from packages.spine.api import app as api  # noqa: E402
from packages.spine.api import ask_door, console_api, session  # noqa: E402

TENANT_ID = "00000000-0000-4000-8000-000000000001"
FICTIONAL_ID = "00000000-0000-4000-8000-0000000000aa"
FICTIONAL_PHONE = "+12015550140"
SMS_SECRET = "fictional-sms-webhook-key-2579"
EMAIL_SECRET = "fictional-email-webhook-key-2579"

GENERAL_CAP = 262_144   # 256 KiB
HANDOFF_CAP = 16_384    # 16 KiB (matches triage/handoff.py::parse_body)

UNAUTH_JSON_DOORS = (
    "/api/reports",
    "/webhooks/sms/inbound",
    "/webhooks/email/events",
    f"/api/reports/{FICTIONAL_ID}/deflection-rendered",
    "/api/console/session/login",
)

HANDOFF_ROUTES = (
    "/api/console/emergency-handoff/artifacts",
    f"/api/console/emergency-handoff/artifacts/{FICTIONAL_ID}/revoke",
    f"/api/console/emergency-handoffs/{FICTIONAL_ID}/claim",
)

FICTIONAL_OPERATOR = session.WitnessedOperator(
    operator_id="00000000-0000-4000-8000-000000000002",
    handle="dean-rivera",
    display_name="Dean Rivera (fictional)",
    tenant_id=TENANT_ID,
    campus="Meridian Ridge",
)


def _hmac_sha256(secret: str, raw_body: bytes) -> str:
    digest = hmac.new(secret.encode("utf-8"), raw_body, hashlib.sha256).hexdigest()
    return f"sha256={digest}"


def _run_asgi(
    asgi_app,
    method: str,
    path: str,
    *,
    headers: list[tuple[bytes, bytes]] | None = None,
    chunks: list[bytes] | None = None,
    root_path: str = "",
) -> tuple[int, dict[bytes, bytes], bytes, int, int]:
    """Drive an ASGI app directly so tests can send raw/duplicate/spoofed
    Content-Length headers and chunked streams, and measure exact receive()
    invocations and cumulative bytes read before rejection."""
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
    resp_headers: dict[bytes, bytes] = {}
    body_parts: list[bytes] = []

    async def send(message):
        nonlocal status
        if message["type"] == "http.response.start":
            status = message["status"]
            for k, v in message.get("headers", []):
                resp_headers[k.lower()] = v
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
def _clean_env(**overrides: str):
    keys = (
        "SPINE_TENANT_ID",
        "SPINE_WEBHOOK_REQUIRE_SIGNATURE",
        "SPINE_SMS_WEBHOOK_SECRET",
        "SPINE_SMS_WEBHOOK_URL",
        "SPINE_EMAIL_WEBHOOK_SECRET",
    )
    saved = {k: os.environ.get(k) for k in keys}
    try:
        for k in keys:
            os.environ.pop(k, None)
        os.environ["SPINE_TENANT_ID"] = TENANT_ID
        for k, v in overrides.items():
            os.environ[k] = v
        yield
    finally:
        for k, prev in saved.items():
            if prev is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = prev


@contextmanager
def _with_operator(target_app: FastAPI):
    prev_op = target_app.dependency_overrides.get(session.require_operator)
    prev_handoff = target_app.dependency_overrides.get(
        console_api._require_non_shield_handoff_operator
    )
    target_app.dependency_overrides[session.require_operator] = lambda: FICTIONAL_OPERATOR
    target_app.dependency_overrides[
        console_api._require_non_shield_handoff_operator
    ] = lambda: FICTIONAL_OPERATOR
    try:
        yield
    finally:
        if prev_op is None:
            target_app.dependency_overrides.pop(session.require_operator, None)
        else:
            target_app.dependency_overrides[session.require_operator] = prev_op
        if prev_handoff is None:
            target_app.dependency_overrides.pop(
                console_api._require_non_shield_handoff_operator, None
            )
        else:
            target_app.dependency_overrides[
                console_api._require_non_shield_handoff_operator
            ] = prev_handoff


class _FakeCursor:
    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def execute(self, *_args, **_kwargs):
        return None

    def fetchone(self):
        return (False,)

    def fetchall(self):
        return []


class _FakeConn:
    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def cursor(self):
        return _FakeCursor()


class BodyLimit2579Tests(unittest.TestCase):
    """Issue #2579: streaming ASGI body-size caps across unauthenticated JSON
    doors and the 3 emergency-handoff console routes."""

    def test_oversized_content_length_rejected_before_receive_on_all_unauth_doors(self):
        for path in UNAUTH_JSON_DOORS:
            for cl in (str(GENERAL_CAP + 1), str(512 * 1024 * 1024)):
                with self.subTest(path=path, content_length=cl):
                    status, _hdrs, raw, calls, nbytes = _run_asgi(
                        api.app,
                        "POST",
                        path,
                        headers=[
                            (b"content-type", b"application/json"),
                            (b"content-length", cl.encode("ascii")),
                        ],
                        chunks=[b'{"content_text":"never read"}'],
                    )
                    self.assertEqual(status, 413, raw)
                    self.assertEqual(calls, 0, "receive() must not be called on oversized Content-Length")
                    self.assertEqual(nbytes, 0)
                    self.assertEqual(json.loads(raw), {"detail": "Request body too large."})

    def test_oversized_content_length_rejected_at_16kib_on_three_handoff_routes(self):
        cases = [
            (route, "") for route in HANDOFF_ROUTES
        ] + [
            (HANDOFF_ROUTES[0] + "/", ""),
            ("/spine" + HANDOFF_ROUTES[0], "/spine"),
            ("/spine" + HANDOFF_ROUTES[1], "/spine"),
            ("/spine" + HANDOFF_ROUTES[2], "/spine"),
        ]
        for path, root_path in cases:
            with self.subTest(path=path, root_path=root_path):
                status, _hdrs, raw, calls, nbytes = _run_asgi(
                    api.app,
                    "POST",
                    path,
                    root_path=root_path,
                    headers=[
                        (b"content-type", b"application/json"),
                        (b"content-length", str(HANDOFF_CAP + 1).encode("ascii")),
                    ],
                    chunks=[b'{"reason":"never read"}'],
                )
                self.assertEqual(status, 413, raw)
                self.assertEqual(calls, 0, "receive() must not be called on >16 KiB handoff Content-Length")
                self.assertEqual(nbytes, 0)

    def test_chunked_stream_aborts_before_buffering_on_all_unauth_doors(self):
        # 64 chunks * 16 KiB = 1 MiB total; must abort as soon as cumulative > 256 KiB.
        chunk_size = 16_384
        chunks = [b"x" * chunk_size for _ in range(64)]
        for path in UNAUTH_JSON_DOORS:
            with self.subTest(path=path):
                status, _hdrs, raw, calls, nbytes = _run_asgi(
                    api.app,
                    "POST",
                    path,
                    headers=[
                        (b"content-type", b"application/json"),
                        (b"transfer-encoding", b"chunked"),
                    ],
                    chunks=chunks,
                )
                self.assertEqual(status, 413, raw)
                self.assertLessEqual(
                    nbytes,
                    GENERAL_CAP + chunk_size,
                    f"{path}: read {nbytes} bytes instead of aborting promptly at {GENERAL_CAP}",
                )
                self.assertLess(calls, len(chunks), "stream was drained instead of aborted early")

    def test_chunked_stream_aborts_at_16kib_on_three_handoff_routes(self):
        # 64 chunks * 4 KiB = 256 KiB total; handoff cap is 16 KiB (4 chunks fit, 5th aborts).
        chunk_size = 4_096
        chunks = [b" " * chunk_size for _ in range(64)]
        with _with_operator(api.app):
            for path in HANDOFF_ROUTES:
                with self.subTest(path=path):
                    status, _hdrs, raw, calls, nbytes = _run_asgi(
                        api.app,
                        "POST",
                        path,
                        headers=[
                            (b"content-type", b"application/json"),
                            (b"transfer-encoding", b"chunked"),
                        ],
                        chunks=chunks,
                    )
                    self.assertEqual(status, 413, raw)
                    self.assertLessEqual(
                        nbytes,
                        HANDOFF_CAP + chunk_size,
                        f"{path}: read {nbytes} bytes instead of aborting at {HANDOFF_CAP}",
                    )
                    self.assertLess(calls, 10, "handoff stream was not aborted promptly at 16 KiB")

    def test_console_router_standalone_still_caps_handoff_stream_at_16kib(self):
        bare = FastAPI()
        bare.include_router(console_api.router)
        chunk_size = 4_096
        chunks = [b" " * chunk_size for _ in range(32)]
        with _with_operator(bare):
            for path in HANDOFF_ROUTES:
                with self.subTest(path=path):
                    status, _hdrs, raw, calls, nbytes = _run_asgi(
                        bare,
                        "POST",
                        path,
                        headers=[(b"content-type", b"application/json")],
                        chunks=chunks,
                    )
                    self.assertEqual(status, 413, raw)
                    self.assertLessEqual(nbytes, HANDOFF_CAP + chunk_size)
                    self.assertLess(calls, 10)

    def test_spoofed_small_content_length_caught_by_streaming_wrapper(self):
        # Claim Content-Length: 16, stream 400 KiB on /api/reports and 32 KiB on handoff.
        chunk_size = 16_384
        status, _hdrs, raw, calls, nbytes = _run_asgi(
            api.app,
            "POST",
            "/api/reports",
            headers=[
                (b"content-type", b"application/json"),
                (b"content-length", b"16"),
            ],
            chunks=[b"a" * chunk_size for _ in range(32)],
        )
        self.assertEqual(status, 413, raw)
        self.assertLessEqual(nbytes, GENERAL_CAP + chunk_size)
        self.assertLess(calls, 32)

        with _with_operator(api.app):
            status_h, _hdrs_h, raw_h, calls_h, nbytes_h = _run_asgi(
                api.app,
                "POST",
                HANDOFF_ROUTES[0],
                headers=[
                    (b"content-type", b"application/json"),
                    (b"content-length", b"16"),
                ],
                chunks=[b" " * 4_096 for _ in range(16)],
            )
        self.assertEqual(status_h, 413, raw_h)
        self.assertLessEqual(nbytes_h, HANDOFF_CAP + 4_096)
        self.assertLess(calls_h, 16)

    def test_malformed_and_duplicate_content_length_fail_closed(self):
        bad_header_sets = (
            ("negative", [(b"content-length", b"-1")]),
            ("plus_sign", [(b"content-length", b"+10")]),
            ("underscore", [(b"content-length", b"1_000")]),
            ("comma_list", [(b"content-length", b"10, 10")]),
            ("non_numeric", [(b"content-length", b"not-a-number")]),
            ("empty", [(b"content-length", b"")]),
            ("spaces_only", [(b"content-length", b"   ")]),
            ("arabic_indic", [(b"content-length", "\u0661\u0660".encode("utf-8"))]),
            ("duplicate_same", [(b"content-length", b"10"), (b"content-length", b"10")]),
            ("duplicate_diff", [(b"content-length", b"10"), (b"content-length", b"999999")]),
        )
        for name, cl_headers in bad_header_sets:
            with self.subTest(case=name):
                status, _hdrs, raw, calls, _nbytes = _run_asgi(
                    api.app,
                    "POST",
                    "/api/reports",
                    headers=[(b"content-type", b"application/json"), *cl_headers],
                    chunks=[b"{}"],
                )
                self.assertEqual(status, 400, f"{name}: got {status} {raw!r}")
                self.assertEqual(calls, 0)

        # 5000-digit Content-Length exceeds Python int str-digit limit -> must return 413, never 500.
        status_big, _hdrs_big, raw_big, calls_big, _ = _run_asgi(
            api.app,
            "POST",
            "/api/reports",
            headers=[
                (b"content-type", b"application/json"),
                (b"content-length", b"9" * 5000),
            ],
            chunks=[b"{}"],
        )
        self.assertEqual(status_big, 413, raw_big)
        self.assertEqual(calls_big, 0)

    def test_exact_boundary_sizes_pass_cap_and_preserve_existing_contracts(self):
        # 1) Exactly 16384 bytes on emergency-handoff passes body limit (reaches parse_body -> 422 on non-object JSON).
        exact_handoff = b"[]" + b" " * (HANDOFF_CAP - 2)
        self.assertEqual(len(exact_handoff), HANDOFF_CAP)
        with _with_operator(api.app):
            with mock.patch.object(console_api, "_handoff_conn") as conn_mock:
                status, _hdrs, raw, _calls, _nbytes = _run_asgi(
                    api.app,
                    "POST",
                    HANDOFF_ROUTES[0],
                    headers=[
                        (b"content-type", b"application/json"),
                        (b"content-length", str(len(exact_handoff)).encode("ascii")),
                    ],
                    chunks=[exact_handoff],
                )
        self.assertEqual(status, 422, f"exact 16384 bytes must pass 413 cap and reach handoff validation: {raw!r}")
        conn_mock.assert_not_called()

        # 2) Exactly 262144 bytes on /api/reports passes body limit (reaches Pydantic -> 422, not 413).
        prefix = b'{"reporter_ref":"'
        suffix = b'","content_text":"normal report"}'
        exact_general = prefix + b"x" * (GENERAL_CAP - len(prefix) - len(suffix)) + suffix
        self.assertEqual(len(exact_general), GENERAL_CAP)
        status_g, _hdrs_g, raw_g, _c_g, _n_g = _run_asgi(
            api.app,
            "POST",
            "/api/reports",
            headers=[
                (b"content-type", b"application/json"),
                (b"content-length", str(len(exact_general)).encode("ascii")),
            ],
            chunks=[exact_general],
        )
        self.assertEqual(status_g, 422, f"exact 256 KiB must pass 413 cap and reach Pydantic: {raw_g!r}")

    def test_ask_door_413_keeps_all_six_door_policy_headers(self):
        for path in ("/ask", "/ask/report"):
            with self.subTest(path=path):
                status, hdrs, raw, calls, _ = _run_asgi(
                    api.app,
                    "POST",
                    path,
                    headers=[
                        (b"content-type", b"application/x-www-form-urlencoded"),
                        (b"content-length", str(GENERAL_CAP + 1).encode("ascii")),
                    ],
                    chunks=[b"words=never"],
                )
                self.assertEqual(status, 413, raw)
                self.assertEqual(calls, 0)
                for name, expected in ask_door.HEADERS.items():
                    self.assertEqual(
                        hdrs.get(name.lower().encode("latin-1")),
                        expected.encode("latin-1"),
                        f"{path}: missing DoorPolicy header {name} on 413",
                    )

    def test_webhook_signatures_preserved_for_valid_size_and_413_for_oversized(self):
        client = TestClient(api.app, raise_server_exceptions=False)
        with _clean_env(
            SPINE_WEBHOOK_REQUIRE_SIGNATURE="1",
            SPINE_SMS_WEBHOOK_SECRET=SMS_SECRET,
            SPINE_EMAIL_WEBHOOK_SECRET=EMAIL_SECRET,
        ):
            # Valid-size signed SMS webhook still succeeds.
            raw_sms = json.dumps({"from_number": FICTIONAL_PHONE, "body": "STOP"}).encode("utf-8")
            with mock.patch.object(api, "_sms_consent") as consent:
                r = client.post(
                    "/webhooks/sms/inbound",
                    content=raw_sms,
                    headers={
                        "content-type": "application/json",
                        "X-Libration-Signature": _hmac_sha256(SMS_SECRET, raw_sms),
                    },
                )
            self.assertEqual(r.status_code, 200, r.text)
            consent.assert_called_once()

            # Valid-size unsigned SMS webhook still fails with 403.
            r_unauth = client.post(
                "/webhooks/sms/inbound",
                content=raw_sms,
                headers={"content-type": "application/json"},
            )
            self.assertEqual(r_unauth.status_code, 403, r_unauth.text)

            # Oversized SMS & email webhooks (both Content-Length and chunked) return 413 before buffering.
            for path in ("/webhooks/sms/inbound", "/webhooks/email/events"):
                status_cl, _, _, calls_cl, _ = _run_asgi(
                    api.app,
                    "POST",
                    path,
                    headers=[
                        (b"content-type", b"application/json"),
                        (b"content-length", str(GENERAL_CAP + 1).encode("ascii")),
                    ],
                    chunks=[b"{}"],
                )
                self.assertEqual(status_cl, 413, path)
                self.assertEqual(calls_cl, 0, path)

                status_ch, _, _, calls_ch, bytes_ch = _run_asgi(
                    api.app,
                    "POST",
                    path,
                    headers=[
                        (b"content-type", b"application/json"),
                        (b"transfer-encoding", b"chunked"),
                    ],
                    chunks=[b"z" * 16_384 for _ in range(32)],
                )
                self.assertEqual(status_ch, 413, path)
                self.assertLessEqual(bytes_ch, GENERAL_CAP + 16_384, path)
                self.assertLess(calls_ch, 32, path)

    def test_non_http_scopes_pass_through_cleanly(self):
        from packages.spine.api import body_limit

        seen_scopes: list[str] = []

        async def inner(scope, _receive, _send):
            seen_scopes.append(scope["type"])

        wrapped = body_limit.RequestBodyLimitMiddleware(inner)
        for scope_type in ("lifespan", "websocket"):
            asyncio.run(wrapped({"type": scope_type}, None, None))
        self.assertEqual(seen_scopes, ["lifespan", "websocket"])

    def test_chunked_ask_and_receipt_doors_and_standalone_asgi_and_head(self):
        from packages.spine.api import body_limit

        # 1) Chunked > 256 KiB on /ask aborts early with 413 AND keeps all 6 DoorPolicy headers.
        chunk_size = 16_384
        chunks = [b"a" * chunk_size for _ in range(32)]
        status_ask, hdrs_ask, _raw_ask, calls_ask, bytes_ask = _run_asgi(
            api.app,
            "POST",
            "/ask",
            headers=[
                (b"content-type", b"application/x-www-form-urlencoded"),
                (b"transfer-encoding", b"chunked"),
            ],
            chunks=chunks,
        )
        self.assertEqual(status_ask, 413)
        self.assertLessEqual(bytes_ask, GENERAL_CAP + chunk_size)
        self.assertLess(calls_ask, len(chunks))
        for name, expected in ask_door.HEADERS.items():
            self.assertEqual(
                hdrs_ask.get(name.lower().encode("latin-1")),
                expected.encode("latin-1"),
            )

        # 2) Chunked > 256 KiB on /r/{receipt} aborts early with 413.
        status_r, _hdrs_r, _raw_r, calls_r, bytes_r = _run_asgi(
            api.app,
            "POST",
            "/r/" + "A" * 43,
            headers=[
                (b"content-type", b"application/x-www-form-urlencoded"),
                (b"transfer-encoding", b"chunked"),
            ],
            chunks=chunks,
        )
        self.assertEqual(status_r, 413)
        self.assertLessEqual(bytes_r, GENERAL_CAP + chunk_size)
        self.assertLess(calls_r, len(chunks))

        # 3) Non-JSON Content-Type chunked > 256 KiB on /api/reports still aborts with 413.
        status_txt, _hdrs_txt, _raw_txt, calls_txt, bytes_txt = _run_asgi(
            api.app,
            "POST",
            "/api/reports",
            headers=[
                (b"content-type", b"text/plain"),
                (b"transfer-encoding", b"chunked"),
            ],
            chunks=chunks,
        )
        self.assertEqual(status_txt, 413)
        self.assertLessEqual(bytes_txt, GENERAL_CAP + chunk_size)
        self.assertLess(calls_txt, len(chunks))

        # 4) HEAD with oversized Content-Length sends 413 with empty body.
        status_head, _hdrs_head, raw_head, calls_head, _ = _run_asgi(
            api.app,
            "HEAD",
            "/healthz",
            headers=[(b"content-length", str(GENERAL_CAP + 1).encode("ascii"))],
            chunks=[b""],
        )
        self.assertEqual(status_head, 413)
        self.assertEqual(raw_head, b"")
        self.assertEqual(calls_head, 0)

        # 5) Standalone ASGI app (no FastAPI ExceptionMiddleware) still gets clean 413 JSON.
        async def raw_reader(_scope, receive, send):
            while True:
                msg = await receive()
                if not msg.get("more_body", False):
                    break
            await send({"type": "http.response.start", "status": 200, "headers": []})
            await send({"type": "http.response.body", "body": b"ok"})

        wrapped = body_limit.RequestBodyLimitMiddleware(raw_reader, default_max_bytes=1024)
        status_raw, _hdrs_raw, body_raw, calls_raw, bytes_raw = _run_asgi(
            wrapped,
            "POST",
            "/raw",
            chunks=[b"x" * 512 for _ in range(10)],
        )
        self.assertEqual(status_raw, 413)
        self.assertEqual(json.loads(body_raw), {"detail": "Request body too large."})
        self.assertLessEqual(bytes_raw, 1024 + 512)
        self.assertLess(calls_raw, 10)


class SmsInboundAsciiKeyword2578Tests(unittest.TestCase):
    """Issue #2578: sms_inbound must require consent_commands.SEP whitespace and
    ASCII-only letters so Unicode .upper() never folds U+017F/U+0131 into
    STOP/START/YES/INFO."""

    def setUp(self):
        self.client = TestClient(api.app, raise_server_exceptions=False)

    def _post_sms(self, body: str, *, from_number: str = FICTIONAL_PHONE):
        return self.client.post(
            "/webhooks/sms/inbound",
            json={"from_number": from_number, "body": body},
        )

    def test_unicode_upper_folds_do_not_trigger_consent_or_help(self):
        unicode_lookalikes = (
            ("dotless_i_info", "\u0131nfo"),
            ("long_s_stop", "\u017ftop"),
            ("long_s_yes", "ye\u017f"),
            ("long_s_start", "\u017ftart"),
            ("long_s_stopall", "\u017ftopall"),
            ("long_s_unsubscribe", "un\u017fub\u017fcribe"),
            ("long_s_unstop", "un\u017ftop"),
            ("dotless_i_quit", "qu\u0131t"),
        )
        with _clean_env():
            for name, text in unicode_lookalikes:
                with self.subTest(case=name, text=text):
                    with (
                        mock.patch.object(api, "_sms_consent") as consent_mock,
                        mock.patch.object(api, "_sms_stop_all") as stop_all_mock,
                        mock.patch.object(api, "_conn", return_value=_FakeConn()),
                        mock.patch.object(api, "assert_session_tenant"),
                        mock.patch.object(api, "_safety_line_elevated", return_value=False),
                        mock.patch("packages.spine.reply_thread.thread", return_value=[]),
                        mock.patch("packages.spine.reply_thread.provenance", return_value={}),
                        mock.patch.object(
                            api,
                            "submit_report",
                            return_value={"disposition": "admitted"},
                        ) as submit_mock,
                    ):
                        r = self._post_sms(text)
                    self.assertEqual(r.status_code, 200, f"{name}: {r.text}")
                    data = r.json()
                    self.assertEqual(
                        data["disposition"],
                        "admitted",
                        f"{name} ({text!r}) must be filed as ordinary report, got {data!r}",
                    )
                    consent_mock.assert_not_called()
                    stop_all_mock.assert_not_called()
                    submit_mock.assert_called_once()
                    self.assertEqual(submit_mock.call_args.kwargs["content_text"], text)
                    self.assertNotIn("sms_keyword", submit_mock.call_args.kwargs["provenance"])

    def test_non_sep_whitespace_does_not_trigger_consent_or_help(self):
        non_sep_cases = (
            ("ideographic_space_stop", "\u3000STOP\u3000"),
            ("em_space_info", "\u2003INFO\u2003"),
            ("nel_start", "\u0085START"),
            ("vtab_stop", "\x0bSTOP"),
            ("formfeed_yes", "\x0cYES"),
            ("line_sep_help", "\u2028HELP"),
        )
        # Sanity check: none of these leading chars are in consent_commands.SEP.
        for _name, text in non_sep_cases:
            self.assertNotIn(text[0], consent_commands.SEP)

        with _clean_env():
            for name, text in non_sep_cases:
                with self.subTest(case=name, text=text):
                    with (
                        mock.patch.object(api, "_sms_consent") as consent_mock,
                        mock.patch.object(api, "_sms_stop_all") as stop_all_mock,
                        mock.patch.object(api, "_conn", return_value=_FakeConn()),
                        mock.patch.object(api, "assert_session_tenant"),
                        mock.patch.object(api, "_safety_line_elevated", return_value=False),
                        mock.patch("packages.spine.reply_thread.thread", return_value=[]),
                        mock.patch("packages.spine.reply_thread.provenance", return_value={}),
                        mock.patch.object(
                            api,
                            "submit_report",
                            return_value={"disposition": "admitted"},
                        ) as submit_mock,
                    ):
                        r = self._post_sms(text)
                    self.assertEqual(r.status_code, 200, f"{name}: {r.text}")
                    data = r.json()
                    self.assertEqual(
                        data["disposition"],
                        "admitted",
                        f"{name} ({text!r}) must not trigger consent/help, got {data!r}",
                    )
                    self.assertNotEqual(data["reply"], api.SMS_HELP_REPLY, name)
                    consent_mock.assert_not_called()
                    stop_all_mock.assert_not_called()
                    submit_mock.assert_called_once()
                    self.assertNotIn("sms_keyword", submit_mock.call_args.kwargs["provenance"])

    def test_exact_ascii_keywords_with_sep_whitespace_still_work(self):
        with _clean_env():
            for text in ("stop", "STOP", " \tSTOP\r\n", "\u00a0stop\u00a0", "STOPALL",
                         "UNSUBSCRIBE", "CANCEL", "END", "QUIT"):
                with self.subTest(stop_text=text):
                    with mock.patch.object(api, "_sms_consent") as consent_mock:
                        r = self._post_sms(text)
                    self.assertEqual(r.status_code, 200, r.text)
                    self.assertEqual(r.json(), {
                        "reply": api.SMS_STOP_REPLY,
                        "disposition": "consent",
                        "emergency_redirect": False,
                    })
                    consent_mock.assert_called_once_with(TENANT_ID, FICTIONAL_PHONE, opted_out=True)

            for text in ("yes", "YES", "START", " \tstart\r\n", "\u00a0unstop\u00a0"):
                with self.subTest(start_text=text):
                    with mock.patch.object(api, "_sms_consent") as consent_mock:
                        r = self._post_sms(text)
                    self.assertEqual(r.status_code, 200, r.text)
                    self.assertEqual(r.json(), {
                        "reply": api.SMS_START_REPLY,
                        "disposition": "consent",
                        "emergency_redirect": False,
                    })
                    consent_mock.assert_called_once_with(TENANT_ID, FICTIONAL_PHONE, opted_out=False)

            for text in ("INFO", " \tInFo\n", "\u00a0info\u00a0"):
                with self.subTest(info_text=text):
                    with mock.patch.object(api, "submit_report") as submit_mock:
                        r = self._post_sms(text)
                    self.assertEqual(r.status_code, 200, r.text)
                    self.assertEqual(r.json(), {
                        "reply": api.SMS_HELP_REPLY,
                        "disposition": "help",
                        "emergency_redirect": False,
                    })
                    submit_mock.assert_not_called()

            for text in ("HELP", " \tHeLp\n", "\u00a0help\u00a0"):
                with self.subTest(help_text=text):
                    with (
                        mock.patch.object(api, "_conn", return_value=_FakeConn()),
                        mock.patch.object(api, "assert_session_tenant"),
                        mock.patch("packages.spine.reply_thread.thread", return_value=[]),
                        mock.patch("packages.spine.reply_thread.provenance", return_value={}),
                        mock.patch.object(
                            api,
                            "submit_report",
                            return_value={"disposition": "admitted"},
                        ) as submit_mock,
                    ):
                        r = self._post_sms(text)
                    self.assertEqual(r.status_code, 200, r.text)
                    self.assertEqual(r.json(), {
                        "reply": api.SMS_HELP_REPLY,
                        "disposition": "admitted",
                        "emergency_redirect": True,
                    })
                    submit_mock.assert_called_once()
                    self.assertEqual(
                        submit_mock.call_args.kwargs["provenance"].get("sms_keyword"),
                        "HELP",
                    )


if __name__ == "__main__":
    unittest.main()
