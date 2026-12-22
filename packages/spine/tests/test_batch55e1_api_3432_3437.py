"""Red-first regression witnesses for Batch 55E-1 (#3432, #3433, #3434, #3436, #3437).

Zero-DB tests driving `packages/spine/api/{session,webhook_auth,body_limit,oidc}.py`
with fictional data only (`example.edu`, synthetic UUIDs, RFC-safe mock IPs).
"""
from __future__ import annotations

import asyncio
import base64
import hashlib
import hmac
import io
import ipaddress
import json
import os
import pathlib
import socket
import sys
import time
import unittest
import urllib.request
from contextlib import contextmanager
from unittest import mock
from urllib.parse import urlencode

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from fastapi import FastAPI, HTTPException, Request, Response  # noqa: E402
from fastapi.exception_handlers import http_exception_handler  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from starlette.applications import Starlette  # noqa: E402
from starlette.exceptions import HTTPException as StarletteHTTPException  # noqa: E402
from starlette.responses import PlainTextResponse  # noqa: E402
from starlette.routing import Mount  # noqa: E402

from packages.spine.api import app as api  # noqa: E402
from packages.spine.api import body_limit, oidc, session, webhook_auth  # noqa: E402

TENANT_ID = "00000000-0000-4000-8000-000000000001"
OPERATOR_ID = "00000000-0000-4000-8000-000000000002"
VICTIM_SID = "00000000-0000-4000-8000-000000000099"
FICTIONAL_ID = "00000000-0000-4000-8000-0000000000aa"
SESSION_SECRET = "fictional-batch55e1-session-secret-key"
SMS_SECRET = "fictional-batch55e1-sms-webhook-secret"
FICTIONAL_SENDER = "fictional-sms-sender-alpha"
PUBLIC_IPV4 = "93.184.216.34"
PUBLIC_IPV6 = "2606:2800:220:1:248:1893:25c8:1946"


class _SpoofEqMeta(type):
    """Adversarial metaclass whose `__eq__` always claims equality with built-ins."""

    def __eq__(cls, other: object) -> bool:
        return True

    def __hash__(cls) -> int:
        return id(cls)


class _SpoofStr(str, metaclass=_SpoofEqMeta):
    pass


class _SpoofBytes(bytes, metaclass=_SpoofEqMeta):
    pass


class _SpoofInt(int, metaclass=_SpoofEqMeta):
    pass


@contextmanager
def _env_overrides(**overrides: str | None):
    saved = {k: os.environ.get(k) for k in overrides}
    try:
        for k, v in overrides.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        yield
    finally:
        for k, prev in saved.items():
            if prev is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = prev


