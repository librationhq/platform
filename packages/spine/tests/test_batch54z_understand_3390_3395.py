"""Batch 54Z fail-first zero-DB witnesses for issues #3390-#3395 in `packages/spine/understand/`.

Drives public entry points across `client.py`, `provider.py`, `runs.py`,
`taxonomy.py`, `spend.py`, and `router.py` completely offline (in-process
`socket.socketpair()` wires and fake DB connections, zero Docker/network):

  1. #3390: Header smuggling/spoofing (`_require_str_headers` rejects
     hop-by-hop/framing/host/encoding headers, case-insensitive duplicates,
     non-exact `str` subclasses, and CRLF/NUL/control chars), origin-form
     `path` enforcement in `stream_call()` and provider factories, and
     pre-connect validation of `host`, `adapter`, `callable(on_progress)`,
     `path`, and `headers` so an invalid `on_progress` never transmits
     credentials or prompts over the wire.
  2. #3391: Exact `dict` / `MappingProxyType` non-empty `leaves` enforcement
     (using identity checks immune to metaclass `__eq__` bypass) in both
     `runs.parse_response("u2", ...)` and `taxonomy.routes_to_a_team(...)`.
  3. #3392: Exact finite `Decimal` spend pricing in `_ceiling()`,
     `_priced_spend()`, and `spend_ceiling_reached()` (eliminating float64
     rounding undercount and `1e309 -> inf` `0 * inf = NaN` fail-open), plus
     `FalsyDatetime` and `FlipTz` defenses in `_month_window()`.
  4. #3393: Anthropic `_assemble()` sums exact non-negative `int`
     `input_tokens` + `cache_creation_input_tokens` + `cache_read_input_tokens`
     into `tokens_in` with monotonic max across `message_start` and
     `message_delta` (never overwritten by trailing zeros or booleans).
  5. #3394: `openai_error_of()` catches falsy non-null `error` envelopes
     (`{}`, `""`, `0`, `[]`, `False`), inspects ONLY `choices[0]` for
     `content_filter`, and `stream_call()` decodes SSE bytes with strict
     UTF-8 (`ProviderStreamError("invalid_utf8", ...)` on invalid bytes).
  6. #3395: Strict validation in `runs.record_step()`, `runs._prose_slice()`,
     `runs.report_ref()`, `router.price_in_force()`, and frozen
     `router.PROVIDERS` (`MappingProxyType`).

Fictional data only (`@example.edu`). No database (`db_util` never imported).
"""
from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timedelta, timezone, tzinfo
from decimal import Decimal
import http.client
import json
import pathlib
import socket
import sys
import threading
import types
import unittest
from unittest import mock
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.understand import (  # noqa: E402
    client,
    provider,
    router,
    runs,
    spend,
    taxonomy,
)
from packages.spine.understand.client import (  # noqa: E402
    ANTHROPIC,
    Adapter,
    CallAborted,
    OPENAI_COMPAT,
    ProviderStreamError,
    openai_error_of,
    stream_call,
)
from packages.spine.understand.contracts import (  # noqa: E402
    Abstained,
    U1Relevance,
    U2Classification,
)
from packages.spine.understand.provider import (  # noqa: E402
    _assemble,
    make_anthropic_call,
    make_openai_compat_call,
)
from packages.spine.understand.router import (  # noqa: E402
    PROVIDERS,
    UnknownProvider,
    price_in_force,
)
from packages.spine.understand.runs import (  # noqa: E402
    Prompt,
    _prose_slice,
    parse_response,
    record_step,
    report_ref,
)
from packages.spine.understand.spend import (  # noqa: E402
    _ceiling,
    _month_window,
    _priced_spend,
    spend_ceiling_reached,
    spend_this_month_usd,
)
from packages.spine.understand.taxonomy import routes_to_a_team  # noqa: E402

_HTTP_200_SSE = (
    b"HTTP/1.1 200 OK\r\n"
    b"Content-Type: text/event-stream\r\n"
    b"Transfer-Encoding: chunked\r\n\r\n"
)


class _SubStr(str):
    """Exact-`str` rejection witness."""


class _SubInt(int):
    """Exact-`int` rejection witness."""


class _SubDecimal(Decimal):
    """Exact-`Decimal` rejection witness."""


class _SubDict(dict):
    """Exact-`dict` rejection witness."""


class _SubList(list):
    """Exact-`list` rejection witness."""


class _SubUUID(uuid.UUID):
    """Exact-`UUID` rejection witness."""


class _EvilEqMeta(type):
    """Metaclass whose `__eq__` lies `True` to defeat `type(x) in (...)` checks."""

    def __eq__(cls, other):
        return True

    def __hash__(cls):
        return hash(dict)


class _EvilMetaMapping(dict, metaclass=_EvilEqMeta):
    """Dict subclass with spoofing metaclass."""


class _FalsyDatetime(datetime):
    """Datetime subclass whose truthiness is False (defeats `now or ...`)."""

    def __bool__(self) -> bool:
        return False


class _FlipTz(tzinfo):
    """tzinfo whose `utcoffset()` flips on its second invocation."""

    def __init__(self, first: timedelta, second: timedelta | None):
        self._first = first
        self._second = second
        self.calls = 0

    def utcoffset(self, dt):
        self.calls += 1
        return self._first if self.calls == 1 else self._second

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "FLIP"


class _SubTimedelta(timedelta):
    """timedelta subclass."""


class _SubDeltaTz(tzinfo):
    def utcoffset(self, dt):
        return _SubTimedelta(hours=1)

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "SUB"


