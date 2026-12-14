"""Regression and security witnesses for #2861 (`twilio_shape.py`) and #2862 (`wire_transport.py`).

Driven through the public entries (`TwilioShapedSms.open_send`, `OpenSend.send`, `wire_transport.Connection.exchange`,
and `wire_transport._reply`) over real OS `socket.socketpair()` connections. Zero database, zero sleeps, fictional data
only (`+1 201 555 0100` to `+1 201 555 0199`).

Witnesses for #2861 (`packages/spine/notify/twilio_shape.py`):
- `_classify()` must restrict `ONE_RECIPIENT_CODES` (`for_one_recipient=True`) strictly to HTTP 400 so HTTP 401/403/404/
  405/422 responses carrying `{"code": 21211}` cannot defeat `page_delivery.py`'s #946 round-wide outage breaker;
- `_json()` must reject duplicate JSON keys (`object_pairs_hook`) at any nesting level and non-standard JSON constants
  (`NaN`, `Infinity`, `-Infinity` via `parse_constant`), failing closed to `SendAmbiguous(NO_ID)` on 2xx and
  `SendRefused("refused by the provider: HTTP <status>")` with `for_one_recipient=False` on 4xx.

Witnesses for #2862 (`packages/spine/notify/wire_transport.py`):
- `_Reader.tick()` must allow finishing parsing of bytes already taken by `_Reader._drain()` (`self.drained=True`,
  bounded structurally by `HEAD_FIELDS`, `HEAD_LINE`, and `REPLY_LIMIT`), so already-buffered HTTP 201 replies with
  headers, multiple chunks, or chunk trailers are not discarded as `Unknown(DEADLINE)`;
- `_Reader._drain()` must preserve an already-complete `Content-Length` or `chunked` HTTP 201 reply when a subsequent
  non-blocking `recv()` hits peer TCP RST (`ConnectionResetError`) or trailing bytes past `REPLY_LIMIT`, while still
  failing closed with `Unknown(ENDED)` on incomplete/close-delimited replies cut by RST and `Unknown(TOO_LARGE)` on
  genuinely oversized replies.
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

ACCOUNT = "fictional-account-2861"
SECRET = "fictional-secret-placeholder-2861"
SENDER = "+12015550100"
TO = "+12015550142"
BODY_TEXT = "Fictional drill: verify notify wire transport and Twilio classification."
SID_A = "SM" + "a1b2c3d4" * 4
SID_B = "SM" + "f0e1d2c3" * 4
FAST = {"connect_seconds": 0.5, "total_seconds": 5.0}


class _ManualClock:
    def __init__(self, start: float):
        self.now = start

    def __call__(self) -> float:
        return self.now


class _SocketPairSms(TwilioShapedSms):
    """Real `TwilioShapedSms` wired to a pre-created `wire_transport.Connection` over a real OS `socketpair`."""

    def __init__(self, connection: wt.Connection):
        super().__init__(port=9, account=ACCOUNT, secret=SECRET, sender=SENDER, **FAST)
        self._injected_connection = connection

    def _connect(self) -> wt.Connection:
        return self._injected_connection


class _StagedSocket:
    """Thin wrapper over the client end of a real OS `socket.socketpair()`.

    All request bytes travel through the real OS socketpair (`sendall`), and real reply bytes are read from the real OS
    kernel buffer (`recv`), while an optional hook advances the deterministic clock or injects a post-flush peer
    `ConnectionResetError` / trailing overflow chunk without timing races.
    """

    def __init__(self, real_sock: socket.socket, *, on_after_recv=None, post_eof_actions=None):
        self._sock = real_sock
        self._on_after_recv = on_after_recv
        self._post_eof_actions = list(post_eof_actions or ())
        self._recv_count = 0

    def settimeout(self, value):
        self._sock.settimeout(value)

    def sendall(self, data: bytes):
        self._sock.sendall(data)

    def recv(self, n: int) -> bytes:
        self._recv_count += 1
        try:
            data = self._sock.recv(n)
        except BlockingIOError:
            if self._post_eof_actions:
                action = self._post_eof_actions.pop(0)
                if isinstance(action, BaseException):
                    raise action
                return action
            raise
        if self._on_after_recv is not None:
            self._on_after_recv(self._recv_count, data)
        return data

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


class TestTwilioShapeClassification2861(unittest.TestCase):
    """Issue #2861: strict HTTP 400 gating for `ONE_RECIPIENT_CODES` and strict JSON parsing."""

    def _exchange_reply(self, raw_reply: bytes):
        client_sock, peer_sock = socket.socketpair()
        self.addCleanup(client_sock.close)
        self.addCleanup(peer_sock.close)

        def serve():
            try:
                peer_sock.settimeout(2.0)
                peer_sock.recv(65536)
                peer_sock.sendall(raw_reply)
            finally:
                peer_sock.shutdown(socket.SHUT_WR)

        peer = threading.Thread(target=serve, daemon=True)
        peer.start()
        try:
            conn = wt.Connection(client_sock, time.monotonic() + 5.0)
            adapter = _SocketPairSms(conn)
            open_send = adapter.open_send(endpoint=TO, body=BODY_TEXT, client_ref="ref-2861")
            return open_send.send()
        finally:
            peer.join(timeout=2.0)

    def test_non_400_4xx_with_code_21211_is_never_for_one_recipient(self):
        body = b'{"code": 21211, "message": "fictional"}'
        for status, reason in (
            (401, "Unauthorized"),
            (403, "Forbidden"),
            (404, "Not Found"),
            (405, "Method Not Allowed"),
            (422, "Unprocessable Entity"),
        ):
            with self.subTest(status=status):
                with self.assertRaises(SendRefused) as caught:
                    self._exchange_reply(_http_reply(status, reason, body))
                exc = caught.exception
                self.assertEqual(str(exc), f"refused by the provider: HTTP {status}, code 21211")
                self.assertIs(exc.for_one_recipient, False)
                self.assertEqual(vars(exc), {})
                self.assertIsNone(exc.__cause__)
                self.assertIsNone(exc.__context__)

    def test_http_400_with_code_21211_remains_for_one_recipient(self):
        body = b'{"code": 21211, "message": "fictional"}'
        with self.assertRaises(SendRefused) as caught:
            self._exchange_reply(_http_reply(400, "Bad Request", body))
        exc = caught.exception
        self.assertEqual(str(exc), "refused by the provider: HTTP 400, code 21211")
        self.assertIs(exc.for_one_recipient, True)
        self.assertIsNone(exc.__cause__)
        self.assertIsNone(exc.__context__)

    def test_201_with_duplicate_keys_fails_closed_to_ambiguous(self):
        cases = {
            "duplicate top-level sid": (
                f'{{"sid":"{SID_A}","sid":"{SID_B}"}}'.encode("ascii")
            ),
            "duplicate nested object key": (
                f'{{"sid":"{SID_A}","meta":{{"k":1,"k":2}}}}'.encode("ascii")
            ),
        }
        for label, body in cases.items():
            with self.subTest(case=label):
                with self.assertRaises(SendAmbiguous) as caught:
                    self._exchange_reply(_http_reply(201, "Created", body))
                exc = caught.exception
                self.assertEqual(str(exc), twilio_shape.NO_ID)
                self.assertIsNone(exc.__cause__)
                self.assertIsNone(exc.__context__)

    def test_201_with_nan_or_infinity_fails_closed_to_ambiguous(self):
        cases = {
            "NaN": f'{{"sid":"{SID_A}","price":NaN}}'.encode("ascii"),
            "Infinity": f'{{"sid":"{SID_A}","price":Infinity}}'.encode("ascii"),
            "-Infinity": f'{{"sid":"{SID_A}","price":-Infinity}}'.encode("ascii"),
        }
        for label, body in cases.items():
            with self.subTest(case=label):
                with self.assertRaises(SendAmbiguous) as caught:
                    self._exchange_reply(_http_reply(201, "Created", body))
                exc = caught.exception
                self.assertEqual(str(exc), twilio_shape.NO_ID)
                self.assertIsNone(exc.__cause__)
                self.assertIsNone(exc.__context__)

    def test_400_with_duplicate_code_or_nonstandard_constant_fails_closed_not_one_recipient(self):
        cases = {
            "duplicate code 20003 then 21211": b'{"code":20003,"code":21211}',
            "duplicate code plus Infinity": b'{"code":20003,"code":21211,"x":Infinity}',
            "code 21211 plus NaN": b'{"code":21211,"x":NaN}',
            "code 21211 plus -Infinity": b'{"code":21211,"x":-Infinity}',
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

    def test_valid_201_json_with_null_still_returns_sid(self):
        body = f'{{"sid":"{SID_A}","price":null,"status":"queued"}}'.encode("ascii")
        got = self._exchange_reply(_http_reply(201, "Created", body))
        self.assertEqual(got, SID_A)


class TestWireTransportDrain2862(unittest.TestCase):
    """Issue #2862: preserve already-drained complete replies across tick(), peer RST, and trailing overflow."""

    def _run_drained_exchange(
        self,
        pre_deadline_chunks: list[bytes],
        drained_chunk: bytes,
        *,
        close_after_drained: bool = False,
        post_eof_actions=None,
    ):
        client_sock, peer_sock = socket.socketpair()
        self.addCleanup(client_sock.close)
        self.addCleanup(peer_sock.close)

        deadline = time.monotonic() + 30.0
        clock = _ManualClock(deadline - 1.0)
        trigger_count = len(pre_deadline_chunks)

        def after_recv(count: int, _data: bytes):
            if count < trigger_count:
                peer_sock.sendall(pre_deadline_chunks[count])
            elif count == trigger_count:
                if drained_chunk:
                    peer_sock.sendall(drained_chunk)
                if close_after_drained:
                    peer_sock.shutdown(socket.SHUT_WR)
                clock.now = deadline + 1.0

        staged = _StagedSocket(client_sock, on_after_recv=after_recv, post_eof_actions=post_eof_actions)
        peer_sock.sendall(pre_deadline_chunks[0])

        real_reader = wt._Reader
        with mock.patch.object(wt, "_Reader", lambda s, d: real_reader(s, d, clock=clock)):
            conn = wt.Connection(staged, deadline)
            adapter = _SocketPairSms(conn)
            open_send = adapter.open_send(endpoint=TO, body=BODY_TEXT, client_ref="ref-2862")
            return open_send.send()

    def test_drained_complete_201_with_headers_and_content_length_returns_sid(self):
        body = f'{{"sid":"{SID_A}","status":"queued"}}'.encode("ascii")
        full = _http_reply(201, "Created", body, extra_headers=b"X-Request-Id: req-2862\r\n")
        got = self._run_drained_exchange([full[:16]], full[16:])
        self.assertEqual(got, SID_A)

    def test_drained_complete_201_chunked_with_multiple_chunks_and_trailers_returns_sid(self):
        body = f'{{"sid":"{SID_A}","status":"queued"}}'.encode("ascii")
        part1, part2 = body[:10], body[10:]
        head = b"HTTP/1.1 201 Created\r\nContent-Type: application/json\r\nTransfer-Encoding: chunked\r\n\r\n"
        first_chunk_partial = f"{len(part1):x}\r\n".encode("ascii") + part1[:4]
        rest = (
            part1[4:]
            + b"\r\n"
            + f"{len(part2):x}\r\n".encode("ascii")
            + part2
            + b"\r\n0\r\nX-Trailer-One: ok\r\nX-Trailer-Two: yes\r\n\r\n"
        )
        got = self._run_drained_exchange([head, first_chunk_partial], rest)
        self.assertEqual(got, SID_A)

    def test_drained_complete_content_length_201_followed_by_peer_rst_returns_sid(self):
        body = f'{{"sid":"{SID_A}","status":"queued"}}'.encode("ascii")
        full = _http_reply(201, "Created", body)
        body_start = full.index(b"\r\n\r\n") + 4
        got = self._run_drained_exchange(
            [full[:body_start], body[:8]],
            body[8:],
            post_eof_actions=[ConnectionResetError("peer reset after flush")],
        )
        self.assertEqual(got, SID_A)

    def test_drained_complete_chunked_201_followed_by_peer_rst_returns_sid(self):
        body = f'{{"sid":"{SID_A}","status":"queued"}}'.encode("ascii")
        head = b"HTTP/1.1 201 Created\r\nTransfer-Encoding: chunked\r\n\r\n"
        first = f"{len(body):x}\r\n".encode("ascii") + body[:8]
        rest = body[8:] + b"\r\n0\r\nX-Trailer: 1\r\n\r\n"
        got = self._run_drained_exchange(
            [head, first],
            rest,
            post_eof_actions=[ConnectionResetError("peer reset after chunked flush")],
        )
        self.assertEqual(got, SID_A)

    def test_drained_incomplete_content_length_or_close_delimited_with_rst_still_fails_ended(self):
        body = f'{{"sid":"{SID_A}","status":"queued"}}'.encode("ascii")
        full = _http_reply(201, "Created", body)
        body_start = full.index(b"\r\n\r\n") + 4
        with self.assertRaises(SendAmbiguous) as caught:
            self._run_drained_exchange(
                [full[:body_start], body[:8]],
                body[8:-5],
                post_eof_actions=[ConnectionResetError("truncated content-length")],
            )
        self.assertEqual(str(caught.exception), wt.ENDED)

        close_head = b"HTTP/1.1 201 Created\r\nContent-Type: application/json\r\nConnection: close\r\n\r\n"
        with self.assertRaises(SendAmbiguous) as caught:
            self._run_drained_exchange(
                [close_head, body[:8]],
                body[8:],
                post_eof_actions=[ConnectionResetError("reset is never a close")],
            )
        self.assertEqual(str(caught.exception), wt.ENDED)

    def test_drained_complete_content_length_201_with_trailing_bytes_over_reply_limit_returns_sid(self):
        body = f'{{"sid":"{SID_A}","status":"queued"}}'.encode("ascii")
        full = _http_reply(201, "Created", body)
        body_start = full.index(b"\r\n\r\n") + 4
        got = self._run_drained_exchange(
            [full[:body_start], body[:8]],
            body[8:],
            post_eof_actions=[b"Z" * (wt.REPLY_LIMIT + 1024)],
        )
        self.assertEqual(got, SID_A)

    def test_drained_complete_content_length_201_with_same_chunk_trailing_overflow_returns_sid(self):
        body = f'{{"sid":"{SID_A}","status":"queued"}}'.encode("ascii")
        full = _http_reply(201, "Created", body)
        body_start = full.index(b"\r\n\r\n") + 4
        got = self._run_drained_exchange(
            [full[:body_start], body[:8]],
            b"",
            post_eof_actions=[body[8:] + b"Z" * (wt.REPLY_LIMIT + 1024)],
        )
        self.assertEqual(got, SID_A)

    def test_genuinely_oversized_content_length_and_close_delimited_in_drain_still_fail_too_large(self):
        oversized_len = wt.REPLY_LIMIT + 1024
        cl_head = (
            b"HTTP/1.1 201 Created\r\nContent-Type: application/json\r\n"
            + f"Content-Length: {oversized_len}\r\n\r\n".encode("ascii")
        )
        with self.assertRaises(SendAmbiguous) as caught:
            self._run_drained_exchange(
                [cl_head, b'{"sid":"' + SID_A.encode("ascii") + b'","pad":"'],
                b"",
                post_eof_actions=[b"x" * oversized_len],
            )
        self.assertEqual(str(caught.exception), wt.TOO_LARGE)

        close_head = b"HTTP/1.1 201 Created\r\nContent-Type: application/json\r\nConnection: close\r\n\r\n"
        with self.assertRaises(SendAmbiguous) as caught:
            self._run_drained_exchange(
                [close_head, b"x" * 16],
                b"",
                post_eof_actions=[b"y" * (wt.REPLY_LIMIT + 1024)],
            )
        self.assertEqual(str(caught.exception), wt.TOO_LARGE)

    def test_drained_incomplete_head_or_chunk_still_fails_deadline(self):
        with self.assertRaises(SendAmbiguous) as caught:
            self._run_drained_exchange(
                [b"HTTP/1.1 201 Created\r\n"],
                b"Content-Type: application/json\r\n",
            )
        self.assertEqual(str(caught.exception), wt.DEADLINE)

        head = b"HTTP/1.1 201 Created\r\nTransfer-Encoding: chunked\r\n\r\n"
        with self.assertRaises(SendAmbiguous) as caught:
            self._run_drained_exchange(
                [head, b"5\r\nab"],
                b"cde\r\n",
            )
        self.assertEqual(str(caught.exception), wt.DEADLINE)


if __name__ == "__main__":
    unittest.main()
