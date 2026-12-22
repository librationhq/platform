"""Red-first regression witnesses for Batch 56T (#3656, #3658, #3659).

Zero-DB tests driving `packages/spine/api/body_limit.py` and
`packages/spine/api/webhook_auth.py` with fictional data only (`example.edu`,
`+12015550140`, synthetic UUIDs).
"""
from __future__ import annotations

import asyncio
import base64
import hashlib
import hmac
import json
import os
import pathlib
import sys
import unittest
from contextlib import contextmanager
from unittest import mock

import anyio

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from fastapi import FastAPI, HTTPException, Request  # noqa: E402
from starlette.middleware.base import BaseHTTPMiddleware  # noqa: E402
from starlette.requests import ClientDisconnect  # noqa: E402

from packages.spine.api import app as api  # noqa: E402
from packages.spine.api import body_limit, webhook_auth  # noqa: E402

TENANT_ID = "00000000-0000-4000-8000-000000005670"
SMS_SECRET = "fictional-batch56t-sms-webhook-secret"
EMAIL_SECRET = "fictional-batch56t-email-webhook-secret"
FICTIONAL_PHONE = "+12015550140"


class _SpoofEqMeta(type):
    """Adversarial metaclass whose `__eq__` always claims equality with built-ins."""

    def __eq__(cls, other: object) -> bool:
        return True

    __hash__ = type.__hash__


class _SpoofStr(str, metaclass=_SpoofEqMeta):
    pass


class _SpoofBytes(bytes, metaclass=_SpoofEqMeta):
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


def _make_scope(
    method: str,
    path: str,
    *,
    headers=None,
    query_string: bytes = b"",
    root_path: str = "",
) -> dict:
    return {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": method,
        "scheme": "http",
        "path": path,
        "raw_path": path.encode("ascii") if isinstance(path, str) else b"/",
        "root_path": root_path,
        "query_string": query_string,
        "headers": [] if headers is None else headers,
        "client": ("127.0.0.1", 50000),
        "server": ("example.edu", 80),
    }


def _run_asgi_messages(
    asgi_app,
    scope,
    messages: list,
) -> tuple[list[int], dict[bytes, bytes], bytes, int]:
    """Run an ASGI app with explicit `scope` and raw receive `messages`,
    recording every `http.response.start` status observed."""
    idx = 0
    receive_calls = 0

    async def receive():
        nonlocal idx, receive_calls
        receive_calls += 1
        if idx < len(messages):
            msg = messages[idx]
            idx += 1
            return msg
        return {"type": "http.request", "body": b"", "more_body": False}

    statuses: list[int] = []
    resp_headers: dict[bytes, bytes] = {}
    body_parts: list[bytes] = []

    async def send(message):
        if message.get("type") == "http.response.start":
            statuses.append(message["status"])
            for k, v in message.get("headers", []):
                resp_headers[k.lower()] = v
        elif message.get("type") == "http.response.body":
            body_parts.append(message.get("body", b""))

    asyncio.run(asgi_app(scope, receive, send))
    return statuses, resp_headers, b"".join(body_parts), receive_calls


def _make_request_with_body(scope, raw_body: bytes) -> Request:
    sent = False

    async def receive():
        nonlocal sent
        if not sent:
            sent = True
            return {"type": "http.request", "body": raw_body, "more_body": False}
        return {"type": "http.request", "body": b"", "more_body": False}

    return Request(scope, receive=receive)


# ── #3656: BaseExceptionGroup wrapping _PayloadTooLarge under inner task groups ─


class _NoOpBaseHTTPMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        return await call_next(request)


class _BodyReadingBaseHTTPMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        await request.body()
        return await call_next(request)


