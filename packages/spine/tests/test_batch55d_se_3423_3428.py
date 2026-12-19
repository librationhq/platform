"""Batch 55D-SE fail-first zero-DB unit tests for #3423, #3424, #3427, #3428.

Drives every defect through its public entry point with fictional data only
(`example.edu`, synthetic UUIDs, explicit clocks, no DB):

  - #3423 [P1] (`serious_event._extract_trace_reason_refs`,
    `_read_consent_and_reachability_on_cursor`,
    `evaluate_notice_dispatch_posture`):
      1. Multi-trace audience where trace 0 resolves 2 members and trace 1
         has a dangling/deleted/foreign-tenant ref fails closed
         (`SeriousEventRefused`) instead of passing `len(signed_people) < len(traces)`.
      2. Mixed valid + dangling ref in a single trace fails closed instead of
         silently dropping the dangling ref.
      3. Single trace resolving 2 distinct members fails closed (`len(signed_people) != len(traces)`
         parity with `notify/send.py:1046`).
      4. Two traces resolving to the same single member fail closed.
      5. Valid 1-member multi-ref trace and valid 2-member 2-trace audiences
         succeed cleanly.
  - #3424 [P1] (`serious_event` authority/write entry points & `*_on_cursor` helpers):
      1. `assert_session_tenant(cur, tid)` runs STRICTLY BEFORE `_validate_actor_ref(actor_ref)`
         on `require_serious_event_authority`, `activate_serious_event_mode`,
         `renew_serious_event_mode`, and `stand_down_serious_event_mode`.
      2. `_active_mode_for_notice_on_cursor` and ALL sibling `*_on_cursor`
         helpers validate `tenant_id` via `_validate_uuid()` (blocking
         `DirectCrossTenantStr` tenancy bypass and `"urn:uuid:<session_tid>"`
         raw PG `22P02`) and enforce `assert_session_tenant(cur, tid)`.
  - #3427 [P1] (`serious_event._validate_channels`, `_validate_channel_set`,
    `_live_modes_ordered`, `schedule_pending_notices`):
      Accept ONLY exact built-in `list`/`tuple`/`set`/`frozenset` (using `is`
      identity), rejecting `dict`/`Mapping`, `UserString`, `memoryview`,
      subclasses, generators, and metaclass `__eq__` spoofs.
  - #3428 [P2] (`serious_event.py` & `worker.py`):
      1. `_validate_tenant_timezone()` rejects `"Factory"` and `"posixrules"`
         and requires membership in `zoneinfo.available_timezones()`.
      2. `schedule_pending_notices()` strictly validates `item.notice_id` and
         `item.outbox_id` (exact non-blank `str`, no control/bidi/invisible/
         surrogate chars, no leading/trailing whitespace, no duplicate
         `outbox_id`) with zero `.strip()` calls in `serious_event.py`.
      3. `worker._dispatch()` excludes `se_batch.suppressed_duplicates` so a
         scheduled notice's duplicate pending outbox row is never dispatched
         in the same beat (both `mode_applied=True` and `mode_applied=False`).
      4. `require_aware_utc()` catches `OverflowError` from `ts.utcoffset()`
         as `SeriousEventError` and reads `utcoffset()` exactly once.
"""
from __future__ import annotations

import ast
import pathlib
import sys
import unittest
from collections import UserString
from datetime import datetime, timedelta, timezone, tzinfo
from types import MappingProxyType, SimpleNamespace
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import worker as worker_mod  # noqa: E402
from packages.spine.notify import serious_event as se  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[3]
SERIOUS_EVENT_MOD = REPO / "packages" / "spine" / "notify" / "serious_event.py"

T_A = "00000000-0000-4000-8000-000000005501"
T_B = "00000000-0000-4000-8000-000000005502"
NOTICE_1 = "00000000-0000-4000-8000-000000005511"
NOTICE_2 = "00000000-0000-4000-8000-000000005512"
OUTBOX_1 = "00000000-0000-4000-8000-000000005521"
OUTBOX_1_DUP = "00000000-0000-4000-8000-000000005522"
OUTBOX_2 = "00000000-0000-4000-8000-000000005523"
MODE_1 = "00000000-0000-4000-8000-000000005531"
REF_ALICE = "00000000-0000-4000-8000-000000005541"
REF_ALICE_2 = "00000000-0000-4000-8000-000000005542"
REF_BOB = "00000000-0000-4000-8000-000000005543"
REF_DANGLING = "00000000-0000-4000-8000-000000005549"

QUIET_NOW = datetime(2026, 8, 7, 6, 30, tzinfo=timezone.utc)
QUIET_HOURS = {"start": "21:00", "end": "08:00"}
CAMPUS_TZ = "America/New_York"


class _StrSub(str):
    pass


class _DirectCrossTenantStr(str):
    """Adversarial str subclass whose `__str__` spoofs session tenant `T_A`
    while its raw underlying string value is foreign tenant `T_B`."""

    def __new__(cls, raw: str, spoofed: str):
        obj = super().__new__(cls, raw)
        obj._spoofed = spoofed
        return obj

    def __str__(self) -> str:
        return self._spoofed


class _ListSub(list):
    pass


class _TupleSub(tuple):
    pass


class _SetSub(set):
    pass


class _FrozenSetSub(frozenset):
    pass


