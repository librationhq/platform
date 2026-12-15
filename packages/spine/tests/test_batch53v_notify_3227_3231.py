"""Batch 53V fail-first zero-DB unit tests for #3227, #3228, #3229, #3230, #3231.

Drives every defect through its public entry point with fictional data only
(`example.edu`, `555-01xx`, explicit clocks, no DB):
  - #3227 [P1] (`serious_event._read_consent_and_reachability_on_cursor` /
    `evaluate_notice_dispatch_posture`):
      1. Out-of-audience `member_ref` fails closed (`SeriousEventRefused`)
         without querying `spine.member_contacts` or `spine.channel_suppressions`
         (blocks both 100%-STOP bypass and tenant-wide contact/STOP oracle).
      2. Zero `member_contacts` rows on requested `channels` returns
         `no_endpoint_channels = frozenset(channels)` (all channels refused as
         `no_endpoint`, `mode_applied=False`).
      3. Non-empty `traces` with `reason_refs` resolving 0 rows in
         `spine.memberships`/`declared_dependencies` fails closed
         (`SeriousEventRefused`).
  - #3228 [P1] (`serious_event.order_pending_outbox_items`):
      1. `LEFT JOIN spine.approvals a` scopes to `a.card_id = n.card_id` AND
         `NOT (COALESCE(a.artifact, '{}'::jsonb) ? 'ride_back')`.
      2. Duplicate canonical-`notice_id` pending outbox rows propagate every
         suppressed duplicate `outbox_id` into `deferred_ordinary` without
         double-counting `ordinary_max_per_beat` (both when the canonical
         representative is scheduled AND when it is deferred).
      3. Explicit `notice_zones={nid: None}` falls through to
         `_resolve_notice_zones_on_cursor()`; explicit non-None child zone
         not in `active_zones` walks `graph.edges` containment to its active
         parent zone.
  - #3229 [P1] (`serious_event` validators):
      1. Exact `type(x) is str/int/bool/dict` across all 12 core validators
         (rejecting `str`/`int`/`dict` subclasses with `SeriousEventError`,
         never leaking raw `ValueError` from `roles.is_canonical_operator_handle`).
      2. `_validate_quiet_hours()` snapshots `start`/`end` once from an exact
         `dict` with exact `str` values (zero TOCTOU).
  - #3230 [P1] (`serious_event` 10 DB entry points):
      1. `assert_session_tenant(cur, tid)` (and Ruling-140
         `_require_active_non_shield_on_cursor()` on authority-gated entries)
         runs BEFORE secondary argument validation (no shield/bad-tenant oracle).
      2. `active_serious_event_modes`, `active_serious_event_mode`, and
         `list_serious_event_episodes` wrap bare `SELECT`s on `autocommit=False,
         IDLE` connections in a read-only transaction (no dirty `INTRANS` leak),
         while keeping `autocommit=True` and active-tx (`INTRANS`) callers clean.
  - #3231 [P1] (`notify/compose.py` & `notify/living_audience.py`):
      1. `compose_notice()` enforces `READ COMMITTED`, refuses `INTRANS` for
         ordinary notices (preventing savepoint `member_web` advisory-lock leak)
         while permitting `harm_correction=True` inside confession's outer tx,
         and locks/re-checks `spine.reports FOR SHARE` after `select_and_fill()`.
      2. `compose_notice()` enforces exact `type(urgency) is str` and exact
         `type(audience_idx) is int` (rejecting `bool` and `str`/`int` subclasses).
      3. `compose.py` (`rendering_artifact`, `compose_notice`, `record_approval`)
         and `living_audience.py` (`observe_standing_notices`, `_observe`) run
         `assert_session_tenant()` BEFORE secondary input validation AND
         canonicalize `tenant_id` via `require_canonical_uuid` before any SQL
         (rejecting `"urn:uuid:<session-tenant>"` with `ValueError`, never raw `22P02`).
"""
from __future__ import annotations

import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.notify import compose as compose_mod  # noqa: E402
from packages.spine.notify import living_audience as la_mod  # noqa: E402
from packages.spine.notify import serious_event as se  # noqa: E402
from packages.spine.notify.templates import Selection  # noqa: E402

T_A = "00000000-0000-4000-8000-000000005301"
T_B = "00000000-0000-4000-8000-000000005302"
CARD_1 = "00000000-0000-4000-8000-000000005311"
NOTICE_1 = "00000000-0000-4000-8000-000000005321"
NOTICE_2 = "00000000-0000-4000-8000-000000005322"
NOTICE_3 = "00000000-0000-4000-8000-000000005323"
SNAP_1 = "00000000-0000-4000-8000-000000005331"
MODE_1 = "00000000-0000-4000-8000-000000005341"
REF_1 = "00000000-0000-4000-8000-000000005351"
QUIET_NOW = datetime(2026, 8, 7, 6, 30, tzinfo=timezone.utc)
QUIET_HOURS = {"start": "21:00", "end": "08:00"}
CAMPUS_TZ = "America/New_York"


class _StrSub(str):
    pass


