"""Wave L-1a regression tests: serious-event mode, aggregate cap, & damper hardening.

Zero-DB unit tests covering all 8 issues in Wave L-1a:
  - #2683 [P0]: Ruling-140 concurrency & isolation hardening in serious_event.py
                (roles.require_active_non_shield_operator READ COMMITTED +
                operators FOR SHARE + operator_roles SHARE + 0154 CheckViolation
                translation + IDLE/autocommit guards before REPEATABLE READ).
  - #2685 [P0]: Non-IANA PG-0075 timezone abbreviations ('EDT', 'PST', 'PDT',
                'CST', 'CDT', 'MDT', '-05') never crash urgent/critical/
                safety_adjacent/harm_correction notices in plan_channels_under_mode.
  - #2687 [P1]: E10.6 declaration_revoked unconditional withholding (never
                overridden by emergency STOP override) for both single-member
                and 100%-revoked full-audience evaluations.
  - #2688 [P2]: mode=None cap parity (honors two_human_approval=True and raised
                blast_radius_cap without clamping to 150); validate_serious_event_reason
                refuses lone UTF-16 surrogates and invisible blank fillers
                (U+16FE4, U+1BC9D, U+1D159); unified equal-depth multi-seed
                tie-breaking between _active_mode_for_notice_on_cursor and
                _resolve_notice_zones_on_cursor.
  - #2700 [P2]: OverflowError in require_aware_utc -> SeriousEventError;
                deterministic sorting of expired episodes before staging
                degrade.exited events in expire_serious_event_modes.
  - #2710 [P2]: validate_scope_zone rejects reserved system scopes ('campus',
                'intake.damper', case-insensitive); intake/damper.py
                read_throttle_log excludes payload->>'mode' = 'serious_event'.
  - #2804 [P1]: Strict JSONB aggregate_cap_hold predicate across all 6 SQL sites
                (aggregate_cap.py + serious_event.py), dead_letter exclusion +
                deterministic ORDER BY in aggregate_cap.py, and verified
                harm_correction exemption in serious_event.order_pending_outbox_items.
  - #2807 [P2]: schedule_pending_notices validates unique non-empty exact str
                notice_id and non-negative exact int recipient_count;
                aggregate_cap.py catches OverflowError -> ValueError in
                _require_aware_utc and evaluate_windowed_aggregate_cap.

Fictional data only (example.edu, 555-01xx). Runs cleanly on both Python 3.12
(.venv) and stdlib-only Python 3.14.
"""
from __future__ import annotations

import math
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.notify import aggregate_cap as agg  # noqa: E402
from packages.spine.notify import serious_event as se  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[3]
T_A = "00000000-0000-4000-8000-0000000000a1"
QUIET_NOW = datetime(2026, 8, 7, 6, 30, tzinfo=timezone.utc)
QUIET_HOURS = {"start": "21:00", "end": "08:00"}
CAMPUS_TZ = "America/New_York"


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
    mode_id: str = "00000000-0000-4000-8000-000000000101",
    scope_zone: str | None = None,
    activated_at: datetime | None = None,
    ttl_minutes: int = 60,
) -> se.SeriousEventEpisode:
    act = activated_at or (QUIET_NOW - timedelta(minutes=10))
    return se.SeriousEventEpisode(
        tenant_id=tenant_id,
        mode_id=mode_id,
        activated_by="dean-rivera",
        reason="Active gas leak in Aspen Hall",
        scope_zone=scope_zone,
        activated_at=act,
        ttl_minutes=ttl_minutes,
        expires_at=act + timedelta(minutes=ttl_minutes),
    )


class _StrictAuthorityCursor:
    """Minimal cursor double tracking SHOW transaction_isolation, operators
    FOR SHARE, LOCK TABLE spine.operator_roles IN SHARE MODE, and role queries."""

    def __init__(
        self,
        *,
        isolation: str = "read committed",
        operator_active: bool | None = True,
        is_shield: bool = False,
        holds_approver: bool = True,
        raise_on_write: Exception | None = None,
        episode_row=None,
    ):
        self.isolation = isolation
        self.operator_active = operator_active
        self.is_shield = is_shield
        self.holds_approver = holds_approver
        self.raise_on_write = raise_on_write
        self.episode_row = episode_row
        self.sql_log: list[str] = []
        self._one = None
        self._many: list[tuple] = []
        self.rowcount = 1

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql, params=None):
        s = " ".join(str(sql).split())
        self.sql_log.append(s)
        if s == "SHOW transaction_isolation":
            self._one = (self.isolation,)
        elif "FROM spine.operators o" in s and "o.active" in s:
            self._one = (
                None if self.operator_active is None else (self.operator_active,)
            )
        elif s.startswith("LOCK TABLE spine.operator_roles"):
            self._one = None
        elif "FROM spine.operator_roles r JOIN spine.operators o" in s and "SELECT EXISTS" in s:
            self._one = (self.holds_approver,)
        elif "shield_officer" in s and "shield_backup" in s and "SELECT EXISTS" in s:
            self._one = (self.is_shield,)
        elif "FROM spine.operator_roles r" in s and "SELECT EXISTS" in s:
            self._one = (self.holds_approver,)
        elif "FROM spine.serious_event_modes" in s and "FOR UPDATE" in s:
            self._one = self.episode_row
        elif s.startswith("INSERT INTO spine.serious_event_modes") or s.startswith(
            "UPDATE spine.serious_event_modes"
        ):
            if self.raise_on_write is not None:
                raise self.raise_on_write
            self._one = self.episode_row
        elif s.startswith("WITH RECURSIVE chain AS"):
            self._one = (1, QUIET_NOW - timedelta(minutes=15))
        elif s.startswith("INSERT INTO spine.event_staging"):
            self._one = None
        else:
            raise AssertionError(f"unexpected SQL in authority double: {s}")

    def fetchone(self):
        return self._one

    def fetchall(self):
        return list(self._many)


class _StrictAuthorityConn:
    def __init__(self, cur: _StrictAuthorityCursor):
        self._cur = cur
        self.autocommit = True
        self.closed = False
        self.info = SimpleNamespace(transaction_status=_tx_idle())
        self._tx_depth = 0

    def transaction(self):
        conn = self

        class _Tx:
            def __enter__(self_tx):
                conn._tx_depth += 1
                conn.info.transaction_status = _tx_intrans()
                return self_tx

            def __exit__(self_tx, exc_type, exc, tb):
                conn._tx_depth -= 1
                if conn._tx_depth == 0:
                    conn.info.transaction_status = _tx_idle()
                return False

        return _Tx()

    def cursor(self):
        return self._cur


