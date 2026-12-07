"""Phase 3 [P1] Notify Channel Serious-Event Mode — end-to-end live PG18 suite.

Runs under the unprivileged runtime role `spine_app` (NOSUPERUSER, NOBYPASSRLS,
FORCE RLS) against migrations 0001..0153.

Covers:
  1. Role-gated authorization (`roles.holds`: campus-wide `approver` and
     `shield_officer` admitted; zoned-only `approver` scoped strictly to its
     zone; `on_call`, `shield_backup`, inactive seats, unknown handles refused).
  2. Full lifecycle (activate -> active window -> renew with audit chain ->
     early stand-down -> auto-expiry at `expires_at` -> re-activation after
     expiry), causal timestamp discipline, no silent overwrites.
  3. Schema immutability (0153 ENABLE ALWAYS row + TRUNCATE triggers refuse
     DELETE, TRUNCATE, rewriting activation fields, and re-ending; CHECKs
     refuse invisible/bidi/Braille-blank/variation-selector reasons and
     unbounded TTLs even via bare SQL).
  4. Strict cross-tenant RLS isolation under `spine_app` (Tenant A serious-event
     mode never affects Tenant B; mismatched `app.tenant_id` fails closed).
  5. End-to-end notify dispatch seam (`dispatch.evaluate_serious_event_posture`
     and `dispatch.prioritize_pending_dispatches`) over real `assess_and_draft`
     + `record_approval` + `spine.outbox` notices:
       - Urgent serious-event notice gets elevated posture + audit binding;
       - Ordinary routine notice stays quiet-hours-held, staggered, capped, and
         cannot smuggle `claim_serious_event=True`;
       - Pending outbox ordering puts serious-event notices first and bounds
         ordinary volume per beat;
       - Active tenant or global send freeze (Gate 6) ALWAYS refuses even under
         active serious-event mode;
       - Over-cap audience (> 150) ALWAYS refuses even under active serious-event
         mode.

Fictional data only (555-01xx, @example.edu). Explicit clocks throughout.
"""
from __future__ import annotations

import json
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.notify import dispatch, serious_event as se  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.freeze import set_freeze  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
T2 = "00000000-0000-4000-8000-0000000000b2"
RELEASE = "p3-serious-event-graph/v1"
BASE_QUIET_NOW = datetime(2026, 8, 7, 6, 30, tzinfo=timezone.utc)  # 02:30 EDT


