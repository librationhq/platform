"""Batch 56O fail-first zero-DB unit witnesses for #3633, #3634, #3635, #3636, #3637.

Drives every post-#3581 defect through public entry points (zero database, zero
sleeps, fictional data only, real OS `socket.socketpair()` + `TwilioShapedSms`
for wire transport):
  - #3633 (`notify/wire_transport.py`):
      `socket.socket()` `OSError` (`EMFILE`/`ENFILE`/`ENOBUFS`/`EACCES`) maps to
      `NotSent(NOT_REACHED)` / `SendNotAttempted` (never raw `OSError` or
      `SendAmbiguous`); `_Reader.more()` calls `self._drain()` on `recv()`
      `TimeoutError` (preserving buffered `201+sid` and close-delimited EOF)
      and guards `settimeout()` against `OverflowError`/`ValueError` and
      non-finite deadlines; empty `b""` request rejected with `NotSent(NOT_BUILT)`
      before opening any socket; `Connection._deadline` validated finite +
      `<= _MAX_TIMEOUT_SECONDS` + single-use `_used` latch.
  - #3634 (`notify/reassess.py`):
      Fail-closed connection/cursor health validation (`closed`, `broken`,
      `info is None`, `autocommit`, `INERROR`/`ACTIVE`/`UNKNOWN`, forged
      `int.__new__(TransactionStatus, ...)`, leaf-only `_MockBase`) at entry to
      `reassess_notice()` and `_approved_people()` BEFORE
      `assert_session_tenant()`; `reassess_notice()` validates exact `dict`
      `assessed`, exact `int` `recipient_count >= 0`, and canonical UUID
      `snapshot_id` strictly before `assessed["recipient_count"]` or the
      criteria-change branch.
  - #3635 (`notify/owed.py`):
      `_is_fatal_db_exception(conn, cur, exc)` walks `__cause__` and
      `__context__` with cycle guard for `_FATAL_DB_ERRORS` and checks
      connection/cursor health transitions (`closed`, `broken`, `info is None`,
      `UNKNOWN`/`INERROR`/`ACTIVE`); `_require_conn_alive()` checks
      `hasattr(conn, "info") or hasattr(conn, "autocommit")` with pointer
      identity `TransactionStatus`; `hold()` enforces alive conn, open cursor,
      `cur.connection is conn`, and `INTRANS` before UUID validation or SQL;
      `resolve_holder()` enforces cursor/conn health; `_INSERT` carries
      anti-fork and single-root predicates on `spine.last_inch_holders`.
  - #3636 (`notify/templates.py`):
      No raw slot keys or unscreened slot/template/release/authority names
      echoed in `_slot_map()`, `render()`, `select_and_fill()`, or
      `render_body()`; `render()` enforces exact `str`/`dict` types (no
      `_HostileRepr` or mixed-key `sorted()` crash); `select_and_fill()`
      enforces exact `str` for `"instruction"`, deduplicates `declared`
      preserving order, and snapshots `entities` once (defeating `_FlipList`);
      `render_body()` enforces exact `str` `release` and `template_id` without
      raw reflection.
  - #3637 (`notify/{locking,templates,owed}.py`):
      Leaf-only `_MockBase` tolerance (never short-circuiting parent `cur`,
      `conn`, or `conn.info`); `templates.py` checks connection health BEFORE
      `require_canonical_uuid(tenant_id)`.
"""
from __future__ import annotations

import contextlib
import errno
import pathlib
import socket
import sys
import time
import unittest
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.pq import TransactionStatus  # noqa: E402

from packages.spine.notify import locking as locking_mod  # noqa: E402
from packages.spine.notify import owed as owed_mod  # noqa: E402
from packages.spine.notify import reassess as reassess_mod  # noqa: E402
from packages.spine.notify import templates as templates_mod  # noqa: E402
from packages.spine.notify import wire_transport as wt  # noqa: E402
from packages.spine.notify.provider import SendAmbiguous, SendNotAttempted  # noqa: E402
from packages.spine.notify.twilio_shape import TwilioShapedSms  # noqa: E402
from packages.spine.notify.wire_transport import connect as open_wire  # noqa: E402
from packages.spine.tenancy import assert_session_tenant  # noqa: E402
from packages.spine.tests.test_pii import _asm  # noqa: E402

T_A = "0000abcd-0000-4000-8000-0000a00056a1"
T_B = "0000abcd-0000-4000-8000-0000b00056b2"
CARD_1 = "0000abcd-0000-4000-8000-0000c00056c1"
NOTICE_1 = "0000abcd-0000-4000-8000-0000d00056d1"
TASK_1 = "0000abcd-0000-4000-8000-0000e00056e1"
SNAP_1 = "0000abcd-0000-4000-8000-0000f00056f1"
APPROVAL_1 = "0000abcd-0000-4000-8000-0000a0005610"
NOW = datetime(2026, 8, 16, 12, 0, tzinfo=timezone.utc)

ACCOUNT = "fictional-account-56o"
SECRET = "fictional-secret-placeholder-56o"
SENDER = "+12015550100"
TO = "+12015550142"
BODY_TEXT = "Fictional drill: verify Batch 56O notify hardening."
SID_A = "SM" + "a1b2c3d4" * 4

SECRET_PII = _asm("fictional.person", "@", "notexample", ".edu")
SECRET_PII_2 = _asm("fictional.other", "@", "notexample", ".org")


class _HostileRepr:
    def __repr__(self) -> str:
        raise RuntimeError("repr must never be called")

    def __str__(self) -> str:
        raise RuntimeError("str must never be called")


class _HostileBool:
    def __bool__(self) -> bool:
        raise RuntimeError("bool must never be called")


class _StrSub(str):
    pass


class _IntSub(int):
    pass


class _FloatSub(float):
    pass


class _AlwaysEqStr(str):
    def __eq__(self, other: object) -> bool:
        return True

    def __ne__(self, other: object) -> bool:
        return False


class _HostileDict(dict):
    def get(self, key, default=None):
        raise RuntimeError("hostile dict .get() must never be invoked")

    def __getitem__(self, key):
        raise RuntimeError("hostile dict __getitem__ must never be invoked")


class _FlipList(list):
    def __init__(self, first, second):
        super().__init__([first])
        self._first = first
        self._second = second
        self._reads = 0

    def __getitem__(self, idx):
        self._reads += 1
        return self._first if self._reads == 1 else self._second


class _SpoofStatusMeta(type):
    __hash__ = type.__hash__

    def __eq__(cls, other: object) -> bool:
        return other is TransactionStatus