class WaveL1aIssue2683Ruling140AndGuardsTest(unittest.TestCase):
    """#2683 [P0]: Ruling-140 concurrency/isolation locks + IDLE/autocommit guards."""

    def test_2683_activate_renew_stand_down_refuse_repeatable_read_and_acquire_locks(self):
        mode_id = "00000000-0000-4000-8000-000000000501"
        live_row = (
            T_A,
            mode_id,
            "dean-rivera",
            "Active gas leak",
            None,
            QUIET_NOW - timedelta(minutes=15),
            60,
            QUIET_NOW + timedelta(minutes=45),
            None,
            None,
            None,
            None,
            None,
        )

        # 1) REPEATABLE READ connection MUST be refused with ValueError naming READ COMMITTED
        for op_name, fn in (
            (
                "activate",
                lambda conn: se.activate_serious_event_mode(
                    conn,
                    tenant_id=T_A,
                    actor_ref="dean-rivera",
                    reason="Gas leak in Aspen Hall",
                    now=QUIET_NOW,
                    ttl_minutes=30,
                ),
            ),
            (
                "renew",
                lambda conn: se.renew_serious_event_mode(
                    conn,
                    tenant_id=T_A,
                    mode_id=mode_id,
                    actor_ref="dean-rivera",
                    reason="Continued evacuation",
                    now=QUIET_NOW,
                    ttl_minutes=30,
                ),
            ),
            (
                "stand_down",
                lambda conn: se.stand_down_serious_event_mode(
                    conn,
                    tenant_id=T_A,
                    mode_id=mode_id,
                    actor_ref="dean-rivera",
                    reason="All clear from fire chief",
                    now=QUIET_NOW,
                ),
            ),
        ):
            with self.subTest(repeatable_read_op=op_name):
                cur = _StrictAuthorityCursor(
                    isolation="repeatable read", episode_row=live_row
                )
                conn = _StrictAuthorityConn(cur)
                with mock.patch("packages.spine.notify.serious_event.assert_session_tenant"), \
                     mock.patch("packages.spine.roles.assert_session_tenant"):
                    with self.assertRaisesRegex(ValueError, "READ COMMITTED"):
                        fn(conn)
                self.assertIn("SHOW transaction_isolation", cur.sql_log)

        # 2) READ COMMITTED activation MUST acquire operators FOR SHARE + operator_roles SHARE
        cur_ok = _StrictAuthorityCursor(isolation="read committed", episode_row=None)
        # Return inserted episode on INSERT
        orig_exec = cur_ok.execute

        def _exec_activate(sql, params=None):
            orig_exec(sql, params)
            if "INSERT INTO spine.serious_event_modes" in str(sql):
                cur_ok._one = (
                    T_A,
                    mode_id,
                    "dean-rivera",
                    "Gas leak in Aspen Hall",
                    None,
                    QUIET_NOW,
                    30,
                    QUIET_NOW + timedelta(minutes=30),
                    None,
                    None,
                    None,
                    None,
                    None,
                )

        cur_ok.execute = _exec_activate
        conn_ok = _StrictAuthorityConn(cur_ok)
        with mock.patch("packages.spine.notify.serious_event.assert_session_tenant"), \
             mock.patch("packages.spine.roles.assert_session_tenant"):
            ep = se.activate_serious_event_mode(
                conn_ok,
                tenant_id=T_A,
                actor_ref="dean-rivera",
                reason="Gas leak in Aspen Hall",
                now=QUIET_NOW,
                ttl_minutes=30,
            )
        self.assertEqual(ep.mode_id, mode_id)
        self.assertIn("SHOW transaction_isolation", cur_ok.sql_log)
        self.assertTrue(
            any("FROM spine.operators o" in s and "FOR SHARE" in s for s in cur_ok.sql_log),
            f"missing operators FOR SHARE lock: {cur_ok.sql_log}",
        )
        self.assertTrue(
            any("LOCK TABLE spine.operator_roles IN SHARE MODE" in s for s in cur_ok.sql_log),
            f"missing operator_roles SHARE lock: {cur_ok.sql_log}",
        )

        # 3) Shield seat, inactive seat, and unknown handle MUST still raise SeriousEventUnauthorized
        for case, kwargs in (
            ("shield", {"is_shield": True}),
            ("inactive", {"operator_active": False}),
            ("unknown", {"operator_active": None}),
        ):
            with self.subTest(authority_refusal=case):
                cur_bad = _StrictAuthorityCursor(**kwargs)
                conn_bad = _StrictAuthorityConn(cur_bad)
                with mock.patch("packages.spine.notify.serious_event.assert_session_tenant"), \
                     mock.patch("packages.spine.roles.assert_session_tenant"):
                    with self.assertRaises(se.SeriousEventUnauthorized):
                        se.activate_serious_event_mode(
                            conn_bad,
                            tenant_id=T_A,
                            actor_ref="shield-officer",
                            reason="Must be refused",
                            now=QUIET_NOW,
                            ttl_minutes=30,
                        )

    def test_2683_0154_check_violation_translated_cleanly(self):
        """0154 CheckViolation translates to SeriousEventUnauthorized / SeriousEventRefused."""
        cur_shield = _StrictAuthorityCursor(
            episode_row=None,
            raise_on_write=se.CheckViolation(
                "shield seats (shield_officer, shield_backup) are excluded (Ruling 140)"
            ),
        )
        with mock.patch("packages.spine.notify.serious_event.assert_session_tenant"), \
             mock.patch("packages.spine.roles.assert_session_tenant"):
            with self.assertRaises(se.SeriousEventUnauthorized):
                se.activate_serious_event_mode(
                    _StrictAuthorityConn(cur_shield),
                    tenant_id=T_A,
                    actor_ref="dean-rivera",
                    reason="Concurrent shield role trigger witness",
                    now=QUIET_NOW,
                    ttl_minutes=30,
                )

    def test_2683_evaluate_posture_and_order_outbox_require_idle_autocommit(self):
        nid = "00000000-0000-4000-8000-000000000201"
        for label, autocommit, status in (
            ("non_autocommit", False, _tx_idle()),
            ("intrans", True, _tx_intrans()),
            ("non_autocommit_and_intrans", False, _tx_intrans()),
            ("bool_false_status", True, False),
        ):
            bad_conn = SimpleNamespace(
                autocommit=autocommit,
                closed=False,
                info=SimpleNamespace(transaction_status=status),
            )
            with self.subTest(func="evaluate_notice_dispatch_posture", case=label):
                with self.assertRaisesRegex(se.SeriousEventError, "autocommit|IDLE"):
                    se.evaluate_notice_dispatch_posture(
                        bad_conn, tenant_id=T_A, notice_id=nid, now=QUIET_NOW
                    )
            with self.subTest(func="order_pending_outbox_items", case=label):
                with self.assertRaisesRegex(se.SeriousEventError, "autocommit|IDLE"):
                    se.order_pending_outbox_items(
                        bad_conn, tenant_id=T_A, now=QUIET_NOW
                    )