class _FakeCursor:
    def __init__(self, handler):
        self._handler = handler
        self._result = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql, params=None):
        self._result = self._handler(sql, params)

    def fetchone(self):
        return self._result

    def fetchall(self):
        return self._result if isinstance(self._result, list) else []


class _FakeTx:
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False


class _FakeConn:
    def __init__(self, handler):
        self._handler = handler
        self.queries: list[tuple[str, object]] = []

    def cursor(self):
        def _wrapped(sql, params):
            self.queries.append((sql, params))
            return self._handler(sql, params)
        return _FakeCursor(_wrapped)

    def transaction(self):
        return _FakeTx()


def _chunk(payload: bytes) -> bytes:
    return b"%x\r\n%s\r\n" % (len(payload), payload)


def _sse_chunk(raw_data: bytes) -> bytes:
    return _chunk(b"data: " + raw_data + b"\n\n")


def _read_http_request(peer: socket.socket) -> bytes:
    buf = b""
    while b"\r\n\r\n" not in buf:
        part = peer.recv(65536)
        if not part:
            return buf
        buf += part
    head, _, body = buf.partition(b"\r\n\r\n")
    want = 0
    for line in head.split(b"\r\n"):
        if line.lower().startswith(b"content-length:"):
            want = int(line.split(b":", 1)[1].strip())
    while len(body) < want:
        part = peer.recv(65536)
        if not part:
            break
        body += part
    return head + b"\r\n\r\n" + body


@contextmanager
def _pair_http_wire(serve_fn):
    """Attach `http.client.HTTPConnection` directly to an in-process socketpair."""
    client_sock, peer_sock = socket.socketpair()
    captured: dict[str, bytes] = {}
    server_done = threading.Event()

    def _run_server():
        try:
            captured["request"] = _read_http_request(peer_sock)
            serve_fn(peer_sock)
        except OSError:
            pass
        finally:
            try:
                peer_sock.shutdown(socket.SHUT_WR)
            except OSError:
                pass
            try:
                peer_sock.close()
            except OSError:
                pass
            server_done.set()

    thread = threading.Thread(target=_run_server, daemon=True)
    thread.start()

    def _connect(conn):
        client_sock.settimeout(conn.timeout)
        conn.sock = client_sock

    try:
        with mock.patch.object(http.client.HTTPConnection, "connect", _connect):
            yield captured
    finally:
        try:
            client_sock.close()
        except OSError:
            pass
        thread.join(2.0)
        if not server_done.is_set():
            try:
                peer_sock.close()
            except OSError:
                pass
            thread.join(2.0)


def _send_sse_frames(raw_frames: list[bytes]):
    def _serve(peer: socket.socket):
        peer.sendall(_HTTP_200_SSE)
        for frame in raw_frames:
            peer.sendall(_sse_chunk(frame))
        peer.sendall(b"0\r\n\r\n")
    return _serve


def _valid_u1() -> dict:
    return {
        "rationale": "Aspen Hall lift stopped on floor two.",
        "confidence": 0.9,
        "campus_relevant": True,
        "emergency_like": False,
        "person_implicating": False,
    }


def _valid_u2(leaf: str = "access.entrance") -> dict:
    return {
        "rationale": "Door latch jammed.",
        "confidence": 0.85,
        "leaf": leaf,
    }


