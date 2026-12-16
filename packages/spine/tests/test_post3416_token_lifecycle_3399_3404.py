"""Fail-first unit tests for Wave Post-#3416-B (#3399, #3401, #3402, #3404).

Covers `packages/spine/notify/token.py` and `packages/spine/notify/lifecycle.py`:
- #3404 [P2]: `commit_fields()` exact `bytes` + exact `tuple`/`list` checks
  defeating `LyingBytes(bytes)` second-preimage collisions, `LyingTuple`/`LyingList`,
  mutable views (`bytearray`, `memoryview`, multi-byte cast `memoryview`),
  metaclass `__eq__` spoofers, `HostileRepr`, and >65535 part counts.
- #3401 [P1]: Connection/cursor fail-closed health guards (`closed=True`/`closed=1`,
  `broken=True`/`broken=1`, `info=None`, missing `transaction_status`,
  `INERROR`/`ACTIVE`/`UNKNOWN`, `IntEnum` `==` fail-opens with `0`/`False`/`EvilEq`,
  `autocommit=0` wrapping, `autocommit=None` refusal) + `autocommit=False, IDLE`
  commit/rollback/read-only guarantees across `token.py` and `lifecycle.py`.
- #3402 [P0] & #3399 [P0]: `CrossTenantStr(str)` and `EvilUUID(UUID)` bypasses
  blocked with 0 SQL across all 3 `token.py` and all 10 `lifecycle.py` entry points,
  plus canonical lowercase `str` binding for all lawful UUID forms.
- Proactive hardening: `type(...) not in (...)` metaclass `__eq__` bypass in
  `_assert_digest`, `HostileRepr` and `HostileBool` across untrusted arguments,
  and single-`utcoffset()` `FlipTz` protection on `expire_due_notices(now=...)`
  and `_end_notice(due_before=...)`.
"""
from __future__ import annotations

import collections.abc
import contextlib
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone, tzinfo
from types import SimpleNamespace
from unittest import mock
from uuid import UUID

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from psycopg import pq  # noqa: E402

from packages.spine.notify import lifecycle as lifecycle_mod  # noqa: E402
from packages.spine.notify import token as token_mod  # noqa: E402
from packages.spine.notify.token import (  # noqa: E402
    ApprovalToken,
    _ISSUED,
    commit_fields,
    issue_token,
    load_token,
    snapshot_commitment,
)

TENANT_A = "11111111-1111-4111-8111-111111111111"
TENANT_B = "22222222-2222-4222-8222-222222222222"
CARD_ID = "33333333-3333-4333-8333-333333333333"
NOTICE_ID = "44444444-4444-4444-8444-444444444444"
APPROVAL_ID = "55555555-5555-4555-8555-555555555555"
TOKEN_ID = "66666666-6666-4666-8666-666666666666"
SNAP_ID = "77777777-7777-4777-8777-777777777777"
DIGEST = b"\xab" * 32
APPROVER = "dean-rivera"


class _CrossTenantStr(str):
    """`str` subclass whose C buffer holds victim tenant while `__str__` lies."""

    def __new__(cls, victim: str, session_tenant: str):
        obj = super().__new__(cls, victim)
        obj._session_tenant = session_tenant
        return obj

    def __str__(self) -> str:
        return self._session_tenant

    def __repr__(self) -> str:
        raise AssertionError("CrossTenantStr.__repr__ must never be invoked")


class _EvilUUID(UUID):
    """`UUID` subclass whose `.bytes`/`.hex` hold victim while `__str__` lies."""

    def __init__(self, victim: str, session_tenant: str):
        super().__init__(victim)
        object.__setattr__(self, "_session_tenant", session_tenant)

    def __str__(self) -> str:
        return self._session_tenant

    def __repr__(self) -> str:
        raise AssertionError("EvilUUID.__repr__ must never be invoked")


class _HostileRepr:
    """Untrusted object whose `__repr__`/`__str__` explodes if formatted."""

    def __repr__(self) -> str:
        raise AssertionError("HostileRepr.__repr__ must never be invoked")

    def __str__(self) -> str:
        raise AssertionError("HostileRepr.__str__ must never be invoked")


class _HostileBool:
    """Untrusted object whose `__bool__` explodes if evaluated for truthiness."""

    def __bool__(self) -> bool:
        raise AssertionError("HostileBool.__bool__ must never be invoked")

    def __repr__(self) -> str:
        raise AssertionError("HostileBool.__repr__ must never be invoked")


class _HostileEq:
    """Untrusted object whose `__eq__` explodes if compared with `==` / `in`."""

    def __eq__(self, other) -> bool:
        raise AssertionError("HostileEq.__eq__ must never be invoked")

    def __ne__(self, other) -> bool:
        raise AssertionError("HostileEq.__ne__ must never be invoked")

    def __repr__(self) -> str:
        raise AssertionError("HostileEq.__repr__ must never be invoked")


class _EvilEqMeta(type):
    """Metaclass whose `__eq__` claims equality with every built-in type."""

    __hash__ = type.__hash__

    def __eq__(cls, other) -> bool:
        return True

    def __ne__(cls, other) -> bool:
        return False


