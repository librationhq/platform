"""Red-first zero-DB witnesses for Post-#3358 Escalation & Paging Hardening Wave
(55J + 53Q-escalation: #3199, #3200, #3467, #3468, #3469, #3470, #3471, #3472).

Failure modes proved without a database:
  #3199 [P1]  `escalation.open_task()` (when `opened_at=None`) stamps post-lock
              `clock_timestamp()` instead of pre-lock `DEFAULT now()`, and
              `escalation.resolve_stale_task()` stamps
              `GREATEST(clock_timestamp(), opened_at)` instead of frozen `now()`.
  #3200 [P1]  `escalation.sweep_appeal_clocks()` enforces READ COMMITTED
              isolation (`SHOW transaction_isolation` / `SHOW
              default_transaction_isolation` / `conn.isolation_level`) strictly
              after tenancy and before any write (including inside each
              per-appeal tx), refusing REPEATABLE READ / SERIALIZABLE with
              `ValueError` (never swallowed into `AppealClockPartial`).
  #3472 [P1]  `escalation.sweep_appeal_clocks()` `ON CONFLICT DO UPDATE`
              preserves `started_at = LEAST(spine.appeal_clocks.started_at,
              EXCLUDED.started_at)` alongside post-lock `clock_timestamp()`
              and `LEAST(..., a.created_at)` upper clamp so 0142:171 never
              trips when `OLD.started_at > clock_timestamp()`.
  #3467 [P1]  `paging.page_addressed_to()` validates `seat` via
              `is_canonical_operator_handle` after tenancy (rejecting
              `EvilSeatStr`, `None`, blank, invisible, padded, NUL, control,
              lone surrogates, over-64 chars, and `HostileRepr` without
              invoking `__repr__` and with zero 3-leg SQL scan) and requires
              `spine.operators.active` across all 3 SQL legs.
  #3470 [P1]  `paging.sweep_pages()` validates `callable(window_at)` and `now`
              (exact aware datetime, single `utcoffset()` call, exact
              `timedelta` within `[-15:59, +15:59]`, UTC overflow guard,
              rejecting `_NullOffsetTz`/subclasses/naive/hostile `tzinfo`)
              strictly after tenancy and BEFORE Arms 1-3 execute, and reports
              only `type(regime).__name__` (never raw `{regime!r}`).
  #3468 [P1]  `page_delivery._deliver_due()` gates primary dispatch on
              `has_visible_character(endpoint)` (failing over to eligible
              backup or `manual_required` instead of burning Try 1 as permanent
              refused); `page_delivery._escalate_one()` evaluates
              `max(m.revision)` once in ONE atomic SQL statement.
  #3469 [P1]  `page_delivery._connection()` enforces strict pointer identity
              (`type(status) is TransactionStatus and status is
              TransactionStatus.IDLE`), exact bool `closed is False`,
              `broken is False`, `autocommit is True`, and raises
              `RuntimeError` (never `AttributeError`) on `None`/missing `info`.
  #3471 [P2]  All 4 sweeps (`sweep_appeal_clocks`, `sweep_pages._guarded`,
              `escalate_due`, `expire_backups`) re-raise immediately on dead/
              broken connections (`closed is True`, `broken is True`,
              `InterfaceError`, `OSError`, `MemoryError`); `page_delivery`
              records unexpected wire crashes and independently validates phase
              deltas against `#946` `Judgment` without negative-delta
              cancellation.

Fictional data only (`example.edu`, `555-01xx`, synthetic UUIDs/handles).
"""
from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timedelta, timezone, tzinfo
from decimal import Decimal
import json
import math
import pathlib
import sys
from types import SimpleNamespace
import unittest
from unittest import mock
import uuid

import psycopg
from psycopg.pq import TransactionStatus

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import escalation, page_delivery, paging, worker  # noqa: E402
from packages.spine.notify.budget import SendBudget  # noqa: E402
from packages.spine.notify.provider import SendAmbiguous, SendNotAttempted  # noqa: E402
from packages.spine.tests import test_counted_record_pages_attack_3836_r1 as counted  # noqa: E402
from packages.spine.tests.test_counted_record_pages_attack_3836_r1 import TENANT  # noqa: E402
from packages.spine.tests.test_post3453_worker_55k_3475_3534 import _patch_quiet_organs  # noqa: E402
from packages.spine.triage import handoff  # noqa: E402

TENANT_A = "00000000-0000-4000-8000-0000000055a1"
TENANT_B = "00000000-0000-4000-8000-0000000055a2"
CARD_ID = "11111111-1111-4111-8111-1111111155a1"
TASK_ID = "22222222-2222-4222-8222-2222222255a1"
PAGE_ID = "33333333-3333-4333-8333-3333333355a1"
PAGE_ID_2 = "33333333-3333-4333-8333-3333333355a2"
APPEAL_ID = "44444444-4444-4444-8444-4444444455a1"
APPEAL_ID_2 = "44444444-4444-4444-8444-4444444455a2"
FIXED_NOW = datetime(2026, 12, 16, 2, 0, 0, tzinfo=timezone.utc)
NAIVE_NOW = datetime(2026, 12, 16, 2, 0, 0)
EP_PRIMARY = "+12015550161"
EP_BACKUP = "+12015550162"


class _EvilSeatStr(str):
    """`str` subclass spoofing a valid operator handle."""


class _EvilDatetime(datetime):
    """`datetime` subclass — must be rejected by exact-type check."""


class _TimedeltaSub(timedelta):
    """`timedelta` subclass returned by a hostile `tzinfo`."""


class _NullOffsetTz(tzinfo):
    """Aware-looking `tzinfo` whose `utcoffset()` returns `None`."""

    def utcoffset(self, dt):
        return None

    def dst(self, dt):
        return None

    def tzname(self, dt):
        return "NULL"


class _FlipTz(tzinfo):
    """`tzinfo` returning valid offset on call 1 and failing on call 2."""

    def __init__(self, first=timedelta(hours=-5)):
        self.calls = 0
        self._first = first

    def utcoffset(self, dt):
        self.calls += 1
        if self.calls == 1:
            return self._first
        raise AssertionError("utcoffset() must be called at most once")

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "FLIP"


class _RaisingTz(tzinfo):
    def utcoffset(self, dt):
        raise RuntimeError("hostile utcoffset")

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "BOOM"


class _SubOffsetTz(tzinfo):
    def utcoffset(self, dt):
        return _TimedeltaSub(0)

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "SUB"


class _OutOfRangeTz(tzinfo):
    def __init__(self, delta: timedelta):
        self._delta = delta

    def utcoffset(self, dt):
        return self._delta

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "OOR"


class _HostileRepr:
    """Object whose `__repr__` explodes if formatted via `!r`."""

    def __repr__(self):
        raise AssertionError("hostile __repr__ must never be invoked")


class _EvilInt(int):
    pass


class _HostileBool:
    def __bool__(self):
        return True


class _RaisingBool:
    def __bool__(self):
        raise AssertionError("__bool__ must never be called")


class _AlwaysEqualStatus:
    def __eq__(self, other):
        return True

    def __ne__(self, other):
        return False


class _EvilFloat(float):
    pass


class _ScriptedCursor:
    def __init__(self, handler):
        self._handler = handler
        self._result = None
        self.calls: list[tuple[str, object]] = []

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql, params=None):
        self.calls.append((sql, params))
        if sql.upper().startswith("SET TRANSACTION "):
            self._result = None
            return self
        self._result = self._handler(sql, params)
        return self

    def fetchone(self):
        return self._result

    def fetchall(self):
        if isinstance(self._result, list):
            return list(self._result)
        return []


class _ScriptedConn:
    def __init__(
        self,
        handler,
        *,
        autocommit: bool = True,
        tx_status=TransactionStatus.IDLE,
        closed: bool = False,
        broken: bool = False,
        isolation_level=None,
    ):
        self._handler = handler
        self.autocommit = autocommit
        self.closed = closed
        self.broken = broken
        self.isolation_level = isolation_level
        self.info = SimpleNamespace(transaction_status=tx_status)
        self.calls: list[tuple[str, object]] = []
        self.transactions = 0

    @contextmanager
    def cursor(self):
        cur = _ScriptedCursor(self._handler)
        try:
            yield cur
        finally:
            self.calls.extend(cur.calls)

    @contextmanager
    def transaction(self):
        self.transactions += 1
        was_idle = self.info.transaction_status is TransactionStatus.IDLE
        if was_idle:
            self.info.transaction_status = TransactionStatus.INTRANS
        try:
            yield self
        finally:
            if was_idle:
                self.info.transaction_status = TransactionStatus.IDLE


class _StepClock:
    def __init__(self, values):
        self._values = list(values)

    def __call__(self):
        return self._values.pop(0)


# ═══════════════════════════════════════════════════════════════════════════
# #3199 — Post-lock clock_timestamp() in open_task() & resolve_stale_task()
# ═══════════════════════════════════════════════════════════════════════════
class Issue3199PostLockClockTimestampTest(unittest.TestCase):
    def test_open_task_default_stamps_clock_timestamp(self):
        captured = []

        def handler(sql, params):
            captured.append((sql, params))
            if "INSERT INTO spine.escalation_tasks" in sql:
                return (TASK_ID,)
            return None

        cur = _ScriptedCursor(handler)
        tid = escalation.open_task(
            cur, tenant_id=TENANT_A, card_id=CARD_ID, kind="handoff_unconfirmed"
        )
        self.assertEqual(tid, TASK_ID)
        insert_sql = captured[0][0]
        self.assertIn("opened_at", insert_sql)
        self.assertIn("clock_timestamp()", insert_sql)
        self.assertNotIn("now()", insert_sql)

    def test_resolve_stale_task_stamps_greatest_clock_timestamp_opened_at(self):
        def handler(sql, params):
            if sql == "SELECT spine.current_tenant()":
                return (TENANT_A,)
            if "UPDATE spine.escalation_tasks" in sql:
                return (CARD_ID,)
            return None

        conn = _ScriptedConn(handler)
        with mock.patch.object(
            escalation, "require_active_non_shield_operator"
        ):
            escalation.resolve_stale_task(
                conn,
                tenant_id=TENANT_A,
                task_id=TASK_ID,
                actor_ref="dean-rivera",
                reason="confirmed response on campus radio",
            )
        update_sqls = [
            sql for sql, _ in conn.calls if "UPDATE spine.escalation_tasks" in sql
        ]
        self.assertEqual(len(update_sqls), 1)
        self.assertIn("GREATEST(clock_timestamp(), opened_at)", update_sqls[0])
        self.assertNotIn("resolved_at = now()", update_sqls[0])