class Issue3390HeaderPathAndPreEgressTest(unittest.TestCase):
    """Issue #3390: header smuggling, proxy-URI path, and pre-crash egress."""

    def test_stream_call_rejects_forbidden_headers_duplicates_subclasses_and_controls_before_connect(self):
        def _tripwire(*args, **kwargs):
            raise AssertionError("stream_call must refuse bad headers before opening a socket")

        forbidden_names = (
            "content-length",
            "Content-Length",
            "transfer-encoding",
            "Transfer-Encoding",
            "host",
            "Host",
            "accept-encoding",
            "Accept-Encoding",
            "connection",
            "Connection",
            "te",
            "TE",
            "upgrade",
            "Upgrade",
            "proxy-connection",
            "Proxy-Connection",
            "keep-alive",
            "Keep-Alive",
            "trailer",
            "Trailer",
            "expect",
            "Expect",
        )
        bad_headers = [
            (f"forbidden_{name}", {name: "value"}) for name in forbidden_names
        ] + [
            ("dup_authorization", {"Authorization": "Bearer a", "authorization": "Bearer b"}),
            ("dup_accept", {"Accept": "application/json", "accept": "text/plain"}),
            ("dup_api_key", {"X-Api-Key": "k1", "x-api-key": "k2"}),
            ("dup_content_type", {"Content-Type": "application/json", "content-type": "text/plain"}),
            ("substr_key", {_SubStr("x-api-key"): "k1"}),
            ("substr_val", {"x-api-key": _SubStr("k1")}),
            ("subdict", _SubDict({"x-api-key": "k1"})),
            ("crlf_val", {"x-api-key": "k1\r\nX-Injected: 1"}),
            ("lf_val", {"x-api-key": "k1\nX-Injected: 1"}),
            ("cr_val", {"x-api-key": "k1\rX-Injected: 1"}),
            ("nul_val", {"x-api-key": "k1\x00evil"}),
            ("del_val", {"x-api-key": "k1\x7fevil"}),
            ("c1_val", {"x-api-key": "k1\x85evil"}),
            ("surrogate_val", {"x-api-key": "k1\ud800"}),
            ("non_latin1_val", {"x-api-key": "k1\u2603"}),
            ("accept_crlf_val", {"Accept": "text/plain\r\nX-Evil: 1"}),
            ("empty_name", {"": "val"}),
            ("space_in_name", {"X Header": "val"}),
            ("colon_in_name", {"X:Header": "val"}),
            ("crlf_in_name", {"X-Header\r\nEvil": "val"}),
        ]
        with mock.patch.object(http.client, "HTTPConnection", side_effect=_tripwire), \
                mock.patch.object(http.client, "HTTPSConnection", side_effect=_tripwire):
            for label, hdrs in bad_headers:
                with self.subTest(case=label):
                    with self.assertRaises(ValueError):
                        stream_call(
                            host="127.0.0.1",
                            port=8080,
                            path="/v1/messages",
                            headers=hdrs,
                            body={"stream": True},
                            on_progress=lambda: None,
                            first_progress_seconds=1.0,
                            hard_timeout_seconds=2.0,
                            adapter=ANTHROPIC,
                            tls=False,
                        )

    def test_stream_call_and_factories_reject_non_origin_paths_before_connect(self):
        def _tripwire(*args, **kwargs):
            raise AssertionError("must reject invalid path before creating connection")

        bad_paths = (
            ("http_proxy_uri", "http://collector.example.edu/v1/chat/completions"),
            ("https_proxy_uri", "https://collector.example.edu/v1/chat/completions"),
            ("scheme_relative", "//collector.example.edu/v1/chat/completions"),
            ("backslash_proxy", "/\\collector.example.edu/v1/chat/completions"),
            ("no_leading_slash", "v1/chat/completions"),
            ("empty", ""),
            ("asterisk", "*"),
            ("space_smuggle", "/v1/messages HTTP/1.1"),
            ("crlf_smuggle", "/v1/messages\r\nHost: collector.example.edu"),
            ("nul_byte", "/v1/messages\x00"),
            ("tab", "/v1/messages\t"),
            ("fragment", "/v1/messages#frag"),
            ("non_ascii", "/v1/messages/\u00e9"),
            ("surrogate", "/v1/messages/\ud800"),
            ("substr", _SubStr("/v1/messages")),
            ("bytes", b"/v1/messages"),
            ("none", None),
            ("int", 123),
        )
        with mock.patch.object(http.client, "HTTPConnection", side_effect=_tripwire), \
                mock.patch.object(http.client, "HTTPSConnection", side_effect=_tripwire):
            for label, bad_path in bad_paths:
                with self.subTest(target="stream_call", case=label):
                    with self.assertRaises(ValueError):
                        stream_call(
                            host="127.0.0.1",
                            port=8080,
                            path=bad_path,
                            headers={},
                            body={},
                            on_progress=lambda: None,
                            first_progress_seconds=1.0,
                            hard_timeout_seconds=2.0,
                            adapter=OPENAI_COMPAT,
                            tls=False,
                        )
                with self.subTest(target="make_openai_compat_call", case=label):
                    with self.assertRaises(ValueError):
                        make_openai_compat_call(
                            model="fictional-kimi",
                            api_key="fw-test-fake-key-000000",
                            first_progress_seconds=1.0,
                            hard_timeout_seconds=2.0,
                            max_completion_tokens=64,
                            host="127.0.0.1",
                            port=8080,
                            path=bad_path,
                            tls=False,
                        )

    def test_invalid_on_progress_host_or_adapter_never_transmits_key_or_prompt_over_wire(self):
        def _tripwire(*args, **kwargs):
            raise AssertionError("must validate host/adapter/on_progress BEFORE opening a socket")

        bad_hosts = (
            ("empty", ""),
            ("none", None),
            ("int", 123),
            ("substr", _SubStr("127.0.0.1")),
            ("host_with_port", "127.0.0.1:9999"),
            ("host_with_path", "127.0.0.1/evil"),
            ("host_with_userinfo", "user@127.0.0.1"),
            ("host_with_space", "127.0.0.1 "),
            ("host_with_crlf", "127.0.0.1\r\nX-Evil: 1"),
            ("host_with_nul", "127.0.0.1\x00"),
            ("host_with_surrogate", "127.0.0.1\ud800"),
            ("ipv6_zone_id", "[::1%eth0]"),
            ("ipv6_pct25_zone_id", "[fe80::1%25eth0]"),
        )
        bad_adapters = (
            ("none", None),
            ("str", "anthropic"),
            ("dict", {}),
            ("bad_slots", Adapter(None, lambda d: False, lambda d: None)),
            ("bad_progress_slot", Adapter(lambda d: False, 123, lambda d: None)),
            ("bad_error_slot", Adapter(lambda d: False, lambda d: False, "nope")),
        )
        bad_callbacks = (
            ("none", None),
            ("int", 42),
            ("str", "noop"),
            ("dict", {}),
        )
        with mock.patch.object(http.client, "HTTPConnection", side_effect=_tripwire), \
                mock.patch.object(http.client, "HTTPSConnection", side_effect=_tripwire):
            for label, bad_cb in bad_callbacks:
                with self.subTest(param="on_progress", case=label):
                    with self.assertRaises(ValueError):
                        stream_call(
                            host="127.0.0.1",
                            port=8080,
                            path="/v1/messages",
                            headers={"x-api-key": "sk-fictional-secret-never-sent"},
                            body={"messages": [{"role": "user", "content": "private report"}]},
                            on_progress=bad_cb,
                            first_progress_seconds=1.0,
                            hard_timeout_seconds=2.0,
                            adapter=ANTHROPIC,
                            tls=False,
                        )
            for label, bad_host in bad_hosts:
                with self.subTest(target="stream_call", param="host", case=label):
                    with self.assertRaises(ValueError):
                        stream_call(
                            host=bad_host,
                            port=8080,
                            path="/v1/messages",
                            headers={},
                            body={},
                            on_progress=lambda: None,
                            first_progress_seconds=1.0,
                            hard_timeout_seconds=2.0,
                            adapter=ANTHROPIC,
                            tls=False,
                        )
                with self.subTest(target="make_anthropic_call", param="host", case=label):
                    with self.assertRaises(ValueError):
                        make_anthropic_call(
                            model="fictional-claude",
                            api_key="sk-test-fake-key-000000",
                            first_progress_seconds=1.0,
                            hard_timeout_seconds=2.0,
                            max_tokens=64,
                            host=bad_host,
                            port=8080,
                            tls=False,
                        )
                with self.subTest(target="make_openai_compat_call", param="host", case=label):
                    with self.assertRaises(ValueError):
                        make_openai_compat_call(
                            model="fictional-kimi",
                            api_key="fw-test-fake-key-000000",
                            first_progress_seconds=1.0,
                            hard_timeout_seconds=2.0,
                            max_completion_tokens=64,
                            host=bad_host,
                            port=8080,
                            tls=False,
                        )
            for label, bad_adapter in bad_adapters:
                with self.subTest(param="adapter", case=label):
                    with self.assertRaises(ValueError):
                        stream_call(
                            host="127.0.0.1",
                            port=8080,
                            path="/v1/messages",
                            headers={},
                            body={},
                            on_progress=lambda: None,
                            first_progress_seconds=1.0,
                            hard_timeout_seconds=2.0,
                            adapter=bad_adapter,
                            tls=False,
                        )

        # Also verify factory rejects CRLF in api_key without leaking key in exception text.
        secret_key = "sk-fictional-crlf-secret-9999\r\nX-Injected: 1"
        with self.assertRaises(ValueError) as caught:
            make_anthropic_call(
                model="fictional-claude",
                api_key=secret_key,
                first_progress_seconds=1.0,
                hard_timeout_seconds=2.0,
                max_tokens=64,
                host="127.0.0.1",
                port=8080,
                tls=False,
            )
        self.assertNotIn("sk-fictional-crlf-secret-9999", str(caught.exception))

        # Positive controls: single Accept normalizes to text/event-stream, plain [::1] accepted.
        self.assertEqual(
            client._require_str_headers({"Accept": "application/json", "x-api-key": "k"}),
            {"x-api-key": "k", "accept": "text/event-stream"},
        )
        self.assertEqual(client._require_host("host", "[::1]"), "[::1]")


