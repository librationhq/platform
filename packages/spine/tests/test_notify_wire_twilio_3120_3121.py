"""Red-first regression and security witnesses for #3121 (`wire_transport.py`) and #3120 (`twilio_shape.py`).

Pure stdlib (zero database, zero `psycopg`, zero sleeps, zero TCP port binds — runs on both
Python 3.12 and Python 3.14). Driven through `TwilioShapedSms.open_send`, `OpenSend.send`,
and `wire_transport.Connection.exchange` over real OS `socket.socketpair()`. Fictional data only.

Witnesses:
  * #3121 (`packages/spine/notify/wire_transport.py`):
    `_reply()` must NOT call `r.tick()` before the initial `r.find(b"\\r\\n\\r\\n", 0)` while
    `r.drained` is still False. When the monotonic clock crosses `self._deadline` right after
    `sendall()` while a complete HTTP 201 `sid` response (Content-Length, chunked+trailers,
    close-delimited+FIN, or 100 Continue + 201) is already buffered in the OS kernel receive
    buffer, `_reply()` must execute `r._drain()` once (`recv_calls >= 1`) and return the `sid`
    instead of discarding it as `SendAmbiguous(DEADLINE)` with `recv_calls == 0`.
  * #3120 (`packages/spine/notify/twilio_shape.py`):
    `_json()` must enforce:
      1. `parse_float` finite validation (rejecting `1e309`, `-1e309`, nested overflow floats
         on both HTTP 201 -> `SendAmbiguous(NO_ID)` and HTTP 400 with `code: 21211` -> generic
         `HTTP 400` with `for_one_recipient=False`);
      2. Pre-parse string-aware nesting depth ceiling (`<= 64`, rejecting depth 65 and
         20,000-deep payloads identically on Python 3.12 and 3.14 while allowing depth 64 and
         deeply nested brackets inside quoted/escaped strings);
      3. Iterative lone UTF-16 surrogate rejection across all object keys and string values
         while permitting valid astral surrogate pairs.
"""
from __future__ import annotations

import pathlib
import socket
import sys
import threading
import time
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.notify import twilio_shape  # noqa: E402
from packages.spine.notify import wire_transport as wt  # noqa: E402
from packages.spine.notify.provider import SendAmbiguous, SendRefused  # noqa: E402
from packages.spine.notify.twilio_shape import TwilioShapedSms  # noqa: E402

ACCOUNT = "fictional-account-batch50"
SECRET = "fictional-secret-placeholder-batch50"
SENDER = "+12015550100"
TO = "+12015550142"
BODY_TEXT = "Fictional drill: verify Batch 50-51 notify wire and JSON strictness."
SID_A = "SM" + "a1b2c3d4" * 4
FAST = {"connect_seconds": 0.5, "total_seconds": 5.0}


class _ManualClock:
    def __init__(self, start: float) -> None:
        self.now = start

    def __call__(self) -> float:
        return self.now


class _SocketPairSms(TwilioShapedSms):
    def __init__(self, connection: wt.Connection) -> None:
        super().__init__(port=9, account=ACCOUNT, secret=SECRET, sender=SENDER, **FAST)
        self._injected_connection = connection

    def _connect(self) -> wt.Connection:
        return self._injected_connection


class _CountingSocket:
    """Thin wrapper over a real OS socketpair end that counts `recv()` calls and optionally
    advances the monotonic clock immediately after `sendall()` completes."""

    def __init__(self, real_sock: socket.socket, *, on_after_sendall=None) -> None:
        self._sock = real_sock
        self._on_after_sendall = on_after_sendall
        self.recv_calls = 0

    def settimeout(self, value) -> None:
        self._sock.settimeout(value)

    def sendall(self, data: bytes) -> None:
        self._sock.sendall(data)
        if self._on_after_sendall is not None:
            self._on_after_sendall()

    def recv(self, n: int) -> bytes:
        self.recv_calls += 1
        return self._sock.recv(n)

    def close(self) -> None:
        self._sock.close()