class _ForgedDigest(metaclass=_EvilEqMeta):
    """Non-bytes object whose metaclass lies to `type(x) in (bytes, bytearray)`."""

    def __bool__(self) -> bool:
        return True

    def __len__(self) -> int:
        return 32

    def __bytes__(self) -> bytes:
        return b"\x01" * 32


class _ForgedStatus(metaclass=_EvilEqMeta):
    """Object whose metaclass lies to `type(x) in (TransactionStatus,)`."""

    def __eq__(self, other) -> bool:
        return True


class _EvilEqStatus(int):
    """`int` subclass that compares equal to `TransactionStatus.IDLE` and `INTRANS`."""

    def __eq__(self, other) -> bool:
        return True


class _LyingBytes(bytes):
    """`bytes` subclass whose `__len__` lies while C buffer holds different bytes."""

    def __new__(cls, raw: bytes, fake_len: int):
        obj = super().__new__(cls, raw)
        obj._fake_len = fake_len
        return obj

    def __len__(self) -> int:
        return self._fake_len


class _LyingTuple(tuple):
    """`tuple` subclass overriding `__len__`."""

    def __len__(self) -> int:
        return 1


class _LyingList(list):
    """`list` subclass overriding `__len__`."""

    def __len__(self) -> int:
        return 1


class _FlipTz(tzinfo):
    """`tzinfo` whose `utcoffset()` returns UTC on call 1 and `None` on call 2."""

    def __init__(self):
        self.calls = 0

    def utcoffset(self, dt):
        self.calls += 1
        if self.calls == 1:
            return timedelta(0)
        return None

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "FLIP"


class _OffsetOnceTz(tzinfo):
    """Lawful custom `tzinfo` tracking `utcoffset()` call count."""

    def __init__(self, offset: timedelta):
        self._offset = offset
        self.calls = 0

    def utcoffset(self, dt):
        self.calls += 1
        return self._offset

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "ONCE"


class _ExplodingTz(tzinfo):
    """`tzinfo` whose `utcoffset()` raises `RuntimeError` or `TypeError`."""

    def __init__(self, exc: Exception):
        self._exc = exc

    def utcoffset(self, dt):
        raise self._exc

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "BOOM"


class _DatetimeSubclass(datetime):
    pass


class _SpyConn:
    """Faithful psycopg3 connection spy recording every query, param, and tx transition."""

    def __init__(
        self,
        handler=None,
        *,
        autocommit=False,
        closed=False,
        broken=False,
        info=_ISSUED,  # sentinel: build default info with initial_status
        initial_status=pq.TransactionStatus.IDLE,
    ):
        self._handler = handler or self._default_handler
        self.autocommit = autocommit
        self.closed = closed
        self.broken = broken
        if info is _ISSUED:
            self.info = SimpleNamespace(transaction_status=initial_status)
        else:
            self.info = info
        self.executed: list[tuple[str, object]] = []
        self.leaked_bare_queries = 0
        self.commits = 0
        self.rollbacks = 0
        self.savepoints = 0

    @staticmethod
    def _default_handler(q: str, _params):
        if q == "SELECT spine.current_tenant()":
            return [(TENANT_A,)], 1
        raise AssertionError(f"unexpected SQL: {q}")

    def cursor(self):
        return _SpyCursor(self)

    @contextlib.contextmanager
    def transaction(self):
        status = getattr(self.info, "transaction_status", None) if self.info is not None else None
        if status is pq.TransactionStatus.INTRANS:
            self.savepoints += 1
            yield
            return
        if self.info is not None:
            self.info.transaction_status = pq.TransactionStatus.INTRANS
        try:
            yield
        except BaseException:
            self.rollbacks += 1
            if self.info is not None:
                self.info.transaction_status = pq.TransactionStatus.IDLE
            raise
        else:
            self.commits += 1
            if self.info is not None:
                self.info.transaction_status = pq.TransactionStatus.IDLE