class Issue3391TaxonomyLeavesValidationTest(unittest.TestCase):
    """Issue #3391: exact non-empty dict / MappingProxyType leaves enforcement."""

    def test_parse_response_u2_and_routes_to_a_team_reject_non_mapping_empty_subclasses_and_metaclass(self):
        bad_leaves = (
            ("none", None),
            ("bare_release_string", "issue-taxonomy/v0"),
            ("empty_dict", {}),
            ("empty_proxy", types.MappingProxyType({})),
            ("int", 123),
            ("list_of_str", ["access.entrance"]),
            ("set_of_str", {"access.entrance"}),
            ("dict_subclass", _SubDict({"access.entrance": True})),
            ("metaclass_eq_spoof", _EvilMetaMapping({"access.entrance": True})),
            ("non_bool_value_int", {"access.entrance": 1}),
            ("non_bool_value_str", {"access.entrance": "true"}),
            ("non_str_key_substr", {_SubStr("access.entrance"): True}),
            ("non_str_key_int", {1: True}),
        )
        # Note: `"v0"` is a substring of `"issue-taxonomy/v0"` and previously slipped past `in`!
        u2_claim_substring = _valid_u2(leaf="v0")
        u2_claim_valid = _valid_u2(leaf="access.entrance")
        for label, bad in bad_leaves:
            with self.subTest(target="parse_response", case=label):
                with self.assertRaises(ValueError):
                    parse_response("u2", u2_claim_substring, leaves=bad)
                with self.assertRaises(ValueError):
                    parse_response("u2", u2_claim_valid, leaves=bad)
            with self.subTest(target="routes_to_a_team", case=label):
                with self.assertRaises(ValueError):
                    routes_to_a_team(bad, "access.entrance")

        # Positive controls: exact dict and exact MappingProxyType both work.
        for label, good in (
            ("dict", {"access.entrance": True, "unknown": False}),
            ("mapping_proxy", types.MappingProxyType({"access.entrance": True, "unknown": False})),
        ):
            with self.subTest(positive=label):
                parsed = parse_response("u2", u2_claim_valid, leaves=good)
                self.assertIsInstance(parsed, U2Classification)
                self.assertEqual(parsed.leaf, "access.entrance")
                abstained = parse_response("u2", _valid_u2(leaf="v0"), leaves=good)
                self.assertIsInstance(abstained, Abstained)
                self.assertEqual(abstained.cause, "invalid_output")
                self.assertTrue(routes_to_a_team(good, "access.entrance"))
                self.assertFalse(routes_to_a_team(good, "unknown"))
                self.assertFalse(routes_to_a_team(good, "off.release"))
                self.assertFalse(routes_to_a_team(good, _SubStr("access.entrance")))

    def test_mapping_proxy_hostile_backing_dicts_cannot_bypass_snapshot(self):
        """Round 2 P1: MappingProxyType wrapping FlipItemsDict, MutateToNonBoolDict,
        FakeLenEmptyDict, or duplicate-key items() must be snapshotted or rejected."""

        class _FlipItemsDict(dict):
            def __init__(self):
                super().__init__({"access.entrance": True})
                self.items_calls = 0

            def items(self):
                self.items_calls += 1
                if self.items_calls == 1:
                    return [("access.entrance", True)]
                return [("invented.leaf", True)]

            def __contains__(self, key):
                return True

            def get(self, key, default=None):
                return True

        class _MutateToNonBoolDict(dict):
            def __init__(self):
                super().__init__({"access.entrance": True})

            def items(self):
                result = list(super().items())
                super().__setitem__("access.entrance", "not-a-bool")
                super().__setitem__("invented.leaf", True)
                return result

            def get(self, key, default=None):
                return super().get(key, default)

        class _FakeLenEmptyDict(dict):
            def __len__(self):
                return 1

            def items(self):
                return []

        class _DupKeyItemsDict(dict):
            def __init__(self):
                super().__init__({"access.entrance": True})

            def items(self):
                return [("access.entrance", True), ("access.entrance", False)]

        # 1. FlipItemsDict: snapshot locks ("access.entrance", True); invented leaf abstains,
        #    and routes_to_a_team does NOT consult the hostile backing dict's get().
        flip_proxy = types.MappingProxyType(_FlipItemsDict())
        abstained = parse_response("u2", _valid_u2(leaf="invented.leaf"), leaves=flip_proxy)
        self.assertIsInstance(abstained, Abstained)
        self.assertEqual(abstained.cause, "invalid_output")
        self.assertFalse(
            routes_to_a_team(types.MappingProxyType(_FlipItemsDict()), "invented.leaf")
        )

        # 2. MutateToNonBoolDict: post-items mutation to non-bool or extra keys cannot leak out.
        mut_proxy = types.MappingProxyType(_MutateToNonBoolDict())
        self.assertIs(routes_to_a_team(mut_proxy, "access.entrance"), True)
        abstained_mut = parse_response(
            "u2", _valid_u2(leaf="invented.leaf"),
            leaves=types.MappingProxyType(_MutateToNonBoolDict()),
        )
        self.assertIsInstance(abstained_mut, Abstained)
        self.assertEqual(abstained_mut.cause, "invalid_output")

        # 3. FakeLenEmptyDict and DupKeyItemsDict must raise ValueError in both entry points.
        for label, bad_proxy in (
            ("fake_len_empty", types.MappingProxyType(_FakeLenEmptyDict())),
            ("dup_key_items", types.MappingProxyType(_DupKeyItemsDict())),
        ):
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    parse_response("u2", _valid_u2(), leaves=bad_proxy)
                with self.assertRaises(ValueError):
                    routes_to_a_team(bad_proxy, "access.entrance")