def _http_reply(status: int, reason: str, body: bytes, extra_headers: bytes = b"") -> bytes:
    return (
        f"HTTP/1.1 {status} {reason}\r\n".encode("ascii")
        + b"Content-Type: application/json\r\n"
        + extra_headers
        + f"Content-Length: {len(body)}\r\nConnection: close\r\n\r\n".encode("ascii")
        + body
    )


class TestWireTransportInitialDrain3121(unittest.TestCase):
    """Issue #3121: `_reply()` must not call `r.tick()` before the initial `r.find()`."""

    def _exchange_at_deadline(
        self,
        buffered_reply: bytes,
        *,
        close_peer: bool = False,
    ) -> tuple[object, _CountingSocket]:
        client_sock, peer_sock = socket.socketpair()
        self.addCleanup(client_sock.close)
        self.addCleanup(peer_sock.close)

        deadline = 1000.0
        clock = _ManualClock(deadline - 0.5)

        def after_sendall() -> None:
            peer_sock.settimeout(2.0)
            peer_sock.recv(65536)
            if buffered_reply:
                peer_sock.sendall(buffered_reply)
            if close_peer:
                peer_sock.shutdown(socket.SHUT_WR)
            clock.now = deadline + 0.001

        counting = _CountingSocket(client_sock, on_after_sendall=after_sendall)
        real_reader = wt._Reader
        with (
            mock.patch.object(wt, "_remaining", lambda d: d - clock()),
            mock.patch.object(wt, "_Reader", lambda s, d: real_reader(s, d, clock=clock)),
        ):
            conn = wt.Connection(counting, deadline)
            adapter = _SocketPairSms(conn)
            open_send = adapter.open_send(endpoint=TO, body=BODY_TEXT, client_ref="ref-3121")
            result = open_send.send()
        return result, counting

    def test_3121_complete_201_content_length_in_kernel_buffer_at_deadline_returns_sid(self) -> None:
        body = f'{{"sid":"{SID_A}","status":"queued"}}'.encode("ascii")
        full = _http_reply(201, "Created", body, extra_headers=b"X-Request-Id: req-3121\r\n")
        got, sock = self._exchange_at_deadline(full)
        self.assertEqual(got, SID_A)
        self.assertGreaterEqual(sock.recv_calls, 1)

    def test_3121_complete_201_chunked_with_trailers_in_kernel_buffer_at_deadline_returns_sid(self) -> None:
        body = f'{{"sid":"{SID_A}","status":"queued"}}'.encode("ascii")
        p1, p2 = body[:12], body[12:]
        raw = (
            b"HTTP/1.1 201 Created\r\nContent-Type: application/json\r\n"
            b"Transfer-Encoding: chunked\r\n\r\n"
            + f"{len(p1):x}\r\n".encode("ascii") + p1 + b"\r\n"
            + f"{len(p2):x}\r\n".encode("ascii") + p2 + b"\r\n"
            + b"0\r\nX-Trailer-A: 1\r\nX-Trailer-B: 2\r\n\r\n"
        )
        got, sock = self._exchange_at_deadline(raw)
        self.assertEqual(got, SID_A)
        self.assertGreaterEqual(sock.recv_calls, 1)

    def test_3121_complete_201_close_delimited_with_eof_in_kernel_buffer_at_deadline_returns_sid(self) -> None:
        body = f'{{"sid":"{SID_A}","status":"queued"}}'.encode("ascii")
        raw = (
            b"HTTP/1.1 201 Created\r\nContent-Type: application/json\r\n"
            b"Connection: close\r\n\r\n" + body
        )
        got, sock = self._exchange_at_deadline(raw, close_peer=True)
        self.assertEqual(got, SID_A)
        self.assertGreaterEqual(sock.recv_calls, 1)

    def test_3121_interim_100_then_complete_201_in_kernel_buffer_at_deadline_returns_sid(self) -> None:
        body = f'{{"sid":"{SID_A}","status":"queued"}}'.encode("ascii")
        raw = b"HTTP/1.1 100 Continue\r\n\r\n" + _http_reply(201, "Created", body)
        got, sock = self._exchange_at_deadline(raw)
        self.assertEqual(got, SID_A)
        self.assertGreaterEqual(sock.recv_calls, 1)

    def test_3121_empty_kernel_buffer_at_deadline_drains_once_then_raises_deadline(self) -> None:
        client_sock, peer_sock = socket.socketpair()
        self.addCleanup(client_sock.close)
        self.addCleanup(peer_sock.close)

        deadline = 1000.0
        clock = _ManualClock(deadline - 0.5)

        def after_sendall() -> None:
            peer_sock.settimeout(2.0)
            peer_sock.recv(65536)
            clock.now = deadline + 0.001

        counting = _CountingSocket(client_sock, on_after_sendall=after_sendall)
        real_reader = wt._Reader
        with (
            mock.patch.object(wt, "_remaining", lambda d: d - clock()),
            mock.patch.object(wt, "_Reader", lambda s, d: real_reader(s, d, clock=clock)),
        ):
            conn = wt.Connection(counting, deadline)
            adapter = _SocketPairSms(conn)
            open_send = adapter.open_send(endpoint=TO, body=BODY_TEXT, client_ref="ref-3121-empty")
            with self.assertRaises(SendAmbiguous) as caught:
                open_send.send()
        self.assertEqual(str(caught.exception), wt.DEADLINE)
        self.assertEqual(counting.recv_calls, 1)

    def test_3121_partial_body_in_kernel_buffer_at_deadline_fails_closed(self) -> None:
        body = f'{{"sid":"{SID_A}","status":"queued"}}'.encode("ascii")
        full = _http_reply(201, "Created", body)
        partial = full[:-5]
        with self.assertRaises(SendAmbiguous) as caught:
            self._exchange_at_deadline(partial)
        self.assertEqual(str(caught.exception), wt.DEADLINE)