class WaveL1aIssue2685NonIanaTimezoneTest(unittest.TestCase):
    """#2685 [P0]: PG-0075 timezone abbreviations never crash urgent/critical/safety/harm."""

    def test_2685_non_iana_pg_0075_abbreviations_never_crash_life_safety_or_confessions(self):
        mode = _active_mode()
        pg_abbrevs = ("EDT", "PST", "PDT", "CST", "CDT", "MDT", "-05")
        cases = (
            ("urgent", False, False),
            ("critical", False, False),
            ("routine", True, False),
            ("routine", False, True),
            ("critical", True, False),
            ("elevated", False, False),
            (None, False, False),
        )
        for tz in pg_abbrevs:
            for urgency, safety, harm in cases:
                with self.subTest(tz=tz, urgency=urgency, safety=safety, harm=harm):
                    plan = se.plan_channels_under_mode(
                        urgency=urgency,
                        safety_adjacent=safety,
                        harm_correction=harm,
                        channels=("sms", "email"),
                        tenant_timezone=tz,
                        quiet_hours=QUIET_HOURS,
                        cascade_window_minutes=15,
                        now=QUIET_NOW,
                        mode=mode,
                        tenant_id=T_A,
                        recipient_count=5,
                    )
                    self.assertTrue(all(not ch.refused for ch in plan.channels))
                    if urgency in ("urgent", "critical") or safety or harm:
                        self.assertTrue(plan.mode_applied)
                        self.assertTrue(all(ch.deferred_until is None for ch in plan.channels))

        # Ordinary routine notice (which DOES consult quiet-hours local time) still rejects invalid ZoneInfo
        with self.assertRaises(se.SeriousEventError):
            se.plan_channels_under_mode(
                urgency="routine",
                safety_adjacent=False,
                harm_correction=False,
                channels=("sms", "email"),
                tenant_timezone="EDT",
                quiet_hours=QUIET_HOURS,
                cascade_window_minutes=15,
                now=QUIET_NOW,
                mode=mode,
                tenant_id=T_A,
                recipient_count=5,
            )


class WaveL1aIssue2687DeclarationRevokedTest(unittest.TestCase):
    """#2687 [P1]: E10.6 declaration_revoked unconditional withholding."""

    def test_2687_single_member_and_full_audience_revoked_declarations_suppressed(self):
        ref = "00000000-0000-4000-8000-000000000777"
        traces = [{"reason_refs": [ref]}]

        # 1) Single-member lookup: m-revoked has opted_out=False in member_contacts,
        #    yet its signed declaration is revoked -> ALL channels suppressed + declaration_revoked=True!
        cur_single = mock.MagicMock()
        cur_single.fetchone.return_value = (T_A,)
        cur_single.fetchall.side_effect = [
            [("m-revoked", False)],
        ]
        suppressed_single = se._read_suppressed_channels_on_cursor(
            cur_single,
            tenant_id=T_A,
            traces=traces,
            channels=("sms", "email"),
            member_ref="m-revoked",
        )
        self.assertEqual(suppressed_single, frozenset({"sms", "email"}))

        # 2) Full-audience lookup (member_ref=None): 100% revoked declarations -> ALL channels suppressed!
        ref2 = "00000000-0000-4000-8000-000000000778"
        cur_all = mock.MagicMock()
        cur_all.fetchone.return_value = (T_A,)
        cur_all.fetchall.side_effect = [
            [("m-revoked-1", False), ("m-revoked-2", False)],
        ]
        suppressed_all = se._read_suppressed_channels_on_cursor(
            cur_all,
            tenant_id=T_A,
            traces=[{"reason_refs": [ref]}, {"reason_refs": [ref2]}],
            channels=("sms", "email"),
            member_ref=None,
        )
        self.assertEqual(suppressed_all, frozenset({"sms", "email"}))

        # 3) plan_channels_under_mode: declaration_revoked=True is NEVER overridden by
        #    emergency STOP override, even on critical + safety_adjacent=True under live mode!
        mode = _active_mode()
        plan = se.plan_channels_under_mode(
            urgency="critical",
            safety_adjacent=True,
            harm_correction=False,
            channels=("sms", "email"),
            tenant_timezone=CAMPUS_TZ,
            quiet_hours=QUIET_HOURS,
            cascade_window_minutes=15,
            now=QUIET_NOW,
            mode=mode,
            tenant_id=T_A,
            recipient_count=1,
            declaration_revoked=True,
        )
        self.assertTrue(plan.consent_suppressed)
        self.assertFalse(plan.stop_override_granted)
        self.assertFalse(plan.mode_applied)
        self.assertIsNone(plan.serious_event_mode_id)
        self.assertTrue(all(ch.refused for ch in plan.channels))
        self.assertTrue(
            all("declaration_revoked" in (ch.reason or "") for ch in plan.channels)
        )