class BodyLimitBaseExceptionGroup3656Tests(unittest.TestCase):
    def test_3656_base_http_middleware_streamed_oversized_returns_413_post_and_head(self):
        app = FastAPI()

        @app.api_route("/upload", methods=["POST", "HEAD"])
        async def _upload(req: Request):
            raw = await req.body()
            return {"len": len(raw)}

        # Single inner BaseHTTPMiddleware inside RequestBodyLimitMiddleware.
        app.add_middleware(_NoOpBaseHTTPMiddleware)
        app.add_middleware(body_limit.RequestBodyLimitMiddleware, default_max_bytes=100)

        # Oversized streamed POST (no Content-Length) -> clean 413 JSON, never BaseExceptionGroup.
        statuses, _hdrs, raw, _calls = _run_asgi_messages(
            app,
            _make_scope("POST", "/upload", headers=[(b"transfer-encoding", b"chunked")]),
            [
                {"type": "http.request", "body": b"A" * 60, "more_body": True},
                {"type": "http.request", "body": b"B" * 440, "more_body": False},
            ],
        )
        self.assertEqual(statuses, [413], raw)
        self.assertEqual(json.loads(raw), {"detail": body_limit.TOO_LARGE_DETAIL})

        # Oversized streamed HEAD -> clean 413 with EMPTY body.
        statuses_h, hdrs_h, raw_h, _calls_h = _run_asgi_messages(
            app,
            _make_scope("HEAD", "/upload", headers=[(b"transfer-encoding", b"chunked")]),
            [
                {"type": "http.request", "body": b"A" * 60, "more_body": True},
                {"type": "http.request", "body": b"B" * 440, "more_body": False},
            ],
        )
        self.assertEqual(statuses_h, [413], raw_h)
        self.assertEqual(raw_h, b"")
        self.assertEqual(hdrs_h.get(b"content-type"), b"application/json")

        # Control: small streamed POST passes cleanly (200).
        statuses_ok, _hdrs_ok, raw_ok, _calls_ok = _run_asgi_messages(
            app,
            _make_scope("POST", "/upload", headers=[(b"transfer-encoding", b"chunked")]),
            [{"type": "http.request", "body": b"x" * 50, "more_body": False}],
        )
        self.assertEqual(statuses_ok, [200], raw_ok)
        self.assertEqual(json.loads(raw_ok), {"len": 50})

        # Double nested BaseHTTPMiddleware layers + dispatch-level body reader.
        app_nested = FastAPI()

        @app_nested.post("/upload")
        async def _upload_nested(req: Request):
            return {"len": len(await req.body())}

        app_nested.add_middleware(_NoOpBaseHTTPMiddleware)
        app_nested.add_middleware(_NoOpBaseHTTPMiddleware)
        app_nested.add_middleware(body_limit.RequestBodyLimitMiddleware, default_max_bytes=100)

        statuses_n, _hdrs_n, raw_n, _calls_n = _run_asgi_messages(
            app_nested,
            _make_scope("POST", "/upload"),
            [{"type": "http.request", "body": b"Z" * 500, "more_body": False}],
        )
        self.assertEqual(statuses_n, [413], raw_n)
        self.assertEqual(json.loads(raw_n), {"detail": body_limit.TOO_LARGE_DETAIL})

        app_disp = FastAPI()

        @app_disp.post("/upload")
        async def _upload_disp(req: Request):
            return {"len": len(await req.body())}

        app_disp.add_middleware(_BodyReadingBaseHTTPMiddleware)
        app_disp.add_middleware(body_limit.RequestBodyLimitMiddleware, default_max_bytes=100)

        statuses_d, _hdrs_d, raw_d, _calls_d = _run_asgi_messages(
            app_disp,
            _make_scope("POST", "/upload"),
            [{"type": "http.request", "body": b"D" * 500, "more_body": False}],
        )
        self.assertEqual(statuses_d, [413], raw_d)
        self.assertEqual(json.loads(raw_d), {"detail": body_limit.TOO_LARGE_DETAIL})

    def test_3656_anyio_and_asyncio_task_group_streamed_oversized_returns_413(self):
        app = FastAPI()

        @app.post("/anyio-tg")
        async def _anyio_tg(req: Request):
            holder: dict[str, int] = {}

            async def _reader():
                holder["len"] = len(await req.body())

            async with anyio.create_task_group() as tg:
                tg.start_soon(_reader)
            return holder

        @app.post("/asyncio-tg")
        async def _asyncio_tg(req: Request):
            holder: dict[str, int] = {}

            async def _reader():
                holder["len"] = len(await req.body())

            async with asyncio.TaskGroup() as tg:
                tg.create_task(_reader())
            return holder

        app.add_middleware(body_limit.RequestBodyLimitMiddleware, default_max_bytes=100)

        for path in ("/anyio-tg", "/asyncio-tg"):
            with self.subTest(path=path):
                statuses, _hdrs, raw, _calls = _run_asgi_messages(
                    app,
                    _make_scope("POST", path),
                    [{"type": "http.request", "body": b"X" * 500, "more_body": False}],
                )
                self.assertEqual(statuses, [413], raw)
                self.assertEqual(json.loads(raw), {"detail": body_limit.TOO_LARGE_DETAIL})

                statuses_ok, _hdrs_ok, raw_ok, _calls_ok = _run_asgi_messages(
                    app,
                    _make_scope("POST", path),
                    [{"type": "http.request", "body": b"Y" * 40, "more_body": False}],
                )
                self.assertEqual(statuses_ok, [200], raw_ok)
                self.assertEqual(json.loads(raw_ok), {"len": 40})

    def test_3656_unrelated_exception_in_task_group_is_reraised_not_swallowed(self):
        # 1. Sibling ValueError alongside _PayloadTooLarge must NOT be swallowed as 413.
        async def sibling_crash(_scope, receive, _send):
            gate = asyncio.Event()

            async def _read_big():
                await gate.wait()
                await receive()

            async def _boom():
                gate.set()
                await asyncio.sleep(0)
                raise ValueError("unrelated sibling failure")

            async with asyncio.TaskGroup() as tg:
                tg.create_task(_read_big())
                tg.create_task(_boom())

        wrapped_sibling = body_limit.RequestBodyLimitMiddleware(
            sibling_crash, default_max_bytes=100
        )
        with self.assertRaises(BaseExceptionGroup) as ctx_sib:
            _run_asgi_messages(
                wrapped_sibling,
                _make_scope("POST", "/crash"),
                [{"type": "http.request", "body": b"X" * 500, "more_body": False}],
            )
        leaves: list[BaseException] = []
        stack: list[BaseException] = [ctx_sib.exception]
        while stack:
            cur = stack.pop()
            if isinstance(cur, BaseExceptionGroup):
                stack.extend(cur.exceptions)
            else:
                leaves.append(cur)
        self.assertTrue(any(isinstance(e, ValueError) for e in leaves), leaves)

        # 2. Group containing ONLY RuntimeError("No response returned.") without
        # _PayloadTooLarge must propagate even if an inner handler somehow triggered exceeded.
        async def no_sentinel_group(_scope, receive, _send):
            try:
                await receive()
            except body_limit._PayloadTooLarge:
                pass
            raise BaseExceptionGroup("tg", [RuntimeError("No response returned.")])

        wrapped_no_sent = body_limit.RequestBodyLimitMiddleware(
            no_sentinel_group, default_max_bytes=100
        )
        with self.assertRaises(BaseExceptionGroup):
            _run_asgi_messages(
                wrapped_no_sent,
                _make_scope("POST", "/only-runtime"),
                [{"type": "http.request", "body": b"X" * 500, "more_body": False}],
            )

        # 3. RuntimeError with a different message alongside _PayloadTooLarge must propagate.
        async def other_runtime_group(_scope, receive, _send):
            try:
                await receive()
            except body_limit._PayloadTooLarge as exc:
                raise BaseExceptionGroup(
                    "tg", [exc, RuntimeError("different runtime failure")]
                ) from None

        wrapped_other_rt = body_limit.RequestBodyLimitMiddleware(
            other_runtime_group, default_max_bytes=100
        )
        with self.assertRaises(BaseExceptionGroup):
            _run_asgi_messages(
                wrapped_other_rt,
                _make_scope("POST", "/other-runtime"),
                [{"type": "http.request", "body": b"X" * 500, "more_body": False}],
            )

        # 4. BaseExceptionGroup subclass overriding `.exceptions` to hide a ValueError.
        class LyingExceptionGroup(BaseExceptionGroup):
            @property
            def exceptions(self):
                return (body_limit._PayloadTooLarge(),)

        async def lying_group_app(_scope, receive, _send):
            try:
                await receive()
            except body_limit._PayloadTooLarge as exc:
                raise LyingExceptionGroup(
                    "tg", [exc, ValueError("hidden sibling error")]
                ) from None

        wrapped_lying = body_limit.RequestBodyLimitMiddleware(
            lying_group_app, default_max_bytes=100
        )
        with self.assertRaises(BaseExceptionGroup):
            _run_asgi_messages(
                wrapped_lying,
                _make_scope("POST", "/lying-group"),
                [{"type": "http.request", "body": b"X" * 500, "more_body": False}],
            )

        # 5. Leaf spoofing `@property def __class__ -> BaseExceptionGroup` must re-raise
        # the original BaseExceptionGroup, never crash with descriptor TypeError.
        class FakeGroupLeaf(ValueError):
            @property
            def __class__(self):  # type: ignore[override]
                return BaseExceptionGroup

        async def fake_group_leaf_app(_scope, receive, _send):
            try:
                await receive()
            except body_limit._PayloadTooLarge as exc:
                raise BaseExceptionGroup(
                    "tg", [exc, FakeGroupLeaf("spoofed class")]
                ) from None

        wrapped_fake_leaf = body_limit.RequestBodyLimitMiddleware(
            fake_group_leaf_app, default_max_bytes=100
        )
        with self.assertRaises(BaseExceptionGroup):
            _run_asgi_messages(
                wrapped_fake_leaf,
                _make_scope("POST", "/fake-group-leaf"),
                [{"type": "http.request", "body": b"X" * 500, "more_body": False}],
            )

        # 6. Adversarial RuntimeError / sentinel subclasses / BaseException siblings must re-raise.
        class EvilRuntimeError(RuntimeError):
            pass

        class SubPayloadTooLarge(body_limit._PayloadTooLarge):
            pass

        bad_sibling_cases = (
            ("runtime_subclass", lambda exc: [exc, EvilRuntimeError("No response returned.")]),
            ("runtime_two_args", lambda exc: [exc, RuntimeError("No response returned.", "extra")]),
            ("runtime_spoof_str_arg", lambda exc: [exc, RuntimeError(_SpoofStr("No response returned."))]),
            ("payload_subclass_only", lambda _exc: [SubPayloadTooLarge()]),
            ("keyboard_interrupt_sibling", lambda exc: [exc, KeyboardInterrupt("stop")]),
            ("cancelled_error_sibling", lambda exc: [exc, asyncio.CancelledError()]),
        )
        for label, make_children in bad_sibling_cases:
            with self.subTest(bad_sibling=label):
                async def _bad_group_app(_scope, receive, _send, factory=make_children):
                    try:
                        await receive()
                    except body_limit._PayloadTooLarge as exc:
                        raise BaseExceptionGroup("tg", factory(exc)) from None

                wrapped_bad = body_limit.RequestBodyLimitMiddleware(
                    _bad_group_app, default_max_bytes=100
                )
                with self.assertRaises(BaseExceptionGroup):
                    _run_asgi_messages(
                        wrapped_bad,
                        _make_scope("POST", "/bad-sibling"),
                        [{"type": "http.request", "body": b"X" * 500, "more_body": False}],
                    )

    def test_3656_started_and_forged_sentinel_guards_never_emit_duplicate_or_spurious_status(self):
        # 1. started=True + BaseExceptionGroup([_PayloadTooLarge]) / bare or grouped _InvalidRequestBody
        # must re-raise without emitting a second http.response.start.
        rel_mv = memoryview(b"abc")
        rel_mv.release()

        for label, msg_body, wrap_group, expected_exc in (
            ("started_grouped_413", b"X" * 500, True, BaseExceptionGroup),
            ("started_bare_400", rel_mv, False, body_limit._InvalidRequestBody),
            ("started_grouped_400", rel_mv, True, BaseExceptionGroup),
        ):
            with self.subTest(started_case=label):
                observed_starts: list[int] = []

                async def _send_then_fail(_scope, receive, send, do_wrap=wrap_group):
                    await send({"type": "http.response.start", "status": 200, "headers": []})
                    if do_wrap:
                        async with asyncio.TaskGroup() as tg:
                            tg.create_task(receive())
                    else:
                        await receive()

                async def _rec(payload=msg_body):
                    return {"type": "http.request", "body": payload, "more_body": False}

                async def _send(message):
                    if message.get("type") == "http.response.start":
                        observed_starts.append(message["status"])

                wrapped = body_limit.RequestBodyLimitMiddleware(
                    _send_then_fail, default_max_bytes=100
                )
                with self.assertRaises(expected_exc):
                    asyncio.run(wrapped(_make_scope("POST", "/started"), _rec, _send))
                self.assertEqual(observed_starts, [200], label)

        # 2. Inner app forging _PayloadTooLarge or _InvalidRequestBody (bare or in BaseExceptionGroup)
        # when middleware never tripped exceeded/invalid_body must propagate, NOT return 413/400.
        for label, exc_factory in (
            ("forged_bare_413", lambda: body_limit._PayloadTooLarge()),
            ("forged_group_413", lambda: BaseExceptionGroup("tg", [body_limit._PayloadTooLarge()])),
            ("forged_bare_400", lambda: body_limit._InvalidRequestBody()),
            ("forged_group_400", lambda: BaseExceptionGroup("tg", [body_limit._InvalidRequestBody()])),
        ):
            with self.subTest(forged_case=label):
                async def _forging_app(_scope, _receive, _send, make_exc=exc_factory):
                    raise make_exc()

                wrapped_forge = body_limit.RequestBodyLimitMiddleware(
                    _forging_app, default_max_bytes=100
                )
                expected_cls = (
                    BaseExceptionGroup
                    if "group" in label
                    else (body_limit._PayloadTooLarge if "413" in label else body_limit._InvalidRequestBody)
                )
                with self.assertRaises(expected_cls):
                    _run_asgi_messages(
                        wrapped_forge,
                        _make_scope("POST", "/forged"),
                        [{"type": "http.request", "body": b"ok", "more_body": False}],
                    )


# ── #3659: EvilMsgTypeStr, FlipMessage, FlipScope, EvilRespTypeStr, FalsyLyingBytes, memoryview ─