class _EqSpoofMeta(type):
    def __eq__(cls, other: object) -> bool:
        return True

    def __hash__(cls) -> int:
        return object.__hash__(cls)


class _MetaSpoofMapping(dict, metaclass=_EqSpoofMeta):
    pass


def _tx_idle():
    try:
        from psycopg.pq import TransactionStatus

        return TransactionStatus.IDLE
    except ImportError:
        return 0


def _active_mode(
    *,
    tenant_id: str = T_A,
    mode_id: str = MODE_1,
    scope_zone: str | None = None,
) -> se.SeriousEventEpisode:
    act = QUIET_NOW - timedelta(minutes=10)
    return se.SeriousEventEpisode(
        tenant_id=tenant_id,
        mode_id=mode_id,
        activated_by="dean-rivera",
        reason="Active campus emergency",
        scope_zone=scope_zone,
        activated_at=act,
        ttl_minutes=60,
        expires_at=act + timedelta(minutes=60),
    )


def _episode_row(ep: se.SeriousEventEpisode) -> tuple:
    return (
        ep.tenant_id,
        ep.mode_id,
        ep.activated_by,
        ep.reason,
        ep.scope_zone,
        ep.activated_at,
        ep.ttl_minutes,
        ep.expires_at,
        ep.ended_at,
        ep.ended_reason,
        ep.ended_by,
        ep.end_reason_text,
        ep.supersedes_mode_id,
    )


def _make_posture_stub(
    *,
    epoch: dict,
    audience_rows: list[tuple],
    contact_rows: list[tuple],
    suppression_rows: list[tuple] | None = None,
    mode_row: tuple | None = None,
    tenant_tz: str | None = CAMPUS_TZ,
    session_tenant: str | None = T_A,
):
    executed: list[tuple[str, object]] = []
    supp_rows = list(suppression_rows or [])

    class _Cur:
        def __init__(self):
            self._one = None
            self._many: list[tuple] = []

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def execute(self, sql, params=None):
            s = " ".join(str(sql).split())
            executed.append((s, params))
            self._one = None
            self._many = []
            if s == "SELECT spine.current_tenant()":
                self._one = (session_tenant,)
            elif s.startswith("SET TRANSACTION ISOLATION LEVEL"):
                return
            elif s.startswith("SELECT timezone FROM spine.tenants"):
                self._one = (tenant_tz,) if tenant_tz is not None else None
            elif "FROM spine.memberships" in s and "spine.declared_dependencies" in s:
                # Faithfully execute the SQL CTE semantics over `audience_rows`
                # (`(ref_id, member_ref, is_live)`): evaluate `trace_checks`
                # (`all_refs_resolved` + `distinct_members == 1`) when `params`
                # carries `(trace_idxs, trace_refs)` and aggregate `bool_or(is_live)`.
                if (
                    "trace_checks" in s
                    and "all_refs_resolved" in s
                    and "distinct_members <> 1" in s
                    and isinstance(params, tuple)
                    and len(params) >= 6
                ):
                    by_ref: dict[str, list[tuple[str, bool]]] = {}
                    for rid, mref, live in audience_rows:
                        by_ref.setdefault(rid.lower(), []).append((mref, bool(live)))
                    trace_idxs, trace_refs = params[4], params[5]
                    by_trace: dict[int, list[str]] = {}
                    for tidx, ref in zip(trace_idxs, trace_refs):
                        by_trace.setdefault(tidx, []).append(ref.lower())
                    failed = False
                    for _tidx, refs in by_trace.items():
                        members_in_trace: set[str] = set()
                        for ref in refs:
                            hits = by_ref.get(ref)
                            if not hits:
                                failed = True
                                break
                            for mref, _live in hits:
                                members_in_trace.add(mref)
                        if failed or len(members_in_trace) != 1:
                            failed = True
                            break
                    if failed:
                        self._many = []
                    else:
                        agg: dict[str, bool] = {}
                        for _rid, mref, live in audience_rows:
                            agg[mref] = agg.get(mref, False) or bool(live)
                        self._many = sorted(agg.items())
                else:
                    agg = {}
                    for _rid, mref, live in audience_rows:
                        agg[mref] = agg.get(mref, False) or bool(live)
                    self._many = sorted(agg.items())
            elif "FROM spine.member_contacts" in s:
                self._many = list(contact_rows)
            elif "FROM spine.channel_suppressions" in s:
                self._many = list(supp_rows)
            elif "FROM spine.serious_event_modes" in s:
                self._one = mode_row
            else:
                raise AssertionError(f"unexpected SQL in posture stub: {s}")

        def fetchone(self):
            return self._one

        def fetchall(self):
            return list(self._many)

    class _Conn:
        autocommit = True
        closed = False
        info = SimpleNamespace(transaction_status=_tx_idle())

        def transaction(self):
            class _Tx:
                def __enter__(self_tx):
                    return self_tx

                def __exit__(self_tx, *a):
                    return False

            return _Tx()

        def cursor(self):
            return _Cur()

    fake_dispatch = mock.MagicMock()

    class _FakeEpochStale(Exception):
        pass

    fake_dispatch.EpochStale = _FakeEpochStale
    fake_dispatch.verify_epoch_on_cursor.return_value = epoch
    return _Conn(), fake_dispatch, executed