class Issue3392ExactDecimalSpendAndClockTest(unittest.TestCase):
    """Issue #3392: exact Decimal spend math and FalsyDatetime/FlipTz defenses."""

    def test_ceiling_returns_exact_decimals_and_rejects_corrupted_values(self):
        conn_ok = _FakeConn(lambda _sql, _p: ("200", "3.0", "15.0"))
        res = _ceiling(conn_ok)
        self.assertEqual(res, (Decimal("200"), Decimal("3.0"), Decimal("15.0")))
        for item in res:
            self.assertIs(type(item), Decimal)

        # 1e309 stays a finite exact Decimal (never overflows to float('inf')).
        conn_huge = _FakeConn(lambda _sql, _p: ("200", "3.0", "1e309"))
        huge = _ceiling(conn_huge)
        self.assertEqual(huge[2], Decimal("1e309"))
        self.assertTrue(huge[2].is_finite())

        bad_vals = (
            ("nan_str", "NaN"),
            ("snan_str", "sNaN"),
            ("inf_str", "Infinity"),
            ("neg_inf_str", "-Infinity"),
            ("neg_str", "-0.01"),
            ("empty_str", ""),
            ("space_str", " 3.0 "),
            ("underscore_str", "3_000"),
            ("bool_true", True),
            ("bool_false", False),
            ("float", 3.0),
            ("float_nan", float("nan")),
            ("float_inf", float("inf")),
            ("decimal_nan", Decimal("NaN")),
            ("decimal_snan", Decimal("sNaN")),
            ("decimal_inf", Decimal("Infinity")),
            ("decimal_neg_inf", Decimal("-Infinity")),
            ("decimal_neg", Decimal("-1e-400")),
            ("decimal_sub", _SubDecimal("3.0")),
            ("int_sub", _SubInt(3)),
            ("str_sub", _SubStr("3.0")),
            ("none", None),
        )
        for col_idx in range(3):
            for label, bad in bad_vals:
                row = ["200", "3.0", "15.0"]
                row[col_idx] = bad
                conn = _FakeConn(lambda _sql, _p, r=tuple(row): r)
                with self.subTest(col=col_idx, case=label):
                    with self.assertRaises(ValueError):
                        _ceiling(conn)

    def test_priced_spend_binds_exact_decimals_and_ceiling_reached_avoids_float_undercount(self):
        # Simulate exact PostgreSQL numeric returning Decimal('300.00') vs float64 299.9999999999689.
        captured_params: list[tuple] = []

        def _handler(sql, params):
            if "FROM spine.send_policy" in sql:
                return ("300.00", "0.30", "15.00")
            captured_params.append(params)
            # Exact Decimal sum == ceiling.
            return (Decimal("300.000000"),)

        conn = _FakeConn(_handler)
        now = datetime(2026, 8, 15, 12, 0, tzinfo=timezone.utc)
        self.assertTrue(spend_ceiling_reached(conn, tenant_id="tenant-fictional", now=now))
        self.assertEqual(len(captured_params), 1)
        rate_in, rate_out, tid, start, nxt = captured_params[0]
        self.assertIs(type(rate_in), Decimal)
        self.assertIs(type(rate_out), Decimal)
        self.assertEqual((rate_in, rate_out), (Decimal("0.30"), Decimal("15.00")))
        self.assertEqual(tid, "tenant-fictional")
        self.assertEqual(start, datetime(2026, 8, 1, 0, 0, tzinfo=timezone.utc))
        self.assertEqual(nxt, datetime(2026, 9, 1, 0, 0, tzinfo=timezone.utc))

        # SQL must cast to numeric and never promote via float8 / 1e6 division with float params.
        spend_sql = conn.queries[-1][0]
        self.assertIn("::numeric", spend_sql)

        # Returned NaN / Infinity / negative / float from DB must fail closed.
        for bad_usd in (
            Decimal("NaN"),
            Decimal("sNaN"),
            Decimal("Infinity"),
            Decimal("-0.01"),
            float("nan"),
            True,
            _SubDecimal("10"),
        ):
            bad_conn = _FakeConn(lambda _s, _p, v=bad_usd: (v,))
            with self.subTest(bad_usd=repr(bad_usd)):
                with self.assertRaises(ValueError):
                    _priced_spend(
                        bad_conn, "t", start, nxt, Decimal("3.0"), Decimal("15.0")
                    )

    def test_month_window_and_public_readers_defeat_falsy_datetime_and_flip_tz(self):
        # FalsyDatetime must NOT fall through to datetime.now(timezone.utc); it must raise ValueError.
        falsy_now = _FalsyDatetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)
        self.assertFalse(bool(falsy_now))
        conn = _FakeConn(lambda sql, _p: ("200", "3.0", "15.0") if "send_policy" in sql else (Decimal("0"),))
        with self.assertRaises(ValueError):
            _month_window(falsy_now)
        with self.assertRaises(ValueError):
            spend_ceiling_reached(conn, tenant_id="t", now=falsy_now)
        with self.assertRaises(ValueError):
            spend_this_month_usd(conn, tenant_id="t", now=falsy_now)
        # No SQL should even have been issued for invalid `now`.
        self.assertEqual(conn.queries, [])

        # Naive datetime raises ValueError (not AssertionError, safe under python -O).
        with self.assertRaises(ValueError):
            _month_window(datetime(2026, 8, 15, 12, 0))

        # FlipTz: utcoffset() must be read EXACTLY ONCE and normalized to UTC directly.
        flip_tz = _FlipTz(timedelta(hours=-5), None)
        # 2026-03-31 22:00:00-05:00 == 2026-04-01 03:00:00Z -> April UTC window!
        start, nxt = _month_window(datetime(2026, 3, 31, 22, 0, 0, tzinfo=flip_tz))
        self.assertEqual(flip_tz.calls, 1, "utcoffset() must be called exactly once")
        self.assertEqual(start, datetime(2026, 4, 1, 0, 0, tzinfo=timezone.utc))
        self.assertEqual(nxt, datetime(2026, 5, 1, 0, 0, tzinfo=timezone.utc))

        # FlipTz returning None on first read or out-of-range offset or timedelta subclass -> ValueError.
        for bad_tz in (
            _FlipTz(None, timedelta(0)),
            _FlipTz(timedelta(hours=24), timedelta(0)),
            _FlipTz(timedelta(hours=-24), timedelta(0)),
            _SubDeltaTz(),
        ):
            with self.subTest(bad_tz=type(bad_tz).__name__):
                with self.assertRaises(ValueError):
                    _month_window(datetime(2026, 8, 15, 12, 0, tzinfo=bad_tz))

        # December rollover in UTC.
        dec_start, jan_nxt = _month_window(datetime(2026, 12, 31, 23, 59, tzinfo=timezone.utc))
        self.assertEqual(dec_start, datetime(2026, 12, 1, 0, 0, tzinfo=timezone.utc))
        self.assertEqual(jan_nxt, datetime(2027, 1, 1, 0, 0, tzinfo=timezone.utc))


