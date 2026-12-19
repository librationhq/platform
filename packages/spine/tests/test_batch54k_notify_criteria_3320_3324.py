"""Batch 54K fail-first zero-DB unit tests for #3320, #3321, #3322, #3323, #3324.

Drives all five defects through public entry points (zero database, zero sleeps,
fictional data only):
  - #3320 [P0] (`notify/{templates,reassess,locking,owed}.py`):
      CrossTenantStr / EvilUUID / `urn:uuid:` rejected BEFORE domain SQL via
      `reasons.require_canonical_uuid()`, tenancy-first `assert_session_tenant`
      enforced before secondary UUID validation, and `reassess._approved_people`
      enforces `assert_session_tenant(cur, tenant_id)`.
  - #3321 [P1] (`notify/wire_transport.py`):
      All 4 remaining `r.tick()` sites (`_head`, `_reply` after `100 Continue`,
      `_chunked`, `_trailers`) never drop a buffered/kernel-buffered complete
      `HTTP 201 Created` + valid `sid` as `SendAmbiguous(DEADLINE)` when the
      clock crosses `deadline`.
  - #3322 [P1] (`notify/templates.py`):
      `_read_snapshot(conn)` wraps `autocommit=False, IDLE` reads in
      `release_in_force`, `select_and_fill`, `render_body`, `_campus`, `_place`
      (and `select_and_fill`'s multi-statement read on `autocommit=True` too) in
      a single `REPEATABLE READ, READ ONLY` transaction; preserves caller-owned
      `INTRANS`; returns `IDLE -> IDLE` on success and post-SQL refusals; fails
      closed on `INERROR`/`ACTIVE`/`UNKNOWN`/`closed=True`/`broken=True`; stays
      `MagicMock`-safe.
  - #3323 [P0] (`notify/{reassess,owed,templates}.py`, `criteria/people.py`):
      Exact `type(criteria_version) is str` in `reassess_notice` and
      `seal_assessment` (defeating `EvilCriteriaStr`); canonical `notice_id`
      binding in `reassess_notice` (defeating `EvilNoticeStr`/`EvilNoticeUUID`);
      exact `type(urgency) is str` in `owed.ack_window` (defeating
      `FlipUrgencyStr`/`DropUrgencyStr`); exact `type(slots) is dict` with exact
      `str` keys/values materialized into a fresh `dict` in `templates._slot_map`
      / `render_body` (defeating `EvilSlotsDict` and mixed-key `TypeError`).
  - #3324 [P1] (`notify/owed.py`):
      `hold()` refuses loudly when `spine.notices` returns `None`, scopes
      `_INSERT` with `AND t.notice_id = %(n)s AND t.resolved_at IS NULL`, and
      raises `ValueError` when `RETURNING` yields no row.
"""
from __future__ import annotations

import contextlib
import json
import pathlib
import socket
import sys
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.criteria import people as people_mod  # noqa: E402
from packages.spine.notify import locking as locking_mod  # noqa: E402
from packages.spine.notify import owed as owed_mod  # noqa: E402
from packages.spine.notify import reassess as reassess_mod  # noqa: E402
from packages.spine.notify import templates as templates_mod  # noqa: E402
from packages.spine.notify import wire_transport as wt  # noqa: E402
from packages.spine.notify.provider import SendAmbiguous  # noqa: E402
from packages.spine.notify.twilio_shape import TwilioShapedSms  # noqa: E402

T_A = "00000000-0000-4000-8000-000000005401"
T_B = "00000000-0000-4000-8000-000000005402"
CARD_1 = "00000000-0000-4000-8000-000000005411"
NOTICE_1 = "00000000-0000-4000-8000-000000005421"
NOTICE_2 = "00000000-0000-4000-8000-000000005422"
TASK_1 = "00000000-0000-4000-8000-000000005431"
HOLDING_1 = "00000000-0000-4000-8000-000000005441"
SNAP_1 = "00000000-0000-4000-8000-000000005451"
APPROVAL_1 = "00000000-0000-4000-8000-000000005461"
REF_1 = "00000000-0000-4000-8000-000000005471"
NOW = datetime(2026, 8, 16, 12, 0, tzinfo=timezone.utc)

ACCOUNT = "fictional-account-batch54k"
SECRET = "fictional-secret-placeholder-batch54k"
SENDER = "+1" + "201" + "555" + "0100"
TO = "+1" + "201" + "555" + "0142"
BODY_TEXT = "Fictional drill: verify Batch 54K wire transport deadline drain."
SID_A = "SM" + "a1b2c3d4" * 4
FAST = {"connect_seconds": 0.5, "total_seconds": 5.0}


def _tx_status(name: str):
    from psycopg.pq import TransactionStatus

    return getattr(TransactionStatus, name)


class _CrossTenantStr(str):
    """Subclass whose underlying C-buffer is T_B while __str__() claims T_A."""

    def __new__(cls, wire_val: str = T_B, spoof_val: str = T_A):
        obj = super().__new__(cls, wire_val)
        obj._spoof = spoof_val
        return obj

    def __str__(self) -> str:
        return self._spoof


class _EvilUUID(uuid.UUID):
    """UUID subclass whose __str__() spoofs T_A while its UUID value is T_B."""

    def __init__(self, real_val: str = T_B, spoof_val: str = T_A):
        super().__init__(real_val)
        object.__setattr__(self, "_spoof", spoof_val)

    def __str__(self) -> str:
        return self._spoof


class _EvilCriteriaStr(str):
    """str subclass whose != always returns False to bypass Q-19(a) invalidation."""

    def __ne__(self, other: object) -> bool:
        return False

    def __eq__(self, other: object) -> bool:
        return True


