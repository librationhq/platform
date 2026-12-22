"""Batch 56B fail-first zero-DB unit tests for #3563, #3564, #3565, #3566, #3567, #3569.

Drives all six post-#3384 defects through public entry points (zero database,
zero sleeps, fictional data only):
  - #3563 [P1] (`notify/owed.py`):
      Dead-connection fail-closed (`closed`/`broken`) and fatal DB error
      re-raise (`OperationalError`/`InterfaceError`/dead-conn `RuntimeError`)
      in `ack_window()` and `hold_unheld()`; no `IDLE -> INTRANS` leak in
      `hold_unheld()` on `autocommit=False` + tenancy-first preservation;
      `ack_window()` fallback guards for uninitialized `UUID`, `HostileRepr`,
      mixed-type `policy_list`, and hostile `dict` subclasses; `_INSERT`
      guards `from_holding` to same `(tenant_id, task_id)` and `ended_at IS NOT NULL`.
  - #3564 [P1] (`notify/templates.py`):
      `_slot_map()` type-name-only refusal (no `HostileRepr` crash, no PII echo);
      `select_and_fill()` exact `urgency`/`harm_correction` checks without echo;
      `_place()` single-index `_FlipList` protection + exact `str` without echo;
      immutable `RESOLVERS` (`MappingProxyType`); `render_body()` exact `str`
      `authority`/`body` checks and dangling `LEFT JOIN` -> `NoLawfulTemplate`.
  - #3565 [P1] (`notify/reassess.py`):
      `reassess_notice()` rejects hybrid `ride_back` approvals, missing or
      mismatched `snapshot_digest`, and invalid `previous_count` across both
      criteria-change and same-criteria branches; `_candidate_people()` defeats
      metaclass `__eq__` container spoofs and non-dict `assessed`.
  - #3566 [P1] (`notify/templates.py`):
      `_read_snapshot()` fails closed on non-bool `closed`/`broken` (`1`,
      hostile), `info is None`, raw-int/metaclass `tx_status`, and hostile
      `autocommit`, while wrapping `autocommit=False`/`0` on `IDLE` cleanly and
      keeping `MagicMock` safe.
  - #3567 [P1] (`notify/locking.py`):
      `lock_notice_parent()` inspects `cur.connection` and fails closed with
      `RuntimeError` on `closed`/`broken`/`info is None`/`INERROR`/`ACTIVE`/
      `UNKNOWN`/`IDLE` (`autocommit=True` or `False`) and spoofed status,
      while allowing active `INTRANS` transactions and offline stub cursors.
  - #3569 [P2] (`notify/wire_transport.py`):
      `connect()` validates exact `port` (`1..65535`) and finite positive
      bounded `connect_seconds`/`total_seconds` before opening any socket;
      `Connection.exchange()` / `exchange()` validate exact `bytes` request
      (`NotSent(NOT_BUILT)`) and map pre-`sendall` `settimeout()` `OSError` to
      `NotSent(NOT_REACHED)` rather than `Unknown(WRITE_FAILED)`.
"""
from __future__ import annotations

import contextlib
import pathlib
import socket
import sys
import types
import unittest
import uuid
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
from packages.spine.notify.wire_transport import connect as open_wire  # noqa: E402
from packages.spine.tests.test_pii import _asm  # noqa: E402

T_A = "00000000-0000-4000-8000-000000005601"
T_B = "00000000-0000-4000-8000-000000005602"
CARD_1 = "00000000-0000-4000-8000-000000005611"
NOTICE_1 = "00000000-0000-4000-8000-000000005621"
TASK_1 = "00000000-0000-4000-8000-000000005631"
HOLDING_1 = "00000000-0000-4000-8000-000000005641"
SNAP_1 = "00000000-0000-4000-8000-000000005651"
APPROVAL_1 = "00000000-0000-4000-8000-000000005661"
NOW = datetime(2026, 8, 16, 12, 0, tzinfo=timezone.utc)
SECRET_PII = _asm("fictional.member", "@", "notexample", ".edu")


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


class _BytesSub(bytes):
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


class _ConnCursor:
    def __init__(self, conn: "_StubConn", *, expose_connection: bool = True):
        self._conn = conn
        if expose_connection:
            self.connection = conn
        self._one = None
        self._many: list = []
        self.rowcount = 1
        self.closed = False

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
        responses: list[tuple[str, object]] | None = None,
        on_tenant_query=None,
    ):
        self.session_tenant = session_tenant
        self.autocommit = autocommit
        self._tx_status = tx_status
        self._info_override = info_override
        self.closed = closed
        self.broken = broken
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
        return _ConnCursor(self)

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
            self._tx_status = TransactionStatus.IDLE if not prev_in_tx else prev_status
            self.in_tx = prev_in_tx
            raise
        else:
            self.tx_committed += 1
            self._tx_status = TransactionStatus.IDLE if not prev_in_tx else prev_status
            self.in_tx = prev_in_tx