class _SpyCursor:
    def __init__(self, conn: _SpyConn, *, closed=False):
        self._conn = conn
        self.closed = closed
        self._rows: list[tuple] = []
        self.rowcount = 0

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    @property
    def connection(self):
        return self._conn

    def execute(self, sql: str, params=None):
        q = " ".join(sql.split())
        info = getattr(self._conn, "info", None)
        status = getattr(info, "transaction_status", None) if info is not None else None
        if status is pq.TransactionStatus.IDLE and not self._conn.autocommit:
            self._conn.leaked_bare_queries += 1
            info.transaction_status = pq.TransactionStatus.INTRANS
        self._conn.executed.append((q, params))
        if q == "SET TRANSACTION READ ONLY":
            self._rows = []
            self.rowcount = 0
            return
        rows, rc = self._conn._handler(q, params)
        self._rows = list(rows)
        self.rowcount = rc

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class Issue3404CommitFieldsTests(unittest.TestCase):
    """#3404 [P2]: `commit_fields()` must reject `LyingBytes`, container
    subclasses, mutable views, metaclass `__eq__` spoofers, and `HostileRepr`."""

    def test_lying_bytes_second_preimage_collision_is_refused(self):
        # Exact collision witness from #3404:
        # p1 = (b"a", b"bc") vs p2 = (_LyingBytes(b"a\x00\x00\x00\x00\x00\x00\x00\x02b", fake_len=1), _LyingBytes(b"c", fake_len=2))
        forged_1 = _LyingBytes(b"a\x00\x00\x00\x00\x00\x00\x00\x02b", fake_len=1)
        forged_2 = _LyingBytes(b"c", fake_len=2)
        self.assertEqual(len(forged_1), 1)
        with self.assertRaises(TypeError):
            commit_fields((forged_1, forged_2))
        with self.assertRaises(TypeError):
            commit_fields((b"ok", _LyingBytes(b"x", fake_len=1)))

    def test_mutable_views_and_container_subclasses_are_refused(self):
        bad_parts_items = [
            bytearray(b"abc"),
            memoryview(b"abcd"),
            memoryview(b"abcdefgh").cast("I"),
            "not-bytes",
            123,
            None,
            _ForgedDigest(),
            _HostileRepr(),
        ]
        for bad in bad_parts_items:
            with self.subTest(bad_part=type(bad).__name__):
                with self.assertRaises(TypeError):
                    commit_fields((bad,))

        bad_containers = [
            _LyingTuple((b"a", b"b")),
            _LyingList([b"a", b"b"]),
            b"raw-bytes",
            "raw-str",
            (x for x in (b"a",)),
            {b"a"},
            {"a": b"a"},
            None,
            _HostileRepr(),
            _ForgedDigest(),
        ]
        for bad in bad_containers:
            with self.subTest(bad_container=type(bad).__name__):
                with self.assertRaises(TypeError):
                    commit_fields(bad)

    def test_exact_tuple_and_list_of_exact_bytes_match_golden_vector(self):
        expected = "22b03c9b4494d19bdc30481eedb646fafc191b1630f85f930fa89c18dc58314e"
        self.assertEqual(commit_fields((b"alpha", b"beta", b"gamma")).hex(), expected)
        self.assertEqual(commit_fields([b"alpha", b"beta", b"gamma"]).hex(), expected)

    def test_excessive_part_count_raises_value_error(self):
        too_many = (b"",) * 65536
        with self.assertRaises(ValueError):
            commit_fields(too_many)