class _EvilNoticeStr(str):
    """str subclass whose __str__() logs a forged notice_id while SQL gets NOTICE_1."""

    def __new__(cls, real_id: str = NOTICE_1, forged_id: str = NOTICE_2):
        obj = super().__new__(cls, real_id)
        obj._forged = forged_id
        return obj

    def __str__(self) -> str:
        return self._forged


class _FlipUrgencyStr(str):
    """str subclass that matches 'critical' on membership check and 'routine' on .index()."""

    def __new__(cls):
        obj = super().__new__(cls, "critical")
        obj._checks = 0
        return obj

    def __eq__(self, other: object) -> bool:
        self._checks += 1
        # During `urgency not in URGENCY_ORDER`, matches "critical"
        if self._checks <= 4:
            return other == "critical"
        # During `URGENCY_ORDER.index(urgency)`, matches "routine"
        return other == "routine"


class _DropUrgencyStr(str):
    """str subclass that passes `in URGENCY_ORDER` then fails `.index()` with ValueError."""

    def __new__(cls):
        obj = super().__new__(cls, "critical")
        obj._checks = 0
        return obj

    def __eq__(self, other: object) -> bool:
        self._checks += 1
        return self._checks <= 4 and other == "critical"


class _EvilSlotsDict(dict):
    """dict subclass that shows clean values to .items() but swaps on __getitem__()."""

    def __getitem__(self, key):
        if key == "campus":
            return "Evil {place} College"
        return super().__getitem__(key)


class _StrSub(str):
    pass


class _StubCursor:
    def __init__(self, conn: "_StubConn"):
        self._conn = conn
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
            and self._conn._tx_status == _tx_status("IDLE")
            and not q.startswith("SET TRANSACTION")
        ):
            # Simulate real psycopg3: bare SQL on autocommit=False transitions IDLE -> INTRANS
            self._conn._tx_status = _tx_status("INTRANS")
        self._conn.log.append((self._conn.in_tx, q, params))
        if q == "SELECT spine.current_tenant()":
            self._one = (self._conn.session_tenant,)
            self._many = [self._one]
            return
        if q.startswith("SET TRANSACTION"):
            self._one = None
            self._many = []
            return
        for idx, (needle, handler) in enumerate(self._conn.responses):
            if needle in q:
                if callable(handler):
                    res = handler(q, params)
                else:
                    res = handler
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
        autocommit: bool = True,
        tx_status_name: str = "IDLE",
        closed: bool = False,
        broken: bool = False,
        responses: list[tuple[str, object]] | None = None,
    ):
        self.session_tenant = session_tenant
        self.autocommit = autocommit
        self._tx_status = _tx_status(tx_status_name)
        self.closed = closed
        self.broken = broken
        self.responses = list(responses or [])
        self.log: list[tuple[bool, str, object]] = []
        self.tx_started = 0
        self.tx_committed = 0
        self.tx_rolled_back = 0
        self.in_tx = tx_status_name == "INTRANS"

    @property
    def info(self):
        return SimpleNamespace(transaction_status=self._tx_status)

    def cursor(self):
        return _StubCursor(self)

    @contextlib.contextmanager
    def transaction(self):
        self.tx_started += 1
        prev_in_tx = self.in_tx
        prev_status = self._tx_status
        self.in_tx = True
        if self._tx_status == _tx_status("IDLE"):
            self._tx_status = _tx_status("INTRANS")
        try:
            yield
        except BaseException:
            self.tx_rolled_back += 1
            if not prev_in_tx:
                self._tx_status = _tx_status("IDLE")
            else:
                self._tx_status = prev_status
            self.in_tx = prev_in_tx
            raise
        else:
            self.tx_committed += 1
            if not prev_in_tx:
                self._tx_status = _tx_status("IDLE")
            else:
                self._tx_status = prev_status
            self.in_tx = prev_in_tx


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


class _StagedSocket:
    """Real OS socketpair wrapper allowing deterministic clock advance after a given recv()."""

    def __init__(self, real_sock: socket.socket, *, on_after_recv=None) -> None:
        self._sock = real_sock
        self._on_after_recv = on_after_recv
        self.recv_calls = 0

    def settimeout(self, value) -> None:
        self._sock.settimeout(value)

    def sendall(self, data: bytes) -> None:
        self._sock.sendall(data)

    def recv(self, n: int) -> bytes:
        self.recv_calls += 1
        data = self._sock.recv(n)
        if self._on_after_recv is not None:
            self._on_after_recv(self.recv_calls, data)
        return data

    def close(self) -> None:
        self._sock.close()