# ═══════════════════════════════════════════════════════════════════════════
# #3200 & #3472 — sweep_appeal_clocks READ COMMITTED guard + started_at LEAST
# ═══════════════════════════════════════════════════════════════════════════
class Issue3200And3472AppealClockHardeningTest(unittest.TestCase):
    def test_3200_rejects_non_read_committed_before_any_write(self):
        for bad_iso in (
            "repeatable read",
            "serializable",
            "read uncommitted",
            None,
            123,
            _EvilSeatStr("read committed"),
            _HostileRepr(),
        ):
            with self.subTest(isolation=type(bad_iso).__name__):
                def handler(sql, _p, val=bad_iso):
                    if sql == "SELECT spine.current_tenant()":
                        return (TENANT_A,)
                    if "transaction_isolation" in sql:
                        return (val,)
                    raise AssertionError(
                        f"Must fail before policy/due/write SQL, saw: {sql}"
                    )

                conn = _ScriptedConn(handler, autocommit=True)
                with self.assertRaises(ValueError) as ctx:
                    escalation.sweep_appeal_clocks(conn, tenant_id=TENANT_A)
                self.assertNotIsInstance(
                    ctx.exception, escalation.AppealClockPartial
                )
                self.assertTrue(
                    any("transaction_isolation" in s for s, _ in conn.calls)
                )

    def test_3200_rejects_autocommit_false_idle_when_default_isolation_is_rr(self):
        def handler(sql, _p):
            if "SET TRANSACTION ISOLATION LEVEL" in sql:
                return None
            if sql == "SELECT spine.current_tenant()":
                return (TENANT_A,)
            if "SHOW default_transaction_isolation" in sql:
                return ("repeatable read",)
            raise AssertionError(f"Unexpected SQL: {sql}")

        conn = _ScriptedConn(handler, autocommit=False)
        with self.assertRaises(ValueError) as ctx:
            escalation.sweep_appeal_clocks(conn, tenant_id=TENANT_A)
        self.assertNotIsInstance(ctx.exception, escalation.AppealClockPartial)
        self.assertIs(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_3200_rejects_psycopg_isolation_level_attribute(self):
        for bad_level in (
            psycopg.IsolationLevel.REPEATABLE_READ,
            psycopg.IsolationLevel.SERIALIZABLE,
        ):
            with self.subTest(level=bad_level.name):
                def handler(sql, _p):
                    if "SET TRANSACTION ISOLATION LEVEL" in sql:
                        return None
                    if sql == "SELECT spine.current_tenant()":
                        return (TENANT_A,)
                    raise AssertionError(
                        f"Must fail before policy/due SQL, saw: {sql}"
                    )

                conn = _ScriptedConn(
                    handler, autocommit=True, isolation_level=bad_level
                )
                with self.assertRaises(ValueError):
                    escalation.sweep_appeal_clocks(conn, tenant_id=TENANT_A)

    def test_3200_rejects_forged_isolation_level_and_class_spoof(self):
        # P1-1: forged int.__new__(IsolationLevel, ...) lacks `_name_` and must
        # raise ValueError (_IsolationError) with static label "invalid", never
        # AttributeError or AppealClockPartial.
        forged_rr = int.__new__(psycopg.IsolationLevel, 3)
        forged_rc = int.__new__(psycopg.IsolationLevel, 2)

        class _ClassSpoofIso:
            @property
            def __class__(self):
                return psycopg.IsolationLevel

        for label, bad_iso in (
            ("forged_3", forged_rr),
            ("forged_2_non_singleton", forged_rc),
        ):
            with self.subTest(case=label):
                def handler(sql, _p):
                    if sql == "SELECT spine.current_tenant()":
                        return (TENANT_A,)
                    raise AssertionError(f"Unexpected SQL: {sql}")

                conn = _ScriptedConn(
                    handler, autocommit=True, isolation_level=bad_iso
                )
                with self.assertRaises(ValueError) as ctx:
                    escalation.sweep_appeal_clocks(conn, tenant_id=TENANT_A)
                self.assertNotIsInstance(
                    ctx.exception, escalation.AppealClockPartial
                )
                self.assertIn("invalid", str(ctx.exception))

        # `@property def __class__` spoof is ignored by `type(conn_iso) is`
        # and falls through safely to server-side SHOW transaction_isolation.
        def handler_spoof(sql, _p):
            if sql == "SELECT spine.current_tenant()":
                return (TENANT_A,)
            if "transaction_isolation" in sql:
                return ("repeatable read",)
            raise AssertionError(f"Unexpected SQL: {sql}")

        conn_spoof = _ScriptedConn(
            handler_spoof, autocommit=True, isolation_level=_ClassSpoofIso()
        )
        with self.assertRaises(ValueError):
            escalation.sweep_appeal_clocks(conn_spoof, tenant_id=TENANT_A)

    def test_3200_per_appeal_tx_non_read_committed_never_swallowed_into_partial(self):
        show_calls = [0]

        def handler(sql, _p):
            if sql == "SELECT spine.current_tenant()":
                return (TENANT_A,)
            if "transaction_isolation" in sql:
                show_calls[0] += 1
                return ("read committed",) if show_calls[0] == 1 else ("repeatable read",)
            if "FROM spine.send_policy" in sql:
                return (Decimal("240"), 1)
            if "FROM spine.appeals a LEFT JOIN spine.appeal_clocks" in sql:
                return [(APPEAL_ID, CARD_ID)]
            raise AssertionError(f"Must not lock/write appeal on RR tx: {sql}")

        conn = _ScriptedConn(handler, autocommit=True)
        with self.assertRaises(ValueError) as ctx:
            escalation.sweep_appeal_clocks(conn, tenant_id=TENANT_A)
        self.assertNotIsInstance(ctx.exception, escalation.AppealClockPartial)
        self.assertEqual(show_calls[0], 2)

    def test_3472_on_conflict_do_update_preserves_least_started_at_and_clock_timestamp(self):
        def handler(sql, _p):
            if sql == "SELECT spine.current_tenant()":
                return (TENANT_A,)
            if "transaction_isolation" in sql:
                return ("read committed",)
            if "FROM spine.send_policy" in sql:
                return (Decimal("240"), 1)
            if "FROM spine.appeals a LEFT JOIN spine.appeal_clocks" in sql:
                return [(APPEAL_ID, CARD_ID)]
            if "FOR SHARE OF a" in sql:
                return ("dean-rivera",)
            if "SELECT a.routed_to FROM spine.appeals a" in sql:
                return ("dean-rivera",)
            if "INSERT INTO spine.appeal_clocks" in sql:
                return (1,)
            if "INSERT INTO spine.event_staging" in sql:
                return None
            raise AssertionError(f"Unexpected SQL: {sql}")

        conn = _ScriptedConn(handler, autocommit=True)
        out = escalation.sweep_appeal_clocks(conn, tenant_id=TENANT_A)
        self.assertEqual(out, {"escalated": 1})
        upserts = [
            sql for sql, _ in conn.calls if "INSERT INTO spine.appeal_clocks" in sql
        ]
        self.assertEqual(len(upserts), 1)
        upsert = upserts[0]
        self.assertIn("clock_timestamp()", upsert)
        self.assertNotIn("now()", upsert)
        self.assertIn(
            "started_at = LEAST(spine.appeal_clocks.started_at, EXCLUDED.started_at)",
            upsert,
        )
        self.assertIn("escalated_at = EXCLUDED.escalated_at", upsert)


# ═══════════════════════════════════════════════════════════════════════════
# #3467 — page_addressed_to() seat validation & spine.operators.active
# ═══════════════════════════════════════════════════════════════════════════
class Issue3467PageAddressedToHardeningTest(unittest.TestCase):
    def test_rejects_invalid_and_hostile_seats_before_3leg_sql(self):
        bad_seats = (
            None,
            "",
            "   ",
            "\t\r\n",
            "\u200b",
            "\u2800",
            "\u3164",
            " dean-rivera",
            "dean-rivera ",
            "dean rivera",
            "dean-rivera\x00",
            "dean-rivera\n",
            "dean-rivera\ud800",
            "a" * 65,
            _EvilSeatStr("dean-rivera"),
            123,
            b"dean-rivera",
            _HostileRepr(),
        )
        for bad in bad_seats:
            with self.subTest(seat_type=type(bad).__name__):
                def handler(sql, _p):
                    if sql == "SELECT spine.current_tenant()":
                        return (TENANT_A,)
                    raise AssertionError(
                        f"3-leg SQL must NOT run for bad seat, saw: {sql}"
                    )

                conn = _ScriptedConn(handler)
                with self.assertRaises(ValueError):
                    paging.page_addressed_to(
                        conn,
                        tenant_id=TENANT_A,
                        page_id=PAGE_ID,
                        seat=bad,
                    )
                self.assertEqual(
                    [sql for sql, _ in conn.calls],
                    ["SELECT spine.current_tenant()"],
                )

    def test_tenancy_runs_before_seat_validation(self):
        def handler(sql, _p):
            if sql == "SELECT spine.current_tenant()":
                return (TENANT_B,)
            raise AssertionError(f"Unexpected SQL: {sql}")

        conn = _ScriptedConn(handler)
        with self.assertRaises(ValueError) as ctx:
            paging.page_addressed_to(
                conn, tenant_id=TENANT_A, page_id=PAGE_ID, seat=_HostileRepr()
            )
        self.assertIn("tenant", str(ctx.exception).lower())

    def test_sql_requires_active_operator_gating_all_three_legs(self):
        def handler(sql, _p):
            if sql == "SELECT spine.current_tenant()":
                return (TENANT_A,)
            return (True,)

        conn = _ScriptedConn(handler)
        self.assertTrue(
            paging.page_addressed_to(
                conn,
                tenant_id=TENANT_A,
                page_id=PAGE_ID,
                seat="dean-rivera",
            )
        )
        query_sql = conn.calls[1][0]
        self.assertIn("FROM spine.operators o", query_sql)
        self.assertIn("o.tenant_id = %(t)s", query_sql)
        self.assertIn("o.handle = %(seat)s", query_sql)
        self.assertIn("o.active", query_sql)
        # Active check must gate the entire disjunction of all 3 legs.
        self.assertIn("AND (", query_sql)


# ═══════════════════════════════════════════════════════════════════════════
# #3470 — sweep_pages() pre-arm now & window_at validation + no {regime!r}
# ═══════════════════════════════════════════════════════════════════════════
class Issue3470SweepPagesPreArmValidationTest(unittest.TestCase):
    def test_rejects_bad_now_and_non_callable_window_at_before_any_arm(self):
        bad_cases = (
            ("non_callable_none", None, FIXED_NOW),
            ("non_callable_str", "after_hours", FIXED_NOW),
            ("non_callable_int", 42, FIXED_NOW),
            ("naive_now", lambda _m: "after_hours", NAIVE_NOW),
            (
                "null_offset_tz",
                lambda _m: "after_hours",
                datetime(2026, 12, 16, 2, 0, tzinfo=_NullOffsetTz()),
            ),
            (
                "datetime_subclass",
                lambda _m: "after_hours",
                _EvilDatetime(2026, 12, 16, 2, 0, tzinfo=timezone.utc),
            ),
            (
                "timedelta_subclass_offset",
                lambda _m: "after_hours",
                datetime(2026, 12, 16, 2, 0, tzinfo=_SubOffsetTz()),
            ),
            (
                "raising_utcoffset",
                lambda _m: "after_hours",
                datetime(2026, 12, 16, 2, 0, tzinfo=_RaisingTz()),
            ),
            (
                "offset_plus_16h",
                lambda _m: "after_hours",
                datetime(
                    2026, 12, 16, 2, 0, tzinfo=_OutOfRangeTz(timedelta(hours=16))
                ),
            ),
            (
                "offset_minus_16h",
                lambda _m: "after_hours",
                datetime(
                    2026, 12, 16, 2, 0, tzinfo=_OutOfRangeTz(timedelta(hours=-16))
                ),
            ),
            (
                "overflow_max_utc",
                lambda _m: "after_hours",
                datetime(
                    9999,
                    12,
                    31,
                    23,
                    59,
                    tzinfo=timezone(timedelta(hours=-12)),
                ),
            ),
            (
                "overflow_min_utc",
                lambda _m: "after_hours",
                datetime(
                    1, 1, 1, 0, 1, tzinfo=timezone(timedelta(hours=12))
                ),
            ),
            ("non_datetime_str", lambda _m: "after_hours", "2026-12-16T02:00Z"),
        )
        for label, window_at, now_val in bad_cases:
            with self.subTest(case=label):
                def handler(sql, _p):
                    if sql == "SELECT spine.current_tenant()":
                        return (TENANT_A,)
                    raise AssertionError(
                        f"Zero arm or policy SQL may run on bad input, saw: {sql}"
                    )

                conn = _ScriptedConn(handler)
                with self.assertRaises(ValueError):
                    paging.sweep_pages(
                        conn,
                        tenant_id=TENANT_A,
                        window_at=window_at,
                        now=now_val,
                    )
                self.assertEqual(conn.transactions, 0)
                self.assertEqual(
                    [sql for sql, _ in conn.calls],
                    ["SELECT spine.current_tenant()"],
                )

    def test_fliptz_utcoffset_called_once_and_materialized_to_exact_utc(self):
        flip = _FlipTz(first=timedelta(hours=-5))
        now_val = datetime(2026, 12, 16, 10, 0, 0, tzinfo=flip)
        seen = []

        def handler(sql, _p):
            if sql == "SELECT spine.current_tenant()":
                return (TENANT_A,)
            if "FROM spine.send_policy" in sql:
                return ({"minutes": 15},)
            if "FROM spine.oncall_contacts" in sql:
                return ("oncall-55j", "seam")
            if "FROM spine.tenants" in sql:
                return None
            return []

        conn = _ScriptedConn(handler)
        with mock.patch.object(paging, "anyone_can_read", return_value=True), \
                mock.patch(
                    "packages.spine.harm_risk_paging.sweep_harm_risk_pages",
                    return_value={
                        "harm_risk_pages": 0,
                        "harm_risk_resolved": 0,
                        "harm_risk_unpaged": 0,
                        "harm_risk_suppressed": 0,
                        "harm_risk_roster_unconfigured": False,
                        "detector_errors": {},
                    },
                ):
            out = paging.sweep_pages(
                conn,
                tenant_id=TENANT_A,
                window_at=lambda m: (seen.append(m), "business_hours")[1],
                now=now_val,
            )
        self.assertEqual(out.get("reason"), "window_open")
        self.assertEqual(flip.calls, 1)
        self.assertEqual(len(seen), 1)
        self.assertIs(type(seen[0]), datetime)
        self.assertIs(seen[0].tzinfo, timezone.utc)
        self.assertEqual(
            seen[0], datetime(2026, 12, 16, 15, 0, 0, tzinfo=timezone.utc)
        )

    def test_invalid_regime_never_reflects_raw_value_or_invokes_repr(self):
        for bad_regime in ("SECRET-SENSITIVE-VALUE", _HostileRepr()):
            with self.subTest(regime_type=type(bad_regime).__name__):
                def handler(sql, _p):
                    if sql == "SELECT spine.current_tenant()":
                        return (TENANT_A,)
                    if "FROM spine.send_policy" in sql:
                        return ({"minutes": 15},)
                    if "FROM spine.oncall_contacts" in sql:
                        return ("oncall-55j", "seam")
                    if "FROM spine.tenants" in sql:
                        return None
                    return []

                conn = _ScriptedConn(handler)
                with mock.patch.object(
                    paging, "anyone_can_read", return_value=True
                ), mock.patch(
                    "packages.spine.harm_risk_paging.sweep_harm_risk_pages",
                    return_value={
                        "harm_risk_pages": 0,
                        "harm_risk_resolved": 0,
                        "harm_risk_unpaged": 0,
                        "harm_risk_suppressed": 0,
                        "harm_risk_roster_unconfigured": False,
                        "detector_errors": {},
                    },
                ):
                    with self.assertRaises(ValueError) as ctx:
                        paging.sweep_pages(
                            conn,
                            tenant_id=TENANT_A,
                            window_at=lambda _m, v=bad_regime: v,
                            now=FIXED_NOW,
                        )
                msg = str(ctx.exception)
                self.assertNotIn("SECRET-SENSITIVE-VALUE", msg)
                self.assertIn(type(bad_regime).__name__, msg)


# ═══════════════════════════════════════════════════════════════════════════
# #3468 — Primary blank endpoint failover & atomic _escalate_one()
# ═══════════════════════════════════════════════════════════════════════════
class Issue3468PrimaryEndpointAndAtomicEscalateTest(unittest.TestCase):
    def test_blank_or_invisible_primary_endpoint_fails_over_to_eligible_backup(self):
        for blank_ep in ("", "   ", "\t\n", "\u200b", "\u200d", "\ufeff", "\u3000", None):
            for subject_kind in (
                "restore_reach_high_need",
                "emergency_handoff",
                "escalation_task",
                escalation.APPEAL_KIND,
            ):
                with self.subTest(blank=repr(blank_ep), kind=subject_kind):
                    attempted = []

                    def handler(sql, _p, ep=blank_ep, kind=subject_kind):
                        if sql == "SELECT spine.current_tenant()":
                            return (TENANT_A,)
                        if sql in ("SHOW transaction_isolation", "SHOW default_transaction_isolation"):
                            return ("read committed",)
                        if "r.slot = d.backup_slot" in sql:
                            return []
                        if "FROM spine.oncall_roster r" in sql and "slot = 'primary'" in sql:
                            return (1, "primary-seat", ep)
                        if "FROM spine.oncall_roster r" in sql and "slot = 'backup'" in sql:
                            return ("backup-seat", EP_BACKUP)
                        if "FROM spine.pages p" in sql:
                            return [(PAGE_ID, kind, "primary-seat", None, True, True)]
                        return []

                    conn = _ScriptedConn(handler)
                    wire = SimpleNamespace(wire="fake")
                    with mock.patch.object(
                        page_delivery, "_frozen", return_value=False
                    ), mock.patch.object(
                        page_delivery,
                        "_attempt",
                        side_effect=lambda *a, **kw: attempted.append(
                            (kw["slot"], kw["endpoint"])
                        ),
                    ):
                        page_delivery._deliver_due(
                            conn,
                            tenant_id=TENANT_A,
                            wire=wire,
                            wire_name="fake",
                        )
                    self.assertEqual(attempted, [("backup", EP_BACKUP)])

    def test_blank_primary_without_eligible_backup_moves_to_manual_required(self):
        for subject_kind in ("restore_reach_high_need", escalation.APPEAL_KIND):
            with self.subTest(kind=subject_kind):
                def handler(sql, _p, kind=subject_kind):
                    if sql == "SELECT spine.current_tenant()":
                        return (TENANT_A,)
                    if sql in ("SHOW transaction_isolation", "SHOW default_transaction_isolation"):
                        return ("read committed",)
                    if "r.slot = d.backup_slot" in sql:
                        return []
                    if "FROM spine.oncall_roster r" in sql and "slot = 'primary'" in sql:
                        return (1, "primary-seat", "\u200b")
                    if "FROM spine.oncall_roster r" in sql and "slot = 'backup'" in sql:
                        return None
                    if "FROM spine.pages p" in sql:
                        return [(PAGE_ID, kind, "primary-seat", None, True, False)]
                    return []

                conn = _ScriptedConn(handler)
                wire = SimpleNamespace(wire="fake")
                with mock.patch.object(
                    page_delivery, "_frozen", return_value=False
                ), mock.patch.object(
                    page_delivery,
                    "_attempt",
                    side_effect=AssertionError("wire must not be called"),
                ), mock.patch.object(
                    page_delivery,
                    "_manual_unroutable_appeal",
                    return_value=True,
                ) as manual_mock:
                    out = page_delivery._deliver_due(
                        conn, tenant_id=TENANT_A, wire=wire, wire_name="fake"
                    )
                self.assertEqual(out["manual"], 1)
                self.assertEqual(manual_mock.call_count, 1)

    def test_escalate_one_resolves_max_revision_in_one_atomic_statement(self):
        def handler(sql, _p):
            if sql == "SELECT spine.current_tenant()":
                return (TENANT_A,)
            if sql in ("SHOW transaction_isolation", "SHOW default_transaction_isolation"):
                return ("read committed",)
            if sql.startswith("SELECT p.subject_kind, p.subject_id, p.card_id, ap.card_id,"):
                return ("escalation_task", TASK_ID, None, None, None)
            if "SELECT acked_at, stale_sealed_at FROM spine.pages" in sql:
                return (None, FIXED_NOW)
            if "SELECT s.payload->>'cascade'" in sql:
                return [("backup",)]
            if "SELECT o.operator_id FROM spine.operators o" in sql or sql == "LOCK TABLE spine.operator_roles IN SHARE MODE":
                return None
            if "max(m.revision)" in sql:
                return (2, EP_BACKUP)
            if "FROM spine.send_policy" in sql:
                return ({"minutes": 15}, 1)
            if "INSERT INTO spine.page_deliveries" in sql:
                return (PAGE_ID,)
            raise AssertionError(f"Unexpected SQL: {sql}")

        cur = _ScriptedCursor(handler)
        moved = page_delivery._escalate_one(cur, TENANT_A, PAGE_ID)
        self.assertEqual(moved, "escalated")
        max_rev_queries = [
            sql for sql, _ in cur.calls if "max(m.revision)" in sql
        ]
        self.assertEqual(
            len(max_rev_queries),
            1,
            "must evaluate max(m.revision) in ONE single-snapshot SQL statement",
        )
        q = max_rev_queries[0]
        self.assertIn("p.contact_ref = r.seat_ref", q)
        self.assertIn("spine.page_delivery_attempts", q)
        self.assertIn("spine.operators", q)

    def test_p2_1_blank_backup_endpoint_transitions_to_manual_in_escalate_and_deliver(self):
        # (a) _escalate_one() with blank/invisible backup endpoint -> manual
        for blank_ep in ("", "   ", "\u200b", None):
            with self.subTest(where="escalate_one", blank=repr(blank_ep)):
                def handler(sql, _p, ep=blank_ep):
                    if sql == "SELECT spine.current_tenant()":
                        return (TENANT_A,)
                    if sql in ("SHOW transaction_isolation", "SHOW default_transaction_isolation"):
                        return ("read committed",)
                    if sql.startswith("SELECT p.subject_kind, p.subject_id, p.card_id, ap.card_id,"):
                        return ("escalation_task", TASK_ID, None, None, None)
                    if "SELECT acked_at, stale_sealed_at FROM spine.pages" in sql:
                        return (None, FIXED_NOW)
                    if "SELECT s.payload->>'cascade'" in sql:
                        return [("backup",)]
                    if "SELECT o.operator_id FROM spine.operators o" in sql or sql == "LOCK TABLE spine.operator_roles IN SHARE MODE":
                        return None
                    if "max(m.revision)" in sql:
                        return (2, ep)
                    if "INSERT INTO spine.page_deliveries" in sql:
                        return (PAGE_ID,)
                    raise AssertionError(f"Unexpected SQL: {sql}")

                cur = _ScriptedCursor(handler)
                self.assertEqual(
                    page_delivery._escalate_one(cur, TENANT_A, PAGE_ID),
                    "manual",
                )

        # (b) _deliver_due() bound-backup loop with blank/invisible endpoint
        #     never calls _attempt() and advances backup -> manual_required.
        for blank_ep in ("", "   ", "\u200b", None):
            with self.subTest(where="deliver_due_bound_backup", blank=repr(blank_ep)):
                def handler_due(sql, _p, ep=blank_ep):
                    if sql == "SELECT spine.current_tenant()":
                        return (TENANT_A,)
                    if sql in ("SHOW transaction_isolation", "SHOW default_transaction_isolation"):
                        return ("read committed",)
                    if "r.slot = d.backup_slot" in sql:
                        return []
                    if "FROM spine.page_deliveries d" in sql and "r.slot = 'backup'" in sql:
                        return [(PAGE_ID, 2, ep, "escalation_task", None)]
                    if "SELECT acked_at, stale_sealed_at FROM spine.pages" in sql:
                        return (None, FIXED_NOW)
                    if "UPDATE spine.page_deliveries" in sql:
                        return (PAGE_ID,)
                    if "FROM spine.oncall_roster r" in sql and "slot = 'primary'" in sql:
                        return None
                    return []

                conn = _ScriptedConn(handler_due)
                wire = SimpleNamespace(wire="fake")
                with mock.patch.object(
                    page_delivery, "_frozen", return_value=False
                ), mock.patch.object(
                    page_delivery,
                    "_attempt",
                    side_effect=AssertionError("wire must not be called"),
                ):
                    out = page_delivery._deliver_due(
                        conn, tenant_id=TENANT_A, wire=wire, wire_name="fake"
                    )
                self.assertEqual(out["manual"], 1)
                self.assertEqual(out["sent"], 0)
                self.assertTrue(
                    any(
                        "UPDATE spine.page_deliveries d" in s
                        and "GREATEST(clock_timestamp(), d.escalated_at)" in " ".join(s.split())
                        and "p.acked_at IS NULL" in " ".join(s.split())
                        for s, _ in conn.calls
                    )
                )

        # (c) R2-P1-1: if _lock_page sees a concurrent ACK (`acked_at` not None),
        #     _deliver_due() must NOT update page_deliveries to manual_required
        #     and must leave out["manual"] == 0.
        def handler_acked(sql, _p):
            if sql == "SELECT spine.current_tenant()":
                return (TENANT_A,)
            if sql in ("SHOW transaction_isolation", "SHOW default_transaction_isolation"):
                return ("read committed",)
            if "r.slot = d.backup_slot" in sql:
                return []
            if "FROM spine.page_deliveries d" in sql and "r.slot = 'backup'" in sql:
                return [(PAGE_ID, 2, "", "escalation_task", None)]
            if "SELECT acked_at, stale_sealed_at FROM spine.pages" in sql:
                return (FIXED_NOW, FIXED_NOW)  # concurrently acknowledged!
            if "UPDATE spine.page_deliveries" in sql:
                raise AssertionError(
                    "must NOT transition an acknowledged page to manual_required"
                )
            if "FROM spine.oncall_roster r" in sql and "slot = 'primary'" in sql:
                return None
            return []

        conn_acked = _ScriptedConn(handler_acked)
        wire_acked = SimpleNamespace(wire="fake")
        with mock.patch.object(
            page_delivery, "_frozen", return_value=False
        ), mock.patch.object(
            page_delivery,
            "_attempt",
            side_effect=AssertionError("wire must not be called"),
        ):
            out_acked = page_delivery._deliver_due(
                conn_acked, tenant_id=TENANT_A, wire=wire_acked, wire_name="fake"
            )
        self.assertEqual(out_acked["manual"], 0)
        self.assertEqual(out_acked["sent"], 0)
        self.assertFalse(
            any("UPDATE spine.page_deliveries" in s for s, _ in conn_acked.calls)
        )


# ═══════════════════════════════════════════════════════════════════════════
# #3469 — page_delivery._connection() strict pointer identity & exact bools
# ═══════════════════════════════════════════════════════════════════════════
class Issue3469ConnectionContractTest(unittest.TestCase):
    def test_rejects_intenum_spoofs_truthy_bools_broken_and_missing_info(self):
        class _SpoofMeta(type):
            def __eq__(cls, other):
                return True

            __hash__ = type.__hash__

        class _SpoofStatus(metaclass=_SpoofMeta):
            def __eq__(self, other):
                return True

            def __ne__(self, other):
                return False

        bad_conns = [
            ("none_conn", None),
            ("missing_info", SimpleNamespace(closed=False, autocommit=True)),
            (
                "info_is_none",
                SimpleNamespace(closed=False, autocommit=True, info=None),
            ),
            (
                "missing_tx_status",
                SimpleNamespace(
                    closed=False, autocommit=True, info=SimpleNamespace()
                ),
            ),
            (
                "status_int_0",
                SimpleNamespace(
                    closed=False,
                    autocommit=True,
                    info=SimpleNamespace(transaction_status=0),
                ),
            ),
            (
                "status_bool_false",
                SimpleNamespace(
                    closed=False,
                    autocommit=True,
                    info=SimpleNamespace(transaction_status=False),
                ),
            ),
            (
                "status_float_0",
                SimpleNamespace(
                    closed=False,
                    autocommit=True,
                    info=SimpleNamespace(transaction_status=0.0),
                ),
            ),
            (
                "status_decimal_0",
                SimpleNamespace(
                    closed=False,
                    autocommit=True,
                    info=SimpleNamespace(transaction_status=Decimal(0)),
                ),
            ),
            (
                "status_always_eq",
                SimpleNamespace(
                    closed=False,
                    autocommit=True,
                    info=SimpleNamespace(
                        transaction_status=_AlwaysEqualStatus()
                    ),
                ),
            ),
            (
                "status_spoof_meta",
                SimpleNamespace(
                    closed=False,
                    autocommit=True,
                    info=SimpleNamespace(transaction_status=_SpoofStatus()),
                ),
            ),
            (
                "status_intrans",
                SimpleNamespace(
                    closed=False,
                    autocommit=True,
                    info=SimpleNamespace(
                        transaction_status=TransactionStatus.INTRANS
                    ),
                ),
            ),
            (
                "autocommit_int_1",
                SimpleNamespace(
                    closed=False,
                    autocommit=1,
                    info=SimpleNamespace(
                        transaction_status=TransactionStatus.IDLE
                    ),
                ),
            ),
            (
                "autocommit_evil_int",
                SimpleNamespace(
                    closed=False,
                    autocommit=_EvilInt(1),
                    info=SimpleNamespace(
                        transaction_status=TransactionStatus.IDLE
                    ),
                ),
            ),
            (
                "autocommit_str_yes",
                SimpleNamespace(
                    closed=False,
                    autocommit="yes",
                    info=SimpleNamespace(
                        transaction_status=TransactionStatus.IDLE
                    ),
                ),
            ),
            (
                "autocommit_hostile_bool",
                SimpleNamespace(
                    closed=False,
                    autocommit=_HostileBool(),
                    info=SimpleNamespace(
                        transaction_status=TransactionStatus.IDLE
                    ),
                ),
            ),
            (
                "autocommit_raising_bool",
                SimpleNamespace(
                    closed=False,
                    autocommit=_RaisingBool(),
                    info=SimpleNamespace(
                        transaction_status=TransactionStatus.IDLE
                    ),
                ),
            ),
            (
                "closed_int_0",
                SimpleNamespace(
                    closed=0,
                    autocommit=True,
                    info=SimpleNamespace(
                        transaction_status=TransactionStatus.IDLE
                    ),
                ),
            ),
            (
                "closed_empty_str",
                SimpleNamespace(
                    closed="",
                    autocommit=True,
                    info=SimpleNamespace(
                        transaction_status=TransactionStatus.IDLE
                    ),
                ),
            ),
            (
                "closed_raising_bool",
                SimpleNamespace(
                    closed=_RaisingBool(),
                    autocommit=True,
                    info=SimpleNamespace(
                        transaction_status=TransactionStatus.IDLE
                    ),
                ),
            ),
            (
                "missing_closed",
                SimpleNamespace(
                    autocommit=True,
                    info=SimpleNamespace(
                        transaction_status=TransactionStatus.IDLE
                    ),
                ),
            ),
            (
                "broken_true",
                SimpleNamespace(
                    closed=False,
                    broken=True,
                    autocommit=True,
                    info=SimpleNamespace(
                        transaction_status=TransactionStatus.IDLE
                    ),
                ),
            ),
            (
                "broken_int_1",
                SimpleNamespace(
                    closed=False,
                    broken=1,
                    autocommit=True,
                    info=SimpleNamespace(
                        transaction_status=TransactionStatus.IDLE
                    ),
                ),
            ),
            (
                "broken_raising_bool",
                SimpleNamespace(
                    closed=False,
                    broken=_RaisingBool(),
                    autocommit=True,
                    info=SimpleNamespace(
                        transaction_status=TransactionStatus.IDLE
                    ),
                ),
            ),
        ]
        for label, bad_conn in bad_conns:
            with self.subTest(case=label):
                with self.assertRaises(RuntimeError):
                    page_delivery._connection(bad_conn)

    def test_accepts_exact_idle_autocommit_connection(self):
        good_full = SimpleNamespace(
            closed=False,
            broken=False,
            autocommit=True,
            info=SimpleNamespace(transaction_status=TransactionStatus.IDLE),
        )
        page_delivery._connection(good_full)
        good_no_broken = SimpleNamespace(
            closed=False,
            autocommit=True,
            info=SimpleNamespace(transaction_status=TransactionStatus.IDLE),
        )
        page_delivery._connection(good_no_broken)

    def test_p1_2_read_snapshot_forged_tx_status_raises_runtime_error_not_attribute_error(self):
        # Forged int.__new__(TransactionStatus, 0) lacks Enum `_name_`: all 3
        # `_read_snapshot` implementations must raise RuntimeError with static
        # "invalid" label and NEVER crash with AttributeError in Enum.__repr__.
        forged_idle = int.__new__(TransactionStatus, 0)
        for mod_name, mod in (
            ("escalation", escalation),
            ("paging", paging),
            ("page_delivery", page_delivery),
        ):
            with self.subTest(module=mod_name):
                bad_conn = SimpleNamespace(
                    closed=False,
                    broken=False,
                    autocommit=False,
                    info=SimpleNamespace(transaction_status=forged_idle),
                )
                with self.assertRaises(RuntimeError) as ctx:
                    with mod._read_snapshot(bad_conn):
                        pass
                self.assertIn("invalid", str(ctx.exception))


# ═══════════════════════════════════════════════════════════════════════════
# #3471 — Dead-conn re-raise across 4 sweeps & #946 Judgment hardening
# ═══════════════════════════════════════════════════════════════════════════
class Issue3471DeadConnAndJudgmentHardeningTest(unittest.TestCase):
    def _dead_modes(self):
        return (
            ("closed_op_err", "closed", psycopg.OperationalError("socket closed")),
            ("broken_op_err", "broken", psycopg.OperationalError("socket broken")),
            ("live_interface_err", None, psycopg.InterfaceError("conn closed")),
        )

    def test_sweep_appeal_clocks_reraises_dead_conn_on_first_appeal(self):
        for label, flag, exc in self._dead_modes():
            with self.subTest(mode=label):
                lock_attempts = [0]

                def handler(sql, _p, f=flag, e=exc):
                    if sql == "SELECT spine.current_tenant()":
                        return (TENANT_A,)
                    if "transaction_isolation" in sql:
                        return ("read committed",)
                    if "FROM spine.send_policy" in sql:
                        return (Decimal("240"), 1)
                    if "FROM spine.appeals a LEFT JOIN spine.appeal_clocks" in sql:
                        return [(APPEAL_ID, CARD_ID), (APPEAL_ID_2, CARD_ID)]
                    if "FOR SHARE OF a" in sql:
                        lock_attempts[0] += 1
                        if f == "closed":
                            conn.closed = True
                        elif f == "broken":
                            conn.broken = True
                        raise e
                    raise AssertionError(f"Unexpected SQL: {sql}")

                conn = _ScriptedConn(handler)
                with self.assertRaises(type(exc)):
                    escalation.sweep_appeal_clocks(conn, tenant_id=TENANT_A)
                self.assertEqual(lock_attempts[0], 1)

    def test_sweep_pages_reraises_dead_conn_on_first_arm(self):
        for label, flag, exc in self._dead_modes():
            with self.subTest(mode=label):
                arm_queries = [0]

                def handler(sql, _p, f=flag, e=exc):
                    if sql == "SELECT spine.current_tenant()":
                        return (TENANT_A,)
                    if "FROM spine.send_policy" in sql:
                        return ({"minutes": 15},)
                    if "FROM spine.pages WHERE tenant_id" in sql:
                        arm_queries[0] += 1
                        if f == "closed":
                            conn.closed = True
                        elif f == "broken":
                            conn.broken = True
                        raise e
                    raise AssertionError(
                        f"Subsequent arms must not run on dead conn: {sql}"
                    )

                conn = _ScriptedConn(handler)
                with self.assertRaises(type(exc)):
                    paging.sweep_pages(
                        conn,
                        tenant_id=TENANT_A,
                        window_at=lambda _m: "after_hours",
                        now=FIXED_NOW,
                    )
                self.assertEqual(arm_queries[0], 1)

    def test_escalate_due_reraises_dead_conn_on_first_page(self):
        for label, flag, exc in self._dead_modes():
            with self.subTest(mode=label):
                page_attempts = [0]

                def handler(sql, _p, f=flag, e=exc):
                    if sql == "SELECT spine.current_tenant()":
                        return (TENANT_A,)
                    if sql in ("SHOW transaction_isolation", "SHOW default_transaction_isolation"):
                        return ("read committed",)
                    if "FROM spine.operators o" in sql and "FOR SHARE" in sql:
                        return []
                    if sql == "LOCK TABLE spine.operator_roles IN SHARE MODE":
                        return None
                    if "SELECT p.page_id, p.subject_kind, p.item_count FROM spine.pages p" in sql:
                        return [(PAGE_ID, "escalation_task", None), (PAGE_ID_2, "escalation_task", None)]
                    if sql.startswith("SELECT p.subject_kind, p.subject_id, p.card_id, ap.card_id,"):
                        return ("escalation_task", TASK_ID, None, None, None)
                    if "SELECT acked_at, stale_sealed_at FROM spine.pages" in sql:
                        page_attempts[0] += 1
                        if f == "closed":
                            conn.closed = True
                        elif f == "broken":
                            conn.broken = True
                        raise e
                    raise AssertionError(f"Unexpected SQL: {sql}")

                conn = _ScriptedConn(handler)
                with self.assertRaises(type(exc)):
                    page_delivery.escalate_due(conn, tenant_id=TENANT_A)
                self.assertEqual(page_attempts[0], 1)

    def test_expire_backups_reraises_dead_conn_on_first_page(self):
        for label, flag, exc in self._dead_modes():
            with self.subTest(mode=label):
                page_attempts = [0]

                def handler(sql, _p, f=flag, e=exc):
                    if sql == "SELECT spine.current_tenant()":
                        return (TENANT_A,)
                    if "SELECT d.page_id, p.subject_kind, p.item_count FROM spine.page_deliveries d" in sql:
                        return [(PAGE_ID, "escalation_task", None), (PAGE_ID_2, "escalation_task", None)]
                    if "SELECT acked_at, stale_sealed_at FROM spine.pages" in sql:
                        page_attempts[0] += 1
                        if f == "closed":
                            conn.closed = True
                        elif f == "broken":
                            conn.broken = True
                        raise e
                    raise AssertionError(f"Unexpected SQL: {sql}")

                conn = _ScriptedConn(handler)
                with self.assertRaises(type(exc)):
                    page_delivery.expire_backups(conn, tenant_id=TENANT_A)
                self.assertEqual(page_attempts[0], 1)

    def test_live_conn_row_error_still_isolated_in_escalate_and_expire(self):
        def handler_esc(sql, _p):
            if sql == "SELECT spine.current_tenant()":
                return (TENANT_A,)
            if sql in ("SHOW transaction_isolation", "SHOW default_transaction_isolation"):
                return ("read committed",)
            if "FROM spine.operators o" in sql and "FOR SHARE" in sql:
                return []
            if sql == "LOCK TABLE spine.operator_roles IN SHARE MODE":
                return None
            if "SELECT p.page_id, p.subject_kind, p.item_count FROM spine.pages p" in sql:
                return [(PAGE_ID, "escalation_task", None), (PAGE_ID_2, "escalation_task", None)]
            if sql.startswith("SELECT p.subject_kind, p.subject_id, p.card_id, ap.card_id,"):
                return ("escalation_task", TASK_ID, None, None, None)
            if "FROM spine.page_deliveries d" in sql and "r.slot = d.backup_slot" in sql:
                return []
            if "SELECT acked_at, stale_sealed_at FROM spine.pages" in sql:
                raise psycopg.errors.DeadlockDetected("row contention")
            raise AssertionError(f"Unexpected SQL: {sql}")

        conn_esc = _ScriptedConn(handler_esc)
        out_esc = page_delivery.escalate_due(conn_esc, tenant_id=TENANT_A)
        self.assertEqual(out_esc["failed"], {"DeadlockDetected": 2})

    def test_unexpected_wire_crash_in_open_trips_judgment(self):
        clock = _StepClock([10.0, 30.0])  # 20.0s >= WIRE_BOUND
        judgment = page_delivery.Judgment(clock=clock)
        out = page_delivery._counts()

        class _CrashingOpenWire:
            wire = "fake"

            def open_send(self, *, endpoint, body, client_ref):
                raise TimeoutError("provider hung 20s")

        with self.assertRaises(RuntimeError) as ctx:
            page_delivery._attempt(
                _ScriptedConn(lambda *a: None),
                out,
                tenant_id=TENANT_A,
                wire=_CrashingOpenWire(),
                wire_name="fake",
                page_id=PAGE_ID,
                slot="primary",
                try_no=1,
                revision=1,
                client_ref=PAGE_ID,
                endpoint=EP_PRIMARY,
                judgment=judgment,
            )
        self.assertIn("TimeoutError", str(ctx.exception))
        self.assertTrue(
            judgment.found,
            "slow unexpected wire exception in open must trip #946 Judgment",
        )

    def test_unexpected_wire_crash_in_send_trips_judgment(self):
        clock = _StepClock([10.0, 30.0])  # 20.0s >= WIRE_BOUND
        judgment = page_delivery.Judgment(clock=clock)
        out = page_delivery._counts()
        attempt_id = uuid.uuid4()
        conn = _ScriptedConn(
            lambda sql, _p: ("read committed",)
            if "transaction_isolation" in sql
            else (
                ("escalation_task", TASK_ID, None, None, None)
                if sql.startswith("SELECT p.subject_kind, p.subject_id, p.card_id, ap.card_id,")
                else ((None, None) if "SELECT acked_at" in sql else (attempt_id,))
            )
        )

        class _CrashingSend:
            def send(self):
                raise OSError("broken pipe after 20s")

            def close(self):
                pass

        with mock.patch.object(
            page_delivery, "send_frozen", return_value=(False, False)
        ):
            with self.assertRaises(RuntimeError) as ctx:
                page_delivery._attempt_open(
                    conn,
                    out,
                    tenant_id=TENANT_A,
                    wire_open=_CrashingSend(),
                    wire_name="fake",
                    page_id=PAGE_ID,
                    slot="primary",
                    try_no=1,
                    revision=1,
                    client_ref=attempt_id,
                    attempt_id=attempt_id,
                    lease_token=uuid.uuid4(),
                    judgment=judgment,
                    opened_for=0.05,
                    refusal=None,
                )
        self.assertIn("OSError", str(ctx.exception))
        self.assertTrue(
            judgment.found,
            "slow unexpected wire exception in send must trip #946 Judgment",
        )

    def test_phase_sum_negative_delta_cannot_cancel_slow_phase(self):
        cases = (
            # open was slow (+0.50s), send clock jumped backward (-0.40s)
            ("slow_open_neg_send", 0.50, [10.0, 9.60]),
            # open clock jumped backward (-0.40s), send was slow (+0.50s)
            ("neg_open_slow_send", -0.40, [10.0, 10.50]),
            # non-exact float clock sample
            ("evil_float_clock", 0.0, [_EvilFloat(10.0), _EvilFloat(10.01)]),
            # NaN open delta
            ("nan_open", math.nan, [10.0, 10.01]),
        )
        for label, opened_for, send_times in cases:
            with self.subTest(case=label):
                clock = _StepClock(send_times)
                judgment = page_delivery.Judgment(clock=clock)
                out = page_delivery._counts()
                attempt_id = uuid.uuid4()
                conn = _ScriptedConn(
                    lambda sql, _p: ("read committed",)
                    if "transaction_isolation" in sql
                    else (
                        ("escalation_task", TASK_ID, None, None, None)
                        if sql.startswith("SELECT p.subject_kind, p.subject_id, p.card_id, ap.card_id,")
                        else ((None, None) if "SELECT acked_at" in sql else (attempt_id,))
                    )
                )

                class _AmbiguousSend:
                    def send(self):
                        raise SendAmbiguous("no reply")

                    def close(self):
                        pass

                with mock.patch.object(
                    page_delivery, "send_frozen", return_value=(False, False)
                ), mock.patch.object(
                    page_delivery, "_settle", return_value=PAGE_ID
                ):
                    page_delivery._attempt_open(
                        conn,
                        out,
                        tenant_id=TENANT_A,
                        wire_open=_AmbiguousSend(),
                        wire_name="fake",
                        page_id=PAGE_ID,
                        slot="primary",
                        try_no=1,
                        revision=1,
                        client_ref=attempt_id,
                        attempt_id=attempt_id,
                        lease_token=uuid.uuid4(),
                        judgment=judgment,
                        opened_for=opened_for,
                        refusal=None,
                    )
                self.assertTrue(
                    judgment.found,
                    f"case {label} must fail closed on #946 Judgment",
                )

    def test_negative_clock_in_open_before_send_not_attempted_trips_judgment(self):
        clock = _StepClock([10.0, 9.5])
        judgment = page_delivery.Judgment(clock=clock)
        out = page_delivery._counts()

        class _NotAttemptedWire:
            wire = "fake"

            def open_send(self, *, endpoint, body, client_ref):
                raise SendNotAttempted("unreachable")

        page_delivery._attempt(
            _ScriptedConn(lambda *a: None),
            out,
            tenant_id=TENANT_A,
            wire=_NotAttemptedWire(),
            wire_name="fake",
            page_id=PAGE_ID,
            slot="primary",
            try_no=1,
            revision=1,
            client_ref=PAGE_ID,
            endpoint=EP_PRIMARY,
            judgment=judgment,
        )
        self.assertTrue(judgment.found)
        self.assertEqual(out["not_attempted"], 1)

    def test_p1_3_huge_int_and_metaclass_eq_error_never_crash_before_settle(self):
        class _RaisingEqMeta(type):
            def __eq__(cls, other):
                raise TypeError("hostile metaclass __eq__")

            __hash__ = type.__hash__

        class _HostileTime(metaclass=_RaisingEqMeta):
            pass

        # Direct Judgment.judge() and _phase_elapsed() / _judge_phases()
        for bad_val in (10**400, 10**309, _HostileTime()):
            with self.subTest(val_type=type(bad_val).__name__):
                j_unans = page_delivery.Judgment()
                j_unans.judge(bad_val, answered=False)
                self.assertTrue(j_unans.found)

                j_ans = page_delivery.Judgment()
                j_ans.judge(bad_val, answered=True)
                self.assertFalse(j_ans.found)

                self.assertTrue(
                    math.isnan(page_delivery._phase_elapsed(bad_val, bad_val))
                )

                j_p = page_delivery.Judgment()
                page_delivery._judge_phases(j_p, bad_val, 0.0, answered=False)
                self.assertTrue(j_p.found)

        # Full _attempt_open() with huge int clock on answered=True MUST NOT
        # raise OverflowError before _settle() (otherwise submitting strands!).
        clock = _StepClock([10**400, 10**400])
        judgment = page_delivery.Judgment(clock=clock)
        out = page_delivery._counts()
        attempt_id = uuid.uuid4()
        conn = _ScriptedConn(
            lambda sql, _p: ("read committed",)
            if "transaction_isolation" in sql
            else (
                ("escalation_task", TASK_ID, None, None, None)
                if sql.startswith("SELECT p.subject_kind, p.subject_id, p.card_id, ap.card_id,")
                else ((None, None) if "SELECT acked_at" in sql else (attempt_id,))
            )
        )

        class _OkSend:
            def send(self):
                return "SM-55j-huge-int-ok"

            def close(self):
                pass

        with mock.patch.object(
            page_delivery, "send_frozen", return_value=(False, False)
        ), mock.patch.object(
            page_delivery, "_settle", return_value=PAGE_ID
        ) as settle_mock:
            page_delivery._attempt_open(
                conn,
                out,
                tenant_id=TENANT_A,
                wire_open=_OkSend(),
                wire_name="fake",
                page_id=PAGE_ID,
                slot="primary",
                try_no=1,
                revision=1,
                client_ref=attempt_id,
                attempt_id=attempt_id,
                lease_token=uuid.uuid4(),
                judgment=judgment,
                opened_for=10**400,
                refusal=None,
            )
        self.assertEqual(settle_mock.call_count, 1)
        self.assertEqual(out["accepted"], 1)
        self.assertFalse(judgment.found)

    def test_p2_2_wire_open_close_error_wrapped_without_leaking_endpoint(self):
        clock = _StepClock([10.0, 10.01, 10.01, 10.02])
        judgment = page_delivery.Judgment(clock=clock)
        out = page_delivery._counts()
        attempt_id = uuid.uuid4()
        conn = _ScriptedConn(
            lambda sql, _p: ("read committed",)
            if "transaction_isolation" in sql
            else (
                ("escalation_task", TASK_ID, None, None, None)
                if sql.startswith("SELECT p.subject_kind, p.subject_id, p.card_id, ap.card_id,")
                else ((None, None) if "SELECT acked_at" in sql else (attempt_id,))
            )
        )

        class _ExplodingCloseHandle:
            def send(self):
                return "SM-55j-close-test"

            def close(self):
                raise OSError(f"close failed with {EP_PRIMARY}")

        class _CloseFailWire:
            wire = "fake"

            def open_send(self, *, endpoint, body, client_ref):
                return _ExplodingCloseHandle()

        with mock.patch.object(
            page_delivery, "send_frozen", return_value=(False, False)
        ), mock.patch.object(
            page_delivery, "_settle", return_value=PAGE_ID
        ):
            with self.assertRaises(RuntimeError) as ctx:
                page_delivery._attempt(
                    conn,
                    out,
                    tenant_id=TENANT_A,
                    wire=_CloseFailWire(),
                    wire_name="fake",
                    page_id=PAGE_ID,
                    slot="primary",
                    try_no=1,
                    revision=1,
                    client_ref=attempt_id,
                    endpoint=EP_PRIMARY,
                    judgment=judgment,
                    attempt_id=attempt_id,
                )
        msg = str(ctx.exception)
        self.assertEqual(msg, "the wire raised OSError")
        self.assertNotIn(EP_PRIMARY, msg)


# ═══════════════════════════════════════════════════════════════════════════
# An unanswered emergency page goes to the campus's named backup
# ═══════════════════════════════════════════════════════════════════════════
class UnansweredEmergencyPageTest(unittest.TestCase):
    def test_the_stale_seal_says_what_the_roster_says(self):
        """RED if `_page_stale` seals a fixed word, or asks without the page
        or the card (the seats that may not be paged hang on both)."""
        from packages.spine.triage import handoff

        for found, word in (((1,), "backup"), (None, "none_configured")):
            with self.subTest(word=word):
                asked, staged = [], []

                def handler(sql, params, found=found):
                    if sql.startswith("UPDATE spine.pages SET stale_sealed_at"):
                        return (CARD_ID, FIXED_NOW)
                    if "FROM spine.oncall_roster r" in sql:
                        asked.append(params)
                        return found
                    if sql.startswith("INSERT INTO spine.event_staging"):
                        staged.append(json.loads(params[3]))
                        return None
                    raise AssertionError(f"unexpected SQL: {sql}")

                counts = {"stale": 0}
                with mock.patch.object(handoff, "_pre"), \
                        mock.patch.object(handoff, "_rows"):
                    handoff._page_stale(_ScriptedConn(handler), TENANT_A,
                                        PAGE_ID, TASK_ID, counts)
                self.assertEqual([s["cascade"] for s in staged], [word])
                self.assertEqual(
                    [(a["t"], a["page_id"], a["card_id"]) for a in asked],
                    [(TENANT_A, PAGE_ID, CARD_ID)])
                self.assertEqual(counts, {"stale": 1})

    def _escalated(self, kind, *, confirmed=False):
        """`_escalate_one` over a page of `kind` sealed `backup`, on a campus
        that names one; the caller does not say the kind. Returns its answer,
        the one phase row it wrote (column -> SQL value) and the values sent."""
        wrote = []

        def handler(sql, params):
            if sql == "SELECT spine.current_tenant()":
                return (TENANT_A,)
            if sql.startswith("SHOW "):
                return ("read committed",)
            if sql.startswith("SELECT p.subject_kind, p.subject_id, p.card_id,"):
                return (kind, TASK_ID, CARD_ID, None, None)
            if sql.startswith("SELECT acked_at, stale_sealed_at"):
                return (None, FIXED_NOW)
            if "s.payload->>'cascade'" in sql:
                return [("backup",)]
            if "FOR SHARE" in sql or sql.startswith("LOCK TABLE "):
                return None
            if "max(m.revision)" in sql:
                self.assertIn(page_delivery._OWED_SQL, sql)
                return None if confirmed else (2, EP_BACKUP)
            if "FROM spine.send_policy" in sql:
                return ({"minutes": 30}, 7)
            if sql.startswith("INSERT INTO spine.page_deliveries"):
                self.assertIn(
                    "FROM spine.pages p CROSS JOIN (SELECT clock_timestamp() AS at) s", sql)
                columns = sql[sql.index("(") + 1:sql.index(")")].split(", ")
                values = sql[sql.index("SELECT ") + 7:sql.index(" FROM ")]
                wrote.append((dict(zip(columns, (
                    v.strip() for v in values.split(",")), strict=True)), params))
                return (PAGE_ID,)
            raise AssertionError(f"unexpected SQL: {sql}")

        said = page_delivery._escalate_one(
            _ScriptedCursor(handler), TENANT_A, PAGE_ID)
        self.assertEqual(len(wrote), 1)
        return said, *wrote[0]

    def test_the_backup_and_the_manual_path_are_asked_for_at_once(self):
        """RED if an emergency page waits in phase `backup`, or if its kind is
        taken from the caller, who may not say it. `s.at` is the moment the row
        is written, one value for all of its stamps."""
        said, row, sent = self._escalated("emergency_handoff")
        self.assertEqual((said, row["phase"], row.get("manual_required_at")),
                         ("manual", "'manual_required'", "s.at"))
        self.assertEqual((row["escalated_at"], row["backup_slot"]),
                         ("s.at", "'backup'"))
        self.assertEqual(row["backup_deadline"],
                         "s.at + %s::numeric * interval '1 minute'")
        self.assertEqual(sent, ("backup", 2, 30, 30, 7, TENANT_A, PAGE_ID))
        # Every other kind still gives the backup their own time first.
        said, row, _sent = self._escalated("escalation_task")
        self.assertEqual((said, row["phase"]), ("escalated", "'backup'"))
        self.assertNotIn("manual_required_at", row)

    def test_a_confirmed_handoff_binds_no_backup(self):
        """RED if `_escalate_one` binds a backup without the question the texts
        are asked (`_OWED_SQL`), or skips the page: it is on the manual list, and
        nobody is texted. What the question says: `test_wave_c4e` test_17."""
        said, row, sent = self._escalated("emergency_handoff", confirmed=True)
        self.assertEqual((said, row["phase"]), ("manual", "'manual_required'"))
        self.assertNotIn("roster_revision", row)
        self.assertEqual(sent, ("backup", TENANT_A, PAGE_ID))

    def test_a_page_answered_during_the_sweep_is_not_sealed(self):
        """RED if the sweep's UPDATE does not read `acked_at` again."""
        def handler(sql, params):
            if sql == "SELECT spine.current_tenant()":
                return (TENANT_A,)
            if sql.startswith("SELECT page_id, subject_kind, subject_id,"):
                return [(PAGE_ID, "escalation_task", TASK_ID, CARD_ID, FIXED_NOW),
                        (PAGE_ID_2, "escalation_task", TASK_ID, CARD_ID, FIXED_NOW)]
            if sql.startswith("UPDATE spine.pages SET stale_sealed_at"):
                # The first page was answered after the read above.
                if params[1] == PAGE_ID and "acked_at IS NULL" in sql:
                    return None
                return (params[1],)
            if "FROM spine.oncall_roster r" in sql:
                return (1,)
            if sql.startswith("INSERT INTO spine.event_staging"):
                sealed.append(json.loads(params[3])["page_id"])
                return None
            raise AssertionError(f"unexpected SQL: {sql}")

        sealed = []
        self.assertEqual(paging.sweep_stale_pages(
            _ScriptedConn(handler), tenant_id=TENANT_A), 1)
        self.assertEqual(sealed, [PAGE_ID_2])

    def test_the_restated_page_fact_is_0127_s_text_but_one_line(self):
        """RED if either file's function drifts, or a third migration
        defines it. Found by its stem, so a renumbering changes nothing."""
        folder = pathlib.Path(__file__).resolve().parents[3] / "db" / "migrations"
        found = {}
        for path in sorted(folder.glob("*.sql")):
            text = path.read_text(encoding="utf-8")
            if "FUNCTION spine.eh_page_fact(" in text:
                start = text.index("CREATE", text.rindex(
                    "\n", 0, text.index("FUNCTION spine.eh_page_fact(")))
                found[path.name[5:]] = text[start:text.index("\nEND $$;", start)]
        self.assertEqual(sorted(found), [
            "an_unanswered_emergency_page_reaches_the_backup.sql",
            "governed_emergency_handoff.sql"])
        old = found["governed_emergency_handoff.sql"]
        fixed = "jsonb_build_object('cascade','none_configured');"
        self.assertEqual(old.count(fixed), 1)
        self.assertEqual(
            found["an_unanswered_emergency_page_reaches_the_backup.sql"],
            old.replace("CREATE FUNCTION", "CREATE OR REPLACE FUNCTION").replace(
                fixed, "jsonb_build_object('cascade',CASE WHEN "
                "j->>'cascade'='backup' THEN 'backup' ELSE 'none_configured' END);"))


# ═══════════════════════════════════════════════════════════════════════════
# A silent emergency page's text to its backup goes after everybody's first
# ═══════════════════════════════════════════════════════════════════════════
class _EmergencyCursor(counted._FakeCursor):
    """`_FakeCursor`, and the statements of an emergency page and of the one
    re-send of an unknown try."""

    def execute(self, sql, params=None):
        st, q = self.conn.state, " ".join(sql.split())
        st.statements.append(q)
        if q.startswith("UPDATE spine.pages SET stale_sealed_at=now()"):
            page = st.pages[params[1]]
            page["stale_sealed_at"] = st.now
            self._rows = [(page["card_id"], page["ack_deadline"])]
        elif q.startswith("SELECT p.page_id, (SELECT d.roster_revision IS NULL "):
            self._rows = []   # no page here was held past its time unsent
        elif q.startswith("SELECT p.page_id, p.sent_at, EXISTS ("):
            self._rows = [
                (page, st.pages[page]["sent_at"],
                 any(a["page_id"] == page and a["state"] == "accepted"
                     for a in st.page_delivery_attempts))
                for page in params[1]]
        elif q.startswith("SELECT DISTINCT ON (r.endpoint) r.endpoint, a.state"):
            self._rows = []   # no number here just failed
        elif "JOIN spine.harm_risk_episodes e" in q and "starts_with(" in q:
            self._rows = [(False,)]   # and none is `waiting_alarm`'s
        elif q.startswith("SELECT card_id FROM spine.pages WHERE"):
            self._rows = [(st.pages[params[1]]["card_id"],)]
        elif (q.startswith("INSERT INTO spine.page_deliveries")
                and "'manual_required', s.at, s.at, s.at +" in q):
            cascade, revision, minutes, _m, _version, tenant, page = params
            st.page_deliveries[page] = {
                "tenant_id": tenant, "page_id": page, "sealed_cascade": cascade,
                "roster_revision": revision, "phase": "manual_required",
                "escalated_at": st.now, "manual_required_at": st.now,
                "backup_deadline": st.now + timedelta(minutes=minutes)}
            self._rows = [(page,)]
        elif q.startswith("SELECT 1 FROM spine.page_deliveries d WHERE"):
            row = st.page_deliveries.get(params[1])
            self._rows = [(1,)] if row and (
                row["roster_revision"]
                or "d.roster_revision IS NOT NULL" not in q) else []
        elif q.startswith("SELECT a.page_id, a.slot, a.roster_revision, a.attempt_id,"):
            self._rows = [
                (a["page_id"], a["slot"], a["roster_revision"], a["attempt_id"],
                 {"primary": EP_PRIMARY, "backup": EP_BACKUP}[a["slot"]],
                 st.pages[a["page_id"]]["subject_kind"], None)
                for a in st.page_delivery_attempts
                if (a["try_no"], a["state"]) == (1, "unknown")
                and not any((b["page_id"], b["slot"], b["try_no"])
                            == (a["page_id"], a["slot"], 2)
                            for b in st.page_delivery_attempts)
                and (a["slot"] == "backup"
                     or st.page_deliveries.get(a["page_id"], {}).get(
                         "phase", "backup") == "backup")]
        else:
            super().execute(sql, params)
        return self


class _EmergencyConn(counted._FakeConn):
    def cursor(self):
        return _EmergencyCursor(self)

    def execute(self, sql, params=None):
        return self.cursor().execute(sql, params)


class _TimedWire:
    """Answers after `answers` seconds, or hangs for ten on the endpoints in
    `hangs`. `texts` is (seconds, page, endpoint) of each text handed over."""

    wire = "fake"

    def __init__(self, campus, *, answers=0.0, hangs=()):
        self.campus, self.answers, self.hangs = campus, answers, hangs
        self.texts = []

    def open_send(self, *, endpoint, body, client_ref):
        page = body.rsplit("(ref ", 1)[1].split(")", 1)[0]

        def send():
            self.texts.append((self.campus.t, page, endpoint))
            if endpoint in self.hangs:
                self.campus.pass_time(10.0)
                raise SendAmbiguous("fictional: no answer came")
            self.campus.pass_time(self.answers)
            return f"SM-{len(self.texts)}"
        return SimpleNamespace(send=send, close=lambda: None)


class _Campus:
    """The real `worker.beat` over an in-memory campus and a clock that moves
    only when a text takes time. The handoff organ seals what is overdue."""

    def __init__(self, case):
        self.state = counted._SpineState()
        self.state.roster = [
            (TENANT, 1, "primary", counted.ONCALL, EP_PRIMARY),
            (TENANT, 1, "backup", counted.BACKUP, EP_BACKUP)]
        self.state.statements = []
        self.conn, self.t = _EmergencyConn(self.state), 0.0
        self.organs = _patch_quiet_organs(case, skip={"page_delivery"})
        self.organs["_handoff"].side_effect = self._seal_overdue

    def pass_time(self, seconds):
        self.t += seconds
        self.state.now += timedelta(seconds=seconds)

    def page(self, kind="emergency_handoff", *, tried=None, silent=False,
             bound=False):
        """One page. `tried` is the state of the primary's first try; a
        `silent` page is past its deadline."""
        st, page = self.state, str(uuid.uuid4())
        st.pages[page] = {
            "page_id": page, "tenant_id": TENANT, "subject_kind": kind,
            "subject_id": str(uuid.uuid4()), "card_id": str(uuid.uuid4()),
            "contact_ref": counted.ONCALL, "channel": "seam", "sent_at": st.now,
            "ack_deadline": st.now + timedelta(minutes=-1 if silent else 30),
            "acked_at": None, "acked_by": None, "stale_sealed_at": None,
            "item_count": None}
        if tried is not None:
            st.page_delivery_attempts.append({
                "tenant_id": TENANT, "attempt_id": uuid.uuid4(),
                "page_id": page, "slot": "primary", "try_no": 1,
                "roster_revision": 1, "state": tried, "lease_token": None})
        if bound:
            st.page_deliveries[page] = {
                "tenant_id": TENANT, "page_id": page,
                "sealed_cascade": "backup", "roster_revision": 1,
                "phase": "backup", "escalated_at": st.now,
                "manual_required_at": None,
                "backup_deadline": st.now + timedelta(minutes=30)}
        return page

    def silent(self, count):
        return [self.page(tried="accepted", silent=True) for _ in range(count)]

    def _seal_overdue(self, *_a, **_kw):
        with mock.patch.object(handoff, "_pre"), \
                mock.patch.object(handoff, "_rows"):
            for page, row in self.state.pages.items():
                if (row["subject_kind"] == "emergency_handoff"
                        and row["ack_deadline"] < self.state.now
                        and row["stale_sealed_at"] is None):
                    handoff._page_stale(self.conn, TENANT, page,
                                        row["subject_id"], {"stale": 0})
        return {}

    def beat(self, wire):
        out = worker.beat(self.conn, tenant_id=TENANT, adapter=wire,
                          now=FIXED_NOW,
                          send_budget=SendBudget(30.0, clock=lambda: self.t))
        return out["page_delivery"], out["errors"]


class LateRoundTest(unittest.TestCase):
    def test_everybodys_first_text_goes_before_a_silent_pages_backup(self):
        """RED if `_deliver_due` sends a bound emergency page's text where the
        other bound backups go, or moves those too."""
        campus = _Campus(self)
        silent = campus.silent(2)
        unknown = campus.page("escalation_task", tried="unknown")
        other = campus.page("escalation_task", tried="accepted", bound=True)
        new = campus.page()
        wire = _TimedWire(campus)
        report, errors = campus.beat(wire)
        self.assertEqual(errors, {})
        self.assertEqual([(p, e) for _t, p, e in wire.texts], [
            (unknown, EP_PRIMARY), (other, EP_BACKUP), (new, EP_PRIMARY),
            (silent[0], EP_BACKUP), (silent[1], EP_BACKUP)])
        self.assertEqual((report["manual"], report["accepted"]), (2, 5))

    def test_a_backup_whose_number_hangs_holds_back_no_first_text(self):
        """RED in the old order, and RED if the first of the beat's two passes
        already sends the late texts: the page lane's own page then waits for
        the next beat."""
        campus = _Campus(self)
        silent, new, lane = campus.silent(5), campus.page(), []
        campus.organs["_page_lane"].side_effect = lambda *_a, **_kw: (
            lane.append(campus.page("harm_risk_notify")) or {})
        wire = _TimedWire(campus, hangs=(EP_BACKUP,))
        campus.beat(wire)
        self.assertEqual(wire.texts, [
            (0.0, new, EP_PRIMARY), (0.0, lane[0], EP_PRIMARY),
            (0.0, silent[0], EP_BACKUP)])

    def test_a_silent_pages_backup_is_texted_and_texted_again_once(self):
        """RED if the late round is dropped, or loses the one re-send; RED if
        that re-send goes before a first text."""
        campus = _Campus(self)
        silent = campus.silent(1)
        wire = _TimedWire(campus, hangs=(EP_BACKUP,))
        campus.beat(wire)
        new = campus.page()
        campus.beat(wire)
        campus.beat(wire)
        self.assertEqual([(p, e) for _t, p, e in wire.texts], [
            (silent[0], EP_BACKUP), (new, EP_PRIMARY), (silent[0], EP_BACKUP)])

    def test_a_first_text_that_went_to_the_backup_keeps_its_place(self):
        """RED if `_bound_to_backup` says yes to an emergency page nobody was
        texted for yet because the primary could not be."""
        campus = _Campus(self)
        campus.state.operators[(TENANT, counted.ONCALL)] = False
        first = campus.page()
        hanging = _TimedWire(campus, hangs=(EP_BACKUP,))
        campus.beat(hanging)
        campus.state.pages[first]["ack_deadline"] = (
            campus.state.now - timedelta(minutes=1))
        new = campus.page()
        wire = _TimedWire(campus)
        campus.beat(wire)
        self.assertEqual([p for _t, p, _e in hanging.texts + wire.texts],
                         [first, first, new])
        self.assertIsNone(campus.state.page_deliveries[first]["roster_revision"])

    def test_the_late_round_ends_and_goes_on_in_the_next_beat(self):
        """RED if slow answers let the late round hold a beat for as long as
        there are silent pages, or if the rest are never sent."""
        campus = _Campus(self)
        silent = campus.silent(6)
        wire = _TimedWire(campus, answers=5.0)
        report, _errors = campus.beat(wire)
        self.assertEqual((campus.t, report["accepted"], report.get("not_attempted")),
                         (20.0, 4, 2))
        campus.beat(wire)
        self.assertEqual([p for _t, p, _e in wire.texts], silent)

    def test_the_late_rounds_seconds_count_from_its_own_start(self):
        """RED if the first texts of the same pass use them up."""
        campus = _Campus(self)
        [silent] = campus.silent(1)
        new = []
        campus.organs["_page_lane"].side_effect = lambda *_a, **_kw: (
            new.extend(campus.page() for _ in range(5)) or {})
        wire = _TimedWire(campus, answers=5.0)
        report, _errors = campus.beat(wire)
        self.assertEqual([(t, p) for t, p, _e in wire.texts], [
            (0.0, new[0]), (5.0, new[1]), (10.0, new[2]), (15.0, new[3]),
            (20.0, new[4]), (25.0, silent)])
        self.assertEqual(report["late_seconds"], 5.0)


class PauseAfterALateRoundTest(unittest.TestCase):
    def _run(self, campus, wire):
        """The worker's own loop over the campus, until it stops."""
        with mock.patch.object(worker, "_connect", return_value=campus.conn):
            return worker.run_forever(
                "postgresql://fictional.example.edu/db", tenant_id=TENANT,
                adapter=wire, now=FIXED_NOW,
                send_budget=SendBudget(30.0, clock=lambda: campus.t))

    def _pauses(self, campus, wire, beats):
        """The seconds the worker waits after each of its first `beats`."""
        pauses = []

        def pause(seconds):
            pauses.append(seconds)
            campus.pass_time(seconds)
            return len(pauses) == beats
        with mock.patch.object(worker, "_sleep_unless_stopped", pause):
            self._run(campus, wire)
        return pauses

    def test_a_late_round_comes_out_of_the_pause(self):
        """RED if `run_forever` waits its whole interval after a late round:
        an emergency that arises in the round then waits that much longer."""
        campus = _Campus(self)
        campus.silent(6)
        self.assertEqual(
            self._pauses(campus, _TimedWire(campus, answers=5.0), 3),
            [10.0, 20.0, 30])

    def test_the_pause_is_never_below_zero(self):
        campus = _Campus(self)
        campus.silent(2)
        self.assertEqual(
            self._pauses(campus, _TimedWire(campus, answers=19.5), 2), [0, 30])

    def test_other_texts_leave_the_pause_as_it_is(self):
        """RED if more than the late round comes out of the pause, and RED if
        a round that sent nothing shortens it: the service hangs before it."""
        campus = _Campus(self)
        campus.page()
        self.assertEqual(
            self._pauses(campus, _TimedWire(campus, answers=5.0), 2), [30, 30])
        campus.silent(1)
        campus.page()
        wire = _TimedWire(campus, hangs=(EP_PRIMARY, EP_BACKUP))
        self.assertEqual(self._pauses(campus, wire, 1), [30])

    def test_a_stop_is_heard_when_the_pause_is_zero(self):
        """RED if a pause of zero skips the question whether to stop."""
        for moment in ("in the late round", "after the beat"):
            with self.subTest(moment):
                campus, beats, stop = _Campus(self), [], [False]
                campus.organs["_stop_requested"].side_effect = (
                    lambda: stop.pop(0) if len(stop) > 1 else stop[0])
                campus.silent(2)
                wire = _TimedWire(campus, answers=19.5)

                def log_beat(out):
                    beats.append(out)
                    self.assertEqual(len(beats), 1, "a beat after the stop")
                    if moment == "after the beat":
                        stop[:] = [False, True]  # past the loop's own look

                def pass_time(seconds):
                    _Campus.pass_time(campus, seconds)
                    if moment == "in the late round" and len(wire.texts) == 2:
                        stop[:] = [True]
                campus.pass_time = pass_time
                with mock.patch.object(worker, "_log_beat", log_beat):
                    out = self._run(campus, wire)
                self.assertEqual(out["page_delivery"]["late_seconds"], 39.0)


if __name__ == "__main__":
    unittest.main()