class Issue3401ConnectionAndCursorHealthTests(unittest.TestCase):
    """#3401 [P1] + proactive connection/cursor health checks across `token.py`
    and `lifecycle.py`."""

    def _conn_entrypoints(self):
        return [
            ("token.issue_token", lambda c: issue_token(c, tenant_id=TENANT_A, approval_id=APPROVAL_ID, kind="case")),
            ("token.load_token", lambda c: load_token(c, tenant_id=TENANT_A, token_id=TOKEN_ID)),
            ("token.snapshot_commitment", lambda c: snapshot_commitment(c, tenant_id=TENANT_A, snapshot_id=SNAP_ID)),
            ("lifecycle.resolve_notice", lambda c: lifecycle_mod.resolve_notice(c, tenant_id=TENANT_A, notice_id=NOTICE_ID, actor_ref="ops", reason="done")),
            ("lifecycle.expire_notice", lambda c: lifecycle_mod.expire_notice(c, tenant_id=TENANT_A, notice_id=NOTICE_ID, actor_ref="ops", reason="done")),
            ("lifecycle.withdraw_notice", lambda c: lifecycle_mod.withdraw_notice(c, tenant_id=TENANT_A, notice_id=NOTICE_ID, actor_ref="ops", reason="done")),
            ("lifecycle.reject_notice", lambda c: lifecycle_mod.reject_notice(c, tenant_id=TENANT_A, notice_id=NOTICE_ID, actor_ref="ops", reason="done")),
            ("lifecycle.withdraw_from_approved_notice", lambda c: lifecycle_mod.withdraw_from_approved_notice(c, tenant_id=TENANT_A, notice_id=NOTICE_ID, actor_ref="ops", reason="done")),
            ("lifecycle.expire_due_notices", lambda c: lifecycle_mod.expire_due_notices(c, tenant_id=TENANT_A)),
            ("lifecycle.complete_recalls", lambda c: lifecycle_mod.complete_recalls(c, tenant_id=TENANT_A)),
        ]

    def _cur_entrypoints(self):
        return [
            ("lifecycle.complete_protect", lambda cur: lifecycle_mod.complete_protect(cur, tenant_id=TENANT_A, card_id=CARD_ID)),
            ("lifecycle.rest_holds", lambda cur: lifecycle_mod.rest_holds(cur, tenant_id=TENANT_A, card_id=CARD_ID)),
        ]

    def test_closed_broken_info_none_inerror_and_intenum_spoofers_fail_closed_with_zero_sql(self):
        bad_conns = [
            ("none_conn", None),
            ("closed_true", _SpyConn(closed=True)),
            ("closed_int_1", _SpyConn(closed=1)),
            ("closed_int_2", _SpyConn(closed=2)),
            ("closed_hostile_repr", _SpyConn(closed=_HostileRepr())),
            ("broken_true", _SpyConn(broken=True)),
            ("broken_int_1", _SpyConn(broken=1)),
            ("broken_hostile_repr", _SpyConn(broken=_HostileRepr())),
            ("info_none", _SpyConn(info=None)),
            ("info_missing_status", _SpyConn(info=SimpleNamespace())),
            ("status_none", _SpyConn(initial_status=None)),
            ("status_inerror", _SpyConn(initial_status=pq.TransactionStatus.INERROR)),
            ("status_active", _SpyConn(initial_status=pq.TransactionStatus.ACTIVE)),
            ("status_unknown", _SpyConn(initial_status=pq.TransactionStatus.UNKNOWN)),
            ("status_int_0_idle_spoof", _SpyConn(initial_status=0)),
            ("status_bool_false_idle_spoof", _SpyConn(initial_status=False)),
            ("status_int_2_intrans_spoof", _SpyConn(initial_status=2)),
            ("status_int_3_inerror_raw", _SpyConn(initial_status=3)),
            ("status_evil_int_eq", _SpyConn(initial_status=_EvilEqStatus(3))),
            ("status_evil_meta", _SpyConn(initial_status=_ForgedStatus())),
            ("status_hostile_repr", _SpyConn(initial_status=_HostileRepr())),
        ]
        for label, fn in self._conn_entrypoints():
            for case_name, conn in bad_conns:
                with self.subTest(entrypoint=label, case=case_name):
                    with self.assertRaises(RuntimeError):
                        fn(conn)
                    if conn is not None:
                        self.assertEqual(conn.executed, [], f"{label} ran SQL on {case_name}")

        for label, fn in self._cur_entrypoints():
            with self.subTest(entrypoint=label, case="none_cur"):
                with self.assertRaises(RuntimeError):
                    fn(None)
            for case_name, cur in [
                ("cur_closed_true", _SpyCursor(_SpyConn(), closed=True)),
                ("cur_closed_int_1", _SpyCursor(_SpyConn(), closed=1)),
                ("cur_conn_none", SimpleNamespace(closed=False, connection=None)),
                ("cur_conn_closed_1", _SpyCursor(_SpyConn(closed=1))),
                ("cur_conn_broken_1", _SpyCursor(_SpyConn(broken=1))),
                ("cur_conn_info_none", _SpyCursor(_SpyConn(info=None))),
                ("cur_conn_inerror", _SpyCursor(_SpyConn(initial_status=pq.TransactionStatus.INERROR))),
                ("cur_conn_int_0_spoof", _SpyCursor(_SpyConn(initial_status=0))),
            ]:
                with self.subTest(entrypoint=label, case=case_name):
                    with self.assertRaises(RuntimeError):
                        fn(cur)
                    if isinstance(cur, _SpyCursor):
                        self.assertEqual(cur.connection.executed, [])

    def test_read_only_tx_handles_int_zero_autocommit_and_refuses_malformed_autocommit(self):
        def _ok_handler(q: str, _params):
            if q == "SELECT spine.current_tenant()":
                return [(TENANT_A,)], 1
            if q.startswith("SELECT t.tenant_id, t.approval_id, t.token_id"):
                return [(TENANT_A, APPROVAL_ID, TOKEN_ID, "case", DIGEST, None, None, DIGEST)], 1
            raise AssertionError(f"unexpected SQL: {q}")

        conn_zero = _SpyConn(_ok_handler, autocommit=0)
        tok = load_token(conn_zero, tenant_id=TENANT_A, token_id=TOKEN_ID)
        self.assertEqual(tok.token_id, TOKEN_ID)
        self.assertEqual(conn_zero.leaked_bare_queries, 0)
        self.assertEqual(conn_zero.commits, 1)
        self.assertEqual(conn_zero.executed[0][0], "SET TRANSACTION READ ONLY")
        self.assertIs(conn_zero.info.transaction_status, pq.TransactionStatus.IDLE)

        for bad_ac in (None, "false", _HostileRepr()):
            conn_bad = _SpyConn(_ok_handler, autocommit=bad_ac)
            with self.assertRaises(RuntimeError):
                load_token(conn_bad, tenant_id=TENANT_A, token_id=TOKEN_ID)
            self.assertEqual(conn_bad.executed, [])

    def test_issue_token_sql_fault_rolls_back_to_idle_without_poisoning_inerror(self):
        def _fault_handler(q: str, _params):
            if q == "SELECT spine.current_tenant()":
                return [(TENANT_A,)], 1
            if q.startswith("SELECT snapshot_digest, approver_ref FROM spine.approvals"):
                return [(DIGEST, APPROVER)], 1
            if q.startswith("SELECT token_id FROM spine.approval_tokens"):
                return [], 0
            if q.startswith("INSERT INTO spine.approval_tokens"):
                raise RuntimeError("simulated UniqueViolation")
            raise AssertionError(f"unexpected SQL: {q}")

        conn = _SpyConn(_fault_handler, autocommit=False)
        with self.assertRaisesRegex(RuntimeError, "UniqueViolation"):
            issue_token(conn, tenant_id=TENANT_A, approval_id=APPROVAL_ID, kind="case")
        self.assertEqual(conn.leaked_bare_queries, 0)
        self.assertEqual(conn.commits, 0)
        self.assertEqual(conn.rollbacks, 1)
        self.assertIs(conn.info.transaction_status, pq.TransactionStatus.IDLE)