class _SpoofTxStatus(metaclass=_SpoofStatusMeta):
    def __eq__(self, other: object) -> bool:
        return other in (TransactionStatus.IDLE, TransactionStatus.INTRANS)


class _ManualClock:
    def __init__(self, start: float) -> None:
        self.now = start

    def __call__(self) -> float:
        return self.now


class _SocketPairSms(TwilioShapedSms):
    def __init__(self, connection: wt.Connection) -> None:
        super().__init__(
            port=9,
            account=ACCOUNT,
            secret=SECRET,
            sender=SENDER,
            connect_seconds=0.5,
            total_seconds=5.0,
        )
        self._injected_connection = connection

    def _connect(self) -> wt.Connection:
        return self._injected_connection


class _TimeoutThenBufferedSocket:
    """Real OS socketpair end whose first blocking `recv()` raises `TimeoutError`
    right as the peer finishes buffering its reply (or EOF) in the kernel."""

    def __init__(self, real_sock: socket.socket, *, on_timeout=None) -> None:
        self._sock = real_sock
        self._on_timeout = on_timeout
        self._timed_out_once = False
        self.blocking_recvs = 0
        self.nonblocking_recvs = 0
        self.last_timeout = None

    def settimeout(self, value) -> None:
        self.last_timeout = value
        self._sock.settimeout(value)

    def sendall(self, data: bytes) -> None:
        self._sock.sendall(data)

    def recv(self, n: int) -> bytes:
        if self.last_timeout == 0.0:
            self.nonblocking_recvs += 1
            return self._sock.recv(n)
        self.blocking_recvs += 1
        if not self._timed_out_once:
            self._timed_out_once = True
            if self._on_timeout is not None:
                self._on_timeout()
            raise TimeoutError("timed out right at deadline")
        return self._sock.recv(n)

    def close(self) -> None:
        self._sock.close()


class _ConnCursor:
    def __init__(self, conn: "_StubConn", *, closed: object = False, expose_connection: bool = True):
        self._conn = conn
        if expose_connection:
            self.connection = conn
        self.closed = closed
        self._one = None
        self._many: list = []
        self.rowcount = 1

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, query, params=None):
        q = " ".join(str(query).split())
        if (
            self._conn.autocommit is False
            and self._conn._tx_status is TransactionStatus.IDLE
            and not q.startswith("SET TRANSACTION")
        ):
            self._conn._tx_status = TransactionStatus.INTRANS
        self._conn.log.append((self._conn.in_tx, q, params))
        if q == "SELECT spine.current_tenant()":
            if self._conn.on_tenant_query is not None:
                self._conn.on_tenant_query()
            self._one = (self._conn.session_tenant,)
            self._many = [self._one]
            return
        if q.startswith("SET TRANSACTION"):
            self._one = None
            self._many = []
            return
        for needle, handler in self._conn.responses:
            if needle in q:
                res = handler(q, params) if callable(handler) else handler
                if isinstance(res, list):
                    self._many = list(res)
                    self._one = res[0] if res else None
                else:
                    self._one = res
                    self._many = [res] if res is not None else []
                return
        self._one = None
        self._many = []

    def fetchone(self):
        return self._one

    def fetchall(self):
        return list(self._many)


class _StubConn:
    def __init__(
        self,
        *,
        session_tenant: str | None = T_A,
        autocommit: object = True,
        tx_status: object = TransactionStatus.IDLE,
        info_override: object = ...,
        closed: object = False,
        broken: object = False,
        cursor_closed: object = False,
        responses: list[tuple[str, object]] | None = None,
        on_tenant_query=None,
    ):
        self.session_tenant = session_tenant
        self.autocommit = autocommit
        self._tx_status = tx_status
        self._info_override = info_override
        self.closed = closed
        self.broken = broken
        self._cursor_closed = cursor_closed
        self.responses = list(responses or [])
        self.on_tenant_query = on_tenant_query
        self.log: list[tuple[bool, str, object]] = []
        self.tx_started = 0
        self.tx_committed = 0
        self.tx_rolled_back = 0
        self.in_tx = tx_status is TransactionStatus.INTRANS

    @property
    def info(self):
        if self._info_override is not ...:
            return self._info_override
        return SimpleNamespace(transaction_status=self._tx_status)

    def cursor(self):
        return _ConnCursor(self, closed=self._cursor_closed)

    @contextlib.contextmanager
    def transaction(self):
        self.tx_started += 1
        prev_in_tx = self.in_tx
        prev_status = self._tx_status
        self.in_tx = True
        if self._tx_status is TransactionStatus.IDLE:
            self._tx_status = TransactionStatus.INTRANS
        try:
            yield
        except BaseException:
            self.tx_rolled_back += 1
            if self._tx_status in (TransactionStatus.IDLE, TransactionStatus.INTRANS):
                self._tx_status = TransactionStatus.IDLE if not prev_in_tx else prev_status
            self.in_tx = prev_in_tx
            raise
        else:
            self.tx_committed += 1
            if self._tx_status in (TransactionStatus.IDLE, TransactionStatus.INTRANS):
                self._tx_status = TransactionStatus.IDLE if not prev_in_tx else prev_status
            self.in_tx = prev_in_tx