class _IntSub(int):
    pass


class _DictSub(dict):
    pass


class _ToctouQuietHours(dict):
    def __init__(self):
        super().__init__(start="21:00", end="08:00")
        self._reads = 0

    def __getitem__(self, key):
        self._reads += 1
        if key == "start" and self._reads >= 2:
            return "not-a-time"
        return super().__getitem__(key)


def _tx_idle():
    try:
        from psycopg.pq import TransactionStatus

        return TransactionStatus.IDLE
    except ImportError:
        return 0


def _tx_intrans():
    try:
        from psycopg.pq import TransactionStatus

        return TransactionStatus.INTRANS
    except ImportError:
        return 2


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
                self._many = list(audience_rows)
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


class Issue3227ConsentReachabilityFailClosedTest(unittest.TestCase):
    """[P1] #3227: out-of-audience member_ref refusal, empty contacts fail-closed,
    and unresolved non-empty reason_refs refusal."""

    def _base_epoch(self, *, urgency="routine", safety_adjacent=False, harm_correction=False):
        return {
            "urgency": urgency,
            "safety_adjacent": safety_adjacent,
            "harm_correction": harm_correction,
            "quiet_hours": QUIET_HOURS,
            "fallback_cascade_window": 15,
            "global_frozen": False,
            "tenant_frozen": False,
            "effective_recipient_count": 1,
            "blast_radius_cap": 150,
            "two_human_approval": False,
            "graph_release": "rel/v1",
            "inclusion_traces": [{"reason_refs": [REF_1]}],
        }

    def test_3227_out_of_audience_member_ref_fails_closed_without_contact_or_stop_query(self):
        mode = _active_mode()
        # Signed audience is 100% STOPPED (`m-stopped`), while outsider has active contacts.
        conn, fake_dispatch, executed = _make_posture_stub(
            epoch=self._base_epoch(urgency="urgent", safety_adjacent=True, harm_correction=True),
            audience_rows=[("m-stopped@example.edu", True)],
            contact_rows=[
                ("m-outsider@example.edu", "sms", "+12015550101", False),
                ("m-outsider@example.edu", "email", "outsider@example.edu", False),
            ],
            mode_row=_episode_row(mode),
        )
        with mock.patch.dict(sys.modules, {"packages.spine.notify.dispatch": fake_dispatch}):
            with self.assertRaises(se.SeriousEventRefused):
                se.evaluate_notice_dispatch_posture(
                    conn,
                    tenant_id=T_A,
                    notice_id=NOTICE_1,
                    now=QUIET_NOW,
                    member_ref="m-outsider@example.edu",
                )
        # Must NEVER query member_contacts or channel_suppressions for an out-of-audience member.
        self.assertFalse(
            any("spine.member_contacts" in sql for sql, _ in executed),
            f"out-of-audience member_ref leaked contact query: {executed}",
        )
        self.assertFalse(
            any("spine.channel_suppressions" in sql for sql, _ in executed),
            f"out-of-audience member_ref leaked suppression query: {executed}",
        )

    def test_3227_empty_signed_audience_refuses_member_ref_without_contact_or_stop_query(self):
        mode = _active_mode()
        for traces in ([], None):
            with self.subTest(traces=traces):
                epoch = self._base_epoch(urgency="routine", safety_adjacent=False)
                epoch["effective_recipient_count"] = 0
                epoch["inclusion_traces"] = traces
                conn, fake_dispatch, executed = _make_posture_stub(
                    epoch=epoch,
                    audience_rows=[],
                    contact_rows=[
                        ("victim@example.edu", "sms", "+12015550109", False),
                        ("victim@example.edu", "email", "victim@example.edu", False),
                    ],
                    suppression_rows=[("victim@example.edu", "sms")],
                    mode_row=_episode_row(mode),
                )
                with mock.patch.dict(sys.modules, {"packages.spine.notify.dispatch": fake_dispatch}):
                    with self.assertRaises(se.SeriousEventRefused):
                        se.evaluate_notice_dispatch_posture(
                            conn,
                            tenant_id=T_A,
                            notice_id=NOTICE_1,
                            now=QUIET_NOW,
                            member_ref="victim@example.edu",
                        )
                self.assertFalse(
                    any("spine.member_contacts" in sql for sql, _ in executed),
                    f"empty-audience member_ref leaked contact query: {executed}",
                )
                self.assertFalse(
                    any("spine.channel_suppressions" in sql for sql, _ in executed),
                    f"empty-audience member_ref leaked suppression query: {executed}",
                )

    def test_3227_zero_member_contacts_rows_returns_all_channels_no_endpoint(self):
        mode = _active_mode()
        conn, fake_dispatch, _ = _make_posture_stub(
            epoch=self._base_epoch(urgency="urgent", safety_adjacent=True, harm_correction=False),
            audience_rows=[("m-nophone@example.edu", True)],
            contact_rows=[],
            mode_row=_episode_row(mode),
        )
        with mock.patch.dict(sys.modules, {"packages.spine.notify.dispatch": fake_dispatch}):
            plan = se.evaluate_notice_dispatch_posture(
                conn,
                tenant_id=T_A,
                notice_id=NOTICE_1,
                now=QUIET_NOW,
                channels=("sms", "email"),
            )
        self.assertFalse(plan.mode_applied)
        self.assertIsNone(plan.serious_event_mode_id)
        self.assertTrue(all(ch.refused for ch in plan.channels))
        self.assertTrue(all("no_endpoint" in (ch.reason or "") for ch in plan.channels))

        # Direct cursor helper also returns no_endpoint_channels == frozenset(channels)
        cur = mock.MagicMock()
        cur.fetchall.side_effect = [[("m-nophone@example.edu", True)], []]
        suppressed, revoked, no_ep = se._read_consent_and_reachability_on_cursor(
            cur,
            tenant_id=T_A,
            traces=[{"reason_refs": [REF_1]}],
            channels=("sms", "email"),
        )
        self.assertEqual(suppressed, frozenset())
        self.assertFalse(revoked)
        self.assertEqual(no_ep, frozenset({"sms", "email"}))

    def test_3227_unresolved_non_empty_reason_refs_fails_closed(self):
        mode = _active_mode()
        for mref in (None, "m-any@example.edu"):
            with self.subTest(member_ref=mref):
                conn, fake_dispatch, executed = _make_posture_stub(
                    epoch=self._base_epoch(urgency="urgent", safety_adjacent=True),
                    audience_rows=[],  # 0 rows resolved for non-empty reason_refs!
                    contact_rows=[("m-any@example.edu", "sms", "+12015550102", False)],
                    mode_row=_episode_row(mode),
                )
                with mock.patch.dict(sys.modules, {"packages.spine.notify.dispatch": fake_dispatch}):
                    with self.assertRaises(se.SeriousEventRefused):
                        se.evaluate_notice_dispatch_posture(
                            conn,
                            tenant_id=T_A,
                            notice_id=NOTICE_1,
                            now=QUIET_NOW,
                            member_ref=mref,
                        )
                self.assertFalse(
                    any("spine.member_contacts" in sql for sql, _ in executed)
                )