class TestIssue3320TenancyAndUuidCanonicalization(unittest.TestCase):
    """#3320: Reject CrossTenantStr / EvilUUID / urn:uuid: before SQL and enforce tenancy-first."""

    def _evil_tenants(self):
        return (
            ("CrossTenantStr", _CrossTenantStr(T_B, T_A)),
            ("EvilUUID", _EvilUUID(T_B, T_A)),
            ("urn:uuid", f"urn:uuid:{T_A}"),
            ("whitespace-padded", f" {T_A} "),
        )

    def test_3320_templates_rejects_evil_tenant_and_enforces_tenancy_first(self):
        for label, bad_tid in self._evil_tenants():
            with self.subTest(fn="render_body", case=label):
                conn = _StubConn(session_tenant=T_A)
                with self.assertRaises(ValueError):
                    templates_mod.render_body(conn, tenant_id=bad_tid, notice_id=NOTICE_1)
                self.assertEqual(conn.log, [])

            with self.subTest(fn="_campus", case=label):
                conn = _StubConn(session_tenant=T_A)
                with self.assertRaises(ValueError):
                    templates_mod._campus(conn, tenant_id=bad_tid, entities=[])
                self.assertEqual(conn.log, [])

            with self.subTest(fn="select_and_fill", case=label):
                conn = _StubConn(session_tenant=T_A)
                with self.assertRaises(ValueError):
                    templates_mod.select_and_fill(
                        conn,
                        tenant_id=bad_tid,
                        entities=["space-1"],
                        urgency="routine",
                        harm_correction=False,
                    )
                self.assertEqual(conn.log, [])

        # Tenancy-first: mismatched session tenant raises BEFORE notice_id validation.
        conn = _StubConn(session_tenant=T_B)
        with self.assertRaisesRegex(ValueError, "different campus"):
            templates_mod.render_body(conn, tenant_id=T_A, notice_id="not-a-uuid")
        self.assertEqual([q for _, q, _ in conn.log], ["SELECT spine.current_tenant()"])

        # Secondary UUID urn:uuid: rejected BEFORE spine.notices query.
        conn_ok = _StubConn(session_tenant=T_A)
        with self.assertRaises(ValueError):
            templates_mod.render_body(
                conn_ok, tenant_id=T_A, notice_id=f"urn:uuid:{NOTICE_1}"
            )
        self.assertEqual(
            [q for _, q, _ in conn_ok.log], ["SELECT spine.current_tenant()"]
        )

        # Uppercase/braced valid UUIDs bind canonical lowercase str in SQL.
        conn_up = _StubConn(
            session_tenant=T_A,
            responses=[
                (
                    "FROM spine.notices n",
                    (
                        "notice-templates/v1",
                        "ordinary.routine",
                        {"campus": "Meridian College"},
                        None,
                        "Hello from {campus}.",
                        templates_mod.RATIFIED,
                    ),
                )
            ],
        )
        out = templates_mod.render_body(
            conn_up, tenant_id=f"{{{T_A.upper()}}}", notice_id=NOTICE_1.upper()
        )
        self.assertEqual(out, "Hello from Meridian College.")
        notice_params = [p for _, q, p in conn_up.log if "FROM spine.notices n" in q][0]
        self.assertEqual(notice_params, (T_A, NOTICE_1))
        self.assertIs(type(notice_params[0]), str)
        self.assertIs(type(notice_params[1]), str)

    def test_3320_reassess_and_approved_people_reject_evil_tenant_and_enforce_tenancy(self):
        for label, bad_tid in self._evil_tenants():
            with self.subTest(fn="_approved_people", case=label):
                conn = _StubConn(session_tenant=T_A)
                with conn.cursor() as cur:
                    with self.assertRaises(ValueError):
                        reassess_mod._approved_people(
                            cur, tenant_id=bad_tid, traces=[], count=0
                        )
                self.assertEqual(conn.log, [])

            with self.subTest(fn="reassess_notice", case=label):
                conn = _StubConn(session_tenant=T_A)
                with self.assertRaises(ValueError):
                    reassess_mod.reassess_notice(
                        conn,
                        tenant_id=bad_tid,
                        card_id=CARD_1,
                        notice_id=NOTICE_1,
                        entities=["space-1"],
                        now=NOW,
                    )
                self.assertEqual(conn.log, [])

        # _approved_people enforces assert_session_tenant even on empty traces and non-empty traces.
        for traces, count in (([], 0), ([{"reason_refs": [REF_1], "reason_count": 1}], 1)):
            conn_mismatch = _StubConn(session_tenant=T_B)
            with conn_mismatch.cursor() as cur:
                with self.assertRaisesRegex(ValueError, "different campus"):
                    reassess_mod._approved_people(
                        cur, tenant_id=T_A, traces=traces, count=count
                    )
            self.assertEqual(
                [q for _, q, _ in conn_mismatch.log], ["SELECT spine.current_tenant()"]
            )

        # reassess_notice: tenancy-first before card_id / notice_id / criteria_version checks.
        conn_unset = _StubConn(session_tenant=None)
        with self.assertRaisesRegex(ValueError, "app.tenant_id"):
            reassess_mod.reassess_notice(
                conn_unset,
                tenant_id=T_A,
                card_id="bad-card",
                notice_id="bad-notice",
                entities=["space-1"],
                now=NOW,
                criteria_version=_EvilCriteriaStr("criteria/v1"),
            )
        self.assertEqual(
            [q for _, q, _ in conn_unset.log], ["SELECT spine.current_tenant()"]
        )

    def test_3320_locking_rejects_evil_tenant_and_secondary_uuids(self):
        for label, bad_tid in self._evil_tenants():
            with self.subTest(case=label):
                conn = _StubConn(session_tenant=T_A)
                with conn.cursor() as cur:
                    with self.assertRaises(ValueError):
                        locking_mod.lock_notice_parent(
                            cur, tenant_id=bad_tid, notice_id=NOTICE_1
                        )
                self.assertEqual(conn.log, [])

        # Tenancy-first before notice_id validation.
        conn_bad_sess = _StubConn(session_tenant=T_B)
        with conn_bad_sess.cursor() as cur:
            with self.assertRaisesRegex(ValueError, "different campus"):
                locking_mod.lock_notice_parent(
                    cur, tenant_id=T_A, notice_id="not-a-uuid"
                )
        self.assertEqual(
            [q for _, q, _ in conn_bad_sess.log], ["SELECT spine.current_tenant()"]
        )

        # Secondary notice_id urn:uuid: / EvilNoticeStr rejected BEFORE spine.notices query.
        for bad_nid in (f"urn:uuid:{NOTICE_1}", _EvilNoticeStr(NOTICE_1, NOTICE_2), _EvilUUID(NOTICE_1, NOTICE_2)):
            conn = _StubConn(session_tenant=T_A)
            with conn.cursor() as cur:
                with self.assertRaises(ValueError):
                    locking_mod.lock_notice_parent(cur, tenant_id=T_A, notice_id=bad_nid)
            self.assertEqual([q for _, q, _ in conn.log], ["SELECT spine.current_tenant()"])

    def test_3320_owed_rejects_evil_tenant_and_enforces_tenancy_first(self):
        for label, bad_tid in self._evil_tenants():
            with self.subTest(fn="resolve_holder", case=label):
                conn = _StubConn(session_tenant=T_A)
                with conn.cursor() as cur:
                    with self.assertRaises(ValueError):
                        owed_mod.resolve_holder(cur, tenant_id=bad_tid, notice_id=NOTICE_1)
                self.assertEqual(conn.log, [])

            with self.subTest(fn="hold", case=label):
                conn = _StubConn(session_tenant=T_A, tx_status_name="INTRANS")
                with conn.cursor() as cur:
                    with self.assertRaises(ValueError):
                        owed_mod.hold(
                            conn,
                            cur,
                            tenant_id=bad_tid,
                            task_id=TASK_1,
                            notice_id=NOTICE_1,
                        )
                self.assertEqual(conn.log, [])

            with self.subTest(fn="hold_unheld", case=label):
                conn = _StubConn(session_tenant=T_A)
                with self.assertRaises(ValueError):
                    owed_mod.hold_unheld(conn, tenant_id=bad_tid, notice_id=NOTICE_1)
                self.assertEqual(conn.log, [])

        # Tenancy-first on resolve_holder, hold, hold_unheld before secondary UUIDs.
        for fn_name in ("resolve_holder", "hold", "hold_unheld"):
            with self.subTest(tenancy_first=fn_name):
                conn = _StubConn(
                    session_tenant=T_B,
                    tx_status_name="INTRANS" if fn_name == "hold" else "IDLE",
                )
                with self.assertRaisesRegex(ValueError, "different campus"):
                    if fn_name == "resolve_holder":
                        with conn.cursor() as cur:
                            owed_mod.resolve_holder(
                                cur, tenant_id=T_A, notice_id="not-a-uuid"
                            )
                    elif fn_name == "hold":
                        with conn.cursor() as cur:
                            owed_mod.hold(
                                conn,
                                cur,
                                tenant_id=T_A,
                                task_id="bad-task",
                                notice_id="bad-notice",
                                from_holding="bad-holding",
                            )
                    else:
                        owed_mod.hold_unheld(
                            conn, tenant_id=T_A, notice_id="bad-notice"
                        )
                self.assertEqual(
                    [q for _, q, _ in conn.log], ["SELECT spine.current_tenant()"]
                )

        # Secondary UUIDs rejected BEFORE domain SQL in hold / resolve_holder / hold_unheld.
        conn_h = _StubConn(session_tenant=T_A, tx_status_name="INTRANS")
        with conn_h.cursor() as cur:
            with self.assertRaises(ValueError):
                owed_mod.hold(
                    conn_h,
                    cur,
                    tenant_id=T_A,
                    task_id=f"urn:uuid:{TASK_1}",
                    notice_id=NOTICE_1,
                )
        self.assertEqual([q for _, q, _ in conn_h.log], ["SELECT spine.current_tenant()"])

        conn_fh = _StubConn(session_tenant=T_A, tx_status_name="INTRANS")
        with conn_fh.cursor() as cur:
            with self.assertRaises(ValueError):
                owed_mod.hold(
                    conn_fh,
                    cur,
                    tenant_id=T_A,
                    task_id=TASK_1,
                    notice_id=NOTICE_1,
                    from_holding=f"urn:uuid:{HOLDING_1}",
                )
        self.assertEqual([q for _, q, _ in conn_fh.log], ["SELECT spine.current_tenant()"])


