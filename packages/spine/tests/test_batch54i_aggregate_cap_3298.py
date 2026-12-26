"""Fail-first unit witnesses for Batch 54I (`#3298 [P0]` — E9.2 rolling-window
blast-radius cap bypasses in `packages/spine/notify/aggregate_cap.py`).

Covers all five defects in `#3298`:
  1. Stateful `@property` TOCTOU & subclass smuggling on `PriorDispatch` /
     `InFlightDispatch` in `evaluate_windowed_aggregate_cap`.
  2. `dict` subclass smuggling & non-exact JSON keys/values across
     `is_two_human_approval`, `parse_cap_policy`, `prior_hold`, and
     `check_windowed_aggregate_cap`.
  3. `_require_aware_utc` `datetime` subclass rejection, single-read `FlipTz`
     without `astimezone()` / `fromutc()`, `timedelta` subclass rejection, and
     PostgreSQL ±15:59 UTC offset bounds.
  4. Pre-tenancy validation inversions, `CrossTenantStr` / `urn:uuid:` /
     `UUID`-subclass rejection, `str(...)` wrapping removal in
     `stamp_aggregate_cap_hold`, and `autocommit=False, IDLE -> INTRANS` /
     `INERROR` connection safety across all DB entry points.
  5. `_wire_attempt_lateral_sql` `spine.staging_quarantine` exclusion and
     tenant-scoped SQL hygiene (`test_tenancy_guard` zero unscoped hits).

Fictional data only (`example.edu`, `555-01xx`).
"""
from __future__ import annotations

import pathlib
import sys
import time
import types
import unittest
import uuid
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone, tzinfo
from unittest.mock import MagicMock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from psycopg.pq import TransactionStatus  # noqa: E402

from packages.spine.notify import aggregate_cap as agg  # noqa: E402
from packages.spine.tests import test_tenancy_guard  # noqa: E402

T1 = "00000000-0000-4000-8000-000000005401"
T2 = "00000000-0000-4000-8000-000000005402"
N1 = "00000000-0000-4000-8000-000000005411"
O1 = "00000000-0000-4000-8000-000000005421"
A1 = "00000000-0000-4000-8000-000000005431"
NOW = datetime(2026, 8, 16, 14, 0, tzinfo=timezone.utc)
WINDOW_SECONDS = 3600


def _people(prefix: str, count: int) -> tuple[str, ...]:
    return tuple(f"{prefix}-{i:03d}" for i in range(count))


class _CrossTenantStr(str):
    """`str` subclass whose `__str__` switches tenants across reads."""

    def __new__(cls, first: str, second: str):
        obj = super().__new__(cls, first)
        obj._first = first
        obj._second = second
        obj._calls = 0
        return obj

    def __str__(self) -> str:
        self._calls += 1
        return self._first if self._calls == 1 else self._second


class _EvilStr(str):
    pass


class _EvilInt(int):
    pass


class _EvilUUID(uuid.UUID):
    pass


class _EvilDatetime(datetime):
    pass


class _EvilTimedelta(timedelta):
    pass


class _EvilSecondApprovalDict(dict):
    """`dict` subclass hiding revocation/rejection flags from `__contains__`."""

    def __contains__(self, key: object) -> bool:
        if key in ("revoked", "revoked_at", "approved", "status"):
            return False
        return super().__contains__(key)


class _EvilArtifactDict(dict):
    pass


class _EvilCapDict(dict):
    pass


class _EvilHoldDict(dict):
    """`dict` subclass lying about `held` to bypass a standing cap hold."""

    def get(self, key, default=None):
        if key == "held":
            return False
        return super().get(key, default)


class _FlipTz(tzinfo):
    """Stateful `tzinfo` that flips/explodes if `utcoffset()` is called >1x
    or if `fromutc()` / `astimezone()` is ever invoked."""

    def __init__(self, first_offset: timedelta, second_offset=None, *, raise_second: bool = False):
        self._first = first_offset
        self._second = second_offset
        self._raise_second = raise_second
        self.utcoffset_calls = 0
        self.fromutc_calls = 0

    def utcoffset(self, dt):
        self.utcoffset_calls += 1
        if self.utcoffset_calls == 1:
            return self._first
        if self._raise_second:
            raise RuntimeError("utcoffset called more than once")
        return self._second

    def dst(self, dt):
        return timedelta(0)

    def tzname(self, dt):
        return "FLIP"

    def fromutc(self, dt):
        self.fromutc_calls += 1
        raise AssertionError("astimezone()/fromutc() must never be called")


class _TrackedConn:
    """Minimal psycopg-like connection double tracking `transaction_status`."""

    def __init__(
        self,
        *,
        session_tenant: str | None = T1,
        autocommit: bool = False,
        status: TransactionStatus = TransactionStatus.IDLE,
    ):
        self.session_tenant = session_tenant
        self.autocommit = autocommit
        self.info = types.SimpleNamespace(transaction_status=status)
        self.executed: list[tuple[str, object]] = []
        self.commits = 0
        self.rollbacks = 0
        self.transactions_entered = 0

    @contextmanager
    def transaction(self):
        self.transactions_entered += 1
        prev = self.info.transaction_status
        self.info.transaction_status = TransactionStatus.INTRANS
        try:
            yield
        except BaseException:
            self.rollbacks += 1
            self.info.transaction_status = prev
            raise
        else:
            self.commits += 1
            self.info.transaction_status = prev

    def rollback(self):
        self.rollbacks += 1
        self.info.transaction_status = TransactionStatus.IDLE

    def cursor(self, fetchone_queue=None, fetchall_queue=None, rowcount=1):
        return _TrackedCursor(
            self,
            fetchone_queue=fetchone_queue,
            fetchall_queue=fetchall_queue,
            rowcount=rowcount,
        )