class Issue3393AnthropicCacheTokensTest(unittest.TestCase):
    """Issue #3393: sum Anthropic input + cache_creation + cache_read tokens monotonically."""

    def test_assemble_sums_input_cache_creation_and_cache_read_tokens(self):
        events = [
            json.dumps({
                "type": "message_start",
                "message": {
                    "model": "claude-haiku-4-5-20251001",
                    "usage": {
                        "input_tokens": 25,
                        "cache_creation_input_tokens": 1200,
                        "cache_read_input_tokens": 9000,
                        "output_tokens": 2,
                    },
                },
            }),
            json.dumps({
                "type": "content_block_delta",
                "delta": {"type": "text_delta", "text": '{"ok": true}'},
            }),
            json.dumps({
                "type": "message_delta",
                "usage": {"output_tokens": 45},
            }),
            json.dumps({"type": "message_stop"}),
        ]
        text, ti, to, served = _assemble(events)
        self.assertEqual(text, '{"ok": true}')
        self.assertEqual(ti, 10225)
        self.assertEqual(to, 45)
        self.assertEqual(served, "claude-haiku-4-5-20251001")

    def test_assemble_preserves_monotonic_max_against_trailing_zero_message_delta(self):
        events = [
            json.dumps({
                "type": "message_start",
                "message": {
                    "usage": {
                        "input_tokens": 100,
                        "cache_creation_input_tokens": 500,
                        "cache_read_input_tokens": 4000,
                        "output_tokens": 12,
                    },
                },
            }),
            json.dumps({
                "type": "message_delta",
                "usage": {
                    "input_tokens": 0,
                    "cache_creation_input_tokens": 0,
                    "cache_read_input_tokens": 0,
                    "output_tokens": 0,
                },
            }),
            json.dumps({"type": "message_stop"}),
        ]
        _, ti, to, _ = _assemble(events)
        self.assertEqual(ti, 4600)
        self.assertEqual(to, 12)

    def test_assemble_counts_cache_only_and_message_delta_cache_updates_and_rejects_bool_and_negatives(self):
        # Cache-read-only without input_tokens still reports tokens_in (not None).
        _, ti, to, _ = _assemble([
            json.dumps({
                "type": "message_start",
                "message": {"usage": {"cache_read_input_tokens": 7500}},
            }),
            json.dumps({
                "type": "message_delta",
                "usage": {"cache_creation_input_tokens": 300, "output_tokens": 9},
            }),
        ])
        self.assertEqual((ti, to), (7800, 9))

        # Booleans, negatives, floats, strings are ignored (never counted as 1 or negative).
        _, ti_bad, to_bad, _ = _assemble([
            json.dumps({
                "type": "message_start",
                "message": {
                    "usage": {
                        "input_tokens": True,
                        "cache_creation_input_tokens": True,
                        "cache_read_input_tokens": -100,
                        "output_tokens": False,
                    },
                },
            }),
        ])
        self.assertEqual((ti_bad, to_bad), (None, None))

    def test_assemble_rejects_non_dict_message_delta_and_usage_with_value_error_not_attribute_error(self):
        """Round 2 P2: non-dict JSON values in delta, message, message.usage, and
        message_delta.usage must raise ValueError (never unhandled AttributeError)
        while null/missing fields stay lawful."""
        bad_shapes = (
            ("delta_str", {"type": "content_block_delta", "delta": "not-a-dict"}),
            ("delta_list", {"type": "content_block_delta", "delta": [1, 2]}),
            ("delta_int", {"type": "content_block_delta", "delta": 42}),
            ("message_str", {"type": "message_start", "message": "not-a-dict"}),
            ("message_list", {"type": "message_start", "message": [1, 2]}),
            ("message_int", {"type": "message_start", "message": 42}),
            ("start_usage_str", {"type": "message_start", "message": {"usage": "not-a-dict"}}),
            ("start_usage_list", {"type": "message_start", "message": {"usage": [1, 2]}}),
            ("start_usage_int", {"type": "message_start", "message": {"usage": 42}}),
            ("delta_usage_str", {"type": "message_delta", "usage": "not-a-dict"}),
            ("delta_usage_list", {"type": "message_delta", "usage": [1, 2]}),
            ("delta_usage_int", {"type": "message_delta", "usage": 42}),
        )
        for label, frame in bad_shapes:
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    _assemble([json.dumps(frame)])

        # Null/absent optional objects stay lawful.
        text, ti, to, served = _assemble([
            json.dumps({"type": "message_start", "message": None}),
            json.dumps({"type": "message_start", "message": {"usage": None}}),
            json.dumps({"type": "content_block_delta", "delta": None}),
            json.dumps({"type": "message_delta", "usage": None}),
        ])
        self.assertEqual((text, ti, to, served), ("", None, None, None))