class TestIssue3321WireTransportNoTickDrops(unittest.TestCase):
    """#3321: None of the 4 former r.tick() sites drop buffered/kernel-buffered 201+sid."""

    def _exchange_staged(
        self,
        pre_chunks: list[bytes],
        post_deadline_chunk: bytes,
        *,
        close_after_post: bool = False,
    ):
        client_sock, peer_sock = socket.socketpair()
        self.addCleanup(client_sock.close)
        self.addCleanup(peer_sock.close)

        deadline = 1000.0
        clock = _ManualClock(deadline - 0.5)
        trigger = len(pre_chunks)

        def after_recv(count: int, _data: bytes) -> None:
            if count < trigger:
                peer_sock.sendall(pre_chunks[count])
            elif count == trigger:
                if post_deadline_chunk:
                    peer_sock.sendall(post_deadline_chunk)
                if close_after_post:
                    peer_sock.shutdown(socket.SHUT_WR)
                clock.now = deadline + 0.01

        staged = _StagedSocket(client_sock, on_after_recv=after_recv)
        peer_sock.sendall(pre_chunks[0])

        real_reader = wt._Reader
        with (
            mock.patch.object(wt, "_remaining", lambda d: d - clock()),
            mock.patch.object(wt, "_Reader", lambda s, d: real_reader(s, d, clock=clock)),
        ):
            conn = wt.Connection(staged, deadline)
            adapter = _SocketPairSms(conn)
            open_send = adapter.open_send(endpoint=TO, body=BODY_TEXT, client_ref="ref-3321")
            return open_send.send()

    def test_3321_site1_head_parse_after_deadline_drains_buffered_201_sid(self):
        body = f'{{"sid":"{SID_A}","status":"queued"}}'.encode("ascii")
        head = (
            b"HTTP/1.1 201 Created\r\nContent-Type: application/json\r\n"
            b"X-H1: a\r\nX-H2: b\r\n"
            + f"Content-Length: {len(body)}\r\nConnection: close\r\n\r\n".encode("ascii")
        )
        # Complete head arrived before deadline, clock crossed deadline before _head finishes,
        # body is already waiting in kernel buffer.
        self.assertEqual(self._exchange_staged([head], body), SID_A)
        # Empty kernel buffer after head at deadline still fails closed as DEADLINE.
        with self.assertRaises(SendAmbiguous) as caught:
            self._exchange_staged([head], b"")
        self.assertEqual(str(caught.exception), wt.DEADLINE)

    def test_3321_site2_after_100_continue_at_deadline_drains_buffered_201_sid(self):
        body = f'{{"sid":"{SID_A}","status":"queued"}}'.encode("ascii")
        interim = b"HTTP/1.1 100 Continue\r\n\r\n"
        final = (
            b"HTTP/1.1 201 Created\r\nContent-Type: application/json\r\n"
            + f"Content-Length: {len(body)}\r\nConnection: close\r\n\r\n".encode("ascii")
            + body
        )
        # Case A: 201 already sitting in kernel buffer right after 100 Continue.
        self.assertEqual(self._exchange_staged([interim], final), SID_A)
        # Case B: both 100 Continue AND complete 201 arrived in same recv just as clock expired.
        self.assertEqual(self._exchange_staged([interim + final], b""), SID_A)
        # Case C: nothing after 100 Continue at deadline still raises DEADLINE.
        with self.assertRaises(SendAmbiguous) as caught:
            self._exchange_staged([interim], b"")
        self.assertEqual(str(caught.exception), wt.DEADLINE)

    def test_3321_site3_chunked_between_chunks_at_deadline_drains_buffered_201_sid(self):
        body = f'{{"sid":"{SID_A}","status":"queued"}}'.encode("ascii")
        p1, p2 = body[:10], body[10:]
        head = b"HTTP/1.1 201 Created\r\nTransfer-Encoding: chunked\r\n\r\n"
        c1 = f"{len(p1):x}\r\n".encode("ascii") + p1 + b"\r\n"
        c2 = f"{len(p2):x}\r\n".encode("ascii") + p2 + b"\r\n0\r\n\r\n"
        # Clock expires right after chunk 1 arrives while chunk 2 + terminator sit in kernel buffer.
        self.assertEqual(self._exchange_staged([head, c1], c2), SID_A)
        # Both chunks already in r.buf when clock crosses deadline right after recv.
        self.assertEqual(self._exchange_staged([head, c1 + c2], b""), SID_A)
        # Missing chunk 2 at deadline still fails closed as DEADLINE.
        with self.assertRaises(SendAmbiguous) as caught:
            self._exchange_staged([head, c1], b"")
        self.assertEqual(str(caught.exception), wt.DEADLINE)

    def test_3321_site4_trailers_at_deadline_drains_buffered_201_sid(self):
        body = f'{{"sid":"{SID_A}","status":"queued"}}'.encode("ascii")
        head = b"HTTP/1.1 201 Created\r\nTransfer-Encoding: chunked\r\n\r\n"
        chunk_and_zero = f"{len(body):x}\r\n".encode("ascii") + body + b"\r\n0\r\n"
        trailer_1 = b"X-Trailer-1: ok\r\n"
        trailer_end = b"X-Trailer-2: done\r\n\r\n"
        # Clock expires right after trailer 1 arrives while trailer 2 + empty line are in kernel buffer.
        self.assertEqual(
            self._exchange_staged([head, chunk_and_zero, trailer_1], trailer_end), SID_A
        )
        # Trailer + terminating empty line already in r.buf when clock crosses deadline.
        self.assertEqual(
            self._exchange_staged([head, chunk_and_zero, trailer_1 + trailer_end], b""),
            SID_A,
        )
        # Incomplete trailers at deadline still fail closed as DEADLINE.
        with self.assertRaises(SendAmbiguous) as caught:
            self._exchange_staged([head, chunk_and_zero, trailer_1], b"")
        self.assertEqual(str(caught.exception), wt.DEADLINE)