class TestIssue3633WireTransportHardening(unittest.TestCase):
    """#3633: socket() OSError, recv TimeoutError->drain, empty request, deadline bounds, _used latch."""

    def test_3633_socket_creation_oserror_maps_to_notsent_and_send_not_attempted(self):
        for err_no in (errno.EMFILE, errno.ENFILE, errno.ENOBUFS, errno.EACCES):
            with self.subTest(errno=err_no):
                with mock.patch.object(
                    wt.socket, "socket", side_effect=OSError(err_no, "socket exhausted")
                ):
                    with self.assertRaises(wt.NotSent) as caught:
                        open_wire(8080, connect_seconds=0.5, total_seconds=1.0)
                    self.assertEqual(caught.exception.reason, wt.NOT_REACHED)
                    self.assertIsNone(caught.exception.__cause__)

                    adapter = TwilioShapedSms(
                        port=8080,
                        account=ACCOUNT,
                        secret=SECRET,
                        sender=SENDER,
                        connect_seconds=0.5,
                        total_seconds=1.0,
                    )
                    with self.assertRaises(SendNotAttempted) as sms_open:
                        adapter.open_send(endpoint=TO, body=BODY_TEXT, client_ref="ref-emfile-open")
                    self.assertEqual(str(sms_open.exception), wt.NOT_REACHED)

                    with self.assertRaises(SendNotAttempted) as sms_send:
                        adapter.send(endpoint=TO, body=BODY_TEXT, client_ref="ref-emfile-send")
                    self.assertEqual(str(sms_send.exception), wt.NOT_REACHED)

    def test_3633_reader_recv_timeout_drains_buffered_201_sid_and_close_delimited_eof(self):
        body = f'{{"sid":"{SID_A}","status":"queued"}}'.encode("ascii")

        # 1. Content-Length 201+sid arrives in kernel buffer right as blocking recv raises TimeoutError.
        cl_reply = (
            b"HTTP/1.1 201 Created\r\nContent-Type: application/json\r\n"
            + f"Content-Length: {len(body)}\r\nConnection: close\r\n\r\n".encode("ascii")
            + body
        )
        c1, p1 = socket.socketpair()
        self.addCleanup(c1.close)
        self.addCleanup(p1.close)

        def deliver_cl():
            p1.settimeout(2.0)
            p1.recv(65536)
            p1.sendall(cl_reply)

        wrapped_cl = _TimeoutThenBufferedSocket(c1, on_timeout=deliver_cl)
        conn_cl = wt.Connection(wrapped_cl, time.monotonic() + 5.0)
        got_cl = _SocketPairSms(conn_cl).open_send(endpoint=TO, body=BODY_TEXT, client_ref="ref-cl").send()
        self.assertEqual(got_cl, SID_A)
        self.assertEqual(wrapped_cl.blocking_recvs, 1)
        self.assertGreaterEqual(wrapped_cl.nonblocking_recvs, 1)

        # 2. Close-delimited 201+sid + EOF arrives right at blocking recv TimeoutError.
        cd_reply = (
            b"HTTP/1.1 201 Created\r\nContent-Type: application/json\r\n"
            b"Connection: close\r\n\r\n" + body
        )
        c2, p2 = socket.socketpair()
        self.addCleanup(c2.close)
        self.addCleanup(p2.close)

        def deliver_cd():
            p2.settimeout(2.0)
            p2.recv(65536)
            p2.sendall(cd_reply)
            p2.shutdown(socket.SHUT_WR)

        wrapped_cd = _TimeoutThenBufferedSocket(c2, on_timeout=deliver_cd)
        conn_cd = wt.Connection(wrapped_cd, time.monotonic() + 5.0)
        got_cd = _SocketPairSms(conn_cd).open_send(endpoint=TO, body=BODY_TEXT, client_ref="ref-cd").send()
        self.assertEqual(got_cd, SID_A)
        self.assertEqual(wrapped_cd.blocking_recvs, 1)

        # 3. Partial bytes on TimeoutError drain MUST NOT block a second time even if clock < deadline.
        c3, p3 = socket.socketpair()
        self.addCleanup(c3.close)
        self.addCleanup(p3.close)

        def deliver_partial():
            p3.settimeout(2.0)
            p3.recv(65536)
            p3.sendall(cl_reply[:-6])

        wrapped_part = _TimeoutThenBufferedSocket(c3, on_timeout=deliver_partial)
        conn_part = wt.Connection(wrapped_part, time.monotonic() + 5.0)
        with self.assertRaises(SendAmbiguous) as caught_part:
            _SocketPairSms(conn_part).open_send(endpoint=TO, body=BODY_TEXT, client_ref="ref-part").send()
        self.assertEqual(str(caught_part.exception), wt.DEADLINE)
        self.assertEqual(wrapped_part.blocking_recvs, 1)

        # 4. Empty kernel buffer on TimeoutError still fails closed with DEADLINE.
        c4, p4 = socket.socketpair()
        self.addCleanup(c4.close)
        self.addCleanup(p4.close)
        wrapped_empty = _TimeoutThenBufferedSocket(c4)
        conn_empty = wt.Connection(wrapped_empty, time.monotonic() + 5.0)
        with self.assertRaises(SendAmbiguous) as caught_empty:
            _SocketPairSms(conn_empty).open_send(endpoint=TO, body=BODY_TEXT, client_ref="ref-empty").send()
        self.assertEqual(str(caught_empty.exception), wt.DEADLINE)
        self.assertEqual(wrapped_empty.blocking_recvs, 1)

    def test_3633_reader_guards_settimeout_overflow_valueerror_and_bounds_left(self):
        for exc_cls in (OverflowError, ValueError):
            with self.subTest(settimeout_error=exc_cls.__name__):
                bad_sock = mock.MagicMock()
                bad_sock.settimeout.side_effect = exc_cls("timeout invalid")
                reader = wt._Reader(bad_sock, 10.0, clock=_ManualClock(0.0))
                with self.assertRaises(wt.Unknown) as caught:
                    reader.more()
                self.assertEqual(caught.exception.reason, wt.DEADLINE)

        for bad_deadline in (float("nan"), float("inf"), float("-inf"), 10**400, None, True):
            with self.subTest(bad_deadline=repr(bad_deadline)):
                sock_spy = mock.MagicMock()
                sock_spy.recv.return_value = b""
                reader = wt._Reader(sock_spy, bad_deadline, clock=_ManualClock(0.0))
                with self.assertRaises(wt.Unknown) as caught:
                    reader.more()
                self.assertEqual(caught.exception.reason, wt.DEADLINE)
                sock_spy.settimeout.assert_not_called()

        # Finite huge deadline in _Reader directly clamps settimeout to <= _MAX_TIMEOUT_SECONDS.
        seen_timeouts: list[float] = []

        class _CapSock:
            def settimeout(self, val):
                seen_timeouts.append(val)

            def recv(self, _n):
                return b""

        reader_cap = wt._Reader(_CapSock(), 1e9, clock=_ManualClock(0.0))
        self.assertFalse(reader_cap.more())
        self.assertEqual(len(seen_timeouts), 1)
        self.assertLessEqual(seen_timeouts[0], wt._MAX_TIMEOUT_SECONDS)

    def test_3633_empty_request_rejected_before_socket_in_exchange_and_connection(self):
        listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.addCleanup(listener.close)
        listener.bind((wt.LOOPBACK, 0))
        listener.listen(5)
        listener.setblocking(False)
        port = listener.getsockname()[1]

        with mock.patch.object(wt.socket, "socket", wraps=socket.socket) as sock_spy:
            with self.assertRaises(wt.NotSent) as caught_ex:
                wt.exchange(port, b"", connect_seconds=0.5, total_seconds=1.0)
            self.assertEqual(caught_ex.exception.reason, wt.NOT_BUILT)
        sock_spy.assert_not_called()
        with self.assertRaises(BlockingIOError):
            listener.accept()

        fake_sock = mock.MagicMock()
        fake_sock.recv.return_value = b""
        conn = wt.Connection(fake_sock, time.monotonic() + 5.0)
        with self.assertRaises(wt.NotSent) as caught_conn:
            conn.exchange(b"")
        self.assertEqual(caught_conn.exception.reason, wt.NOT_BUILT)
        fake_sock.settimeout.assert_not_called()
        fake_sock.sendall.assert_not_called()

    def test_3633_connection_validates_deadline_bounds_and_enforces_single_use_latch(self):
        fake_sock = mock.MagicMock()
        fake_sock.recv.return_value = b""
        for bad_deadline in (
            None,
            True,
            False,
            float("nan"),
            float("inf"),
            float("-inf"),
            10**400,
            "5.0",
            _FloatSub(5.0),
        ):
            with self.subTest(init_deadline=repr(bad_deadline)):
                with self.assertRaises(wt.NotSent) as caught:
                    wt.Connection(fake_sock, bad_deadline)  # type: ignore[arg-type]
                self.assertEqual(caught.exception.reason, wt.NOT_REACHED)

        # Unbounded future deadline (> _MAX_TIMEOUT_SECONDS, e.g. +1e9) refused before touching socket.
        unbounded = wt.Connection(fake_sock, time.monotonic() + 1e9)
        with self.assertRaises(wt.NotSent) as caught_unbounded:
            unbounded.exchange(b"POST / HTTP/1.1\r\n\r\n")
        self.assertEqual(caught_unbounded.exception.reason, wt.NOT_REACHED)
        fake_sock.settimeout.assert_not_called()
        fake_sock.sendall.assert_not_called()

        # Mutated _deadline after __init__ also fails closed before socket.
        mutated = wt.Connection(fake_sock, time.monotonic() + 5.0)
        mutated._deadline = True  # type: ignore[assignment]
        with self.assertRaises(wt.NotSent) as caught_mut:
            mutated.exchange(b"POST / HTTP/1.1\r\n\r\n")
        self.assertEqual(caught_mut.exception.reason, wt.NOT_REACHED)
        fake_sock.sendall.assert_not_called()

        # Single-use _used latch on successful exchange (real OS socketpair).
        c1, p1 = socket.socketpair()
        self.addCleanup(c1.close)
        self.addCleanup(p1.close)
        p1.sendall(b"HTTP/1.1 201 Created\r\nContent-Length: 2\r\n\r\n{}")
        p1.shutdown(socket.SHUT_WR)
        conn_once = wt.Connection(c1, time.monotonic() + 5.0)
        reply = conn_once.exchange(b"POST / HTTP/1.1\r\n\r\n")
        self.assertEqual((reply.status, reply.body), (201, b"{}"))
        with self.assertRaises(wt.NotSent) as caught_second:
            conn_once.exchange(b"POST / HTTP/1.1\r\n\r\n")
        self.assertEqual(caught_second.exception.reason, wt.NOT_BUILT)

        # Single-use _used latch after failed sendall (Unknown) refuses second call without touching sock.
        fail_sock = mock.MagicMock()
        fail_sock.sendall.side_effect = OSError("broken pipe")
        conn_fail = wt.Connection(fail_sock, time.monotonic() + 5.0)
        with self.assertRaises(wt.Unknown):
            conn_fail.exchange(b"POST / HTTP/1.1\r\n\r\n")
        self.assertEqual(fail_sock.sendall.call_count, 1)
        with self.assertRaises(wt.NotSent) as caught_reuse:
            conn_fail.exchange(b"POST / HTTP/1.1\r\n\r\n")
        self.assertEqual(caught_reuse.exception.reason, wt.NOT_BUILT)
        self.assertEqual(fail_sock.sendall.call_count, 1)