class Issue3228OrderPendingOutboxItemsTest(unittest.TestCase):
    """[P1] #3228: approval join scoping, duplicate outbox_id propagation to
    deferred_ordinary, and caller-supplied notice_zones None / child-zone walk."""

    def _make_outbox_conn(
        self,
        *,
        pending_rows: list[tuple],
        mode_rows: list[tuple],
        seed_resolved: list[tuple] | None = None,
        explicit_resolved: list[tuple] | None = None,
        session_tenant: str | None = T_A,
    ):
        executed: list[tuple[str, object]] = []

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
                elif s.startswith("SELECT o.outbox_id, o.created_at, n.notice_id"):
                    self._many = list(pending_rows)
                elif "FROM spine.serious_event_modes" in s:
                    self._many = list(mode_rows)
                elif "explicit_inputs" in s and "JOIN graph.edges e" in s:
                    self._many = list(explicit_resolved or [])
                elif "JOIN graph.edges e" in s:
                    self._many = list(seed_resolved or [])
                else:
                    raise AssertionError(f"unexpected SQL in outbox stub: {s}")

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

        return _Conn(), executed

    def test_3228_approval_join_scopes_card_id_and_excludes_ride_back(self):
        mode = _active_mode()
        conn, executed = self._make_outbox_conn(
            pending_rows=[],
            mode_rows=[_episode_row(mode)],
        )
        se.order_pending_outbox_items(conn, tenant_id=T_A, now=QUIET_NOW)
        outbox_sql = next(
            sql for sql, _ in executed if sql.startswith("SELECT o.outbox_id, o.created_at")
        )
        self.assertIn("a.card_id = n.card_id", outbox_sql)
        self.assertIn("COALESCE(a.artifact, '{}'::jsonb) ? 'ride_back'", outbox_sql)
        self.assertIn("NOT (COALESCE(a.artifact, '{}'::jsonb) ? 'ride_back')", outbox_sql)

    def test_3228_duplicate_outbox_rows_propagated_to_deferred_ordinary_without_double_quota(self):
        mode = _active_mode()
        o_u1 = "00000000-0000-4000-8000-00000000a001"
        o_u2 = "00000000-0000-4000-8000-00000000a002"
        o_ord1_a = "00000000-0000-4000-8000-00000000a003"
        o_ord1_b = "00000000-0000-4000-8000-00000000a004"
        o_ord2_a = "00000000-0000-4000-8000-00000000a005"
        o_ord2_b = "00000000-0000-4000-8000-00000000a006"
        pending_rows = [
            # Urgent notice NOTICE_1 with duplicate case-variant row o_u2
            (o_u1, QUIET_NOW - timedelta(minutes=6), NOTICE_1, "urgent", True, False, False, "dean-rivera", {}, False, False),
            (o_u2, QUIET_NOW - timedelta(minutes=5), NOTICE_1.upper(), "urgent", True, False, False, "dean-rivera", {}, False, False),
            # Ordinary notice NOTICE_2 (quota 1/1 -> scheduled) with duplicate row o_ord1_b
            (o_ord1_a, QUIET_NOW - timedelta(minutes=4), NOTICE_2, "routine", False, False, False, "dean-rivera", {}, False, False),
            (o_ord1_b, QUIET_NOW - timedelta(minutes=3), NOTICE_2.upper(), "routine", False, False, False, "dean-rivera", {}, False, False),
            # Ordinary notice NOTICE_3 (quota full -> deferred) with duplicate row o_ord2_b
            (o_ord2_a, QUIET_NOW - timedelta(minutes=2), NOTICE_3, "routine", False, False, False, "dean-rivera", {}, False, False),
            (o_ord2_b, QUIET_NOW - timedelta(minutes=1), NOTICE_3.upper(), "routine", False, False, False, "dean-rivera", {}, False, False),
        ]
        conn, _ = self._make_outbox_conn(
            pending_rows=pending_rows,
            mode_rows=[_episode_row(mode)],
        )
        batch = se.order_pending_outbox_items(
            conn, tenant_id=T_A, now=QUIET_NOW, ordinary_max_per_beat=1
        )
        self.assertTrue(batch.mode_applied)
        # Urgent + 1 ordinary scheduled (o_ord1_b did NOT steal NOTICE_2's quota!)
        self.assertEqual([it.outbox_id for it in batch.scheduled], [o_u1, o_ord1_a])
        # Every suppressed duplicate (for BOTH scheduled and deferred notices) +
        # deferred ordinary representative MUST be in deferred_ordinary so
        # worker.py:1040-1043 never dispatches them on the same beat!
        deferred_oids = {it.outbox_id for it in batch.deferred_ordinary}
        self.assertEqual(deferred_oids, {o_u2, o_ord1_b, o_ord2_a, o_ord2_b})

    def test_3228_notice_zones_none_falls_through_and_child_zone_walks_graph_edges(self):
        parent_mode = _active_mode(scope_zone="zone-north")
        o_1 = "00000000-0000-4000-8000-00000000b001"
        o_2 = "00000000-0000-4000-8000-00000000b002"
        pending_rows = [
            # NOTICE_1: caller supplies {NOTICE_1: None} -> MUST resolve from seeds to zone-north
            (o_1, QUIET_NOW - timedelta(minutes=2), NOTICE_1, "urgent", True, False, False, "dean-rivera", {}, False, False),
            # NOTICE_2: caller supplies {NOTICE_2: "bldg-aspen"} -> MUST walk graph.edges to zone-north
            (o_2, QUIET_NOW - timedelta(minutes=1), NOTICE_2, "routine", False, False, False, "dean-rivera", {}, False, False),
        ]
        conn, executed = self._make_outbox_conn(
            pending_rows=pending_rows,
            mode_rows=[_episode_row(parent_mode)],
            seed_resolved=[(NOTICE_1, "zone-north")],
            explicit_resolved=[(NOTICE_2, "zone-north")],
        )
        batch = se.order_pending_outbox_items(
            conn,
            tenant_id=T_A,
            now=QUIET_NOW,
            ordinary_max_per_beat=0,  # in-scope ordinary NOTICE_2 MUST be deferred!
            notice_zones={NOTICE_1: None, NOTICE_2: "bldg-aspen"},
        )
        self.assertTrue(batch.mode_applied)
        self.assertEqual(batch.serious_event_mode_id, parent_mode.mode_id)
        self.assertEqual([it.outbox_id for it in batch.scheduled], [o_1])
        self.assertEqual([it.outbox_id for it in batch.deferred_ordinary], [o_2])
        self.assertEqual(batch.scheduled[0].notice_zone, "zone-north")
        self.assertEqual(batch.deferred_ordinary[0].notice_zone, "zone-north")
        # Both seed walk (for None) and explicit zone walk (for bldg-aspen) executed
        graph_queries = [sql for sql, _ in executed if "JOIN graph.edges e" in sql]
        self.assertEqual(len(graph_queries), 2, f"expected seed + explicit graph walk: {graph_queries}")