class Issue3399And3402CrossTenantEvilUuidAndHostileReprTests(unittest.TestCase):
    """#3399 [P0] & #3402 [P0]: CrossTenantStr, EvilUUID, HostileRepr, and
    EvilMeta refused across all 3 `token.py` and 10 `lifecycle.py` entry points."""

    def _forged_tenants(self):
        return [
            ("CrossTenantStr", _CrossTenantStr(TENANT_B, TENANT_A)),
            ("EvilUUID", _EvilUUID(TENANT_B, TENANT_A)),
            ("HostileRepr", _HostileRepr()),
            ("EvilEqMeta", _ForgedDigest()),
        ]

    def test_forged_tenant_id_refused_with_zero_sql_across_all_13_entrypoints(self):
        calls = [
            ("token.issue_token", lambda c, t: issue_token(c, tenant_id=t, approval_id=APPROVAL_ID, kind="case")),
            ("token.load_token", lambda c, t: load_token(c, tenant_id=t, token_id=TOKEN_ID)),
            ("token.snapshot_commitment", lambda c, t: snapshot_commitment(c, tenant_id=t, snapshot_id=SNAP_ID)),
            ("lifecycle.complete_protect", lambda c, t: lifecycle_mod.complete_protect(c.cursor(), tenant_id=t, card_id=CARD_ID)),
            ("lifecycle._end_notice", lambda c, t: lifecycle_mod._end_notice(c, tenant_id=t, notice_id=NOTICE_ID, actor_ref="ops", reason="ok", act="resolve")),
            ("lifecycle.resolve_notice", lambda c, t: lifecycle_mod.resolve_notice(c, tenant_id=t, notice_id=NOTICE_ID, actor_ref="ops", reason="ok")),
            ("lifecycle.expire_notice", lambda c, t: lifecycle_mod.expire_notice(c, tenant_id=t, notice_id=NOTICE_ID, actor_ref="ops", reason="ok")),
            ("lifecycle.withdraw_notice", lambda c, t: lifecycle_mod.withdraw_notice(c, tenant_id=t, notice_id=NOTICE_ID, actor_ref="ops", reason="ok")),
            ("lifecycle.reject_notice", lambda c, t: lifecycle_mod.reject_notice(c, tenant_id=t, notice_id=NOTICE_ID, actor_ref="ops", reason="ok")),
            ("lifecycle.withdraw_from_approved_notice", lambda c, t: lifecycle_mod.withdraw_from_approved_notice(c, tenant_id=t, notice_id=NOTICE_ID, actor_ref="ops", reason="ok")),
            ("lifecycle.expire_due_notices", lambda c, t: lifecycle_mod.expire_due_notices(c, tenant_id=t)),
            ("lifecycle.rest_holds", lambda c, t: lifecycle_mod.rest_holds(c.cursor(), tenant_id=t, card_id=CARD_ID)),
            ("lifecycle.complete_recalls", lambda c, t: lifecycle_mod.complete_recalls(c, tenant_id=t)),
        ]
        for ep_name, fn in calls:
            for kind_name, forged in self._forged_tenants():
                with self.subTest(entrypoint=ep_name, forged=kind_name):
                    conn = _SpyConn(autocommit=True)
                    with self.assertRaises(ValueError):
                        fn(conn, forged)
                    self.assertEqual(conn.executed, [], f"{ep_name} ran SQL on {kind_name}")

    def test_forged_secondary_ids_and_hostile_repr_args_refused_without_calling_repr(self):
        secondary_calls = [
            ("token.issue_token.approval_id", lambda c, v: issue_token(c, tenant_id=TENANT_A, approval_id=v, kind="case")),
            ("token.issue_token.kind", lambda c, v: issue_token(c, tenant_id=TENANT_A, approval_id=APPROVAL_ID, kind=v)),
            ("token.load_token.token_id", lambda c, v: load_token(c, tenant_id=TENANT_A, token_id=v)),
            ("token.snapshot_commitment.snapshot_id", lambda c, v: snapshot_commitment(c, tenant_id=TENANT_A, snapshot_id=v)),
            ("lifecycle.complete_protect.card_id", lambda c, v: lifecycle_mod.complete_protect(c.cursor(), tenant_id=TENANT_A, card_id=v)),
            ("lifecycle.rest_holds.card_id", lambda c, v: lifecycle_mod.rest_holds(c.cursor(), tenant_id=TENANT_A, card_id=v)),
            ("lifecycle.resolve_notice.notice_id", lambda c, v: lifecycle_mod.resolve_notice(c, tenant_id=TENANT_A, notice_id=v, actor_ref="ops", reason="ok")),
            ("lifecycle.resolve_notice.actor_ref", lambda c, v: lifecycle_mod.resolve_notice(c, tenant_id=TENANT_A, notice_id=NOTICE_ID, actor_ref=v, reason="ok")),
            ("lifecycle.resolve_notice.reason", lambda c, v: lifecycle_mod.resolve_notice(c, tenant_id=TENANT_A, notice_id=NOTICE_ID, actor_ref="ops", reason=v)),
            ("lifecycle._end_notice.act", lambda c, v: lifecycle_mod._end_notice(c, tenant_id=TENANT_A, notice_id=NOTICE_ID, actor_ref="ops", reason="ok", act=v)),
            ("lifecycle._end_notice.actor_type", lambda c, v: lifecycle_mod._end_notice(c, tenant_id=TENANT_A, notice_id=NOTICE_ID, actor_ref="ops", reason="ok", act="resolve", actor_type=v)),
            ("lifecycle.expire_due_notices.now", lambda c, v: lifecycle_mod.expire_due_notices(c, tenant_id=TENANT_A, now=v)),
        ]
        for ep_name, fn in secondary_calls:
            with self.subTest(entrypoint=ep_name):
                conn = _SpyConn(autocommit=True)
                with self.assertRaises(ValueError):
                    fn(conn, _HostileRepr())
                self.assertNotIn(
                    "UPDATE",
                    " ".join(q for q, _ in conn.executed),
                )

    def test_lawful_uuid_variants_bind_exact_canonical_lowercase_str_in_token_and_lifecycle(self):
        upper_t = TENANT_A.upper()
        braced_c = "{" + CARD_ID.upper() + "}"
        hex_n = NOTICE_ID.replace("-", "").upper()
        uuid_t = UUID(TENANT_A)

        def _rest_handler(q: str, params):
            if q == "SELECT spine.current_tenant()":
                return [(TENANT_A,)], 1
            if q.startswith("SELECT n.notice_id::text, n.state FROM spine.notices"):
                for p in params:
                    if isinstance(p, str):
                        self.assertIs(type(p), str)
                self.assertEqual(params[0], TENANT_A)
                self.assertEqual(params[1], CARD_ID)
                return [], 0
            if q.startswith("UPDATE spine.outbox o SET state = 'dead_letter'"):
                self.assertIs(type(params[0]), str)
                self.assertEqual(params[0], TENANT_A)
                self.assertEqual(params[1], TENANT_A)
                return [], 0
            raise AssertionError(f"unexpected SQL: {q}")

        conn = _SpyConn(_rest_handler, autocommit=True)
        self.assertEqual(lifecycle_mod.rest_holds(conn.cursor(), tenant_id=upper_t, card_id=braced_c), [])
        self.assertEqual(lifecycle_mod.complete_recalls(conn, tenant_id=uuid_t), 0)

        with mock.patch.object(lifecycle_mod, "commit_action") as mock_commit:
            self.assertTrue(lifecycle_mod.complete_protect(conn.cursor(), tenant_id=uuid_t, card_id=braced_c))
            args = mock_commit.call_args.args
            self.assertIs(type(args[1]), str)
            self.assertEqual(args[1], TENANT_A)
            self.assertIs(type(args[2]), str)
            self.assertEqual(args[2], CARD_ID)

        def _resolve_handler(q: str, params):
            if q == "SELECT spine.current_tenant()":
                return [(TENANT_A,)], 1
            if q.startswith("UPDATE spine.notices SET state = %s"):
                self.assertIs(type(params[1]), str)
                self.assertEqual(params[1], TENANT_A)
                self.assertIs(type(params[2]), str)
                self.assertEqual(params[2], NOTICE_ID)
                return [(UUID(NOTICE_ID), UUID(CARD_ID), None, None)], 1
            if q.startswith("UPDATE spine.delivery_projections"):
                return [], 0
            if q.startswith("UPDATE spine.audiences"):
                return [], 1
            if q.startswith("INSERT INTO spine.event_staging"):
                return [], 1
            raise AssertionError(f"unexpected SQL: {q}")

        conn_res = _SpyConn(_resolve_handler, autocommit=True)
        with (
            mock.patch.object(lifecycle_mod, "lock_notice_parent") as mock_lock,
            mock.patch.object(lifecycle_mod, "complete_protect", return_value=True),
        ):
            out = lifecycle_mod.resolve_notice(
                conn_res, tenant_id=upper_t, notice_id=hex_n,
                actor_ref="ops-lead", reason="incident cleared",
            )
            self.assertEqual(out["notice_id"], NOTICE_ID)
            self.assertIs(type(mock_lock.call_args.kwargs["tenant_id"]), str)
            self.assertEqual(mock_lock.call_args.kwargs["tenant_id"], TENANT_A)
            self.assertIs(type(mock_lock.call_args.kwargs["notice_id"]), str)
            self.assertEqual(mock_lock.call_args.kwargs["notice_id"], NOTICE_ID)