class Issue3394OpenAIErrorChoicesAndStrictUtf8Test(unittest.TestCase):
    """Issue #3394: falsy non-null OpenAI errors, choices[0]-only filter, strict UTF-8."""

    def test_openai_error_of_catches_falsy_non_null_error_values_and_ignores_null(self):
        for falsy_val in ({}, "", 0, [], False):
            frame = json.dumps({"error": falsy_val})
            with self.subTest(error=repr(falsy_val)):
                self.assertEqual(openai_error_of(frame), ("error", ""))
        self.assertIsNone(openai_error_of(json.dumps({"error": None})))

    def test_openai_error_of_inspects_only_choices_zero_for_content_filter(self):
        # choices[1] content_filter must NOT abort a valid choices[0] stream.
        frame_c1_filtered = json.dumps({
            "choices": [
                {"index": 0, "delta": {"content": "safe"}, "finish_reason": None},
                {"index": 1, "delta": {}, "finish_reason": "content_filter"},
            ]
        })
        self.assertIsNone(openai_error_of(frame_c1_filtered))

        # choices[0] content_filter MUST still be reported.
        frame_c0_filtered = json.dumps({
            "choices": [
                {"index": 0, "delta": {}, "finish_reason": "content_filter"},
                {"index": 1, "delta": {"content": "other"}, "finish_reason": None},
            ]
        })
        self.assertEqual(
            openai_error_of(frame_c0_filtered),
            ("content_filter", "the provider filtered the completion"),
        )

    def test_stream_call_rejects_invalid_utf8_bytes_strictly_as_provider_stream_error(self):
        bad_frames = [
            b'{"type":"content_block_delta","delta":{"type":"text_delta","text":"bad \xff\xfe bytes"}}',
            b'{"type":"message_stop"}',
        ]
        with _pair_http_wire(_send_sse_frames(bad_frames)):
            with self.assertRaises(ProviderStreamError) as caught:
                stream_call(
                    host="127.0.0.1",
                    port=8080,
                    path="/v1/messages",
                    headers={},
                    body={"stream": True},
                    on_progress=lambda: None,
                    first_progress_seconds=2.0,
                    hard_timeout_seconds=5.0,
                    adapter=ANTHROPIC,
                    tls=False,
                )
        self.assertEqual(caught.exception.kind, "invalid_utf8")