class Issue3229ExactTypesAndQuietHoursToctouTest(unittest.TestCase):
    """[P1] #3229: exact str/int/bool/dict types across validators and zero-TOCTOU quiet_hours."""

    def test_3229_exact_types_rejected_with_serious_event_error(self):
        mode = _active_mode()
        with self.assertRaises(se.SeriousEventError):
            se.validate_scope_zone(_StrSub("bldg-aspen"))
        with self.assertRaises(se.SeriousEventError):
            se.validate_serious_event_reason(_StrSub("Valid reason"))
        with self.assertRaises(se.SeriousEventError):
            se.validate_ttl_minutes(_IntSub(30))
        with self.assertRaises(se.SeriousEventError):
            se._require_int_in_range(_IntSub(5), name="x", minimum=0)
        with self.assertRaises(se.SeriousEventError):
            se._validate_actor_ref(_StrSub("dean-rivera"))
        with self.assertRaises(se.SeriousEventError):
            se._validate_uuid(_StrSub(T_A), name="tenant_id")
        with self.assertRaises(se.SeriousEventError):
            se._validate_member_ref(_StrSub("m-1@example.edu"))
        with self.assertRaises(se.SeriousEventError):
            se._validate_tenant_timezone(_StrSub(CAMPUS_TZ))
        with self.assertRaises(se.SeriousEventError):
            se._validate_channels((_StrSub("sms"),))
        with self.assertRaises(se.SeriousEventError):
            se._validate_channel_set((_StrSub("sms"),), name="opted_out_channels")
        with self.assertRaises(se.SeriousEventError):
            se._normalize_notice_zones(_DictSub({NOTICE_1: "bldg-aspen"}))
        with self.assertRaises(se.SeriousEventError):
            se.classify_notice_lane(urgency=_StrSub("routine"), safety_adjacent=False)
        with self.assertRaises(se.SeriousEventError):
            se.validate_renewal_chain(
                prior_episode_count=_IntSub(1),
                root_activated_at=QUIET_NOW - timedelta(minutes=10),
                existing_activated_at=QUIET_NOW - timedelta(minutes=10),
                now=QUIET_NOW,
                ttl_minutes=30,
            )
        with self.assertRaises(se.SeriousEventError):
            se.schedule_pending_notices(
                [],
                mode=mode,
                tenant_id=T_A,
                now=QUIET_NOW,
                ordinary_max_per_beat=_IntSub(1),
            )
        with self.assertRaises(se.SeriousEventError):
            se.plan_channels_under_mode(
                urgency="urgent",
                safety_adjacent=True,
                channels=("sms",),
                tenant_timezone=_StrSub(CAMPUS_TZ),
                quiet_hours=QUIET_HOURS,
                cascade_window_minutes=15,
                now=QUIET_NOW,
                mode=mode,
                tenant_id=T_A,
            )
        with self.assertRaises(se.SeriousEventError):
            se.plan_channels_under_mode(
                urgency="routine",
                safety_adjacent=False,
                channels=("sms",),
                tenant_timezone=CAMPUS_TZ,
                quiet_hours=QUIET_HOURS,
                cascade_window_minutes=15,
                now=QUIET_NOW,
                mode=mode,
                tenant_id=T_A,
                recipient_count=_IntSub(5),
            )

        # list_serious_event_episodes rejects IntSub limit with SeriousEventError
        cur = mock.MagicMock()
        cur.__enter__.return_value = cur
        cur.fetchone.return_value = (T_A,)
        conn = SimpleNamespace(
            autocommit=True,
            closed=False,
            info=SimpleNamespace(transaction_status=_tx_idle()),
            cursor=lambda: cur,
        )
        with self.assertRaises(se.SeriousEventError):
            se.list_serious_event_episodes(conn, tenant_id=T_A, limit=_IntSub(10))

    def test_3229_quiet_hours_exact_dict_and_str_and_zero_toctou(self):
        with self.assertRaises(se.SeriousEventError):
            se._validate_quiet_hours(_DictSub({"start": "21:00", "end": "08:00"}))
        with self.assertRaises(se.SeriousEventError):
            se._validate_quiet_hours(_ToctouQuietHours())
        with self.assertRaises(se.SeriousEventError):
            se._validate_quiet_hours({"start": _StrSub("21:00"), "end": "08:00"})
        with self.assertRaises(se.SeriousEventError):
            se._validate_quiet_hours({"start": "21:00", "end": _StrSub("08:00")})
        out = se._validate_quiet_hours({"start": "21:00", "end": "08:00"})
        self.assertIs(type(out), dict)
        self.assertEqual(out, {"start": "21:00", "end": "08:00"})