class WaveL1aIssue2688CapParityReasonAndTieBreakTest(unittest.TestCase):
    """#2688 [P2]: mode=None cap parity, surrogates & blank fillers, multi-seed tie-break."""

    def test_2688_mode_none_honors_two_human_and_raised_blast_radius_cap_for_ordinary(self):
        # 2-human ordinary notice (200 > 150) when mode=None -> ALLOWED
        plan_2h = se.plan_channels_under_mode(
            urgency="routine",
            safety_adjacent=False,
            channels=("sms", "email"),
            tenant_timezone=CAMPUS_TZ,
            quiet_hours=QUIET_HOURS,
            cascade_window_minutes=15,
            now=QUIET_NOW,
            mode=None,
            tenant_id=T_A,
            recipient_count=200,
            blast_radius_cap=150,
            two_human_approval=True,
        )
        self.assertFalse(plan_2h.mode_applied)
        self.assertEqual(plan_2h.lane, se.LANE_ORDINARY)

        # Single-human ordinary notice (180 <= raised blast_radius_cap=200) when mode=None -> ALLOWED
        plan_raised = se.plan_channels_under_mode(
            urgency="routine",
            safety_adjacent=False,
            channels=("sms", "email"),
            tenant_timezone=CAMPUS_TZ,
            quiet_hours=QUIET_HOURS,
            cascade_window_minutes=15,
            now=QUIET_NOW,
            mode=None,
            tenant_id=T_A,
            recipient_count=180,
            blast_radius_cap=200,
            two_human_approval=False,
        )
        self.assertFalse(plan_raised.mode_applied)

        # Single-human ordinary notice exceeding blast_radius_cap (201 > 200) -> STILL REFUSED
        with self.assertRaises(se.SeriousEventRefused):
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
                recipient_count=201,
                blast_radius_cap=200,
                two_human_approval=False,
            )

    def test_2688_reason_rejects_lone_surrogates_and_invisible_blank_fillers(self):
        for bad in (
            "Gas leak \ud800 Aspen",
            "Gas leak \udfff Aspen",
            "\ud800",
            "\U00016fe4",
            "\U0001bc9d",
            "\U0001d159",
            " \U00016fe4\U0001bc9d\U0001d159 ",
        ):
            with self.subTest(bad_reason=repr(bad)):
                with self.assertRaises(se.SeriousEventError):
                    se.validate_serious_event_reason(bad)

    def test_2688_equal_depth_multi_seed_tie_break_unified_in_sql(self):
        cur = mock.MagicMock()
        cur.fetchone.return_value = None
        nid = "00000000-0000-4000-8000-000000000201"
        with mock.patch("packages.spine.notify.serious_event.assert_session_tenant"):
            se._active_mode_for_notice_on_cursor(
                cur, tenant_id=T_A, notice_id=nid, now_utc=QUIET_NOW
            )
        active_sql = " ".join(cur.execute.call_args[0][0].split())
        # Must tie-break equal-depth zoned modes by m.scope_zone ASC NULLS FIRST
        # BEFORE m.activated_at DESC, matching _resolve_notice_zones_on_cursor's anc.node_id ASC.
        self.assertIn(
            "ORDER BY (m.scope_zone IS NOT NULL) ASC, COALESCE(mz.depth, 0) ASC, m.scope_zone ASC NULLS FIRST",
            active_sql,
        )


class WaveL1aIssue2700OverflowAndExpiryOrderTest(unittest.TestCase):
    """#2700 [P2]: require_aware_utc OverflowError + deterministic degrade.exited order."""

    def test_2700_require_aware_utc_translates_overflow_to_serious_event_error(self):
        high_dt = datetime(9999, 12, 31, 23, 59, 59, tzinfo=timezone(timedelta(hours=-5)))
        low_dt = datetime(1, 1, 1, 0, 0, 0, tzinfo=timezone(timedelta(hours=5)))
        for bad_dt in (high_dt, low_dt):
            with self.subTest(bad_dt=bad_dt.isoformat()):
                with self.assertRaises(se.SeriousEventError):
                    se.require_aware_utc(bad_dt)

    def test_2700_expire_serious_event_modes_stages_degrade_exited_deterministically(self):
        t0 = datetime(2026, 8, 7, 10, 0, tzinfo=timezone.utc)
        # Return rows in intentionally scrambled heap order
        row_late = (
            T_A,
            "00000000-0000-4000-8000-000000000303",
            "dean-rivera",
            "Zone C incident",
            "zone-c",
            t0 + timedelta(minutes=5),
            10,
            t0 + timedelta(minutes=15),
            t0 + timedelta(minutes=15),
            "expired",
            None,
            None,
            None,
        )
        row_tie_b = (
            T_A,
            "00000000-0000-4000-8000-000000000302",
            "dean-rivera",
            "Zone B incident",
            "zone-b",
            t0,
            10,
            t0 + timedelta(minutes=10),
            t0 + timedelta(minutes=10),
            "expired",
            None,
            None,
            None,
        )
        row_tie_a = (
            T_A,
            "00000000-0000-4000-8000-000000000301",
            "dean-rivera",
            "Zone A incident",
            "zone-a",
            t0,
            10,
            t0 + timedelta(minutes=10),
            t0 + timedelta(minutes=10),
            "expired",
            None,
            None,
            None,
        )

        staged_mode_ids: list[str] = []
        import json

        class _ExpCur:
            def __enter__(self):
                return self

            def __exit__(self, exc_type, exc, tb):
                return False

            def execute(self, sql, params=None):
                if "INSERT INTO spine.event_staging" in str(sql):
                    payload = json.loads(params[2])
                    staged_mode_ids.append(payload["mode_id"])

            def fetchall(self):
                return [row_late, row_tie_b, row_tie_a]

        class _ExpConn:
            def transaction(self):
                class _Tx:
                    def __enter__(self):
                        return self

                    def __exit__(self, *a):
                        return False

                return _Tx()

            def cursor(self):
                return _ExpCur()

        with mock.patch("packages.spine.notify.serious_event.assert_session_tenant"):
            expired = se.expire_serious_event_modes(
                _ExpConn(), tenant_id=T_A, now=t0 + timedelta(minutes=20)
            )
        expected_order = [
            "00000000-0000-4000-8000-000000000301",
            "00000000-0000-4000-8000-000000000302",
            "00000000-0000-4000-8000-000000000303",
        ]
        self.assertEqual(staged_mode_ids, expected_order)
        self.assertEqual([ep.mode_id for ep in expired], expected_order)


class WaveL1aIssue2710ReservedScopesAndDamperTest(unittest.TestCase):
    """#2710 [P2]: reserved system scopes + damper.read_throttle_log discriminator."""

    def test_2710_validate_scope_zone_rejects_reserved_system_scopes(self):
        for reserved in (
            "campus",
            "CAMPUS",
            "Campus",
            "intake.damper",
            "INTAKE.DAMPER",
            "Intake.Damper",
        ):
            with self.subTest(reserved=reserved):
                with self.assertRaisesRegex(se.SeriousEventError, "reserved"):
                    se.validate_scope_zone(reserved)
        # Valid campus building / zone names still pass
        self.assertEqual(se.validate_scope_zone("bldg-aspen"), "bldg-aspen")
        self.assertIsNone(se.validate_scope_zone(None))

    def test_2710_damper_read_throttle_log_sql_excludes_serious_event_mode(self):
        try:
            from packages.spine.intake import damper as damper_mod
        except ModuleNotFoundError:
            with mock.patch.dict(sys.modules, {"psycopg": mock.MagicMock()}):
                from packages.spine.intake import damper as damper_mod
            self.addCleanup(sys.modules.pop, "packages.spine.intake.damper", None)

        captured: list[str] = []

        class _Cur:
            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

            def execute(self, sql, params=None):
                captured.append(" ".join(str(sql).split()))

            def fetchall(self):
                return []

        class _Conn:
            def cursor(self):
                return _Cur()

        with mock.patch("packages.spine.intake.damper.assert_session_tenant"):
            damper_mod.read_throttle_log(_Conn(), tenant_id=T_A, limit=10)
        self.assertEqual(len(captured), 1)
        sql = captured[0]
        self.assertIn("e.payload->>'mode' IS DISTINCT FROM 'serious_event'", sql)
        self.assertIn("s.payload->>'mode' IS DISTINCT FROM 'serious_event'", sql)