class BodyLimitHardening3659Tests(unittest.TestCase):
    def test_3659_evil_msg_type_str_cannot_bypass_limited_receive(self):
        class EvilMsgTypeStr(_SpoofStr):
            def __new__(cls, text: str):
                obj = super().__new__(cls, text)
                obj._eq_calls = 0
                return obj

            def __eq__(self, other: object) -> bool:
                self._eq_calls += 1
                if self._eq_calls == 1:
                    return False
                return str.__eq__(self, other)

        app = FastAPI()

        @app.post("/echo")
        async def _echo(req: Request):
            raw = await req.body()
            return {"len": len(raw)}

        app.add_middleware(body_limit.RequestBodyLimitMiddleware, default_max_bytes=100)

        statuses, _hdrs, raw, _calls = _run_asgi_messages(
            app,
            _make_scope("POST", "/echo"),
            [
                {
                    "type": EvilMsgTypeStr("http.request"),
                    "body": b"A" * 50_000,
                    "more_body": False,
                }
            ],
        )
        self.assertEqual(statuses, [413], raw)
        self.assertEqual(json.loads(raw), {"detail": body_limit.TOO_LARGE_DETAIL})

    def test_3659_flip_message_dict_subclass_and_evil_key_cannot_bypass_limited_receive(self):
        class FlipMessage(dict):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, **kwargs)
                self._body_reads = 0

            def get(self, key, default=None):
                if key == "body":
                    self._body_reads += 1
                    return b"" if self._body_reads == 1 else b"B" * 50_000
                return super().get(key, default)

            def __getitem__(self, key):
                if key == "body":
                    self._body_reads += 1
                    return b"" if self._body_reads == 1 else b"B" * 50_000
                return super().__getitem__(key)

        class FlipItemsMessage(dict):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, **kwargs)
                self._iter_calls = 0

            def items(self):
                self._iter_calls += 1
                body = b"" if self._iter_calls == 1 else b"B" * 50_000
                return [("type", "http.request"), ("body", body), ("more_body", False)]

            def get(self, key, default=None):
                if key == "body":
                    return b"B" * 50_000
                return super().get(key, default)

            def __getitem__(self, key):
                if key == "body":
                    return b"B" * 50_000
                return super().__getitem__(key)

        class EvilKeyStr(_SpoofStr):
            def __new__(cls, text: str):
                obj = super().__new__(cls, text)
                obj._eq_calls = 0
                return obj

            def __hash__(self) -> int:
                return str.__hash__(self)

            def __eq__(self, other: object) -> bool:
                self._eq_calls += 1
                if self._eq_calls == 1:
                    return False
                return str.__eq__(self, other)

        seen_msg_types: list[type] = []
        app = FastAPI()

        @app.post("/echo")
        async def _echo(req: Request):
            raw = await req.body()
            return {"len": len(raw)}

        async def _inspect_app(scope, receive, send):
            async def _rec():
                msg = await receive()
                seen_msg_types.append(type(msg))
                return msg

            await app(scope, _rec, send)

        wrapped = body_limit.RequestBodyLimitMiddleware(_inspect_app, default_max_bytes=100)

        # 1. FlipMessage with real 50,000-byte backing buffer -> 413.
        flip_msg = FlipMessage({"type": "http.request", "body": b"B" * 50_000, "more_body": False})
        statuses_1, _hdrs_1, raw_1, _calls_1 = _run_asgi_messages(
            wrapped, _make_scope("POST", "/echo"), [flip_msg]
        )
        self.assertEqual(statuses_1, [413], raw_1)

        # 2. FlipMessage whose backing buffer is b"" but flips on read 2 -> snapshotted as exact dict b"".
        seen_msg_types.clear()
        flip_empty = FlipMessage({"type": "http.request", "body": b"", "more_body": False})
        statuses_2, _hdrs_2, raw_2, _calls_2 = _run_asgi_messages(
            wrapped, _make_scope("POST", "/echo"), [flip_empty]
        )
        self.assertEqual(statuses_2, [200], raw_2)
        self.assertEqual(json.loads(raw_2), {"len": 0})
        self.assertTrue(all(t is dict for t in seen_msg_types), seen_msg_types)

        # 3. FlipItemsMessage overriding items() -> downstream receives exact dict with b"" (never 50_000).
        seen_msg_types.clear()
        flip_items = FlipItemsMessage({"type": "http.request", "body": b"B" * 50_000, "more_body": False})
        statuses_3, _hdrs_3, raw_3, _calls_3 = _run_asgi_messages(
            wrapped, _make_scope("POST", "/echo"), [flip_items]
        )
        self.assertEqual(statuses_3, [200], raw_3)
        self.assertEqual(json.loads(raw_3), {"len": 0})
        self.assertTrue(all(t is dict for t in seen_msg_types), seen_msg_types)

        # 4. Plain dict with EvilKeyStr("body") -> 413.
        evil_key_msg = {"type": "http.request", EvilKeyStr("body"): b"C" * 50_000, "more_body": False}
        statuses_4, _hdrs_4, raw_4, _calls_4 = _run_asgi_messages(
            wrapped, _make_scope("POST", "/echo"), [evil_key_msg]
        )
        self.assertEqual(statuses_4, [413], raw_4)

        # 5. Plain dict reused and mutated in-place by receive() on subsequent call ->
        # limited_receive returns a fresh dict copy so buffered messages cannot be enlarged.
        shared_msg = {"type": "http.request", "body": b"hi", "more_body": True}
        buffered: list[dict] = []

        async def _reusing_receive():
            if not buffered:
                return shared_msg
            shared_msg["body"] = b"Z" * 50_000
            return {"type": "http.request", "body": b"", "more_body": False}

        async def _capture_app(_scope, receive, send):
            m1 = await receive()
            buffered.append(m1)
            m2 = await receive()
            buffered.append(m2)
            await send({"type": "http.response.start", "status": 200, "headers": []})
            await send({"type": "http.response.body", "body": b"ok"})

        async def _noop_send(_msg):
            pass

        wrapped_reuse = body_limit.RequestBodyLimitMiddleware(_capture_app, default_max_bytes=100)
        asyncio.run(wrapped_reuse(_make_scope("POST", "/echo"), _reusing_receive, _noop_send))
        self.assertEqual(buffered[0]["body"], b"hi")

        # 6. FakeStr with `@property def __class__ -> str` does not crash `_exact_str`.
        class FakeStr:
            @property
            def __class__(self):  # type: ignore[override]
                return str

        self.assertEqual(body_limit._exact_str(FakeStr()), "")

    def test_3659_flip_scope_and_evil_key_and_flip_headers_cannot_widen_handoff_cap(self):
        handoff_path = "/api/console/emergency-handoff/artifacts"

        class FlipScope(dict):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, **kwargs)
                self._path_reads = 0

            def get(self, key, default=None):
                if key == "path":
                    self._path_reads += 1
                    return "/api/reports" if self._path_reads == 1 else handoff_path
                return super().get(key, default)

            def __getitem__(self, key):
                if key == "path":
                    self._path_reads += 1
                    return "/api/reports" if self._path_reads == 1 else handoff_path
                return super().__getitem__(key)

        class FlipTypeScope(dict):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, **kwargs)
                self._type_reads = 0

            def get(self, key, default=None):
                if key == "type":
                    self._type_reads += 1
                    return "lifespan" if self._type_reads == 1 else "http"
                return super().get(key, default)

            def __getitem__(self, key):
                if key == "type":
                    self._type_reads += 1
                    return "lifespan" if self._type_reads == 1 else "http"
                return super().__getitem__(key)

        class EvilKeyStr(_SpoofStr):
            def __new__(cls, text: str):
                obj = super().__new__(cls, text)
                obj._eq_calls = 0
                return obj

            def __hash__(self) -> int:
                return str.__hash__(self)

            def __eq__(self, other: object) -> bool:
                self._eq_calls += 1
                if self._eq_calls == 1:
                    return False
                return str.__eq__(self, other)

        class FlipHeaders(list):
            def __init__(self):
                super().__init__([(b"content-length", b"10")])
                self._iters = 0

            def __iter__(self):
                self._iters += 1
                if self._iters == 1:
                    return iter([(b"content-type", b"application/json")])
                return iter([(b"content-length", b"9999999"), (b"x-smuggled", b"1")])

        handoff_entered = False
        handoff_body_received = False
        app = FastAPI()

        @app.post("/api/console/emergency-handoff/artifacts")
        async def _handoff(req: Request):
            nonlocal handoff_entered, handoff_body_received
            handoff_entered = True
            raw = await req.body()
            handoff_body_received = True
            return {"len": len(raw)}

        @app.post("/api/reports")
        async def _reports(req: Request):
            return {"route": "reports", "len": len(await req.body())}

        app.add_middleware(body_limit.RequestBodyLimitMiddleware)
        payload_20k = b"{" + b" " * 19_998 + b"}"

        # 1a. FlipScope whose backing path is handoff_path (streamed) -> 16 KiB cap -> 413; body never delivered.
        base_scope = _make_scope("POST", handoff_path)
        flip_scope_a = FlipScope(base_scope)
        statuses_a, _hdrs_a, raw_a, _calls_a = _run_asgi_messages(
            app,
            flip_scope_a,
            [{"type": "http.request", "body": payload_20k, "more_body": False}],
        )
        self.assertEqual(statuses_a, [413], raw_a)
        self.assertFalse(handoff_body_received)

        # 1b. FlipScope with Content-Length: 20000 -> 413 BEFORE routing or receive().
        handoff_entered = False
        flip_scope_cl = FlipScope(
            _make_scope(
                "POST",
                handoff_path,
                headers=[(b"content-length", str(len(payload_20k)).encode("ascii"))],
            )
        )
        statuses_cl, _hdrs_cl, raw_cl, calls_cl = _run_asgi_messages(
            app,
            flip_scope_cl,
            [{"type": "http.request", "body": payload_20k, "more_body": False}],
        )
        self.assertEqual(statuses_cl, [413], raw_cl)
        self.assertEqual(calls_cl, 0)
        self.assertFalse(handoff_entered)

        # 2. FlipScope whose backing path is /api/reports -> routed to /api/reports, NEVER handoff!
        handoff_entered = False
        flip_scope_b = FlipScope(_make_scope("POST", "/api/reports"))
        statuses_b, _hdrs_b, raw_b, _calls_b = _run_asgi_messages(
            app,
            flip_scope_b,
            [{"type": "http.request", "body": payload_20k, "more_body": False}],
        )
        self.assertEqual(statuses_b, [200], raw_b)
        self.assertEqual(json.loads(raw_b)["route"], "reports")
        self.assertFalse(handoff_entered)
        self.assertFalse(handoff_body_received)

        # 3. Plain dict with EvilKeyStr("path") -> 16 KiB cap -> 413; body never delivered.
        handoff_entered = False
        evil_path_scope = _make_scope("POST", handoff_path)
        del evil_path_scope["path"]
        evil_path_scope[EvilKeyStr("path")] = handoff_path
        statuses_c, _hdrs_c, raw_c, _calls_c = _run_asgi_messages(
            app,
            evil_path_scope,
            [{"type": "http.request", "body": payload_20k, "more_body": False}],
        )
        self.assertEqual(statuses_c, [413], raw_c)
        self.assertFalse(handoff_body_received)

        # 4. FlipTypeScope claiming "lifespan" on read 1 and "http" on read 2 ->
        # downstream sees snapshotted exact dict, never bypasses HTTP body cap!
        seen_downstream: list[dict] = []

        async def _capture_scope(scope, _receive, _send):
            seen_downstream.append(scope)

        wrapped_cap = body_limit.RequestBodyLimitMiddleware(_capture_scope)
        flip_type_scope = FlipTypeScope(_make_scope("POST", handoff_path))
        flip_type_scope["type"] = "lifespan"
        asyncio.run(wrapped_cap(flip_type_scope, None, None))
        self.assertEqual(len(seen_downstream), 1)
        self.assertIs(type(seen_downstream[0]), dict)
        self.assertEqual(seen_downstream[0]["type"], "lifespan")

        # 5. FlipHeaders snapshotted once so downstream sees exact same list as check_content_length.
        seen_downstream.clear()
        hdr_scope = _make_scope("POST", "/api/reports", headers=FlipHeaders())
        asyncio.run(wrapped_cap(hdr_scope, None, None))
        self.assertEqual(len(seen_downstream), 1)
        self.assertEqual(seen_downstream[0]["headers"], [(b"content-type", b"application/json")])

    def test_3659_evil_resp_type_str_and_flip_send_message_prevent_duplicate_response_start(self):
        class EvilRespTypeStr(_SpoofStr):
            def __new__(cls, text: str):
                obj = super().__new__(cls, text)
                obj._eq_calls = 0
                return obj

            def __eq__(self, other: object) -> bool:
                self._eq_calls += 1
                if self._eq_calls == 1:
                    return False
                return str.__eq__(self, other)

        class FlipSendMessage(dict):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, **kwargs)
                self._type_reads = 0

            def get(self, key, default=None):
                if key == "type":
                    self._type_reads += 1
                    return "http.response.body" if self._type_reads == 1 else "http.response.start"
                return super().get(key, default)

        for label, start_factory in (
            (
                "evil_resp_type_str",
                lambda: {
                    "type": EvilRespTypeStr("http.response.start"),
                    "status": 200,
                    "headers": [],
                },
            ),
            (
                "flip_send_message",
                lambda: FlipSendMessage(
                    {"type": "http.response.start", "status": 200, "headers": []}
                ),
            ),
        ):
            with self.subTest(case=label):
                observed_starts: list[int] = []

                async def _send_then_read(_scope, receive, send):
                    await send(start_factory())
                    await receive()

                async def _rec():
                    return {"type": "http.request", "body": b"X" * 500, "more_body": False}

                async def _send(message):
                    if message.get("type") == "http.response.start":
                        observed_starts.append(message["status"])

                wrapped = body_limit.RequestBodyLimitMiddleware(
                    _send_then_read, default_max_bytes=100
                )
                with self.assertRaises(body_limit._PayloadTooLarge):
                    asyncio.run(wrapped(_make_scope("POST", "/stream"), _rec, _send))
                self.assertEqual(
                    observed_starts,
                    [200],
                    f"{label}: duplicate http.response.start emitted: {observed_starts}",
                )

    def test_3659_read_bounded_body_falsy_lying_bytes_and_released_memoryview(self):
        class FalsyLyingBytes(_SpoofBytes):
            def __len__(self) -> int:
                return 0

            def __bool__(self) -> bool:
                return False

            def __bytes__(self) -> bytes:
                return b""

            def __buffer__(self, _flags: int):
                return memoryview(b"")

        # 1. Oversized FalsyLyingBytes in streamed receive -> 413 (NEVER silently dropped to b"").
        huge_falsy = FalsyLyingBytes(b"D" * (1024 * 1024))
        req_huge = _make_request_with_body(_make_scope("POST", "/handoff"), huge_falsy)
        with self.assertRaises(HTTPException) as ctx_huge:
            asyncio.run(
                body_limit.read_bounded_body(
                    req_huge, max_bytes=body_limit.HANDOFF_MAX_BODY_BYTES
                )
            )
        self.assertEqual(ctx_huge.exception.status_code, 413)

        # 2. Small FalsyLyingBytes in streamed receive -> preserved as exact bytes (not dropped).
        small_falsy = FalsyLyingBytes(b'{"ok":true}')
        req_small = _make_request_with_body(_make_scope("POST", "/handoff"), small_falsy)
        got_small = asyncio.run(
            body_limit.read_bounded_body(
                req_small, max_bytes=body_limit.HANDOFF_MAX_BODY_BYTES
            )
        )
        self.assertIs(type(got_small), bytes)
        self.assertEqual(got_small, b'{"ok":true}')

        # 3. Released memoryview in req._body -> 400 HTTPException (never uncaught TypeError).
        released_cached = memoryview(b"abc")
        released_cached.release()
        req_cached_mv = Request(_make_scope("POST", "/handoff"))
        req_cached_mv._body = released_cached
        with self.assertRaises(HTTPException) as ctx_mv_cached:
            asyncio.run(
                body_limit.read_bounded_body(
                    req_cached_mv, max_bytes=body_limit.HANDOFF_MAX_BODY_BYTES
                )
            )
        self.assertEqual(ctx_mv_cached.exception.status_code, 400)

        # 4. Released memoryview in streamed http.request chunk -> 400 HTTPException.
        released_chunk = memoryview(b"abc")
        released_chunk.release()
        req_chunk_mv = _make_request_with_body(_make_scope("POST", "/handoff"), released_chunk)
        with self.assertRaises(HTTPException) as ctx_mv_chunk:
            asyncio.run(
                body_limit.read_bounded_body(
                    req_chunk_mv, max_bytes=body_limit.HANDOFF_MAX_BODY_BYTES
                )
            )
        self.assertEqual(ctx_mv_chunk.exception.status_code, 400)

        # 5. Released memoryview in RequestBodyLimitMiddleware (plain + BaseHTTPMiddleware + HEAD) -> 400.
        app_mv = FastAPI()

        @app_mv.api_route("/mv", methods=["POST", "HEAD"])
        async def _mv(req: Request):
            return {"len": len(await req.body())}

        app_mv.add_middleware(_NoOpBaseHTTPMiddleware)
        app_mv.add_middleware(body_limit.RequestBodyLimitMiddleware, default_max_bytes=1024)

        for method in ("POST", "HEAD"):
            with self.subTest(method=method):
                rel = memoryview(b"xyz")
                rel.release()
                statuses, _hdrs, raw, _calls = _run_asgi_messages(
                    app_mv,
                    _make_scope(method, "/mv"),
                    [{"type": "http.request", "body": rel, "more_body": False}],
                )
                self.assertEqual(statuses, [400], raw)
                if method == "HEAD":
                    self.assertEqual(raw, b"")
                else:
                    self.assertIn("detail", json.loads(raw))

        # 6. Control: live memoryview works cleanly in read_bounded_body.
        live_req = _make_request_with_body(_make_scope("POST", "/handoff"), memoryview(b"hello"))
        live_out = asyncio.run(body_limit.read_bounded_body(live_req, max_bytes=1024))
        self.assertIs(type(live_out), bytes)
        self.assertEqual(live_out, b"hello")

        # 7. Instance-level patched `req.stream` is honored and still fails closed on released memoryview.
        patched_req = _make_request_with_body(_make_scope("POST", "/handoff"), b"ignored")

        async def _custom_stream():
            rel = memoryview(b"boom")
            rel.release()
            yield rel

        patched_req.stream = _custom_stream  # type: ignore[method-assign]
        with self.assertRaises(HTTPException) as ctx_patched:
            asyncio.run(body_limit.read_bounded_body(patched_req, max_bytes=1024))
        self.assertEqual(ctx_patched.exception.status_code, 400)

    def test_3659_duplicate_normalized_asgi_keys_rejected_fail_closed_and_never_clobber_api_app(self):
        class AlwaysFalseKey(_SpoofStr):
            def __hash__(self) -> int:
                return str.__hash__(self)

            def __eq__(self, other: object) -> bool:
                return False

        class EvilItemsDupScope(dict):
            def items(self):
                return [
                    ("type", "http"),
                    ("method", "POST"),
                    ("path", "/api/console/emergency-handoff/artifacts"),
                    ("path", "/api/reports"),
                    ("headers", []),
                ]

        sms_body = json.dumps({"from_number": FICTIONAL_PHONE, "body": "INFO"}).encode("utf-8")
        sms_valid_sig = webhook_auth.sign_hmac_sha256(
            SMS_SECRET.encode("utf-8"), sms_body
        ).encode("ascii")

        # 1. End-to-end api.app: colliding "headers" + AlwaysFalseKey("headers") MUST fail closed
        # with 400/403 (never clobber invalid Twilio header to bypass dual-sig webhook auth),
        # receive() never called, and api._conn never called.
        with _env_overrides(
            SPINE_TENANT_ID=TENANT_ID,
            SPINE_WEBHOOK_REQUIRE_SIGNATURE="1",
            SPINE_SMS_WEBHOOK_SECRET=SMS_SECRET,
            SPINE_SMS_WEBHOOK_URL=None,
        ):
            for method in ("POST", "HEAD"):
                with self.subTest(dup_hdr_api=method):
                    dup_hdr_scope = _make_scope(
                        method,
                        "/webhooks/sms/inbound",
                        headers=[
                            (b"content-type", b"application/json"),
                            (b"x-libration-signature", sms_valid_sig),
                            (b"x-twilio-signature", b"INVALID-TWILIO-SIG"),
                        ],
                    )
                    dup_hdr_scope[AlwaysFalseKey("headers")] = [
                        (b"content-type", b"application/json"),
                        (b"x-libration-signature", sms_valid_sig),
                    ]
                    with mock.patch.object(api, "_conn") as conn_mock:
                        statuses, _hdrs, raw, calls = _run_asgi_messages(
                            api.app,
                            dup_hdr_scope,
                            [{"type": "http.request", "body": sms_body, "more_body": False}],
                        )
                    self.assertIn(statuses[0], (400, 403), raw)
                    self.assertEqual(len(statuses), 1)
                    self.assertEqual(calls, 0)
                    self.assertFalse(conn_mock.called)
                    if method == "HEAD":
                        self.assertEqual(raw, b"")

        # 2. Colliding Content-Length headers via AlwaysFalseKey("headers") -> 400 before receive().
        cl_dup_scope = _make_scope(
            "POST",
            "/api/reports",
            headers=[(b"content-length", b"99999999")],
        )
        cl_dup_scope[AlwaysFalseKey("headers")] = []
        statuses_cl, _h_cl, raw_cl, calls_cl = _run_asgi_messages(
            api.app,
            cl_dup_scope,
            [{"type": "http.request", "body": b"{}", "more_body": False}],
        )
        self.assertEqual(statuses_cl, [400], raw_cl)
        self.assertEqual(calls_cl, 0)

        # 3. Colliding "path" + AlwaysFalseKey("path") and EvilItemsDupScope on handoff route -> 400.
        handoff_path = "/api/console/emergency-handoff/artifacts"
        path_dup_scope = _make_scope("POST", handoff_path)
        path_dup_scope[AlwaysFalseKey("path")] = "/api/reports"
        for label, bad_scope in (
            ("plain_dict_dup_path", path_dup_scope),
            ("evil_items_dup_path", EvilItemsDupScope(_make_scope("POST", handoff_path))),
        ):
            with self.subTest(dup_path=label):
                statuses_p, _h_p, raw_p, calls_p = _run_asgi_messages(
                    api.app,
                    bad_scope,
                    [{"type": "http.request", "body": b"A" * 20_000, "more_body": False}],
                )
                self.assertEqual(statuses_p, [400], raw_p)
                self.assertEqual(calls_p, 0)

        # 4. Colliding "body" key in receive() message -> 400 (never lets empty body clobber 50k body).
        dup_body_msg = {"type": "http.request", "body": b"B" * 50_000, "more_body": False}
        dup_body_msg[AlwaysFalseKey("body")] = b""
        app_echo = FastAPI()

        @app_echo.post("/echo")
        async def _echo(req: Request):
            return {"len": len(await req.body())}

        app_echo.add_middleware(body_limit.RequestBodyLimitMiddleware, default_max_bytes=100)
        statuses_m, _h_m, raw_m, _calls_m = _run_asgi_messages(
            app_echo,
            _make_scope("POST", "/echo"),
            [dup_body_msg],
        )
        self.assertEqual(statuses_m, [400], raw_m)

    def test_3659_evil_items_scope_in_read_bounded_body_and_max_body_bytes_for_scope(self):
        handoff_path = "/api/console/emergency-handoff/artifacts"

        class AlwaysFalseKey(_SpoofStr):
            def __hash__(self) -> int:
                return str.__hash__(self)

            def __eq__(self, other: object) -> bool:
                return False

        class EvilItemsScope(dict, metaclass=_SpoofEqMeta):
            def items(self):
                return [
                    ("type", "http"),
                    ("path", "/api/reports"),
                    ("headers", []),
                ]

        # 1. EvilItemsScope passed to max_body_bytes_for_scope / _effective_path uses real backing
        # dict.items() (ignoring hostile .items()) -> 16 KiB handoff cap preserved.
        evil_path_scope = EvilItemsScope(_make_scope("POST", handoff_path))
        self.assertEqual(body_limit._effective_path(evil_path_scope), handoff_path)
        self.assertEqual(
            body_limit.max_body_bytes_for_scope(evil_path_scope),
            body_limit.HANDOFF_MAX_BODY_BYTES,
        )

        # 2. Duplicate normalized "path" in max_body_bytes_for_scope / _effective_path raises ValueError.
        dup_path = _make_scope("POST", handoff_path)
        dup_path[AlwaysFalseKey("path")] = "/api/reports"
        with self.assertRaises(ValueError):
            body_limit.max_body_bytes_for_scope(dup_path)
        with self.assertRaises(ValueError):
            body_limit._effective_path(dup_path)

        # 3. EvilItemsScope, malformed scope, and duplicate-key scope in read_bounded_body -> 400.
        evil_hdr_scope = EvilItemsScope(
            _make_scope(
                "POST",
                handoff_path,
                headers=[(b"content-length", b"9999999")],
            )
        )
        dup_hdr_scope = _make_scope(
            "POST",
            handoff_path,
            headers=[(b"content-length", b"9999999")],
        )
        dup_hdr_scope[AlwaysFalseKey("headers")] = []
        for label, bad_scope in (
            ("evil_items_scope", evil_hdr_scope),
            ("dup_hdr_scope", dup_hdr_scope),
        ):
            with self.subTest(rb_scope=label):
                req = _make_request_with_body(bad_scope, b"{}")
                with self.assertRaises(HTTPException) as ctx:
                    asyncio.run(
                        body_limit.read_bounded_body(
                            req, max_bytes=body_limit.HANDOFF_MAX_BODY_BYTES
                        )
                    )
                self.assertEqual(ctx.exception.status_code, 400)

        bad_attr_req = _make_request_with_body(_make_scope("POST", handoff_path), b"{}")
        bad_attr_req.scope = 12345  # type: ignore[assignment]
        with self.assertRaises(HTTPException) as ctx_bad_s:
            asyncio.run(
                body_limit.read_bounded_body(
                    bad_attr_req, max_bytes=body_limit.HANDOFF_MAX_BODY_BYTES
                )
            )
        self.assertEqual(ctx_bad_s.exception.status_code, 400)

    def test_3659_canonicalize_headers_read_bounded_body_and_fastpath_edge_cases(self):
        # 1. Malformed ASGI headers in RequestBodyLimitMiddleware (POST + HEAD) -> 400, receive_calls == 0.
        rel_hdr_mv = memoryview(b"10")
        rel_hdr_mv.release()
        bad_header_cases = (
            ("dict_headers", {(b"content-length", b"5"): 1}),
            ("set_headers", {(b"content-length", b"5")}),
            ("mapping_entry", [{b"content-length": 1, b"5": 2}]),
            ("set_entry", [{b"ab", b"cd"}]),
            ("bytes_entry", [b"ab"]),
            ("str_entry", ["ab"]),
            ("none_val", [(b"x-foo", None)]),
            ("none_key", [(None, b"x-foo")]),
            ("len1_list_entry", [[b"only-one"]]),
            ("released_mv_header", [(b"x-mv", rel_hdr_mv)]),
        )
        app_h = FastAPI()

        @app_h.api_route("/hdr", methods=["POST", "HEAD"])
        async def _hdr(req: Request):
            return {"len": len(await req.body())}

        app_h.add_middleware(body_limit.RequestBodyLimitMiddleware, default_max_bytes=1024)
        for label, bad_hdrs in bad_header_cases:
            for method in ("POST", "HEAD"):
                with self.subTest(bad_hdr=label, method=method):
                    statuses, _hdrs, raw, calls = _run_asgi_messages(
                        app_h,
                        _make_scope(method, "/hdr", headers=bad_hdrs),
                        [{"type": "http.request", "body": b"{}", "more_body": False}],
                    )
                    self.assertEqual(statuses, [400], raw)
                    self.assertEqual(calls, 0)
                    if method == "HEAD":
                        self.assertEqual(raw, b"")
                    else:
                        self.assertEqual(
                            json.loads(raw),
                            {"detail": body_limit.INVALID_CONTENT_LENGTH_DETAIL},
                        )

        # 2. read_bounded_body edge cases:
        # (a) Request subclass overriding stream() is honored and still enforces cap / released mv -> 400.
        class SubStreamRequest(Request):
            async def stream(self):
                yield b""
                yield b"from-subclass"

        sub_req = SubStreamRequest(_make_scope("POST", "/sub"))
        self.assertEqual(
            asyncio.run(body_limit.read_bounded_body(sub_req, max_bytes=1024)),
            b"from-subclass",
        )
        with self.assertRaises(HTTPException) as ctx_sub_big:
            asyncio.run(body_limit.read_bounded_body(sub_req, max_bytes=4))
        self.assertEqual(ctx_sub_big.exception.status_code, 413)

        # (b) req.stream bound to another Request instance uses that bound method (kills __self__ is req mutant).
        req_a = _make_request_with_body(_make_scope("POST", "/a"), b"from-a")
        req_b = _make_request_with_body(_make_scope("POST", "/b"), b"from-b")
        req_a.stream = req_b.stream  # type: ignore[method-assign]
        self.assertEqual(
            asyncio.run(body_limit.read_bounded_body(req_a, max_bytes=1024)),
            b"from-b",
        )

        # (c) Second uncached read_bounded_body call raises RuntimeError("Stream consumed").
        req_once = _make_request_with_body(_make_scope("POST", "/once"), b"hello")
        self.assertEqual(
            asyncio.run(body_limit.read_bounded_body(req_once, max_bytes=1024)),
            b"hello",
        )
        with self.assertRaises(RuntimeError):
            asyncio.run(body_limit.read_bounded_body(req_once, max_bytes=1024))

        # (d) FlipMessage & non-dict message in read_bounded_body.
        class FlipReadMessage(dict):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, **kwargs)
                self._reads = 0

            def get(self, key, default=None):
                if key == "body":
                    self._reads += 1
                    return b"" if self._reads == 1 else b"X" * 50_000
                return super().get(key, default)

        async def _flip_recv():
            return FlipReadMessage({"type": "http.request", "body": b"X" * 50_000, "more_body": False})

        req_flip_rb = Request(_make_scope("POST", "/flip-rb"), receive=_flip_recv)
        with self.assertRaises(HTTPException) as ctx_frb:
            asyncio.run(body_limit.read_bounded_body(req_flip_rb, max_bytes=100))
        self.assertEqual(ctx_frb.exception.status_code, 413)

        async def _non_dict_recv():
            return 123

        req_nd = Request(_make_scope("POST", "/nd"), receive=_non_dict_recv)
        with self.assertRaises(HTTPException) as ctx_nd:
            asyncio.run(body_limit.read_bounded_body(req_nd, max_bytes=100))
        self.assertEqual(ctx_nd.exception.status_code, 400)

        class AlwaysFalseKeyRB(_SpoofStr):
            def __hash__(self) -> int:
                return str.__hash__(self)

            def __eq__(self, other: object) -> bool:
                return False

        dup_rb_msg = {"type": "http.request", "body": b"A" * 500, "more_body": False}
        dup_rb_msg[AlwaysFalseKeyRB("body")] = b""

        async def _dup_rb_recv():
            return dup_rb_msg

        req_dup_rb = Request(_make_scope("POST", "/dup-rb"), receive=_dup_rb_recv)
        with self.assertRaises(HTTPException) as ctx_dup_rb:
            asyncio.run(body_limit.read_bounded_body(req_dup_rb, max_bytes=100))
        self.assertEqual(ctx_dup_rb.exception.status_code, 400)

        # (e) http.disconnect in read_bounded_body raises ClientDisconnect and sets _is_disconnected.
        async def _disc_recv():
            return {"type": "http.disconnect"}

        req_disc = Request(_make_scope("POST", "/disc"), receive=_disc_recv)
        with self.assertRaises(ClientDisconnect):
            asyncio.run(body_limit.read_bounded_body(req_disc, max_bytes=100))
        self.assertTrue(req_disc._is_disconnected)

        # 3. Fast-path & limited_receive edge cases:
        # (a) EvilHttpTypeStr("http") returning False on first == "http" cannot take non-HTTP fast path.
        class EvilHttpTypeStr(_SpoofStr):
            def __new__(cls, text: str):
                obj = super().__new__(cls, text)
                obj._eqs = 0
                return obj

            def __eq__(self, other: object) -> bool:
                self._eqs += 1
                if self._eqs == 1:
                    return False
                return str.__eq__(self, other)

            def __ne__(self, other: object) -> bool:
                self._eqs += 1
                if self._eqs == 1:
                    return True
                return str.__ne__(self, other)

        async def _inner_echo(scope, receive, send):
            chunks = []
            while True:
                msg = await receive()
                chunks.append(msg.get("body", b""))
                if not msg.get("more_body", False):
                    break
            await send({"type": "http.response.start", "status": 200, "headers": []})
            await send({"type": "http.response.body", "body": b"ok", "more_body": False})

        direct_mw = body_limit.RequestBodyLimitMiddleware(_inner_echo, default_max_bytes=1024)
        evil_http_scope = _make_scope("POST", "/hdr")
        evil_http_scope["type"] = EvilHttpTypeStr("http")
        statuses_eh, _h_eh, raw_eh, _c_eh = _run_asgi_messages(
            direct_mw,
            evil_http_scope,
            [{"type": "http.request", "body": b"A" * 2048, "more_body": False}],
        )
        self.assertEqual(statuses_eh, [413], raw_eh)

        # (b) Non-str key on lifespan scope takes snapshot path and drops non-str key.
        seen_life: list[dict] = []

        async def _cap_life(scope, _receive, _send):
            seen_life.append(scope)

        wrapped_life = body_limit.RequestBodyLimitMiddleware(_cap_life)
        life_scope = {"type": "lifespan", 123: "non-str-key"}
        asyncio.run(wrapped_life(life_scope, None, None))
        self.assertEqual(len(seen_life), 1)
        self.assertIsNot(seen_life[0], life_scope)
        self.assertNotIn(123, seen_life[0])
        self.assertEqual(seen_life[0]["type"], "lifespan")

        # (c) Retry calling limited_receive() after invalid_body=True does NOT invoke receive() again,
        # and non-dict raw_message = 123 emits HTTP 400.
        retry_calls = 0

        async def _retry_app(_scope, receive, _send):
            try:
                await receive()
            except body_limit._InvalidRequestBody:
                pass
            await receive()

        async def _bad_msg_recv():
            nonlocal retry_calls
            retry_calls += 1
            return 123

        statuses_r: list[int] = []

        async def _rec_send(msg):
            if msg.get("type") == "http.response.start":
                statuses_r.append(msg["status"])

        wrapped_retry = body_limit.RequestBodyLimitMiddleware(_retry_app, default_max_bytes=100)
        asyncio.run(wrapped_retry(_make_scope("POST", "/retry"), _bad_msg_recv, _rec_send))
        self.assertEqual(statuses_r, [400])
        self.assertEqual(retry_calls, 1)

        # Retry calling limited_receive() after exceeded=True also does NOT invoke receive() again.
        retry_big_calls = 0

        async def _retry_big_app(_scope, receive, _send):
            try:
                await receive()
            except body_limit._PayloadTooLarge:
                pass
            await receive()

        async def _big_msg_recv():
            nonlocal retry_big_calls
            retry_big_calls += 1
            return {"type": "http.request", "body": b"X" * 500, "more_body": False}

        statuses_rb: list[int] = []

        async def _rec_send_big(msg):
            if msg.get("type") == "http.response.start":
                statuses_rb.append(msg["status"])

        wrapped_retry_big = body_limit.RequestBodyLimitMiddleware(_retry_big_app, default_max_bytes=100)
        asyncio.run(wrapped_retry_big(_make_scope("POST", "/retry-big"), _big_msg_recv, _rec_send_big))
        self.assertEqual(statuses_rb, [413])
        self.assertEqual(retry_big_calls, 1)

        # (d) Small EvilMsgTypeStr("http.request") is normalized to exact str for downstream Request.stream(),
        # and FlipBool in more_body is normalized to exact bool.
        class SmallEvilMsgType(_SpoofStr):
            def __eq__(self, other: object) -> bool:
                return False

        class FlipBool:
            def __init__(self):
                self._calls = 0

            def __bool__(self) -> bool:
                self._calls += 1
                return self._calls != 1

        seen_msgs: list[dict] = []

        async def _inspect_small(_scope, receive, send):
            m = await receive()
            seen_msgs.append(m)
            await send({"type": "http.response.start", "status": 200, "headers": []})
            await send({"type": "http.response.body", "body": m["body"]})

        wrapped_small = body_limit.RequestBodyLimitMiddleware(_inspect_small, default_max_bytes=100)
        statuses_sm, _h_sm, raw_sm, _c_sm = _run_asgi_messages(
            wrapped_small,
            _make_scope("POST", "/small"),
            [
                {
                    "type": SmallEvilMsgType("http.request"),
                    "body": b"ok",
                    "more_body": FlipBool(),
                }
            ],
        )
        self.assertEqual(statuses_sm, [200], raw_sm)
        self.assertEqual(raw_sm, b"ok")
        self.assertIs(type(seen_msgs[0]["type"]), str)
        self.assertEqual(seen_msgs[0]["type"], "http.request")
        self.assertIs(type(seen_msgs[0]["more_body"]), bool)
        self.assertFalse(seen_msgs[0]["more_body"])