class Issue3423TraceResolutionAndCardinalityTest(unittest.TestCase):
    """[P1] #3423: per-trace reason_ref resolution, zero dangling refs,
    and exact len(signed_people) != len(traces) cardinality parity."""

    def _epoch(self, traces, *, count: int = 2):
        return {
            "urgency": "urgent",
            "safety_adjacent": True,
            "harm_correction": False,
            "quiet_hours": QUIET_HOURS,
            "fallback_cascade_window": 15,
            "global_frozen": False,
            "tenant_frozen": False,
            "effective_recipient_count": count,
            "blast_radius_cap": 150,
            "two_human_approval": False,
            "graph_release": "rel/v1",
            "inclusion_traces": traces,
        }

    def test_3423_case1_two_traces_with_dangling_second_trace_refused(self):
        mode = _active_mode()
        traces = [
            {"reason_refs": [REF_ALICE, REF_BOB]},
            {"reason_refs": [REF_DANGLING]},
        ]
        conn, fake_dispatch, executed = _make_posture_stub(
            epoch=self._epoch(traces, count=2),
            audience_rows=[
                (REF_ALICE, "alice@example.edu", True),
                (REF_BOB, "bob@example.edu", True),
            ],
            contact_rows=[
                ("alice@example.edu", "sms", "sms-alice-a", False),
                ("bob@example.edu", "sms", "sms-bob-a", False),
            ],
            mode_row=_episode_row(mode),
        )
        with mock.patch.dict(sys.modules, {"packages.spine.notify.dispatch": fake_dispatch}):
            with self.assertRaises(se.SeriousEventRefused):
                se.evaluate_notice_dispatch_posture(
                    conn, tenant_id=T_A, notice_id=NOTICE_1, now=QUIET_NOW
                )
        self.assertFalse(any("spine.member_contacts" in s for s, _ in executed))

    def test_3423_case2_single_trace_with_dangling_ref_refused(self):
        mode = _active_mode()
        traces = [{"reason_refs": [REF_ALICE, REF_DANGLING]}]
        conn, fake_dispatch, executed = _make_posture_stub(
            epoch=self._epoch(traces, count=1),
            audience_rows=[(REF_ALICE, "alice@example.edu", True)],
            contact_rows=[("alice@example.edu", "sms", "sms-alice-a", False)],
            mode_row=_episode_row(mode),
        )
        with mock.patch.dict(sys.modules, {"packages.spine.notify.dispatch": fake_dispatch}):
            with self.assertRaises(se.SeriousEventRefused):
                se.evaluate_notice_dispatch_posture(
                    conn, tenant_id=T_A, notice_id=NOTICE_1, now=QUIET_NOW
                )
        self.assertFalse(any("spine.member_contacts" in s for s, _ in executed))

    def test_3423_case3_single_trace_resolving_two_members_refused(self):
        mode = _active_mode()
        traces = [{"reason_refs": [REF_ALICE, REF_BOB]}]
        conn, fake_dispatch, executed = _make_posture_stub(
            epoch=self._epoch(traces, count=1),
            audience_rows=[
                (REF_ALICE, "alice@example.edu", True),
                (REF_BOB, "bob@example.edu", True),
            ],
            contact_rows=[
                ("alice@example.edu", "sms", "sms-alice-a", False),
                ("bob@example.edu", "sms", "sms-bob-a", False),
            ],
            mode_row=_episode_row(mode),
        )
        with mock.patch.dict(sys.modules, {"packages.spine.notify.dispatch": fake_dispatch}):
            with self.assertRaises(se.SeriousEventRefused):
                se.evaluate_notice_dispatch_posture(
                    conn, tenant_id=T_A, notice_id=NOTICE_1, now=QUIET_NOW
                )
        self.assertFalse(any("spine.member_contacts" in s for s, _ in executed))

    def test_3423_case4_two_traces_resolving_to_same_member_refused(self):
        mode = _active_mode()
        traces = [
            {"reason_refs": [REF_ALICE]},
            {"reason_refs": [REF_ALICE_2]},
        ]
        conn, fake_dispatch, executed = _make_posture_stub(
            epoch=self._epoch(traces, count=2),
            audience_rows=[
                (REF_ALICE, "alice@example.edu", True),
                (REF_ALICE_2, "alice@example.edu", True),
            ],
            contact_rows=[("alice@example.edu", "sms", "sms-alice-a", False)],
            mode_row=_episode_row(mode),
        )
        with mock.patch.dict(sys.modules, {"packages.spine.notify.dispatch": fake_dispatch}):
            with self.assertRaises(se.SeriousEventRefused):
                se.evaluate_notice_dispatch_posture(
                    conn, tenant_id=T_A, notice_id=NOTICE_1, now=QUIET_NOW
                )
        self.assertFalse(any("spine.member_contacts" in s for s, _ in executed))

    def test_3423_positive_multi_ref_single_member_and_multi_trace_succeed(self):
        mode = _active_mode()
        # 1) Single trace with 2 refs for same member (one live membership, one revoked dep)
        traces_single = [{"reason_refs": [REF_ALICE, REF_ALICE_2]}]
        conn1, fd1, executed1 = _make_posture_stub(
            epoch=self._epoch(traces_single, count=1),
            audience_rows=[
                (REF_ALICE, "alice@example.edu", True),
                (REF_ALICE_2, "alice@example.edu", False),
            ],
            contact_rows=[
                ("alice@example.edu", "sms", "sms-alice-a", False),
                ("alice@example.edu", "email", "alice@example.edu", False),
            ],
            mode_row=_episode_row(mode),
        )
        with mock.patch.dict(sys.modules, {"packages.spine.notify.dispatch": fd1}):
            plan1 = se.evaluate_notice_dispatch_posture(
                conn1, tenant_id=T_A, notice_id=NOTICE_1, now=QUIET_NOW
            )
        self.assertTrue(plan1.mode_applied)
        self.assertEqual(plan1.serious_event_mode_id, mode.mode_id)
        # Verify SQL enforces per-trace resolution & cardinality via trace_checks CTE
        aud_sql = next(
            s for s, _ in executed1 if "FROM spine.memberships" in s
        )
        self.assertIn("membership_id AS ref_id", aud_sql)
        self.assertIn("dep_id AS ref_id", aud_sql)
        self.assertIn("trace_checks", aud_sql)
        self.assertIn("bool_and(r.ref_id IS NOT NULL)", aud_sql)
        self.assertIn("distinct_members <> 1", aud_sql)

        # 2) Two traces cleanly bound to two distinct members
        traces_two = [
            {"reason_refs": [REF_ALICE]},
            {"reason_refs": [REF_BOB]},
        ]
        conn2, fd2, _ = _make_posture_stub(
            epoch=self._epoch(traces_two, count=2),
            audience_rows=[
                (REF_ALICE, "alice@example.edu", True),
                (REF_BOB, "bob@example.edu", True),
            ],
            contact_rows=[
                ("alice@example.edu", "sms", "sms-alice-a", False),
                ("bob@example.edu", "sms", "sms-bob-a", False),
            ],
            mode_row=_episode_row(mode),
        )
        with mock.patch.dict(sys.modules, {"packages.spine.notify.dispatch": fd2}):
            plan2 = se.evaluate_notice_dispatch_posture(
                conn2, tenant_id=T_A, notice_id=NOTICE_1, now=QUIET_NOW
            )
        self.assertTrue(plan2.mode_applied)

    def test_3423_urn_uuid_in_trace_reason_refs_refused(self):
        with self.assertRaises(se.SeriousEventRefused):
            se._extract_trace_reason_refs([{"reason_refs": [f"urn:uuid:{REF_ALICE}"]}])