class ProactiveHardeningTests(unittest.TestCase):
    """Proactive audit checks: metaclass `__eq__` on `_assert_digest`,
    `HostileBool` and `HostileEq` on `_assert_union`, and `FlipTz` on
    `expire_due_notices(now=...)` / `_end_notice(due_before=...)`."""

    def test_assert_digest_rejects_metaclass_eq_spoofer(self):
        with self.assertRaises(ValueError):
            ApprovalToken(
                _ISSUED,
                tenant_id=TENANT_A,
                approval_id=APPROVAL_ID,
                token_id=TOKEN_ID,
                kind="case",
                digest=_ForgedDigest(),
                policy=None,
            )

    def test_assert_union_does_not_invoke_hostile_bool_or_hostile_repr_or_hostile_eq(self):
        with self.assertRaises(ValueError):
            ApprovalToken(
                _ISSUED,
                tenant_id=TENANT_A,
                approval_id=APPROVAL_ID,
                token_id=TOKEN_ID,
                kind="case",
                digest=DIGEST,
                policy=_HostileBool(),
            )
        with self.assertRaises(ValueError):
            ApprovalToken(
                _ISSUED,
                tenant_id=TENANT_A,
                approval_id=APPROVAL_ID,
                token_id=TOKEN_ID,
                kind=_HostileRepr(),
                digest=DIGEST,
                policy=None,
            )
        hostile_policy = {
            "criteria_version": _HostileEq(),
            "tolerance_bands": {"members": 5},
            "template": "tpl/v1",
            "expiry": "2099-03-01T00:00:00+00:00",
            "revocation": "rev-1",
            "approver_ref": APPROVER,
        }
        with self.assertRaises(ValueError):
            ApprovalToken(
                _ISSUED,
                tenant_id=TENANT_A,
                approval_id=APPROVAL_ID,
                token_id=TOKEN_ID,
                kind="addition_policy",
                digest=DIGEST,
                policy=hostile_policy,
            )

    def test_expire_due_notices_normalizes_now_with_single_utcoffset_and_rejects_naive_and_subclass(self):
        bound_nows: list[object] = []

        def _sweep_handler(q: str, params):
            if q == "SELECT spine.current_tenant()":
                return [(TENANT_A,)], 1
            if q.startswith("SELECT notice_id, state, expiry FROM spine.notices"):
                bound_nows.append(params["now"])
                return [], 0
            raise AssertionError(f"unexpected SQL: {q}")

        # FlipTz: single utcoffset() call -> converts cleanly using call 1 (UTC) without calling call 2!
        flip = _FlipTz()
        dt_flip = datetime(2026, 8, 6, 14, 0, tzinfo=flip)
        conn_flip = _SpyConn(_sweep_handler, autocommit=False)
        self.assertEqual(lifecycle_mod.expire_due_notices(conn_flip, tenant_id=TENANT_A, now=dt_flip), [])
        self.assertEqual(flip.calls, 1)
        self.assertEqual(len(bound_nows), 1)
        self.assertIs(type(bound_nows[0]), datetime)
        self.assertEqual(bound_nows[0], datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc))
        self.assertIs(bound_nows[0].tzinfo, timezone.utc)

        # Custom fixed non-UTC offset: converted in one utcoffset() call to plain UTC.
        once = _OffsetOnceTz(timedelta(hours=-4))
        dt_once = datetime(2026, 8, 6, 10, 0, tzinfo=once)
        conn_once = _SpyConn(_sweep_handler, autocommit=False)
        self.assertEqual(lifecycle_mod.expire_due_notices(conn_once, tenant_id=TENANT_A, now=dt_once), [])
        self.assertEqual(once.calls, 1)
        self.assertEqual(bound_nows[-1], datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc))

        # Naive datetime and datetime subclass are refused fail-closed.
        for bad_now in (
            datetime(2026, 8, 6, 14, 0),
            _DatetimeSubclass(2026, 8, 6, 14, 0, tzinfo=timezone.utc),
            "2026-08-06T14:00:00+00:00",
        ):
            conn_bad = _SpyConn(_sweep_handler, autocommit=False)
            with self.assertRaises(ValueError):
                lifecycle_mod.expire_due_notices(conn_bad, tenant_id=TENANT_A, now=bad_now)
            self.assertIs(conn_bad.info.transaction_status, pq.TransactionStatus.IDLE)