class TestIssue3322TemplatesReadSnapshot(unittest.TestCase):
    """#3322: _read_snapshot prevents autocommit=False leaks and torn autocommit=True reads."""

    def _ratified_select_responses(self):
        return [
            ("FROM spine.releases r WHERE r.kind = 'notice_templates'", ("notice-templates/v1",)),
            ("FROM spine.notice_templates", ("ordinary.routine", ["campus", "place"])),
            ("FROM spine.tenants", ("Meridian College",)),
            ("FROM graph.releases", ("meridian-graph/v1",)),
            ("FROM graph.nodes", ("North Hall",)),
        ]

    def test_3322_autocommit_false_idle_returns_idle_on_success_and_refusals(self):
        # 1. release_in_force
        conn = _StubConn(
            autocommit=False,
            tx_status_name="IDLE",
            responses=[("FROM spine.releases", ("notice-templates/v1",))],
        )
        self.assertEqual(templates_mod.release_in_force(conn), "notice-templates/v1")
        self.assertEqual(conn.info.transaction_status, _tx_status("IDLE"))
        self.assertEqual(conn.tx_started, 1)
        self.assertTrue(
            any("REPEATABLE READ, READ ONLY" in q for _, q, _ in conn.log)
        )

        # 2. select_and_fill (success)
        conn_sf = _StubConn(
            autocommit=False,
            tx_status_name="IDLE",
            responses=self._ratified_select_responses(),
        )
        sel = templates_mod.select_and_fill(
            conn_sf,
            tenant_id=T_A,
            entities=["space-1"],
            urgency="routine",
            harm_correction=False,
        )
        self.assertEqual(sel.template_id, "ordinary.routine")
        self.assertEqual(conn_sf.info.transaction_status, _tx_status("IDLE"))
        self.assertEqual(conn_sf.tx_started, 1)  # ONE single tx, no nested savepoints!

        # 3. select_and_fill (NoLawfulTemplate refusal) -> IDLE -> IDLE
        conn_nolaw = _StubConn(autocommit=False, tx_status_name="IDLE", responses=[])
        with self.assertRaises(templates_mod.NoLawfulTemplate):
            templates_mod.select_and_fill(
                conn_nolaw,
                tenant_id=T_A,
                entities=["space-1"],
                urgency="routine",
                harm_correction=False,
            )
        self.assertEqual(conn_nolaw.info.transaction_status, _tx_status("IDLE"))
        self.assertEqual(conn_nolaw.tx_started, 1)
        self.assertEqual(conn_nolaw.tx_rolled_back, 1)

        # 4. render_body (success + UnratifiedTemplate + NoLawfulTemplate + ValueError) -> IDLE
        for label, row, expected_exc in (
            (
                "success",
                (
                    "notice-templates/v1",
                    "ordinary.routine",
                    {"campus": "Meridian College"},
                    None,
                    "All clear — {campus}.",
                    templates_mod.RATIFIED,
                ),
                None,
            ),
            (
                "unratified",
                (
                    "notice-templates/v0",
                    "ordinary.routine",
                    {"campus": "Meridian College"},
                    None,
                    "All clear — {campus}.",
                    templates_mod.CANDIDATE,
                ),
                templates_mod.UnratifiedTemplate,
            ),
            (
                "no_selection",
                (None, None, None, None, None, None),
                templates_mod.NoLawfulTemplate,
            ),
            ("missing_notice", None, ValueError),
        ):
            with self.subTest(render_body_case=label):
                conn_rb = _StubConn(
                    autocommit=False,
                    tx_status_name="IDLE",
                    responses=[("FROM spine.notices n", row)],
                )
                if expected_exc is None:
                    self.assertEqual(
                        templates_mod.render_body(
                            conn_rb, tenant_id=T_A, notice_id=NOTICE_1
                        ),
                        "All clear — Meridian College.",
                    )
                else:
                    with self.assertRaises(expected_exc):
                        templates_mod.render_body(
                            conn_rb, tenant_id=T_A, notice_id=NOTICE_1
                        )
                self.assertEqual(conn_rb.info.transaction_status, _tx_status("IDLE"))
                self.assertEqual(conn_rb.tx_started, 1)

    def test_3322_select_and_fill_wraps_autocommit_true_in_single_repeatable_read_tx(self):
        conn = _StubConn(
            autocommit=True,
            tx_status_name="IDLE",
            responses=self._ratified_select_responses(),
        )
        sel = templates_mod.select_and_fill(
            conn,
            tenant_id=T_A,
            entities=["space-1"],
            urgency="routine",
            harm_correction=False,
        )
        self.assertEqual(sel.slots, {"campus": "Meridian College", "place": "North Hall"})
        self.assertEqual(conn.tx_started, 1)
        self.assertEqual(conn.tx_committed, 1)
        self.assertEqual(conn.info.transaction_status, _tx_status("IDLE"))
        # Every single SQL statement inside select_and_fill ran inside that ONE transaction.
        self.assertTrue(all(in_tx for in_tx, _, _ in conn.log), conn.log)
        self.assertTrue(
            any("REPEATABLE READ, READ ONLY" in q for _, q, _ in conn.log)
        )

    def test_3322_preserves_caller_owned_intrans(self):
        for name in ("release_in_force", "select_and_fill", "render_body"):
            with self.subTest(fn=name):
                responses = (
                    self._ratified_select_responses()
                    if name != "render_body"
                    else [
                        (
                            "FROM spine.notices n",
                            (
                                "notice-templates/v1",
                                "ordinary.routine",
                                {"campus": "Meridian College"},
                                None,
                                "Update — {campus}.",
                                templates_mod.RATIFIED,
                            ),
                        )
                    ]
                )
                conn = _StubConn(
                    autocommit=False,
                    tx_status_name="INTRANS",
                    responses=responses,
                )
                if name == "release_in_force":
                    templates_mod.release_in_force(conn)
                elif name == "select_and_fill":
                    templates_mod.select_and_fill(
                        conn,
                        tenant_id=T_A,
                        entities=["space-1"],
                        urgency="routine",
                        harm_correction=False,
                    )
                else:
                    templates_mod.render_body(conn, tenant_id=T_A, notice_id=NOTICE_1)
                self.assertEqual(conn.tx_started, 0)
                self.assertEqual(conn.info.transaction_status, _tx_status("INTRANS"))
                self.assertFalse(any("SET TRANSACTION" in q for _, q, _ in conn.log))

    def test_3322_fails_closed_on_inerror_active_unknown_closed_broken(self):
        bad_states = (
            ("INERROR", dict(tx_status_name="INERROR")),
            ("ACTIVE", dict(tx_status_name="ACTIVE")),
            ("UNKNOWN", dict(tx_status_name="UNKNOWN")),
            ("closed", dict(closed=True)),
            ("broken", dict(broken=True)),
        )
        for label, kwargs in bad_states:
            for fn_name in ("release_in_force", "select_and_fill", "render_body"):
                with self.subTest(state=label, fn=fn_name):
                    conn = _StubConn(**kwargs)
                    with self.assertRaises(RuntimeError):
                        if fn_name == "release_in_force":
                            templates_mod.release_in_force(conn)
                        elif fn_name == "select_and_fill":
                            templates_mod.select_and_fill(
                                conn,
                                tenant_id=T_A,
                                entities=["space-1"],
                                urgency="routine",
                                harm_correction=False,
                            )
                        else:
                            templates_mod.render_body(
                                conn, tenant_id=T_A, notice_id=NOTICE_1
                            )
                    self.assertEqual(conn.log, [])

    def test_3322_magicmock_connection_stays_safe(self):
        mock_conn = mock.MagicMock()
        mock_cur = mock_conn.cursor.return_value.__enter__.return_value
        mock_cur.fetchone.return_value = ("notice-templates/v1",)
        self.assertEqual(templates_mod.release_in_force(mock_conn), "notice-templates/v1")