class _TrackedCursor:
    def __init__(self, conn: _TrackedConn, *, fetchone_queue=None, fetchall_queue=None, rowcount=1):
        self.connection = conn
        self._fetchone_queue = list(fetchone_queue or [])
        self._fetchall_queue = list(fetchall_queue or [])
        self.rowcount = rowcount
        self._last_sql = ""

    def execute(self, sql, params=None):
        if self.connection.info.transaction_status == TransactionStatus.INERROR:
            raise RuntimeError("SQL attempted on INERROR connection")
        if (
            not self.connection.autocommit
            and self.connection.info.transaction_status == TransactionStatus.IDLE
        ):
            self.connection.info.transaction_status = TransactionStatus.INTRANS
        self.connection.executed.append((sql, params))
        self._last_sql = sql

    def fetchone(self):
        if "spine.current_tenant()" in self._last_sql:
            return (self.connection.session_tenant,)
        if "clock_timestamp()" in self._last_sql:
            return (NOW,)
        if self._fetchone_queue:
            return self._fetchone_queue.pop(0)
        return None

    def fetchall(self):
        if self._fetchall_queue:
            return self._fetchall_queue.pop(0)
        return []


# ── Defect 1: Stateful @property TOCTOU on PriorDispatch / InFlightDispatch ──


class Defect1DispatchSubclassToctouTest(unittest.TestCase):
    def test_flip_prior_dispatch_two_human_property_rejected(self):
        class FlipPriorDispatch(agg.PriorDispatch):
            def __init__(self, *, tenant_id, notice_id, dispatched_at, recipients):
                object.__setattr__(self, "tenant_id", tenant_id)
                object.__setattr__(self, "notice_id", notice_id)
                object.__setattr__(self, "dispatched_at", dispatched_at)
                object.__setattr__(self, "recipients", recipients)
                object.__setattr__(self, "_reads", 0)

            @property
            def two_human(self) -> bool:
                n = object.__getattribute__(self, "_reads") + 1
                object.__setattr__(self, "_reads", n)
                return False if n == 1 else True

        evil_prior = FlipPriorDispatch(
            tenant_id=T1,
            notice_id="n-flip-prior",
            dispatched_at=NOW - timedelta(minutes=5),
            recipients=_people("prior", 80),
        )
        with self.assertRaises(ValueError):
            agg.evaluate_windowed_aggregate_cap(
                tenant_id=T1,
                cap=150,
                window_seconds=WINDOW_SECONDS,
                now=NOW,
                candidate_members=_people("cand", 80),
                prior_dispatches=[evil_prior],
            )

    def test_flip_in_flight_dispatch_two_human_property_rejected(self):
        class FlipInFlightDispatch(agg.InFlightDispatch):
            def __init__(self, *, tenant_id, notice_id, recipients):
                object.__setattr__(self, "tenant_id", tenant_id)
                object.__setattr__(self, "notice_id", notice_id)
                object.__setattr__(self, "recipients", recipients)
                object.__setattr__(self, "_reads", 0)

            @property
            def two_human(self) -> bool:
                n = object.__getattribute__(self, "_reads") + 1
                object.__setattr__(self, "_reads", n)
                return False if n == 1 else True

        evil_claim = FlipInFlightDispatch(
            tenant_id=T1,
            notice_id="n-flip-claim",
            recipients=_people("claim", 80),
        )
        with self.assertRaises(ValueError):
            agg.evaluate_windowed_aggregate_cap(
                tenant_id=T1,
                cap=150,
                window_seconds=WINDOW_SECONDS,
                now=NOW,
                candidate_members=_people("cand", 80),
                prior_dispatches=[],
                in_flight_dispatches=[evil_claim],
            )

    def test_duck_typed_and_property_subclasses_rejected_even_with_two_human_candidate(self):
        class SubPrior(agg.PriorDispatch):
            pass

        class SubInFlight(agg.InFlightDispatch):
            pass

        fake_prior = types.SimpleNamespace(
            tenant_id=T1,
            notice_id="n-duck",
            dispatched_at=NOW - timedelta(minutes=1),
            recipients=_people("duck", 80),
            two_human=False,
        )
        fake_claim = types.SimpleNamespace(
            tenant_id=T1,
            notice_id="n-duck-c",
            recipients=_people("duckc", 80),
            two_human=False,
        )
        for bad_prior in (
            SubPrior(
                tenant_id=T1,
                notice_id="n-sub",
                dispatched_at=NOW - timedelta(minutes=1),
                recipients=_people("sub", 80),
            ),
            fake_prior,
        ):
            with self.subTest(bad_prior=type(bad_prior).__name__):
                with self.assertRaises(ValueError):
                    agg.evaluate_windowed_aggregate_cap(
                        tenant_id=T1,
                        cap=150,
                        window_seconds=WINDOW_SECONDS,
                        now=NOW,
                        candidate_members=_people("cand", 10),
                        prior_dispatches=[bad_prior],
                        candidate_two_human=True,
                    )
        for bad_claim in (
            SubInFlight(
                tenant_id=T1,
                notice_id="n-sub-c",
                recipients=_people("subc", 80),
            ),
            fake_claim,
        ):
            with self.subTest(bad_claim=type(bad_claim).__name__):
                with self.assertRaises(ValueError):
                    agg.evaluate_windowed_aggregate_cap(
                        tenant_id=T1,
                        cap=150,
                        window_seconds=WINDOW_SECONDS,
                        now=NOW,
                        candidate_members=_people("cand", 10),
                        prior_dispatches=[],
                        in_flight_dispatches=[bad_claim],
                        harm_correction=True,
                    )

    def test_exact_prior_and_in_flight_still_enforce_80_plus_80_cap(self):
        dec_prior = agg.evaluate_windowed_aggregate_cap(
            tenant_id=T1,
            cap=150,
            window_seconds=WINDOW_SECONDS,
            now=NOW,
            candidate_members=_people("cand", 80),
            prior_dispatches=[
                agg.PriorDispatch(
                    tenant_id=T1,
                    notice_id="n-exact-p",
                    dispatched_at=NOW - timedelta(minutes=2),
                    recipients=_people("prior", 80),
                    two_human=False,
                )
            ],
        )
        self.assertFalse(dec_prior.allowed)
        self.assertEqual(dec_prior.combined_distinct, 160)

        dec_claim = agg.evaluate_windowed_aggregate_cap(
            tenant_id=T1,
            cap=150,
            window_seconds=WINDOW_SECONDS,
            now=NOW,
            candidate_members=_people("cand", 80),
            prior_dispatches=[],
            in_flight_dispatches=[
                agg.InFlightDispatch(
                    tenant_id=T1,
                    notice_id="n-exact-c",
                    recipients=_people("claim", 80),
                    two_human=False,
                )
            ],
        )
        self.assertFalse(dec_claim.allowed)
        self.assertEqual(dec_claim.in_flight_distinct, 160)