class SeriousEventModePGTest(unittest.TestCase):
    LOGIN = "p3_serious_event_app"

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        cls.login = cls.LOGIN
        cls.login_password = "p3-serious-event-fictional"
        cls._clock_day = 0

        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "UPDATE spine.tenants SET timezone = 'America/New_York' "
                "WHERE tenant_id = %s",
                (T1,),
            )
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic, timezone) VALUES (%s, 'east-ridge-p3', "
                "'East Ridge College (P3 Fictional)', true, 'America/New_York') "
                "ON CONFLICT (tenant_id) DO NOTHING",
                (T2,),
            )
            cur.execute(
                "SELECT release_id FROM spine.ontology_types WHERE kind = 'edge' LIMIT 1"
            )
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s, 'graph', 'founder (P3 fixture)', "
                "'2026-08-07', 'P3 serious-event mode campus') "
                "ON CONFLICT (release_id) DO NOTHING",
                (RELEASE,),
            )
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s, %s, %s, %s) "
                "ON CONFLICT DO NOTHING",
                (
                    T1,
                    RELEASE,
                    cls.ontology,
                    '{"source":"synthetic fixture","ingestion_run":"p3-se"}',
                ),
            )
            for sfx in ("ord1", "ord2", "urg1", "big1"):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s, %s, %s, %s, 'space', %s, 'asserted_fact', "
                    "'{\"source_document\":\"plan.pdf\"}') ON CONFLICT DO NOTHING",
                    (T1, RELEASE, cls.ontology, f"space-p3-{sfx}", f"P3 Hall {sfx}"),
                )
            # Inactive operator seat holding approver role to test active-seat check
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, "
                "password_hash, active) VALUES (%s, 'retired-approver', "
                "'Retired Approver (fictional)', crypt('meridian-sandbox', gen_salt('bf')), "
                "false) ON CONFLICT (tenant_id, handle) DO UPDATE SET active = false",
                (T1,),
            )
            cur.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) "
                "VALUES (%s, 'retired-approver', 'approver', NULL, 'fixture:p3') "
                "ON CONFLICT DO NOTHING",
                (T1,),
            )
            # Create unprivileged runtime login granted spine_app
            cur.execute(f"DROP ROLE IF EXISTS {cls.login}")
            cur.execute(
                f"CREATE ROLE {cls.login} LOGIN PASSWORD '{cls.login_password}' "
                "NOSUPERUSER NOBYPASSRLS"
            )
            cur.execute(f"GRANT spine_app TO {cls.login}")
        cls.addClassCleanup(cls._drop_login)

    @classmethod
    def _drop_login(cls):
        with psycopg.connect(db_util.DSN, autocommit=True) as c:
            c.execute(
                "SELECT pg_terminate_backend(pid) FROM pg_stat_activity "
                "WHERE usename = %s",
                (cls.login,),
            )
            c.execute(f"DROP ROLE IF EXISTS {cls.login}")

    @classmethod
    def _app_dsn(cls) -> str:
        return db_util.DSN.replace(
            "postgres:test@", f"{cls.login}:{cls.login_password}@"
        )

    def _app_conn(self, tenant_id: str = T1):
        conn = psycopg.connect(self._app_dsn(), autocommit=True)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute("SET ROLE spine_app")
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            cur.execute(
                "SELECT current_user, "
                "(SELECT rolsuper OR rolbypassrls FROM pg_roles WHERE rolname = current_user)"
            )
            who, privileged = cur.fetchone()
        self.assertEqual((who, privileged), ("spine_app", False))
        return conn

    def _next_now(self) -> datetime:
        """Advance each test's quiet-hours clock by +1 day so episodes never collide."""
        type(self)._clock_day += 1
        return BASE_QUIET_NOW + timedelta(days=type(self)._clock_day)

    def _ensure_unfrozen(self):
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT (value->>'frozen')::boolean FROM spine.send_policy "
                "WHERE policy_key = 'global_send_freeze'"
            )
            if cur.fetchone()[0]:
                set_freeze(
                    self.conn,
                    actor_ref="dean-rivera",
                    reason="P3 fixture cleanup lift global freeze",
                    frozen=False,
                    tenant_id=None,
                )
            cur.execute(
                "SELECT COALESCE((SELECT frozen FROM spine.tenant_send_freeze "
                "WHERE tenant_id = %s), false)",
                (T1,),
            )
            if cur.fetchone()[0]:
                set_freeze(
                    self.conn,
                    actor_ref="dean-rivera",
                    reason="P3 fixture cleanup lift campus freeze",
                    frozen=False,
                    tenant_id=T1,
                )

    def setUp(self):
        self._ensure_unfrozen()
        # Expire any prior open episode for T1 cleanly far ahead before this test's clock
        app = self._app_conn(T1)
        now = self._next_now()
        se.expire_serious_event_modes(app, tenant_id=T1, now=now)
        live = se.active_serious_event_mode(app, tenant_id=T1, now=now)
        if live is not None:
            se.stand_down_serious_event_mode(
                app,
                tenant_id=T1,
                mode_id=live.mode_id,
                actor_ref="dean-rivera",
                reason="Test setup cleanup stand-down",
                now=now,
            )
        self.now = now
        self.app = app

    def tearDown(self):
        self._ensure_unfrozen()

    def _approved_outbox_notice(
        self,
        *,
        sfx: str,
        people: int,
        urgency: str,
        safety_adjacent: bool = False,
        now: datetime,
    ) -> tuple[str, str]:
        space = f"space-p3-{sfx}"
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'triaged') "
                "RETURNING card_id",
                (T1,),
            )
            card_id = str(cur.fetchone()[0])
            for i in range(people):
                member = f"p3-{sfx}-{self._clock_day}-{i:03d}"
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, mirrored_at) "
                    "VALUES (%s, %s, %s, 'residence', %s, 'sis.housing', %s, %s) "
                    "ON CONFLICT DO NOTHING",
                    (
                        T1,
                        member,
                        space,
                        now - timedelta(days=30),
                        now - timedelta(hours=1),
                        now,
                    ),
                )
        drafted = assess_and_draft(
            self.conn,
            tenant_id=T1,
            card_id=card_id,
            entities=[space],
            owner_ref="ops-lead",
            urgency=urgency,
            safety_adjacent=safety_adjacent,
            now=now,
        )
        record_approval(
            self.conn,
            tenant_id=T1,
            notice_id=drafted["notice_id"],
            approver_ref="dean-rivera",
            reason=f"P3 witness approval for {sfx}",
        )
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, payload_ref, created_at) "
                "VALUES (%s, 'notice.dispatch', %s, %s) RETURNING outbox_id",
                (T1, json.dumps({"notice_id": drafted["notice_id"]}), now),
            )
            outbox_id = str(cur.fetchone()[0])
        return drafted["notice_id"], outbox_id

    # ── 1. Role-gated authorization ─────────────────────────────────────────

    def test_role_gated_authorization_and_zone_scope_under_spine_app(self):
        # Unauthorized roles & inactive seat are refused
        for actor in ("r-okafor", "shield-backup", "retired-approver", "nobody-seat"):
            with self.subTest(actor=actor):
                with self.assertRaises(se.SeriousEventUnauthorized):
                    se.activate_serious_event_mode(
                        self.app,
                        tenant_id=T1,
                        actor_ref=actor,
                        reason="Attempt by unauthorized seat",
                        now=self.now,
                        ttl_minutes=30,
                    )

        # Zoned-only approver (ops-lead) cannot activate campus-wide or wrong zone
        with self.assertRaises(se.SeriousEventUnauthorized):
            se.activate_serious_event_mode(
                self.app,
                tenant_id=T1,
                actor_ref="ops-lead",
                reason="Campus-wide attempt by zoned approver",
                now=self.now,
                ttl_minutes=30,
                scope_zone=None,
            )
        with self.assertRaises(se.SeriousEventUnauthorized):
            se.activate_serious_event_mode(
                self.app,
                tenant_id=T1,
                actor_ref="ops-lead",
                reason="Wrong-zone attempt by zoned approver",
                now=self.now,
                ttl_minutes=30,
                scope_zone="bldg-maple",
            )

        # Zoned-only approver CAN activate its granted zone (bldg-aspen)
        zoned_ep = se.activate_serious_event_mode(
            self.app,
            tenant_id=T1,
            actor_ref="ops-lead",
            reason="Water main rupture in Aspen Hall",
            now=self.now,
            ttl_minutes=30,
            scope_zone="bldg-aspen",
        )
        self.assertEqual(zoned_ep.scope_zone, "bldg-aspen")
        self.assertEqual(zoned_ep.activated_by, "ops-lead")

        # shield-officer (campus-wide) can stand down zoned mode and activate campus-wide
        se.stand_down_serious_event_mode(
            self.app,
            tenant_id=T1,
            mode_id=zoned_ep.mode_id,
            actor_ref="shield-officer",
            reason="Aspen Hall water shutoff verified",
            now=self.now + timedelta(minutes=5),
        )
        campus_ep = se.activate_serious_event_mode(
            self.app,
            tenant_id=T1,
            actor_ref="shield-officer",
            reason="Campus-wide severe storm warning",
            now=self.now + timedelta(minutes=6),
            ttl_minutes=45,
            scope_zone=None,
        )
        self.assertIsNone(campus_ep.scope_zone)
        self.assertEqual(campus_ep.activated_by, "shield-officer")

    # ── 2. Lifecycle, renewal chain, auto-expiry, causal bounds ─────────────

    def test_activate_renew_stand_down_and_auto_expiry_lifecycle(self):
        ep1 = se.activate_serious_event_mode(
            self.app,
            tenant_id=T1,
            actor_ref="dean-rivera",
            reason="Confirmed gas odor in North Quad",
            now=self.now,
            ttl_minutes=30,
        )
        self.assertEqual(ep1.expires_at, self.now + timedelta(minutes=30))
        self.assertEqual(
            se.active_serious_event_mode(self.app, tenant_id=T1, now=self.now).mode_id,
            ep1.mode_id,
        )
        # Overlapping activation while ep1 is live is refused
        with self.assertRaises(se.SeriousEventRefused):
            se.activate_serious_event_mode(
                self.app,
                tenant_id=T1,
                actor_ref="dean-rivera",
                reason="Duplicate activation attempt",
                now=self.now + timedelta(minutes=5),
                ttl_minutes=30,
            )
        # Backwards and zero-elapsed clock on renew are refused
        for bad_t in (self.now - timedelta(minutes=1), self.now):
            with self.subTest(bad_t=bad_t):
                with self.assertRaises(se.SeriousEventError):
                    se.renew_serious_event_mode(
                        self.app,
                        tenant_id=T1,
                        mode_id=ep1.mode_id,
                        actor_ref="dean-rivera",
                        reason="Non-advancing renewal",
                        now=bad_t,
                        ttl_minutes=30,
                    )
        # Explicit renewal links ep2 -> ep1 atomically
        t_renew = self.now + timedelta(minutes=20)
        ep2 = se.renew_serious_event_mode(
            self.app,
            tenant_id=T1,
            mode_id=ep1.mode_id,
            actor_ref="dean-rivera",
            reason="Utility crew needs 45 more minutes for shutoff",
            now=t_renew,
            ttl_minutes=45,
        )
        self.assertEqual(ep2.supersedes_mode_id, ep1.mode_id)
        self.assertEqual(ep2.expires_at, t_renew + timedelta(minutes=45))
        # Strict expiry at expires_at
        self.assertIsNone(
            se.active_serious_event_mode(self.app, tenant_id=T1, now=ep2.expires_at)
        )
        # Standing down an already-expired episode is refused
        with self.assertRaises(se.SeriousEventRefused):
            se.stand_down_serious_event_mode(
                self.app,
                tenant_id=T1,
                mode_id=ep2.mode_id,
                actor_ref="dean-rivera",
                reason="Too late stand-down",
                now=ep2.expires_at,
            )
        # New activation after ep2 expired automatically seals ep2 as 'expired'
        ep3 = se.activate_serious_event_mode(
            self.app,
            tenant_id=T1,
            actor_ref="dean-rivera",
            reason="Secondary shelter-in-place advisory",
            now=ep2.expires_at + timedelta(minutes=5),
            ttl_minutes=20,
        )
        history = se.list_serious_event_episodes(self.app, tenant_id=T1, limit=10)
        by_id = {ep.mode_id: ep for ep in history}
        self.assertEqual(by_id[ep1.mode_id].ended_reason, "renewed")
        self.assertEqual(by_id[ep2.mode_id].ended_reason, "expired")
        self.assertIsNone(by_id[ep2.mode_id].ended_by)
        self.assertEqual(by_id[ep2.mode_id].ended_at, ep2.expires_at)
        self.assertIsNone(by_id[ep3.mode_id].ended_at)

    # ── 3. Schema immutability triggers & CHECK constraints ─────────────────

    def test_schema_immutability_triggers_and_visibility_checks(self):
        ep = se.activate_serious_event_mode(
            self.app,
            tenant_id=T1,
            actor_ref="dean-rivera",
            reason="Immutability witness episode",
            now=self.now,
            ttl_minutes=30,
        )
        # Even as database owner, DELETE / TRUNCATE / rewrite of immutable columns are refused
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            with self.assertRaises(psycopg.errors.CheckViolation):
                cur.execute(
                    "DELETE FROM spine.serious_event_modes WHERE mode_id = %s",
                    (ep.mode_id,),
                )
            with self.assertRaises(psycopg.errors.CheckViolation):
                cur.execute("TRUNCATE spine.serious_event_modes")
            with self.assertRaises(psycopg.errors.CheckViolation):
                cur.execute(
                    "UPDATE spine.serious_event_modes SET reason = 'Tampered' "
                    "WHERE tenant_id = %s AND mode_id = %s",
                    (T1, ep.mode_id),
                )
            with self.assertRaises(psycopg.errors.CheckViolation):
                cur.execute(
                    "UPDATE spine.serious_event_modes SET ttl_minutes = 240 "
                    "WHERE tenant_id = %s AND mode_id = %s",
                    (T1, ep.mode_id),
                )
        # Stand down once, then verify re-ending is refused by trigger
        se.stand_down_serious_event_mode(
            self.app,
            tenant_id=T1,
            mode_id=ep.mode_id,
            actor_ref="dean-rivera",
            reason="All clear confirmed",
            now=self.now + timedelta(minutes=5),
        )
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            with self.assertRaises(psycopg.errors.CheckViolation):
                cur.execute(
                    "UPDATE spine.serious_event_modes SET ended_reason = 'expired', "
                    "ended_by = NULL, end_reason_text = NULL "
                    "WHERE tenant_id = %s AND mode_id = %s",
                    (T1, ep.mode_id),
                )
            # Bare SQL CHECKs refuse Braille-blank, variation-selector, bidi, split-regex 2-char, Khmer, and unbounded TTL
            for bad_reason in (
                "\u2800",
                "\ufe0f",
                "Real \u202e text",
                "Line1\nLine2",
                "\u2800\U000e0020",
                "\u3164\U000e0020",
                "\ufe0f\U0001bca0",
                "\u180b\U000e0020",
                "\u17b4",
                "\u17b5",
            ):
                with self.subTest(bad_reason=repr(bad_reason)):
                    with self.assertRaises(psycopg.errors.CheckViolation):
                        cur.execute(
                            "INSERT INTO spine.serious_event_modes "
                            "(tenant_id, activated_by, reason, activated_at, ttl_minutes, expires_at) "
                            "VALUES (%s, 'dean-rivera', %s, %s, 30, %s)",
                            (T1, bad_reason, self.now, self.now + timedelta(minutes=30)),
                        )
            with self.assertRaises(psycopg.errors.CheckViolation):
                cur.execute(
                    "INSERT INTO spine.serious_event_modes "
                    "(tenant_id, activated_by, reason, activated_at, ttl_minutes, expires_at) "
                    "VALUES (%s, 'dean-rivera', 'Unbounded TTL attempt', %s, 999, %s)",
                    (T1, self.now, self.now + timedelta(minutes=999)),
                )

    # ── 4. Cross-tenant FORCE RLS isolation ─────────────────────────────────

    def test_cross_tenant_isolation_under_spine_app_force_rls(self):
        ep = se.activate_serious_event_mode(
            self.app,
            tenant_id=T1,
            actor_ref="dean-rivera",
            reason="Tenant A serious event only",
            now=self.now,
            ttl_minutes=60,
        )
        app_b = self._app_conn(T2)
        self.assertIsNone(se.active_serious_event_mode(app_b, tenant_id=T2, now=self.now))
        self.assertEqual(se.list_serious_event_episodes(app_b, tenant_id=T2), [])
        # Asking Tenant B's session about Tenant A fails closed via assert_session_tenant
        with self.assertRaises(ValueError):
            se.active_serious_event_mode(app_b, tenant_id=T1, now=self.now)
        # Tenant A still sees its own active episode
        self.assertEqual(
            se.active_serious_event_mode(self.app, tenant_id=T1, now=self.now).mode_id,
            ep.mode_id,
        )

    # ── 5. End-to-end notify dispatch posture, prioritization, freeze & cap ─

    def test_dispatch_seam_elevates_urgent_keeps_ordinary_bounded_and_obeys_freeze_and_cap(self):
        ord1_id, _ = self._approved_outbox_notice(
            sfx="ord1", people=3, urgency="routine", now=self.now - timedelta(minutes=5)
        )
        ord2_id, _ = self._approved_outbox_notice(
            sfx="ord2", people=3, urgency="routine", now=self.now - timedelta(minutes=3)
        )
        urg1_id, _ = self._approved_outbox_notice(
            sfx="urg1", people=3, urgency="urgent", safety_adjacent=True, now=self.now - timedelta(minutes=1)
        )
        big1_id, _ = self._approved_outbox_notice(
            sfx="big1", people=151, urgency="critical", safety_adjacent=True, now=self.now
        )

        ep = se.activate_serious_event_mode(
            self.app,
            tenant_id=T1,
            actor_ref="dean-rivera",
            reason="Confirmed smoke in P3 Hall",
            now=self.now,
            ttl_minutes=60,
        )

        # Urgent notice receives serious-event posture + audit binding + immediate parallel channels
        urg_plan = dispatch.evaluate_serious_event_posture(
            self.app, tenant_id=T1, notice_id=urg1_id, now=self.now
        )
        self.assertTrue(urg_plan.mode_applied)
        self.assertEqual(urg_plan.lane, se.LANE_SERIOUS_EVENT)
        self.assertEqual(urg_plan.serious_event_mode_id, ep.mode_id)
        self.assertTrue(all(c.deferred_until is None and not c.refused for c in urg_plan.channels))

        # Ordinary routine notice stays quiet-hours held (until 07:00 EDT = 11:00 UTC) and staggered
        ord_plan = dispatch.evaluate_serious_event_posture(
            self.app, tenant_id=T1, notice_id=ord1_id, now=self.now
        )
        self.assertFalse(ord_plan.mode_applied)
        self.assertEqual(ord_plan.lane, se.LANE_ORDINARY)
        self.assertIsNone(ord_plan.serious_event_mode_id)
        sms_plan, email_plan = ord_plan.channels
        expected_morning = self.now.replace(hour=11, minute=0, second=0, microsecond=0)
        self.assertEqual(sms_plan.deferred_until.astimezone(timezone.utc), expected_morning)
        self.assertEqual(
            email_plan.deferred_until.astimezone(timezone.utc),
            expected_morning + timedelta(minutes=15),
        )

        # Ordinary notice cannot smuggle serious-event privileges
        with self.assertRaises(se.SeriousEventRefused):
            dispatch.evaluate_serious_event_posture(
                self.app,
                tenant_id=T1,
                notice_id=ord1_id,
                now=self.now,
                claim_serious_event=True,
            )

        # Outbox prioritization puts urgent ahead of older ordinary notices and caps ordinary per beat
        batch = dispatch.prioritize_pending_dispatches(
            self.app, tenant_id=T1, now=self.now, ordinary_max_per_beat=1
        )
        self.assertTrue(batch.mode_applied)
        self.assertEqual(batch.serious_event_mode_id, ep.mode_id)
        scheduled_ids = [it.notice_id for it in batch.scheduled]
        self.assertIn(urg1_id, scheduled_ids)
        self.assertLess(scheduled_ids.index(urg1_id), scheduled_ids.index(ord1_id))
        self.assertGreaterEqual(len(batch.deferred_ordinary), 1)
        self.assertIn(ord2_id, [it.notice_id for it in batch.deferred_ordinary])

        # E9.2 cap (150) is STILL enforced even on a critical notice during serious-event mode
        with self.assertRaisesRegex(se.SeriousEventRefused, "150"):
            dispatch.evaluate_serious_event_posture(
                self.app, tenant_id=T1, notice_id=big1_id, now=self.now
            )

        # Tenant send freeze (Gate 6) ALWAYS refuses even under active serious-event mode
        set_freeze(
            self.conn,
            actor_ref="dean-rivera",
            reason="Freeze witness during active serious event",
            frozen=True,
            tenant_id=T1,
        )
        with self.assertRaisesRegex(se.SeriousEventRefused, "freeze"):
            dispatch.evaluate_serious_event_posture(
                self.app, tenant_id=T1, notice_id=urg1_id, now=self.now
            )
        set_freeze(
            self.conn,
            actor_ref="dean-rivera",
            reason="Lift campus freeze witness",
            frozen=False,
            tenant_id=T1,
        )

        # Global send freeze (Gate 6) ALSO refuses even under active serious-event mode
        set_freeze(
            self.conn,
            actor_ref="dean-rivera",
            reason="Global freeze witness during active serious event",
            frozen=True,
            tenant_id=None,
        )
        with self.assertRaisesRegex(se.SeriousEventRefused, "GLOBAL"):
            dispatch.evaluate_serious_event_posture(
                self.app, tenant_id=T1, notice_id=urg1_id, now=self.now
            )
        set_freeze(
            self.conn,
            actor_ref="dean-rivera",
            reason="Lift global freeze witness",
            frozen=False,
            tenant_id=None,
        )

        # After stand-down, posture immediately reverts to normal mode
        se.stand_down_serious_event_mode(
            self.app,
            tenant_id=T1,
            mode_id=ep.mode_id,
            actor_ref="dean-rivera",
            reason="Incident resolved; returning to normal notify posture",
            now=self.now + timedelta(minutes=10),
        )
        post_plan = dispatch.evaluate_serious_event_posture(
            self.app,
            tenant_id=T1,
            notice_id=urg1_id,
            now=self.now + timedelta(minutes=10),
        )
        self.assertFalse(post_plan.mode_applied)
        self.assertIsNone(post_plan.serious_event_mode_id)

    # ── 6. Surgical cure witnesses: renewal caps, linear index, unapproved notice, existence oracle ─

    def test_renewal_chain_caps_and_linear_supersession_and_existence_oracle_under_spine_app(self):
        # Cure #6: unauthorized actor probing non-existent mode_id gets SeriousEventUnauthorized
        missing_mode = "00000000-0000-4000-8000-000000000999"
        for actor in ("r-okafor", "shield-backup", "retired-approver"):
            with self.subTest(oracle_actor=actor):
                with self.assertRaises(se.SeriousEventUnauthorized):
                    se.renew_serious_event_mode(
                        self.app,
                        tenant_id=T1,
                        mode_id=missing_mode,
                        actor_ref=actor,
                        reason="Unauthorized probe of missing mode",
                        now=self.now,
                        ttl_minutes=30,
                    )
                with self.assertRaises(se.SeriousEventUnauthorized):
                    se.stand_down_serious_event_mode(
                        self.app,
                        tenant_id=T1,
                        mode_id=missing_mode,
                        actor_ref=actor,
                        reason="Unauthorized probe of missing mode",
                        now=self.now,
                    )

        # Cure #4: enforce MAX_RENEWALS_PER_CHAIN = 3 (4th renewal refused)
        cur_ep = se.activate_serious_event_mode(
            self.app,
            tenant_id=T1,
            actor_ref="dean-rivera",
            reason="Initial chain episode",
            now=self.now,
            ttl_minutes=60,
        )
        root_ep_id = cur_ep.mode_id
        for idx in range(1, se.MAX_RENEWALS_PER_CHAIN + 1):
            cur_ep = se.renew_serious_event_mode(
                self.app,
                tenant_id=T1,
                mode_id=cur_ep.mode_id,
                actor_ref="dean-rivera",
                reason=f"Lawful renewal #{idx}",
                now=self.now + timedelta(minutes=10 * idx),
                ttl_minutes=60,
            )
        with self.assertRaisesRegex(se.SeriousEventRefused, "renewal chain"):
            se.renew_serious_event_mode(
                self.app,
                tenant_id=T1,
                mode_id=cur_ep.mode_id,
                actor_ref="dean-rivera",
                reason="Excess renewal #4 must fail",
                now=self.now + timedelta(minutes=10 * (se.MAX_RENEWALS_PER_CHAIN + 1)),
                ttl_minutes=60,
            )

        # Stand down the 4-episode chain, then verify linear supersession unique index refuses forks
        se.stand_down_serious_event_mode(
            self.app,
            tenant_id=T1,
            mode_id=cur_ep.mode_id,
            actor_ref="dean-rivera",
            reason="End chain before fork probe",
            now=self.now + timedelta(minutes=45),
        )
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            with self.assertRaises(psycopg.errors.UniqueViolation):
                cur.execute(
                    "INSERT INTO spine.serious_event_modes "
                    "(tenant_id, activated_by, reason, activated_at, ttl_minutes, "
                    " expires_at, supersedes_mode_id) "
                    "VALUES (%s, 'dean-rivera', 'Fork attempt', %s, 30, %s, %s)",
                    (
                        T1,
                        self.now + timedelta(minutes=50),
                        self.now + timedelta(minutes=80),
                        root_ep_id,
                    ),
                )

        # Cure #4: cumulative chain duration ceiling (> MAX_CHAIN_DURATION_MINUTES) refused
        long_root = se.activate_serious_event_mode(
            self.app,
            tenant_id=T1,
            actor_ref="dean-rivera",
            reason="Long chain root episode",
            now=self.now + timedelta(hours=2),
            ttl_minutes=240,
        )
        long_r1 = se.renew_serious_event_mode(
            self.app,
            tenant_id=T1,
            mode_id=long_root.mode_id,
            actor_ref="dean-rivera",
            reason="First 240m extension reaches 470m total",
            now=self.now + timedelta(hours=2, minutes=230),
            ttl_minutes=240,
        )
        with self.assertRaisesRegex(se.SeriousEventRefused, "cumulative"):
            se.renew_serious_event_mode(
                self.app,
                tenant_id=T1,
                mode_id=long_r1.mode_id,
                actor_ref="dean-rivera",
                reason="Would exceed 480m cumulative chain cap",
                now=self.now + timedelta(hours=2, minutes=260),
                ttl_minutes=240,
            )

        # Cure #3: unapproved draft notice fails closed in evaluate_serious_event_posture
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'triaged') "
                "RETURNING card_id",
                (T1,),
            )
            card_id = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, mirrored_at) "
                "VALUES (%s, %s, 'space-p3-ord1', 'residence', %s, 'sis.housing', %s, %s) "
                "ON CONFLICT DO NOTHING",
                (
                    T1,
                    f"p3-unapproved-{self._clock_day}",
                    self.now - timedelta(days=30),
                    self.now - timedelta(hours=1),
                    self.now,
                ),
            )
        unapproved = assess_and_draft(
            self.conn,
            tenant_id=T1,
            card_id=card_id,
            entities=["space-p3-ord1"],
            owner_ref="ops-lead",
            urgency="urgent",
            safety_adjacent=True,
            now=self.now,
        )
        with self.assertRaisesRegex(se.SeriousEventRefused, "approval"):
            dispatch.evaluate_serious_event_posture(
                self.app,
                tenant_id=T1,
                notice_id=unapproved["notice_id"],
                now=self.now + timedelta(hours=2, minutes=235),
            )


if __name__ == "__main__":
    unittest.main()