class TestIssue3634ReassessHardening(unittest.TestCase):
    """#3634: reassess.py health checks before assert_session_tenant + strict assessed validation."""

    def test_3634_reassess_notice_and_approved_people_fail_closed_before_tenancy(self):
        forged_99 = int.__new__(TransactionStatus, 99)
        forged_intrans = int.__new__(TransactionStatus, int(TransactionStatus.INTRANS))

        bad_conn_cases = (
            ("closed=True", dict(closed=True)),
            ("closed=1", dict(closed=1)),
            ("broken=True", dict(broken=True)),
            ("broken=1", dict(broken=1)),
            ("info=None", dict(info_override=None)),
            ("INERROR", dict(tx_status=TransactionStatus.INERROR)),
            ("ACTIVE", dict(tx_status=TransactionStatus.ACTIVE)),
            ("UNKNOWN", dict(tx_status=TransactionStatus.UNKNOWN)),
            ("forged TransactionStatus(99)", dict(tx_status=forged_99)),
            ("forged TransactionStatus(INTRANS)", dict(tx_status=forged_intrans)),
            ("raw int INTRANS", dict(tx_status=int(TransactionStatus.INTRANS))),
            ("metaclass spoof", dict(tx_status=_SpoofTxStatus())),
            ("hostile autocommit", dict(autocommit=_HostileBool())),
            ("int autocommit", dict(autocommit=1)),
            ("cursor closed=True", dict(cursor_closed=True)),
            ("cursor closed=HostileBool", dict(cursor_closed=_HostileBool())),
        )
        for label, kwargs in bad_conn_cases:
            with self.subTest(case=label):
                conn = _StubConn(session_tenant=None, **kwargs)
                with self.assertRaises(RuntimeError):
                    reassess_mod.reassess_notice(
                        conn,
                        tenant_id=T_A,
                        card_id=CARD_1,
                        notice_id=NOTICE_1,
                        entities=["space-1"],
                        now=NOW,
                    )
                self.assertEqual(conn.log, [])

                with conn.cursor() as cur:
                    with self.assertRaises(RuntimeError):
                        reassess_mod._approved_people(cur, tenant_id=T_A, traces=[], count=0)
                self.assertEqual(conn.log, [])

        # None conn / None cur fail closed with RuntimeError.
        with self.assertRaises(RuntimeError):
            reassess_mod.reassess_notice(
                None,
                tenant_id=T_A,
                card_id=CARD_1,
                notice_id=NOTICE_1,
                entities=["space-1"],
                now=NOW,
            )
        with self.assertRaises(RuntimeError):
            reassess_mod._approved_people(None, tenant_id=T_A, traces=[], count=0)

        # Partially configured MagicMock with INERROR / closed must NOT be short-circuited.
        mock_conn = mock.MagicMock()
        mock_conn.info.transaction_status = TransactionStatus.INERROR
        with self.assertRaises(RuntimeError):
            reassess_mod.reassess_notice(
                mock_conn,
                tenant_id=T_A,
                card_id=CARD_1,
                notice_id=NOTICE_1,
                entities=["space-1"],
                now=NOW,
            )
        mock_cur = mock.MagicMock()
        mock_cur.connection.info.transaction_status = TransactionStatus.INERROR
        with self.assertRaises(RuntimeError):
            reassess_mod._approved_people(mock_cur, tenant_id=T_A, traces=[], count=0)

    def test_3634_reassess_notice_validates_assessed_before_getitem_and_criteria_branch(self):
        snap_digest = b"\xaa" * 32
        bad_assessed_cases = (
            ("HostileDict", _HostileDict(recipient_count=1, snapshot_id=SNAP_1)),
            ("None", None),
            ("list", []),
            ("bool recipient_count", {"recipient_count": True, "snapshot_id": SNAP_1}),
            ("negative recipient_count", {"recipient_count": -1, "snapshot_id": SNAP_1}),
            ("int subclass recipient_count", {"recipient_count": _IntSub(0), "snapshot_id": SNAP_1}),
            ("missing snapshot_id", {"recipient_count": 0}),
            ("None snapshot_id", {"recipient_count": 0, "snapshot_id": None}),
            ("empty snapshot_id", {"recipient_count": 0, "snapshot_id": ""}),
            ("non-uuid snapshot_id", {"recipient_count": 0, "snapshot_id": "not-a-uuid"}),
            ("urn snapshot_id", {"recipient_count": 0, "snapshot_id": f"urn:uuid:{SNAP_1}"}),
            ("str subclass snapshot_id", {"recipient_count": 0, "snapshot_id": _StrSub(SNAP_1)}),
            ("PII snapshot_id", {"recipient_count": 0, "snapshot_id": SECRET_PII}),
        )
        for cv in ("criteria/v2", "criteria/v1"):
            for label, bad_assessed in bad_assessed_cases:
                with self.subTest(criteria_version=cv, assessed=label):
                    conn = _StubConn(
                        session_tenant=T_A,
                        responses=[
                            ("SELECT card_id, harm_correction, audience_idx", (CARD_1, False, 0)),
                            (
                                "SELECT n.state, n.approval_id",
                                ("approved", APPROVAL_1, CARD_1, {"snapshot_id": SNAP_1}, snap_digest),
                            ),
                            (
                                "SELECT criteria_version, recipient_count",
                                ("criteria/v1", 0, [], CARD_1, False),
                            ),
                        ],
                    )
                    with (
                        mock.patch.object(reassess_mod, "snapshot_commitment", return_value=snap_digest),
                        mock.patch.object(reassess_mod, "_assess", return_value=bad_assessed),
                    ):
                        with self.assertRaises(ValueError) as caught:
                            reassess_mod.reassess_notice(
                                conn,
                                tenant_id=T_A,
                                card_id=CARD_1,
                                notice_id=NOTICE_1,
                                entities=["space-1"],
                                now=NOW,
                                criteria_version=cv,
                            )
                    self.assertNotIn(SECRET_PII, str(caught.exception))
                    self.assertFalse(
                        any("event_staging" in q or "UPDATE spine.notices" in q for _, q, _ in conn.log),
                        conn.log,
                    )