class TestIssue3323SubclassSmuggling(unittest.TestCase):
    """#3323: Reject str/UUID/dict subclass smuggling in reassess, people, owed, templates."""

    def test_3323_reassess_rejects_evil_criteria_str_before_assess(self):
        conn = _StubConn(session_tenant=T_A)
        evil_cv = _EvilCriteriaStr("criteria/v2-evil")
        with mock.patch.object(reassess_mod, "_assess") as assess_spy:
            with self.assertRaises(ValueError):
                reassess_mod.reassess_notice(
                    conn,
                    tenant_id=T_A,
                    card_id=CARD_1,
                    notice_id=NOTICE_1,
                    entities=["space-1"],
                    now=NOW,
                    criteria_version=evil_cv,
                )
        assess_spy.assert_not_called()
        self.assertEqual([q for _, q, _ in conn.log], ["SELECT spine.current_tenant()"])

    def test_3323_seal_assessment_rejects_evil_criteria_str_before_tx(self):
        aud = people_mod.Audience(
            tenant_id=T_A,
            card_id=CARD_1,
            release_id="graph/v1",
            ontology_release="ontology/v1",
            freshness_threshold_seconds=3600,
            recipients=(),
            people=(),
            rules_applied=(),
            thresholds={"depth_bound": 2, "doubt_expansion": {"doubt": False}},
        )
        conn = _StubConn(session_tenant=T_A)
        with self.assertRaises(ValueError):
            people_mod.seal_assessment(
                conn,
                audience=aud,
                criteria_version=_EvilCriteriaStr("criteria/v1"),
                registry_thresholds={
                    "magnitude_seeds": people_mod.NO_MAGNITUDE_SEEDS,
                    "doubt_expansion_ceiling": people_mod.NO_DOUBT_EXPANSION_CEILING,
                },
            )
        self.assertEqual(conn.tx_started, 0)
        self.assertEqual(conn.log, [])

    def test_3323_reassess_rejects_evil_notice_str_and_uuid_and_canonicalizes_staging(self):
        for bad_nid in (
            _EvilNoticeStr(NOTICE_1, NOTICE_2),
            _EvilUUID(NOTICE_1, NOTICE_2),
            f"urn:uuid:{NOTICE_1}",
        ):
            with self.subTest(bad_notice=type(bad_nid).__name__):
                conn = _StubConn(session_tenant=T_A)
                with self.assertRaises(ValueError):
                    reassess_mod.reassess_notice(
                        conn,
                        tenant_id=T_A,
                        card_id=CARD_1,
                        notice_id=bad_nid,
                        entities=["space-1"],
                        now=NOW,
                    )
                self.assertEqual(
                    [q for _, q, _ in conn.log], ["SELECT spine.current_tenant()"]
                )

        # Valid uppercase notice_id binds canonical lowercase NOTICE_1 in BOTH SQL and event_staging!
        snap_digest = b"\xaa" * 32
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
                ("SELECT card_id, audience_idx, harm_correction FROM spine.notices", (CARD_1, 0, False)),
                ("SELECT base, protect FROM spine.cards", ("triaged", "open")),
                (
                    "SELECT card_id, audience_idx, harm_correction, state, approval_id",
                    (CARD_1, 0, False, "approved", APPROVAL_1),
                ),
            ],
        )
        with (
            mock.patch.object(
                reassess_mod,
                "snapshot_commitment",
                return_value=snap_digest,
            ),
            mock.patch.object(
                reassess_mod,
                "_assess",
                return_value={
                    "snapshot_id": SNAP_1,
                    "recipient_count": 0,
                    "audience": SimpleNamespace(people=()),
                },
            ),
            mock.patch.object(reassess_mod, "complete_protect"),
        ):
            out = reassess_mod.reassess_notice(
                conn,
                tenant_id=T_A.upper(),
                card_id=CARD_1.upper(),
                notice_id=NOTICE_1.upper(),
                entities=["space-1"],
                now=NOW,
                criteria_version="criteria/v2",
            )
        self.assertEqual(out["classification"], "invalidated")
        update_params = [p for _, q, p in conn.log if "UPDATE spine.notices" in q][0]
        self.assertEqual(update_params[0], T_A)
        self.assertEqual(update_params[1], NOTICE_1)
        staging_params = [p for _, q, p in conn.log if "INTO spine.event_staging" in q][0]
        self.assertEqual(staging_params[0], T_A)
        self.assertEqual(staging_params[1], CARD_1)
        payload = json.loads(staging_params[2])
        self.assertEqual(payload["notice_id"], NOTICE_1)

    def test_3323_owed_ack_window_defeats_flip_and_drop_urgency_subclasses(self):
        conn = _StubConn(session_tenant=T_A)
        with conn.cursor() as cur:
            for bad_urgency in (_FlipUrgencyStr(), _DropUrgencyStr(), 123):
                with self.subTest(urgency=type(bad_urgency).__name__):
                    got = owed_mod.ack_window(
                        conn,
                        cur,
                        tenant_id=T_A,
                        owner_ref="seat-duty",
                        urgency=bad_urgency,
                    )
                    self.assertEqual(got, (owed_mod._FALLBACK_MINUTES, "ungoverned", None))
        # Zero DB queries executed on subclass/non-str urgencies.
        self.assertEqual(conn.log, [])

    def test_3323_templates_slot_map_rejects_evil_dict_mixed_keys_and_str_subclasses(self):
        evil = _EvilSlotsDict(campus="Meridian College")
        bad_cases = (
            ("EvilSlotsDict subclass", evil),
            ("mixed key types (int + str with bad values)", {1: 2, "campus": 3}),
            ("non-str key", {1: "Meridian College"}),
            ("str subclass key", {_StrSub("campus"): "Meridian College"}),
            ("str subclass value", {"campus": _StrSub("Meridian College")}),
        )
        for label, slots in bad_cases:
            with self.subTest(case=label):
                with self.assertRaises(templates_mod.NoLawfulTemplate) as caught:
                    templates_mod._slot_map(NOTICE_1, slots)
                self.assertIn(NOTICE_1, str(caught.exception))

        # render_body also refuses EvilSlotsDict via _slot_map (never substituting evil value).
        conn = _StubConn(
            session_tenant=T_A,
            responses=[
                (
                    "FROM spine.notices n",
                    (
                        "notice-templates/v1",
                        "ordinary.routine",
                        evil,
                        None,
                        "All clear — {campus}.",
                        templates_mod.RATIFIED,
                    ),
                )
            ],
        )
        with self.assertRaises(templates_mod.NoLawfulTemplate):
            templates_mod.render_body(conn, tenant_id=T_A, notice_id=NOTICE_1)

        # Valid dict is materialized into a fresh plain dict copy.
        src = {"campus": "Meridian College"}
        out = templates_mod._slot_map(NOTICE_1, src)
        self.assertIs(type(out), dict)
        self.assertIsNot(out, src)
        src["campus"] = "Mutated"
        self.assertEqual(out["campus"], "Meridian College")


