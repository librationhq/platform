"""Batch 55S/T fail-first zero-DB unit tests for #3509 and #3510.

Pure stdlib + psycopg.pq enum (zero DB, zero sockets, fictional data only:
`example.edu`, `+120155501xx`).

Witnesses:
  - #3509 [P1] (`packages/spine/notify/compose.py` & `living_audience.py`):
      1. `_require_idle_for_compose()` (`compose.py`) and
         `_is_non_autocommit_idle()` (`compose.py` & `living_audience.py`)
         fail closed on `closed=1`, `closed=True`, `broken=True`, `broken=1`,
         hostile `__bool__` flags, missing/`None` `conn.info`, missing/`None`
         `transaction_status`, `0`, `0.0`, `False`, `FlipEq()`, and metaclass
         `__eq__` spoofed statuses, requiring strict
         `type(status) is _PgTransactionStatus and status is _PG_TX_IDLE`.
      2. `compose_notice()` validates session tenant before IDLE / bool
         checks on `INTRANS` connections without opening a nested savepoint
         (`conn.transaction()`), validates `type(harm_correction) is bool`
         before gating `_require_idle_for_compose()`, and refuses truthy
         non-bool `harm_correction="false"` / `1` on `INTRANS` without
         entering `conn.transaction()`.
      3. `compose_notice()` fails closed when `SHOW transaction_isolation`
         returns `None`, an empty row, or a `str` subclass (`AlwaysEqStr`),
         and never invokes `repr()` (`HostileRepr`) on `iso_row[0]`,
         `audience_idx`, or `urgency`.
      4. `record_approval()` enforces `type(k) is str` for every key in
         `authorized_by` before building the key set or dict (preventing
         `EvilKeyStr.__hash__`/`__eq__` execution), and enforces strict
         `type(require_recipients) is bool` (preventing `0`, `""`, `[]` from
         disabling the §5.2 zero-recipient approval gate).
  - #3510 [P2] (`packages/spine/notify/twilio_shape.py`):
      1. `_seconds()` uses strict pointer identity (`type(value) is int or
         type(value) is float`), defeating metaclass `__eq__` `FlipDeadline`
         (`NaN`, `1e10`, `inf`, `-1.0`, `5.0`) bypasses of `TwilioShapedSms`
         `[DEADLINE_FLOOR=0.25, DEADLINE_CEILING=30.0]` bounds.
"""
from __future__ import annotations

import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from psycopg.pq import TransactionStatus  # noqa: E402

from packages.spine.notify import compose as compose_mod  # noqa: E402
from packages.spine.notify import living_audience as la_mod  # noqa: E402
from packages.spine.notify import twilio_shape  # noqa: E402
from packages.spine.notify.templates import Selection  # noqa: E402

T_A = "00000000-0000-4000-8000-000000005501"
T_B = "00000000-0000-4000-8000-000000005502"
CARD_1 = "00000000-0000-4000-8000-000000005511"
NOTICE_1 = "00000000-0000-4000-8000-000000005521"
SNAP_1 = "00000000-0000-4000-8000-000000005531"
OP_1 = "00000000-0000-4000-8000-000000005541"
EXPIRY = datetime(2026, 12, 20, 12, 0, tzinfo=timezone.utc)

ACCOUNT = "fictional-account-batch55t"
SECRET = "fictional-secret-placeholder-batch55t"
SENDER = "+12015550100"


class _HostileReprBoom(RuntimeError):
    pass


class _FlipEq:
    """Custom equality object that claims equality with TransactionStatus.IDLE / 0."""

    def __eq__(self, other: object) -> bool:
        return True


class _MetaMatchesStatus(type):
    def __eq__(cls, other: object) -> bool:
        return other is TransactionStatus or other is int


class _MetaSpoofedStatus(metaclass=_MetaMatchesStatus):
    def __eq__(self, other: object) -> bool:
        return True