class Issue3424ActorOrderAndCursorHelperUuidTenancyTest(unittest.TestCase):
    """[P1] #3424: session tenancy before _validate_actor_ref on all 4 authority/write
    entry points, plus _validate_uuid + assert_session_tenant on *_on_cursor helpers."""

    def _make_conn(self, *, session_tenant: str | None = T_B):
        sql_log: list[tuple[str, object]] = []

        class _Cur:
            def __init__(self):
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
                else:
                    raise AssertionError(f"unexpected SQL after tenancy/UUID check: {s}")

            def fetchone(self):
                return self._one

            def fetchall(self):
                return list(self._many)

        class _Conn:
            autocommit = True
            closed = False
            info = SimpleNamespace(transaction_status=_tx_idle())

            def transaction(self):
                class _Tx:
                    def __enter__(self_tx):
                        return self_tx

                    def __exit__(self_tx, *a):
                        return False

                return _Tx()

            def cursor(self):
                return _Cur()

        return _Conn(), _Cur(), sql_log

    def test_3424_mismatched_session_tenant_refused_before_invalid_actor_ref(self):
        bad_actors = ("", " dean-rivera ", _StrSub("dean-rivera"), 123, None)
        for bad_actor in bad_actors:
            cases = [
                (
                    "require_serious_event_authority",
                    lambda c, a=bad_actor: se.require_serious_event_authority(
                        c, tenant_id=T_A, actor_ref=a, scope_zone="campus"
                    ),
                ),
                (
                    "activate_serious_event_mode",
                    lambda c, a=bad_actor: se.activate_serious_event_mode(
                        c, tenant_id=T_A, actor_ref=a, reason="", now="bad", ttl_minutes=-1
                    ),
                ),
                (
                    "renew_serious_event_mode",
                    lambda c, a=bad_actor: se.renew_serious_event_mode(
                        c, tenant_id=T_A, mode_id="bad", actor_ref=a, reason="", now="bad"
                    ),
                ),
                (
                    "stand_down_serious_event_mode",
                    lambda c, a=bad_actor: se.stand_down_serious_event_mode(
                        c, tenant_id=T_A, mode_id="bad", actor_ref=a, reason="", now="bad"
                    ),
                ),
            ]
            for name, fn in cases:
                with self.subTest(entry=name, actor_ref=repr(bad_actor)):
                    conn, _, sql_log = self._make_conn(session_tenant=T_B)
                    with self.assertRaises(ValueError) as ctx:
                        fn(conn)
                    self.assertNotIsInstance(ctx.exception, se.SeriousEventError)
                    self.assertIn("session's tenant", str(ctx.exception))
                    self.assertEqual([s for s, _ in sql_log], ["SELECT spine.current_tenant()"])

    def test_3424_matching_session_tenant_still_rejects_bad_actor_ref_with_serious_event_error(self):
        for name, fn in (
            (
                "require_serious_event_authority",
                lambda c: se.require_serious_event_authority(
                    c, tenant_id=T_A, actor_ref=_StrSub("dean-rivera")
                ),
            ),
            (
                "activate_serious_event_mode",
                lambda c: se.activate_serious_event_mode(
                    c, tenant_id=T_A, actor_ref="", reason="ok", now=QUIET_NOW
                ),
            ),
            (
                "renew_serious_event_mode",
                lambda c: se.renew_serious_event_mode(
                    c, tenant_id=T_A, mode_id=MODE_1, actor_ref=" bad ", reason="ok", now=QUIET_NOW
                ),
            ),
            (
                "stand_down_serious_event_mode",
                lambda c: se.stand_down_serious_event_mode(
                    c, tenant_id=T_A, mode_id=MODE_1, actor_ref=None, reason="ok", now=QUIET_NOW
                ),
            ),
        ):
            with self.subTest(entry=name):
                conn, _, sql_log = self._make_conn(session_tenant=T_A)
                with self.assertRaises(se.SeriousEventError):
                    fn(conn)
                self.assertEqual([s for s, _ in sql_log], ["SELECT spine.current_tenant()"])

    def test_3424_cursor_helpers_reject_direct_cross_tenant_str_and_urn_uuid_and_mismatch(self):
        spoofed_tid = _DirectCrossTenantStr(T_B, T_A)
        urn_tid = f"urn:uuid:{T_A}"

        cursor_calls = [
            (
                "_require_active_non_shield_on_cursor",
                lambda cur, t: se._require_active_non_shield_on_cursor(
                    cur, tenant_id=t, actor_ref="dean-rivera"
                ),
                True,
            ),
            (
                "_active_modes_on_cursor",
                lambda cur, t: se._active_modes_on_cursor(
                    cur, tenant_id=t, now_utc=QUIET_NOW
                ),
                True,
            ),
            (
                "_active_mode_on_cursor",
                lambda cur, t: se._active_mode_on_cursor(
                    cur, tenant_id=t, now_utc=QUIET_NOW, scope_zone=None
                ),
                True,
            ),
            (
                "_active_mode_for_notice_on_cursor(zone=None)",
                lambda cur, t: se._active_mode_for_notice_on_cursor(
                    cur, tenant_id=t, notice_id=NOTICE_1, now_utc=QUIET_NOW
                ),
                True,
            ),
            (
                "_active_mode_for_notice_on_cursor(zone=bldg-aspen)",
                lambda cur, t: se._active_mode_for_notice_on_cursor(
                    cur,
                    tenant_id=t,
                    notice_id=NOTICE_1,
                    now_utc=QUIET_NOW,
                    notice_zone="bldg-aspen",
                ),
                True,
            ),
            (
                "_resolve_notice_zones_on_cursor(empty)",
                lambda cur, t: se._resolve_notice_zones_on_cursor(
                    cur, tenant_id=t, notice_ids=[], active_zones=[]
                ),
                True,
            ),
            (
                "_resolve_notice_zones_on_cursor(non-empty)",
                lambda cur, t: se._resolve_notice_zones_on_cursor(
                    cur, tenant_id=t, notice_ids=[NOTICE_1], active_zones=["zone-north"]
                ),
                True,
            ),
            (
                "_resolve_explicit_notice_zones_on_cursor(empty)",
                lambda cur, t: se._resolve_explicit_notice_zones_on_cursor(
                    cur, tenant_id=t, explicit_zones={}, active_zones=[]
                ),
                True,
            ),
            (
                "_resolve_explicit_notice_zones_on_cursor(non-empty)",
                lambda cur, t: se._resolve_explicit_notice_zones_on_cursor(
                    cur,
                    tenant_id=t,
                    explicit_zones={NOTICE_1: "bldg-aspen"},
                    active_zones=["zone-north"],
                ),
                True,
            ),
            (
                "_read_consent_and_reachability_on_cursor",
                lambda cur, t: se._read_consent_and_reachability_on_cursor(
                    cur,
                    tenant_id=t,
                    traces=[{"reason_refs": [REF_ALICE]}],
                    channels=("sms",),
                ),
                True,
            ),
            (
                "_read_consent_posture_on_cursor",
                lambda cur, t: se._read_consent_posture_on_cursor(
                    cur,
                    tenant_id=t,
                    traces=[{"reason_refs": [REF_ALICE]}],
                    channels=("sms",),
                ),
                True,
            ),
            (
                "_read_suppressed_channels_on_cursor",
                lambda cur, t: se._read_suppressed_channels_on_cursor(
                    cur,
                    tenant_id=t,
                    traces=[{"reason_refs": [REF_ALICE]}],
                    channels=("sms",),
                ),
                True,
            ),
        ]

        for label, call, checks_session in cursor_calls:
            for bad_label, bad_tid in (("DirectCrossTenantStr", spoofed_tid), ("urn_uuid", urn_tid)):
                with self.subTest(helper=label, attack=bad_label):
                    _, cur, sql_log = self._make_conn(session_tenant=T_A)
                    with self.assertRaises(se.SeriousEventError):
                        call(cur, bad_tid)
                    self.assertEqual(
                        sql_log,
                        [],
                        f"{label} executed SQL before rejecting {bad_label}: {sql_log}",
                    )
            if checks_session:
                with self.subTest(helper=label, attack="mismatched_session_tenant"):
                    _, cur, sql_log = self._make_conn(session_tenant=T_B)
                    with self.assertRaises(ValueError) as ctx:
                        call(cur, T_A)
                    self.assertNotIsInstance(ctx.exception, se.SeriousEventError)
                    self.assertIn("session's tenant", str(ctx.exception))
                    self.assertEqual([s for s, _ in sql_log], ["SELECT spine.current_tenant()"])