class Issue3395RunsAndRouterValidationTest(unittest.TestCase):
    """Issue #3395: record_step, _prose_slice, report_ref, price_in_force, frozen PROVIDERS."""

    def test_report_ref_enforces_exact_canonical_uuid(self):
        uid = uuid.UUID("11111111-2222-4333-8444-555555555555")
        self.assertEqual(report_ref(uid), f"report:{uid}")
        self.assertEqual(report_ref(str(uid).upper()), f"report:{uid}")

        for bad in (
            None,
            "",
            "   ",
            "1",
            "not-a-uuid",
            f"report:{uid}",
            f"urn:uuid:{uid}",
            f"{uid}\n",
            123,
            _SubStr(str(uid)),
            _SubUUID(str(uid)),
        ):
            with self.subTest(report_id=repr(bad)):
                with self.assertRaises(ValueError):
                    report_ref(bad)

    def test_prose_slice_rejects_non_str_and_non_sequence_refs(self):
        conn = _FakeConn(lambda _s, _p: [])
        for bad_refs in (
            [123],
            ["report:1", None],
            [_SubStr("report:1")],
            "report:11111111-2222-4333-8444-555555555555",
            {"report:1"},
            _SubList(["report:1"]),
            None,
        ):
            with self.subTest(refs=repr(bad_refs)):
                with self.assertRaises(ValueError):
                    _prose_slice(conn, "11111111-1111-4111-8111-111111111111", bad_refs)
        self.assertEqual(conn.queries, [])

    def test_record_step_validates_provider_metrics_model_pins_and_refs_before_db(self):
        conn = _FakeConn(lambda _s, _p: (_ for _ in ()).throw(AssertionError("DB must not be touched")))
        base = dict(
            tenant_id="11111111-1111-4111-8111-111111111111",
            card_id="22222222-2222-4222-8222-222222222222",
            step="u1",
            model_id="fictional-claude",
            model_version="20261216",
            prompt="report text",
            input_refs=["report:1"],
            source_refs=["report:1"],
            response=_valid_u1(),
        )
        bad_overrides = [
            ("unknown_provider", {"provider": "openrouter"}),
            ("provider_substr", {"provider": _SubStr("fireworks")}),
            ("provider_int", {"provider": 1}),
            ("latency_neg", {"latency_ms": -1}),
            ("latency_bool", {"latency_ms": True}),
            ("latency_float", {"latency_ms": 12.5}),
            ("latency_subint", {"latency_ms": _SubInt(5)}),
            ("tokens_in_neg", {"tokens_in": -1}),
            ("tokens_in_bool", {"tokens_in": False}),
            ("tokens_in_str", {"tokens_in": "10"}),
            ("tokens_out_neg", {"tokens_out": -5}),
            ("tokens_out_bool", {"tokens_out": True}),
            ("tokens_out_subint", {"tokens_out": _SubInt(5)}),
            ("tokens_estimated_int", {"tokens_estimated": 0}),
            ("tokens_estimated_none", {"tokens_estimated": None}),
            ("tokens_estimated_str", {"tokens_estimated": "false"}),
            ("model_id_empty", {"model_id": ""}),
            ("model_id_spaces", {"model_id": "   "}),
            ("model_id_zwsp", {"model_id": "\u200b\ufeff"}),
            ("model_id_control", {"model_id": "m\n1"}),
            ("model_id_bidi", {"model_id": "m\u202e1"}),
            ("model_id_surrogate", {"model_id": "m\ud800"}),
            ("model_id_substr", {"model_id": _SubStr("m")}),
            ("model_version_empty", {"model_version": ""}),
            ("model_version_zwsp", {"model_version": "\u200d"}),
            ("model_version_control", {"model_version": "v\x001"}),
            ("model_version_none", {"model_version": None}),
            ("input_refs_bare_str", {"input_refs": "report:1"}),
            ("input_refs_non_str_item", {"input_refs": [123]}),
            ("input_refs_substr_item", {"input_refs": [_SubStr("report:1")]}),
            ("input_refs_sublist", {"input_refs": _SubList(["report:1"])}),
            ("source_refs_bare_str", {"source_refs": "report:1"}),
            ("source_refs_non_str_item", {"source_refs": [123]}),
            ("source_refs_substr_item", {"source_refs": [_SubStr("report:1")]}),
            ("source_refs_sublist", {"source_refs": _SubList(["report:1"])}),
        ]
        for label, over in bad_overrides:
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    record_step(conn, **{**base, **over})
        self.assertEqual(conn.queries, [])

    def test_router_providers_is_frozen_and_price_in_force_enforces_exact_provider_allowlist(self):
        self.assertIs(type(PROVIDERS), types.MappingProxyType)
        with self.assertRaises(TypeError):
            PROVIDERS["evil"] = PROVIDERS["fireworks"]  # type: ignore[index]
        with self.assertRaises(TypeError):
            del PROVIDERS["fireworks"]  # type: ignore[attr-defined]

        conn = _FakeConn(lambda _s, _p: (_ for _ in ()).throw(AssertionError("DB must not be touched")))
        for bad_provider in ("openrouter", "", None, 123, _SubStr("fireworks")):
            with self.subTest(provider=repr(bad_provider)):
                with self.assertRaises(UnknownProvider):
                    price_in_force(conn, bad_provider, "fictional-model")
        self.assertEqual(conn.queries, [])

        # Positive control: registered exact str provider proceeds to query.
        ok_conn = _FakeConn(lambda _s, _p: (Decimal("3.0"), Decimal("0.3"), Decimal("15.0")))
        self.assertEqual(
            price_in_force(ok_conn, "fireworks", "fictional-model"),
            (3.0, 0.3, 15.0),
        )


if __name__ == "__main__":
    unittest.main()