class Issue3230AuthOrderAndReadTxHygieneTest(unittest.TestCase):
    """[P1] #3230: session-tenant + Ruling-140 auth BEFORE secondary validation across
    all 10 DB entry points, plus read-only tx wrap on autocommit=False IDLE."""

    def _make_conn(
        self,
        *,
        session_tenant: str | None = T_A,
        autocommit: bool = True,
        initial_status=None,
        is_shield: bool = False,
    ):
        status = _tx_idle() if initial_status is None else initial_status
        tx_events: list[str] = []
        sql_log: list[str] = []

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
                sql_log.append(s)
                if conn.info.transaction_status == _tx_idle() and not conn.autocommit:
                    conn.info.transaction_status = _tx_intrans()
                self._one = None
                self._many = []
                if s == "SELECT spine.current_tenant()":
                    self._one = (session_tenant,)
                elif s == "SET TRANSACTION READ ONLY":
                    return
                elif s == "SHOW transaction_isolation":
                    self._one = ("read committed",)
                elif "FROM spine.operators o" in s and "o.active" in s:
                    self._one = (True,)
                elif s.startswith("LOCK TABLE spine.operator_roles"):
                    return
                elif "shield_officer" in s and "shield_backup" in s and "FROM spine.operator_roles r JOIN spine.operators" not in s:
                    self._one = (is_shield,)
                elif "FROM spine.serious_event_modes" in s:
                    self._one = None
                    self._many = []
                else:
                    raise AssertionError(f"unexpected SQL: {s}")

            def fetchone(self):
                return self._one

            def fetchall(self):
                return list(self._many)

        class _Conn:
            def __init__(self):
                self.autocommit = autocommit
                self.closed = False
                self.info = SimpleNamespace(transaction_status=status)

            def transaction(self):
                outer = self

                class _Tx:
                    def __enter__(self_tx):
                        tx_events.append("tx_enter")
                        outer.info.transaction_status = _tx_intrans()
                        return self_tx

                    def __exit__(self_tx, exc_type, exc, tb):
                        tx_events.append("tx_rollback" if exc_type else "tx_commit")
                        outer.info.transaction_status = _tx_idle()
                        return False

                return _Tx()

            def cursor(self):
                return _Cur()

        conn = _Conn()
        return conn, tx_events, sql_log

    def test_3230_bad_session_tenant_refused_before_secondary_args_on_all_10_entries(self):
        # Mismatched session tenant (T_B when work is for T_A) + INVALID secondary args:
        # MUST raise session-tenant ValueError (NOT SeriousEventError)!
        cases = [
            (
                "require_serious_event_authority",
                lambda c: se.require_serious_event_authority(
                    c, tenant_id=T_A, actor_ref="dean-rivera", scope_zone="campus"
                ),
            ),
            (
                "activate_serious_event_mode",
                lambda c: se.activate_serious_event_mode(
                    c, tenant_id=T_A, actor_ref="dean-rivera", reason="", now="bad", ttl_minutes=-1, scope_zone="campus"
                ),
            ),
            (
                "renew_serious_event_mode",
                lambda c: se.renew_serious_event_mode(
                    c, tenant_id=T_A, mode_id="not-a-uuid", actor_ref="dean-rivera", reason="", now="bad", ttl_minutes=-1
                ),
            ),
            (
                "stand_down_serious_event_mode",
                lambda c: se.stand_down_serious_event_mode(
                    c, tenant_id=T_A, mode_id="not-a-uuid", actor_ref="dean-rivera", reason="", now="bad"
                ),
            ),
            (
                "expire_serious_event_modes",
                lambda c: se.expire_serious_event_modes(c, tenant_id=T_A, now="bad"),
            ),
            (
                "active_serious_event_modes",
                lambda c: se.active_serious_event_modes(c, tenant_id=T_A, now="bad"),
            ),
            (
                "active_serious_event_mode",
                lambda c: se.active_serious_event_mode(
                    c, tenant_id=T_A, now="bad", scope_zone="campus"
                ),
            ),
            (
                "list_serious_event_episodes",
                lambda c: se.list_serious_event_episodes(c, tenant_id=T_A, limit=-5),
            ),
            (
                "evaluate_notice_dispatch_posture",
                lambda c: se.evaluate_notice_dispatch_posture(
                    c, tenant_id=T_A, notice_id="not-a-uuid", now="bad", member_ref=" bad "
                ),
            ),
            (
                "order_pending_outbox_items",
                lambda c: se.order_pending_outbox_items(
                    c, tenant_id=T_A, now="bad", ordinary_max_per_beat=-1, notice_zones="bad"
                ),
            ),
        ]
        for name, fn in cases:
            with self.subTest(entry=name):
                conn, _, _ = self._make_conn(session_tenant=T_B)
                with self.assertRaises(ValueError) as ctx:
                    fn(conn)
                self.assertNotIsInstance(ctx.exception, se.SeriousEventError)
                self.assertIn("session's tenant", str(ctx.exception))

    def test_3230_shield_seat_refused_before_secondary_args_on_authority_entries(self):
        cases = [
            (
                "require_serious_event_authority",
                lambda c: se.require_serious_event_authority(
                    c, tenant_id=T_A, actor_ref="shield-officer", scope_zone="campus"
                ),
            ),
            (
                "activate_serious_event_mode",
                lambda c: se.activate_serious_event_mode(
                    c, tenant_id=T_A, actor_ref="shield-officer", reason="", now="bad", ttl_minutes=-1, scope_zone="campus"
                ),
            ),
            (
                "renew_serious_event_mode",
                lambda c: se.renew_serious_event_mode(
                    c, tenant_id=T_A, mode_id="not-a-uuid", actor_ref="shield-officer", reason="", now="bad", ttl_minutes=-1
                ),
            ),
            (
                "stand_down_serious_event_mode",
                lambda c: se.stand_down_serious_event_mode(
                    c, tenant_id=T_A, mode_id="not-a-uuid", actor_ref="shield-officer", reason="", now="bad"
                ),
            ),
        ]
        for name, fn in cases:
            with self.subTest(entry=name):
                conn, _, _ = self._make_conn(session_tenant=T_A, is_shield=True)
                with self.assertRaises(se.SeriousEventUnauthorized):
                    fn(conn)

    def test_3230_read_helpers_wrap_autocommit_false_idle_without_leaking_intrans(self):
        read_cases = [
            ("active_serious_event_modes", lambda c: se.active_serious_event_modes(c, tenant_id=T_A, now=QUIET_NOW)),
            ("active_serious_event_mode", lambda c: se.active_serious_event_mode(c, tenant_id=T_A, now=QUIET_NOW)),
            ("list_serious_event_episodes", lambda c: se.list_serious_event_episodes(c, tenant_id=T_A, limit=10)),
        ]
        for name, fn in read_cases:
            with self.subTest(entry=name, mode="autocommit_false_idle"):
                conn, tx_events, sql_log = self._make_conn(
                    autocommit=False, initial_status=_tx_idle()
                )
                fn(conn)
                self.assertEqual(tx_events, ["tx_enter", "tx_commit"])
                self.assertEqual(conn.info.transaction_status, _tx_idle())
                self.assertIn("SET TRANSACTION READ ONLY", sql_log)

            with self.subTest(entry=name, mode="autocommit_false_intrans"):
                conn, tx_events, _ = self._make_conn(
                    autocommit=False, initial_status=_tx_intrans()
                )
                fn(conn)
                self.assertEqual(tx_events, [])
                self.assertEqual(conn.info.transaction_status, _tx_intrans())

            with self.subTest(entry=name, mode="autocommit_true_idle"):
                conn, tx_events, _ = self._make_conn(
                    autocommit=True, initial_status=_tx_idle()
                )
                fn(conn)
                self.assertEqual(tx_events, [])
                self.assertEqual(conn.info.transaction_status, _tx_idle())


