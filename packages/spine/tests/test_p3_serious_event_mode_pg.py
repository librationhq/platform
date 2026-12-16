"""Phase 3 [P1] Notify Channel Serious-Event Mode — end-to-end live PG18 suite.

Runs under the unprivileged runtime role `spine_app` (NOSUPERUSER, NOBYPASSRLS,
FORCE RLS) against migrations 0001..0154.

Covers:
  1. Role-gated authorization (`roles.holds`: campus-wide `approver` admitted;
     zoned-only `approver` scoped strictly to its zone; `shield_officer`,
     `shield_backup`, dual-roled shield seats, `on_call`, inactive seats, and
     unknown handles refused per Founder Ruling 140).
  2. Full lifecycle (activate -> active window -> renew with audit chain ->
     early stand-down -> auto-expiry at `expires_at` -> re-activation after
     expiry), causal timestamp discipline, no silent overwrites.
  3. Schema immutability (0154 ENABLE ALWAYS row + TRUNCATE triggers refuse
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
import os
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.console.posture import read_serious_event_posture  # noqa: E402
from packages.spine.notify import dispatch, send, serious_event as se  # noqa: E402
from packages.spine.notify.compose import (  # noqa: E402
    artifact_hash,
    record_approval,
    rendering_artifact,
)
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.freeze import set_freeze  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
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
            for bldg, label in (
                ("bldg-aspen", "Aspen Hall (P3)"),
                ("bldg-cedar", "Cedar Library (P3)"),
            ):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s, %s, %s, %s, 'building', %s, 'asserted_fact', "
                    "'{\"source_document\":\"plan.pdf\"}') ON CONFLICT DO NOTHING",
                    (T1, RELEASE, cls.ontology, bldg, label),
                )
            for sfx in (
                "ord1", "ord2", "ord3", "urg1", "big1", "f5", "q38", "r1",
                "aspen-ord1", "aspen-ord2", "aspen-ord3", "aspen-urg",
                "cedar-ord1", "cedar-urg", "hyp-space", "d4", "d5", "d6",
                "g6-s1", "g6-s2", "g6-2h", "g6-o1", "g6-o2", "g6-o3",
                "g6-o4", "g6-2ho1", "g6-2ho2",
            ):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s, %s, %s, %s, 'space', %s, 'asserted_fact', "
                    "'{\"source_document\":\"plan.pdf\"}') ON CONFLICT DO NOTHING",
                    (T1, RELEASE, cls.ontology, f"space-p3-{sfx}", f"P3 Hall {sfx}"),
                )
            for parent_bldg, child_space in (
                ("bldg-aspen", "space-p3-aspen-ord1"),
                ("bldg-aspen", "space-p3-aspen-ord2"),
                ("bldg-aspen", "space-p3-aspen-ord3"),
                ("bldg-aspen", "space-p3-aspen-urg"),
                ("bldg-cedar", "space-p3-cedar-ord1"),
                ("bldg-cedar", "space-p3-cedar-urg"),
            ):
                cur.execute(
                    "INSERT INTO spine.graph_edges (tenant_id, release_id, "
                    "ontology_release, edge_type, src_node, dst_node, "
                    "epistemic_class, provenance, attrs) VALUES "
                    "(%s, %s, %s, 'contains', %s, %s, 'asserted_fact', "
                    "'{\"source_document\":\"plan.pdf\"}', '{}'::jsonb) "
                    "ON CONFLICT DO NOTHING",
                    (T1, RELEASE, cls.ontology, parent_bldg, child_space),
                )
            # Gate 5 epistemic quarantine witness edge: a `hypothesis` containment
            # link from bldg-aspen to an unrelated asserted space MUST NEVER be
            # traversed by serious_event spatial resolution (graph.edges hides it).
            cur.execute(
                "INSERT INTO spine.graph_edges (tenant_id, release_id, "
                "ontology_release, edge_type, src_node, dst_node, "
                "epistemic_class, provenance, attrs, "
                "method_model, confidence, expiry) VALUES "
                "(%s, %s, %s, 'contains', 'bldg-aspen', 'space-p3-hyp-space', "
                "'hypothesis', '{\"source_document\":\"conjecture.pdf\"}', '{}'::jsonb, "
                "'fictional-conjecture-v0', 0.4, '2026-12-31T00:00:00Z'::timestamptz) "
                "ON CONFLICT DO NOTHING",
                (T1, RELEASE, cls.ontology),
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
            # Dual-roled seat on T2 (which has no pre-seeded shield_officer slot
            # competing with 0137's operator_roles_one_shield_seat_each) holding
            # BOTH approver and shield_officer — must STILL be refused by Ruling 140.
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T2,))
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, "
                "password_hash, active) VALUES (%s, 'dual-shield-approver', "
                "'Dual Shield Approver (fictional)', crypt('meridian-sandbox', gen_salt('bf')), "
                "true) ON CONFLICT (tenant_id, handle) DO UPDATE SET active = true",
                (T2,),
            )
            for dual_role in ("approver", "shield_officer"):
                cur.execute(
                    "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) "
                    "VALUES (%s, 'dual-shield-approver', %s, NULL, 'fixture:p3') "
                    "ON CONFLICT (tenant_id, handle, role, zone) DO NOTHING",
                    (T2, dual_role),
                )
            # Active campus-wide approver on T2 for cross-campus D9 probes
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, "
                "password_hash, active) VALUES (%s, 't2-approver', "
                "'T2 Approver (fictional)', crypt('meridian-sandbox', gen_salt('bf')), "
                "true) ON CONFLICT (tenant_id, handle) DO UPDATE SET active = true",
                (T2,),
            )
            cur.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) "
                "VALUES (%s, 't2-approver', 'approver', NULL, 'fixture:p3') "
                "ON CONFLICT (tenant_id, handle, role, zone) DO NOTHING",
                (T2,),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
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
        # Expire any prior open episodes for T1 cleanly before this test's clock
        app = self._app_conn(T1)
        now = self._next_now()
        se.expire_serious_event_modes(app, tenant_id=T1, now=now)
        for live in se.active_serious_event_modes(app, tenant_id=T1, now=now):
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
        with_case_token: bool = True,
        seed_contacts: bool = True,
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
                if seed_contacts:
                    cur.execute(
                        "INSERT INTO spine.member_contacts "
                        "(tenant_id, member_ref, channel, endpoint, opted_out, source, as_of, mirrored_at) "
                        "VALUES (%s, %s, 'sms', %s, false, 'sis.housing', %s, %s), "
                        "       (%s, %s, 'email', %s, false, 'sis.housing', %s, %s) "
                        "ON CONFLICT DO NOTHING",
                        (
                            T1,
                            member,
                            f"+1201555{100 + (i % 100):04d}",
                            now - timedelta(hours=1),
                            now,
                            T1,
                            member,
                            f"{member}@example.edu",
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
        approved = record_approval(
            self.conn,
            tenant_id=T1,
            notice_id=drafted["notice_id"],
            approver_ref="dean-rivera",
            reason=f"P3 witness approval for {sfx}",
        )
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            if with_case_token:
                cur.execute(
                    "INSERT INTO spine.approval_tokens "
                    "(tenant_id, approval_id, kind, digest, policy) "
                    "VALUES (%s, %s, 'case', decode('00', 'hex'), NULL)",
                    (T1, approved),
                )
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, payload_ref, created_at) "
                "VALUES (%s, 'notice.dispatch', %s, %s) RETURNING outbox_id",
                (T1, json.dumps({"notice_id": drafted["notice_id"]}), now),
            )
            outbox_id = str(cur.fetchone()[0])
        return drafted["notice_id"], outbox_id

    # ── 1. Role-gated authorization ─────────────────────────────────────────

    def test_role_gated_authorization_and_zone_scope_under_spine_app(self):
        # F2 (Ruling 140): unauthorized roles, shield_officer, shield_backup,
        # inactive seat, and unknown handles are ALL refused on T1
        for actor in (
            "r-okafor",
            "shield-officer",
            "shield-backup",
            "retired-approver",
            "nobody-seat",
        ):
            for scope in (None, "bldg-aspen"):
                with self.subTest(actor=actor, scope=scope):
                    with self.assertRaises(se.SeriousEventUnauthorized):
                        se.activate_serious_event_mode(
                            self.app,
                            tenant_id=T1,
                            actor_ref=actor,
                            reason="Attempt by unauthorized or shield seat",
                            now=self.now,
                            ttl_minutes=30,
                            scope_zone=scope,
                        )

        # Dual-roled seat on T2 holding BOTH approver and shield_officer is STILL refused
        app_t2 = self._app_conn(T2)
        with app_t2.cursor() as cur:
            cur.execute(
                "SELECT role FROM spine.operator_roles "
                "WHERE tenant_id = %s AND handle = 'dual-shield-approver' ORDER BY role",
                (T2,),
            )
            self.assertEqual([r[0] for r in cur.fetchall()], ["approver", "shield_officer"])
        for scope in (None, "bldg-aspen"):
            with self.subTest(dual_shield_t2_scope=scope):
                with self.assertRaisesRegex(se.SeriousEventUnauthorized, "Ruling 140"):
                    se.activate_serious_event_mode(
                        app_t2,
                        tenant_id=T2,
                        actor_ref="dual-shield-approver",
                        reason="Dual-roled shield+approver must be refused by Ruling 140",
                        now=self.now,
                        ttl_minutes=30,
                        scope_zone=scope,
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

        # F2 (Ruling 140): shield-officer and shield-backup are ALSO refused on renew and stand-down
        for shield_actor in ("shield-officer", "shield-backup"):
            with self.subTest(shield_actor=shield_actor):
                with self.assertRaises(se.SeriousEventUnauthorized):
                    se.renew_serious_event_mode(
                        self.app,
                        tenant_id=T1,
                        mode_id=zoned_ep.mode_id,
                        actor_ref=shield_actor,
                        reason="Shield seat must not renew serious-event mode",
                        now=self.now + timedelta(minutes=5),
                        ttl_minutes=30,
                    )
                with self.assertRaises(se.SeriousEventUnauthorized):
                    se.stand_down_serious_event_mode(
                        self.app,
                        tenant_id=T1,
                        mode_id=zoned_ep.mode_id,
                        actor_ref=shield_actor,
                        reason="Shield seat must not stand down serious-event mode",
                        now=self.now + timedelta(minutes=5),
                    )

        # Campus-wide approver (dean-rivera) CAN stand down zoned mode and activate campus-wide
        se.stand_down_serious_event_mode(
            self.app,
            tenant_id=T1,
            mode_id=zoned_ep.mode_id,
            actor_ref="dean-rivera",
            reason="Aspen Hall water shutoff verified",
            now=self.now + timedelta(minutes=5),
        )
        campus_ep = se.activate_serious_event_mode(
            self.app,
            tenant_id=T1,
            actor_ref="dean-rivera",
            reason="Campus-wide severe storm warning",
            now=self.now + timedelta(minutes=6),
            ttl_minutes=45,
            scope_zone=None,
        )
        self.assertIsNone(campus_ep.scope_zone)
        self.assertEqual(campus_ep.activated_by, "dean-rivera")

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
                        self.now + timedelta(minutes=10),
                        self.now + timedelta(minutes=40),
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

    # ── 7. F3: Per-scope uniqueness, multi-zone concurrency, campus precedence & zoned throttling ─

    def test_f3_multi_zone_simultaneous_activation_campus_precedence_and_zoned_throttling(self):
        # Distinct zones and campus-wide mode can ALL be live simultaneously
        ep_aspen = se.activate_serious_event_mode(
            self.app,
            tenant_id=T1,
            actor_ref="ops-lead",
            reason="Aspen Hall electrical fault",
            now=self.now,
            ttl_minutes=60,
            scope_zone="bldg-aspen",
        )
        ep_maple = se.activate_serious_event_mode(
            self.app,
            tenant_id=T1,
            actor_ref="dean-rivera",
            reason="Maple Hall steam line leak",
            now=self.now + timedelta(minutes=1),
            ttl_minutes=60,
            scope_zone="bldg-maple",
        )
        # Duplicate live episode for SAME zone is still refused
        with self.assertRaises(se.SeriousEventRefused):
            se.activate_serious_event_mode(
                self.app,
                tenant_id=T1,
                actor_ref="dean-rivera",
                reason="Duplicate Aspen Hall activation",
                now=self.now + timedelta(minutes=2),
                ttl_minutes=30,
                scope_zone="bldg-aspen",
            )
        # Campus-wide activation alongside live zoned episodes succeeds and takes precedence
        ep_campus = se.activate_serious_event_mode(
            self.app,
            tenant_id=T1,
            actor_ref="dean-rivera",
            reason="Campus-wide severe weather escalation",
            now=self.now + timedelta(minutes=3),
            ttl_minutes=60,
            scope_zone=None,
        )
        self.assertEqual(
            se.active_serious_event_mode(
                self.app, tenant_id=T1, now=self.now + timedelta(minutes=4), scope_zone="bldg-aspen"
            ).mode_id,
            ep_campus.mode_id,
        )
        # Stand down campus-wide and maple; only bldg-aspen remains live
        se.stand_down_serious_event_mode(
            self.app,
            tenant_id=T1,
            mode_id=ep_campus.mode_id,
            actor_ref="dean-rivera",
            reason="Storm cleared campus-wide",
            now=self.now + timedelta(minutes=5),
        )
        se.stand_down_serious_event_mode(
            self.app,
            tenant_id=T1,
            mode_id=ep_maple.mode_id,
            actor_ref="dean-rivera",
            reason="Maple steam shut off",
            now=self.now + timedelta(minutes=5),
        )
        self.assertEqual(
            se.active_serious_event_mode(
                self.app, tenant_id=T1, now=self.now + timedelta(minutes=6), scope_zone="bldg-aspen"
            ).mode_id,
            ep_aspen.mode_id,
        )
        self.assertIsNone(
            se.active_serious_event_mode(
                self.app, tenant_id=T1, now=self.now + timedelta(minutes=6), scope_zone="bldg-maple"
            )
        )

        # Unrelated-zone ordinary notices must NOT be throttled by Aspen's zoned episode
        ord_aspen_1, _ = self._approved_outbox_notice(
            sfx="ord1", people=2, urgency="routine", now=self.now + timedelta(minutes=1)
        )
        ord_aspen_2, _ = self._approved_outbox_notice(
            sfx="ord2", people=2, urgency="routine", now=self.now + timedelta(minutes=2)
        )
        ord_maple_1, _ = self._approved_outbox_notice(
            sfx="ord3", people=2, urgency="routine", now=self.now + timedelta(minutes=3)
        )
        urg_aspen, _ = self._approved_outbox_notice(
            sfx="urg1", people=2, urgency="urgent", safety_adjacent=True, now=self.now + timedelta(minutes=4)
        )
        batch = dispatch.prioritize_pending_dispatches(
            self.app,
            tenant_id=T1,
            now=self.now + timedelta(minutes=6),
            ordinary_max_per_beat=1,
            notice_zones={
                ord_aspen_1: "bldg-aspen",
                ord_aspen_2: "bldg-aspen",
                ord_maple_1: "bldg-maple",
                urg_aspen: "bldg-aspen",
            },
        )
        scheduled_ids = [it.notice_id for it in batch.scheduled]
        deferred_ids = [it.notice_id for it in batch.deferred_ordinary]
        self.assertEqual(scheduled_ids[0], urg_aspen)
        self.assertIn(ord_aspen_1, scheduled_ids)
        self.assertIn(ord_maple_1, scheduled_ids)  # Unrelated zone NOT throttled!
        self.assertIn(ord_aspen_2, deferred_ids)
        self.assertNotIn(ord_maple_1, deferred_ids)

    # ── 8. F6: Migration 0154 schema audit witnesses under spine_app ────────

    def test_f6_schema_guards_refuse_forged_pre_ended_rows_bad_end_times_and_invalid_supersession(self):
        # 1. Forged pre-ended historical row on INSERT is refused under spine_app
        with self.app.cursor() as cur:
            with self.assertRaises(psycopg.errors.CheckViolation):
                cur.execute(
                    "INSERT INTO spine.serious_event_modes "
                    "(tenant_id, activated_by, reason, activated_at, ttl_minutes, "
                    " expires_at, ended_at, ended_reason, ended_by, end_reason_text) "
                    "VALUES (%s, 'dean-rivera', 'Forged history', %s, 30, %s, %s, "
                    "        'stood_down', 'dean-rivera', 'Forged stand-down')",
                    (
                        T1,
                        self.now,
                        self.now + timedelta(minutes=30),
                        self.now + timedelta(minutes=10),
                    ),
                )
            with self.assertRaises(psycopg.errors.CheckViolation):
                cur.execute(
                    "INSERT INTO spine.serious_event_modes "
                    "(tenant_id, activated_by, reason, activated_at, ttl_minutes, "
                    " expires_at, ended_at, ended_reason) "
                    "VALUES (%s, 'dean-rivera', 'Forged expired history', %s, 30, %s, %s, 'expired')",
                    (
                        T1,
                        self.now,
                        self.now + timedelta(minutes=30),
                        self.now + timedelta(minutes=30),
                    ),
                )

        # 1b. Defense-in-Depth Note 1: raw SQL INSERT/UPDATE by shield seats is refused by 0154 trigger
        with self.app.cursor() as cur:
            for shield_seat in ("shield-officer", "shield-backup"):
                with self.subTest(raw_sql_shield_insert=shield_seat):
                    with self.assertRaises(psycopg.errors.CheckViolation):
                        cur.execute(
                            "INSERT INTO spine.serious_event_modes "
                            "(tenant_id, activated_by, reason, activated_at, ttl_minutes, expires_at) "
                            "VALUES (%s, %s, 'Raw SQL shield insert attempt', %s, 30, %s)",
                            (T1, shield_seat, self.now, self.now + timedelta(minutes=30)),
                        )

        # 2. ended_reason='expired' with ended_at != expires_at, and 'stood_down'/'renewed' with ended_at >= expires_at
        live_ep = se.activate_serious_event_mode(
            self.app,
            tenant_id=T1,
            actor_ref="dean-rivera",
            reason="End timestamp audit witness",
            now=self.now,
            ttl_minutes=30,
            scope_zone="bldg-aspen",
        )
        with self.app.cursor() as cur:
            # Defense-in-Depth Note 1: raw SQL UPDATE ending an episode as shield-backup is refused by 0154 trigger
            with self.assertRaises(psycopg.errors.CheckViolation):
                cur.execute(
                    "UPDATE spine.serious_event_modes "
                    "SET ended_at = %s, ended_reason = 'stood_down', "
                    "    ended_by = 'shield-backup', end_reason_text = 'Raw SQL shield stand-down' "
                    "WHERE tenant_id = %s AND mode_id = %s",
                    (self.now + timedelta(minutes=5), T1, live_ep.mode_id),
                )
            with self.assertRaises(psycopg.errors.CheckViolation):
                cur.execute(
                    "UPDATE spine.serious_event_modes "
                    "SET ended_at = %s, ended_reason = 'expired', ended_by = NULL, end_reason_text = NULL "
                    "WHERE tenant_id = %s AND mode_id = %s",
                    (self.now + timedelta(minutes=10), T1, live_ep.mode_id),
                )
            for bad_reason in ("stood_down", "renewed"):
                for bad_offset in (30, 35):
                    with self.subTest(bad_reason=bad_reason, bad_offset=bad_offset):
                        with self.assertRaises(psycopg.errors.CheckViolation):
                            cur.execute(
                                "UPDATE spine.serious_event_modes "
                                "SET ended_at = %s, ended_reason = %s, "
                                "    ended_by = 'dean-rivera', end_reason_text = 'Out-of-bounds end' "
                                "WHERE tenant_id = %s AND mode_id = %s",
                                (
                                    self.now + timedelta(minutes=bad_offset),
                                    bad_reason,
                                    T1,
                                    live_ep.mode_id,
                                ),
                            )

            # 3. supersedes_mode_id targeting a still-live episode -> refused
            with self.assertRaises(psycopg.errors.CheckViolation):
                cur.execute(
                    "INSERT INTO spine.serious_event_modes "
                    "(tenant_id, activated_by, reason, scope_zone, activated_at, "
                    " ttl_minutes, expires_at, supersedes_mode_id) "
                    "VALUES (%s, 'dean-rivera', 'Bad supersede live', 'bldg-aspen', %s, 30, %s, %s)",
                    (
                        T1,
                        self.now + timedelta(minutes=5),
                        self.now + timedelta(minutes=35),
                        live_ep.mode_id,
                    ),
                )

        # 4. supersedes_mode_id targeting a 'stood_down' episode -> refused
        se.stand_down_serious_event_mode(
            self.app,
            tenant_id=T1,
            mode_id=live_ep.mode_id,
            actor_ref="dean-rivera",
            reason="Stand down before supersede probe",
            now=self.now + timedelta(minutes=5),
        )
        with self.app.cursor() as cur:
            with self.assertRaises(psycopg.errors.CheckViolation):
                cur.execute(
                    "INSERT INTO spine.serious_event_modes "
                    "(tenant_id, activated_by, reason, scope_zone, activated_at, "
                    " ttl_minutes, expires_at, supersedes_mode_id) "
                    "VALUES (%s, 'dean-rivera', 'Bad supersede stood_down', 'bldg-aspen', %s, 30, %s, %s)",
                    (
                        T1,
                        self.now + timedelta(minutes=6),
                        self.now + timedelta(minutes=36),
                        live_ep.mode_id,
                    ),
                )

        # 5. supersedes_mode_id targeting a 'renewed' episode in a DIFFERENT scope_zone -> refused
        aspen_r0 = se.activate_serious_event_mode(
            self.app,
            tenant_id=T1,
            actor_ref="dean-rivera",
            reason="Aspen renewal parent",
            now=self.now + timedelta(minutes=10),
            ttl_minutes=30,
            scope_zone="bldg-aspen",
        )
        with self.app.cursor() as cur:
            cur.execute(
                "UPDATE spine.serious_event_modes "
                "SET ended_at = %s, ended_reason = 'renewed', "
                "    ended_by = 'dean-rivera', end_reason_text = 'Preparing cross-scope probe' "
                "WHERE tenant_id = %s AND mode_id = %s",
                (self.now + timedelta(minutes=15), T1, aspen_r0.mode_id),
            )
            for wrong_zone in ("bldg-maple", None):
                with self.subTest(wrong_zone=wrong_zone):
                    with self.assertRaises(psycopg.errors.CheckViolation):
                        cur.execute(
                            "INSERT INTO spine.serious_event_modes "
                            "(tenant_id, activated_by, reason, scope_zone, activated_at, "
                            " ttl_minutes, expires_at, supersedes_mode_id) "
                            "VALUES (%s, 'dean-rivera', 'Cross-scope supersede', %s, %s, 30, %s, %s)",
                            (
                                T1,
                                wrong_zone,
                                self.now + timedelta(minutes=15),
                                self.now + timedelta(minutes=45),
                                aspen_r0.mode_id,
                            ),
                        )

    # ── 9. F5: All 4 dispatch fence bypasses + real member consent + uppercase UUIDs ─

    def test_f5_dispatch_fence_enforces_state_expiry_revoked_tokens_snapshot_drift_consent_and_uppercase_uuids(self):
        se.activate_serious_event_mode(
            self.app,
            tenant_id=T1,
            actor_ref="dean-rivera",
            reason="F5 dispatch fence audit",
            now=self.now,
            ttl_minutes=60,
        )

        # Bypass 1: terminal / notice_resolved n.state refused
        n_res, _ = self._approved_outbox_notice(
            sfx="f5", people=1, urgency="urgent", safety_adjacent=True, now=self.now
        )
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "UPDATE spine.notices SET state = 'notice_resolved' "
                "WHERE tenant_id = %s AND notice_id = %s",
                (T1, n_res),
            )
        with self.assertRaisesRegex(se.SeriousEventRefused, "notice_resolved"):
            dispatch.evaluate_serious_event_posture(
                self.app, tenant_id=T1, notice_id=n_res, now=self.now
            )

        # Bypass 2: expired n.expiry <= now() refused (ARC-δ / #483)
        n_exp, _ = self._approved_outbox_notice(
            sfx="f5", people=1, urgency="urgent", safety_adjacent=True, now=self.now
        )
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "UPDATE spine.notices SET expiry = %s WHERE tenant_id = %s AND notice_id = %s",
                (self.now - timedelta(minutes=1), T1, n_exp),
            )
        with self.assertRaisesRegex(se.SeriousEventRefused, "EXPIRED"):
            dispatch.evaluate_serious_event_posture(
                self.app, tenant_id=T1, notice_id=n_exp, now=self.now
            )

        # Bypass 3a & D2: real production-approved notice (zero approval_tokens rows)
        # ADMITS in evaluate_serious_event_posture (mirroring verify_hold_epoch)!
        n_notok, _ = self._approved_outbox_notice(
            sfx="f5", people=1, urgency="urgent", safety_adjacent=True, now=self.now,
            with_case_token=False,
        )
        notok_plan = dispatch.evaluate_serious_event_posture(
            self.app, tenant_id=T1, notice_id=n_notok, now=self.now
        )
        self.assertTrue(notok_plan.mode_applied)

        # Bypass 3b & R2-1: revoked 'case' token refused EVEN WHEN an 'addition_policy' token is live
        n_rev, _ = self._approved_outbox_notice(
            sfx="f5", people=1, urgency="urgent", safety_adjacent=True, now=self.now
        )
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT approval_id FROM spine.notices WHERE tenant_id = %s AND notice_id = %s",
                (T1, n_rev),
            )
            rev_approval_id = cur.fetchone()[0]
            cur.execute(
                "UPDATE spine.approval_tokens SET revoked_at = %s "
                "WHERE tenant_id = %s AND approval_id = %s AND kind = 'case'",
                (self.now, T1, rev_approval_id),
            )
            cur.execute(
                "INSERT INTO spine.approval_tokens "
                "(tenant_id, approval_id, kind, digest, policy) "
                "VALUES (%s, %s, 'addition_policy', decode('01', 'hex'), '{\"max_additions\": 5}'::jsonb)",
                (T1, rev_approval_id),
            )
        with self.assertRaisesRegex(se.SeriousEventRefused, "case"):
            dispatch.evaluate_serious_event_posture(
                self.app, tenant_id=T1, notice_id=n_rev, now=self.now
            )

        # Bypass 4: newest audience snapshot drift > E9.2 cap (150) refused
        n_drift, _ = self._approved_outbox_notice(
            sfx="f5", people=2, urgency="critical", safety_adjacent=True, now=self.now
        )
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT card_id FROM spine.notices WHERE tenant_id = %s AND notice_id = %s",
                (T1, n_drift),
            )
            drift_card = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.impact_snapshots "
                "(tenant_id, card_id, graph_release_ref, criteria_version, "
                " memberships_digest, threshold_versions, "
                " recipient_count, inclusion_traces, harm_correction, created_at) "
                "VALUES (%s, %s, %s, 'v1', decode('00', 'hex'), '{}'::jsonb, "
                "        165, '[]'::jsonb, false, "
                "        (SELECT max(created_at) + interval '10 seconds' "
                "         FROM spine.impact_snapshots "
                "         WHERE tenant_id = %s AND card_id = %s))",
                (T1, drift_card, RELEASE, T1, drift_card),
            )
        with self.assertRaisesRegex(se.SeriousEventRefused, "150"):
            dispatch.evaluate_serious_event_posture(
                self.app, tenant_id=T1, notice_id=n_drift, now=self.now + timedelta(seconds=15)
            )

        # Real member consent reads (Q-38 vs ordinary STOP + R2-3 single-channel SMS STOP while email active)
        member_opt = f"p3-q38-{self._clock_day}-000"
        member_sms_only_stop = f"p3-smsstop-{self._clock_day}-000"
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.member_contacts "
                "(tenant_id, member_ref, channel, endpoint, opted_out, "
                " source, as_of, mirrored_at) "
                "VALUES (%s, %s, 'sms', '+12015550141', true, 'sis.housing', %s, %s), "
                "       (%s, %s, 'email', 'opted-out@example.edu', true, 'sis.housing', %s, %s), "
                "       (%s, %s, 'sms', '+12015550142', true, 'sis.housing', %s, %s), "
                "       (%s, %s, 'email', 'active-email@example.edu', false, 'sis.housing', %s, %s)",
                (
                    T1, member_opt, self.now, self.now,
                    T1, member_opt, self.now, self.now,
                    T1, member_sms_only_stop, self.now, self.now,
                    T1, member_sms_only_stop, self.now, self.now,
                ),
            )
            # #3227: member_sms_only_stop must be in the notice's signed audience
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, mirrored_at) "
                "VALUES (%s, %s, 'space-p3-q38', 'residence', %s, 'sis.housing', %s, %s) "
                "ON CONFLICT DO NOTHING",
                (
                    T1,
                    member_sms_only_stop,
                    self.now - timedelta(days=30),
                    self.now - timedelta(hours=1),
                    self.now,
                ),
            )
        n_ord_stop, _ = self._approved_outbox_notice(
            sfx="q38", people=1, urgency="routine", safety_adjacent=False, now=self.now,
            seed_contacts=False,
        )
        ord_stop_plan = dispatch.evaluate_serious_event_posture(
            self.app, tenant_id=T1, notice_id=n_ord_stop, now=self.now, member_ref=member_opt
        )
        self.assertTrue(ord_stop_plan.consent_suppressed)
        self.assertFalse(ord_stop_plan.stop_override_granted)
        self.assertTrue(all(c.refused for c in ord_stop_plan.channels))

        # R2-3: single-channel SMS STOP while email is active -> SMS refused, email kept!
        partial_stop_plan = dispatch.evaluate_serious_event_posture(
            self.app,
            tenant_id=T1,
            notice_id=n_ord_stop,
            now=self.now,
            member_ref=member_sms_only_stop,
        )
        partial_by_ch = {c.channel: c for c in partial_stop_plan.channels}
        self.assertTrue(partial_stop_plan.consent_suppressed)
        self.assertFalse(partial_stop_plan.stop_override_granted)
        self.assertTrue(partial_by_ch["sms"].refused)
        self.assertFalse(partial_by_ch["email"].refused)

        n_urg_stop, _ = self._approved_outbox_notice(
            sfx="q38", people=1, urgency="critical", safety_adjacent=True, now=self.now,
            seed_contacts=False,
        )
        urg_stop_plan = dispatch.evaluate_serious_event_posture(
            self.app, tenant_id=T1, notice_id=n_urg_stop, now=self.now, member_ref=member_opt
        )
        self.assertFalse(urg_stop_plan.consent_suppressed)
        self.assertTrue(urg_stop_plan.stop_override_granted)
        self.assertTrue(urg_stop_plan.mode_applied)
        self.assertTrue(all(not c.refused and c.deferred_until is None for c in urg_stop_plan.channels))

        # Uppercase UUID in outbox payload_ref and notice_zones is NEVER dropped
        n_upper, out_upper = self._approved_outbox_notice(
            sfx="r1", people=1, urgency="urgent", safety_adjacent=True, now=self.now
        )
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "UPDATE spine.outbox SET payload_ref = %s WHERE tenant_id = %s AND outbox_id = %s",
                (json.dumps({"notice_id": n_upper.upper()}), T1, out_upper),
            )
        batch_upper = dispatch.prioritize_pending_dispatches(
            self.app,
            tenant_id=T1,
            now=self.now,
            notice_zones={n_upper.upper(): "bldg-aspen"},
        )
        matched = [it for it in batch_upper.scheduled if it.notice_id == n_upper]
        self.assertEqual(len(matched), 1)
        self.assertEqual(matched[0].notice_zone, "bldg-aspen")

    # ── 10. F4: End-to-end proof-chain sealing, worker E9.2 suspension & dispatch, console API ─

    def test_f4_proof_chain_sealing_worker_e92_wiring_and_console_api(self):
        # (a) Proof-chain sealing: activate -> renew -> stand_down fold into spine.events with 0 quarantined
        ep1 = se.activate_serious_event_mode(
            self.app,
            tenant_id=T1,
            actor_ref="dean-rivera",
            reason="F4 proof chain activation",
            now=self.now,
            ttl_minutes=60,
        )
        ep2 = se.renew_serious_event_mode(
            self.app,
            tenant_id=T1,
            mode_id=ep1.mode_id,
            actor_ref="dean-rivera",
            reason="F4 proof chain renewal",
            now=self.now + timedelta(minutes=10),
            ttl_minutes=60,
        )
        se.stand_down_serious_event_mode(
            self.app,
            tenant_id=T1,
            mode_id=ep2.mode_id,
            actor_ref="dean-rivera",
            reason="F4 proof chain stand down",
            now=self.now + timedelta(minutes=20),
        )
        folded = fold_staging(self.conn, tenant_id=T1)
        self.assertEqual(folded["quarantined"], 0, folded)
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT literal, actor_type, actor_ref, payload->>'mode_id' "
                "FROM spine.events "
                "WHERE tenant_id = %s AND literal IN ('degrade.entered', 'degrade.exited') "
                "  AND payload->>'mode_id' IN (%s, %s) "
                "ORDER BY seq",
                (T1, ep1.mode_id, ep2.mode_id),
            )
            sealed = cur.fetchall()
        self.assertEqual(
            [(r[0], r[1], r[2]) for r in sealed],
            [
                ("degrade.entered", "human", "dean-rivera"),
                ("degrade.exited", "human", "dean-rivera"),
                ("degrade.entered", "human", "dean-rivera"),
                ("degrade.exited", "human", "dean-rivera"),
            ],
        )

        # (b) End-to-end worker E9.2 automation suspension + dispatch prioritization & deferral
        ep_live = se.activate_serious_event_mode(
            self.app,
            tenant_id=T1,
            actor_ref="dean-rivera",
            reason="F4 live worker serious-event mode",
            now=self.now + timedelta(minutes=30),
            ttl_minutes=60,
        )
        live_clock = self.now + timedelta(minutes=35)
        posture = read_serious_event_posture(self.app, tenant_id=T1, now=live_clock)
        self.assertTrue(posture.active)
        self.assertTrue(posture.campus_wide_active)
        self.assertTrue(posture.automation_suspended)
        self.assertEqual(posture.episodes[0].mode_id, ep_live.mode_id)

        # E9.2 automation suspension: _understand and _draft_work_orders suspend without invoking automation
        model_called = []
        fake_understanding = worker.Understanding(
            call=lambda *a, **kw: model_called.append(True),
            prompts_for=lambda *a, **kw: "",
            model_for=lambda *a, **kw: ("m", "v1"),
            taxonomy_release="tax/v1",
            window_at=lambda _now: "business_hours",
            health=mock.MagicMock(),
        )
        und_report = worker._understand(
            self.conn, tenant_id=T1, understanding=fake_understanding, now=live_clock
        )
        self.assertEqual(und_report.get("suspended_by_serious_event_mode"), ep_live.mode_id)
        self.assertEqual(model_called, [])
        wo_report = worker._draft_work_orders(self.conn, tenant_id=T1, now=live_clock)
        self.assertEqual(wo_report.get("suspended_by_serious_event_mode"), ep_live.mode_id)
        self.assertEqual(wo_report["drafted"], 0)

        # Dispatch organ prioritizes urgent ahead of 3 older routine notices and defers excess ordinary
        # Clear any leftover pending outbox rows from earlier tests so this beat
        # runs cleanly over exactly these 4 notices, and seat future expiries
        # past DB clock_timestamp() so NOTICE_OPEN_FOR_HANDOFF passes.
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "UPDATE spine.outbox SET state = 'dead_letter' "
                "WHERE tenant_id = %s AND state = 'pending' "
                "  AND side_effect_type = 'notice.dispatch'",
                (T1,),
            )
        future_expiry = datetime.now(timezone.utc) + timedelta(days=7)
        created_notice_ids = []
        for idx, sfx in enumerate(("ord1", "ord2", "ord3")):
            nid, _ = self._approved_outbox_notice(
                sfx=sfx, people=1, urgency="routine", now=live_clock - timedelta(minutes=10 - idx)
            )
            created_notice_ids.append(nid)
        urg_id, _ = self._approved_outbox_notice(
            sfx="urg1", people=1, urgency="urgent", safety_adjacent=True, now=live_clock - timedelta(minutes=1)
        )
        created_notice_ids.append(urg_id)
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "UPDATE spine.notices SET expiry = %s "
                "WHERE tenant_id = %s AND notice_id = ANY(%s::uuid[])",
                (future_expiry, T1, created_notice_ids),
            )
            cur.execute(
                "INSERT INTO spine.member_contacts "
                "(tenant_id, member_ref, channel, endpoint, opted_out, "
                " source, as_of, mirrored_at) "
                "VALUES (%s, %s, 'sms', '+12015550155', false, 'sis.housing', %s, %s) "
                "ON CONFLICT DO NOTHING",
                (T1, f"p3-urg1-{self._clock_day}-000", live_clock, live_clock),
            )

        class _FakeSms:
            wire = "fake"
            fictional_only = True

            def __init__(self):
                self.sent = []

            def send(self, *, endpoint: str, body: str, client_ref: str) -> str:
                self.sent.append((endpoint, body, client_ref))
                return f"fake-sms-{len(self.sent)}"

        sms_fake = _FakeSms()
        disp_report = worker._dispatch(
            self.conn,
            tenant_id=T1,
            adapter=sms_fake,
            claimant="p3-worker-witness",
            send_clock=live_clock,
        )
        self.assertEqual(disp_report["serious_event_mode"]["mode_id"], ep_live.mode_id)
        self.assertGreaterEqual(disp_report["serious_event_mode"]["deferred_ordinary"], 1)
        dispatched_ids = [d["notice_id"] for d in disp_report["dispatched"]]
        self.assertIn(urg_id, dispatched_ids)
        self.assertEqual(dispatched_ids[0], urg_id)
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT payload->'serious_event_mode'->>'serious_event_mode_id' "
                "FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal = 'notice.dispatched' "
                "  AND payload->>'notice_id' = %s",
                (T1, urg_id),
            )
            se_sealed = cur.fetchone()
        self.assertIsNotNone(se_sealed)
        self.assertEqual(se_sealed[0], ep_live.mode_id)

        se.stand_down_serious_event_mode(
            self.app,
            tenant_id=T1,
            mode_id=ep_live.mode_id,
            actor_ref="dean-rivera",
            reason="End worker test episode before expiry and console API check",
            now=live_clock + timedelta(minutes=5),
        )

        # (b2) R2-4: worker.beat expires naturally elapsed serious-event episodes
        # and folds `degrade.exited` (system_job) into spine.events in the same beat
        ep_exp = se.activate_serious_event_mode(
            self.app,
            tenant_id=T1,
            actor_ref="dean-rivera",
            reason="R2-4 worker beat auto-expiry witness",
            now=live_clock + timedelta(minutes=10),
            ttl_minutes=15,
        )
        beat_out = worker.beat(
            self.conn,
            tenant_id=T1,
            now=ep_exp.expires_at + timedelta(minutes=1),
        )
        self.assertGreaterEqual(beat_out.get("serious_event_expired", 0), 1, beat_out)
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT ended_reason, ended_at FROM spine.serious_event_modes "
                "WHERE tenant_id = %s AND mode_id = %s",
                (T1, ep_exp.mode_id),
            )
            er_row = cur.fetchone()
            self.assertEqual(er_row[0], "expired")
            self.assertEqual(er_row[1], ep_exp.expires_at)
            cur.execute(
                "SELECT actor_type, actor_ref FROM spine.events "
                "WHERE tenant_id = %s AND literal = 'degrade.exited' "
                "  AND payload->>'mode_id' = %s",
                (T1, ep_exp.mode_id),
            )
            exp_seal = cur.fetchone()
            self.assertEqual(exp_seal, ("system_job", "notify.serious_event"))

        # (c) Console API routes (seat-gated, Ruling 140 403 for shield seats, 200 for approver)
        from fastapi.testclient import TestClient
        from packages.spine.api import console_api as console_api_mod
        from packages.spine.api.app import app as fastapi_app

        saved_hashes: dict[str, str] = {}
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT handle, password_hash FROM spine.operators "
                "WHERE tenant_id = %s AND handle IN ('dean-rivera', 'shield-officer')",
                (T1,),
            )
            saved_hashes = dict(cur.fetchall())
            for h in ("dean-rivera", "shield-officer"):
                cur.execute(
                    "UPDATE spine.operators SET password_hash = crypt('p3-console-pass', gen_salt('bf')) "
                    "WHERE tenant_id = %s AND handle = %s",
                    (T1, h),
                )
        try:
            with mock.patch.dict(
                os.environ,
                {
                    "SPINE_DATABASE_URL": db_util.DSN,
                    "SPINE_TENANT_ID": T1,
                    "SPINE_SESSION_SECRET": "p3-serious-event-test-secret",
                },
            ):
                client = TestClient(fastapi_app)
                # 401 without operator session
                self.assertEqual(client.get("/api/console/send-posture/serious-event").status_code, 401)
                self.assertEqual(
                    client.post(
                        "/api/console/send-posture/serious-event/activate",
                        json={"reason": "Unauthenticated attempt", "ttl_minutes": 30},
                    ).status_code,
                    401,
                )
                # Shield officer signed in -> 403 (Ruling 140)
                self.assertEqual(
                    client.post(
                        "/api/console/session/login",
                        json={"handle": "shield-officer", "password": "p3-console-pass"},
                    ).status_code,
                    200,
                )
                r_shield = client.post(
                    "/api/console/send-posture/serious-event/activate",
                    json={"reason": "Shield seat blocked by Ruling 140", "ttl_minutes": 30},
                )
                self.assertEqual(r_shield.status_code, 403, r_shield.text)

                # Approver signed in -> 422 on actor in body, 200 on activate -> get -> renew -> stand-down
                client.cookies.clear()
                self.assertEqual(
                    client.post(
                        "/api/console/session/login",
                        json={"handle": "dean-rivera", "password": "p3-console-pass"},
                    ).status_code,
                    200,
                )
                self.assertEqual(
                    client.post(
                        "/api/console/send-posture/serious-event/activate",
                        json={"reason": "Actor smuggle", "ttl_minutes": 30, "actor_ref": "other"},
                    ).status_code,
                    422,
                )
                t_api = [datetime.now(timezone.utc) + timedelta(minutes=1)]

                class _StepClock(datetime):
                    @classmethod
                    def now(cls, tz=None):
                        return t_api[0] if tz is None else t_api[0].astimezone(tz)

                with mock.patch.object(console_api_mod, "datetime", _StepClock):
                    r_act = client.post(
                        "/api/console/send-posture/serious-event/activate",
                        json={"reason": "Console API serious-event drill", "ttl_minutes": 30},
                    )
                    self.assertEqual(r_act.status_code, 200, r_act.text)
                    act_body = r_act.json()
                    self.assertTrue(act_body["active"])
                    self.assertTrue(act_body["automation_suspended"])
                    api_mode_id = act_body["episodes"][0]["mode_id"]

                    r_get = client.get("/api/console/send-posture/serious-event")
                    self.assertEqual(r_get.status_code, 200, r_get.text)
                    self.assertEqual(r_get.json()["episodes"][0]["mode_id"], api_mode_id)

                    t_api[0] = t_api[0] + timedelta(minutes=5)
                    r_ren = client.post(
                        f"/api/console/send-posture/serious-event/{api_mode_id}/renew",
                        json={"reason": "Console API serious-event renewal", "ttl_minutes": 30},
                    )
                    self.assertEqual(r_ren.status_code, 200, r_ren.text)
                    ren_ep = r_ren.json()["episodes"][0]
                    self.assertEqual(ren_ep["supersedes_mode_id"], api_mode_id)

                    t_api[0] = t_api[0] + timedelta(minutes=5)
                    r_sd = client.post(
                        f"/api/console/send-posture/serious-event/{ren_ep['mode_id']}/stand-down",
                        json={"reason": "Console API stand-down complete"},
                    )
                    self.assertEqual(r_sd.status_code, 200, r_sd.text)
                    self.assertFalse(r_sd.json()["active"])
        finally:
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                for h, orig_hash in saved_hashes.items():
                    cur.execute(
                        "UPDATE spine.operators SET password_hash = %s "
                        "WHERE tenant_id = %s AND handle = %s",
                        (orig_hash, T1, h),
                    )

    # ── 11. Round 3 witnesses: D1, D3, D4, D5, D6, D7, D9 end-to-end ────────

    def test_round3_d1_d3_d4_d5_d6_d7_d9_end_to_end_under_spine_app(self):
        class _FakeSms:
            wire = "fake"
            fictional_only = True

            def __init__(self):
                self.sent = []

            def send(self, *, endpoint: str, body: str, client_ref: str) -> str:
                self.sent.append((endpoint, body, client_ref))
                return f"fake-sms-{len(self.sent)}"

        # ── D1: degrade.entered / degrade.exited enforce HUMAN_ACT_LITERALS ─
        # Omitted _actor and invisible human ref MUST quarantine; explicit
        # system_job (TTL expiry) folds cleanly.
        d1_bad_1 = "00000000-0000-4000-8000-00000000d101"
        d1_bad_2 = "00000000-0000-4000-8000-00000000d102"
        d1_sys = "00000000-0000-4000-8000-00000000d103"
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
                "VALUES (%s, NULL, 'degrade.entered', %s), "
                "       (%s, NULL, 'degrade.exited', %s), "
                "       (%s, NULL, 'degrade.exited', %s)",
                (
                    T1, json.dumps({
                        "mode": "serious_event",
                        "mode_id": d1_bad_1,
                        "scope": "campus",
                    }),
                    T1, json.dumps({
                        "mode": "serious_event",
                        "mode_id": d1_bad_2,
                        "scope": "campus",
                        "_actor": {"type": "human", "ref": "\u200b"},
                    }),
                    T1, json.dumps({
                        "mode": "serious_event",
                        "mode_id": d1_sys,
                        "scope": "campus",
                        "_actor": {"type": "system_job", "ref": "notify.serious_event"},
                    }),
                ),
            )
        d1_fold = fold_staging(self.conn, tenant_id=T1)
        self.assertGreaterEqual(d1_fold["quarantined"], 2, d1_fold)
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT payload->>'mode_id', actor_type, actor_ref "
                "FROM spine.events "
                "WHERE tenant_id = %s AND payload->>'mode_id' IN (%s, %s, %s)",
                (T1, d1_bad_1, d1_bad_2, d1_sys),
            )
            folded_rows = cur.fetchall()
        self.assertEqual(folded_rows, [(d1_sys, "system_job", "notify.serious_event")])

        # ── D3: Zoned serious-event mode wired end-to-end in worker._dispatch & send.run_send ─
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "UPDATE spine.outbox SET state = 'dead_letter' "
                "WHERE tenant_id = %s AND state = 'pending' "
                "  AND side_effect_type = 'notice.dispatch'",
                (T1,),
            )
        ep_aspen = se.activate_serious_event_mode(
            self.app,
            tenant_id=T1,
            actor_ref="ops-lead",
            reason="D3 zoned Aspen Hall emergency",
            now=self.now,
            ttl_minutes=60,
            scope_zone="bldg-aspen",
        )
        d3_clock = self.now + timedelta(minutes=5)
        future_expiry = datetime.now(timezone.utc) + timedelta(days=7)
        aspen_ord1, _ = self._approved_outbox_notice(
            sfx="aspen-ord1", people=1, urgency="routine", now=d3_clock - timedelta(minutes=6),
            with_case_token=False,
        )
        aspen_ord2, _ = self._approved_outbox_notice(
            sfx="aspen-ord2", people=1, urgency="routine", now=d3_clock - timedelta(minutes=5),
            with_case_token=False,
        )
        aspen_ord3, _ = self._approved_outbox_notice(
            sfx="aspen-ord3", people=1, urgency="routine", now=d3_clock - timedelta(minutes=4),
            with_case_token=False,
        )
        cedar_ord1, _ = self._approved_outbox_notice(
            sfx="cedar-ord1", people=1, urgency="routine", now=d3_clock - timedelta(minutes=3),
            with_case_token=False,
        )
        aspen_urg, _ = self._approved_outbox_notice(
            sfx="aspen-urg", people=1, urgency="urgent", safety_adjacent=True,
            now=d3_clock - timedelta(minutes=1), with_case_token=False,
        )
        cedar_urg, _ = self._approved_outbox_notice(
            sfx="cedar-urg", people=1, urgency="urgent", safety_adjacent=True,
            now=d3_clock - timedelta(minutes=2), with_case_token=False,
        )
        d3_nids = [aspen_ord1, aspen_ord2, aspen_ord3, cedar_ord1, aspen_urg, cedar_urg]
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "UPDATE spine.notices SET expiry = %s "
                "WHERE tenant_id = %s AND notice_id = ANY(%s::uuid[])",
                (future_expiry, T1, d3_nids),
            )
            cur.execute(
                "INSERT INTO spine.member_contacts "
                "(tenant_id, member_ref, channel, endpoint, opted_out, source, as_of, mirrored_at) "
                "VALUES (%s, %s, 'sms', '+12015550163', false, 'sis.housing', %s, %s) "
                "ON CONFLICT DO NOTHING",
                (T1, f"p3-aspen-urg-{self._clock_day}-000", d3_clock, d3_clock),
            )
        # evaluate_serious_event_posture resolves zone automatically when notice_zone=None
        aspen_posture = dispatch.evaluate_serious_event_posture(
            self.app, tenant_id=T1, notice_id=aspen_urg, now=d3_clock
        )
        self.assertTrue(aspen_posture.mode_applied)
        self.assertEqual(aspen_posture.serious_event_mode_id, ep_aspen.mode_id)
        cedar_posture = dispatch.evaluate_serious_event_posture(
            self.app, tenant_id=T1, notice_id=cedar_urg, now=d3_clock
        )
        self.assertFalse(cedar_posture.mode_applied)
        self.assertIsNone(cedar_posture.serious_event_mode_id)

        # worker._dispatch (ZERO manual notice_zones!) prioritizes Aspen urgent,
        # defers 3rd Aspen ordinary, leaves Cedar ordinary unthrottled, and seals
        # serious_event_mode on Aspen urgent's notice.dispatched ONLY!
        d3_sms = _FakeSms()
        d3_report = worker._dispatch(
            self.conn,
            tenant_id=T1,
            adapter=d3_sms,
            claimant="p3-d3-zoned-witness",
            send_clock=d3_clock,
        )
        self.assertEqual(d3_report["serious_event_mode"]["mode_id"], ep_aspen.mode_id)
        self.assertEqual(d3_report["serious_event_mode"]["deferred_ordinary"], 1)
        d3_dispatched = [d["notice_id"] for d in d3_report["dispatched"]]
        self.assertEqual(d3_dispatched[0], aspen_urg)
        self.assertIn(cedar_ord1, d3_dispatched)
        self.assertNotIn(aspen_ord3, d3_dispatched)
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT payload->'serious_event_mode'->>'serious_event_mode_id', "
                "       payload->'serious_event_mode'->>'scope_zone' "
                "FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal = 'notice.dispatched' "
                "  AND payload->>'notice_id' = %s",
                (T1, aspen_urg),
            )
            aspen_seal = cur.fetchone()
            self.assertEqual(aspen_seal, (ep_aspen.mode_id, "bldg-aspen"))
            cur.execute(
                "SELECT payload->'serious_event_mode' "
                "FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal = 'notice.dispatched' "
                "  AND payload->>'notice_id' = %s",
                (T1, cedar_urg),
            )
            cedar_seal = cur.fetchone()
            self.assertIsNotNone(cedar_seal)
            self.assertIsNone(cedar_seal[0])
        se.stand_down_serious_event_mode(
            self.app,
            tenant_id=T1,
            mode_id=ep_aspen.mode_id,
            actor_ref="ops-lead",
            reason="D3 zoned test complete",
            now=d3_clock + timedelta(minutes=2),
        )

        # ── D4: Ratified blast_radius_cap > 150 (200) honored end-to-end in send.run_send ─
        d4_clock = self.now + timedelta(minutes=15)
        ep_d4 = se.activate_serious_event_mode(
            self.app,
            tenant_id=T1,
            actor_ref="dean-rivera",
            reason="D4 raised blast_radius_cap witness",
            now=d4_clock,
            ttl_minutes=60,
        )
        try:
            with self.conn.cursor() as cur:
                cur.execute(
                    "UPDATE spine.send_policy SET value = '{\"cap\": 200}'::jsonb "
                    "WHERE policy_key = 'blast_radius_cap'"
                )
            d4_nid, d4_oid = self._approved_outbox_notice(
                sfx="d4", people=155, urgency="urgent", safety_adjacent=True,
                now=d4_clock, with_case_token=False, seed_contacts=False,
            )
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                cur.execute(
                    "UPDATE spine.notices SET expiry = %s WHERE tenant_id = %s AND notice_id = %s",
                    (future_expiry, T1, d4_nid),
                )
                cur.execute(
                    "INSERT INTO spine.member_contacts "
                    "(tenant_id, member_ref, channel, endpoint, opted_out, source, as_of, mirrored_at) "
                    "VALUES (%s, %s, 'sms', '+12015550164', false, 'sis.housing', %s, %s) "
                    "ON CONFLICT DO NOTHING",
                    (T1, f"p3-d4-{self._clock_day}-000", d4_clock, d4_clock),
                )
            d4_plan = dispatch.evaluate_serious_event_posture(
                self.app, tenant_id=T1, notice_id=d4_nid, now=d4_clock
            )
            self.assertTrue(d4_plan.mode_applied)
            d4_sms = _FakeSms()
            d4_out = send.run_send(
                self.conn,
                tenant_id=T1,
                outbox_id=d4_oid,
                claimant="p3-d4-witness",
                adapter=d4_sms,
                send_clock=d4_clock,
            )
            self.assertEqual(d4_out["notice_id"], d4_nid)
            self.assertEqual(len(d4_sms.sent), 1)
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                cur.execute(
                    "SELECT state FROM spine.outbox WHERE tenant_id = %s AND outbox_id = %s",
                    (T1, d4_oid),
                )
                self.assertEqual(cur.fetchone()[0], "executed")
        finally:
            with self.conn.cursor() as cur:
                cur.execute(
                    "UPDATE spine.send_policy SET value = '{\"cap\": 150}'::jsonb "
                    "WHERE policy_key = 'blast_radius_cap'"
                )
            se.stand_down_serious_event_mode(
                self.app,
                tenant_id=T1,
                mode_id=ep_d4.mode_id,
                actor_ref="dean-rivera",
                reason="D4 witness done",
                now=d4_clock + timedelta(minutes=2),
            )

        # ── D5: Revoked declared_dependencies excluded & no_endpoint does not mask STOP ─
        d5_clock = self.now + timedelta(minutes=25)
        m_d5_0 = f"p3-d5-{self._clock_day}-000"
        m_d5_1 = f"p3-d5-{self._clock_day}-001"
        m_d5_rev = f"p3-d5-revoked-{self._clock_day}"
        d5_nid, _ = self._approved_outbox_notice(
            sfx="d5", people=2, urgency="routine", safety_adjacent=False,
            now=d5_clock, with_case_token=False, seed_contacts=False,
        )
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.member_contacts "
                "(tenant_id, member_ref, channel, endpoint, opted_out, source, as_of, mirrored_at) "
                "VALUES (%s, %s, 'sms', '+12015550165', true, 'sis.housing', %s, %s), "
                "       (%s, %s, 'email', 'd5-000@example.edu', false, 'sis.housing', %s, %s), "
                "       (%s, %s, 'email', 'd5-001@example.edu', false, 'sis.housing', %s, %s), "
                "       (%s, %s, 'sms', '+12015550166', false, 'sis.housing', %s, %s) "
                "ON CONFLICT DO NOTHING",
                (
                    T1, m_d5_0, d5_clock, d5_clock,
                    T1, m_d5_0, d5_clock, d5_clock,
                    T1, m_d5_1, d5_clock, d5_clock,
                    T1, m_d5_rev, d5_clock, d5_clock,
                ),
            )
            cur.execute(
                "INSERT INTO spine.declared_dependencies "
                "(tenant_id, member_ref, target_ref, target_kind, relation, placed_at, revoked_at) "
                "VALUES (%s, %s, 'space-p3-d5', 'space', 'residence', %s, %s) "
                "RETURNING dep_id",
                (T1, m_d5_rev, d5_clock - timedelta(days=2), d5_clock - timedelta(minutes=5)),
            )
            revoked_dep_id = str(cur.fetchone()[0])
            cur.execute(
                "SELECT membership_id FROM spine.memberships "
                "WHERE tenant_id = %s AND member_ref = %s AND entity_ref = 'space-p3-d5' LIMIT 1",
                (T1, m_d5_0),
            )
            m0_mem_id = str(cur.fetchone()[0])
            suppressed_with_revoked = se._read_suppressed_channels_on_cursor(
                cur,
                tenant_id=T1,
                traces=[{"reason_refs": [m0_mem_id, revoked_dep_id]}],
                channels=("sms", "email"),
            )
            self.assertEqual(suppressed_with_revoked, frozenset({"sms"}))
        # Through public entry: m_d5_1 has no_endpoint on SMS -> MUST NOT mask m_d5_0's SMS STOP!
        d5_plan = dispatch.evaluate_serious_event_posture(
            self.app, tenant_id=T1, notice_id=d5_nid, now=d5_clock
        )
        d5_by_ch = {c.channel: c for c in d5_plan.channels}
        self.assertTrue(d5_plan.consent_suppressed)
        self.assertTrue(d5_by_ch["sms"].refused)
        self.assertFalse(d5_by_ch["email"].refused)

        # ── D6: Expired/non-approved outbox rows never starve quota; 32-hex UUID cannot bypass ─
        d6_clock = self.now + timedelta(minutes=35)
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "UPDATE spine.outbox SET state = 'dead_letter' "
                "WHERE tenant_id = %s AND state = 'pending' "
                "  AND side_effect_type = 'notice.dispatch'",
                (T1,),
            )
        ep_d6 = se.activate_serious_event_mode(
            self.app,
            tenant_id=T1,
            actor_ref="dean-rivera",
            reason="D6 outbox starvation and 32-hex UUID witness",
            now=d6_clock,
            ttl_minutes=60,
        )
        d6_expired, _ = self._approved_outbox_notice(
            sfx="d6", people=1, urgency="routine", now=d6_clock - timedelta(minutes=10),
            with_case_token=False,
        )
        d6_resolved, _ = self._approved_outbox_notice(
            sfx="d6", people=1, urgency="routine", now=d6_clock - timedelta(minutes=9),
            with_case_token=False,
        )
        d6_ok1, _ = self._approved_outbox_notice(
            sfx="d6", people=1, urgency="routine", now=d6_clock - timedelta(minutes=5),
            with_case_token=False,
        )
        d6_ok2, _ = self._approved_outbox_notice(
            sfx="d6", people=1, urgency="routine", now=d6_clock - timedelta(minutes=4),
            with_case_token=False,
        )
        d6_hex32, d6_hex32_out = self._approved_outbox_notice(
            sfx="d6", people=1, urgency="routine", now=d6_clock - timedelta(minutes=3),
            with_case_token=False,
        )
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "UPDATE spine.notices SET expiry = %s WHERE tenant_id = %s AND notice_id = %s",
                (d6_clock - timedelta(minutes=1), T1, d6_expired),
            )
            cur.execute(
                "UPDATE spine.notices SET state = 'notice_resolved' "
                "WHERE tenant_id = %s AND notice_id = %s",
                (T1, d6_resolved),
            )
            cur.execute(
                "UPDATE spine.outbox SET payload_ref = %s "
                "WHERE tenant_id = %s AND outbox_id = %s",
                (json.dumps({"notice_id": d6_hex32.replace("-", "")}), T1, d6_hex32_out),
            )
        d6_batch = dispatch.prioritize_pending_dispatches(
            self.app, tenant_id=T1, now=d6_clock, ordinary_max_per_beat=2
        )
        self.assertEqual([it.notice_id for it in d6_batch.scheduled], [d6_ok1, d6_ok2])
        self.assertEqual([it.notice_id for it in d6_batch.deferred_ordinary], [d6_hex32])
        se.stand_down_serious_event_mode(
            self.app,
            tenant_id=T1,
            mode_id=ep_d6.mode_id,
            actor_ref="dean-rivera",
            reason="D6 witness complete",
            now=d6_clock + timedelta(minutes=2),
        )

        # ── D7: Raw-SQL DB trigger enforces active approver, zone scope, and exact renewal time ─
        d7_clock = self.now + timedelta(minutes=45)
        with self.app.cursor() as cur:
            for bad_actor, bad_zone in (
                ("retired-approver", None),
                ("r-okafor", None),
                ("ops-lead", None),
                ("ops-lead", "bldg-maple"),
            ):
                with self.subTest(d7_raw_insert=(bad_actor, bad_zone)):
                    with self.assertRaises(psycopg.errors.CheckViolation):
                        cur.execute(
                            "INSERT INTO spine.serious_event_modes "
                            "(tenant_id, activated_by, reason, scope_zone, activated_at, "
                            " ttl_minutes, expires_at) "
                            "VALUES (%s, %s, 'D7 unauthorized raw insert', %s, %s, 30, %s)",
                            (T1, bad_actor, bad_zone, d7_clock, d7_clock + timedelta(minutes=30)),
                        )
        ep_d7 = se.activate_serious_event_mode(
            self.app,
            tenant_id=T1,
            actor_ref="dean-rivera",
            reason="D7 raw-SQL trigger witness",
            now=d7_clock,
            ttl_minutes=30,
        )
        with self.app.cursor() as cur:
            for bad_ender in ("retired-approver", "r-okafor", "ops-lead"):
                with self.subTest(d7_raw_end=bad_ender):
                    with self.assertRaises(psycopg.errors.CheckViolation):
                        cur.execute(
                            "UPDATE spine.serious_event_modes "
                            "SET ended_at = %s, ended_reason = 'stood_down', "
                            "    ended_by = %s, end_reason_text = 'D7 unauthorized end' "
                            "WHERE tenant_id = %s AND mode_id = %s",
                            (d7_clock + timedelta(minutes=5), bad_ender, T1, ep_d7.mode_id),
                        )
            # Zero-elapsed renewed UPDATE refused
            with self.assertRaises(psycopg.errors.CheckViolation):
                cur.execute(
                    "UPDATE spine.serious_event_modes "
                    "SET ended_at = %s, ended_reason = 'renewed', "
                    "    ended_by = 'dean-rivera', end_reason_text = 'Zero elapsed renew' "
                    "WHERE tenant_id = %s AND mode_id = %s",
                    (d7_clock, T1, ep_d7.mode_id),
                )
            # Lawful renewed UPDATE at +5 min, then misaligned renewal INSERT at +6 min refused
            cur.execute(
                "UPDATE spine.serious_event_modes "
                "SET ended_at = %s, ended_reason = 'renewed', "
                "    ended_by = 'dean-rivera', end_reason_text = 'Preparing D7 alignment check' "
                "WHERE tenant_id = %s AND mode_id = %s",
                (d7_clock + timedelta(minutes=5), T1, ep_d7.mode_id),
            )
            with self.assertRaises(psycopg.errors.CheckViolation):
                cur.execute(
                    "INSERT INTO spine.serious_event_modes "
                    "(tenant_id, activated_by, reason, activated_at, ttl_minutes, "
                    " expires_at, supersedes_mode_id) "
                    "VALUES (%s, 'dean-rivera', 'Misaligned renewal time', %s, 30, %s, %s)",
                    (
                        T1,
                        d7_clock + timedelta(minutes=6),
                        d7_clock + timedelta(minutes=36),
                        ep_d7.mode_id,
                    ),
                )

        # ── D9: Console API flat 404 for nonexistent, cross-campus, and out-of-scope mode_id ─
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app as fastapi_app

        d9_clock = datetime.now(timezone.utc) - timedelta(minutes=5)
        t1_campus_ep = se.activate_serious_event_mode(
            self.app,
            tenant_id=T1,
            actor_ref="dean-rivera",
            reason="D9 campus-wide episode outside ops-lead zone",
            now=d9_clock,
            ttl_minutes=60,
        )
        t2_app = self._app_conn(T2)
        se.expire_serious_event_modes(t2_app, tenant_id=T2, now=d9_clock)
        t2_ep = se.activate_serious_event_mode(
            t2_app,
            tenant_id=T2,
            actor_ref="t2-approver",
            reason="D9 cross-campus episode on T2",
            now=d9_clock,
            ttl_minutes=60,
        )
        saved_ops_hash = None
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT password_hash FROM spine.operators "
                "WHERE tenant_id = %s AND handle = 'ops-lead'",
                (T1,),
            )
            saved_ops_hash = cur.fetchone()[0]
            cur.execute(
                "UPDATE spine.operators SET password_hash = crypt('p3-d9-pass', gen_salt('bf')) "
                "WHERE tenant_id = %s AND handle = 'ops-lead'",
                (T1,),
            )
        try:
            with mock.patch.dict(
                os.environ,
                {
                    "SPINE_DATABASE_URL": db_util.DSN,
                    "SPINE_TENANT_ID": T1,
                    "SPINE_SESSION_SECRET": "p3-serious-event-d9-secret",
                },
            ):
                client = TestClient(fastapi_app)
                self.assertEqual(
                    client.post(
                        "/api/console/session/login",
                        json={"handle": "ops-lead", "password": "p3-d9-pass"},
                    ).status_code,
                    200,
                )
                probe_ids = (
                    "00000000-0000-4000-8000-000000000991",
                    t2_ep.mode_id,
                    t1_campus_ep.mode_id,
                )
                details = []
                for pid in probe_ids:
                    r_ren = client.post(
                        f"/api/console/send-posture/serious-event/{pid}/renew",
                        json={"reason": "D9 flat-404 renew probe", "ttl_minutes": 30},
                    )
                    r_sd = client.post(
                        f"/api/console/send-posture/serious-event/{pid}/stand-down",
                        json={"reason": "D9 flat-404 stand-down probe"},
                    )
                    self.assertEqual(r_ren.status_code, 404, r_ren.text)
                    self.assertEqual(r_sd.status_code, 404, r_sd.text)
                    details.append(r_ren.json()["detail"])
                    details.append(r_sd.json()["detail"])
                # Every single 404 detail is byte-identical and leaks zero tenant_id or scope_zone!
                self.assertEqual(len(set(details)), 1, details)
                self.assertNotIn(T1, details[0])
                self.assertNotIn(T2, details[0])
                self.assertNotIn("campus-wide", details[0])
        finally:
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                if saved_ops_hash is not None:
                    cur.execute(
                        "UPDATE spine.operators SET password_hash = %s "
                        "WHERE tenant_id = %s AND handle = 'ops-lead'",
                        (saved_ops_hash, T1),
                    )
            se.stand_down_serious_event_mode(
                self.app,
                tenant_id=T1,
                mode_id=t1_campus_ep.mode_id,
                actor_ref="dean-rivera",
                reason="D9 cleanup T1",
                now=d9_clock + timedelta(minutes=1),
            )
            se.stand_down_serious_event_mode(
                t2_app,
                tenant_id=T2,
                mode_id=t2_ep.mode_id,
                actor_ref="t2-approver",
                reason="D9 cleanup T2",
                now=d9_clock + timedelta(minutes=1),
            )

    # ── 12. Gate 5 epistemic quarantine witness under spine_app ─────────────

    def test_gate5_hypothesis_containment_edge_quarantined_under_spine_app(self):
        """Gate 5 epistemic quarantine: a `hypothesis` containment edge from
        `bldg-aspen` to `space-p3-hyp-space` exists in raw `spine.graph_edges`
        but is hidden by `graph.edges`, so neither `evaluate_serious_event_posture`
        (`_active_mode_for_notice_on_cursor`) nor `prioritize_pending_dispatches`
        (`_resolve_notice_zones_on_cursor`) pulls `space-p3-hyp-space` into
        `bldg-aspen`'s zoned serious-event mode under `spine_app`.
        """
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT epistemic_class FROM spine.graph_edges "
                "WHERE tenant_id = %s AND release_id = %s "
                "  AND edge_type = 'contains' "
                "  AND src_node = 'bldg-aspen' AND dst_node = 'space-p3-hyp-space'",
                (T1, RELEASE),
            )
            self.assertEqual(cur.fetchone(), ("hypothesis",))
            cur.execute(
                "UPDATE spine.outbox SET state = 'dead_letter' "
                "WHERE tenant_id = %s AND state = 'pending' "
                "  AND side_effect_type = 'notice.dispatch'",
                (T1,),
            )
        with self.app.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM graph.edges "
                "WHERE tenant_id = %s AND release_id = %s "
                "  AND edge_type = 'contains' "
                "  AND src_node = 'bldg-aspen' AND dst_node = 'space-p3-hyp-space'",
                (T1, RELEASE),
            )
            self.assertEqual(cur.fetchone()[0], 0)

        ep_aspen = se.activate_serious_event_mode(
            self.app,
            tenant_id=T1,
            actor_ref="ops-lead",
            reason="Gate 5 epistemic quarantine witness on Aspen Hall",
            now=self.now,
            ttl_minutes=60,
            scope_zone="bldg-aspen",
        )
        hyp_clock = self.now + timedelta(minutes=5)
        try:
            hyp_urg, _ = self._approved_outbox_notice(
                sfx="hyp-space",
                people=1,
                urgency="urgent",
                safety_adjacent=True,
                now=hyp_clock - timedelta(minutes=2),
            )
            aspen_urg, _ = self._approved_outbox_notice(
                sfx="aspen-urg",
                people=1,
                urgency="urgent",
                safety_adjacent=True,
                now=hyp_clock - timedelta(minutes=1),
            )

            # 1) _active_mode_for_notice_on_cursor via evaluate_serious_event_posture
            aspen_plan = dispatch.evaluate_serious_event_posture(
                self.app, tenant_id=T1, notice_id=aspen_urg, now=hyp_clock
            )
            self.assertTrue(aspen_plan.mode_applied)
            self.assertEqual(aspen_plan.serious_event_mode_id, ep_aspen.mode_id)

            hyp_plan = dispatch.evaluate_serious_event_posture(
                self.app, tenant_id=T1, notice_id=hyp_urg, now=hyp_clock
            )
            self.assertFalse(hyp_plan.mode_applied)
            self.assertIsNone(hyp_plan.serious_event_mode_id)

            # 2) _resolve_notice_zones_on_cursor via prioritize_pending_dispatches
            batch = dispatch.prioritize_pending_dispatches(
                self.app, tenant_id=T1, now=hyp_clock
            )
            by_nid = {item.notice_id: item for item in batch.scheduled}
            self.assertIn(aspen_urg, by_nid)
            self.assertIn(hyp_urg, by_nid)
            self.assertEqual(by_nid[aspen_urg].notice_zone, "bldg-aspen")
            self.assertIsNone(by_nid[hyp_urg].notice_zone)
            self.assertEqual(batch.scheduled[0].notice_id, aspen_urg)
        finally:
            se.stand_down_serious_event_mode(
                self.app,
                tenant_id=T1,
                mode_id=ep_aspen.mode_id,
                actor_ref="ops-lead",
                reason="Gate 5 epistemic quarantine witness complete",
                now=hyp_clock + timedelta(minutes=1),
            )

    # ── 13. Gate 6 windowed aggregate cap x serious-event mode composition ──

    def test_gate6_aggregate_cap_composition_under_spine_app(self):
        """End-to-end PG18 witness under `spine_app` (FORCE RLS) proving all 4
        Gate-6 windowed aggregate-cap x serious-event mode composition invariants:
          1. Single-signature serious-event split (80 + 80 > 150) inside the
             rolling window is refused by evaluate_serious_event_posture.
          2. Lawful 2-human serious-event mass evacuation (200 > 150) is allowed
             by evaluate_serious_event_posture under active serious-event mode.
          3. Malformed blast_radius_cap.window_seconds (-1) fails closed.
          4. Two sticky aggregate_cap_hold-held ordinary notices (O1, O2) do not
             starve an unheld ordinary notice (O3) in prioritize_pending_dispatches.
        """
        g6_clock = self.now + timedelta(minutes=10)
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "UPDATE spine.outbox SET state = 'dead_letter' "
                "WHERE tenant_id = %s AND state = 'pending' "
                "  AND side_effect_type = 'notice.dispatch'",
                (T1,),
            )

        ep = se.activate_serious_event_mode(
            self.app,
            tenant_id=T1,
            actor_ref="dean-rivera",
            reason="Gate 6 windowed aggregate cap composition witness",
            now=self.now,
            ttl_minutes=60,
        )
        try:
            # Probe 1: single-signature 80 + 80 > 150 inside rolling window -> refused
            _, s1_oid = self._approved_outbox_notice(
                sfx="g6-s1",
                people=80,
                urgency="urgent",
                safety_adjacent=True,
                now=g6_clock - timedelta(minutes=5),
            )
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                cur.execute(
                    "UPDATE spine.outbox SET state = 'executed', "
                    "payload_ref = payload_ref || jsonb_build_object('dispatched_at', %s::text) "
                    "WHERE tenant_id = %s AND outbox_id = %s",
                    ((g6_clock - timedelta(minutes=4)).isoformat(), T1, s1_oid),
                )
            s2_nid, _ = self._approved_outbox_notice(
                sfx="g6-s2",
                people=80,
                urgency="urgent",
                safety_adjacent=True,
                now=g6_clock - timedelta(minutes=2),
            )
            with self.assertRaisesRegex(
                se.SeriousEventRefused, "rolling window|aggregate|cap|150"
            ):
                dispatch.evaluate_serious_event_posture(
                    self.app, tenant_id=T1, notice_id=s2_nid, now=g6_clock
                )

            # Probe 2: lawful 2-human serious-event mass evacuation (200 > 150) -> allowed
            space_2h = "space-p3-g6-2h"
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                cur.execute(
                    "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'triaged') "
                    "RETURNING card_id",
                    (T1,),
                )
                card_2h = str(cur.fetchone()[0])
                for i in range(200):
                    member = f"p3-g6-2h-{self._clock_day}-{i:03d}"
                    cur.execute(
                        "INSERT INTO spine.memberships (tenant_id, member_ref, "
                        "entity_ref, relation, valid_from, source, as_of, mirrored_at) "
                        "VALUES (%s, %s, %s, 'residence', %s, 'sis.housing', %s, %s) "
                        "ON CONFLICT DO NOTHING",
                        (
                            T1,
                            member,
                            space_2h,
                            g6_clock - timedelta(days=30),
                            g6_clock - timedelta(hours=1),
                            g6_clock,
                        ),
                    )
                    cur.execute(
                        "INSERT INTO spine.member_contacts "
                        "(tenant_id, member_ref, channel, endpoint, opted_out, source, as_of, mirrored_at) "
                        "VALUES (%s, %s, 'sms', %s, false, 'sis.housing', %s, %s), "
                        "       (%s, %s, 'email', %s, false, 'sis.housing', %s, %s) "
                        "ON CONFLICT DO NOTHING",
                        (
                            T1,
                            member,
                            f"+1201555{100 + (i % 100):04d}",
                            g6_clock - timedelta(hours=1),
                            g6_clock,
                            T1,
                            member,
                            f"{member}@example.edu",
                            g6_clock - timedelta(hours=1),
                            g6_clock,
                        ),
                    )
            drafted_2h = assess_and_draft(
                self.conn,
                tenant_id=T1,
                card_id=card_2h,
                entities=[space_2h],
                owner_ref="ops-lead",
                urgency="urgent",
                safety_adjacent=True,
                now=g6_clock - timedelta(minutes=2),
            )
            twoh_nid = drafted_2h["notice_id"]
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                cur.execute(
                    "SELECT snapshot_id FROM spine.impact_snapshots "
                    "WHERE tenant_id = %s AND card_id = %s "
                    "ORDER BY created_at DESC, snapshot_id DESC LIMIT 1",
                    (T1, card_2h),
                )
                snap_2h = str(cur.fetchone()[0])
            art_2h = rendering_artifact(
                self.conn,
                tenant_id=T1,
                snapshot_id=snap_2h,
                notice_id=twoh_nid,
            )
            art_2h["second_approval"] = {"approver_ref": "dean-patel"}
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                cur.execute(
                    "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, "
                    "reason, rendering_hash, artifact) "
                    "VALUES (%s, %s, %s, %s, %s, %s) RETURNING approval_id",
                    (
                        T1,
                        card_2h,
                        "dean-rivera",
                        "Two-human mass evacuation witness",
                        artifact_hash(art_2h),
                        json.dumps(art_2h),
                    ),
                )
                appr_2h = cur.fetchone()[0]
                cur.execute(
                    "UPDATE spine.notices SET state = 'approved', approval_id = %s "
                    "WHERE tenant_id = %s AND notice_id = %s AND state = 'draft'",
                    (appr_2h, T1, twoh_nid),
                )

            plan_2h = dispatch.evaluate_serious_event_posture(
                self.app, tenant_id=T1, notice_id=twoh_nid, now=g6_clock
            )
            self.assertTrue(plan_2h.mode_applied)
            self.assertEqual(plan_2h.serious_event_mode_id, ep.mode_id)

            # Probe 3 + [P1]-F1: malformed window_seconds (-1) fails closed;
            # lawful stop-order policy {"cap": 0} allows 2-human serious-event
            # evacuation while refusing single-human notices.
            try:
                with self.conn.cursor() as cur:
                    cur.execute(
                        "UPDATE spine.send_policy "
                        "SET value = '{\"cap\": 150, \"window_seconds\": -1}'::jsonb "
                        "WHERE policy_key = 'blast_radius_cap'"
                    )
                with self.assertRaises(se.SeriousEventRefused):
                    dispatch.evaluate_serious_event_posture(
                        self.app, tenant_id=T1, notice_id=twoh_nid, now=g6_clock
                    )
                with self.conn.cursor() as cur:
                    cur.execute(
                        "UPDATE spine.send_policy SET value = '{\"cap\": 0}'::jsonb "
                        "WHERE policy_key = 'blast_radius_cap'"
                    )
                plan_cap0 = dispatch.evaluate_serious_event_posture(
                    self.app, tenant_id=T1, notice_id=twoh_nid, now=g6_clock
                )
                self.assertTrue(plan_cap0.mode_applied)
                self.assertEqual(plan_cap0.serious_event_mode_id, ep.mode_id)
                with self.assertRaises(se.SeriousEventRefused):
                    dispatch.evaluate_serious_event_posture(
                        self.app, tenant_id=T1, notice_id=s2_nid, now=g6_clock
                    )
            finally:
                with self.conn.cursor() as cur:
                    cur.execute(
                        "UPDATE spine.send_policy SET value = '{\"cap\": 150}'::jsonb "
                        "WHERE policy_key = 'blast_radius_cap'"
                    )

            # Probe 4 + [P1]-F2: single-sig sticky aggregate_cap_hold ordinary
            # notices (O1, O2) do not starve unheld ordinary notice (O3), while
            # 2-human cap-held urgent evacuations schedule FIRST and 2-human
            # cap-held ordinary notices remain subject to ORDINARY_MAX_PER_BEAT.
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                cur.execute(
                    "UPDATE spine.outbox SET state = 'dead_letter' "
                    "WHERE tenant_id = %s AND state = 'pending' "
                    "  AND side_effect_type = 'notice.dispatch'",
                    (T1,),
                )
            _, o1_oid = self._approved_outbox_notice(
                sfx="g6-o1",
                people=1,
                urgency="routine",
                safety_adjacent=False,
                now=g6_clock - timedelta(minutes=5),
            )
            _, o2_oid = self._approved_outbox_notice(
                sfx="g6-o2",
                people=1,
                urgency="routine",
                safety_adjacent=False,
                now=g6_clock - timedelta(minutes=4),
            )
            _, o3_oid = self._approved_outbox_notice(
                sfx="g6-o3",
                people=1,
                urgency="routine",
                safety_adjacent=False,
                now=g6_clock - timedelta(minutes=3),
            )
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                cur.execute(
                    "UPDATE spine.outbox "
                    "SET payload_ref = payload_ref || "
                    "    '{\"aggregate_cap_hold\": {\"held\": true, \"cap\": 150}}'::jsonb "
                    "WHERE tenant_id = %s AND outbox_id = ANY(%s::uuid[])",
                    (T1, [o1_oid, o2_oid]),
                )
                # Enqueue the 2-human urgent evacuation WITH a prior aggregate_cap_hold
                cur.execute(
                    "INSERT INTO spine.outbox (tenant_id, side_effect_type, payload_ref, created_at) "
                    "VALUES (%s, 'notice.dispatch', %s, %s) RETURNING outbox_id",
                    (
                        T1,
                        json.dumps({
                            "notice_id": twoh_nid,
                            "aggregate_cap_hold": {"held": True, "cap": 150},
                        }),
                        g6_clock - timedelta(minutes=2),
                    ),
                )
                twoh_oid = str(cur.fetchone()[0])
            batch_f2a = dispatch.prioritize_pending_dispatches(
                self.app,
                tenant_id=T1,
                now=g6_clock,
                ordinary_max_per_beat=2,
            )
            self.assertEqual(
                [it.outbox_id for it in batch_f2a.scheduled],
                [twoh_oid, o3_oid],
            )
            self.assertEqual(batch_f2a.deferred_ordinary, ())

            # [P1]-F2(b): 2 unheld ordinary (O3, O4) + 2 two-human cap-held ordinary
            # -> ORDINARY_MAX_PER_BEAT = 2 caps total ordinary scheduled to 2 and
            # defers the other 2 (never leaving them to worker orphan tail).
            _, o4_oid = self._approved_outbox_notice(
                sfx="g6-o4",
                people=1,
                urgency="routine",
                safety_adjacent=False,
                now=g6_clock - timedelta(seconds=90),
            )
            twoh_ord_oids = []
            for idx, ord_sfx in enumerate(("g6-2ho1", "g6-2ho2")):
                space_o = f"space-p3-{ord_sfx}"
                with self.conn.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                    cur.execute(
                        "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'triaged') "
                        "RETURNING card_id",
                        (T1,),
                    )
                    c_o = str(cur.fetchone()[0])
                    cur.execute(
                        "INSERT INTO spine.memberships (tenant_id, member_ref, "
                        "entity_ref, relation, valid_from, source, as_of, mirrored_at) "
                        "VALUES (%s, %s, %s, 'residence', %s, 'sis.housing', %s, %s) "
                        "ON CONFLICT DO NOTHING",
                        (
                            T1,
                            f"p3-{ord_sfx}-{self._clock_day}-000",
                            space_o,
                            g6_clock - timedelta(days=30),
                            g6_clock - timedelta(hours=1),
                            g6_clock,
                        ),
                    )
                d_o = assess_and_draft(
                    self.conn,
                    tenant_id=T1,
                    card_id=c_o,
                    entities=[space_o],
                    owner_ref="ops-lead",
                    urgency="routine",
                    safety_adjacent=False,
                    now=g6_clock - timedelta(seconds=60 - idx * 10),
                )
                n_o = d_o["notice_id"]
                with self.conn.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                    cur.execute(
                        "SELECT snapshot_id FROM spine.impact_snapshots "
                        "WHERE tenant_id = %s AND card_id = %s "
                        "ORDER BY created_at DESC, snapshot_id DESC LIMIT 1",
                        (T1, c_o),
                    )
                    s_o = str(cur.fetchone()[0])
                art_o = rendering_artifact(
                    self.conn, tenant_id=T1, snapshot_id=s_o, notice_id=n_o
                )
                art_o["second_approval"] = {"approver_ref": "dean-patel"}
                with self.conn.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                    cur.execute(
                        "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, "
                        "reason, rendering_hash, artifact) "
                        "VALUES (%s, %s, %s, %s, %s, %s) RETURNING approval_id",
                        (
                            T1,
                            c_o,
                            "dean-rivera",
                            "Two-human ordinary cap-hold rate-bound witness",
                            artifact_hash(art_o),
                            json.dumps(art_o),
                        ),
                    )
                    appr_o = cur.fetchone()[0]
                    cur.execute(
                        "UPDATE spine.notices SET state = 'approved', approval_id = %s "
                        "WHERE tenant_id = %s AND notice_id = %s AND state = 'draft'",
                        (appr_o, T1, n_o),
                    )
                    cur.execute(
                        "INSERT INTO spine.outbox (tenant_id, side_effect_type, payload_ref, created_at) "
                        "VALUES (%s, 'notice.dispatch', %s, %s) RETURNING outbox_id",
                        (
                            T1,
                            json.dumps({
                                "notice_id": n_o,
                                "aggregate_cap_hold": {"held": True, "cap": 150},
                            }),
                            g6_clock - timedelta(seconds=60 - idx * 10),
                        ),
                    )
                    twoh_ord_oids.append(str(cur.fetchone()[0]))
            batch_f2b = dispatch.prioritize_pending_dispatches(
                self.app,
                tenant_id=T1,
                now=g6_clock,
                ordinary_max_per_beat=2,
            )
            self.assertEqual(
                [it.outbox_id for it in batch_f2b.scheduled],
                [twoh_oid, o3_oid, o4_oid],
            )
            self.assertEqual(
                [it.outbox_id for it in batch_f2b.deferred_ordinary],
                twoh_ord_oids,
            )
        finally:
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                cur.execute(
                    "UPDATE spine.outbox SET state = 'dead_letter' "
                    "WHERE tenant_id = %s AND state = 'pending' "
                    "  AND side_effect_type = 'notice.dispatch'",
                    (T1,),
                )
            se.stand_down_serious_event_mode(
                self.app,
                tenant_id=T1,
                mode_id=ep.mode_id,
                actor_ref="dean-rivera",
                reason="Gate 6 windowed aggregate cap composition witness complete",
                now=g6_clock + timedelta(minutes=1),
            )


if __name__ == "__main__":
    unittest.main()