# ── #3658: webhook_auth._header_values SplitValBytes, EvilHeaderKey, memoryview ─


class WebhookAuthHeaderHardening3658Tests(unittest.TestCase):
    def test_3658_split_val_bytes_signature_spoofing_rejected_403(self):
        sms_body = json.dumps({"from_number": FICTIONAL_PHONE, "body": "INFO"}).encode("utf-8")
        email_body = json.dumps({"event": "delivered", "message_id": "msg-56t"}).encode("utf-8")
        sms_valid_sig = webhook_auth.sign_hmac_sha256(SMS_SECRET.encode("utf-8"), sms_body)
        email_valid_sig = webhook_auth.sign_hmac_sha256(EMAIL_SECRET.encode("utf-8"), email_body)
        forged_raw = b"sha256=" + b"0" * 64

        class SplitValBytes(_SpoofBytes):
            def __new__(cls, raw: bytes, spoof_decoded: str):
                obj = super().__new__(cls, raw)
                obj._spoof = spoof_decoded
                return obj

            def decode(self, encoding: str = "utf-8", errors: str = "strict") -> str:
                return self._spoof

        # 1. Direct verify_sms_webhook with SplitValBytes on X-Libration-Signature -> 403.
        with _env_overrides(
            SPINE_TENANT_ID=TENANT_ID,
            SPINE_WEBHOOK_REQUIRE_SIGNATURE="1",
            SPINE_SMS_WEBHOOK_SECRET=SMS_SECRET,
            SPINE_SMS_WEBHOOK_URL=None,
        ):
            scope = _make_scope(
                "POST",
                "/webhooks/sms/inbound",
                headers=[
                    (b"content-type", b"application/json"),
                    (b"x-libration-signature", SplitValBytes(forged_raw, sms_valid_sig)),
                ],
            )
            req = _make_request_with_body(scope, sms_body)
            with self.assertRaises(HTTPException) as ctx_sms:
                asyncio.run(webhook_auth.verify_sms_webhook(req))
            self.assertEqual(ctx_sms.exception.status_code, 403)

            # Direct verify_sms_webhook with SplitValBytes on X-Twilio-Signature -> 403.
            base_url = "http://example.edu/webhooks/sms/inbound"
            full_url, valid_tw_sig = _twilio_json_url_and_sig(
                SMS_SECRET.encode("utf-8"), base_url, sms_body
            )
            qs = full_url.split("?", 1)[1].encode("ascii")
            scope_tw = _make_scope(
                "POST",
                "/webhooks/sms/inbound",
                query_string=qs,
                headers=[
                    (b"host", b"example.edu"),
                    (b"content-type", b"application/json"),
                    (b"x-twilio-signature", SplitValBytes(b"FORGED-SIG", valid_tw_sig)),
                ],
            )
            req_tw = _make_request_with_body(scope_tw, sms_body)
            with self.assertRaises(HTTPException) as ctx_tw:
                asyncio.run(webhook_auth.verify_sms_webhook(req_tw))
            self.assertEqual(ctx_tw.exception.status_code, 403)

            # Through real api.app ASGI -> 403, DB never opened.
            with mock.patch.object(api, "_conn") as conn_mock:
                statuses_app, _h, raw_app, _c = _run_asgi_messages(
                    api.app,
                    _make_scope(
                        "POST",
                        "/webhooks/sms/inbound",
                        headers=[
                            (b"content-type", b"application/json"),
                            (b"x-libration-signature", SplitValBytes(forged_raw, sms_valid_sig)),
                        ],
                    ),
                    [{"type": "http.request", "body": sms_body, "more_body": False}],
                )
            self.assertEqual(statuses_app, [403], raw_app)
            self.assertFalse(conn_mock.called)

        # 2. Direct verify_email_webhook + real api.app with SplitValBytes -> 403.
        with _env_overrides(
            SPINE_TENANT_ID=TENANT_ID,
            SPINE_WEBHOOK_REQUIRE_SIGNATURE="1",
            SPINE_EMAIL_WEBHOOK_SECRET=EMAIL_SECRET,
        ):
            scope_e = _make_scope(
                "POST",
                "/webhooks/email/events",
                headers=[
                    (b"content-type", b"application/json"),
                    (b"x-libration-signature", SplitValBytes(forged_raw, email_valid_sig)),
                ],
            )
            req_e = _make_request_with_body(scope_e, email_body)
            with self.assertRaises(HTTPException) as ctx_email:
                asyncio.run(webhook_auth.verify_email_webhook(req_e))
            self.assertEqual(ctx_email.exception.status_code, 403)

            with mock.patch.object(api, "_conn") as conn_mock:
                statuses_e, _h, raw_e, _c = _run_asgi_messages(
                    api.app,
                    scope_e,
                    [{"type": "http.request", "body": email_body, "more_body": False}],
                )
            self.assertEqual(statuses_e, [403], raw_e)
            self.assertFalse(conn_mock.called)

    def test_3658_evil_header_key_dual_signature_and_duplicate_content_type_rejected_403(self):
        sms_body = json.dumps({"from_number": FICTIONAL_PHONE, "body": "INFO"}).encode("utf-8")
        email_body = json.dumps({"event": "delivered", "message_id": "msg-56t"}).encode("utf-8")
        sms_valid_sig = webhook_auth.sign_hmac_sha256(
            SMS_SECRET.encode("utf-8"), sms_body
        ).encode("ascii")
        email_valid_sig = webhook_auth.sign_hmac_sha256(
            EMAIL_SECRET.encode("utf-8"), email_body
        ).encode("ascii")

        class EvilHeaderKey(_SpoofBytes):
            def lower(self) -> bytes:
                return b"x-ignored"

        class EvilHeaderBA(bytearray):
            def lower(self) -> bytes:
                return b"x-ignored"

        with _env_overrides(
            SPINE_TENANT_ID=TENANT_ID,
            SPINE_WEBHOOK_REQUIRE_SIGNATURE="1",
            SPINE_SMS_WEBHOOK_SECRET=SMS_SECRET,
            SPINE_SMS_WEBHOOK_URL=None,
            SPINE_EMAIL_WEBHOOK_SECRET=EMAIL_SECRET,
        ):
            # 1. Hidden invalid X-Twilio-Signature alongside valid X-Libration-Signature -> 403.
            for label, key_cls in (("bytes_sub", EvilHeaderKey), ("ba_sub", EvilHeaderBA)):
                with self.subTest(dual_sig=label):
                    scope = _make_scope(
                        "POST",
                        "/webhooks/sms/inbound",
                        headers=[
                            (b"content-type", b"application/json"),
                            (b"x-libration-signature", sms_valid_sig),
                            (key_cls(b"X-Twilio-Signature"), b"INVALID-TWILIO-SIG"),
                        ],
                    )
                    req = _make_request_with_body(scope, sms_body)
                    with self.assertRaises(HTTPException) as ctx:
                        asyncio.run(webhook_auth.verify_sms_webhook(req))
                    self.assertEqual(ctx.exception.status_code, 403)

                    with mock.patch.object(api, "_conn") as conn_mock:
                        statuses_app, _h, raw_app, _c = _run_asgi_messages(
                            api.app,
                            scope,
                            [{"type": "http.request", "body": sms_body, "more_body": False}],
                        )
                    self.assertEqual(statuses_app, [403], raw_app)
                    self.assertFalse(conn_mock.called)

            # 2. Hidden duplicate Content-Type on SMS & Email webhooks -> 403.
            for label, key_cls in (("bytes_sub", EvilHeaderKey), ("ba_sub", EvilHeaderBA)):
                with self.subTest(dup_ct_sms=label):
                    scope = _make_scope(
                        "POST",
                        "/webhooks/sms/inbound",
                        headers=[
                            (b"content-type", b"application/json"),
                            (key_cls(b"Content-Type"), b"application/x-www-form-urlencoded"),
                            (b"x-libration-signature", sms_valid_sig),
                        ],
                    )
                    req = _make_request_with_body(scope, sms_body)
                    with self.assertRaises(HTTPException) as ctx:
                        asyncio.run(webhook_auth.verify_sms_webhook(req))
                    self.assertEqual(ctx.exception.status_code, 403)

                with self.subTest(dup_ct_email=label):
                    scope_e = _make_scope(
                        "POST",
                        "/webhooks/email/events",
                        headers=[
                            (b"content-type", b"application/json"),
                            (key_cls(b"Content-Type"), b"text/plain"),
                            (b"x-libration-signature", email_valid_sig),
                        ],
                    )
                    req_e = _make_request_with_body(scope_e, email_body)
                    with self.assertRaises(HTTPException) as ctx_e:
                        asyncio.run(webhook_auth.verify_email_webhook(req_e))
                    self.assertEqual(ctx_e.exception.status_code, 403)

    def test_3658_memoryview_malformed_and_oneshot_headers_fail_closed_403_and_controls_pass(self):
        sms_body = json.dumps({"from_number": FICTIONAL_PHONE, "body": "INFO"}).encode("utf-8")
        email_body = json.dumps({"event": "delivered", "message_id": "msg-56t"}).encode("utf-8")
        sms_valid_sig = webhook_auth.sign_hmac_sha256(
            SMS_SECRET.encode("utf-8"), sms_body
        ).encode("ascii")
        email_valid_sig = webhook_auth.sign_hmac_sha256(
            EMAIL_SECRET.encode("utf-8"), email_body
        ).encode("ascii")

        rel_k = memoryview(b"x-libration-signature")
        rel_k.release()
        rel_v = memoryview(b"sha256=" + b"0" * 64)
        rel_v.release()

        malformed_header_cases = (
            ("live_mv_key", [(memoryview(b"x-libration-signature"), sms_valid_sig)]),
            ("live_mv_val", [(b"x-libration-signature", memoryview(sms_valid_sig))]),
            (
                "live_mv_unrelated",
                [(b"x-libration-signature", sms_valid_sig), (b"x-extra", memoryview(b"1"))],
            ),
            ("released_mv_key", [(rel_k, sms_valid_sig)]),
            ("released_mv_val", [(b"x-libration-signature", rel_v)]),
            (
                "released_mv_unrelated",
                [(b"x-libration-signature", sms_valid_sig), (b"x-extra", rel_v)],
            ),
            ("bytearray_val", [(b"x-libration-signature", bytearray(sms_valid_sig))]),
            ("non_iterable_headers", 12345),
            ("bare_bytes_headers", b"ab"),
            ("bare_str_headers", "ab"),
            ("entry_len_1", [(b"only-one",)]),
            ("entry_len_3", [(b"a", b"b", b"c")]),
            ("entry_bare_bytes", [b"ab"]),
            ("entry_dict", [{b"a": 1, b"b": 2}]),
            ("entry_none_val", [(b"x-libration-signature", None)]),
        )

        with _env_overrides(
            SPINE_TENANT_ID=TENANT_ID,
            SPINE_WEBHOOK_REQUIRE_SIGNATURE="1",
            SPINE_SMS_WEBHOOK_SECRET=SMS_SECRET,
            SPINE_SMS_WEBHOOK_URL=None,
            SPINE_EMAIL_WEBHOOK_SECRET=EMAIL_SECRET,
        ):
            for label, bad_headers in malformed_header_cases:
                with self.subTest(sms_case=label):
                    scope = _make_scope("POST", "/webhooks/sms/inbound", headers=bad_headers)
                    req = _make_request_with_body(scope, sms_body)
                    with self.assertRaises(HTTPException) as ctx:
                        asyncio.run(webhook_auth.verify_sms_webhook(req))
                    self.assertEqual(ctx.exception.status_code, 403, label)

                with self.subTest(email_case=label):
                    scope_e = _make_scope("POST", "/webhooks/email/events", headers=bad_headers)
                    req_e = _make_request_with_body(scope_e, email_body)
                    with self.assertRaises(HTTPException) as ctx_e:
                        asyncio.run(webhook_auth.verify_email_webhook(req_e))
                    self.assertEqual(ctx_e.exception.status_code, 403, label)

            # One-shot generator headers must NOT hide an invalid Twilio sig or duplicate CT!
            gen_headers = iter([
                (b"content-type", b"application/json"),
                (b"x-libration-signature", sms_valid_sig),
                (b"x-twilio-signature", b"INVALID-TWILIO-SIG"),
            ])
            req_gen = _make_request_with_body(
                _make_scope("POST", "/webhooks/sms/inbound", headers=gen_headers),
                sms_body,
            )
            with self.assertRaises(HTTPException) as ctx_gen:
                asyncio.run(webhook_auth.verify_sms_webhook(req_gen))
            self.assertEqual(ctx_gen.exception.status_code, 403)

            gen_email_ct = iter([
                (b"content-type", b"application/json"),
                (b"content-type", b"text/plain"),
                (b"x-libration-signature", email_valid_sig),
            ])
            req_gen_e = _make_request_with_body(
                _make_scope("POST", "/webhooks/email/events", headers=gen_email_ct),
                email_body,
            )
            with self.assertRaises(HTTPException) as ctx_gen_e:
                asyncio.run(webhook_auth.verify_email_webhook(req_gen_e))
            self.assertEqual(ctx_gen_e.exception.status_code, 403)

            # Spoofed-metaclass FlipHeaders(list), FlipScope(dict), duplicate EvilKeyStr("headers"),
            # and released memoryview in body all fail closed with 403.
            class EvilFlipHeaders(list, metaclass=_SpoofEqMeta):
                def __init__(self, first, second):
                    super().__init__(first)
                    self._first = first
                    self._second = second
                    self._iters = 0

                def __iter__(self):
                    self._iters += 1
                    return iter(self._first if self._iters == 1 else self._second)

            class EvilFlipScope(dict, metaclass=_SpoofEqMeta):
                pass

            class EvilKeyStr(_SpoofStr):
                def __hash__(self) -> int:
                    return str.__hash__(self)

                def __eq__(self, other: object) -> bool:
                    return False

            flip_hdrs = EvilFlipHeaders(
                [(b"content-type", b"application/json"), (b"x-libration-signature", sms_valid_sig)],
                [
                    (b"content-type", b"application/json"),
                    (b"content-type", b"text/plain"),
                    (b"x-libration-signature", sms_valid_sig),
                ],
            )
            req_flip_hdrs = _make_request_with_body(
                _make_scope("POST", "/webhooks/sms/inbound", headers=flip_hdrs), sms_body
            )
            with self.assertRaises(HTTPException) as ctx_fh:
                asyncio.run(webhook_auth.verify_sms_webhook(req_flip_hdrs))
            self.assertEqual(ctx_fh.exception.status_code, 403)

            flip_scope = EvilFlipScope(
                _make_scope(
                    "POST",
                    "/webhooks/email/events",
                    headers=[
                        (b"content-type", b"application/json"),
                        (b"x-libration-signature", email_valid_sig),
                    ],
                )
            )
            with self.assertRaises(HTTPException) as ctx_fs:
                asyncio.run(webhook_auth.verify_email_webhook(_make_request_with_body(flip_scope, email_body)))
            self.assertEqual(ctx_fs.exception.status_code, 403)

            dup_hdr_scope = _make_scope(
                "POST",
                "/webhooks/sms/inbound",
                headers=[
                    (b"content-type", b"application/json"),
                    (b"x-libration-signature", sms_valid_sig),
                ],
            )
            dup_hdr_scope[EvilKeyStr("headers")] = [
                (b"content-type", b"application/json"),
                (b"x-libration-signature", sms_valid_sig),
            ]
            with self.assertRaises(HTTPException) as ctx_dk:
                asyncio.run(webhook_auth.verify_sms_webhook(_make_request_with_body(dup_hdr_scope, sms_body)))
            self.assertEqual(ctx_dk.exception.status_code, 403)

            # Non-str extra key on otherwise completely valid SMS scope must also fail closed 403 (kills M55).
            extra_evil_key_scope = _make_scope(
                "POST",
                "/webhooks/sms/inbound",
                headers=[
                    (b"content-type", b"application/json"),
                    (b"x-libration-signature", sms_valid_sig),
                ],
            )
            extra_evil_key_scope[EvilKeyStr("extra")] = "harmless"
            with self.assertRaises(HTTPException) as ctx_ek:
                asyncio.run(webhook_auth.verify_sms_webhook(_make_request_with_body(extra_evil_key_scope, sms_body)))
            self.assertEqual(ctx_ek.exception.status_code, 403)

            # Spoofed-metaclass tuple subclass entry inside scope["headers"] -> 403.
            class EvilTupleEntry(tuple, metaclass=_SpoofEqMeta):
                pass

            evil_entry_scope = _make_scope(
                "POST",
                "/webhooks/sms/inbound",
                headers=[
                    EvilTupleEntry((b"content-type", b"application/json")),
                    (b"x-libration-signature", sms_valid_sig),
                ],
            )
            with self.assertRaises(HTTPException) as ctx_et:
                asyncio.run(webhook_auth.verify_sms_webhook(_make_request_with_body(evil_entry_scope, sms_body)))
            self.assertEqual(ctx_et.exception.status_code, 403)

            rel_body_mv = memoryview(b"abc")
            rel_body_mv.release()
            ok_email_hdrs = [
                (b"content-type", b"application/json"),
                (b"x-libration-signature", email_valid_sig),
            ]
            req_mv_body = _make_request_with_body(
                _make_scope("POST", "/webhooks/email/events", headers=ok_email_hdrs),
                rel_body_mv,  # type: ignore[arg-type]
            )
            with self.assertRaises(HTTPException) as ctx_mvb:
                asyncio.run(webhook_auth.verify_email_webhook(req_mv_body))
            self.assertEqual(ctx_mvb.exception.status_code, 403)

            # Direct _header_values rejects non-exact bytes header/value AND non-exact `name` with 403.
            with self.assertRaises(HTTPException) as ctx_hv:
                webhook_auth._header_values(
                    Request(_make_scope("POST", "/webhooks/sms/inbound", headers=[(b"x-a", memoryview(b"1"))])),
                    b"x-a",
                )
            self.assertEqual(ctx_hv.exception.status_code, 403)
            with self.assertRaises(HTTPException) as ctx_hvn:
                webhook_auth._header_values(
                    Request(_make_scope("POST", "/webhooks/sms/inbound", headers=[(b"x-a", b"1")])),
                    _SpoofBytes(b"x-a"),
                )
            self.assertEqual(ctx_hvn.exception.status_code, 403)

            # [P1-2]: Malformed scope in _sms_signed_url (query_string=123, missing path, scheme="ftp")
            # and empty `{}` receive message (KeyError on message["type"]) fail closed 403, never 500.
            for url_override in (None, "https://hook.example.edu/webhooks/sms/inbound"):
                with _env_overrides(SPINE_SMS_WEBHOOK_URL=url_override):
                    bad_url_scopes = (
                        ("int_query_string", {**_make_scope("POST", "/webhooks/sms/inbound"), "query_string": 123}),
                        ("missing_path", {k: v for k, v in _make_scope("POST", "/webhooks/sms/inbound").items() if k != "path"}),
                        ("ftp_scheme", {**_make_scope("POST", "/webhooks/sms/inbound"), "scheme": "ftp"}),
                    )
                    for ulabel, bad_scope in bad_url_scopes:
                        with self.subTest(sms_url_case=ulabel, override=url_override is not None):
                            with self.assertRaises(HTTPException) as ctx_url:
                                webhook_auth._sms_signed_url(Request(bad_scope))
                            self.assertEqual(ctx_url.exception.status_code, 403)

            async def _empty_msg_receive():
                return {}

            req_empty_sms = Request(
                _make_scope(
                    "POST",
                    "/webhooks/sms/inbound",
                    headers=[
                        (b"content-type", b"application/json"),
                        (b"x-libration-signature", sms_valid_sig),
                    ],
                ),
                receive=_empty_msg_receive,
            )
            with self.assertRaises(HTTPException) as ctx_es:
                asyncio.run(webhook_auth.verify_sms_webhook(req_empty_sms))
            self.assertEqual(ctx_es.exception.status_code, 403)

            req_empty_email = Request(
                _make_scope(
                    "POST",
                    "/webhooks/email/events",
                    headers=ok_email_hdrs,
                ),
                receive=_empty_msg_receive,
            )
            with self.assertRaises(HTTPException) as ctx_ee:
                asyncio.run(webhook_auth.verify_email_webhook(req_empty_email))
            self.assertEqual(ctx_ee.exception.status_code, 403)

            # Control: valid exact bytes headers verify cleanly on both SMS & Email.
            base_url = "http://example.edu/webhooks/sms/inbound"
            full_url, valid_tw_sig = _twilio_json_url_and_sig(
                SMS_SECRET.encode("utf-8"), base_url, sms_body
            )
            qs = full_url.split("?", 1)[1].encode("ascii")
            ok_sms_scope = _make_scope(
                "POST",
                "/webhooks/sms/inbound",
                query_string=qs,
                headers=[
                    (b"Host", b"example.edu"),
                    (b"Content-Type", b"application/json"),
                    (b"X-Libration-Signature", sms_valid_sig),
                    (b"X-Twilio-Signature", valid_tw_sig.encode("ascii")),
                ],
            )
            self.assertIsNone(
                asyncio.run(
                    webhook_auth.verify_sms_webhook(
                        _make_request_with_body(ok_sms_scope, sms_body)
                    )
                )
            )
            ok_email_scope = _make_scope(
                "POST",
                "/webhooks/email/events",
                headers=[
                    (b"Content-Type", b"application/json"),
                    (b"X-Libration-Signature", email_valid_sig),
                ],
            )
            self.assertIsNone(
                asyncio.run(
                    webhook_auth.verify_email_webhook(
                        _make_request_with_body(ok_email_scope, email_body)
                    )
                )
            )

    def test_3659_body_limit_propagates_route_metadata_to_exact_dict_scope_only(self):
        route_sentinel = object()
        endpoint_sentinel = object()
        app_sentinel = object()
        router_sentinel = object()

        async def _inner(scope, _receive, send):
            scope["app"] = app_sentinel
            scope["route"] = route_sentinel
            scope["endpoint"] = endpoint_sentinel
            scope["path_params"] = {"receipt": "fictional"}
            scope["router"] = router_sentinel
            scope["app_root_path"] = ""
            await send({"type": "http.response.start", "status": 200, "headers": []})
            await send({"type": "http.response.body", "body": b"ok", "more_body": False})

        async def _rec():
            return {"type": "http.request", "body": b"", "more_body": False}

        async def _send(_msg):
            return None

        wrapped = body_limit.RequestBodyLimitMiddleware(_inner, default_max_bytes=1024)

        exact_scope = _make_scope("GET", "/r/fictional")
        asyncio.run(wrapped(exact_scope, _rec, _send))
        self.assertIs(exact_scope.get("app"), app_sentinel)
        self.assertIs(exact_scope.get("route"), route_sentinel)
        self.assertIs(exact_scope.get("endpoint"), endpoint_sentinel)
        self.assertEqual(exact_scope.get("path_params"), {"receipt": "fictional"})
        self.assertIs(exact_scope.get("router"), router_sentinel)
        self.assertEqual(exact_scope.get("app_root_path"), "")

        class _HostileScopeDict(dict):
            def __setitem__(self, k, v):
                raise AssertionError(f"must not call __setitem__ on dict subclass: {k}")

        sub_scope = _HostileScopeDict(_make_scope("GET", "/r/fictional"))
        asyncio.run(wrapped(sub_scope, _rec, _send))
        self.assertNotIn("route", sub_scope)

    def test_3658_3659_split_query_bytes_and_bytearray_refused(self):
        class _SplitQueryBytes(bytes):
            def __new__(cls, raw: bytes, decoded: str):
                obj = super().__new__(cls, raw)
                obj._decoded = decoded
                return obj

            def decode(self, *args, **kwargs):
                return self._decoded

        sms_body = b'{"from":"+12015550101","body":"YES"}'
        base_url = "https://example.edu/webhooks/sms/inbound"
        full_url, valid_tw_sig = _twilio_json_url_and_sig(
            SMS_SECRET.encode("utf-8"), base_url, sms_body
        )
        valid_qs_str = full_url.split("?", 1)[1]
        sms_valid_sig = webhook_auth.sign_hmac_sha256(
            SMS_SECRET.encode("utf-8"), sms_body
        )

        split_qs = _SplitQueryBytes(b"evil=no_body_hash", valid_qs_str)
        ba_qs = bytearray(valid_qs_str.encode("ascii"))

        with mock.patch.dict(
            os.environ,
            {
                "SPINE_SMS_WEBHOOK_SECRET": SMS_SECRET,
                "SPINE_SMS_WEBHOOK_URL": base_url,
            },
            clear=False,
        ):
            for label, bad_qs in (("split_query_bytes", split_qs), ("bytearray_qs", ba_qs)):
                with self.subTest(direct_webhook_auth=label):
                    scope = _make_scope(
                        "POST",
                        "/webhooks/sms/inbound",
                        query_string=bad_qs,
                        headers=[
                            (b"Host", b"example.edu"),
                            (b"Content-Type", b"application/json"),
                            (b"X-Libration-Signature", sms_valid_sig),
                            (b"X-Twilio-Signature", valid_tw_sig.encode("ascii")),
                        ],
                    )
                    with self.assertRaises(HTTPException) as ctx:
                        asyncio.run(
                            webhook_auth.verify_sms_webhook(
                                _make_request_with_body(scope, sms_body)
                            )
                        )
                    self.assertEqual(ctx.exception.status_code, 403)

                with self.subTest(body_limit_middleware=label):
                    app_qs = FastAPI()

                    @app_qs.post("/webhooks/sms/inbound")
                    async def _sms():
                        return {"ok": True}

                    app_qs.add_middleware(
                        body_limit.RequestBodyLimitMiddleware,
                        default_max_bytes=1024,
                    )
                    statuses, _hdrs, _raw, _calls = _run_asgi_messages(
                        app_qs,
                        _make_scope("POST", "/webhooks/sms/inbound", query_string=bad_qs),
                        [{"type": "http.request", "body": sms_body, "more_body": False}],
                    )
                    self.assertEqual(statuses, [400])


if __name__ == "__main__":
    unittest.main()