class Issue3231ComposeAndLivingAudienceHardeningTest(unittest.TestCase):
    """[P1] #3231: compose_notice isolation/IDLE/reports FOR SHARE/exact types,
    plus assert_session_tenant-first & canonical tenant_id across compose & living_audience."""

    def _make_compose_conn(
        self,
        *,
        session_tenant: str | None = T_A,
        isolation: str = "read committed",
        initial_status=None,
        reports_on_recheck: list[tuple] | None = None,
    ):
        status = _tx_idle() if initial_status is None else initial_status
        sql_log: list[tuple[str, object]] = []
        recheck_rows = list(reports_on_recheck or [])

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
                elif s == "SHOW transaction_isolation":
                    self._one = (isolation,)
                elif "FROM spine.impact_snapshots" in s:
                    self._one = (1,)
                elif s.startswith("SELECT overlay FROM spine.cards"):
                    self._one = ("none",)
                elif "FROM spine.reports" in s and "FOR SHARE" in s:
                    self._many = list(recheck_rows)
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
                    raise AssertionError(f"unexpected SQL in compose stub: {s}")

            def fetchone(self):
                return self._one

            def fetchall(self):
                return list(self._many)

        class _Conn:
            autocommit = True
            closed = False
            info = SimpleNamespace(transaction_status=status)

            def transaction(self):
                class _Tx:
                    def __enter__(self_tx):
                        return self_tx

                    def __exit__(self_tx, *a):
                        return False

                return _Tx()

            def cursor(self):
                return _Cur()

        return _Conn(), sql_log

    def test_3231_compose_notice_refuses_non_read_committed_and_intrans_ordinary(self):
        # 1) REPEATABLE READ refused on BOTH ordinary and harm_correction
        for hc, urg in ((False, "routine"), (True, "urgent")):
            with self.subTest(case="repeatable_read", harm_correction=hc):
                conn, _ = self._make_compose_conn(isolation="repeatable read")
                with self.assertRaisesRegex(ValueError, "READ COMMITTED"):
                    compose_mod.compose_notice(
                        conn,
                        tenant_id=T_A,
                        card_id=CARD_1,
                        audience_idx=0,
                        owner_ref="ops-lead",
                        entities=["bldg-aspen"],
                        urgency=urg,
                        harm_correction=hc,
                    )

        # 2) INTRANS refused for ordinary compose_notice (no savepoint advisory lock leak!)
        conn_in, sql_log = self._make_compose_conn(initial_status=_tx_intrans())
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
        self.assertEqual(sql_log, [], "INTRANS ordinary compose_notice must refuse before savepoint")

        # 3) INTRANS still allowed for harm_correction=True (confession.py outer tx)
        conn_hc, _ = self._make_compose_conn(initial_status=_tx_intrans())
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

    def test_3231_compose_notice_locks_and_rechecks_reports_for_share_after_select_and_fill(self):
        # Concurrent tripwire_lexicon report appears during select_and_fill ->
        # post-select_and_fill `spine.reports FOR SHARE` re-check catches it and
        # upgrades to urgency='critical', safety_adjacent=True!
        conn, sql_log = self._make_compose_conn(
            reports_on_recheck=[("tripwire_lexicon",)]
        )
        seen_urgencies: list[str | None] = []

        def _fake_select(c, *, tenant_id, entities, urgency, harm_correction):
            seen_urgencies.append(urgency)
            return Selection("rel/v1", f"ordinary.{urgency}", {"place": "Aspen Hall"})

        with mock.patch.object(compose_mod, "select_and_fill", side_effect=_fake_select):
            compose_mod.compose_notice(
                conn,
                tenant_id=T_A,
                card_id=CARD_1,
                audience_idx=0,
                owner_ref="ops-lead",
                entities=["bldg-aspen"],
                urgency="routine",
                safety_adjacent=False,
            )
        self.assertEqual(seen_urgencies, ["routine", "critical"])
        insert_params = next(
            p for s, p in sql_log if s.startswith("INSERT INTO spine.notices")
        )
        self.assertEqual(insert_params[4], "critical")
        self.assertIs(insert_params[5], True)
        self.assertTrue(
            any("FROM spine.reports" in s and "FOR SHARE" in s for s, _ in sql_log),
            f"expected spine.reports FOR SHARE re-check: {sql_log}",
        )

    def test_3231_compose_notice_enforces_exact_urgency_str_and_audience_idx_int(self):
        for bad_urg in (_StrSub("routine"), _StrSub("urgent"), 123, True):
            with self.subTest(bad_urgency=repr(bad_urg)):
                conn, _ = self._make_compose_conn()
                with self.assertRaises(ValueError):
                    compose_mod.compose_notice(
                        conn,
                        tenant_id=T_A,
                        card_id=CARD_1,
                        audience_idx=0,
                        owner_ref="ops-lead",
                        entities=["bldg-aspen"],
                        urgency=bad_urg,  # type: ignore[arg-type]
                    )

        for bad_idx in (True, False, _IntSub(0), -1, "0"):
            with self.subTest(bad_audience_idx=repr(bad_idx)):
                conn, _ = self._make_compose_conn()
                with self.assertRaises(ValueError):
                    compose_mod.compose_notice(
                        conn,
                        tenant_id=T_A,
                        card_id=CARD_1,
                        audience_idx=bad_idx,  # type: ignore[arg-type]
                        owner_ref="ops-lead",
                        entities=["bldg-aspen"],
                        urgency="routine",
                    )

    def test_3231_session_tenant_before_validation_and_urn_uuid_rejected_before_sql(self):
        # 1) Mismatched session tenant (T_B when work is T_A) with bad secondary args
        # MUST raise session-tenant ValueError BEFORE secondary validation!
        for name, call in (
            (
                "rendering_artifact",
                lambda c: compose_mod.rendering_artifact(
                    c, tenant_id=T_A, snapshot_id="bad", notice_id="bad"
                ),
            ),
            (
                "compose_notice",
                lambda c: compose_mod.compose_notice(
                    c,
                    tenant_id=T_A,
                    card_id="bad",
                    audience_idx=True,
                    owner_ref="",
                    entities=[],
                    urgency="invalid",
                ),
            ),
            (
                "record_approval",
                lambda c: compose_mod.record_approval(
                    c, tenant_id=T_A, notice_id="bad", approver_ref="", reason=""
                ),
            ),
        ):
            with self.subTest(mismatch_entry=name):
                conn, sql_log = self._make_compose_conn(session_tenant=T_B)
                with self.assertRaisesRegex(ValueError, "session's tenant"):
                    call(conn)
                self.assertEqual([s for s, _ in sql_log], ["SELECT spine.current_tenant()"])

        # 2) "urn:uuid:<session-tenant>" passes assert_session_tenant's _canonical()
        # and MUST be rejected cleanly with ValueError BEFORE any SQL receives it!
        urn_tid = f"urn:uuid:{T_A}"
        for name, call in (
            (
                "rendering_artifact",
                lambda c: compose_mod.rendering_artifact(
                    c, tenant_id=urn_tid, snapshot_id=SNAP_1, notice_id=NOTICE_1
                ),
            ),
            (
                "compose_notice",
                lambda c: compose_mod.compose_notice(
                    c,
                    tenant_id=urn_tid,
                    card_id=CARD_1,
                    audience_idx=0,
                    owner_ref="ops-lead",
                    entities=["bldg-aspen"],
                    urgency="routine",
                ),
            ),
            (
                "record_approval",
                lambda c: compose_mod.record_approval(
                    c,
                    tenant_id=urn_tid,
                    notice_id=NOTICE_1,
                    approver_ref="dean-rivera",
                    reason="Verified",
                ),
            ),
            (
                "observe_standing_notices",
                lambda c: la_mod.observe_standing_notices(
                    c, tenant_id=urn_tid, now=QUIET_NOW
                ),
            ),
            (
                "_observe",
                lambda c: la_mod._observe(
                    c, tenant_id=urn_tid, notice_id=NOTICE_1, now=QUIET_NOW
                ),
            ),
        ):
            with self.subTest(urn_entry=name):
                conn, sql_log = self._make_compose_conn(session_tenant=T_A)
                with self.assertRaisesRegex(ValueError, "tenant_id"):
                    call(conn)
                # Only SELECT spine.current_tenant() may run — ZERO SQL with urn:uuid:!
                self.assertEqual(
                    [s for s, _ in sql_log],
                    ["SELECT spine.current_tenant()"],
                    f"{name} passed raw urn:uuid: to SQL: {sql_log}",
                )


if __name__ == "__main__":
    unittest.main()