# ── Defect 2: dict subclass smuggling in approval / policy / prior_hold ──────


class Defect2DictSubclassSmugglingTest(unittest.TestCase):
    def test_is_two_human_approval_rejects_evil_dict_subclasses_and_evil_keys(self):
        evil_second_cases = [
            _EvilSecondApprovalDict({"approver_ref": "provost-chen", "revoked": True}),
            _EvilSecondApprovalDict(
                {"approver_ref": "provost-chen", "revoked_at": "2026-08-16T12:00:00Z"}
            ),
            _EvilSecondApprovalDict({"approver_ref": "provost-chen", "approved": False}),
            _EvilSecondApprovalDict({"approver_ref": "provost-chen", "status": "revoked"}),
            _EvilSecondApprovalDict({"approver_ref": "provost-chen"}),
        ]
        for evil_second in evil_second_cases:
            with self.subTest(evil_second=dict(evil_second)):
                self.assertFalse(
                    agg.is_two_human_approval(
                        "dean-rivera", {"second_approval": evil_second}
                    )
                )

        # Outer artifact dict subclass
        self.assertFalse(
            agg.is_two_human_approval(
                "dean-rivera",
                _EvilArtifactDict({"second_approval": {"approver_ref": "provost-chen"}}),
            )
        )
        self.assertFalse(
            agg.is_two_human_approval(
                "dean-rivera",
                _EvilArtifactDict({"second_approver_ref": "provost-chen"}),
            )
        )

        # Plain dict carrying str-subclass keys or nested dict/list subclasses
        self.assertFalse(
            agg.is_two_human_approval(
                "dean-rivera",
                {
                    "second_approval": {
                        "approver_ref": "provost-chen",
                        _EvilStr("revoked"): True,
                    }
                },
            )
        )
        self.assertFalse(
            agg.is_two_human_approval(
                "dean-rivera",
                {_EvilStr("second_approver_ref"): "provost-chen"},
            )
        )
        self.assertFalse(
            agg.is_two_human_approval(
                "dean-rivera",
                {
                    "second_approval": {
                        "approver_ref": "provost-chen",
                        "meta": _EvilArtifactDict({"x": 1}),
                    }
                },
            )
        )

        # Cyclic dict must fail closed without RecursionError
        cyclic: dict[str, object] = {"second_approver_ref": "provost-chen"}
        cyclic["self"] = cyclic
        self.assertFalse(agg.is_two_human_approval("dean-rivera", cyclic))

        # Lawful plain dict still succeeds
        self.assertTrue(
            agg.is_two_human_approval(
                "dean-rivera",
                {
                    "second_approval": {
                        "approver_ref": "provost-chen",
                        "approved": True,
                        "revoked": False,
                        "revoked_at": None,
                        "status": "approved",
                    }
                },
            )
        )

    def test_parse_cap_policy_rejects_dict_and_scalar_subclasses(self):
        bad_policies = [
            _EvilCapDict({"cap": 150}),
            _EvilCapDict({"cap": 150, "window_seconds": 3600}),
            {_EvilStr("cap"): 150},
            {"cap": _EvilInt(150)},
            {"cap": 150, _EvilStr("window_seconds"): 3600},
            {"cap": 150, "window_seconds": _EvilInt(3600)},
            {"cap": 150, "meta": _EvilCapDict({"k": "v"})},
        ]
        for bad in bad_policies:
            with self.subTest(bad=repr(bad)):
                with self.assertRaises(ValueError):
                    agg.parse_cap_policy(bad)

        self.assertEqual(agg.parse_cap_policy({"cap": 150, "window_seconds": 3600}), (150, 3600))

    def test_prior_hold_rejects_evil_dict_subclass_fail_closed(self):
        bad_holds = [
            _EvilHoldDict({"held": True, "cap": 150, "combined_distinct": 160}),
            {_EvilStr("held"): True},
            {"held": True, "cap": _EvilInt(150)},
            {"held": True, "meta": _EvilArtifactDict({"x": 1})},
            "held",
            123,
        ]
        for bad_hold in bad_holds:
            with self.subTest(bad_hold=repr(bad_hold)):
                with self.assertRaises(ValueError):
                    agg.evaluate_windowed_aggregate_cap(
                        tenant_id=T1,
                        cap=150,
                        window_seconds=WINDOW_SECONDS,
                        now=NOW,
                        candidate_members=_people("cand", 10),
                        prior_dispatches=[],
                        prior_hold=bad_hold,
                    )

        # `_safe_nonneg_int` also rejects int subclasses
        self.assertEqual(agg._safe_nonneg_int(_EvilInt(42), 99), 99)

    def test_check_windowed_aggregate_cap_rejects_evil_hold_dict_from_db(self):
        conn = _TrackedConn(session_tenant=T1, autocommit=False)
        cur = conn.cursor(
            fetchone_queue=[
                (_EvilHoldDict({"held": True, "cap": 150, "combined_distinct": 160}),),
            ]
        )
        with self.assertRaises(ValueError):
            agg.check_windowed_aggregate_cap(
                cur,
                tenant_id=T1,
                notice_id=N1,
                cap=150,
                window_seconds=WINDOW_SECONDS,
                window_clock=NOW,
            )
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_decision_subclass_rejected_by_hold_helpers(self):
        class SubDecision(agg.AggregateCapDecision):
            pass

        sub_dec = SubDecision(
            allowed=False,
            held_prior=False,
            cap=150,
            window_seconds=WINDOW_SECONDS,
            prior_distinct=80,
            candidate_distinct=80,
            combined_distinct=160,
            in_flight_distinct=160,
            reason="over cap",
        )
        self.assertFalse(agg.should_stamp_aggregate_cap_hold(sub_dec))
        conn = _TrackedConn(session_tenant=T1, autocommit=False)
        cur = conn.cursor()
        with self.assertRaises(ValueError):
            agg.stamp_aggregate_cap_hold(
                cur,
                tenant_id=T1,
                notice_id=N1,
                decision=sub_dec,
                held_at=NOW,
            )
        self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)