class TestIssue3635OwedHardening(unittest.TestCase):
    """#3635: owed.py fatal chain/health detection, hold() INTRANS/cursor checks, anti-fork/single-root SQL."""

    def test_3635_wrapped_fatal_db_errors_and_mid_call_health_transitions_never_swallowed(self):
        # 1. assert_session_tenant wrapping OperationalError/InterfaceError into ValueError -> RE-RAISED!
        for fatal_cls in (psycopg.OperationalError, psycopg.InterfaceError):
            with self.subTest(wrapped_cause=fatal_cls.__name__):
                def _fail_tenant(_cls=fatal_cls):
                    raise _cls("connection dropped during GUC read")

                # ack_window: _release_in_force calls assert_session_tenant(cur, tenant_id)
                conn_aw = _StubConn(autocommit=True, on_tenant_query=_fail_tenant)
                with (
                    mock.patch.object(
                        owed_mod,
                        "_release_in_force",
                        side_effect=lambda cur, tid: assert_session_tenant(cur, tid),
                    ),
                    conn_aw.cursor() as cur,
                ):
                    with self.assertRaises(ValueError) as caught_aw:
                        owed_mod.ack_window(
                            conn_aw, cur, tenant_id=T_A, owner_ref="seat-duty", urgency="urgent"
                        )
                    self.assertIsInstance(caught_aw.exception.__cause__, fatal_cls)

                # hold_unheld per-task loop: resolve_holder calls assert_session_tenant
                calls = [0]

                def _fail_second_tenant(_cls=fatal_cls):
                    calls[0] += 1
                    if calls[0] >= 2:
                        raise _cls("connection dropped inside loop")

                conn_hu = _StubConn(
                    autocommit=True,
                    on_tenant_query=_fail_second_tenant,
                    responses=[
                        ("SELECT t.resolved_at IS NULL", (True, None, None, False)),
                        ("SELECT t.task_id, t.notice_id FROM spine.restore_reach_tasks t", [(TASK_1, NOTICE_1)]),
                        ("FOR NO KEY UPDATE", (NOTICE_1,)),
                    ],
                )
                with self.assertRaises(ValueError) as caught_hu:
                    owed_mod.hold_unheld(conn_hu, tenant_id=T_A, notice_id=NOTICE_1)
                self.assertIsInstance(caught_hu.exception.__cause__, fatal_cls)

        # 2. Cyclic exception chain on non-fatal error terminates cleanly and falls back.
        e1 = ValueError("cycle a")
        e2 = ValueError("cycle b")
        e1.__context__ = e2
        e2.__context__ = e1
        conn_cyc = _StubConn(autocommit=True)
        with (
            mock.patch.object(owed_mod, "_release_in_force", side_effect=e1),
            conn_cyc.cursor() as cur,
            self.assertLogs("packages.spine.notify.owed", "WARNING"),
        ):
            got = owed_mod.ack_window(
                conn_cyc, cur, tenant_id=T_A, owner_ref="seat-duty", urgency="urgent"
            )
        self.assertEqual(got, (owed_mod._FALLBACK_MINUTES, "ungoverned", None))

        # 3. Mid-call transition to UNKNOWN / INERROR / ACTIVE / info=None / cur.closed=True -> RE-RAISED!
        for label, mutate in (
            ("UNKNOWN", lambda c, _cur: setattr(c, "_tx_status", TransactionStatus.UNKNOWN)),
            ("INERROR", lambda c, _cur: setattr(c, "_tx_status", TransactionStatus.INERROR)),
            ("ACTIVE", lambda c, _cur: setattr(c, "_tx_status", TransactionStatus.ACTIVE)),
            ("info=None", lambda c, _cur: setattr(c, "_info_override", None)),
            ("cur.closed=True", lambda _c, cur: setattr(cur, "closed", True)),
        ):
            with self.subTest(mid_call_transition=label):
                conn_m = _StubConn(autocommit=True)
                with conn_m.cursor() as cur:
                    def _poison(_cur, _tid, _m=mutate, _conn=conn_m, _c=cur):
                        _m(_conn, _c)
                        raise ValueError("side effect of drop")

                    with mock.patch.object(owed_mod, "_release_in_force", side_effect=_poison):
                        with self.assertRaises(ValueError):
                            owed_mod.ack_window(
                                conn_m, cur, tenant_id=T_A, owner_ref="seat-duty", urgency="urgent"
                            )

                if label != "cur.closed=True":
                    def _poison_unheld(_q, _p, _m=mutate, _conn=None):
                        _m(_conn, None)
                        raise ValueError("unheld drop")

                    conn_hu_m = _StubConn(autocommit=True)
                    conn_hu_m.responses = [
                        (
                            "FROM spine.restore_reach_tasks t",
                            lambda q, p, _fn=_poison_unheld, _c=conn_hu_m: _fn(q, p, _conn=_c),
                        )
                    ]
                    with self.assertRaises(ValueError):
                        owed_mod.hold_unheld(conn_hu_m, tenant_id=T_A, notice_id=NOTICE_1)

    def test_3635_require_conn_alive_autocommit_no_info_and_forged_tx_status(self):
        class _AutocommitNoInfo:
            autocommit = True

        with self.assertRaises(RuntimeError):
            owed_mod._require_conn_alive(_AutocommitNoInfo())

        forged_99 = int.__new__(TransactionStatus, 99)
        forged_idle = int.__new__(TransactionStatus, int(TransactionStatus.IDLE))
        for label, bad_tx in (
            ("forged(99)", forged_99),
            ("forged(IDLE)", forged_idle),
            ("raw int 0", 0),
            ("metaclass spoof", _SpoofTxStatus()),
        ):
            with self.subTest(tx_status=label):
                conn = _StubConn(autocommit=True, tx_status=bad_tx)
                with self.assertRaises(RuntimeError):
                    owed_mod._require_conn_alive(conn)
                with self.assertRaises(RuntimeError):
                    owed_mod.hold_unheld(conn, tenant_id=T_A, notice_id=NOTICE_1)

    def test_3635_hold_and_resolve_holder_enforce_health_cursor_identity_and_intrans(self):
        forged_intrans = int.__new__(TransactionStatus, int(TransactionStatus.INTRANS))
        bad_hold_cases = (
            ("autocommit=True IDLE", dict(autocommit=True, tx_status=TransactionStatus.IDLE)),
            ("autocommit=False IDLE", dict(autocommit=False, tx_status=TransactionStatus.IDLE)),
            ("INERROR", dict(autocommit=False, tx_status=TransactionStatus.INERROR)),
            ("ACTIVE", dict(autocommit=False, tx_status=TransactionStatus.ACTIVE)),
            ("UNKNOWN", dict(autocommit=False, tx_status=TransactionStatus.UNKNOWN)),
            ("closed=True", dict(autocommit=False, tx_status=TransactionStatus.INTRANS, closed=True)),
            ("broken=True", dict(autocommit=False, tx_status=TransactionStatus.INTRANS, broken=True)),
            ("info=None", dict(autocommit=False, info_override=None)),
            ("forged INTRANS", dict(autocommit=False, tx_status=forged_intrans)),
            ("cursor closed", dict(autocommit=False, tx_status=TransactionStatus.INTRANS, cursor_closed=True)),
        )
        for label, kwargs in bad_hold_cases:
            with self.subTest(hold_case=label):
                conn = _StubConn(session_tenant=None, **kwargs)
                with conn.cursor() as cur:
                    with self.assertRaises(RuntimeError):
                        owed_mod.hold(
                            conn,
                            cur,
                            tenant_id="bad-tid",
                            task_id="bad-task",
                            notice_id="bad-notice",
                        )
                self.assertEqual(conn.log, [])
                if kwargs.get("autocommit") is False and kwargs.get("tx_status") is TransactionStatus.IDLE:
                    self.assertIs(conn.info.transaction_status, TransactionStatus.IDLE)

        # Mismatched cur.connection is not conn -> RuntimeError before any SQL.
        conn_a = _StubConn(autocommit=False, tx_status=TransactionStatus.INTRANS)
        conn_b = _StubConn(autocommit=False, tx_status=TransactionStatus.INTRANS)
        with conn_b.cursor() as cur_b:
            with self.assertRaises(RuntimeError):
                owed_mod.hold(conn_a, cur_b, tenant_id=T_A, task_id=TASK_1, notice_id=NOTICE_1)
        self.assertEqual(conn_a.log, [])
        self.assertEqual(conn_b.log, [])

        # resolve_holder fails closed on closed cur and unhealthy conn BEFORE assert_session_tenant.
        for label, kwargs in (
            ("cursor closed", dict(cursor_closed=True)),
            ("conn closed", dict(closed=True)),
            ("conn broken", dict(broken=True)),
            ("conn INERROR", dict(tx_status=TransactionStatus.INERROR)),
            ("conn UNKNOWN", dict(tx_status=TransactionStatus.UNKNOWN)),
            ("conn info=None", dict(info_override=None)),
        ):
            with self.subTest(resolve_holder_case=label):
                conn = _StubConn(session_tenant=None, **kwargs)
                with conn.cursor() as cur:
                    with self.assertRaises(RuntimeError):
                        owed_mod.resolve_holder(cur, tenant_id=T_A, notice_id=NOTICE_1)
                self.assertEqual(conn.log, [])

    def test_3635_insert_sql_contains_anti_fork_and_single_root_predicates(self):
        sql = " ".join(owed_mod._INSERT.split())
        self.assertIn("spine.last_inch_holders", sql)
        self.assertIn("NOT EXISTS", sql)
        self.assertIn("s.from_holding = p.holding_id", sql)
        self.assertIn("s.tenant_id = p.tenant_id", sql)
        self.assertIn("s.task_id = p.task_id", sql)
        self.assertIn("%(from)s::uuid IS NULL AND NOT EXISTS", sql)
        # Preserve attack_r2 mutant target verbatim.
        self.assertIn("(SELECT min(p.ack_deadline) FROM spine.last_inch_holders p", owed_mod._INSERT)