class Issue3427ExactContainerValidationTest(unittest.TestCase):
    """[P1] #3427: only exact built-in list/tuple/set/frozenset accepted."""

    def test_3427_rejects_mappings_userstring_memoryview_subclasses_generators_and_meta_spoof(self):
        mode = _active_mode()
        item = se.NoticeScheduleItem(
            notice_id=NOTICE_1,
            created_at=QUIET_NOW - timedelta(minutes=2),
            urgency="urgent",
            safety_adjacent=True,
        )

        bad_channel_containers = [
            ("dict_false_flags", {"sms": False, "email": False}),
            ("mapping_proxy", MappingProxyType({"sms": False})),
            ("user_string", UserString("sms")),
            ("memoryview", memoryview(b"sms")),
            ("list_sub", _ListSub(["sms"])),
            ("tuple_sub", _TupleSub(("sms",))),
            ("set_sub", _SetSub({"sms"})),
            ("frozenset_sub", _FrozenSetSub({"sms"})),
            ("generator", (c for c in ("sms",))),
            ("meta_eq_spoof", _MetaSpoofMapping({"sms": False})),
        ]

        for label, bad in bad_channel_containers:
            with self.subTest(target="_validate_channels", container=label):
                with self.assertRaises(se.SeriousEventError):
                    se._validate_channels(bad)
            with self.subTest(target="_validate_channel_set", container=label):
                with self.assertRaises(se.SeriousEventError):
                    se._validate_channel_set(bad, name="no_endpoint_channels")

        # Concrete life-safety impact check: dict {"sms": False, "email": False}
        # must NEVER silently iterate keys to refuse an urgent evacuation or
        # suppress a routine notice!
        with self.assertRaises(se.SeriousEventError):
            se.plan_channels_under_mode(
                urgency="urgent",
                safety_adjacent=True,
                channels=("sms", "email"),
                tenant_timezone=CAMPUS_TZ,
                quiet_hours=QUIET_HOURS,
                cascade_window_minutes=15,
                now=QUIET_NOW,
                mode=mode,
                tenant_id=T_A,
                no_endpoint_channels={"sms": False, "email": False},  # type: ignore[arg-type]
            )
        with self.assertRaises(se.SeriousEventError):
            se.plan_channels_under_mode(
                urgency="routine",
                safety_adjacent=False,
                channels=("sms", "email"),
                tenant_timezone=CAMPUS_TZ,
                quiet_hours=QUIET_HOURS,
                cascade_window_minutes=15,
                now=QUIET_NOW,
                mode=None,
                tenant_id=T_A,
                opted_out_channels={"sms": False, "email": False},  # type: ignore[arg-type]
            )

        # _live_modes_ordered & schedule_pending_notices
        bad_mode_containers = [
            ("dict", {mode: True}),
            ("mapping_proxy", MappingProxyType({mode: True})),
            ("user_string", UserString("mode")),
            ("memoryview", memoryview(b"mode")),
            ("list_sub", _ListSub([mode])),
            ("tuple_sub", _TupleSub((mode,))),
            ("set_sub", _SetSub({mode})),
            ("frozenset_sub", _FrozenSetSub({mode})),
            ("generator", (m for m in (mode,))),
            ("meta_eq_spoof", _MetaSpoofMapping({mode: True})),
        ]
        for label, bad in bad_mode_containers:
            with self.subTest(target="_live_modes_ordered", container=label):
                with self.assertRaises(se.SeriousEventError):
                    se._live_modes_ordered(bad, tenant_id=T_A, now_utc=QUIET_NOW)

        bad_notice_containers = [
            ("dict", {item: True}),
            ("mapping_proxy", MappingProxyType({item: True})),
            ("user_string", UserString("notice")),
            ("memoryview", memoryview(b"notice")),
            ("list_sub", _ListSub([item])),
            ("tuple_sub", _TupleSub((item,))),
            ("set_sub", _SetSub({item})),
            ("frozenset_sub", _FrozenSetSub({item})),
            ("generator", (it for it in (item,))),
            ("meta_eq_spoof", _MetaSpoofMapping({item: True})),
        ]
        for label, bad in bad_notice_containers:
            with self.subTest(target="schedule_pending_notices", container=label):
                with self.assertRaises(se.SeriousEventError):
                    se.schedule_pending_notices(
                        bad, mode=mode, tenant_id=T_A, now=QUIET_NOW
                    )

    def test_3427_accepts_exact_builtin_list_tuple_set_frozenset(self):
        mode = _active_mode()
        item = se.NoticeScheduleItem(
            notice_id=NOTICE_1,
            created_at=QUIET_NOW - timedelta(minutes=2),
            urgency="urgent",
            safety_adjacent=True,
        )
        for ctor in (list, tuple, set, frozenset):
            self.assertEqual(set(se._validate_channels(ctor(["sms", "email"]))), {"sms", "email"})
            self.assertEqual(
                se._validate_channel_set(ctor(["sms"]), name="opted_out_channels"),
                frozenset({"sms"}),
            )
            self.assertEqual(
                se._live_modes_ordered(ctor([mode]), tenant_id=T_A, now_utc=QUIET_NOW),
                (mode,),
            )
            batch = se.schedule_pending_notices(
                ctor([item]), mode=ctor([mode]), tenant_id=T_A, now=QUIET_NOW
            )
            self.assertTrue(batch.mode_applied)
            self.assertEqual(len(batch.scheduled), 1)