class TestTwilioShapeStrictJson3120(unittest.TestCase):
    """Issue #3120: strict RFC-8259 JSON parsing in `twilio_shape._json()`."""

    def _exchange_reply(self, raw_reply: bytes):
        client_sock, peer_sock = socket.socketpair()
        self.addCleanup(client_sock.close)
        self.addCleanup(peer_sock.close)

        def serve() -> None:
            try:
                peer_sock.recv(65536)
                peer_sock.sendall(raw_reply)
            finally:
                peer_sock.shutdown(socket.SHUT_WR)

        # A thread, because the largest replies need a reader at the other end.
        peer = threading.Thread(target=serve, daemon=True)
        peer.start()
        try:
            conn = wt.Connection(client_sock, time.monotonic() + 60.0)
            adapter = _SocketPairSms(conn)
            open_send = adapter.open_send(endpoint=TO, body=BODY_TEXT, client_ref="ref-3120")
            return open_send.send()
        finally:
            peer.join(timeout=2.0)

    def test_3120_201_with_overflow_float_fails_closed_to_ambiguous(self) -> None:
        cases = {
            "positive 1e309": f'{{"sid":"{SID_A}","price":1e309}}'.encode("ascii"),
            "negative -1e309": f'{{"sid":"{SID_A}","price":-1e309}}'.encode("ascii"),
            "nested 1e1000": f'{{"sid":"{SID_A}","meta":{{"v":1e1000}}}}'.encode("ascii"),
        }
        for label, body in cases.items():
            with self.subTest(case=label):
                with self.assertRaises(SendAmbiguous) as caught:
                    self._exchange_reply(_http_reply(201, "Created", body))
                exc = caught.exception
                self.assertEqual(str(exc), twilio_shape.NO_ID)
                self.assertIsNone(exc.__cause__)
                self.assertIsNone(exc.__context__)

    def test_3120_400_with_overflow_float_fails_closed_not_one_recipient(self) -> None:
        cases = {
            "positive 1e309": b'{"code":21211,"x":1e309}',
            "negative -1e309": b'{"code":21211,"x":-1e309}',
            "nested array overflow": b'{"code":21211,"arr":[1e500]}',
        }
        for label, body in cases.items():
            with self.subTest(case=label):
                with self.assertRaises(SendRefused) as caught:
                    self._exchange_reply(_http_reply(400, "Bad Request", body))
                exc = caught.exception
                self.assertEqual(str(exc), "refused by the provider: HTTP 400")
                self.assertIs(exc.for_one_recipient, False)
                self.assertEqual(vars(exc), {})
                self.assertIsNone(exc.__cause__)
                self.assertIsNone(exc.__context__)

    def test_3120_nesting_depth_over_64_fails_closed_and_depth_64_succeeds(self) -> None:
        at_limit = (
            f'{{"sid":"{SID_A}","d":'.encode("ascii")
            + b"[" * 63 + b"0" + b"]" * 63 + b"}"
        )
        self.assertEqual(self._exchange_reply(_http_reply(201, "Created", at_limit)), SID_A)

        for depth_inner in (64, 1000, 20000):
            with self.subTest(depth=depth_inner + 1):
                body_201 = (
                    f'{{"sid":"{SID_A}","d":'.encode("ascii")
                    + b"[" * depth_inner + b"0" + b"]" * depth_inner + b"}"
                )
                with self.assertRaises(SendAmbiguous) as caught_201:
                    self._exchange_reply(_http_reply(201, "Created", body_201))
                self.assertEqual(str(caught_201.exception), twilio_shape.NO_ID)

                body_400 = (
                    b'{"code":21211,"d":'
                    + b"[" * depth_inner + b"0" + b"]" * depth_inner + b"}"
                )
                with self.assertRaises(SendRefused) as caught_400:
                    self._exchange_reply(_http_reply(400, "Bad Request", body_400))
                self.assertEqual(str(caught_400.exception), "refused by the provider: HTTP 400")
                self.assertIs(caught_400.exception.for_one_recipient, False)

    def test_3120_brackets_inside_strings_and_escapes_do_not_count_toward_depth(self) -> None:
        brackets = "[" * 100 + "{" * 100
        body = (
            f'{{"sid":"{SID_A}","a":"{brackets}","b":"x\\"{brackets}\\\\","c":"tail"}}'
        ).encode("ascii")
        self.assertEqual(self._exchange_reply(_http_reply(201, "Created", body)), SID_A)

    def test_3120_lone_utf16_surrogates_fail_closed_while_astral_pairs_and_finite_floats_succeed(self) -> None:
        bad_201 = {
            "lone high surrogate value": f'{{"sid":"{SID_A}","m":"'.encode("ascii") + b'\\ud800"}',
            "lone low surrogate value": f'{{"sid":"{SID_A}","m":"'.encode("ascii") + b'\\udfff"}',
            "reversed surrogate pair": f'{{"sid":"{SID_A}","m":"'.encode("ascii") + b'\\ude00\\ud83d"}',
            "lone surrogate key": f'{{"sid":"{SID_A}","'.encode("ascii") + b'\\ud800":1}',
            "lone surrogate in nested list": f'{{"sid":"{SID_A}","arr":["'.encode("ascii") + b'\\ud801"]}',
        }
        for label, body in bad_201.items():
            with self.subTest(case=label):
                with self.assertRaises(SendAmbiguous) as caught:
                    self._exchange_reply(_http_reply(201, "Created", body))
                self.assertEqual(str(caught.exception), twilio_shape.NO_ID)

        bad_400 = b'{"code":21211,"m":"\\ud800"}'
        with self.assertRaises(SendRefused) as caught_400:
            self._exchange_reply(_http_reply(400, "Bad Request", bad_400))
        self.assertEqual(str(caught_400.exception), "refused by the provider: HTTP 400")
        self.assertIs(caught_400.exception.for_one_recipient, False)

        valid_astral = f'{{"sid":"{SID_A}","m":"'.encode("ascii") + b'\\ud83d\\ude00","price":1e308,"z":-0.0}'
        self.assertEqual(self._exchange_reply(_http_reply(201, "Created", valid_astral)), SID_A)


if __name__ == "__main__":
    unittest.main()