class WaveL1aIssue2804StrictJsonbCapHoldTest(unittest.TestCase):
    """#2804 [P1]: strict JSONB aggregate_cap_hold predicates + dead_letter + ORDER BY."""

    def test_2804_zero_string_coercion_predicates_across_aggregate_cap_and_serious_event(self):
        agg_src = (REPO / "packages" / "spine" / "notify" / "aggregate_cap.py").read_text(
            encoding="utf-8"
        )
        se_src = (REPO / "packages" / "spine" / "notify" / "serious_event.py").read_text(
            encoding="utf-8"
        )
        # Must NOT contain any `->>'held'` string-coercion split-brain anywhere in either module!
        self.assertNotIn("aggregate_cap_hold'->>'held'", agg_src)
        self.assertNotIn("aggregate_cap_hold'->>'held'", se_src)
        # Strict JSONB object + boolean 'true'::jsonb predicate present in aggregate_cap.py
        self.assertIn("jsonb_typeof(", agg_src)
        self.assertIn("->'held') = 'true'::jsonb", agg_src)

    def test_2804_check_windowed_aggregate_cap_query1_and_source2_exclude_dead_letter_and_order(self):
        captured_sql: list[str] = []
        nid = "00000000-0000-4000-8000-000000000401"
        aid = "00000000-0000-4000-8000-000000000402"

        class _InspectCur:
            def __init__(self):
                self._step = 0

            def execute(self, sql, params=None):
                captured_sql.append(" ".join(str(sql).split()))
                self._step += 1

            def fetchone(self):
                if self._step == 1:
                    return None  # no prior hold
                if self._step == 2:
                    return (aid, "dean-rivera", {}, 0, [], False)
                return None

            def fetchall(self):
                return []

        with mock.patch("packages.spine.notify.aggregate_cap.assert_session_tenant"):
            agg.check_windowed_aggregate_cap(
                _InspectCur(),
                tenant_id=T_A,
                notice_id=nid,
                cap=150,
                window_seconds=86400,
                window_clock=QUIET_NOW,
            )

        q1 = captured_sql[0]
        self.assertIn("o.state <> 'dead_letter'", q1)
        self.assertIn("jsonb_typeof(o.payload_ref->'aggregate_cap_hold') = 'object'", q1)
        self.assertIn("(o.payload_ref->'aggregate_cap_hold'->'held') = 'true'::jsonb", q1)
        self.assertIn("ORDER BY o.created_at DESC, o.outbox_id DESC LIMIT 1", q1)

        src2 = [s for s in captured_sql if "FROM spine.delivery_projections d" in s and "o_hold" in s][0]
        self.assertIn("o_hold.state <> 'dead_letter'", src2)
        self.assertIn("jsonb_typeof(o_hold.payload_ref->'aggregate_cap_hold') = 'object'", src2)
        self.assertIn("(o_hold.payload_ref->'aggregate_cap_hold'->'held') = 'true'::jsonb", src2)
        self.assertIn("ORDER BY d.notice_id", src2)