class TestIssue3636TemplatesHardening(unittest.TestCase):
    """#3636: templates.py zero raw slot/identifier echo, strict render(), select_and_fill(), render_body()."""

    def test_3636_no_raw_slot_key_or_unscreened_identifier_echo(self):
        # 1. _slot_map with exact-str PII key and non-str value never echoes key.
        with self.assertRaises(templates_mod.NoLawfulTemplate) as c_slot:
            templates_mod._slot_map(NOTICE_1, {SECRET_PII: 123})
        self.assertNotIn(SECRET_PII, str(c_slot.exception))
        self.assertIn(NOTICE_1, str(c_slot.exception))

        # 2. render() missing slot never echoes body marker or supplied slot keys.
        with self.assertRaises(templates_mod.NoLawfulTemplate) as c_render:
            templates_mod.render(f"Hi {{{SECRET_PII}}}", {SECRET_PII_2: "ok"})
        self.assertNotIn(SECRET_PII, str(c_render.exception))
        self.assertNotIn(SECRET_PII_2, str(c_render.exception))

        # 3. select_and_fill() unresolvable PII slot and PII template_id/release never echo PII.
        conn_sf = _StubConn(
            session_tenant=T_A,
            responses=[
                ("FROM spine.releases", (SECRET_PII,)),
                ("FROM spine.notice_templates", (SECRET_PII_2, [SECRET_PII])),
            ],
        )
        with self.assertRaises(templates_mod.NoLawfulTemplate) as c_sf:
            templates_mod.select_and_fill(
                conn_sf,
                tenant_id=T_A,
                entities=["space-1"],
                urgency="routine",
                harm_correction=False,
            )
        self.assertNotIn(SECRET_PII, str(c_sf.exception))
        self.assertNotIn(SECRET_PII_2, str(c_sf.exception))

        # 4. render_body() PII release / template_id / authority never echo PII across all refusal branches.
        for label, row, exc_cls in (
            ("missing body", (SECRET_PII, SECRET_PII_2, {}, None, None, None), templates_mod.NoLawfulTemplate),
            (
                "unratified",
                (SECRET_PII, SECRET_PII_2, {}, None, "Hi", SECRET_PII),
                templates_mod.UnratifiedTemplate,
            ),
            (
                "non-str body",
                (SECRET_PII, SECRET_PII_2, {}, None, 123, templates_mod.RATIFIED),
                templates_mod.NoLawfulTemplate,
            ),
            (
                "dirty body",
                (SECRET_PII, SECRET_PII_2, {"campus": "Meridian College"}, None, f"Reach {SECRET_PII} {{campus}}", templates_mod.RATIFIED),
                templates_mod.PersonDataInNotice,
            ),
        ):
            with self.subTest(render_body_pii=label):
                conn_rb = _StubConn(
                    session_tenant=T_A,
                    responses=[("FROM spine.notices n", row)],
                )
                with self.assertRaises(exc_cls) as c_rb:
                    templates_mod.render_body(conn_rb, tenant_id=T_A, notice_id=NOTICE_1)
                self.assertNotIn(SECRET_PII, str(c_rb.exception))
                self.assertNotIn(SECRET_PII_2, str(c_rb.exception))

    def test_3636_render_enforces_exact_str_and_dict_types(self):
        for label, body, slots in (
            ("HostileRepr body", _HostileRepr(), {}),
            ("str subclass body", _StrSub("Hello"), {}),
            ("int body", 123, {}),
            ("HostileDict slots", "Hello {campus}", _HostileDict(campus="Meridian")),
            ("None slots", "Hello {campus}", None),
            ("HostileRepr key", "Hello {missing}", {_HostileRepr(): "x"}),
            ("mixed key types", "Hello {missing}", {1: "a", "campus": "b"}),
            ("str subclass key", "Hello {campus}", {_StrSub("campus"): "Meridian"}),
            ("str subclass value", "Hello {campus}", {"campus": _StrSub("Meridian")}),
            ("int value", "Hello {campus}", {"campus": 42}),
        ):
            with self.subTest(case=label):
                with self.assertRaises(templates_mod.NoLawfulTemplate):
                    templates_mod.render(body, slots)  # type: ignore[arg-type]

    def test_3636_select_and_fill_defeats_alwayseq_instruction_and_duplicate_place_fliplist(self):
        # 1. _AlwaysEqStr("place") must NOT match `"instruction"` and skip resolving place!
        conn_eq = _StubConn(
            session_tenant=T_A,
            responses=[
                ("FROM spine.releases", ("notice-templates/v2",)),
                ("FROM spine.notice_templates", ("ordinary.routine", [_AlwaysEqStr("place")])),
            ],
        )
        with self.assertRaises(templates_mod.NoLawfulTemplate):
            templates_mod.select_and_fill(
                conn_eq,
                tenant_id=T_A,
                entities=[],
                urgency="routine",
                harm_correction=False,
            )

        # 2. Duplicate declared slots ["place", "place"] + _FlipList snapshots entities ONCE.
        flip = _FlipList("space-1", SECRET_PII)
        conn_dup = _StubConn(
            session_tenant=T_A,
            responses=[
                ("FROM spine.releases", ("notice-templates/v2",)),
                ("FROM spine.notice_templates", ("ordinary.routine", ["place", "place", "campus", "campus"])),
                ("FROM graph.releases", ("graph/v1",)),
                ("FROM graph.nodes", ("North Hall",)),
                ("FROM spine.tenants", ("Meridian College",)),
            ],
        )
        sel = templates_mod.select_and_fill(
            conn_dup,
            tenant_id=T_A,
            entities=flip,
            urgency="routine",
            harm_correction=False,
        )
        self.assertEqual(flip._reads, 1)
        self.assertEqual(sel.slots, {"place": "North Hall", "campus": "Meridian College"})
        node_queries = [q for _, q, _ in conn_dup.log if "FROM graph.nodes" in q]
        self.assertEqual(len(node_queries), 1)

    def test_3636_render_body_requires_exact_str_release_and_template_id_without_reflection(self):
        for label, bad_rel, bad_tid in (
            ("HostileRepr release", _HostileRepr(), "ordinary.routine"),
            ("StrSub release", _StrSub("notice-templates/v1"), "ordinary.routine"),
            ("int release", 123, "ordinary.routine"),
            ("HostileRepr template_id", "notice-templates/v1", _HostileRepr()),
            ("StrSub template_id", "notice-templates/v1", _StrSub("ordinary.routine")),
            ("int template_id", "notice-templates/v1", 456),
            ("None template_id", "notice-templates/v1", None),
        ):
            with self.subTest(case=label):
                conn = _StubConn(
                    session_tenant=T_A,
                    responses=[
                        (
                            "FROM spine.notices n",
                            (
                                bad_rel,
                                bad_tid,
                                {"campus": "Meridian College"},
                                None,
                                "All clear — {campus}.",
                                templates_mod.RATIFIED,
                            ),
                        )
                    ],
                )
                with self.assertRaises(templates_mod.NoLawfulTemplate):
                    templates_mod.render_body(conn, tenant_id=T_A, notice_id=NOTICE_1)