class Issue3428TimezoneScheduleItemWorkerDupOverflowTest(unittest.TestCase):
    """[P2] #3428: Factory/posixrules timezone refusal, NoticeScheduleItem
    notice_id/outbox_id strict validation & dedup, worker.py suppressed_duplicates
    exclusion, and require_aware_utc OverflowError handling."""

    def test_3428_1_rejects_factory_and_posixrules_timezones(self):
        for bad_tz in ("Factory", "factory", "posixrules", "POSIXRULES", "Not/AZone"):
            with self.subTest(bad_tz=bad_tz):
                with self.assertRaises(se.SeriousEventError):
                    se._validate_tenant_timezone(bad_tz)
                with self.assertRaises(se.SeriousEventError):
                    se.plan_channels_under_mode(
                        urgency="routine",
                        safety_adjacent=False,
                        channels=("sms",),
                        tenant_timezone=bad_tz,
                        quiet_hours=QUIET_HOURS,
                        cascade_window_minutes=15,
                        now=QUIET_NOW,
                        mode=None,
                        tenant_id=T_A,
                    )
        self.assertEqual(se._validate_tenant_timezone("America/New_York"), "America/New_York")
        self.assertEqual(se._validate_tenant_timezone("UTC"), "UTC")
        self.assertIsNone(se._validate_tenant_timezone(None))

    def test_3428_2_validates_notice_id_and_outbox_id_strictly_and_dedups_outbox_id(self):
        bad_ids = (
            "",
            "   ",
            " ord-1",
            "ord-1 ",
            "\tord-1",
            "ord-1\n",
            "ord-\x00-1",
            "ord-\u202e-1",
            "ord-\u200b-1",
            "ord-\u2800-1",
            "ord-\ud800-1",
            "\u2800",
            _StrSub("ord-1"),
            123,
        )
        for bad in bad_ids:
            with self.subTest(field="notice_id", value=repr(bad)):
                it = se.NoticeScheduleItem(
                    notice_id=bad,  # type: ignore[arg-type]
                    created_at=QUIET_NOW - timedelta(minutes=1),
                    urgency="routine",
                )
                with self.assertRaises(se.SeriousEventError):
                    se.schedule_pending_notices([it], mode=None, tenant_id=T_A, now=QUIET_NOW)
            with self.subTest(field="outbox_id", value=repr(bad)):
                it = se.NoticeScheduleItem(
                    notice_id=NOTICE_1,
                    outbox_id=bad,  # type: ignore[arg-type]
                    created_at=QUIET_NOW - timedelta(minutes=1),
                    urgency="routine",
                )
                with self.assertRaises(se.SeriousEventError):
                    se.schedule_pending_notices([it], mode=None, tenant_id=T_A, now=QUIET_NOW)

        # Duplicate outbox_id (exact and case-variant UUID) across distinct notices refused!
        for dup_pair in (
            (OUTBOX_1, OUTBOX_1),
            (OUTBOX_1, OUTBOX_1.upper()),
            ("ob-same", "ob-same"),
        ):
            with self.subTest(dup_outbox_ids=dup_pair):
                items = [
                    se.NoticeScheduleItem(
                        notice_id=NOTICE_1,
                        outbox_id=dup_pair[0],
                        created_at=QUIET_NOW - timedelta(minutes=2),
                        urgency="routine",
                    ),
                    se.NoticeScheduleItem(
                        notice_id=NOTICE_2,
                        outbox_id=dup_pair[1],
                        created_at=QUIET_NOW - timedelta(minutes=1),
                        urgency="routine",
                    ),
                ]
                with self.assertRaises(se.SeriousEventError):
                    se.schedule_pending_notices(items, mode=None, tenant_id=T_A, now=QUIET_NOW)

        # Static check: zero .strip()/.lstrip()/.rstrip() anywhere in serious_event.py
        src = SERIOUS_EVENT_MOD.read_text(encoding="utf-8")
        tree = ast.parse(src, filename=str(SERIOUS_EVENT_MOD))
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                self.assertNotIn(
                    node.func.attr,
                    ("strip", "lstrip", "rstrip"),
                    f"forbidden .{node.func.attr}() at line {node.lineno}",
                )

    def test_3428_3_worker_dispatch_excludes_suppressed_duplicates(self):
        for mode_applied in (True, False):
            with self.subTest(mode_applied=mode_applied):
                sched_item = se.NoticeScheduleItem(
                    notice_id=NOTICE_1,
                    outbox_id=OUTBOX_1,
                    created_at=QUIET_NOW - timedelta(minutes=2),
                    urgency="urgent",
                    safety_adjacent=True,
                )
                dup_item = se.NoticeScheduleItem(
                    notice_id=NOTICE_1,
                    outbox_id=OUTBOX_1_DUP,
                    created_at=QUIET_NOW - timedelta(minutes=1),
                    urgency="urgent",
                    safety_adjacent=True,
                )
                se_batch = se.ScheduledBatch(
                    scheduled=(sched_item,),
                    deferred_ordinary=(),
                    mode_applied=mode_applied,
                    serious_event_mode_id=MODE_1 if mode_applied else None,
                    active_mode_ids=(MODE_1,) if mode_applied else (),
                    suppressed_duplicates=(dup_item,),
                )
                sent_outbox_ids: list[str] = []

                def _fake_run_send(_conn, *, outbox_id, **_kw):
                    sent_outbox_ids.append(outbox_id)
                    return {"outbox_id": outbox_id, "notice_id": NOTICE_1}

                fake_adapter = SimpleNamespace(wire="fake")
                with (
                    mock.patch.object(worker_mod, "_enclosure"),
                    mock.patch.object(worker_mod, "_arm_approved", return_value=0),
                    mock.patch.object(
                        worker_mod, "prioritize_pending_dispatches", return_value=se_batch
                    ),
                    mock.patch.object(
                        worker_mod,
                        "_pending_items",
                        return_value=[OUTBOX_1, OUTBOX_1_DUP, OUTBOX_2],
                    ),
                    mock.patch.object(worker_mod, "run_send", side_effect=_fake_run_send),
                    mock.patch.object(worker_mod, "_resume_stranded", return_value={}),
                    mock.patch.object(worker_mod, "mark_ambiguous", return_value=0),
                    mock.patch.object(worker_mod, "reconcile_ambiguous", return_value={}),
                    mock.patch.object(worker_mod, "release_deferred", return_value=[]),
                ):
                    worker_mod._dispatch(
                        object(),
                        tenant_id=T_A,
                        adapter=fake_adapter,
                        claimant="worker-test",
                        send_clock=QUIET_NOW,
                    )
                self.assertEqual(
                    sent_outbox_ids,
                    [OUTBOX_1, OUTBOX_2],
                    f"suppressed duplicate {OUTBOX_1_DUP} leaked to run_send!",
                )

        # Stubs returning suppressed_duplicates=None must not raise TypeError
        none_dup_batch = SimpleNamespace(
            scheduled=(),
            deferred_ordinary=(),
            mode_applied=False,
            serious_event_mode_id=None,
            suppressed_duplicates=None,
        )
        sent_none: list[str] = []
        with (
            mock.patch.object(worker_mod, "_enclosure"),
            mock.patch.object(worker_mod, "_arm_approved", return_value=0),
            mock.patch.object(
                worker_mod, "prioritize_pending_dispatches", return_value=none_dup_batch
            ),
            mock.patch.object(worker_mod, "_pending_items", return_value=[OUTBOX_1]),
            mock.patch.object(
                worker_mod,
                "run_send",
                side_effect=lambda _c, *, outbox_id, **_kw: sent_none.append(outbox_id) or {"outbox_id": outbox_id},
            ),
            mock.patch.object(worker_mod, "_resume_stranded", return_value={}),
            mock.patch.object(worker_mod, "mark_ambiguous", return_value=0),
            mock.patch.object(worker_mod, "reconcile_ambiguous", return_value={}),
            mock.patch.object(worker_mod, "release_deferred", return_value=[]),
        ):
            worker_mod._dispatch(
                object(),
                tenant_id=T_A,
                adapter=SimpleNamespace(wire="fake"),
                claimant="worker-test",
                send_clock=QUIET_NOW,
            )
        self.assertEqual(sent_none, [OUTBOX_1])

    def test_3428_4_require_aware_utc_catches_utcoffset_overflow_and_reads_once(self):
        class _OverflowOffsetTz(tzinfo):
            def utcoffset(self, dt):
                raise OverflowError("offset computation overflowed")

            def tzname(self, dt):
                return "OVF"

            def dst(self, dt):
                return timedelta(0)

        class _FlipOnceTz(tzinfo):
            def __init__(self):
                self.reads = 0

            def utcoffset(self, dt):
                self.reads += 1
                if self.reads == 1:
                    return timedelta(hours=-4)
                return timedelta(hours=5)

            def tzname(self, dt):
                return "FLIP"

            def dst(self, dt):
                return timedelta(0)

            def fromutc(self, dt):
                raise AssertionError("astimezone/fromutc must never be called")

        dt_ovf = datetime(2026, 8, 7, 12, 0, tzinfo=_OverflowOffsetTz())
        with self.assertRaises(se.SeriousEventError):
            se.require_aware_utc(dt_ovf)

        flip_tz = _FlipOnceTz()
        dt_flip = datetime(2026, 8, 7, 2, 30, tzinfo=flip_tz)
        out = se.require_aware_utc(dt_flip)
        self.assertEqual(flip_tz.reads, 1)
        self.assertEqual(out, datetime(2026, 8, 7, 6, 30, tzinfo=timezone.utc))
        self.assertIs(out.tzinfo, timezone.utc)


if __name__ == "__main__":
    unittest.main()