class WaveL1aIssue2807ScheduleValidationAndOverflowTest(unittest.TestCase):
    """#2807 [P2]: schedule_pending_notices item validation + aggregate_cap OverflowError."""

    def test_2807_schedule_pending_notices_rejects_bad_or_duplicate_notice_id_and_bad_recipient_count(self):
        mode = _active_mode()

        class _StrSub(str):
            pass

        class _IntSub(int):
            pass

        # Bad notice_id shapes
        for bad_nid in ("", "   ", "\u200b", None, 123, _StrSub("n-1")):
            with self.subTest(bad_notice_id=repr(bad_nid)):
                item = se.NoticeScheduleItem(
                    notice_id=bad_nid,  # type: ignore[arg-type]
                    created_at=QUIET_NOW - timedelta(seconds=10),
                    urgency="routine",
                )
                with self.assertRaises(se.SeriousEventError):
                    se.schedule_pending_notices(
                        [item], mode=mode, tenant_id=T_A, now=QUIET_NOW
                    )

        # Duplicate notice_id (exact and UUID case variants) -> refused so quota cannot be double-burned
        dup_exact = [
            se.NoticeScheduleItem(
                notice_id="ord-dup",
                created_at=QUIET_NOW - timedelta(seconds=20),
                urgency="routine",
            ),
            se.NoticeScheduleItem(
                notice_id="ord-dup",
                created_at=QUIET_NOW - timedelta(seconds=10),
                urgency="routine",
            ),
        ]
        with self.assertRaisesRegex(se.SeriousEventError, "duplicate"):
            se.schedule_pending_notices(dup_exact, mode=mode, tenant_id=T_A, now=QUIET_NOW)

        dup_uuid = [
            se.NoticeScheduleItem(
                notice_id="550e8400-e29b-41d4-a716-446655440000",
                created_at=QUIET_NOW - timedelta(seconds=20),
                urgency="routine",
            ),
            se.NoticeScheduleItem(
                notice_id="550E8400-E29B-41D4-A716-446655440000",
                created_at=QUIET_NOW - timedelta(seconds=10),
                urgency="routine",
            ),
        ]
        with self.assertRaisesRegex(se.SeriousEventError, "duplicate"):
            se.schedule_pending_notices(dup_uuid, mode=mode, tenant_id=T_A, now=QUIET_NOW)

        # Bad recipient_count shapes
        for bad_rc in (True, False, -1, 1.5, float("nan"), math.inf, "5", _IntSub(5)):
            with self.subTest(bad_recipient_count=repr(bad_rc)):
                item = se.NoticeScheduleItem(
                    notice_id="ord-rc",
                    created_at=QUIET_NOW - timedelta(seconds=10),
                    urgency="routine",
                    recipient_count=bad_rc,  # type: ignore[arg-type]
                )
                with self.assertRaises(se.SeriousEventError):
                    se.schedule_pending_notices(
                        [item], mode=mode, tenant_id=T_A, now=QUIET_NOW
                    )

        # Valid non-negative exact int recipient_count=0 and 25 pass
        valid_items = [
            se.NoticeScheduleItem(
                notice_id="ord-0",
                created_at=QUIET_NOW - timedelta(seconds=20),
                urgency="routine",
                recipient_count=0,
            ),
            se.NoticeScheduleItem(
                notice_id="ord-25",
                created_at=QUIET_NOW - timedelta(seconds=10),
                urgency="routine",
                recipient_count=25,
            ),
        ]
        batch = se.schedule_pending_notices(
            valid_items, mode=mode, tenant_id=T_A, now=QUIET_NOW
        )
        self.assertEqual([it.notice_id for it in batch.scheduled], ["ord-0", "ord-25"])

    def test_2807_aggregate_cap_translates_overflow_error_to_value_error(self):
        high_dt = datetime(9999, 12, 31, 23, 59, 59, tzinfo=timezone(timedelta(hours=-5)))
        low_dt = datetime(1, 1, 1, 0, 0, 0, tzinfo=timezone(timedelta(hours=5)))
        for bad_dt in (high_dt, low_dt):
            with self.subTest(require_aware_utc=bad_dt.isoformat()):
                with self.assertRaises(ValueError):
                    agg._require_aware_utc(bad_dt)

        # Underflow in evaluate_windowed_aggregate_cap (now_utc - timedelta(seconds=window_seconds))
        near_min_utc = datetime(1, 1, 1, 0, 0, 10, tzinfo=timezone.utc)
        with self.assertRaises(ValueError):
            agg.evaluate_windowed_aggregate_cap(
                tenant_id=T_A,
                cap=150,
                window_seconds=86400,
                now=near_min_utc,
                candidate_members=["m-1"],
                prior_dispatches=(),
            )

    def test_p1_order_pending_outbox_items_dedups_duplicate_case_rows_and_preserves_sibling_hold(self):
        """Local Attacker [P1]: duplicate pending notice.dispatch rows (e.g.
        uppercase vs lowercase UUID spellings under 0097) MUST NOT crash
        order_pending_outbox_items() -> schedule_pending_notices(), and if ANY
        non-dead_letter sibling row carries an active single-sig aggregate_cap_hold,
        an unheld duplicate row MUST NOT bypass that hold."""
        mode = _active_mode()
        n_dup_unheld = "00000000-0000-4000-8000-000000009101"
        n_dup_held = "00000000-0000-4000-8000-000000009102"
        n_sib_held = "00000000-0000-4000-8000-000000009103"
        o_unheld_1 = "00000000-0000-4000-8000-000000009201"
        o_unheld_2 = "00000000-0000-4000-8000-000000009202"
        o_held_1_unheld = "00000000-0000-4000-8000-000000009203"
        o_held_2_held = "00000000-0000-4000-8000-000000009204"
        o_sib_unheld = "00000000-0000-4000-8000-000000009205"

        pending_rows = [
            # Duplicate unheld pending rows for n_dup_unheld -> dedup to earliest o_unheld_1
            (o_unheld_1, QUIET_NOW - timedelta(minutes=5), n_dup_unheld, "urgent", True, False, False, "dean-rivera", {}, False, False),
            (o_unheld_2, QUIET_NOW - timedelta(minutes=4), n_dup_unheld.upper(), "urgent", True, False, False, "dean-rivera", {}, False, False),
            # Duplicate pending rows for n_dup_held: earlier row unheld, later sibling row cap_held -> BOTH excluded!
            (o_held_1_unheld, QUIET_NOW - timedelta(minutes=3), n_dup_held, "routine", False, False, False, "dean-rivera", {}, False, False),
            (o_held_2_held, QUIET_NOW - timedelta(minutes=2), n_dup_held.upper(), "routine", False, False, True, "dean-rivera", {}, False, False),
            # Pending unheld row whose non-dead_letter sibling (e.g. claimed/executed) carries cap_held -> excluded!
            (o_sib_unheld, QUIET_NOW - timedelta(minutes=1), n_sib_held, "routine", False, False, False, "dean-rivera", {}, False, True),
        ]
        captured_sql: list[str] = []

        class _Cur:
            def __init__(self):
                self._rows: list[tuple] = []

            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

            def execute(self, sql, params=None):
                s = " ".join(str(sql).split())
                if s.startswith("SET TRANSACTION ISOLATION LEVEL"):
                    self._rows = []
                elif s.startswith("SELECT o.outbox_id, o.created_at, n.notice_id"):
                    captured_sql.append(s)
                    self._rows = list(pending_rows)
                elif "FROM spine.serious_event_modes" in s:
                    self._rows = [(
                        mode.tenant_id,
                        mode.mode_id,
                        mode.activated_by,
                        mode.reason,
                        mode.scope_zone,
                        mode.activated_at,
                        mode.ttl_minutes,
                        mode.expires_at,
                        mode.ended_at,
                        mode.ended_reason,
                        mode.ended_by,
                        mode.end_reason_text,
                        mode.supersedes_mode_id,
                    )]
                else:
                    raise AssertionError(f"unexpected SQL: {s}")

            def fetchall(self):
                return list(self._rows)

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

        with mock.patch("packages.spine.notify.serious_event.assert_session_tenant"):
            batch = se.order_pending_outbox_items(
                _Conn(), tenant_id=T_A, now=QUIET_NOW
            )
        self.assertEqual([it.outbox_id for it in batch.scheduled], [o_unheld_1])
        self.assertEqual(batch.deferred_ordinary, ())
        self.assertEqual([it.outbox_id for it in batch.suppressed_duplicates], [o_unheld_2])
        self.assertIn("o_sib.state <> 'dead_letter'", captured_sql[0])