# ── Defect 3: _require_aware_utc datetime subclass, FlipTz, PG offsets ───────


class Defect3RequireAwareUtcTest(unittest.TestCase):
    def test_rejects_datetime_subclass(self):
        evil_dt = _EvilDatetime(2026, 8, 16, 14, 0, tzinfo=timezone.utc)
        with self.assertRaises(ValueError):
            agg._require_aware_utc(evil_dt)

    def test_flip_tz_reads_utcoffset_once_and_never_calls_astimezone(self):
        tz_zero = _FlipTz(timedelta(0), None, raise_second=True)
        dt_zero = datetime(2026, 8, 16, 14, 0, tzinfo=tz_zero)
        got = agg._require_aware_utc(dt_zero)
        self.assertEqual(got, datetime(2026, 8, 16, 14, 0, tzinfo=timezone.utc))
        self.assertEqual(tz_zero.utcoffset_calls, 1)
        self.assertEqual(tz_zero.fromutc_calls, 0)

        tz_minus4 = _FlipTz(timedelta(hours=-4), timedelta(hours=10), raise_second=True)
        dt_minus4 = datetime(2026, 8, 16, 10, 0, tzinfo=tz_minus4)
        got_m4 = agg._require_aware_utc(dt_minus4)
        self.assertEqual(got_m4, datetime(2026, 8, 16, 14, 0, tzinfo=timezone.utc))
        self.assertEqual(tz_minus4.utcoffset_calls, 1)
        self.assertEqual(tz_minus4.fromutc_calls, 0)

        # Overflow path must also NOT call utcoffset a second time (e.g. via isoformat()).
        tz_ovf = _FlipTz(timedelta(hours=-5), None, raise_second=True)
        dt_ovf = datetime(9999, 12, 31, 23, 0, tzinfo=tz_ovf)
        with self.assertRaises(ValueError):
            agg._require_aware_utc(dt_ovf)
        self.assertEqual(tz_ovf.utcoffset_calls, 1)
        self.assertEqual(tz_ovf.fromutc_calls, 0)

    def test_rejects_timedelta_subclass_offset(self):
        tz_bad_td = _FlipTz(_EvilTimedelta(hours=1))
        dt = datetime(2026, 8, 16, 14, 0, tzinfo=tz_bad_td)
        with self.assertRaises(ValueError):
            agg._require_aware_utc(dt)
        self.assertEqual(tz_bad_td.utcoffset_calls, 1)

    def test_enforces_pg_valid_utc_offset_range(self):
        for bad_offset in (
            timedelta(hours=16),
            timedelta(hours=-16),
            timedelta(hours=15, minutes=59, seconds=1),
            timedelta(hours=-15, minutes=-59, seconds=-1),
            timedelta(hours=23, minutes=59),
            timedelta(hours=-23, minutes=-59),
        ):
            with self.subTest(bad_offset=bad_offset):
                dt = datetime(2026, 8, 16, 14, 0, tzinfo=timezone(bad_offset))
                with self.assertRaises(ValueError):
                    agg._require_aware_utc(dt)

        # Exact PG ±15:59 boundaries are lawful
        dt_hi = datetime(2026, 8, 16, 20, 0, tzinfo=timezone(timedelta(hours=15, minutes=59)))
        self.assertEqual(
            agg._require_aware_utc(dt_hi),
            datetime(2026, 8, 16, 4, 1, tzinfo=timezone.utc),
        )
        dt_lo = datetime(2026, 8, 16, 4, 0, tzinfo=timezone(timedelta(hours=-15, minutes=-59)))
        self.assertEqual(
            agg._require_aware_utc(dt_lo),
            datetime(2026, 8, 16, 19, 59, tzinfo=timezone.utc),
        )


# ── Defect 4: Pre-tenancy inversions, str(...) wrapping, IDLE/INERROR safety ─