class _HostileBoolFlag:
    def __bool__(self) -> bool:
        raise AssertionError("untrusted __bool__ on closed/broken/harm_correction must not run")


class _AlwaysEqStr(str):
    def __eq__(self, other: object) -> bool:
        return True

    def __ne__(self, other: object) -> bool:
        return False


class _HostileReprStr(str):
    def __repr__(self) -> str:
        raise _HostileReprBoom("hostile __repr__ invoked on str subclass")


class _HostileReprInt(int):
    def __repr__(self) -> str:
        raise _HostileReprBoom("hostile __repr__ invoked on int subclass")


class _HostileReprObj:
    def __repr__(self) -> str:
        raise _HostileReprBoom("hostile __repr__ invoked on object")


class _IntSub(int):
    pass


class _FloatSub(float):
    pass


class _EvilKeyStr(str):
    """str subclass whose __hash__ and __eq__ record/explode if evaluated after dict snapshot."""

    hash_calls = 0
    eq_calls = 0

    def __hash__(self) -> int:
        type(self).hash_calls += 1
        return super().__hash__()

    def __eq__(self, other: object) -> bool:
        type(self).eq_calls += 1
        return super().__eq__(other)


class _FlipDeadlineMeta(type):
    """Metaclass whose __eq__ matches builtin float/int to defeat `type(v) in (int, float)`."""

    def __eq__(cls, other: object) -> bool:
        return other is float or other is int


class _FlipDeadline(metaclass=_FlipDeadlineMeta):
    """Hostile deadline object passing `isfinite`, range, and `<=`, then returning bad float."""

    def __init__(self, payload: float) -> None:
        self._payload = payload
        self._float_calls = 0

    def __float__(self) -> float:
        self._float_calls += 1
        # Call #1 (math.isfinite): finite 5.0; Call #2+ (float(...) at storage): hostile payload
        return 5.0 if self._float_calls == 1 else self._payload

    def __ge__(self, other: object) -> bool:
        return True

    def __le__(self, other: object) -> bool:
        return True


def _make_compose_stub(
    *,
    session_tenant: str | None = T_A,
    isolation_row: tuple | None = ("read committed",),
    autocommit: bool = True,
    closed: object = False,
    broken: object = False,
    info: object = None,
    set_default_info: bool = True,
    initial_status: object = TransactionStatus.IDLE,
    snapshot_rcount: int | None = 0,
):
    sql_log: list[tuple[str, object]] = []
    tx_events: list[str] = []

    class _Cur:
        def __init__(self) -> None:
            self._one = None
            self._many: list[tuple] = []

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def execute(self, sql, params=None):
            s = " ".join(str(sql).split())
            sql_log.append((s, params))
            self._one = None
            self._many = []
            if s == "SELECT spine.current_tenant()":
                self._one = (session_tenant,)
            elif s == "SET TRANSACTION READ ONLY":
                return
            elif s == "SHOW transaction_isolation":
                self._one = isolation_row
            elif s.startswith("SELECT card_id, audience_idx, state, harm_correction, approval_id FROM spine.notices"):
                self._one = (CARD_1, 0, "draft", False, None)
            elif s.startswith("SELECT snapshot_id, recipient_count FROM spine.impact_snapshots"):
                self._one = (SNAP_1, snapshot_rcount)
            elif "FROM spine.impact_snapshots" in s:
                self._one = (1,)
            elif s.startswith("SELECT overlay FROM spine.cards"):
                self._one = ("none",)
            elif "FROM spine.reports" in s and "FOR SHARE" in s:
                self._many = []
            elif "FROM spine.reports" in s and "tripwire_lexicon" in s:
                self._one = None
            elif "pg_try_advisory_xact_lock_shared" in s:
                self._one = (True,)
            elif "FROM spine.intake_overflow" in s:
                self._one = (False,)
            elif s.startswith("SELECT 1 FROM spine.cards") and "FOR NO KEY UPDATE" in s:
                self._one = (1,)
            elif s.startswith("INSERT INTO spine.notices"):
                self._one = (NOTICE_1,)
            elif s.startswith("INSERT INTO spine.event_staging"):
                return
            else:
                raise AssertionError(f"unexpected SQL in batch55st stub: {s}")

        def fetchone(self):
            return self._one

        def fetchall(self):
            return list(self._many)

    class _Conn:
        def __init__(self) -> None:
            self.autocommit = autocommit
            self.closed = closed
            self.broken = broken
            if set_default_info:
                self.info = SimpleNamespace(transaction_status=initial_status)
            elif info is not _OMIT:
                self.info = info

        def transaction(self):
            outer = self

            class _Tx:
                def __enter__(self_tx):
                    tx_events.append("tx_enter")
                    if hasattr(outer, "info") and outer.info is not None:
                        outer._prev_status = getattr(outer.info, "transaction_status", None)
                        outer.info.transaction_status = TransactionStatus.INTRANS
                    return self_tx

                def __exit__(self_tx, exc_type, exc, tb):
                    tx_events.append("tx_rollback" if exc_type else "tx_commit")
                    if hasattr(outer, "info") and outer.info is not None:
                        outer.info.transaction_status = getattr(
                            outer, "_prev_status", TransactionStatus.IDLE
                        )
                    return False

            return _Tx()

        def cursor(self):
            return _Cur()

    return _Conn(), sql_log, tx_events