class WaveL1aRound2AttackerCuresTest(unittest.TestCase):
    """Round 2 Side-Kick cures: [P1-1] legacy 0154 persisted rows, [P1-2]
    require_serious_event_authority on idle autocommit conn, and [P2] polish."""

    def test_r2_p1_1_persisted_legacy_0154_rows_hydrate_and_lifecycle_without_bricking(self):
        """[P1-1]: _row_to_episode MUST hydrate immutable 0154-valid persisted
        legacy rows (scope_zone in ('campus', 'intake.damper') or newly-banned
        blank fillers U+13441/U+13442/U+16FE4/U+1BC9D/U+1D159), while direct
        writes and direct SeriousEventEpisode(...) construction remain strictly
        refused."""
        act = QUIET_NOW - timedelta(minutes=20)
        exp = act + timedelta(minutes=60)
        legacy_cases = (
            ("legacy_scope_damper", "intake.damper", "Active intake incident"),
            ("legacy_scope_campus", "campus", "Legacy campus scope"),
            ("legacy_filler_16fe4", "bldg-aspen", "\U00016fe4"),
            ("legacy_filler_1d159", "bldg-aspen", "\U0001d159"),
            ("legacy_filler_13441", "bldg-aspen", "\U00013441"),
            ("legacy_filler_13442", "bldg-aspen", "\U00013442"),
            ("legacy_filler_1bc9d", "bldg-aspen", "\U0001bc9d"),
        )
        for label, scope_zone, reason in legacy_cases:
            with self.subTest(case=label):
                row = (
                    T_A,
                    "00000000-0000-4000-8000-000000009501",
                    "dean-rivera",
                    reason,
                    scope_zone,
                    act,
                    60,
                    exp,
                    None,
                    None,
                    None,
                    None,
                    None,
                )
                # Direct construction remains strictly refused (write-side law intact)
                with self.assertRaises(se.SeriousEventError):
                    se.SeriousEventEpisode(
                        tenant_id=T_A,
                        mode_id=row[1],
                        activated_by=row[2],
                        reason=reason,
                        scope_zone=scope_zone,
                        activated_at=act,
                        ttl_minutes=60,
                        expires_at=exp,
                    )
                # Persisted row hydration succeeds cleanly
                ep = se._row_to_episode(row)
                self.assertEqual(ep.scope_zone, scope_zone)
                self.assertEqual(ep.reason, reason)
                self.assertTrue(ep.is_live_at(QUIET_NOW))

        # stand_down_serious_event_mode on a legacy scope_zone='intake.damper' row succeeds
        legacy_live_row = (
            T_A,
            "00000000-0000-4000-8000-000000009502",
            "dean-rivera",
            "\U00016fe4",
            "intake.damper",
            act,
            60,
            exp,
            None,
            None,
            None,
            None,
            None,
        )
        legacy_ended_row = (
            T_A,
            "00000000-0000-4000-8000-000000009502",
            "dean-rivera",
            "\U00016fe4",
            "intake.damper",
            act,
            60,
            exp,
            QUIET_NOW,
            "stood_down",
            "dean-rivera",
            "Standing down legacy episode",
            None,
        )
        cur = _StrictAuthorityCursor(episode_row=legacy_live_row)
        orig_exec = cur.execute

        def _sd_exec(sql, params=None):
            orig_exec(sql, params)
            if str(sql).startswith("UPDATE spine.serious_event_modes"):
                cur._one = legacy_ended_row

        cur.execute = _sd_exec
        conn = _StrictAuthorityConn(cur)
        with mock.patch("packages.spine.notify.serious_event.assert_session_tenant"), \
             mock.patch("packages.spine.roles.assert_session_tenant"):
            ended = se.stand_down_serious_event_mode(
                conn,
                tenant_id=T_A,
                mode_id=legacy_live_row[1],
                actor_ref="dean-rivera",
                reason="Standing down legacy episode",
                now=QUIET_NOW,
            )
        self.assertEqual(ended.ended_reason, "stood_down")
        self.assertEqual(ended.scope_zone, "intake.damper")

    def test_r2_p1_2_require_serious_event_authority_opens_tx_when_idle_autocommit(self):
        """[P1-2]: Public require_serious_event_authority() on an idle autocommit
        connection MUST open conn.transaction() before LOCK TABLE spine.operator_roles."""
        tx_events: list[str] = []

        class _IdleLockCursor(_StrictAuthorityCursor):
            def execute(self, sql, params=None):
                s = " ".join(str(sql).split())
                if s.startswith("LOCK TABLE"):
                    if "tx_enter" not in tx_events or "tx_exit" in tx_events:
                        raise RuntimeError("25P01: LOCK TABLE can only be used in transaction blocks")
                super().execute(sql, params)

        class _IdleConn:
            def __init__(self, c):
                self._c = c
                self.autocommit = True
                self.closed = False
                self.info = SimpleNamespace(transaction_status=_tx_idle())

            def transaction(self):
                class _Tx:
                    def __enter__(self_tx):
                        tx_events.append("tx_enter")
                        self.info.transaction_status = _tx_intrans()
                        return self_tx

                    def __exit__(self_tx, *a):
                        tx_events.append("tx_exit")
                        self.info.transaction_status = _tx_idle()
                        return False

                return _Tx()

            def cursor(self):
                return self._c

        cur = _IdleLockCursor()
        conn = _IdleConn(cur)
        with mock.patch("packages.spine.notify.serious_event.assert_session_tenant"), \
             mock.patch("packages.spine.roles.assert_session_tenant"):
            role = se.require_serious_event_authority(
                conn,
                tenant_id=T_A,
                actor_ref="dean-rivera",
                scope_zone=None,
            )
        self.assertEqual(role, "approver")
        self.assertEqual(tx_events, ["tx_enter", "tx_exit"])

    def test_r2_p2_polish_non_iterable_blank_filler_notice_id_pre_tx_member_ref_and_cascade_overflow(self):
        """[P2] polish: schedule_pending_notices non-iterable & blank-filler notice_id,
        pre-tx member_ref validation in evaluate_notice_dispatch_posture, and
        cascade_window_minutes OverflowError -> SeriousEventError."""
        mode = _active_mode()

        # 1) Non-iterable / string / bytes notices -> SeriousEventError (never raw TypeError)
        for bad_notices in (None, 42, "not-a-list", b"bytes"):
            with self.subTest(bad_notices=repr(bad_notices)):
                with self.assertRaises(se.SeriousEventError):
                    se.schedule_pending_notices(
                        bad_notices,  # type: ignore[arg-type]
                        mode=mode,
                        tenant_id=T_A,
                        now=QUIET_NOW,
                    )

        # 2) Blank fillers in item.notice_id -> SeriousEventError
        for filler in ("\u2800", "\U00016fe4", "\U0001bc9d", "\U0001d159", "\U00013441"):
            with self.subTest(filler_notice_id=repr(filler)):
                item = se.NoticeScheduleItem(
                    notice_id=filler,
                    created_at=QUIET_NOW - timedelta(seconds=10),
                    urgency="routine",
                )
                with self.assertRaises(se.SeriousEventError):
                    se.schedule_pending_notices(
                        [item], mode=mode, tenant_id=T_A, now=QUIET_NOW
                    )

        # 3) evaluate_notice_dispatch_posture validates member_ref BEFORE opening DB tx
        tx_opened = False

        class _NoTxConn:
            autocommit = True
            closed = False
            info = SimpleNamespace(transaction_status=_tx_idle())

            def cursor(self):
                class _Cur:
                    def __enter__(self_c):
                        return self_c

                    def __exit__(self_c, *a):
                        return False

                    def execute(self_c, sql, params=None):
                        if " ".join(str(sql).split()) != "SELECT spine.current_tenant()":
                            raise AssertionError(f"unexpected SQL before member_ref validation: {sql}")

                    def fetchone(self_c):
                        return (T_A,)

                return _Cur()

            def transaction(self):
                nonlocal tx_opened
                tx_opened = True
                raise AssertionError("transaction must not open for invalid member_ref")

        nid = "00000000-0000-4000-8000-000000009599"
        for bad_mref in ("", "   ", "\u200b", "\u2800", "\U00016fe4", 123):
            with self.subTest(bad_member_ref=repr(bad_mref)):
                with self.assertRaises(se.SeriousEventError):
                    se.evaluate_notice_dispatch_posture(
                        _NoTxConn(),
                        tenant_id=T_A,
                        notice_id=nid,
                        now=QUIET_NOW,
                        member_ref=bad_mref,  # type: ignore[arg-type]
                    )
        self.assertFalse(tx_opened)

        # 4) Huge cascade_window_minutes -> SeriousEventError (never raw OverflowError)
        with self.assertRaises(se.SeriousEventError):
            se.plan_channels_under_mode(
                urgency="routine",
                safety_adjacent=False,
                channels=("sms", "email"),
                tenant_timezone=CAMPUS_TZ,
                quiet_hours=QUIET_HOURS,
                cascade_window_minutes=10**12,
                now=QUIET_NOW,
                mode=mode,
                tenant_id=T_A,
                recipient_count=5,
            )

    def test_r2_attacker_active_mode_excludes_reserved_scopes_and_renew_refuses_legacy_reserved(self):
        """Local Attacker R2:
        1) _active_mode_for_notice_on_cursor() MUST exclude RESERVED_SCOPE_ZONES
           from zoned matching (matching order_pending_outbox_items).
        2) renew_serious_event_mode() MUST check authority first (D9 zero-oracle)
           and then refuse renewing legacy reserved-scope episodes with
           SeriousEventRefused while still admitting renewal of legacy blank-filler
           reason rows on valid scopes."""
        # 1) SQL + params check on _active_mode_for_notice_on_cursor
        cur_am = mock.MagicMock()
        cur_am.fetchone.return_value = None
        nid = "00000000-0000-4000-8000-000000009601"
        with mock.patch("packages.spine.notify.serious_event.assert_session_tenant"):
            se._active_mode_for_notice_on_cursor(
                cur_am, tenant_id=T_A, notice_id=nid, now_utc=QUIET_NOW
            )
        sql_am = " ".join(cur_am.execute.call_args[0][0].split())
        params_am = cur_am.execute.call_args[0][1]
        self.assertIn("lower(btrim(m.scope_zone)) <> ALL(%(reserved)s::text[])", sql_am)
        self.assertEqual(params_am["reserved"], sorted(se.RESERVED_SCOPE_ZONES))

        # 2) Hydrated legacy reserved-scope mode passed to is_mode_active_for_notice returns False cleanly
        act = QUIET_NOW - timedelta(minutes=20)
        exp = act + timedelta(minutes=60)
        legacy_campus_row = (
            T_A,
            "00000000-0000-4000-8000-000000009602",
            "dean-rivera",
            "Legacy campus scope",
            "campus",
            act,
            60,
            exp,
            None,
            None,
            None,
            None,
            None,
        )
        legacy_ep = se._row_to_episode(legacy_campus_row)
        self.assertFalse(
            se.is_mode_active_for_notice(
                legacy_ep, tenant_id=T_A, now=QUIET_NOW, notice_zone=None
            )
        )
        self.assertFalse(
            se.is_mode_active_for_notice(
                legacy_ep, tenant_id=T_A, now=QUIET_NOW, notice_zone="bldg-aspen"
            )
        )

        # 3) renew_serious_event_mode on legacy scope_zone='intake.damper' -> SeriousEventRefused
        legacy_damper_row = (
            T_A,
            "00000000-0000-4000-8000-000000009603",
            "dean-rivera",
            "Legacy damper scope",
            "intake.damper",
            act,
            60,
            exp,
            None,
            None,
            None,
            None,
            None,
        )
        cur_ren = _StrictAuthorityCursor(episode_row=legacy_damper_row)
        conn_ren = _StrictAuthorityConn(cur_ren)
        with mock.patch("packages.spine.notify.serious_event.assert_session_tenant"), \
             mock.patch("packages.spine.roles.assert_session_tenant"):
            with self.assertRaisesRegex(se.SeriousEventRefused, "stand it down"):
                se.renew_serious_event_mode(
                    conn_ren,
                    tenant_id=T_A,
                    mode_id=legacy_damper_row[1],
                    actor_ref="dean-rivera",
                    reason="Cannot renew legacy reserved scope",
                    now=QUIET_NOW,
                    ttl_minutes=30,
                )

        # 4) renew_serious_event_mode on legacy blank-filler reason with valid scope succeeds
        legacy_filler_row = (
            T_A,
            "00000000-0000-4000-8000-000000009604",
            "dean-rivera",
            "\U00016fe4",
            "bldg-aspen",
            act,
            60,
            exp,
            None,
            None,
            None,
            None,
            None,
        )
        renewed_row = (
            T_A,
            "00000000-0000-4000-8000-000000009605",
            "dean-rivera",
            "Fresh valid renewal reason",
            "bldg-aspen",
            QUIET_NOW,
            30,
            QUIET_NOW + timedelta(minutes=30),
            None,
            None,
            None,
            None,
            legacy_filler_row[1],
        )
        cur_ok = _StrictAuthorityCursor(episode_row=legacy_filler_row)
        orig_exec = cur_ok.execute

        def _ren_ok_exec(sql, params=None):
            orig_exec(sql, params)
            if str(sql).startswith("INSERT INTO spine.serious_event_modes"):
                cur_ok._one = renewed_row

        cur_ok.execute = _ren_ok_exec
        conn_ok = _StrictAuthorityConn(cur_ok)
        with mock.patch("packages.spine.notify.serious_event.assert_session_tenant"), \
             mock.patch("packages.spine.roles.assert_session_tenant"):
            renewed = se.renew_serious_event_mode(
                conn_ok,
                tenant_id=T_A,
                mode_id=legacy_filler_row[1],
                actor_ref="dean-rivera",
                reason="Fresh valid renewal reason",
                now=QUIET_NOW,
                ttl_minutes=30,
            )
        self.assertEqual(renewed.mode_id, renewed_row[1])
        self.assertEqual(renewed.supersedes_mode_id, legacy_filler_row[1])


if __name__ == "__main__":
    unittest.main()