class Defect4DbEntryPointHardeningTest(unittest.TestCase):
    def _sample_decision(self) -> agg.AggregateCapDecision:
        return agg.AggregateCapDecision(
            allowed=False,
            held_prior=False,
            cap=150,
            window_seconds=WINDOW_SECONDS,
            prior_distinct=80,
            candidate_distinct=80,
            combined_distinct=160,
            in_flight_distinct=160,
            reason="over cap",
        )

    def test_all_db_entry_points_reject_cross_tenant_str_and_urn_uuid_before_sql(self):
        bad_tenants = (
            _CrossTenantStr(T1, T2),
            _EvilUUID(T1),
            f"urn:uuid:{T1}",
            f"  {T1}  ",
            "not-a-uuid",
        )
        dec = self._sample_decision()
        for bad_t in bad_tenants:
            calls = [
                ("lock", lambda cur, t=bad_t: agg.lock_tenant_aggregate_cap(cur, tenant_id=t)),
                (
                    "resolve",
                    lambda cur, t=bad_t: agg._resolve_notice_recipients(
                        cur, tenant_id=t, notice_id=N1, recipient_count=1, traces=[]
                    ),
                ),
                (
                    "check",
                    lambda cur, t=bad_t: agg.check_windowed_aggregate_cap(
                        cur, tenant_id=t, notice_id=N1, cap=150, window_seconds=WINDOW_SECONDS
                    ),
                ),
                (
                    "stamp_hold",
                    lambda cur, t=bad_t: agg.stamp_aggregate_cap_hold(
                        cur, tenant_id=t, notice_id=N1, decision=dec, held_at=NOW
                    ),
                ),
                (
                    "stamp_thaw",
                    lambda cur, t=bad_t: agg.stamp_notice_thaw(
                        cur, tenant_id=t, notice_id=N1, thawed_at=NOW
                    ),
                ),
                (
                    "clear_thaw",
                    lambda cur, t=bad_t: agg.clear_notice_thaw(
                        cur, tenant_id=t, notice_id=N1, lease_id="lease-1"
                    ),
                ),
                (
                    "renew_thaw",
                    lambda cur, t=bad_t: agg.renew_notice_thaw_cur(
                        cur, tenant_id=t, notice_id=N1, lease_id="lease-1"
                    ),
                ),
            ]
            for label, fn in calls:
                with self.subTest(entry=label, tenant=repr(bad_t)):
                    conn = _TrackedConn(session_tenant=T1, autocommit=False)
                    cur = conn.cursor()
                    with self.assertRaises(ValueError):
                        fn(cur)
                    self.assertEqual(conn.executed, [], f"{label} ran SQL on invalid tenant_id")
                    self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_tenancy_guard_runs_before_secondary_validation_across_all_db_entry_points(self):
        dec = self._sample_decision()
        naive = NOW.replace(tzinfo=None)
        invocations = [
            (
                "resolve_bad_notice",
                lambda cur: agg._resolve_notice_recipients(
                    cur, tenant_id=T1, notice_id="not-a-uuid", recipient_count=1, traces=[]
                ),
            ),
            (
                "check_bad_notice_cap_window",
                lambda cur: agg.check_windowed_aggregate_cap(
                    cur,
                    tenant_id=T1,
                    notice_id="not-a-uuid",
                    cap=-5,
                    window_seconds=0,
                    include_live_claims="yes",  # type: ignore[arg-type]
                ),
            ),
            (
                "stamp_hold_bad_held_at",
                lambda cur: agg.stamp_aggregate_cap_hold(
                    cur,
                    tenant_id=T1,
                    notice_id="not-a-uuid",
                    decision=dec,
                    held_at=naive,
                ),
            ),
            (
                "stamp_thaw_bad_notice_window_lease_clock_vetted",
                lambda cur: agg.stamp_notice_thaw(
                    cur,
                    tenant_id=T1,
                    notice_id="not-a-uuid",
                    thawed_at=naive,
                    lease_id="",
                    window_seconds=-1,
                    vetted_delivery_ids="bad",
                ),
            ),
            (
                "clear_thaw_bad_notice_lease",
                lambda cur: agg.clear_notice_thaw(
                    cur, tenant_id=T1, notice_id="not-a-uuid", lease_id=""
                ),
            ),
            (
                "renew_thaw_bad_notice_lease",
                lambda cur: agg.renew_notice_thaw_cur(
                    cur, tenant_id=T1, notice_id="not-a-uuid", lease_id=""
                ),
            ),
        ]
        for session_t, expected_phrase in ((T2, "different campus"), (None, "app.tenant_id")):
            for label, fn in invocations:
                with self.subTest(session=session_t, entry=label):
                    conn = _TrackedConn(session_tenant=session_t, autocommit=False)
                    cur = conn.cursor()
                    with self.assertRaises(ValueError) as ctx:
                        fn(cur)
                    self.assertIn(expected_phrase, str(ctx.exception))
                    self.assertEqual(len(conn.executed), 1)
                    self.assertIn("spine.current_tenant()", conn.executed[0][0])
                    # Must NOT leave autocommit=False IDLE connection stranded in INTRANS!
                    self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_stamp_aggregate_cap_hold_rejects_str_and_uuid_subclasses(self):
        dec = self._sample_decision()
        for kwarg_name, bad_val in (
            ("approval_id", _EvilStr(A1)),
            ("approval_id", _EvilUUID(A1)),
            ("notice_id", _EvilStr(N1)),
            ("notice_id", _EvilUUID(N1)),
            ("outbox_id", _EvilStr(O1)),
            ("outbox_id", _EvilUUID(O1)),
        ):
            with self.subTest(field=kwarg_name, kind=type(bad_val).__name__):
                conn = _TrackedConn(session_tenant=T1, autocommit=False)
                cur = conn.cursor()
                kwargs = {
                    "tenant_id": T1,
                    "decision": dec,
                    "held_at": NOW,
                    "notice_id": N1,
                }
                kwargs[kwarg_name] = bad_val
                with self.assertRaises(ValueError):
                    agg.stamp_aggregate_cap_hold(cur, **kwargs)
                # Only assert_session_tenant ran; no UPDATE executed; rolled back to IDLE.
                self.assertEqual(len(conn.executed), 1)
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_inerror_connection_refused_before_sql_on_all_db_entry_points(self):
        dec = self._sample_decision()
        calls = [
            ("lock", lambda cur: agg.lock_tenant_aggregate_cap(cur, tenant_id=T1)),
            ("read_policy", lambda cur: agg.read_cap_policy(cur)),
            ("clock", lambda cur: agg.effective_window_clock(cur, None)),
            (
                "resolve",
                lambda cur: agg._resolve_notice_recipients(
                    cur, tenant_id=T1, notice_id=N1, recipient_count=0, traces=[]
                ),
            ),
            (
                "check",
                lambda cur: agg.check_windowed_aggregate_cap(
                    cur, tenant_id=T1, notice_id=N1, cap=150, window_seconds=WINDOW_SECONDS
                ),
            ),
            (
                "stamp_hold",
                lambda cur: agg.stamp_aggregate_cap_hold(
                    cur, tenant_id=T1, notice_id=N1, decision=dec, held_at=NOW
                ),
            ),
            (
                "stamp_thaw",
                lambda cur: agg.stamp_notice_thaw(
                    cur, tenant_id=T1, notice_id=N1, thawed_at=NOW
                ),
            ),
            (
                "clear_thaw",
                lambda cur: agg.clear_notice_thaw(
                    cur, tenant_id=T1, notice_id=N1, lease_id="lease-1"
                ),
            ),
            (
                "renew_thaw",
                lambda cur: agg.renew_notice_thaw_cur(
                    cur, tenant_id=T1, notice_id=N1, lease_id="lease-1"
                ),
            ),
        ]
        for label, fn in calls:
            with self.subTest(entry=label):
                conn = _TrackedConn(
                    session_tenant=T1,
                    autocommit=False,
                    status=TransactionStatus.INERROR,
                )
                cur = conn.cursor()
                with self.assertRaises(RuntimeError):
                    fn(cur)
                self.assertEqual(conn.executed, [])

    def test_read_helpers_return_idle_on_autocommit_false_and_preserve_intrans(self):
        # (a) autocommit=False, IDLE -> returns IDLE after read_cap_policy
        conn_idle = _TrackedConn(session_tenant=T1, autocommit=False)
        cur_idle = conn_idle.cursor(fetchone_queue=[({"cap": 150, "window_seconds": 3600}, 1)])
        self.assertEqual(agg.read_cap_policy(cur_idle), (150, 3600, 1))
        self.assertEqual(conn_idle.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(conn_idle.transactions_entered, 1)

        # (b) autocommit=False, IDLE -> returns IDLE after check_windowed_aggregate_cap
        conn_chk = _TrackedConn(session_tenant=T1, autocommit=False)
        cur_chk = conn_chk.cursor(
            fetchone_queue=[
                None,  # prior_hold query
                (A1, "dean-rivera", {}, 1, [], False),  # notice + approval + snapshot
            ],
            fetchall_queue=[
                [("member-1", True)],  # candidate _resolve_notice_recipients
                [],  # Source 1 outbox
                [],  # Source 2 delivery_projections
            ],
        )
        dec, _ = agg.check_windowed_aggregate_cap(
            cur_chk,
            tenant_id=T1,
            notice_id=N1,
            cap=150,
            window_seconds=WINDOW_SECONDS,
            window_clock=NOW,
        )
        self.assertTrue(dec.allowed)
        self.assertEqual(conn_chk.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(conn_chk.transactions_entered, 1)

        # (c) Caller-owned INTRANS -> preserves INTRANS without nested commit/rollback
        conn_tx = _TrackedConn(
            session_tenant=T1,
            autocommit=False,
            status=TransactionStatus.INTRANS,
        )
        cur_tx = conn_tx.cursor(fetchone_queue=[({"cap": 150}, 2)])
        self.assertEqual(agg.read_cap_policy(cur_tx), (150, agg.DEFAULT_AGGREGATE_CAP_WINDOW_SECONDS, 2))
        self.assertEqual(conn_tx.info.transaction_status, TransactionStatus.INTRANS)
        self.assertEqual(conn_tx.transactions_entered, 0)
        self.assertEqual(conn_tx.commits, 0)
        self.assertEqual(conn_tx.rollbacks, 0)


# ── Defect 5: _wire_attempt_lateral_sql excludes spine.staging_quarantine ────


class Defect5StagingQuarantineExclusionTest(unittest.TestCase):
    def test_wire_attempt_lateral_sql_excludes_quarantined_staging_rows(self):
        for enforce in (True, False):
            with self.subTest(enforce_upper_bound=enforce):
                sql = agg._wire_attempt_lateral_sql(enforce_upper_bound=enforce)
                self.assertIn("FROM spine.event_staging es", sql)
                self.assertIn("NOT EXISTS", sql)
                self.assertIn("FROM spine.staging_quarantine sq", sql)
                self.assertIn("sq.tenant_id = es.tenant_id", sql)
                self.assertIn("sq.staging_row->>'staging_id' = es.staging_id::text", sql)

    def test_check_windowed_aggregate_cap_emits_quarantine_exclusion_in_thaw_and_source2(self):
        conn = _TrackedConn(session_tenant=T1, autocommit=True)
        cur = conn.cursor(
            fetchone_queue=[
                None,  # prior_hold
                (A1, "dean-rivera", {}, 1, [], False),  # notice + approval
            ],
            fetchall_queue=[
                [("member-1", True, "00000000-0000-4000-8000-000000005499", True)],  # thaw proj
                [],  # Source 1 outbox
                [],  # Source 2 delivery_projections
            ],
        )
        dec, _ = agg.check_windowed_aggregate_cap(
            cur,
            tenant_id=T1,
            notice_id=N1,
            cap=150,
            window_seconds=WINDOW_SECONDS,
            window_clock=NOW,
            thaw_only=True,
        )
        self.assertTrue(dec.allowed)
        staging_queries = [sql for sql, _ in conn.executed if "spine.event_staging" in sql]
        self.assertEqual(len(staging_queries), 2)
        for sql in staging_queries:
            self.assertIn("spine.staging_quarantine sq", sql)
            self.assertIn("sq.tenant_id = es.tenant_id", sql)
            self.assertIn("sq.staging_row->>'staging_id' = es.staging_id::text", sql)

    def test_tenancy_guard_static_census_has_zero_unscoped_statements(self):
        rel = "packages/spine/notify/aggregate_cap.py"
        path = pathlib.Path(__file__).resolve().parents[3] / rel
        hits = test_tenancy_guard._unscoped_statements(path.read_text(encoding="utf-8"), rel)
        self.assertEqual(hits, [], f"unexpected unscoped SQL in {rel}: {hits!r}")


class AttackerRound1HardeningRegressionTest(unittest.TestCase):
    def test_p0_magicmock_cursor_does_not_crash_tx_status_guard(self):
        cur = MagicMock()
        cur.fetchone.side_effect = [({"cap": 150, "window_seconds": 3600}, 7)]
        self.assertEqual(agg.read_cap_policy(cur), (150, 3600, 7))

        cur_lock = MagicMock()
        cur_lock.fetchone.side_effect = [(T1,)]
        agg.lock_tenant_aggregate_cap(cur_lock, tenant_id=T1)

        cur_chk = MagicMock()
        cur_chk.fetchone.side_effect = [
            (T1,),
            None,
            (A1, "dean-rivera", {}, 1, [], False),
            (T1,),
        ]
        cur_chk.fetchall.side_effect = [
            [("member-1", True)],
            [],
            [],
        ]
        dec, _ = agg.check_windowed_aggregate_cap(
            cur_chk,
            tenant_id=T1,
            notice_id=N1,
            cap=150,
            window_seconds=WINDOW_SECONDS,
            window_clock=NOW,
        )
        self.assertTrue(dec.allowed)

    def test_p1_shared_dag_depth_30_completes_fast_and_non_finite_floats_rejected(self):
        # Shared DAG of depth 30 has 2^30 paths; memoized validation must finish in <50ms.
        node: list[object] = [1]
        for _ in range(30):
            node = [node, node]
        dag_payload = {"cap": 150, "dag": node}
        # This thread's CPU time: the call only computes, and a busy machine does not spend it.
        t0 = time.thread_time()
        self.assertEqual(agg.parse_cap_policy(dag_payload), (150, agg.DEFAULT_AGGREGATE_CAP_WINDOW_SECONDS))
        elapsed_ms = (time.thread_time() - t0) * 1000.0
        self.assertLess(elapsed_ms, 50.0, f"shared DAG took {elapsed_ms:.1f}ms (expected <50ms)")

        # Non-finite floats (NaN / +Inf / -Inf) must be rejected everywhere.
        for bad_float in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(bad_float=bad_float):
                self.assertFalse(agg._is_exact_json_value(bad_float))
                self.assertFalse(
                    agg.is_two_human_approval(
                        "dean-rivera",
                        {
                            "second_approval": {
                                "approver_ref": "provost-chen",
                                "score": bad_float,
                            }
                        },
                    )
                )
                with self.assertRaises(ValueError):
                    agg.parse_cap_policy({"cap": 150, "extra": bad_float})
                with self.assertRaises(ValueError):
                    agg.evaluate_windowed_aggregate_cap(
                        tenant_id=T1,
                        cap=150,
                        window_seconds=WINDOW_SECONDS,
                        now=NOW,
                        candidate_members=_people("nf", 5),
                        prior_dispatches=[],
                        prior_hold={"held": True, "score": bad_float},
                    )

    def test_p1_tainted_aggregate_cap_decision_rejected_by_hold_helpers(self):
        tainted_decisions = [
            agg.AggregateCapDecision(
                allowed=False,
                held_prior=False,
                cap="pii@example.edu",  # type: ignore[arg-type]
                window_seconds=WINDOW_SECONDS,
                prior_distinct=80,
                candidate_distinct=80,
                combined_distinct=160,
                in_flight_distinct=160,
            ),
            agg.AggregateCapDecision(
                allowed=False,
                held_prior=False,
                cap=float("nan"),  # type: ignore[arg-type]
                window_seconds=WINDOW_SECONDS,
                prior_distinct=80,
                candidate_distinct=80,
                combined_distinct=160,
                in_flight_distinct=160,
            ),
            agg.AggregateCapDecision(
                allowed=False,
                held_prior=False,
                cap=True,  # type: ignore[arg-type]
                window_seconds=WINDOW_SECONDS,
                prior_distinct=80,
                candidate_distinct=80,
                combined_distinct=160,
                in_flight_distinct=160,
            ),
            agg.AggregateCapDecision(
                allowed=False,
                held_prior=False,
                cap=_EvilInt(150),
                window_seconds=WINDOW_SECONDS,
                prior_distinct=80,
                candidate_distinct=80,
                combined_distinct=160,
                in_flight_distinct=160,
            ),
            agg.AggregateCapDecision(
                allowed=False,
                held_prior=False,
                cap=150,
                window_seconds=0,
                prior_distinct=80,
                candidate_distinct=80,
                combined_distinct=160,
                in_flight_distinct=160,
            ),
            agg.AggregateCapDecision(
                allowed=False,
                held_prior=False,
                cap=150,
                window_seconds=agg.MAX_AGGREGATE_CAP_WINDOW_SECONDS + 1,
                prior_distinct=80,
                candidate_distinct=80,
                combined_distinct=160,
                in_flight_distinct=160,
            ),
            agg.AggregateCapDecision(
                allowed=False,
                held_prior=False,
                cap=150,
                window_seconds=WINDOW_SECONDS,
                prior_distinct=-1,
                candidate_distinct=80,
                combined_distinct=160,
                in_flight_distinct=160,
            ),
        ]
        for bad_dec in tainted_decisions:
            with self.subTest(bad_dec=bad_dec):
                self.assertFalse(agg.should_stamp_aggregate_cap_hold(bad_dec))
                conn = _TrackedConn(session_tenant=T1, autocommit=False)
                cur = conn.cursor()
                with self.assertRaises(ValueError):
                    agg.stamp_aggregate_cap_hold(
                        cur,
                        tenant_id=T1,
                        notice_id=N1,
                        decision=bad_dec,
                        held_at=NOW,
                    )
                self.assertEqual(len(conn.executed), 1)
                self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

    def test_p1_mutating_iterable_cannot_clear_sticky_prior_hold(self):
        for target_arg in ("candidate_members", "prior_dispatches", "in_flight_dispatches"):
            with self.subTest(mutator=target_arg):
                hold_dict: dict[str, object] = {
                    "held": True,
                    "cap": 150,
                    "prior_distinct": 80,
                    "combined_distinct": 160,
                    "window_seconds": WINDOW_SECONDS,
                }

                class _MutatingMembers:
                    def __iter__(self):
                        hold_dict["held"] = False
                        hold_dict["combined_distinct"] = 0
                        yield "member-mut-001"

                class _MutatingDispatches:
                    def __iter__(self):
                        hold_dict.clear()
                        return iter(())

                kwargs = {
                    "tenant_id": T1,
                    "cap": 150,
                    "window_seconds": WINDOW_SECONDS,
                    "now": NOW,
                    "candidate_members": ("member-ok-001",),
                    "prior_dispatches": (),
                    "in_flight_dispatches": (),
                    "prior_hold": hold_dict,
                }
                if target_arg == "candidate_members":
                    kwargs["candidate_members"] = _MutatingMembers()
                else:
                    kwargs[target_arg] = _MutatingDispatches()

                dec = agg.evaluate_windowed_aggregate_cap(**kwargs)
                self.assertFalse(dec.allowed)
                self.assertTrue(dec.held_prior)
                self.assertEqual(dec.prior_distinct, 80)
                self.assertEqual(dec.combined_distinct, 160)

    def test_p2_noop_thaw_returns_idle_and_expected_state_and_non_iterable_refused(self):
        # (a) stamp_notice_thaw with zero queued rows on autocommit=False IDLE rolls back cleanly.
        conn_idle = _TrackedConn(session_tenant=T1, autocommit=False)
        cur_idle = conn_idle.cursor(fetchone_queue=[(0, None, [])])
        self.assertIsNone(
            agg.stamp_notice_thaw(cur_idle, tenant_id=T1, notice_id=N1, thawed_at=NOW)
        )
        self.assertEqual(conn_idle.info.transaction_status, TransactionStatus.IDLE)
        self.assertEqual(conn_idle.rollbacks, 1)

        # Caller-owned INTRANS is NOT rolled back on zero queued rows.
        conn_tx = _TrackedConn(
            session_tenant=T1, autocommit=False, status=TransactionStatus.INTRANS
        )
        cur_tx = conn_tx.cursor(fetchone_queue=[(0, None, [])])
        self.assertIsNone(
            agg.stamp_notice_thaw(cur_tx, tenant_id=T1, notice_id=N1, thawed_at=NOW)
        )
        self.assertEqual(conn_tx.info.transaction_status, TransactionStatus.INTRANS)
        self.assertEqual(conn_tx.rollbacks, 0)

        # (b) stamp_aggregate_cap_hold rejects missing both IDs and invalid/spoofed expected_state.
        valid_dec = agg.AggregateCapDecision(
            allowed=False,
            held_prior=False,
            cap=150,
            window_seconds=WINDOW_SECONDS,
            prior_distinct=80,
            candidate_distinct=80,
            combined_distinct=160,
            in_flight_distinct=160,
        )

        class _EvilEq:
            def __eq__(self, other):
                return other == "pending"

        conn_noid = _TrackedConn(session_tenant=T1, autocommit=False)
        with self.assertRaises(ValueError):
            agg.stamp_aggregate_cap_hold(
                conn_noid.cursor(),
                tenant_id=T1,
                decision=valid_dec,
                held_at=NOW,
            )
        self.assertEqual(conn_noid.info.transaction_status, TransactionStatus.IDLE)

        for bad_state in ("bogus", _EvilStr("pending"), _EvilEq(), 123):
            with self.subTest(expected_state=repr(bad_state)):
                conn_es = _TrackedConn(session_tenant=T1, autocommit=False)
                with self.assertRaises(ValueError):
                    agg.stamp_aggregate_cap_hold(
                        conn_es.cursor(),
                        tenant_id=T1,
                        notice_id=N1,
                        decision=valid_dec,
                        held_at=NOW,
                        expected_state=bad_state,  # type: ignore[arg-type]
                    )
                self.assertEqual(conn_es.info.transaction_status, TransactionStatus.IDLE)

        # (c) Non-iterable prior_dispatches / in_flight_dispatches raise ValueError (not TypeError).
        for non_iter in (None, 123):
            with self.subTest(prior_non_iter=non_iter):
                with self.assertRaises(ValueError):
                    agg.evaluate_windowed_aggregate_cap(
                        tenant_id=T1,
                        cap=150,
                        window_seconds=WINDOW_SECONDS,
                        now=NOW,
                        candidate_members=_people("ni", 5),
                        prior_dispatches=non_iter,  # type: ignore[arg-type]
                    )
            with self.subTest(in_flight_non_iter=non_iter):
                with self.assertRaises(ValueError):
                    agg.evaluate_windowed_aggregate_cap(
                        tenant_id=T1,
                        cap=150,
                        window_seconds=WINDOW_SECONDS,
                        now=NOW,
                        candidate_members=_people("ni", 5),
                        prior_dispatches=(),
                        in_flight_dispatches=non_iter,  # type: ignore[arg-type]
                    )


if __name__ == "__main__":
    unittest.main()