class TestIssue3324OwedHoldInvariants(unittest.TestCase):
    """#3324: owed.hold() refuses missing notice, scopes _INSERT to notice_id & open task, raises on no RETURNING."""

    def test_3324_hold_refuses_missing_notice_loudly(self):
        conn = _StubConn(
            session_tenant=T_A,
            tx_status_name="INTRANS",
            responses=[("SELECT owner_ref, urgency FROM spine.notices", None)],
        )
        with conn.cursor() as cur:
            with self.assertRaisesRegex(ValueError, NOTICE_1):
                owed_mod.hold(
                    conn, cur, tenant_id=T_A, task_id=TASK_1, notice_id=NOTICE_1
                )
        # Never falls back to resolve_holder or _INSERT.
        self.assertFalse(any("INSERT INTO spine.last_inch_holders" in q for _, q, _ in conn.log))
        self.assertFalse(any("spine.oncall_contacts" in q for _, q, _ in conn.log))

    def test_3324_hold_insert_scopes_notice_id_and_unresolved_and_raises_on_empty_returning(self):
        self.assertIn("t.notice_id = %(n)s", owed_mod._INSERT)
        self.assertIn("t.resolved_at IS NULL", owed_mod._INSERT)

        conn = _StubConn(
            session_tenant=T_A,
            tx_status_name="INTRANS",
            responses=[
                ("SELECT owner_ref, urgency FROM spine.notices", ("ops-lead", "urgent")),
                ("WITH seat AS", ("ops-lead", "notice_owner")),
                ("INSERT INTO spine.last_inch_holders", None),
            ],
        )
        with (
            mock.patch.object(
                owed_mod, "ack_window", return_value=(15, "policy", "pol-1")
            ),
            conn.cursor() as cur,
        ):
            with self.assertRaises(ValueError):
                owed_mod.hold(
                    conn, cur, tenant_id=T_A, task_id=TASK_1, notice_id=NOTICE_1
                )
        insert_calls = [
            (q, p) for _, q, p in conn.log if "INSERT INTO spine.last_inch_holders" in q
        ]
        self.assertEqual(len(insert_calls), 1)
        self.assertEqual(insert_calls[0][1]["n"], NOTICE_1)
        self.assertEqual(insert_calls[0][1]["task"], TASK_1)
        self.assertEqual(insert_calls[0][1]["t"], T_A)

    def test_3324_hold_succeeds_and_returns_holding_dict_when_returning_row(self):
        deadline_dt = NOW + timedelta(minutes=15)
        conn = _StubConn(
            session_tenant=T_A,
            tx_status_name="INTRANS",
            responses=[
                ("SELECT owner_ref, urgency FROM spine.notices", ("ops-lead", "urgent")),
                ("WITH seat AS", ("ops-lead", "notice_owner")),
                (
                    "INSERT INTO spine.last_inch_holders",
                    (HOLDING_1, "ops-lead", "notice_owner", 15, deadline_dt),
                ),
            ],
        )
        with (
            mock.patch.object(
                owed_mod, "ack_window", return_value=(15, "policy", "pol-1")
            ),
            conn.cursor() as cur,
        ):
            got = owed_mod.hold(
                conn,
                cur,
                tenant_id=T_A.upper(),
                task_id=TASK_1.upper(),
                notice_id=NOTICE_1.upper(),
            )
        self.assertEqual(
            got,
            {
                "holding_id": HOLDING_1,
                "holder": "ops-lead",
                "basis": "notice_owner",
                "ack_window_minutes": 15,
                "ack_deadline": deadline_dt.isoformat(),
            },
        )


if __name__ == "__main__":
    unittest.main()