class LocalAttackerR1RegressionTests(unittest.TestCase):
    """Fail-first regression witnesses for Local Brutal Attacker R1 findings
    (P1-1, P1-2, P2-3, P2-4, P2-5)."""

    def test_p1_1_forged_object_new_uuid_rejected_with_value_error(self):
        """[P1-1]: Forged `object.__new__(UUID)` with missing, non-int, bool,
        negative, or >= 2^128 `int` must raise `ValueError` with 0 SQL."""
        forged_uninit = object.__new__(UUID)

        forged_overflow = object.__new__(UUID)
        object.__setattr__(forged_overflow, "int", (1 << 128) + 1)

        forged_exact_2_128 = object.__new__(UUID)
        object.__setattr__(forged_exact_2_128, "int", 1 << 128)

        forged_negative = object.__new__(UUID)
        object.__setattr__(forged_negative, "int", -1)

        forged_non_int = object.__new__(UUID)
        object.__setattr__(forged_non_int, "int", "not-an-int")

        forged_bool = object.__new__(UUID)
        object.__setattr__(forged_bool, "int", True)

        forged_cases = [
            ("uninitialized", forged_uninit),
            ("overflow_gt_2_128", forged_overflow),
            ("exact_2_128", forged_exact_2_128),
            ("negative", forged_negative),
            ("non_int", forged_non_int),
            ("bool_int", forged_bool),
        ]
        for label, bad_uuid in forged_cases:
            with self.subTest(case=label):
                conn = _SpyConn(autocommit=True)
                with self.assertRaises(ValueError):
                    load_token(conn, tenant_id=bad_uuid, token_id=TOKEN_ID)
                self.assertEqual(conn.executed, [])
                with self.assertRaises(ValueError):
                    lifecycle_mod.complete_recalls(conn, tenant_id=bad_uuid)
                self.assertEqual(conn.executed, [])

    def test_p1_2_evil_eq_meta_uses_type_hash_without_poisoning_abc_buffer_cache(self):
        """[P1-2]: `_EvilEqMeta.__hash__` must be `type.__hash__`, never
        `hash(bytes)`, so `ABCMeta` / `collections.abc.Buffer` caches are never
        poisoned across tests in the same process."""
        self.assertIs(_EvilEqMeta.__hash__, type.__hash__)
        self.assertNotEqual(hash(_ForgedDigest), hash(bytes))
        self.assertFalse(issubclass(_ForgedDigest, collections.abc.Buffer))
        self.assertTrue(isinstance(b"abc", collections.abc.Buffer))

    def test_p2_3_hostile_tzinfo_raising_utcoffset_converts_to_value_error(self):
        """[P2-3]: A hostile `tzinfo.utcoffset()` raising `RuntimeError` or
        `TypeError` on `expire_due_notices(now=...)` or `_end_notice(due_before=...)`
        must fail closed with `ValueError` and leave `conn` `IDLE`."""
        for exc in (RuntimeError("tz boom"), TypeError("bad tz")):
            with self.subTest(exc=type(exc).__name__):
                dt = datetime(2026, 8, 6, 14, 0, tzinfo=_ExplodingTz(exc))
                conn = _SpyConn(autocommit=False)
                with self.assertRaises(ValueError):
                    lifecycle_mod.expire_due_notices(conn, tenant_id=TENANT_A, now=dt)
                self.assertIs(conn.info.transaction_status, pq.TransactionStatus.IDLE)
                conn2 = _SpyConn(autocommit=False)
                with self.assertRaises(ValueError):
                    lifecycle_mod._end_notice(
                        conn2,
                        tenant_id=TENANT_A,
                        notice_id=NOTICE_ID,
                        actor_ref="ops-lead",
                        reason="clock check",
                        act="expire",
                        require_due=True,
                        due_before=dt,
                    )
                self.assertIs(conn2.info.transaction_status, pq.TransactionStatus.IDLE)

    def test_p2_4_end_notice_enforces_session_tenant_before_act_and_actor_type(self):
        """[P2-4]: Wrong or unset session tenant must raise tenancy `ValueError`
        BEFORE `_end_notice` complains about invalid `act` or `actor_type`."""
        for session_tenant, expected_phrase in (
            (TENANT_B, "session's tenant"),
            (None, "no tenant context"),
        ):
            def _handler(q: str, _params, st=session_tenant):
                if q == "SELECT spine.current_tenant()":
                    return [(st,)], 1
                raise AssertionError(f"unexpected SQL: {q}")

            for case_label, bad_kwargs in (
                ("bogus_act", {"act": "bogus_act", "actor_type": "human"}),
                ("hostile_act", {"act": _HostileRepr(), "actor_type": "human"}),
                ("bogus_actor_type", {"act": "resolve", "actor_type": "bogus_actor"}),
                ("hostile_actor_type", {"act": "resolve", "actor_type": _HostileRepr()}),
            ):
                with self.subTest(session_tenant=session_tenant, case=case_label):
                    conn = _SpyConn(_handler, autocommit=False)
                    with self.assertRaises(ValueError) as caught:
                        lifecycle_mod._end_notice(
                            conn,
                            tenant_id=TENANT_A,
                            notice_id=NOTICE_ID,
                            actor_ref="ops-lead",
                            reason="ok",
                            **bad_kwargs,
                        )
                    self.assertIn(expected_phrase, str(caught.exception).lower())
                    self.assertEqual([q for q, _ in conn.executed], ["SELECT spine.current_tenant()"])
                    self.assertEqual(conn.rollbacks, 1)
                    self.assertIs(conn.info.transaction_status, pq.TransactionStatus.IDLE)

    def test_p2_5_idle_missing_autocommit_and_addition_policy_none_digest_fail_closed(self):
        """[P2-5]: `_read_only_tx_if_idle` fails closed with `RuntimeError` when
        `IDLE` lacks `autocommit`, and `load_token` fails closed with `ValueError`
        when `kind='addition_policy'` has `digest=None`."""
        class _IdleNoAutocommitConn:
            closed = False
            broken = False
            info = SimpleNamespace(transaction_status=pq.TransactionStatus.IDLE)

            def cursor(self):
                raise AssertionError("cursor must not open when autocommit is missing")

            def transaction(self):
                raise AssertionError("transaction must not open when autocommit is missing")

        with self.assertRaises(RuntimeError):
            load_token(_IdleNoAutocommitConn(), tenant_id=TENANT_A, token_id=TOKEN_ID)
        with self.assertRaises(RuntimeError):
            snapshot_commitment(_IdleNoAutocommitConn(), tenant_id=TENANT_A, snapshot_id=SNAP_ID)

        policy = {
            "criteria_version": "v1",
            "tolerance_bands": {"members": 10},
            "template": "tpl/v1",
            "expiry": "2099-03-01T00:00:00+00:00",
            "revocation": "rev-1",
            "approver_ref": APPROVER,
        }

        def _none_digest_handler(q: str, _params):
            if q == "SELECT spine.current_tenant()":
                return [(TENANT_A,)], 1
            if q.startswith("SELECT t.tenant_id, t.approval_id, t.token_id"):
                return [
                    (TENANT_A, APPROVAL_ID, TOKEN_ID, "addition_policy", None, policy, None, DIGEST)
                ], 1
            raise AssertionError(f"unexpected SQL: {q}")

        conn = _SpyConn(_none_digest_handler, autocommit=False)
        with self.assertRaises(ValueError):
            load_token(conn, tenant_id=TENANT_A, token_id=TOKEN_ID)
        self.assertIs(conn.info.transaction_status, pq.TransactionStatus.IDLE)


if __name__ == "__main__":
    unittest.main()