class TestIssue3637MockBaseAndTemplatesHealthOrder(unittest.TestCase):
    """#3637: leaf-only _MockBase checks across locking/templates/owed + templates health-before-UUID."""

    def test_3637_locking_mockbase_parent_does_not_short_circuit_bad_leaves(self):
        forged_99 = int.__new__(TransactionStatus, 99)
        cases = (
            ("cur.connection.closed=True", lambda c: setattr(c.connection, "closed", True)),
            ("cur.connection.broken=True", lambda c: setattr(c.connection, "broken", True)),
            ("cur.connection.info=None", lambda c: setattr(c.connection, "info", None)),
            (
                "cur.connection.info.transaction_status=IDLE",
                lambda c: setattr(c.connection.info, "transaction_status", TransactionStatus.IDLE),
            ),
            (
                "cur.connection.info.transaction_status=INERROR",
                lambda c: setattr(c.connection.info, "transaction_status", TransactionStatus.INERROR),
            ),
            (
                "cur.connection.info.transaction_status=forged(99)",
                lambda c: setattr(c.connection.info, "transaction_status", forged_99),
            ),
            ("cur.connection.autocommit=HostileBool", lambda c: setattr(c.connection, "autocommit", _HostileBool())),
        )
        for label, configure in cases:
            with self.subTest(case=label):
                cur = mock.MagicMock()
                configure(cur)
                with self.assertRaises(RuntimeError):
                    locking_mod.lock_notice_parent(cur, tenant_id=T_A, notice_id=NOTICE_1)
                cur.execute.assert_not_called()

    def test_3637_templates_mockbase_parent_does_not_short_circuit_bad_leaves(self):
        forged_99 = int.__new__(TransactionStatus, 99)
        cases = (
            ("conn.info=None", lambda c: setattr(c, "info", None)),
            (
                "conn.info.transaction_status=INERROR",
                lambda c: setattr(c.info, "transaction_status", TransactionStatus.INERROR),
            ),
            (
                "conn.info.transaction_status=UNKNOWN",
                lambda c: setattr(c.info, "transaction_status", TransactionStatus.UNKNOWN),
            ),
            (
                "conn.info.transaction_status=forged(99)",
                lambda c: setattr(c.info, "transaction_status", forged_99),
            ),
            ("conn.autocommit=HostileBool", lambda c: setattr(c, "autocommit", _HostileBool())),
        )
        for label, configure in cases:
            with self.subTest(case=label):
                conn = mock.MagicMock()
                configure(conn)
                with self.assertRaises(RuntimeError):
                    templates_mod.release_in_force(conn)
                conn.cursor.assert_not_called()

    def test_3637_owed_mockbase_parent_does_not_short_circuit_bad_leaves(self):
        forged_99 = int.__new__(TransactionStatus, 99)
        for label, configure in (
            ("conn.info=None", lambda c: setattr(c, "info", None)),
            (
                "conn.info.transaction_status=INERROR",
                lambda c: setattr(c.info, "transaction_status", TransactionStatus.INERROR),
            ),
            (
                "conn.info.transaction_status=forged(99)",
                lambda c: setattr(c.info, "transaction_status", forged_99),
            ),
            ("conn.autocommit=HostileBool", lambda c: setattr(c, "autocommit", _HostileBool())),
        ):
            with self.subTest(case=label):
                conn = mock.MagicMock()
                configure(conn)
                with self.assertRaises(RuntimeError):
                    owed_mod.ack_window(conn, None, tenant_id=T_A, owner_ref="seat-duty", urgency="urgent")
                with self.assertRaises(RuntimeError):
                    owed_mod.hold_unheld(conn, tenant_id=T_A, notice_id=NOTICE_1)

        # hold_unheld on MagicMock with explicit autocommit=False -> ValueError!
        mock_non_ac = mock.MagicMock()
        mock_non_ac.autocommit = False
        with self.assertRaises(ValueError):
            owed_mod.hold_unheld(mock_non_ac, tenant_id=T_A, notice_id=NOTICE_1)
        mock_non_ac.cursor.assert_not_called()

        # hold on MagicMock with explicit IDLE -> RuntimeError!
        mock_idle = mock.MagicMock()
        mock_idle.info.transaction_status = TransactionStatus.IDLE
        mock_cur = mock.MagicMock()
        mock_cur.connection = mock_idle
        with self.assertRaises(RuntimeError):
            owed_mod.hold(mock_idle, mock_cur, tenant_id=T_A, task_id=TASK_1, notice_id=NOTICE_1)

    def test_3637_templates_checks_connection_health_before_tenant_uuid_validation(self):
        bad_states = (
            ("closed=True", dict(closed=True)),
            ("broken=True", dict(broken=True)),
            ("INERROR", dict(tx_status=TransactionStatus.INERROR)),
            ("info=None", dict(info_override=None)),
        )
        for state_label, kwargs in bad_states:
            for bad_tid in ("not-a-uuid", _HostileRepr()):
                for fn_name in ("_campus", "_place", "select_and_fill", "render_body"):
                    with self.subTest(state=state_label, tid=type(bad_tid).__name__, fn=fn_name):
                        conn = _StubConn(**kwargs)
                        with self.assertRaises(RuntimeError) as caught:
                            if fn_name == "_campus":
                                templates_mod._campus(conn, tenant_id=bad_tid, entities=[])
                            elif fn_name == "_place":
                                templates_mod._place(conn, tenant_id=bad_tid, entities=["space-1"])
                            elif fn_name == "select_and_fill":
                                templates_mod.select_and_fill(
                                    conn,
                                    tenant_id=bad_tid,
                                    entities=["space-1"],
                                    urgency="routine",
                                    harm_correction=False,
                                )
                            else:
                                templates_mod.render_body(conn, tenant_id=bad_tid, notice_id=NOTICE_1)
                        self.assertNotIn("repr must never be called", str(caught.exception))
                        self.assertEqual(conn.log, [])


if __name__ == "__main__":
    unittest.main()