_OMIT = object()


class Issue3509ComposeAndLivingAudienceTest(unittest.TestCase):
    """[P1] #3509: strict connection-state fail-closed, ordering, isolation, HostileRepr, and record_approval."""

    def test_3509_require_idle_for_compose_fails_closed_on_all_bad_states(self) -> None:
        bad_conns = [
            ("closed=1", SimpleNamespace(closed=1, broken=False, info=SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
            ("closed=True", SimpleNamespace(closed=True, broken=False, info=SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
            ("closed=HostileBool", SimpleNamespace(closed=_HostileBoolFlag(), broken=False, info=SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
            ("broken=True", SimpleNamespace(closed=False, broken=True, info=SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
            ("broken=1", SimpleNamespace(closed=False, broken=1, info=SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
            ("broken=HostileBool", SimpleNamespace(closed=False, broken=_HostileBoolFlag(), info=SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
            ("missing_info", SimpleNamespace(closed=False, broken=False)),
            ("info=None", SimpleNamespace(closed=False, broken=False, info=None)),
            ("missing_transaction_status", SimpleNamespace(closed=False, broken=False, info=SimpleNamespace())),
            ("transaction_status=None", SimpleNamespace(closed=False, broken=False, info=SimpleNamespace(transaction_status=None))),
            ("transaction_status=0", SimpleNamespace(closed=False, broken=False, info=SimpleNamespace(transaction_status=0))),
            ("transaction_status=0.0", SimpleNamespace(closed=False, broken=False, info=SimpleNamespace(transaction_status=0.0))),
            ("transaction_status=False", SimpleNamespace(closed=False, broken=False, info=SimpleNamespace(transaction_status=False))),
            ("transaction_status=FlipEq", SimpleNamespace(closed=False, broken=False, info=SimpleNamespace(transaction_status=_FlipEq()))),
            ("transaction_status=MetaSpoof", SimpleNamespace(closed=False, broken=False, info=SimpleNamespace(transaction_status=_MetaSpoofedStatus()))),
            ("transaction_status=INTRANS", SimpleNamespace(closed=False, broken=False, info=SimpleNamespace(transaction_status=TransactionStatus.INTRANS))),
            ("transaction_status=INERROR", SimpleNamespace(closed=False, broken=False, info=SimpleNamespace(transaction_status=TransactionStatus.INERROR))),
            ("transaction_status=UNKNOWN", SimpleNamespace(closed=False, broken=False, info=SimpleNamespace(transaction_status=TransactionStatus.UNKNOWN))),
        ]
        for label, bad_conn in bad_conns:
            with self.subTest(case=label):
                with self.assertRaises(ValueError):
                    compose_mod._require_idle_for_compose(bad_conn)

        # Positive controls: psycopg3 (closed=False, broken=False) and psycopg2 (closed=0)
        ok_p3 = SimpleNamespace(
            closed=False,
            broken=False,
            info=SimpleNamespace(transaction_status=TransactionStatus.IDLE),
        )
        ok_p2 = SimpleNamespace(
            closed=0,
            info=SimpleNamespace(transaction_status=TransactionStatus.IDLE),
        )
        self.assertIsNone(compose_mod._require_idle_for_compose(ok_p3))
        self.assertIsNone(compose_mod._require_idle_for_compose(ok_p2))

    def test_3509_is_non_autocommit_idle_fails_closed_in_compose_and_living_audience(self) -> None:
        bad_conns = [
            ("closed=1", SimpleNamespace(autocommit=False, closed=1, broken=False, info=SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
            ("closed=True", SimpleNamespace(autocommit=False, closed=True, broken=False, info=SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
            ("closed=HostileBool", SimpleNamespace(autocommit=False, closed=_HostileBoolFlag(), broken=False, info=SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
            ("broken=True", SimpleNamespace(autocommit=False, closed=False, broken=True, info=SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
            ("broken=1", SimpleNamespace(autocommit=False, closed=False, broken=1, info=SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
            ("broken=HostileBool", SimpleNamespace(autocommit=False, closed=False, broken=_HostileBoolFlag(), info=SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
            ("missing_info", SimpleNamespace(autocommit=False, closed=False, broken=False)),
            ("info=None", SimpleNamespace(autocommit=False, closed=False, broken=False, info=None)),
            ("status=None", SimpleNamespace(autocommit=False, closed=False, broken=False, info=SimpleNamespace(transaction_status=None))),
            ("status=0", SimpleNamespace(autocommit=False, closed=False, broken=False, info=SimpleNamespace(transaction_status=0))),
            ("status=0.0", SimpleNamespace(autocommit=False, closed=False, broken=False, info=SimpleNamespace(transaction_status=0.0))),
            ("status=False", SimpleNamespace(autocommit=False, closed=False, broken=False, info=SimpleNamespace(transaction_status=False))),
            ("status=FlipEq", SimpleNamespace(autocommit=False, closed=False, broken=False, info=SimpleNamespace(transaction_status=_FlipEq()))),
            ("status=MetaSpoof", SimpleNamespace(autocommit=False, closed=False, broken=False, info=SimpleNamespace(transaction_status=_MetaSpoofedStatus()))),
            ("status=INTRANS", SimpleNamespace(autocommit=False, closed=False, broken=False, info=SimpleNamespace(transaction_status=TransactionStatus.INTRANS))),
            ("autocommit=True", SimpleNamespace(autocommit=True, closed=False, broken=False, info=SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
            ("autocommit=0", SimpleNamespace(autocommit=0, closed=False, broken=False, info=SimpleNamespace(transaction_status=TransactionStatus.IDLE))),
        ]
        for mod_name, fn in (
            ("compose", compose_mod._is_non_autocommit_idle),
            ("living_audience", la_mod._is_non_autocommit_idle),
        ):
            for label, bad_conn in bad_conns:
                with self.subTest(module=mod_name, case=label):
                    self.assertFalse(fn(bad_conn))

            ok_conn = SimpleNamespace(
                autocommit=False,
                closed=False,
                broken=False,
                info=SimpleNamespace(transaction_status=TransactionStatus.IDLE),
            )
            with self.subTest(module=mod_name, case="valid_idle"):
                self.assertTrue(fn(ok_conn))

    def test_3509_compose_notice_ordering_no_pre_tenancy_or_pre_bool_inversion(self) -> None:
        # 1) Wrong-tenant INTRANS ordinary call MUST raise session-tenant ValueError BEFORE IDLE
        #    and MUST NOT enter conn.transaction() (zero savepoints)!
        conn_wt, sql_wt, tx_wt = _make_compose_stub(
            session_tenant=T_B,
            initial_status=TransactionStatus.INTRANS,
        )
        with self.assertRaisesRegex(ValueError, "session's tenant"):
            compose_mod.compose_notice(
                conn_wt,
                tenant_id=T_A,
                card_id=CARD_1,
                audience_idx=0,
                owner_ref="ops-lead",
                entities=["bldg-aspen"],
                urgency="routine",
                harm_correction=False,
            )
        self.assertEqual(tx_wt, [], "wrong-tenant INTRANS must not open a savepoint")
        self.assertEqual([s for s, _ in sql_wt], ["SELECT spine.current_tenant()"])

        # 2) Truthy non-bool harm_correction ("false", 1, HostileBoolFlag) on INTRANS
        #    MUST raise strict-bool ValueError WITHOUT entering conn.transaction()!
        for bad_hc in ("false", 1, _HostileBoolFlag()):
            with self.subTest(bad_harm_correction=type(bad_hc).__name__):
                conn_nb, sql_nb, tx_nb = _make_compose_stub(
                    session_tenant=T_A,
                    initial_status=TransactionStatus.INTRANS,
                )
                with self.assertRaisesRegex(ValueError, "harm_correction must be a strict bool"):
                    compose_mod.compose_notice(
                        conn_nb,
                        tenant_id=T_A,
                        card_id=CARD_1,
                        audience_idx=0,
                        owner_ref="ops-lead",
                        entities=["bldg-aspen"],
                        urgency="urgent",
                        harm_correction=bad_hc,  # type: ignore[arg-type]
                    )
                self.assertEqual(
                    tx_nb,
                    [],
                    "non-bool harm_correction on INTRANS must refuse before conn.transaction() savepoint",
                )
                self.assertEqual([s for s, _ in sql_nb], ["SELECT spine.current_tenant()"])

        # 3) Matching-tenant INTRANS with harm_correction=False raises IDLE WITHOUT savepoint
        conn_in, sql_in, tx_in = _make_compose_stub(
            session_tenant=T_A,
            initial_status=TransactionStatus.INTRANS,
        )
        with self.assertRaisesRegex(ValueError, "IDLE"):
            compose_mod.compose_notice(
                conn_in,
                tenant_id=T_A,
                card_id=CARD_1,
                audience_idx=0,
                owner_ref="ops-lead",
                entities=["bldg-aspen"],
                urgency="routine",
                harm_correction=False,
            )
        self.assertEqual(tx_in, [], "ordinary INTRANS must refuse before conn.transaction() savepoint")
        self.assertEqual([s for s, _ in sql_in], ["SELECT spine.current_tenant()"])

        # 3b) Flipping info.transaction_status property (INTRANS on read #1 -> IDLE on read #2)
        #     MUST NOT bypass the IDLE refusal via double-read TOCTOU!
        class _FlippingInfo:
            def __init__(self) -> None:
                self.reads = 0

            @property
            def transaction_status(self):
                self.reads += 1
                return (
                    TransactionStatus.INTRANS
                    if self.reads == 1
                    else TransactionStatus.IDLE
                )

        flip_info = _FlippingInfo()
        conn_flip, _, tx_flip = _make_compose_stub(
            session_tenant=T_A,
            set_default_info=False,
            info=flip_info,
        )
        with self.assertRaisesRegex(ValueError, "IDLE"):
            compose_mod.compose_notice(
                conn_flip,
                tenant_id=T_A,
                card_id=CARD_1,
                audience_idx=0,
                owner_ref="ops-lead",
                entities=["bldg-aspen"],
                urgency="routine",
                harm_correction=False,
            )
        self.assertEqual(tx_flip, [], "flipping transaction_status must not enter savepoint")
        self.assertEqual(flip_info.reads, 1, "transaction_status must be snapshotted once")

        # 4) Wrong-tenant IDLE with harm_correction="false" still raises session-tenant first
        conn_idle_wt, _, tx_idle_wt = _make_compose_stub(
            session_tenant=T_B,
            autocommit=False,
            initial_status=TransactionStatus.IDLE,
        )
        with self.assertRaisesRegex(ValueError, "session's tenant"):
            compose_mod.compose_notice(
                conn_idle_wt,
                tenant_id=T_A,
                card_id=CARD_1,
                audience_idx=0,
                owner_ref="ops-lead",
                entities=["bldg-aspen"],
                urgency="urgent",
                harm_correction="false",  # type: ignore[arg-type]
            )
        self.assertEqual(tx_idle_wt, ["tx_enter", "tx_rollback"])
        self.assertIs(conn_idle_wt.info.transaction_status, TransactionStatus.IDLE)

        # 5) Positive control: matching-tenant INTRANS with harm_correction=True succeeds (confession outer tx)
        conn_hc, sql_hc, tx_hc = _make_compose_stub(
            session_tenant=T_A,
            initial_status=TransactionStatus.INTRANS,
        )
        fake_sel = Selection("rel/v1", "confession.urgent", {"campus": "Meridian"})
        with mock.patch.object(compose_mod, "select_and_fill", return_value=fake_sel):
            nid = compose_mod.compose_notice(
                conn_hc,
                tenant_id=T_A,
                card_id=CARD_1,
                audience_idx=0,
                owner_ref="dean-rivera",
                entities=[],
                urgency="urgent",
                safety_adjacent=True,
                harm_correction=True,
            )
        self.assertEqual(nid, NOTICE_1)
        self.assertEqual(tx_hc, ["tx_enter", "tx_commit"])
        # Tenant check runs once (not duplicated)
        self.assertEqual(
            sum(1 for s, _ in sql_hc if s == "SELECT spine.current_tenant()"),
            1,
        )

    def test_3509_compose_notice_isolation_fail_closed_and_no_hostile_repr(self) -> None:
        # 1) SHOW transaction_isolation returning None, empty tuple, AlwaysEqStr, HostileReprStr/Obj
        for label, bad_row in (
            ("none_row", None),
            ("empty_row", ()),
            ("always_eq_str", (_AlwaysEqStr("repeatable read"),)),
            ("hostile_repr_str", (_HostileReprStr("repeatable read"),)),
            ("hostile_repr_obj", (_HostileReprObj(),)),
        ):
            with self.subTest(isolation_case=label):
                conn, _, _ = _make_compose_stub(isolation_row=bad_row)
                with self.assertRaisesRegex(ValueError, "READ COMMITTED"):
                    compose_mod.compose_notice(
                        conn,
                        tenant_id=T_A,
                        card_id=CARD_1,
                        audience_idx=0,
                        owner_ref="ops-lead",
                        entities=["bldg-aspen"],
                        urgency="routine",
                    )

        # 2) HostileRepr on audience_idx must raise ValueError without invoking __repr__()
        for bad_idx in (_HostileReprInt(-1), _HostileReprInt(0), _HostileReprObj()):
            with self.subTest(audience_idx=type(bad_idx).__name__):
                conn, _, _ = _make_compose_stub()
                with self.assertRaises(ValueError) as ctx:
                    compose_mod.compose_notice(
                        conn,
                        tenant_id=T_A,
                        card_id=CARD_1,
                        audience_idx=bad_idx,  # type: ignore[arg-type]
                        owner_ref="ops-lead",
                        entities=["bldg-aspen"],
                        urgency="routine",
                    )
                self.assertIn(type(bad_idx).__name__, str(ctx.exception))

        # 3) HostileRepr on urgency must raise ValueError without invoking __repr__()
        for bad_urg in (_HostileReprStr("routine"), _HostileReprStr("bad"), _HostileReprObj()):
            with self.subTest(urgency=type(bad_urg).__name__):
                conn, _, _ = _make_compose_stub()
                with self.assertRaises(ValueError) as ctx:
                    compose_mod.compose_notice(
                        conn,
                        tenant_id=T_A,
                        card_id=CARD_1,
                        audience_idx=0,
                        owner_ref="ops-lead",
                        entities=["bldg-aspen"],
                        urgency=bad_urg,  # type: ignore[arg-type]
                    )
                self.assertIn(type(bad_urg).__name__, str(ctx.exception))

    def test_3509_record_approval_rejects_evil_key_str_without_hash_or_eq(self) -> None:
        k_op = _EvilKeyStr("operator_id")
        k_handle = _EvilKeyStr("handle")
        auth_both = {k_op: OP_1, k_handle: "ops-lead"}
        auth_one = {"operator_id": OP_1, k_handle: "ops-lead"}

        for label, auth_dict in (("both_evil", auth_both), ("one_evil", auth_one)):
            with self.subTest(case=label):
                conn, _, _ = _make_compose_stub()
                # Reset counters right before record_approval (dict creation above already hashed)
                _EvilKeyStr.hash_calls = 0
                _EvilKeyStr.eq_calls = 0
                with self.assertRaises(ValueError):
                    compose_mod.record_approval(
                        conn,
                        tenant_id=T_A,
                        notice_id=NOTICE_1,
                        approver_ref="dean-rivera",
                        reason="Verified confession scope",
                        authorized_by=auth_dict,
                        expiry=EXPIRY,
                    )
                self.assertEqual(
                    _EvilKeyStr.hash_calls,
                    0,
                    "EvilKeyStr.__hash__ must never run inside record_approval",
                )
                self.assertEqual(
                    _EvilKeyStr.eq_calls,
                    0,
                    "EvilKeyStr.__eq__ must never run inside record_approval",
                )

    def test_3509_record_approval_enforces_strict_bool_require_recipients(self) -> None:
        # Falsy/non-bool values (0, "", [], None, 1, _IntSub(0)) MUST be rejected
        # rather than silently disabling the §5.2 zero-recipient approval gate!
        for bad_rr in (0, "", [], 1, None, _IntSub(0), _IntSub(1)):
            with self.subTest(require_recipients=repr(bad_rr)):
                conn, sql_log, tx_events = _make_compose_stub(
                    autocommit=False,
                    initial_status=TransactionStatus.IDLE,
                    snapshot_rcount=0,
                )
                with self.assertRaisesRegex(ValueError, "require_recipients must be a strict bool"):
                    compose_mod.record_approval(
                        conn,
                        tenant_id=T_A,
                        notice_id=NOTICE_1,
                        approver_ref="dean-rivera",
                        reason="Verified scope",
                        require_recipients=bad_rr,  # type: ignore[arg-type]
                    )
                self.assertEqual(tx_events, ["tx_enter", "tx_rollback"])
                self.assertIs(conn.info.transaction_status, TransactionStatus.IDLE)
                # Must refuse before querying spine.notices
                self.assertFalse(
                    any("FROM spine.notices" in s for s, _ in sql_log),
                    f"non-bool require_recipients reached spine.notices query: {sql_log}",
                )

        # Wrong-tenant with bad require_recipients=0 still fails on session tenant first!
        conn_wt, _, _ = _make_compose_stub(session_tenant=T_B)
        with self.assertRaisesRegex(ValueError, "session's tenant"):
            compose_mod.record_approval(
                conn_wt,
                tenant_id=T_A,
                notice_id=NOTICE_1,
                approver_ref="dean-rivera",
                reason="Verified scope",
                require_recipients=0,  # type: ignore[arg-type]
            )

        # Positive control: require_recipients=True refuses 0-recipient snapshot with §5.2 error
        conn_zero, _, _ = _make_compose_stub(snapshot_rcount=0)
        with self.assertRaisesRegex(ValueError, "zero-recipient"):
            compose_mod.record_approval(
                conn_zero,
                tenant_id=T_A,
                notice_id=NOTICE_1,
                approver_ref="dean-rivera",
                reason="Verified scope",
                require_recipients=True,
            )


class Issue3510TwilioShapeDeadlineStrictTypeTest(unittest.TestCase):
    """[P2] #3510: _seconds() defeats metaclass __eq__ FlipDeadline bypasses."""

    def test_3510_seconds_and_init_reject_metaclass_flip_deadline(self) -> None:
        hostile_values = [
            ("nan", _FlipDeadline(float("nan"))),
            ("pos_inf", _FlipDeadline(float("inf"))),
            ("neg_inf", _FlipDeadline(float("-inf"))),
            ("huge_1e10", _FlipDeadline(1e10)),
            ("negative", _FlipDeadline(-1.0)),
            ("in_range_spoof", _FlipDeadline(5.0)),
            ("int_sub", _IntSub(5)),
            ("float_sub", _FloatSub(5.0)),
            ("bool_true", True),
            ("bool_false", False),
        ]
        for label, bad in hostile_values:
            with self.subTest(case=label):
                self.assertFalse(twilio_shape._seconds(bad))
                with self.assertRaisesRegex(ValueError, "deadlines"):
                    twilio_shape.TwilioShapedSms(
                        port=9,
                        account=ACCOUNT,
                        secret=SECRET,
                        sender=SENDER,
                        connect_seconds=bad,  # type: ignore[arg-type]
                        total_seconds=10.0,
                    )
                with self.assertRaisesRegex(ValueError, "deadlines"):
                    twilio_shape.TwilioShapedSms(
                        port=9,
                        account=ACCOUNT,
                        secret=SECRET,
                        sender=SENDER,
                        connect_seconds=1.0,
                        total_seconds=bad,  # type: ignore[arg-type]
                    )

        # Combined FlipDeadline(NaN) + FlipDeadline(1e10) repro from #3510
        with self.assertRaisesRegex(ValueError, "deadlines"):
            twilio_shape.TwilioShapedSms(
                port=9,
                account=ACCOUNT,
                secret=SECRET,
                sender=SENDER,
                connect_seconds=_FlipDeadline(float("nan")),  # type: ignore[arg-type]
                total_seconds=_FlipDeadline(1e10),  # type: ignore[arg-type]
            )

    def test_3510_seconds_and_init_accept_exact_int_and_float_bounds(self) -> None:
        for connect_s, total_s in (
            (0.25, 0.25),
            (1, 5),
            (5.0, 20.0),
            (30, 30.0),
        ):
            with self.subTest(connect=connect_s, total=total_s):
                self.assertTrue(twilio_shape._seconds(connect_s))
                self.assertTrue(twilio_shape._seconds(total_s))
                sms = twilio_shape.TwilioShapedSms(
                    port=9,
                    account=ACCOUNT,
                    secret=SECRET,
                    sender=SENDER,
                    connect_seconds=connect_s,
                    total_seconds=total_s,
                )
                self.assertEqual(sms._connect_seconds, float(connect_s))
                self.assertEqual(sms._total_seconds, float(total_s))

        # Out-of-range exact floats/ints still refused
        for bad_pair in ((0.24, 5.0), (5.0, 30.01), (10.0, 5.0), (float("nan"), 5.0), (1.0, float("inf"))):
            with self.subTest(bad_pair=bad_pair):
                with self.assertRaisesRegex(ValueError, "deadlines"):
                    twilio_shape.TwilioShapedSms(
                        port=9,
                        account=ACCOUNT,
                        secret=SECRET,
                        sender=SENDER,
                        connect_seconds=bad_pair[0],
                        total_seconds=bad_pair[1],
                    )


if __name__ == "__main__":
    unittest.main()