class TestIssue3563OwedHardening(unittest.TestCase):
    """#3563: owed.py dead-conn fail-closed, hold_unheld INTRANS leak, ack_window guards, from_holding SQL."""

    def test_3563_ack_window_fails_closed_on_dead_broken_and_reraises_fatal_db_errors(self):
        for label, kwargs in (
            ("closed=True", dict(closed=True)),
            ("closed=1", dict(closed=1)),
            ("broken=True", dict(broken=True)),
            ("broken=1", dict(broken=1)),
            ("closed=HostileBool", dict(closed=_HostileBool())),
            ("INERROR", dict(tx_status=TransactionStatus.INERROR)),
            ("UNKNOWN", dict(tx_status=TransactionStatus.UNKNOWN)),
        ):
            with self.subTest(case=label):
                conn = _StubConn(**kwargs)
                with conn.cursor() as cur:
                    with self.assertRaises(RuntimeError):
                        owed_mod.ack_window(
                            conn, cur, tenant_id=T_A, owner_ref="seat-duty", urgency="urgent"
                        )
                self.assertEqual(conn.log, [])

        # OperationalError / InterfaceError during graph read must NOT be swallowed into fallback.
        for exc_cls in (psycopg.OperationalError, psycopg.InterfaceError):
            with self.subTest(fatal_exc=exc_cls.__name__):
                conn = _StubConn(autocommit=True)
                with (
                    mock.patch.object(
                        owed_mod, "_release_in_force", side_effect=exc_cls("db outage")
                    ),
                    conn.cursor() as cur,
                ):
                    with self.assertRaises(exc_cls):
                        owed_mod.ack_window(
                            conn, cur, tenant_id=T_A, owner_ref="seat-duty", urgency="urgent"
                        )

        # Mid-query connection death (broken flips True) re-raises instead of swallowing.
        conn_mid = _StubConn(autocommit=True)

        def _kill_and_fail(*_args, **_kwargs):
            conn_mid.broken = True
            raise RuntimeError("socket dropped")

        with (
            mock.patch.object(owed_mod, "_release_in_force", side_effect=_kill_and_fail),
            conn_mid.cursor() as cur,
        ):
            with self.assertRaises(RuntimeError):
                owed_mod.ack_window(
                    conn_mid, cur, tenant_id=T_A, owner_ref="seat-duty", urgency="urgent"
                )

        # Control: non-fatal graph read error on healthy connection still falls back cleanly.
        conn_ok = _StubConn(autocommit=True)
        with (
            mock.patch.object(
                owed_mod, "_release_in_force", side_effect=ValueError("no graph release")
            ),
            conn_ok.cursor() as cur,
            self.assertLogs("packages.spine.notify.owed", "WARNING"),
        ):
            got = owed_mod.ack_window(
                conn_ok, cur, tenant_id=T_A, owner_ref="seat-duty", urgency="urgent"
            )
        self.assertEqual(got, (owed_mod._FALLBACK_MINUTES, "ungoverned", None))

    def test_3563_hold_unheld_fails_closed_on_dead_broken_and_reraises_fatal_db_errors(self):
        for label, kwargs in (
            ("closed=True", dict(closed=True)),
            ("closed=1", dict(closed=1)),
            ("broken=True", dict(broken=True)),
            ("broken=1", dict(broken=1)),
            ("INERROR", dict(tx_status=TransactionStatus.INERROR)),
            ("ACTIVE", dict(tx_status=TransactionStatus.ACTIVE)),
            ("UNKNOWN", dict(tx_status=TransactionStatus.UNKNOWN)),
            ("info=None", dict(info_override=None)),
        ):
            with self.subTest(case=label):
                conn = _StubConn(**kwargs)
                with self.assertRaises(RuntimeError):
                    owed_mod.hold_unheld(conn, tenant_id=T_A, notice_id=NOTICE_1)
                self.assertEqual(conn.log, [])

        # OperationalError / InterfaceError during _UNHELD fetch must re-raise.
        for exc_cls in (psycopg.OperationalError, psycopg.InterfaceError):
            with self.subTest(stage="unheld_query", exc=exc_cls.__name__):
                def _boom(_q, _p, _cls=exc_cls):
                    raise _cls("connection lost")

                conn = _StubConn(
                    autocommit=True,
                    responses=[("FROM spine.restore_reach_tasks t", _boom)],
                )
                with self.assertRaises(exc_cls):
                    owed_mod.hold_unheld(conn, tenant_id=T_A, notice_id=NOTICE_1)

        # OperationalError / InterfaceError / dead-conn RuntimeError inside per-task loop must re-raise.
        for exc_cls in (psycopg.OperationalError, psycopg.InterfaceError):
            with self.subTest(stage="task_loop", exc=exc_cls.__name__):
                def _boom_lock(_q, _p, _cls=exc_cls):
                    raise _cls("connection lost mid-loop")

                conn = _StubConn(
                    autocommit=True,
                    responses=[
                        ("FROM spine.restore_reach_tasks t", [(TASK_1, NOTICE_1)]),
                        ("FOR NO KEY UPDATE", _boom_lock),
                    ],
                )
                with self.assertRaises(exc_cls):
                    owed_mod.hold_unheld(conn, tenant_id=T_A, notice_id=NOTICE_1)

    def test_3563_hold_unheld_prevents_intrans_leak_and_preserves_tenancy_first(self):
        # autocommit=False IDLE with invalid notice_id must NOT leak IDLE -> INTRANS.
        conn_non_ac = _StubConn(autocommit=False, tx_status=TransactionStatus.IDLE)
        with self.assertRaises(ValueError):
            owed_mod.hold_unheld(conn_non_ac, tenant_id=T_A, notice_id="not-a-uuid")
        self.assertIs(conn_non_ac.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(conn_non_ac.log, [])

        # autocommit=True INTRANS also refused before SQL.
        conn_intrans = _StubConn(autocommit=True, tx_status=TransactionStatus.INTRANS)
        with self.assertRaises(ValueError):
            owed_mod.hold_unheld(conn_intrans, tenant_id=T_A, notice_id=NOTICE_1)
        self.assertEqual(conn_intrans.log, [])

        # Tenancy-first preserved on autocommit=True IDLE: wrong/unset tenant raises before notice_id check.
        for sess_tid, pattern in ((T_B, "different campus"), (None, "app.tenant_id")):
            with self.subTest(session_tenant=sess_tid):
                conn = _StubConn(session_tenant=sess_tid, autocommit=True)
                with self.assertRaisesRegex(ValueError, pattern):
                    owed_mod.hold_unheld(conn, tenant_id=T_A, notice_id="not-a-uuid")
                self.assertEqual([q for _, q, _ in conn.log], ["SELECT spine.current_tenant()"])

    def test_3563_ack_window_guards_uninit_uuid_hostile_repr_mixed_policies_and_dict_subclass(self):
        fallback = (owed_mod._FALLBACK_MINUTES, "ungoverned", None)

        # Uninitialized/forged UUIDs (missing .int, int=-1, 1<<128, True) and HostileRepr
        # return fallback in ack_window() AND raise ValueError (not AttributeError/RuntimeError)
        # in hold_unheld() / hold() / resolve_holder().
        forged_neg = object.__new__(uuid.UUID)
        object.__setattr__(forged_neg, "int", -1)
        forged_hi = object.__new__(uuid.UUID)
        object.__setattr__(forged_hi, "int", 1 << 128)
        forged_bool = object.__new__(uuid.UUID)
        object.__setattr__(forged_bool, "int", True)
        forged_uninit = object.__new__(uuid.UUID)

        for label, bad_tid in (
            ("uninit UUID", forged_uninit),
            ("forged UUID int=-1", forged_neg),
            ("forged UUID int=1<<128", forged_hi),
            ("forged UUID int=True", forged_bool),
            ("HostileRepr", _HostileRepr()),
        ):
            with self.subTest(bad_tid=label):
                conn = _StubConn(autocommit=True)
                with conn.cursor() as cur:
                    got = owed_mod.ack_window(
                        conn, cur, tenant_id=bad_tid, owner_ref="seat-duty", urgency="urgent"
                    )
                self.assertEqual(got, fallback)
                self.assertEqual(conn.log, [])

                conn_hu = _StubConn(autocommit=True)
                with self.assertRaises(ValueError):
                    owed_mod.hold_unheld(conn_hu, tenant_id=bad_tid, notice_id=NOTICE_1)
                self.assertEqual(conn_hu.log, [])

                conn_hu_n = _StubConn(autocommit=True)
                with self.assertRaises(ValueError):
                    owed_mod.hold_unheld(conn_hu_n, tenant_id=T_A, notice_id=bad_tid)
                self.assertEqual([q for _, q, _ in conn_hu_n.log], ["SELECT spine.current_tenant()"])

                conn_hold = _StubConn(autocommit=True, tx_status=TransactionStatus.INTRANS)
                with conn_hold.cursor() as cur:
                    with self.assertRaises(ValueError):
                        owed_mod.hold(
                            conn_hold,
                            cur,
                            tenant_id=bad_tid,
                            task_id=TASK_1,
                            notice_id=NOTICE_1,
                        )
                self.assertEqual(conn_hold.log, [])

        # Mixed-type policy_list and str-subclass policy never crash sorted().
        for bad_policies in (["pol-a", 123], _StrSub("pol-a"), [_StrSub("pol-a")]):
            with self.subTest(policies=type(bad_policies).__name__):
                conn = _StubConn(autocommit=True)
                with (
                    mock.patch.object(owed_mod, "_release_in_force", return_value=("rel-1", "ont-1")),
                    mock.patch.object(owed_mod, "routing_edge_types", return_value=("governed_by",)),
                    mock.patch.object(owed_mod, "_one_hop", return_value=bad_policies),
                    conn.cursor() as cur,
                ):
                    got = owed_mod.ack_window(
                        conn, cur, tenant_id=T_A, owner_ref="seat-duty", urgency="urgent"
                    )
                self.assertEqual(got, fallback)

        # Hostile dict subclass in attrs or ack_minutes is ignored cleanly (exact dict check).
        for rows in (
            [("pol-a", _HostileDict())],
            [("pol-a", {"ack_minutes": _HostileDict()})],
        ):
            with self.subTest(rows=rows):
                conn = _StubConn(
                    autocommit=True,
                    responses=[("FROM graph.nodes", rows)],
                )
                with (
                    mock.patch.object(owed_mod, "_release_in_force", return_value=("rel-1", "ont-1")),
                    mock.patch.object(owed_mod, "routing_edge_types", return_value=("governed_by",)),
                    mock.patch.object(owed_mod, "_one_hop", return_value=["pol-a"]),
                    conn.cursor() as cur,
                ):
                    got = owed_mod.ack_window(
                        conn, cur, tenant_id=T_A, owner_ref="seat-duty", urgency="urgent"
                    )
                self.assertEqual(got, fallback)

    def test_3563_hold_insert_enforces_same_task_ended_from_holding(self):
        self.assertIn("p.tenant_id = t.tenant_id", owed_mod._INSERT)
        self.assertIn("p.task_id = t.task_id", owed_mod._INSERT)
        self.assertIn("p.holding_id = %(from)s::uuid", owed_mod._INSERT)
        self.assertIn("p.ended_at IS NOT NULL", owed_mod._INSERT)
        # Preserve attack_r2 mutant target substring verbatim.
        self.assertIn(
            "(SELECT min(p.ack_deadline) FROM spine.last_inch_holders p",
            owed_mod._INSERT,
        )


class TestIssue3566TemplatesReadSnapshot(unittest.TestCase):
    """#3566: templates._read_snapshot fails closed on bad flags, info=None, raw ints, metaclass spoofs."""

    def test_3566_rejects_nonbool_closed_broken_and_hostile_flags(self):
        for label, kwargs in (
            ("closed=1", dict(closed=1)),
            ("broken=1", dict(broken=1)),
            ("closed=-1", dict(closed=-1)),
            ("broken=HostileBool", dict(broken=_HostileBool())),
            ("closed=str", dict(closed="yes")),
        ):
            for fn_name in ("release_in_force", "select_and_fill", "render_body"):
                with self.subTest(case=label, fn=fn_name):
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
                            templates_mod.render_body(conn, tenant_id=T_A, notice_id=NOTICE_1)
                    self.assertEqual(conn.log, [])

    def test_3566_rejects_info_none_raw_int_and_metaclass_spoof_tx_status(self):
        class _SpoofStatusMeta(type):
            __hash__ = type.__hash__

            def __eq__(cls, other: object) -> bool:
                return other is TransactionStatus

        class _SpoofIdle(metaclass=_SpoofStatusMeta):
            def __eq__(self, other: object) -> bool:
                return other == TransactionStatus.IDLE

        bad_cases = (
            ("info=None autocommit=False", dict(info_override=None, autocommit=False)),
            ("info=None autocommit=True", dict(info_override=None, autocommit=True)),
            ("raw int 0 (IDLE)", dict(tx_status=0, autocommit=False)),
            ("raw int 1 (ACTIVE)", dict(tx_status=1, autocommit=True)),
            ("raw int 2 (INTRANS)", dict(tx_status=2, autocommit=False)),
            ("raw int 3 (INERROR)", dict(tx_status=3, autocommit=True)),
            ("raw int 4 (UNKNOWN)", dict(tx_status=4, autocommit=True)),
            ("metaclass spoof", dict(tx_status=_SpoofIdle(), autocommit=False)),
            ("hostile autocommit", dict(tx_status=TransactionStatus.IDLE, autocommit=_HostileBool())),
        )
        for label, kwargs in bad_cases:
            with self.subTest(case=label):
                conn = _StubConn(**kwargs)
                with self.assertRaises(RuntimeError):
                    templates_mod.release_in_force(conn)
                self.assertEqual(conn.tx_started, 0)
                self.assertEqual(conn.log, [])

        # Control: autocommit=0 (exact int 0) on IDLE wraps cleanly in REPEATABLE READ, READ ONLY tx.
        conn_zero = _StubConn(
            autocommit=0,
            tx_status=TransactionStatus.IDLE,
            responses=[("FROM spine.releases", ("notice-templates/v1",))],
        )
        self.assertEqual(templates_mod.release_in_force(conn_zero), "notice-templates/v1")
        self.assertEqual(conn_zero.tx_started, 1)
        self.assertIs(conn_zero.info.transaction_status, TransactionStatus.IDLE)
        self.assertTrue(any("REPEATABLE READ, READ ONLY" in q for _, q, _ in conn_zero.log))

        # Control: plain MagicMock stays safe, while explicitly closed MagicMock fails closed.
        mock_conn = mock.MagicMock()
        mock_conn.cursor.return_value.__enter__.return_value.fetchone.return_value = ("v1",)
        self.assertEqual(templates_mod.release_in_force(mock_conn), "v1")
        mock_closed = mock.MagicMock()
        mock_closed.closed = True
        with self.assertRaises(RuntimeError):
            templates_mod.release_in_force(mock_closed)

        # Compatibility + fail-closed boundary: minimal offline stub lacking both
        # .info and .autocommit stays compatible, whereas autocommit without .info
        # or explicit info=None still fails closed with RuntimeError.
        class _MinimalStubCur:
            def __enter__(self):
                return self

            def __exit__(self, *_a):
                return False

            def execute(self, *_a):
                pass

            def fetchone(self):
                return ("notice-templates/v1",)

        class _MinimalStubConn:
            def cursor(self):
                return _MinimalStubCur()

        self.assertEqual(
            templates_mod.release_in_force(_MinimalStubConn()),
            "notice-templates/v1",
        )

        class _AutocommitNoInfoConn(_MinimalStubConn):
            autocommit = True

        with self.assertRaises(RuntimeError):
            templates_mod.release_in_force(_AutocommitNoInfoConn())

        class _ExplicitInfoNoneConn(_MinimalStubConn):
            info = None

        with self.assertRaises(RuntimeError):
            templates_mod.release_in_force(_ExplicitInfoNoneConn())


class TestIssue3564TemplatesHardening(unittest.TestCase):
    """#3564: templates.py _slot_map, select_and_fill, _place, RESOLVERS, render_body."""

    def test_3564_slot_map_never_calls_repr_and_never_echoes_pii(self):
        with self.assertRaises(templates_mod.NoLawfulTemplate) as caught_repr:
            templates_mod._slot_map(NOTICE_1, {_HostileRepr(): "Meridian College"})
        self.assertIn("_HostileRepr", str(caught_repr.exception))

        with self.assertRaises(templates_mod.NoLawfulTemplate) as caught_pii:
            templates_mod._slot_map(NOTICE_1, {_StrSub(SECRET_PII): "Meridian College"})
        self.assertNotIn(SECRET_PII, str(caught_pii.exception))
        self.assertIn("_StrSub", str(caught_pii.exception))

    def test_3564_select_and_fill_validates_urgency_and_harm_correction_without_echo(self):
        for label, urgency, harm in (
            ("int urgency", 123, False),
            ("raw unclassified", "unclassified", False),
            ("str subclass urgency", _StrSub("routine"), False),
            ("HostileRepr urgency", _HostileRepr(), False),
            ("PII urgency", SECRET_PII, False),
            ("HostileBool harm_correction", "routine", _HostileBool()),
            ("int harm_correction", "routine", 1),
            ("str harm_correction", "routine", "false"),
        ):
            with self.subTest(case=label):
                conn = _StubConn(session_tenant=T_A, autocommit=False)
                with self.assertRaises(templates_mod.NoLawfulTemplate) as caught:
                    templates_mod.select_and_fill(
                        conn,
                        tenant_id=T_A,
                        entities=["space-1"],
                        urgency=urgency,
                        harm_correction=harm,
                    )
                self.assertNotIn(SECRET_PII, str(caught.exception))
                self.assertIs(conn.info.transaction_status, TransactionStatus.IDLE)
                self.assertFalse(
                    any("spine.notice_templates" in q for _, q, _ in conn.log),
                    conn.log,
                )

    def test_3564_place_single_index_no_fliplist_and_no_pii_or_repr_echo(self):
        flip = _FlipList("space-a", SECRET_PII)
        conn = _StubConn(
            session_tenant=T_A,
            responses=[
                ("FROM graph.releases", ("graph/v1",)),
                ("FROM graph.nodes", None),
            ],
        )
        with self.assertRaises(templates_mod.NoLawfulTemplate) as caught:
            templates_mod._place(conn, tenant_id=T_A, entities=flip)
        self.assertEqual(flip._reads, 1, "_place indexed entities[0] more than once")
        self.assertNotIn(SECRET_PII, str(caught.exception))
        self.assertNotIn("space-a", str(caught.exception))
        self.assertIn("NAMEABLE", str(caught.exception))

        for bad_entity in (_HostileRepr(), _StrSub("space-1"), 42):
            with self.subTest(entity=type(bad_entity).__name__):
                conn_bad = _StubConn(session_tenant=T_A)
                with self.assertRaises(templates_mod.NoLawfulTemplate):
                    templates_mod._place(conn_bad, tenant_id=T_A, entities=[bad_entity])
                self.assertFalse(any("graph.nodes" in q for _, q, _ in conn_bad.log))

        # Non-sequence / string / bytes / mapping / set containers rejected cleanly with NoLawfulTemplate.
        for label, bad_container in (
            ("set", {"space-1"}),
            ("dict", {"a": "b"}),
            ("int-keyed dict", {0: "space-1"}),
            ("str", "x"),
            ("bytes", b"x"),
            ("bytearray", bytearray(b"x")),
            ("generator", (x for x in ("space-1",))),
            ("int", 1),
            ("None", None),
        ):
            with self.subTest(entities_container=label):
                conn_bad_c = _StubConn(session_tenant=T_A)
                with self.assertRaises(templates_mod.NoLawfulTemplate):
                    templates_mod._place(conn_bad_c, tenant_id=T_A, entities=bad_container)
                self.assertFalse(any("graph.nodes" in q for _, q, _ in conn_bad_c.log))

    def test_3564_resolvers_is_immutable_mapping_proxy(self):
        self.assertIsInstance(templates_mod.RESOLVERS, types.MappingProxyType)
        with self.assertRaises(TypeError):
            templates_mod.RESOLVERS["campus"] = lambda *a, **k: "hijacked"  # type: ignore[index]

    def test_3564_render_body_blocks_authority_subclass_bad_body_and_dangling_join(self):
        # 1. AlwaysEqStr(CANDIDATE) must NOT bypass the FOUNDER_RATIFIED gate.
        conn_bypass = _StubConn(
            session_tenant=T_A,
            responses=[
                (
                    "FROM spine.notices n",
                    (
                        "notice-templates/v0",
                        "ordinary.routine",
                        {"campus": "Meridian College"},
                        None,
                        "Unratified — {campus}.",
                        _AlwaysEqStr(templates_mod.CANDIDATE),
                    ),
                )
            ],
        )
        with self.assertRaises(templates_mod.UnratifiedTemplate):
            templates_mod.render_body(conn_bypass, tenant_id=T_A, notice_id=NOTICE_1)

        # 2. Dangling LEFT JOIN (body=None, authority=None) -> NoLawfulTemplate, NOT UnratifiedTemplate.
        conn_dangle = _StubConn(
            session_tenant=T_A,
            responses=[
                (
                    "FROM spine.notices n",
                    (
                        "notice-templates/v1",
                        "ordinary.routine",
                        {"campus": "Meridian College"},
                        None,
                        None,
                        None,
                    ),
                )
            ],
        )
        with self.assertRaises(templates_mod.NoLawfulTemplate):
            templates_mod.render_body(conn_dangle, tenant_id=T_A, notice_id=NOTICE_1)

        # 3. Non-str or str-subclass body -> NoLawfulTemplate.
        for bad_body in (123, _StrSub("Hello {campus}.")):
            with self.subTest(body=type(bad_body).__name__):
                conn_body = _StubConn(
                    session_tenant=T_A,
                    responses=[
                        (
                            "FROM spine.notices n",
                            (
                                "notice-templates/v1",
                                "ordinary.routine",
                                {"campus": "Meridian College"},
                                None,
                                bad_body,
                                templates_mod.RATIFIED,
                            ),
                        )
                    ],
                )
                with self.assertRaises(templates_mod.NoLawfulTemplate):
                    templates_mod.render_body(conn_body, tenant_id=T_A, notice_id=NOTICE_1)


class TestIssue3565ReassessHardening(unittest.TestCase):
    """#3565: reassess.py ride_back & snapshot_digest parity + _candidate_people metaclass guard."""

    def test_3565_reassess_rejects_hybrid_ride_back_missing_or_mismatched_digest_and_bad_prev_count(self):
        good_digest = b"\x11" * 32
        wrong_digest = b"\x22" * 32

        cases = (
            (
                "hybrid ride_back with NULL digest",
                ("approved", APPROVAL_1, CARD_1, {"ride_back": True, "snapshot_id": SNAP_1}, None),
                ("criteria/v1", 0, [], CARD_1, False),
                good_digest,
                "criteria/v1",
            ),
            (
                "hybrid ride_back even with non-NULL digest",
                ("approved", APPROVAL_1, CARD_1, {"ride_back": True, "snapshot_id": SNAP_1}, good_digest),
                ("criteria/v1", 0, [], CARD_1, False),
                good_digest,
                "criteria/v1",
            ),
            (
                "NULL snapshot_digest",
                ("approved", APPROVAL_1, CARD_1, {"snapshot_id": SNAP_1}, None),
                ("criteria/v1", 0, [], CARD_1, False),
                good_digest,
                "criteria/v1",
            ),
            (
                "mismatched snapshot_digest parity",
                ("approved", APPROVAL_1, CARD_1, {"snapshot_id": SNAP_1}, good_digest),
                ("criteria/v1", 0, [], CARD_1, False),
                wrong_digest,
                "criteria/v1",
            ),
            (
                "invalid previous_count on criteria-change branch (negative)",
                ("approved", APPROVAL_1, CARD_1, {"snapshot_id": SNAP_1}, good_digest),
                ("criteria/v1", -1, [], CARD_1, False),
                good_digest,
                "criteria/v2",
            ),
            (
                "invalid previous_count on criteria-change branch (bool)",
                ("approved", APPROVAL_1, CARD_1, {"snapshot_id": SNAP_1}, good_digest),
                ("criteria/v1", True, [], CARD_1, False),
                good_digest,
                "criteria/v2",
            ),
        )
        for label, approval_row, snap_row, computed_digest, cv in cases:
            with self.subTest(case=label):
                conn = _StubConn(
                    session_tenant=T_A,
                    responses=[
                        ("SELECT card_id, harm_correction, audience_idx", (CARD_1, False, 0)),
                        ("SELECT n.state, n.approval_id", approval_row),
                        ("SELECT criteria_version, recipient_count", snap_row),
                    ],
                )
                with (
                    mock.patch.object(reassess_mod, "snapshot_commitment", return_value=computed_digest),
                    mock.patch.object(reassess_mod, "_assess") as assess_spy,
                ):
                    with self.assertRaises(ValueError):
                        reassess_mod.reassess_notice(
                            conn,
                            tenant_id=T_A,
                            card_id=CARD_1,
                            notice_id=NOTICE_1,
                            entities=["space-1"],
                            now=NOW,
                            criteria_version=cv,
                        )
                assess_spy.assert_not_called()
                # Confirm SQL carries both ride_back and snapshot_digest predicates.
                approval_sql = [q for _, q, _ in conn.log if "SELECT n.state, n.approval_id" in q][0]
                self.assertIn("a.snapshot_digest IS NOT NULL", approval_sql)
                self.assertIn("ride_back", approval_sql)

    def test_3565_candidate_people_defeats_metaclass_eq_and_non_dict_assessed(self):
        class _SpoofContainerMeta(type):
            __hash__ = type.__hash__

            def __eq__(cls, other: object) -> bool:
                return other is tuple or other is list

        class _SpoofPeople(metaclass=_SpoofContainerMeta):
            def __len__(self) -> int:
                return 1

            def __iter__(self):
                yield SimpleNamespace(member_ref="member-a")

        with self.assertRaises(ValueError):
            reassess_mod._candidate_people(
                {"recipient_count": 1, "audience": SimpleNamespace(people=_SpoofPeople())}
            )

        with self.assertRaises(ValueError):
            reassess_mod._candidate_people(_HostileDict(recipient_count=0))

        with self.assertRaises(ValueError):
            reassess_mod._candidate_people("not-a-dict")

        # Control: plain dict + plain tuple still works.
        got = reassess_mod._candidate_people(
            {
                "recipient_count": 1,
                "audience": SimpleNamespace(people=(SimpleNamespace(member_ref="member-a"),)),
            }
        )
        self.assertEqual(got, {"member-a"})


class TestIssue3567LockingActiveTxGuard(unittest.TestCase):
    """#3567: lock_notice_parent requires live active INTRANS transaction on cur.connection."""

    def test_3567_rejects_idle_autocommit_closed_broken_inerror_and_spoofed_status(self):
        class _SpoofTxMeta(type):
            __hash__ = type.__hash__

            def __eq__(cls, other: object) -> bool:
                return other is TransactionStatus

        class _SpoofIntrans(metaclass=_SpoofTxMeta):
            def __eq__(self, other: object) -> bool:
                return other == TransactionStatus.INTRANS

        bad_conns = (
            ("autocommit=True IDLE", dict(autocommit=True, tx_status=TransactionStatus.IDLE)),
            ("autocommit=False IDLE", dict(autocommit=False, tx_status=TransactionStatus.IDLE)),
            ("INERROR", dict(autocommit=False, tx_status=TransactionStatus.INERROR)),
            ("ACTIVE", dict(autocommit=False, tx_status=TransactionStatus.ACTIVE)),
            ("UNKNOWN", dict(autocommit=False, tx_status=TransactionStatus.UNKNOWN)),
            ("closed=True", dict(autocommit=False, tx_status=TransactionStatus.INTRANS, closed=True)),
            ("closed=1", dict(autocommit=False, tx_status=TransactionStatus.INTRANS, closed=1)),
            ("broken=True", dict(autocommit=False, tx_status=TransactionStatus.INTRANS, broken=True)),
            ("broken=1", dict(autocommit=False, tx_status=TransactionStatus.INTRANS, broken=1)),
            ("info=None", dict(autocommit=False, info_override=None)),
            ("raw int 2", dict(autocommit=False, tx_status=2)),
            ("metaclass spoof", dict(autocommit=False, tx_status=_SpoofIntrans())),
            ("hostile autocommit", dict(autocommit=_HostileBool(), tx_status=TransactionStatus.INTRANS)),
        )
        for label, kwargs in bad_conns:
            with self.subTest(case=label):
                conn = _StubConn(session_tenant=T_A, **kwargs)
                with conn.cursor() as cur:
                    with self.assertRaises(RuntimeError):
                        locking_mod.lock_notice_parent(cur, tenant_id=T_A, notice_id=NOTICE_1)
                self.assertEqual(conn.log, [])

        # Cursor with connection=None fails closed.
        detached_cur = SimpleNamespace(connection=None, closed=False)
        with self.assertRaises(RuntimeError):
            locking_mod.lock_notice_parent(detached_cur, tenant_id=T_A, notice_id=NOTICE_1)

        # Controls: INTRANS works for both autocommit=True (with conn.transaction()) and autocommit=False.
        for ac in (True, False):
            with self.subTest(control_autocommit=ac):
                conn = _StubConn(
                    session_tenant=T_A,
                    autocommit=ac,
                    tx_status=TransactionStatus.INTRANS,
                    responses=[
                        ("SELECT card_id, audience_idx, harm_correction FROM spine.notices", (CARD_1, 0, False)),
                        ("SELECT base, protect FROM spine.cards", ("triaged", "open")),
                        (
                            "SELECT card_id, audience_idx, harm_correction, state, approval_id",
                            (CARD_1, 0, False, "approved", APPROVAL_1),
                        ),
                    ],
                )
                with conn.cursor() as cur:
                    locked = locking_mod.lock_notice_parent(cur, tenant_id=T_A, notice_id=NOTICE_1)
                self.assertEqual(locked.card_id, CARD_1)
                self.assertEqual(locked.state, "approved")

        # Compatibility + fail-closed boundary: minimal offline stub conn without .info
        # or .autocommit stays compatible, while autocommit=True without .info or explicit
        # info=None fails closed with RuntimeError.
        class _MinimalLockConn:
            pass

        class _MinimalLockCur:
            def __init__(self, conn):
                self.connection = conn
                self._one = None

            def execute(self, q, params=None):
                s = " ".join(str(q).split())
                if s == "SELECT spine.current_tenant()":
                    self._one = (T_A,)
                elif "SELECT card_id, audience_idx, harm_correction FROM spine.notices" in s:
                    self._one = (CARD_1, 0, False)
                elif "SELECT base, protect FROM spine.cards" in s:
                    self._one = ("triaged", "open")
                elif "SELECT card_id, audience_idx, harm_correction, state, approval_id" in s:
                    self._one = (CARD_1, 0, False, "approved", APPROVAL_1)

            def fetchone(self):
                return self._one

        locked_min = locking_mod.lock_notice_parent(
            _MinimalLockCur(_MinimalLockConn()), tenant_id=T_A, notice_id=NOTICE_1
        )
        self.assertEqual(locked_min.card_id, CARD_1)

        class _AutocommitNoInfoLockConn:
            autocommit = True

        with self.assertRaises(RuntimeError):
            locking_mod.lock_notice_parent(
                _MinimalLockCur(_AutocommitNoInfoLockConn()),
                tenant_id=T_A,
                notice_id=NOTICE_1,
            )

        class _ExplicitInfoNoneLockConn:
            info = None

        with self.assertRaises(RuntimeError):
            locking_mod.lock_notice_parent(
                _MinimalLockCur(_ExplicitInfoNoneLockConn()),
                tenant_id=T_A,
                notice_id=NOTICE_1,
            )


class TestIssue3569WireTransportHardening(unittest.TestCase):
    """#3569: wire_transport connect() bounds + Connection.exchange() pre-sendall guards."""

    def test_3569_connect_rejects_bad_port_and_timeouts_before_opening_socket(self):
        bad_ports = (True, False, 0, -1, 65536, 1.5, "8080", _IntSub(8080), None)
        with mock.patch.object(wt.socket, "socket", wraps=socket.socket) as sock_spy:
            for port in bad_ports:
                with self.subTest(port=repr(port)):
                    with self.assertRaises(wt.NotSent) as caught:
                        open_wire(port, connect_seconds=0.5, total_seconds=1.0)  # type: ignore[arg-type]
                    self.assertEqual(caught.exception.reason, wt.NOT_REACHED)
            bad_timeouts = (
                float("nan"),
                float("inf"),
                float("-inf"),
                0,
                0.0,
                -1.0,
                1e100,
                1e10,
                10**400,
                -(10**400),
                True,
                False,
                "1.0",
                _FloatSub(1.0),
            )
            for tval in bad_timeouts:
                with self.subTest(connect_seconds=repr(tval)):
                    with self.assertRaises(wt.NotSent) as caught:
                        open_wire(8080, connect_seconds=tval, total_seconds=1.0)  # type: ignore[arg-type]
                    self.assertEqual(caught.exception.reason, wt.NOT_REACHED)
                with self.subTest(total_seconds=repr(tval)):
                    with self.assertRaises(wt.NotSent) as caught:
                        open_wire(8080, connect_seconds=1.0, total_seconds=tval)  # type: ignore[arg-type]
                    self.assertEqual(caught.exception.reason, wt.NOT_REACHED)
        sock_spy.assert_not_called()

    def test_3569_connect_with_nan_inf_or_huge_total_never_touches_live_listener(self):
        listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.addCleanup(listener.close)
        listener.bind((wt.LOOPBACK, 0))
        listener.listen(5)
        listener.setblocking(False)
        port = listener.getsockname()[1]

        for bad_total in (float("nan"), float("inf"), 1e100, 10**400):
            with self.subTest(total_seconds=bad_total):
                with self.assertRaises(wt.NotSent) as caught:
                    open_wire(port, connect_seconds=1.0, total_seconds=bad_total)
                self.assertEqual(caught.exception.reason, wt.NOT_REACHED)

        # Listener must have received ZERO inbound TCP connections.
        with self.assertRaises(BlockingIOError):
            listener.accept()

    def test_3569_exchange_validates_request_and_maps_pre_sendall_settimeout_error_to_notsent(self):
        # 1. Non-bytes request -> NotSent(NOT_BUILT) before touching socket.
        fake_sock = mock.MagicMock()
        conn = wt.Connection(fake_sock, deadline=wt.time.monotonic() + 5.0)
        for bad_req in ("GET / HTTP/1.1\r\n\r\n", bytearray(b"x"), None, _BytesSub(b"x")):
            with self.subTest(request=type(bad_req).__name__):
                with self.assertRaises(wt.NotSent) as caught:
                    conn.exchange(bad_req)  # type: ignore[arg-type]
                self.assertEqual(caught.exception.reason, wt.NOT_BUILT)
        fake_sock.settimeout.assert_not_called()
        fake_sock.sendall.assert_not_called()

        # 2. Already-closed real socket (EBADF on settimeout) -> NotSent(NOT_REACHED), NEVER Unknown(WRITE_FAILED).
        s1, s2 = socket.socketpair()
        self.addCleanup(s2.close)
        s1.close()
        closed_conn = wt.Connection(s1, deadline=wt.time.monotonic() + 5.0)
        with self.assertRaises(wt.NotSent) as caught_ebadf:
            closed_conn.exchange(b"POST / HTTP/1.1\r\n\r\n")
        self.assertEqual(caught_ebadf.exception.reason, wt.NOT_REACHED)

        # 3. Synthetic pre-sendall settimeout OSError -> NotSent(NOT_REACHED), sendall not called.
        pre_err_sock = mock.MagicMock()
        pre_err_sock.settimeout.side_effect = OSError("EBADF")
        with self.assertRaises(wt.NotSent) as caught_pre:
            wt.Connection(pre_err_sock, deadline=wt.time.monotonic() + 5.0).exchange(b"hello")
        self.assertEqual(caught_pre.exception.reason, wt.NOT_REACHED)
        pre_err_sock.sendall.assert_not_called()

        # 4. Control: sendall OSError still maps to Unknown(WRITE_FAILED); TimeoutError -> Unknown(DEADLINE).
        write_err_sock = mock.MagicMock()
        write_err_sock.sendall.side_effect = OSError("broken pipe")
        with self.assertRaises(wt.Unknown) as caught_write:
            wt.Connection(write_err_sock, deadline=wt.time.monotonic() + 5.0).exchange(b"hello")
        self.assertEqual(caught_write.exception.reason, wt.WRITE_FAILED)

        timeout_sock = mock.MagicMock()
        timeout_sock.sendall.side_effect = TimeoutError("timed out")
        with self.assertRaises(wt.Unknown) as caught_to:
            wt.Connection(timeout_sock, deadline=wt.time.monotonic() + 5.0).exchange(b"hello")
        self.assertEqual(caught_to.exception.reason, wt.DEADLINE)


if __name__ == "__main__":
    unittest.main()