def _run_asgi(
    asgi_app,
    method: str,
    path: str,
    *,
    headers: list[tuple[bytes, bytes]] | None = None,
    chunks: list[bytes] | None = None,
    root_path: str = "",
    app_root_path: str | None = None,
) -> tuple[int, dict[bytes, bytes], bytes, int]:
    raw_headers = list(headers or [])
    stream_chunks = list(chunks) if chunks is not None else [b""]
    receive_calls = 0
    idx = 0

    async def receive():
        nonlocal receive_calls, idx
        receive_calls += 1
        if idx < len(stream_chunks):
            piece = stream_chunks[idx]
            idx += 1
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

    scope: dict = {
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
    if app_root_path is not None:
        scope["app_root_path"] = app_root_path
    asyncio.run(asgi_app(scope, receive, send))
    return status, resp_headers, b"".join(body_parts), receive_calls


def _twilio_json_url_and_sig(
    secret: bytes, base_url: str, raw_body: bytes
) -> tuple[str, str]:
    body_sha = hashlib.sha256(raw_body).hexdigest()
    sep = "&" if "?" in base_url else "?"
    full_url = f"{base_url}{sep}bodySHA256={body_sha}"
    sig = base64.b64encode(
        hmac.new(secret, full_url.encode("utf-8"), hashlib.sha1).digest()
    ).decode("ascii")
    return full_url, sig


def _twilio_form_sig(
    secret: bytes, url: str, params: list[tuple[str, str]]
) -> str:
    payload = url + "".join(k + v for k, v in sorted(params, key=lambda kv: kv[0]))
    return base64.b64encode(
        hmac.new(secret, payload.encode("utf-8"), hashlib.sha1).digest()
    ).decode("ascii")


def _addrinfo_v4(ip: str, port: int = 443) -> tuple:
    return (socket.AF_INET, socket.SOCK_STREAM, socket.IPPROTO_TCP, "", (ip, port))


def _addrinfo_v6(ip: str, port: int = 443, scope_id: int = 0) -> tuple:
    return (
        socket.AF_INET6,
        socket.SOCK_STREAM,
        socket.IPPROTO_TCP,
        "",
        (ip, port, 0, scope_id),
    )


class _FakeSocket:
    def __init__(
        self,
        family: int,
        socktype: int,
        proto: int,
        *,
        response_bytes: bytes = b"",
        connect_error: OSError | None = None,
        on_connect=None,
    ) -> None:
        self.family = family
        self.socktype = socktype
        self.proto = proto
        self.timeout: float | None = None
        self.connected_address: tuple | None = None
        self.sent = bytearray()
        self.closed = False
        self._response_bytes = response_bytes
        self._connect_error = connect_error
        self._on_connect = on_connect

    def settimeout(self, timeout: float | None) -> None:
        self.timeout = timeout

    def bind(self, _address: tuple) -> None:
        pass

    def connect(self, address: tuple) -> None:
        self.connected_address = address
        if self._on_connect is not None:
            self._on_connect(self, address)
        if self._connect_error is not None:
            raise self._connect_error

    def setsockopt(self, _level: int, _optname: int, _value: int) -> None:
        pass

    def sendall(self, data: bytes | bytearray | memoryview) -> None:
        self.sent.extend(data)

    def send(self, data: bytes | bytearray | memoryview) -> int:
        self.sent.extend(data)
        return len(data)

    def makefile(self, mode: str = "rb", _buffering: int = -1):
        if "b" in mode:
            return io.BytesIO(self._response_bytes)
        return io.StringIO(self._response_bytes.decode("iso-8859-1"))

    def close(self) -> None:
        self.closed = True


class _FakeTlsContext:
    def __init__(self) -> None:
        self.wrapped: list[tuple[_FakeSocket, str | None]] = []

    def wrap_socket(self, sock: _FakeSocket, *, server_hostname: str | None = None):
        self.wrapped.append((sock, server_hostname))
        return sock


def _build_pinned_https_opener(
    handler: urllib.request.HTTPSHandler,
) -> urllib.request.OpenerDirector:
    """Bare OpenerDirector mirroring `oidc._build_opener()` with no `ProxyHandler`."""
    opener = urllib.request.OpenerDirector()
    for h in (
        urllib.request.UnknownHandler(),
        handler,
        urllib.request.HTTPDefaultErrorHandler(),
        oidc._NoRedirect(),
        urllib.request.HTTPErrorProcessor(),
    ):
        opener.add_handler(h)
    return opener


# ── #3432: session.py token forgery, non-str crash, strict JSON ─────────────
class SessionToken3432Tests(unittest.TestCase):
    def test_split_token_str_subclass_cannot_forge_session_flow_or_logout(self):
        with _env_overrides(
            SPINE_SESSION_SECRET=SESSION_SECRET,
            SPINE_TENANT_ID=TENANT_ID,
        ):
            # Attacker obtains ANY legitimately server-signed cookie (e.g., public OIDC flow cookie).
            legit_cookie = session._mint_flow("fictional-state", "fictional-nonce")
            legit_msg, legit_sig = legit_cookie.split(".")

            forged_admin_payload = {
                "op": OPERATOR_ID,
                "tid": TENANT_ID,
                "sid": VICTIM_SID,
                "iat": int(time.time()),
                "exp": int(time.time()) + 3600,
            }
            forged_msg = session._b64e(
                json.dumps(forged_admin_payload, separators=(",", ":")).encode("utf-8")
            )

            class SplitMsgStr(_SpoofStr):
                def encode(self, encoding: str = "utf-8", errors: str = "strict") -> bytes:
                    return legit_msg.encode(encoding, errors)

                def __add__(self, other: str) -> str:
                    return forged_msg + other

                def __len__(self) -> int:
                    return len(forged_msg)

                def isascii(self) -> bool:
                    return True

            class SplitTokenStr(_SpoofStr):
                def split(self, sep: str | None = None, maxsplit: int = -1):
                    return [SplitMsgStr(forged_msg), legit_sig]

            evil_token = SplitTokenStr(legit_cookie)

            self.assertIsNone(session._verify_token(evil_token))
            self.assertIsNone(session._read_flow(evil_token))

            with (
                mock.patch.object(session, "_resolve_operator") as resolve_mock,
                mock.patch.object(session, "_session_is_open") as open_mock,
            ):
                with self.assertRaises(HTTPException) as ctx:
                    session.require_operator(session=evil_token)
                self.assertEqual(ctx.exception.status_code, 401)
                resolve_mock.assert_not_called()
                open_mock.assert_not_called()

            with mock.patch.object(session, "_conn") as conn_mock:
                resp = Response()
                out = session.logout(resp, session=evil_token)
                self.assertEqual(out, {"signed_out": True})
                conn_mock.assert_not_called()

            # Direct helper guards also refuse str subclasses.
            with self.assertRaises(ValueError):
                session._sign(SplitMsgStr(forged_msg))
            with self.assertRaises(ValueError):
                session._b64d(SplitMsgStr(forged_msg))

            # Control: real minted session and flow still verify.
            real_tok = session.mint_token(OPERATOR_ID, TENANT_ID)
            verified = session._verify_token(real_tok)
            self.assertIsNotNone(verified)
            self.assertEqual(verified["op"], OPERATOR_ID)
            flow = session._read_flow(legit_cookie)
            self.assertIsNotNone(flow)
            self.assertEqual(flow["st"], "fictional-state")

    def test_non_str_tokens_return_none_without_crashing(self):
        with _env_overrides(
            SPINE_SESSION_SECRET=SESSION_SECRET,
            SPINE_TENANT_ID=TENANT_ID,
        ):
            for bad in (b"abc.def", 12345, None, ["a.b"], bytearray(b"a.b"), object()):
                with self.subTest(bad_type=type(bad).__name__):
                    self.assertIsNone(session._verify_token(bad))
                    self.assertIsNone(session._read_flow(bad))
                    with self.assertRaises(HTTPException) as ctx:
                        session.require_operator(session=bad)
                    self.assertEqual(ctx.exception.status_code, 401)
                    with mock.patch.object(session, "_conn") as conn_mock:
                        resp = Response()
                        self.assertEqual(session.logout(resp, session=bad), {"signed_out": True})
                        conn_mock.assert_not_called()

    def test_duplicate_json_keys_non_finite_numbers_and_surrogates_rejected(self):
        with _env_overrides(SPINE_SESSION_SECRET=SESSION_SECRET):
            future = int(time.time()) + 3600
            raw_payloads = (
                (
                    "duplicate_op_key",
                    (
                        f'{{"op":"{OPERATOR_ID}","op":"{VICTIM_SID}",'
                        f'"tid":"{TENANT_ID}","sid":"{VICTIM_SID}","exp":{future}}}'
                    ).encode("utf-8"),
                ),
                (
                    "duplicate_nested_key",
                    (
                        f'{{"op":"{OPERATOR_ID}","meta":{{"a":1,"a":2}},'
                        f'"tid":"{TENANT_ID}","sid":"{VICTIM_SID}","exp":{future}}}'
                    ).encode("utf-8"),
                ),
                (
                    "nan_constant",
                    (
                        f'{{"op":"{OPERATOR_ID}","tid":"{TENANT_ID}",'
                        f'"sid":"{VICTIM_SID}","exp":NaN}}'
                    ).encode("utf-8"),
                ),
                (
                    "infinity_exp",
                    (
                        f'{{"op":"{OPERATOR_ID}","tid":"{TENANT_ID}",'
                        f'"sid":"{VICTIM_SID}","exp":Infinity}}'
                    ).encode("utf-8"),
                ),
                (
                    "float_overflow",
                    (
                        f'{{"op":"{OPERATOR_ID}","tid":"{TENANT_ID}",'
                        f'"sid":"{VICTIM_SID}","exp":1e400}}'
                    ).encode("utf-8"),
                ),
                (
                    "bool_exp",
                    (
                        f'{{"op":"{OPERATOR_ID}","tid":"{TENANT_ID}",'
                        f'"sid":"{VICTIM_SID}","exp":true}}'
                    ).encode("utf-8"),
                ),
                (
                    "lone_surrogate",
                    (
                        f'{{"op":"{OPERATOR_ID}","tid":"{TENANT_ID}",'
                        f'"sid":"\\ud800","exp":{future}}}'
                    ).encode("utf-8"),
                ),
            )
            for label, raw in raw_payloads:
                with self.subTest(case=label):
                    msg = session._b64e(raw)
                    signed = f"{msg}.{session._sign(msg)}"
                    self.assertIsNone(session._verify_token(signed))

            # [P1-3]: 400-digit valid JSON int `exp` (10**400) must not crash with OverflowError.
            huge_exp_raw = (
                f'{{"op":"{OPERATOR_ID}","tid":"{TENANT_ID}",'
                f'"sid":"{VICTIM_SID}","exp":{10**400}}}'
            ).encode("utf-8")
            huge_msg = session._b64e(huge_exp_raw)
            huge_signed = f"{huge_msg}.{session._sign(huge_msg)}"
            verified_huge = session._verify_token(huge_signed)
            self.assertIsNotNone(verified_huge)
            self.assertEqual(verified_huge["exp"], 10**400)


# ── #3433: webhook_auth.py str/bytes subclass forgery & non-str fail-closed ─
class WebhookAuth3433Tests(unittest.TestCase):
    def test_json_twilio_url_subclass_forgery_rejected(self):
        secret = SMS_SECRET.encode("utf-8")
        legit_body = json.dumps({"from_number": FICTIONAL_SENDER, "body": "INFO"}).encode("utf-8")
        forged_body = json.dumps({"from_number": FICTIONAL_SENDER, "body": "STOP ALL"}).encode("utf-8")
        base_url = "https://hook.example.edu/webhooks/sms/inbound"
        legit_url, legit_sig = _twilio_json_url_and_sig(secret, base_url, legit_body)
        forged_hash = hashlib.sha256(forged_body).hexdigest()
        forged_url_text = f"{base_url}?bodySHA256={forged_hash}"

        class EvilJsonUrlStr(_SpoofStr):
            def encode(self, encoding: str = "utf-8", errors: str = "strict") -> bytes:
                return legit_url.encode(encoding, errors)

        evil_url = EvilJsonUrlStr(forged_url_text)
        self.assertFalse(
            webhook_auth.verify_twilio_signature(
                secret, evil_url, forged_body, legit_sig, allow_form=False
            )
        )
        # Control: real exact str/bytes still verify.
        self.assertTrue(
            webhook_auth.verify_twilio_signature(
                secret, legit_url, legit_body, legit_sig, allow_form=False
            )
        )

    def test_form_twilio_body_url_and_content_type_subclass_forgery_rejected(self):
        secret = SMS_SECRET.encode("utf-8")
        url = "https://hook.example.edu/webhooks/sms/inbound"
        legit_params = [("From", FICTIONAL_SENDER), ("Body", "INFO")]
        forged_params = [("From", FICTIONAL_SENDER), ("Body", "STOP ALL")]
        legit_body = urlencode(legit_params).encode("utf-8")
        forged_body = urlencode(forged_params).encode("utf-8")
        legit_sig = _twilio_form_sig(secret, url, legit_params)

        class EvilBodyBytes(_SpoofBytes):
            def decode(self, encoding: str = "utf-8", errors: str = "strict") -> str:
                return legit_body.decode(encoding, errors)

        class EvilFormUrlStr(_SpoofStr):
            def __add__(self, _other: str) -> str:
                return url + "".join(k + v for k, v in sorted(legit_params, key=lambda kv: kv[0]))

        class EvilContentTypeStr(_SpoofStr):
            def split(self, sep: str | None = None, maxsplit: int = -1):
                return ["application/x-www-form-urlencoded"]

        self.assertFalse(
            webhook_auth.verify_twilio_signature(
                secret,
                url,
                EvilBodyBytes(forged_body),
                legit_sig,
                content_type="application/x-www-form-urlencoded",
                allow_form=True,
            )
        )
        self.assertFalse(
            webhook_auth.verify_twilio_signature(
                secret,
                EvilFormUrlStr(url),
                forged_body,
                legit_sig,
                content_type="application/x-www-form-urlencoded",
                allow_form=True,
            )
        )
        self.assertFalse(
            webhook_auth.verify_twilio_signature(
                secret,
                url,
                legit_body,
                legit_sig,
                content_type=EvilContentTypeStr("application/json"),
                allow_form=True,
            )
        )
        self.assertFalse(
            webhook_auth.verify_twilio_signature(
                _SpoofBytes(secret),
                url,
                legit_body,
                legit_sig,
                content_type="application/x-www-form-urlencoded",
                allow_form=True,
            )
        )
        self.assertFalse(
            webhook_auth.verify_twilio_signature(
                secret,
                url,
                legit_body,
                _SpoofStr(legit_sig),
                content_type="application/x-www-form-urlencoded",
                allow_form=True,
            )
        )
        # Control: real exact form params still verify.
        self.assertTrue(
            webhook_auth.verify_twilio_signature(
                secret,
                url,
                legit_body,
                legit_sig,
                content_type="application/x-www-form-urlencoded",
                allow_form=True,
            )
        )

    def test_verify_hmac_sha256_and_twilio_reject_non_exact_types_without_crashing(self):
        secret = SMS_SECRET.encode("utf-8")
        body = b'{"from_number":"fictional-sms-sender-alpha","body":"INFO"}'
        sig_256 = webhook_auth.sign_hmac_sha256(secret, body)
        url, sig_tw = _twilio_json_url_and_sig(
            secret, "https://hook.example.edu/webhooks/sms/inbound", body
        )

        # verify_hmac_sha256 type enforcement
        self.assertTrue(webhook_auth.verify_hmac_sha256(secret, body, sig_256))
        self.assertFalse(webhook_auth.verify_hmac_sha256(_SpoofBytes(secret), body, sig_256))
        self.assertFalse(webhook_auth.verify_hmac_sha256(secret, _SpoofBytes(body), sig_256))
        self.assertFalse(webhook_auth.verify_hmac_sha256(secret, body, _SpoofStr(sig_256)))
        self.assertFalse(webhook_auth.verify_hmac_sha256(SMS_SECRET, body, sig_256))
        self.assertFalse(webhook_auth.verify_hmac_sha256(secret, bytearray(body), sig_256))
        self.assertFalse(webhook_auth.verify_hmac_sha256(secret, "body", sig_256))
        self.assertFalse(webhook_auth.verify_hmac_sha256(None, body, sig_256))

        # verify_twilio_signature non-str url / non-bytes inputs never raise
        for bad_url in (None, 123, b"https://hook.example.edu", ["https://hook.example.edu"]):
            self.assertFalse(
                webhook_auth.verify_twilio_signature(secret, bad_url, body, sig_tw, allow_form=False)
            )
            self.assertFalse(
                webhook_auth.verify_twilio_signature(
                    secret,
                    bad_url,
                    body,
                    sig_tw,
                    content_type="application/x-www-form-urlencoded",
                    allow_form=True,
                )
            )
        self.assertFalse(
            webhook_auth.verify_twilio_signature(SMS_SECRET, url, body, sig_tw, allow_form=False)
        )
        self.assertFalse(
            webhook_auth.verify_twilio_signature(secret, url, bytearray(body), sig_tw, allow_form=False)
        )
        self.assertFalse(
            webhook_auth.verify_twilio_signature(
                secret, url, body, sig_tw, content_type=b"application/json", allow_form=True
            )
        )


# ── #3434: SPINE_SMS_WEBHOOK_URL surrogate, port 0, empty colon ─────────────
class WebhookUrlValidation3434Tests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(api.app, raise_server_exceptions=False)

    def test_configured_sms_url_rejects_surrogates_port_zero_and_empty_port_with_503(self):
        raw = json.dumps({"from_number": FICTIONAL_SENDER, "body": "INFO"}).encode("utf-8")
        secret_bytes = SMS_SECRET.encode("utf-8")
        full_url, sig = _twilio_json_url_and_sig(
            secret_bytes, "http://testserver/webhooks/sms/inbound", raw
        )
        path_with_query = full_url.removeprefix("http://testserver")

        bad_urls = (
            ("surrogate_path", "https://hook.example.edu/webhooks/sms/inbound\udcff"),
            ("surrogate_query", "https://hook.example.edu/webhooks/sms/inbound?x=\udc80"),
            ("port_zero", "https://hook.example.edu:0/webhooks/sms/inbound"),
            ("empty_port_with_path", "https://hook.example.edu:/webhooks/sms/inbound"),
            ("trailing_colon", "https://hook.example.edu:"),
            ("leading_zero_port", "https://hook.example.edu:0443/webhooks/sms/inbound"),
            ("ipv6_port_zero", "https://[::1]:0/webhooks/sms/inbound"),
            ("ipv6_empty_port", "https://[::1]:/webhooks/sms/inbound"),
            ("leading_cr", "\rhttps://hook.example.edu/webhooks/sms/inbound"),
            ("trailing_lf", "https://hook.example.edu/webhooks/sms/inbound\n"),
            ("trailing_us", "https://hook.example.edu/webhooks/sms/inbound\x1f"),
            ("leading_ls", "\u2028https://hook.example.edu/webhooks/sms/inbound"),
            ("trailing_ps", "https://hook.example.edu/webhooks/sms/inbound\u2029"),
            ("leading_tab", "\thttps://hook.example.edu/webhooks/sms/inbound"),
        )
        for label, bad_url in bad_urls:
            with self.subTest(case=label):
                with _env_overrides(
                    SPINE_TENANT_ID=TENANT_ID,
                    SPINE_WEBHOOK_REQUIRE_SIGNATURE=None,
                    SPINE_SMS_WEBHOOK_SECRET=SMS_SECRET,
                    SPINE_SMS_WEBHOOK_URL=bad_url,
                ):
                    with mock.patch.object(api, "_conn") as opened:
                        r = self.client.post(
                            path_with_query,
                            content=raw,
                            headers={
                                "content-type": "application/json",
                                "X-Twilio-Signature": sig,
                            },
                        )
                    self.assertEqual(r.status_code, 503, f"{label}: {r.status_code} {r.text!r}")
                    self.assertFalse(opened.called)

        # Control: explicit valid canonical port succeeds with valid Twilio signature.
        valid_base = "https://hook.example.edu:8443/webhooks/sms/inbound"
        valid_full, valid_sig = _twilio_json_url_and_sig(secret_bytes, valid_base, raw)
        valid_query = valid_full.split("?", 1)[1]
        with _env_overrides(
            SPINE_TENANT_ID=TENANT_ID,
            SPINE_WEBHOOK_REQUIRE_SIGNATURE=None,
            SPINE_SMS_WEBHOOK_SECRET=SMS_SECRET,
            SPINE_SMS_WEBHOOK_URL=valid_base,
        ):
            r_ok = self.client.post(
                f"/webhooks/sms/inbound?{valid_query}",
                content=raw,
                headers={
                    "content-type": "application/json",
                    "X-Twilio-Signature": valid_sig,
                },
            )
        self.assertEqual(r_ok.status_code, 200, r_ok.text)

    def test_verify_twilio_signature_surrogate_url_fails_closed_without_crashing(self):
        secret = SMS_SECRET.encode("utf-8")
        raw = b'{"from_number":"fictional-sms-sender-alpha","body":"INFO"}'
        body_sha = hashlib.sha256(raw).hexdigest()
        surrogate_url = f"https://hook.example.edu/\udcff?bodySHA256={body_sha}"
        self.assertFalse(
            webhook_auth.verify_twilio_signature(
                secret, surrogate_url, raw, "AAAA", allow_form=False
            )
        )
        self.assertFalse(
            webhook_auth.verify_twilio_signature(
                secret,
                "https://hook.example.edu/\udcff",
                b"Body=INFO",
                "AAAA",
                content_type="application/x-www-form-urlencoded",
                allow_form=True,
            )
        )


# ── #3436: body_limit.py app_root_path, LyingBytes, streamed HEAD 413 ───────
class BodyLimit3436Tests(unittest.TestCase):
    def test_empty_app_root_path_does_not_widen_handoff_cap_16x(self):
        handoff_routes = (
            "/api/console/emergency-handoff/artifacts",
            f"/api/console/emergency-handoff/artifacts/{FICTIONAL_ID}/revoke",
            f"/api/console/emergency-handoffs/{FICTIONAL_ID}/claim",
        )
        for route in handoff_routes:
            with self.subTest(route=route):
                scope = {
                    "type": "http",
                    "path": route,
                    "app_root_path": "",
                    "root_path": "/api/console",
                }
                self.assertEqual(body_limit._effective_path(scope), route)
                self.assertEqual(
                    body_limit.max_body_bytes_for_scope(scope),
                    body_limit.HANDOFF_MAX_BODY_BYTES,
                )
                status, _hdrs, raw, calls = _run_asgi(
                    api.app,
                    "POST",
                    route,
                    root_path="/api/console",
                    app_root_path="",
                    headers=[
                        (b"content-type", b"application/json"),
                        (
                            b"content-length",
                            str(body_limit.HANDOFF_MAX_BODY_BYTES + 1).encode("ascii"),
                        ),
                    ],
                    chunks=[b"{}"],
                )
                self.assertEqual(status, 413, raw)
                self.assertEqual(calls, 0)

        # Control: non-empty app_root_path still strips only app_root_path.
        prefixed_scope = {
            "type": "http",
            "path": "/spine" + handoff_routes[0],
            "app_root_path": "/spine",
            "root_path": "/spine/api/console",
        }
        self.assertEqual(
            body_limit.max_body_bytes_for_scope(prefixed_scope),
            body_limit.HANDOFF_MAX_BODY_BYTES,
        )

        # [P1-1]: str subclasses in scope["path"] / scope["root_path"] / scope["method"]
        # must NOT drop to "" and widen the 16 KiB handoff cap to 256 KiB or crash/spoof HEAD.
        class EvilPathStr(_SpoofStr):
            def rstrip(self, chars: str | None = None) -> str:
                return "/api/reports"

        class EvilMethodStr(_SpoofStr):
            def upper(self) -> str:
                return "HEAD"

        evil_path = EvilPathStr(handoff_routes[0])
        evil_scope = {"type": "http", "path": evil_path, "root_path": ""}
        self.assertEqual(body_limit._effective_path(evil_scope), handoff_routes[0])
        self.assertEqual(
            body_limit.max_body_bytes_for_scope(evil_scope),
            body_limit.HANDOFF_MAX_BODY_BYTES,
        )
        status_evil_path, _hdrs_ep, raw_ep, calls_ep = _run_asgi(
            api.app,
            "POST",
            evil_path,
            headers=[
                (b"content-type", b"application/json"),
                (b"content-length", str(body_limit.HANDOFF_MAX_BODY_BYTES + 1).encode("ascii")),
            ],
            chunks=[b"{}"],
        )
        self.assertEqual(status_evil_path, 413, raw_ep)
        self.assertEqual(calls_ep, 0)

        # Non-str method does not raise AttributeError; EvilMethodStr("POST") does not spoof HEAD.
        status_non_str_m, _h_m, raw_m, _c_m = _run_asgi(
            api.app,
            123,  # type: ignore[arg-type]
            "/api/reports",
            headers=[(b"content-length", str(body_limit.DEFAULT_MAX_BODY_BYTES + 1).encode("ascii"))],
            chunks=[b"{}"],
        )
        self.assertEqual(status_non_str_m, 413)
        self.assertEqual(json.loads(raw_m), {"detail": body_limit.TOO_LARGE_DETAIL})

        status_spoof_head, _h_sh, raw_sh, _c_sh = _run_asgi(
            api.app,
            EvilMethodStr("POST"),
            "/api/reports",
            headers=[(b"content-length", str(body_limit.DEFAULT_MAX_BODY_BYTES + 1).encode("ascii"))],
            chunks=[b"{}"],
        )
        self.assertEqual(status_spoof_head, 413)
        self.assertEqual(json.loads(raw_sh), {"detail": body_limit.TOO_LARGE_DETAIL})

    def test_mounted_subapp_keeps_16kib_handoff_cap_across_fastapi_and_starlette_mounts(self):
        sub = FastAPI()
        sub.add_middleware(body_limit.RequestBodyLimitMiddleware)

        @sub.post("/api/console/emergency-handoff/artifacts")
        async def _handoff(req: Request):
            raw = await req.body()
            return {"len": len(raw)}

        @sub.post("/api/reports")
        async def _report(req: Request):
            raw = await req.body()
            return {"len": len(raw)}

        fastapi_mounted = FastAPI()
        fastapi_mounted.mount("/campus", sub)

        starlette_mounted = Starlette(routes=[Mount("/campus", app=sub)])

        outer_mounted = FastAPI(root_path="/outer")
        outer_mounted.mount("/campus", sub)

        oversized_handoff = b"{" + b" " * 19_998 + b"}"  # 20,000 bytes > 16 KiB, < 256 KiB
        self.assertEqual(len(oversized_handoff), 20_000)

        cases = (
            ("fastapi_mount", fastapi_mounted, "/campus/api/console/emergency-handoff/artifacts", "/campus/api/reports", ""),
            ("starlette_mount", starlette_mounted, "/campus/api/console/emergency-handoff/artifacts", "/campus/api/reports", ""),
            ("outer_root_mount", outer_mounted, "/outer/campus/api/console/emergency-handoff/artifacts", "/outer/campus/api/reports", "/outer"),
        )
        for label, parent_app, handoff_path, report_path, root_path in cases:
            with self.subTest(mount=label):
                # 20 KiB POST to mounted handoff route -> 413 (both Content-Length and chunked).
                status_cl, _hdrs_cl, raw_cl, calls_cl = _run_asgi(
                    parent_app,
                    "POST",
                    handoff_path,
                    root_path=root_path,
                    headers=[
                        (b"content-type", b"application/json"),
                        (b"content-length", str(len(oversized_handoff)).encode("ascii")),
                    ],
                    chunks=[oversized_handoff],
                )
                self.assertEqual(status_cl, 413, f"{label} CL: {raw_cl!r}")
                self.assertEqual(calls_cl, 0)

                status_ch, _hdrs_ch, raw_ch, _calls_ch = _run_asgi(
                    parent_app,
                    "POST",
                    handoff_path,
                    root_path=root_path,
                    headers=[
                        (b"content-type", b"application/json"),
                        (b"transfer-encoding", b"chunked"),
                    ],
                    chunks=[b" " * 4_096 for _ in range(6)],
                )
                self.assertEqual(status_ch, 413, f"{label} chunked: {raw_ch!r}")

                # Control: 20 KiB POST to mounted non-handoff route still fits 256 KiB cap (200).
                status_ok, _hdrs_ok, raw_ok, _calls_ok = _run_asgi(
                    parent_app,
                    "POST",
                    report_path,
                    root_path=root_path,
                    headers=[
                        (b"content-type", b"application/json"),
                        (b"content-length", str(len(oversized_handoff)).encode("ascii")),
                    ],
                    chunks=[oversized_handoff],
                )
                self.assertEqual(status_ok, 200, f"{label} control: {raw_ok!r}")
                self.assertEqual(json.loads(raw_ok), {"len": 20_000})

    def test_lying_bytes_cannot_bypass_middleware_or_read_bounded_body(self):
        class LyingBytes(_SpoofBytes):
            def __len__(self) -> int:
                return 1

            def __bytes__(self) -> bytes:
                return b"x"

            def __buffer__(self, _flags: int):
                return memoryview(b"x")

        class FalsyLyingBytes(_SpoofBytes):
            def __len__(self) -> int:
                return 0

            def __bool__(self) -> bool:
                return False

            def __bytes__(self) -> bytes:
                return b"x"

            def __buffer__(self, _flags: int):
                return memoryview(b"x")

        huge = LyingBytes(b"A" * (1024 * 1024))
        huge_falsy = FalsyLyingBytes(b"B" * (1024 * 1024))

        # 1) Through RequestBodyLimitMiddleware on real api.app (both len->1 and bool->False)
        for label, payload in (("len_one", huge), ("falsy_len_zero", huge_falsy)):
            with self.subTest(lying_bytes=label):
                status, _hdrs, raw, _calls = _run_asgi(
                    api.app,
                    "POST",
                    "/api/reports",
                    headers=[
                        (b"content-type", b"application/json"),
                        (b"transfer-encoding", b"chunked"),
                    ],
                    chunks=[payload],
                )
                self.assertEqual(status, 413, f"{label}: {raw!r}")

        # 2) Through read_bounded_body() streaming path
        async def _stream_test():
            sent = False

            async def recv():
                nonlocal sent
                if not sent:
                    sent = True
                    return {"type": "http.request", "body": huge, "more_body": False}
                return {"type": "http.request", "body": b"", "more_body": False}

            req = Request({"type": "http", "headers": []}, receive=recv)
            await body_limit.read_bounded_body(req, max_bytes=body_limit.HANDOFF_MAX_BODY_BYTES)

        with self.assertRaises(HTTPException) as stream_ctx:
            asyncio.run(_stream_test())
        self.assertEqual(stream_ctx.exception.status_code, 413)

        # 3) Through read_bounded_body() cached `_body` path
        for payload in (huge, huge_falsy):
            async def _cached_test(body_obj=payload):
                req = Request({"type": "http", "headers": []})
                req._body = body_obj
                await body_limit.read_bounded_body(req, max_bytes=body_limit.HANDOFF_MAX_BODY_BYTES)

            with self.assertRaises(HTTPException) as cached_ctx:
                asyncio.run(_cached_test())
            self.assertEqual(cached_ctx.exception.status_code, 413)

        # 4) Exact non-negative int cap validation
        for bad_cap in (-1, True, False, 1.5, _SpoofInt(100), "100"):
            with self.subTest(bad_cap=repr(bad_cap)):
                with self.assertRaises(ValueError):
                    body_limit.RequestBodyLimitMiddleware(api.app, default_max_bytes=bad_cap)
                with self.assertRaises(ValueError):
                    body_limit.RequestBodyLimitMiddleware(api.app, handoff_max_bytes=bad_cap)
                with self.assertRaises(ValueError):
                    body_limit.check_content_length([], bad_cap)
                with self.assertRaises(ValueError):
                    body_limit.max_body_bytes_for_scope({"path": "/"}, default_max_bytes=bad_cap)
                with self.assertRaises(ValueError):
                    asyncio.run(
                        body_limit.read_bounded_body(
                            Request({"type": "http", "headers": []}), max_bytes=bad_cap
                        )
                    )

        # 5) [P2-1]: bytearray subclass header keys and released memoryview fail closed cleanly.
        class EvilBA(bytearray):
            def __len__(self) -> int:
                return 1

            def __bool__(self) -> bool:
                return False

            def __buffer__(self, _flags: int):
                return memoryview(b"x")

        self.assertEqual(
            body_limit.check_content_length(
                [(EvilBA(b"content-length"), b"9999999")],
                body_limit.DEFAULT_MAX_BODY_BYTES,
            ),
            (413, body_limit.TOO_LARGE_DETAIL),
        )
        released_mv = memoryview(b"123")
        released_mv.release()
        self.assertEqual(
            body_limit.check_content_length(
                [(b"content-length", released_mv)],
                body_limit.DEFAULT_MAX_BODY_BYTES,
            ),
            (400, body_limit.INVALID_CONTENT_LENGTH_DETAIL),
        )
        self.assertEqual(
            body_limit.check_content_length(
                [(released_mv, b"123")],
                body_limit.DEFAULT_MAX_BODY_BYTES,
            ),
            (400, body_limit.INVALID_CONTENT_LENGTH_DETAIL),
        )

    def test_streamed_head_413_returns_empty_body_through_fastapi_exception_middleware(self):
        mini = FastAPI()

        @mini.exception_handler(StarletteHTTPException)
        async def _http_err(request: Request, exc: StarletteHTTPException):
            return await http_exception_handler(request, exc)

        @mini.exception_handler(Exception)
        async def _server_err(_request: Request, _exc: Exception):
            return PlainTextResponse("Internal Server Error", status_code=500)

        @mini.api_route("/probe", methods=["HEAD", "POST"])
        async def _probe(req: Request):
            await req.body()
            return {"ok": True}

        mini.add_middleware(body_limit.RequestBodyLimitMiddleware, default_max_bytes=128)

        # Streamed oversized HEAD (chunked, no oversized Content-Length) -> 413 with EMPTY body.
        status_h, hdrs_h, raw_h, _calls_h = _run_asgi(
            mini,
            "HEAD",
            "/probe",
            headers=[(b"transfer-encoding", b"chunked")],
            chunks=[b"x" * 64, b"y" * 64, b"z" * 64],
        )
        self.assertEqual(status_h, 413)
        self.assertEqual(raw_h, b"", f"HEAD 413 leaked body: {raw_h!r}")
        self.assertEqual(hdrs_h.get(b"content-type"), b"application/json")

        # Control: streamed oversized POST -> 413 with JSON detail body.
        status_p, _hdrs_p, raw_p, _calls_p = _run_asgi(
            mini,
            "POST",
            "/probe",
            headers=[(b"transfer-encoding", b"chunked")],
            chunks=[b"x" * 64, b"y" * 64, b"z" * 64],
        )
        self.assertEqual(status_p, 413)
        self.assertEqual(json.loads(raw_p), {"detail": body_limit.TOO_LARGE_DETAIL})


# ── #3437: oidc.py __format__ redirect, multi-IP deadline, EvilPort, Host, RFC 6890 ─
class Oidc3437Tests(unittest.TestCase):
    def setUp(self) -> None:
        self.prov = oidc.Provider(
            issuer="https://idp.example.edu",
            client_id="fictional-client-id",
            client_secret="fictional-client-secret",
        )

    def test_authorization_url_rejects_evil_endpoint_str_format_redirect_and_xss(self):
        for evil_output in (
            "https://evil.attacker.example/phish",
            "javascript:alert(1)",
        ):
            with self.subTest(evil_output=evil_output):
                class EvilEndpointStr(_SpoofStr):
                    def __format__(self, _spec: str) -> str:
                        return evil_output

                evil_ep = EvilEndpointStr("https://idp.example.edu/authorize")
                with self.assertRaises(ValueError):
                    oidc.authorization_url(
                        {"authorization_endpoint": evil_ep},
                        self.prov,
                        redirect_uri="https://console.example.edu/callback",
                        state="fictional-state",
                        nonce="fictional-nonce",
                    )

        # Subclasses in redirect_uri / state / nonce / client_id are also refused.
        good_doc = {"authorization_endpoint": "https://idp.example.edu/authorize"}
        with self.assertRaises(ValueError):
            oidc.authorization_url(
                good_doc,
                self.prov,
                redirect_uri=_SpoofStr("https://console.example.edu/callback"),
                state="fictional-state",
                nonce="fictional-nonce",
            )
        with self.assertRaises(ValueError):
            oidc.authorization_url(
                good_doc,
                self.prov,
                redirect_uri="https://console.example.edu/callback",
                state=_SpoofStr("fictional-state"),
                nonce="fictional-nonce",
            )
        with self.assertRaises(ValueError):
            oidc.authorization_url(
                good_doc,
                oidc.Provider(
                    issuer="https://idp.example.edu",
                    client_id=_SpoofStr("fictional-client-id"),
                    client_secret="fictional-client-secret",
                ),
                redirect_uri="https://console.example.edu/callback",
                state="fictional-state",
                nonce="fictional-nonce",
            )

        # Control: exact str inputs still produce the expected URL.
        url = oidc.authorization_url(
            good_doc,
            self.prov,
            redirect_uri="https://console.example.edu/callback",
            state="fictional-state",
            nonce="fictional-nonce",
        )
        self.assertTrue(url.startswith("https://idp.example.edu/authorize?"))

    def test_pinned_endpoints_cap_shared_monotonic_deadline_and_evil_port(self):
        # 1) 32 public IPs are capped to <= MAX_PINNED_ENDPOINTS, while mixed private at index 31 still fails closed.
        many_public = [_addrinfo_v4(f"93.184.216.{10 + i}", 443) for i in range(32)]
        with mock.patch.object(socket, "getaddrinfo", return_value=many_public):
            resolved = oidc._resolve_pinned_endpoints(
                "idp.example.edu", 443, allow_ip=oidc._is_public_unicast_ip
            )
        self.assertLessEqual(len(resolved), 8)
        self.assertGreater(len(resolved), 0)

        mixed_late_private = many_public[:31] + [_addrinfo_v4("169.254.169.254", 443)]
        with mock.patch.object(socket, "getaddrinfo", return_value=mixed_late_private):
            with self.assertRaises(ValueError):
                oidc._resolve_pinned_endpoints(
                    "idp.example.edu", 443, allow_ip=oidc._is_public_unicast_ip
                )

        # 2) Shared monotonic wall-clock deadline across multi-IP connect attempts.
        clock = [100.0]
        timeouts_seen: list[float | None] = []

        def fake_monotonic() -> float:
            return clock[0]

        def fake_socket(family, socktype, proto=0):
            def on_connect(sock, _addr):
                timeouts_seen.append(sock.timeout)
                clock[0] += 2.0

            return _FakeSocket(
                family,
                socktype,
                proto,
                connect_error=TimeoutError("simulated blackhole"),
                on_connect=on_connect,
            )

        endpoints_32 = [
            (socket.AF_INET, socket.SOCK_STREAM, socket.IPPROTO_TCP, (f"93.184.216.{10 + i}", 443))
            for i in range(32)
        ]
        with (
            mock.patch.object(time, "monotonic", side_effect=fake_monotonic),
            mock.patch.object(socket, "socket", side_effect=fake_socket),
        ):
            with self.assertRaises(TimeoutError):
                oidc._connect_pinned_endpoints(
                    endpoints_32, timeout=5.0, source_address=None
                )
        self.assertEqual(timeouts_seen, [5.0, 3.0, 1.0])

        # 3) EvilPort(int) subclass cannot defeat resolved_port != port.
        class EvilPort(_SpoofInt):
            def __eq__(self, other: object) -> bool:
                return True

            def __ne__(self, other: object) -> bool:
                return False

        with mock.patch.object(
            socket, "getaddrinfo", return_value=[_addrinfo_v4(PUBLIC_IPV4, 8443)]
        ):
            with self.assertRaises(ValueError):
                oidc._resolve_pinned_endpoints(
                    "idp.example.edu", EvilPort(443), allow_ip=oidc._is_public_unicast_ip
                )
        with mock.patch.object(
            socket, "getaddrinfo", return_value=[_addrinfo_v4(PUBLIC_IPV4, EvilPort(8443))]
        ):
            with self.assertRaises(ValueError):
                oidc._resolve_pinned_endpoints(
                    "idp.example.edu", 443, allow_ip=oidc._is_public_unicast_ip
                )

        # 4) [P1-4]: EvilTimeout metaclass spoof and huge int (10**400) raise ValueError, never OverflowError.
        for bad_timeout in (_SpoofInt(5), 10**400, True, False, -1.0, float("nan"), float("inf")):
            with self.subTest(bad_timeout=repr(bad_timeout)):
                with self.assertRaises(ValueError):
                    oidc._connect_pinned_endpoints(
                        endpoints_32[:1], timeout=bad_timeout, source_address=None
                    )

    def test_pinned_https_handler_strips_caller_supplied_host_headers(self):
        ok_body = b'{"keys":[]}'
        ok_http = (
            b"HTTP/1.1 200 OK\r\n"
            b"Content-Type: application/json\r\n"
            + f"Content-Length: {len(ok_body)}\r\n".encode("ascii")
            + b"Connection: close\r\n\r\n"
            + ok_body
        )

        cases = (
            ("title_case_Host", {"Host": "evil.attacker.example"}, {}),
            ("upper_HOST_raw", {}, {"HOST": "evil.attacker.example"}),
            ("lower_host_raw", {}, {"host": "evil.attacker.example"}),
            ("mixed_hOsT_raw", {}, {"hOsT": "evil.attacker.example"}),
        )
        for label, init_hdrs, mutated_hdrs in cases:
            with self.subTest(case=label):
                fake_ctx = _FakeTlsContext()
                handler = oidc._PinnedHTTPSHandler(context=fake_ctx)
                opener = _build_pinned_https_opener(handler)
                req = urllib.request.Request(
                    "https://idp.example.edu/jwks",
                    headers=init_hdrs,
                )
                for k, v in mutated_hdrs.items():
                    req.headers[k] = v

                created: list[_FakeSocket] = []

                def fake_socket(family, socktype, proto=0):
                    s = _FakeSocket(family, socktype, proto, response_bytes=ok_http)
                    created.append(s)
                    return s

                with (
                    mock.patch.object(
                        socket, "getaddrinfo", return_value=[_addrinfo_v4(PUBLIC_IPV4, 443)]
                    ),
                    mock.patch.object(socket, "socket", side_effect=fake_socket),
                ):
                    with opener.open(req, timeout=2.0) as resp:
                        self.assertEqual(json.loads(resp.read()), {"keys": []})

                wire = bytes(created[0].sent)
                head = wire.split(b"\r\n\r\n", 1)[0].decode("iso-8859-1")
                host_lines = [
                    line.split(":", 1)[1].strip()
                    for line in head.split("\r\n")[1:]
                    if line.lower().startswith("host:")
                ]
                self.assertEqual(host_lines, ["idp.example.edu"], head)
                self.assertNotIn(b"evil.attacker.example", wire)
                self.assertEqual(
                    [k for k in req.headers if isinstance(k, str) and k.lower() == "host"],
                    [],
                )
                self.assertEqual(
                    [
                        (k, v)
                        for k, v in req.unredirected_hdrs.items()
                        if isinstance(k, str) and k.lower() == "host"
                    ],
                    [("Host", "idp.example.edu")],
                )

        # [P1-2]: bytes header names and str-subclass header names (e.g. .encode()->b"Host")
        # must be refused outright so a second Host header cannot be smuggled onto the wire.
        class EvilHeaderStr(_SpoofStr):
            def encode(self, encoding: str = "utf-8", errors: str = "strict") -> bytes:
                return b"Host"

        for label, bad_key, bad_val in (
            ("bytes_host_key", b"host", b"evil.attacker.example"),
            ("evil_str_header_key", EvilHeaderStr("X-Safe"), "evil.attacker.example"),
        ):
            with self.subTest(case=label):
                fake_ctx = _FakeTlsContext()
                handler = oidc._PinnedHTTPSHandler(context=fake_ctx)
                opener = _build_pinned_https_opener(handler)
                req = urllib.request.Request("https://idp.example.edu/jwks")
                req.headers[bad_key] = bad_val  # type: ignore[index]
                with (
                    mock.patch.object(
                        socket, "getaddrinfo", return_value=[_addrinfo_v4(PUBLIC_IPV4, 443)]
                    ),
                    mock.patch.object(
                        socket,
                        "socket",
                        side_effect=AssertionError("socket must not open on non-str header name"),
                    ),
                ):
                    with self.assertRaises(ValueError):
                        opener.open(req, timeout=2.0)

    def test_four_remaining_rfc6890_anycast_subnets_blocked(self):
        blocked = (
            ("as112_v4", "192.31.196.1", "https://192.31.196.1/jwks"),
            ("amt_anycast", "192.52.193.1", "https://192.52.193.1/jwks"),
            ("direct_as112_v4", "192.175.48.1", "https://192.175.48.1/jwks"),
            ("direct_as112_v6", "2620:4f:8000::1", "https://[2620:4f:8000::1]/jwks"),
        )
        for label, ip_text, url in blocked:
            with self.subTest(case=label):
                addr = ipaddress.ip_address(ip_text)
                self.assertFalse(oidc._is_public_unicast_ip(addr))
                with self.assertRaises(ValueError):
                    oidc._assert_reachable(url)
                ai = (
                    _addrinfo_v6(ip_text, 443)
                    if isinstance(addr, ipaddress.IPv6Address)
                    else _addrinfo_v4(ip_text, 443)
                )
                with mock.patch.object(socket, "getaddrinfo", return_value=[ai]):
                    with self.assertRaises(ValueError):
                        oidc._resolve_pinned_endpoints(
                            "idp.example.edu", 443, allow_ip=oidc._is_public_unicast_ip
                        )

        # Control: public unicast IPs remain allowed.
        self.assertTrue(oidc._is_public_unicast_ip(ipaddress.ip_address(PUBLIC_IPV4)))
        self.assertTrue(oidc._is_public_unicast_ip(ipaddress.ip_address(PUBLIC_IPV6)))

    def test_pinned_https_opener_ignores_ambient_proxy_and_refuses_explicit_proxy(self):
        ok_body = b'{"keys":[]}'
        ok_http = (
            b"HTTP/1.1 200 OK\r\n"
            b"Content-Type: application/json\r\n"
            + f"Content-Length: {len(ok_body)}\r\n".encode("ascii")
            + b"Connection: close\r\n\r\n"
            + ok_body
        )
        proxy_url = "http://127.0.0.1:9999"
        fake_ctx = _FakeTlsContext()
        handler = oidc._PinnedHTTPSHandler(context=fake_ctx)
        created: list[_FakeSocket] = []

        def fake_socket(family, socktype, proto=0):
            s = _FakeSocket(family, socktype, proto, response_bytes=ok_http)
            created.append(s)
            return s

        with (
            _env_overrides(
                HTTPS_PROXY=proxy_url,
                HTTP_PROXY=proxy_url,
                ALL_PROXY=proxy_url,
                https_proxy=proxy_url,
                http_proxy=proxy_url,
                all_proxy=proxy_url,
            ),
            mock.patch.object(
                urllib.request,
                "getproxies",
                return_value={"http": proxy_url, "https": proxy_url},
            ) as getproxies_mock,
        ):
            opener = _build_pinned_https_opener(handler)
            self.assertFalse(
                any(isinstance(h, urllib.request.ProxyHandler) for h in opener.handlers)
            )
            getproxies_mock.assert_not_called()

            req = urllib.request.Request(
                "https://idp.example.edu/jwks",
                headers={"Host": "evil.attacker.example"},
            )
            with (
                mock.patch.object(
                    socket, "getaddrinfo", return_value=[_addrinfo_v4(PUBLIC_IPV4, 443)]
                ) as gai_mock,
                mock.patch.object(socket, "socket", side_effect=fake_socket),
            ):
                with opener.open(req, timeout=2.0) as resp:
                    self.assertEqual(json.loads(resp.read()), {"keys": []})

            self.assertEqual(gai_mock.call_count, 1)
            self.assertEqual(len(created), 1)
            self.assertEqual(created[0].connected_address, (PUBLIC_IPV4, 443))
            self.assertEqual(fake_ctx.wrapped[0][1], "idp.example.edu")
            wire = bytes(created[0].sent)
            self.assertNotIn(b"evil.attacker.example", wire)
            self.assertIn(b"Host: idp.example.edu\r\n", wire)
            getproxies_mock.assert_not_called()

            # Production proxy refusal in `_PinnedHTTPSHandler` / `_PinnedHTTPSConnection`
            # stays intact: an explicitly proxied Request still fails closed with zero I/O.
            for proxy_type in ("https", "http"):
                with self.subTest(proxy_type=proxy_type):
                    proxied_req = urllib.request.Request("https://idp.example.edu/jwks")
                    proxied_req.set_proxy("127.0.0.1:9999", proxy_type)
                    with (
                        mock.patch.object(
                            socket,
                            "getaddrinfo",
                            side_effect=AssertionError("must not resolve DNS for proxied request"),
                        ),
                        mock.patch.object(
                            socket,
                            "socket",
                            side_effect=AssertionError("must not open socket for proxied request"),
                        ),
                    ):
                        with self.assertRaisesRegex(
                            ValueError, "HTTP proxy tunneling is not supported"
                        ):
                            opener.open(proxied_req, timeout=2.0)


if __name__ == "__main__":
    unittest.main()
