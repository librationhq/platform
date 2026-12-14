"""Wave L-1a live PG18 regression tests: serious-event mode, aggregate cap, & damper.

Runs under the unprivileged runtime role `spine_app` (NOSUPERUSER, NOBYPASSRLS,
FORCE RLS) against migrations 0001..0154.

Covers live-PG18 behavior for Wave L-1a:
  - #2683 [P0]: REPEATABLE READ refusal on activate/renew/stand-down;
                concurrent operator deactivation serialization under READ COMMITTED;
                IDLE/autocommit guard on evaluate_notice_dispatch_posture and
                order_pending_outbox_items.
  - #2685 [P0]: PG 0075-valid non-IANA timezone abbreviations ('EDT', 'PST')
                never crash urgent/critical/safety_adjacent/harm_correction
                posture evaluation when serious-event mode is active.
  - #2687 [P1]: E10.6 declaration_revoked unconditional withholding (single
                member AND 100% revoked full audience) even on critical
                life-safety notices under active serious-event mode.
  - #2688 [P2]: mode=None cap parity (honors 2-human approval and raised
                blast_radius_cap for ordinary notices); unified equal-depth
                multi-seed zoned tie-breaking between
                _active_mode_for_notice_on_cursor and
                _resolve_notice_zones_on_cursor.
  - #2700 [P2]: Deterministic multi-episode degrade.exited staging order in
                expire_serious_event_modes.
  - #2710 [P2]: Reserved system scopes ('campus', 'intake.damper') refused on
                activation; damper.read_throttle_log excludes card-free
                degrade.entered rows carrying mode='serious_event'.
  - #2804 [P1]: Strict JSONB aggregate_cap_hold predicate ignores string
                'held': 'true' coercion in check_windowed_aggregate_cap and
                order_pending_outbox_items; dead_letter hold ignored.

Fictional data only (555-01xx, @example.edu). Explicit clocks throughout.
"""
from __future__ import annotations

import json
import pathlib
import sys
import threading
import unittest
import uuid
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.intake import damper  # noqa: E402
from packages.spine.notify import aggregate_cap as agg  # noqa: E402
from packages.spine.notify import dispatch, serious_event as se  # noqa: E402
from packages.spine.notify.compose import (  # noqa: E402
    artifact_hash,
    record_approval,
    rendering_artifact,
)
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
RELEASE = "wave-l1a-graph/v1"
BASE_QUIET_NOW = datetime(2026, 9, 10, 6, 30, tzinfo=timezone.utc)  # 02:30 EDT

#: Concrete dialable fictional 555-01xx numbers (no split numeric prefixes).
FICTIONAL_PHONES = (
    "+12015550181",
    "+12015550182",
    "+12015550183",
    "+12015550184",
    "+12015550185",
    "+12015550186",
    "+12015550187",
    "+12015550188",
    "+12015550189",
)


class WaveL1aSeriousEventHardeningPGTest(unittest.TestCase):
    LOGIN = "wave_l1a_se_app"

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        cls.login = cls.LOGIN
        cls.login_password = "wave-l1a-fictional"
        cls._clock_day = 0

        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "UPDATE spine.tenants SET timezone = 'America/New_York' "
                "WHERE tenant_id = %s",
                (T1,),
            )
            cur.execute(
                "SELECT release_id FROM spine.ontology_types WHERE kind = 'edge' LIMIT 1"
            )
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s, 'graph', 'founder (L1a fixture)', "
                "'2026-09-10', 'Wave L-1a hardening graph') "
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
                    '{"source":"synthetic fixture","ingestion_run":"wave-l1a"}',
                ),
            )
            for bldg, label in (
                ("bldg-l1a-alpha", "Alpha Hall (L1a)"),
                ("bldg-l1a-beta", "Beta Hall (L1a)"),
            ):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s, %s, %s, %s, 'building', %s, 'asserted_fact', "
                    "'{\"source_document\":\"plan.pdf\"}') ON CONFLICT DO NOTHING",
                    (T1, RELEASE, cls.ontology, bldg, label),
                )
            for sp, parent in (
                ("space-l1a-a1", "bldg-l1a-alpha"),
                ("space-l1a-b1", "bldg-l1a-beta"),
                ("space-l1a-tz", "bldg-l1a-alpha"),
                ("space-l1a-rev", "bldg-l1a-alpha"),
                ("space-l1a-cap", "bldg-l1a-alpha"),
                ("space-l1a-jsonb-str", "bldg-l1a-alpha"),
                ("space-l1a-jsonb-dl", "bldg-l1a-alpha"),
            ):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s, %s, %s, %s, 'space', %s, 'asserted_fact', "
                    "'{\"source_document\":\"plan.pdf\"}') ON CONFLICT DO NOTHING",
                    (T1, RELEASE, cls.ontology, sp, f"L1a Space {sp}"),
                )
                cur.execute(
                    "INSERT INTO spine.graph_edges (tenant_id, release_id, "
                    "ontology_release, edge_type, src_node, dst_node, "
                    "epistemic_class, provenance, attrs) VALUES "
                    "(%s, %s, %s, 'contains', %s, %s, 'asserted_fact', "
                    "'{\"source_document\":\"plan.pdf\"}', '{}'::jsonb) "
                    "ON CONFLICT DO NOTHING",
                    (T1, RELEASE, cls.ontology, parent, sp),
                )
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

    def _app_conn(self, tenant_id: str = T1, *, autocommit: bool = True):
        conn = psycopg.connect(self._app_dsn(), autocommit=autocommit)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute("SET ROLE spine_app")
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
        if not autocommit:
            conn.commit()
        return conn

    def _next_now(self) -> datetime:
        self.__class__._clock_day += 1
        return BASE_QUIET_NOW + timedelta(days=self.__class__._clock_day)

    def _stand_down_all_live(self, conn, now: datetime) -> None:
        live = se.active_serious_event_modes(conn, tenant_id=T1, now=now)
        for ep in live:
            se.stand_down_serious_event_mode(
                conn,
                tenant_id=T1,
                mode_id=ep.mode_id,
                actor_ref="dean-rivera",
                reason="Test cleanup stand-down",
                now=now,
            )

    def _create_approved_notice(
        self,
        *,
        space: str,
        multi_seeds: list[str] | None = None,
        urgency: str = "urgent",
        safety_adjacent: bool = True,
        member_prefix: str = "l1a",
        people: int = 1,
        phone_index: int = 0,
        use_declaration: bool = False,
        revoke_declaration: bool = False,
        two_human: bool = False,
        now: datetime,
    ) -> tuple[str, str]:
        """Create a real assessed, approved, outbox-armed notice; return `(notice_id, outbox_id)`."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'triaged') "
                "RETURNING card_id",
                (T1,),
            )
            card_id = str(cur.fetchone()[0])
            for i in range(people):
                mref = f"{member_prefix}-{self._clock_day}-{i:03d}@example.edu"
                phone = FICTIONAL_PHONES[(phone_index + i) % len(FICTIONAL_PHONES)]
                cur.execute(
                    "INSERT INTO spine.member_contacts "
                    "(tenant_id, member_ref, channel, endpoint, opted_out, source, as_of, mirrored_at) "
                    "VALUES (%s, %s, 'sms', %s, false, 'sis.housing', %s, %s), "
                    "       (%s, %s, 'email', %s, false, 'sis.housing', %s, %s) "
                    "ON CONFLICT DO NOTHING",
                    (T1, mref, phone, now, now, T1, mref, mref, now, now),
                )
                if use_declaration:
                    cur.execute(
                        "INSERT INTO spine.declared_dependencies "
                        "(tenant_id, member_ref, target_ref, target_kind, relation, placed_at, revoked_at) "
                        "VALUES (%s, %s, %s, 'space', 'residence', %s, NULL) "
                        "RETURNING dep_id",
                        (T1, mref, space, now - timedelta(days=2)),
                    )
                    dep_id = cur.fetchone()[0]
                else:
                    cur.execute(
                        "INSERT INTO spine.memberships (tenant_id, member_ref, "
                        "entity_ref, relation, valid_from, source, as_of, mirrored_at) "
                        "VALUES (%s, %s, %s, 'residence', %s, 'sis.housing', %s, %s) "
                        "ON CONFLICT DO NOTHING",
                        (T1, mref, space, now - timedelta(days=30), now - timedelta(hours=1), now),
                    )
                    dep_id = None

        # Single-place template law (`templates.py:316`) requires 1 entity on draft.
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
        notice_id = drafted["notice_id"]

        # For multi-seed tie-break probes, append a fresh multi-seed impact snapshot
        # on the same card before approval so `record_approval` signs it cleanly.
        if multi_seeds is not None:
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                cur.execute(
                    "INSERT INTO spine.impact_snapshots ("
                    "    tenant_id, card_id, criteria_version, graph_release_ref, "
                    "    memberships_digest, threshold_versions, recipient_count, "
                    "    inclusion_traces, seeds, harm_correction, created_at"
                    ") "
                    "SELECT tenant_id, card_id, criteria_version, graph_release_ref, "
                    "       memberships_digest, threshold_versions, recipient_count, "
                    "       inclusion_traces, %s::text[], harm_correction, "
                    "       created_at + interval '1 second' "
                    "FROM spine.impact_snapshots "
                    "WHERE tenant_id = %s AND card_id = %s "
                    "ORDER BY created_at DESC, snapshot_id DESC LIMIT 1",
                    (multi_seeds, T1, card_id),
                )

        if two_human:
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                cur.execute(
                    "SELECT snapshot_id FROM spine.impact_snapshots "
                    "WHERE tenant_id = %s AND card_id = %s "
                    "ORDER BY created_at DESC, snapshot_id DESC LIMIT 1",
                    (T1, card_id),
                )
                snap_id = str(cur.fetchone()[0])
            art = rendering_artifact(
                self.conn, tenant_id=T1, snapshot_id=snap_id, notice_id=notice_id
            )
            art["second_approval"] = {"approver_ref": "dean-patel"}
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                cur.execute(
                    "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, "
                    "reason, rendering_hash, artifact) "
                    "VALUES (%s, %s, 'dean-rivera', 'L1a two-human witness', %s, %s) "
                    "RETURNING approval_id",
                    (T1, card_id, artifact_hash(art), json.dumps(art)),
                )
                approval_id = cur.fetchone()[0]
                cur.execute(
                    "UPDATE spine.notices SET state = 'approved', approval_id = %s "
                    "WHERE tenant_id = %s AND notice_id = %s AND state = 'draft'",
                    (approval_id, T1, notice_id),
                )
        else:
            record_approval(
                self.conn,
                tenant_id=T1,
                notice_id=notice_id,
                approver_ref="dean-rivera",
                reason=f"L1a witness approval for {member_prefix}",
            )

        if use_declaration and revoke_declaration and dep_id is not None:
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                cur.execute(
                    "UPDATE spine.declared_dependencies SET revoked_at = %s "
                    "WHERE tenant_id = %s AND dep_id = %s",
                    (now + timedelta(seconds=10), T1, dep_id),
                )

        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, payload_ref, created_at) "
                "VALUES (%s, 'notice.dispatch', %s, %s) RETURNING outbox_id",
                (T1, json.dumps({"notice_id": notice_id}), now),
            )
            outbox_id = str(cur.fetchone()[0])
        return notice_id, outbox_id

    def test_2683_pg_repeatable_read_refused_and_idle_autocommit_enforced(self):
        conn = self._app_conn()
        now = self._next_now()
        self._stand_down_all_live(conn, now)

        ep = se.activate_serious_event_mode(
            conn,
            tenant_id=T1,
            actor_ref="dean-rivera",
            reason="L1a baseline live episode",
            now=now,
            ttl_minutes=60,
            scope_zone="bldg-l1a-alpha",
        )
        self.addCleanup(self._stand_down_all_live, conn, now + timedelta(minutes=1))

        rr_conn = self._app_conn()
        with rr_conn.cursor() as cur:
            cur.execute(
                "SET SESSION CHARACTERISTICS AS TRANSACTION ISOLATION LEVEL REPEATABLE READ"
            )
        with self.assertRaisesRegex(ValueError, "READ COMMITTED"):
            se.activate_serious_event_mode(
                rr_conn,
                tenant_id=T1,
                actor_ref="dean-rivera",
                reason="Must fail under REPEATABLE READ",
                now=now + timedelta(minutes=1),
                ttl_minutes=30,
                scope_zone="bldg-l1a-beta",
            )
        with self.assertRaisesRegex(ValueError, "READ COMMITTED"):
            se.renew_serious_event_mode(
                rr_conn,
                tenant_id=T1,
                mode_id=ep.mode_id,
                actor_ref="dean-rivera",
                reason="Renew must fail under REPEATABLE READ",
                now=now + timedelta(minutes=5),
                ttl_minutes=30,
            )
        with self.assertRaisesRegex(ValueError, "READ COMMITTED"):
            se.stand_down_serious_event_mode(
                rr_conn,
                tenant_id=T1,
                mode_id=ep.mode_id,
                actor_ref="dean-rivera",
                reason="Stand-down must fail under REPEATABLE READ",
                now=now + timedelta(minutes=5),
            )

        non_ac = self._app_conn(autocommit=False)
        with self.assertRaisesRegex(se.SeriousEventError, "autocommit|IDLE"):
            se.order_pending_outbox_items(non_ac, tenant_id=T1, now=now)
        with self.assertRaisesRegex(se.SeriousEventError, "autocommit|IDLE"):
            se.evaluate_notice_dispatch_posture(
                non_ac, tenant_id=T1, notice_id=str(uuid.uuid4()), now=now
            )

        # Concurrent operator deactivation serializes behind operators FOR SHARE lock
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, "
                "password_hash, active) VALUES (%s, 'l1a-race-approver', "
                "'Race Approver (fictional)', crypt('meridian-sandbox', gen_salt('bf')), "
                "true) ON CONFLICT (tenant_id, handle) DO UPDATE SET active = true",
                (T1,),
            )
            cur.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) "
                "VALUES (%s, 'l1a-race-approver', 'approver', 'bldg-l1a-beta', 'fixture:l1a') "
                "ON CONFLICT DO NOTHING",
                (T1,),
            )
        locker = psycopg.connect(db_util.DSN, autocommit=False)
        self.addCleanup(locker.close)
        with locker.cursor() as lcur:
            lcur.execute("SELECT set_config('app.tenant_id', %s, true)", (T1,))
            lcur.execute(
                "UPDATE spine.operators SET active = false "
                "WHERE tenant_id = %s AND handle = 'l1a-race-approver'",
                (T1,),
            )

        outcome: list[object] = []

        def _worker():
            c = psycopg.connect(self._app_dsn(), autocommit=True)
            try:
                with c.cursor() as cur:
                    cur.execute("SET ROLE spine_app")
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                se.activate_serious_event_mode(
                    c,
                    tenant_id=T1,
                    actor_ref="l1a-race-approver",
                    reason="Concurrent race activation",
                    now=now + timedelta(minutes=2),
                    ttl_minutes=30,
                    scope_zone="bldg-l1a-beta",
                )
                outcome.append("ADMITTED")
            except Exception as exc:
                outcome.append(exc)
            finally:
                c.close()

        t = threading.Thread(target=_worker)
        t.start()
        t.join(timeout=0.4)
        self.assertTrue(t.is_alive(), "activation must block behind concurrent operator update")
        locker.commit()
        t.join(timeout=5.0)
        self.assertFalse(t.is_alive())
        self.assertEqual(len(outcome), 1)
        self.assertIsInstance(outcome[0], se.SeriousEventUnauthorized)

    def test_2685_pg_non_iana_0075_timezone_abbreviations_deliver_life_safety(self):
        conn = self._app_conn()
        now = self._next_now()
        self._stand_down_all_live(conn, now)
        se.activate_serious_event_mode(
            conn,
            tenant_id=T1,
            actor_ref="dean-rivera",
            reason="L1a timezone evacuation witness",
            now=now,
            ttl_minutes=60,
        )
        self.addCleanup(self._stand_down_all_live, conn, now + timedelta(minutes=1))

        def _restore_tz():
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                cur.execute(
                    "UPDATE spine.tenants SET timezone = 'America/New_York' "
                    "WHERE tenant_id = %s",
                    (T1,),
                )

        self.addCleanup(_restore_tz)
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "UPDATE spine.tenants SET timezone = 'EDT' WHERE tenant_id = %s",
                (T1,),
            )

        urg_nid, _ = self._create_approved_notice(
            space="space-l1a-tz",
            urgency="critical",
            safety_adjacent=True,
            member_prefix="tz-evac",
            phone_index=0,
            now=now,
        )
        plan = dispatch.evaluate_serious_event_posture(
            conn, tenant_id=T1, notice_id=urg_nid, now=now + timedelta(minutes=1)
        )
        self.assertTrue(plan.mode_applied)
        self.assertTrue(all(not ch.refused and ch.deferred_until is None for ch in plan.channels))

    def test_2687_pg_declaration_revoked_unconditionally_withheld(self):
        conn = self._app_conn()
        now = self._next_now()
        self._stand_down_all_live(conn, now)
        se.activate_serious_event_mode(
            conn,
            tenant_id=T1,
            actor_ref="dean-rivera",
            reason="L1a E10.6 revocation witness",
            now=now,
            ttl_minutes=60,
        )
        self.addCleanup(self._stand_down_all_live, conn, now + timedelta(minutes=1))

        rev_nid, _ = self._create_approved_notice(
            space="space-l1a-rev",
            urgency="critical",
            safety_adjacent=True,
            member_prefix="revoked-decl",
            phone_index=1,
            use_declaration=True,
            revoke_declaration=True,
            now=now,
        )
        revoked_member = f"revoked-decl-{self._clock_day}-000@example.edu"
        for mref in (revoked_member, None):
            with self.subTest(member_ref=mref):
                plan = dispatch.evaluate_serious_event_posture(
                    conn,
                    tenant_id=T1,
                    notice_id=rev_nid,
                    now=now + timedelta(minutes=1),
                    member_ref=mref,
                )
                self.assertTrue(plan.consent_suppressed)
                self.assertFalse(plan.stop_override_granted)
                self.assertFalse(plan.mode_applied)
                self.assertTrue(all(ch.refused for ch in plan.channels))

    def test_2688_pg_mode_none_cap_parity_and_unified_multi_seed_tie_break(self):
        conn = self._app_conn()
        now = self._next_now()
        self._stand_down_all_live(conn, now)

        nid_2h, _ = self._create_approved_notice(
            space="space-l1a-cap",
            urgency="routine",
            safety_adjacent=False,
            member_prefix="cap-2h",
            people=160,
            phone_index=2,
            two_human=True,
            now=now,
        )
        plan_2h = dispatch.evaluate_serious_event_posture(
            conn, tenant_id=T1, notice_id=nid_2h, now=now + timedelta(minutes=1)
        )
        self.assertFalse(plan_2h.mode_applied)
        self.assertEqual(plan_2h.lane, se.LANE_ORDINARY)

        ep_alpha = se.activate_serious_event_mode(
            conn,
            tenant_id=T1,
            actor_ref="dean-rivera",
            reason="Alpha incident first",
            now=now,
            ttl_minutes=60,
            scope_zone="bldg-l1a-alpha",
        )
        se.activate_serious_event_mode(
            conn,
            tenant_id=T1,
            actor_ref="dean-rivera",
            reason="Beta incident second",
            now=now + timedelta(minutes=2),
            ttl_minutes=60,
            scope_zone="bldg-l1a-beta",
        )
        self.addCleanup(self._stand_down_all_live, conn, now + timedelta(minutes=3))

        multi_nid, _ = self._create_approved_notice(
            space="space-l1a-a1",
            multi_seeds=["space-l1a-a1", "space-l1a-b1"],
            urgency="urgent",
            safety_adjacent=True,
            member_prefix="multi-seed",
            phone_index=3,
            now=now + timedelta(minutes=3),
        )
        with conn.cursor() as cur:
            resolved_mode = se._active_mode_for_notice_on_cursor(
                cur, tenant_id=T1, notice_id=multi_nid, now_utc=now + timedelta(minutes=4)
            )
            resolved_zones = se._resolve_notice_zones_on_cursor(
                cur,
                tenant_id=T1,
                notice_ids=[multi_nid],
                active_zones=["bldg-l1a-alpha", "bldg-l1a-beta"],
            )
        self.assertIsNotNone(resolved_mode)
        self.assertEqual(resolved_mode.mode_id, ep_alpha.mode_id)
        self.assertEqual(resolved_mode.scope_zone, "bldg-l1a-alpha")
        self.assertEqual(resolved_zones[multi_nid], "bldg-l1a-alpha")

    def test_2700_and_2710_pg_deterministic_expiry_order_and_damper_exclusion(self):
        conn = self._app_conn()
        now = self._next_now()
        self._stand_down_all_live(conn, now)

        for reserved in ("campus", "intake.damper", "INTAKE.DAMPER"):
            with self.assertRaises(se.SeriousEventError):
                se.activate_serious_event_mode(
                    conn,
                    tenant_id=T1,
                    actor_ref="dean-rivera",
                    reason="Reserved scope attempt",
                    now=now,
                    ttl_minutes=30,
                    scope_zone=reserved,
                )

        marker_id = str(uuid.uuid4())
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
                "VALUES (%s, NULL, 'degrade.entered', %s::jsonb)",
                (
                    T1,
                    json.dumps({
                        "mode": "serious_event",
                        "scope": "intake.damper",
                        "mode_id": marker_id,
                        "window": {"ttl_minutes": 30},
                        "_actor": {"type": "human", "ref": "dean-rivera"},
                    }),
                ),
            )
        logs = damper.read_throttle_log(conn, tenant_id=T1, limit=50)
        self.assertFalse(
            any(isinstance(rec.get("window"), dict) for rec in logs),
            f"serious_event degrade.entered leaked into throttle log: {logs}",
        )

        ep1 = se.activate_serious_event_mode(
            conn,
            tenant_id=T1,
            actor_ref="dean-rivera",
            reason="Beta expires at +10m",
            now=now,
            ttl_minutes=10,
            scope_zone="bldg-l1a-beta",
        )
        ep2 = se.activate_serious_event_mode(
            conn,
            tenant_id=T1,
            actor_ref="dean-rivera",
            reason="Alpha expires at +10m",
            now=now,
            ttl_minutes=10,
            scope_zone="bldg-l1a-alpha",
        )
        expired = se.expire_serious_event_modes(
            conn, tenant_id=T1, now=now + timedelta(minutes=15)
        )
        expected_ids = sorted([ep1.mode_id, ep2.mode_id])
        self.assertEqual([ep.mode_id for ep in expired], expected_ids)
        with conn.cursor() as cur:
            cur.execute(
                "SELECT payload->>'mode_id' FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal = 'degrade.exited' "
                "  AND payload->>'mode_id' = ANY(%s) "
                "ORDER BY staging_seq ASC",
                (T1, expected_ids),
            )
            staged_ids = [r[0] for r in cur.fetchall()]
        self.assertEqual(staged_ids, expected_ids)

    def test_2804_pg_strict_jsonb_held_predicate_and_dead_letter_exclusion(self):
        conn = self._app_conn()
        now = self._next_now()
        self._stand_down_all_live(conn, now)

        nid_str, oid_str = self._create_approved_notice(
            space="space-l1a-jsonb-str",
            urgency="routine",
            safety_adjacent=False,
            member_prefix="jsonb-str",
            phone_index=4,
            now=now,
        )
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "UPDATE spine.outbox "
                "SET payload_ref = payload_ref || jsonb_build_object("
                "    'aggregate_cap_hold', jsonb_build_object('held', 'true')) "
                "WHERE tenant_id = %s AND outbox_id = %s",
                (T1, oid_str),
            )
        with conn.cursor() as cur:
            dec, _ = agg.check_windowed_aggregate_cap(
                cur,
                tenant_id=T1,
                notice_id=nid_str,
                cap=150,
                window_seconds=86400,
                window_clock=now + timedelta(minutes=1),
            )
        self.assertTrue(dec.allowed)
        self.assertFalse(dec.held_prior)

        batch = se.order_pending_outbox_items(
            conn, tenant_id=T1, now=now + timedelta(minutes=1)
        )
        self.assertIn(oid_str, [it.outbox_id for it in batch.scheduled])

        nid_dl, oid_dl = self._create_approved_notice(
            space="space-l1a-jsonb-dl",
            urgency="routine",
            safety_adjacent=False,
            member_prefix="jsonb-dl",
            phone_index=5,
            now=now,
        )
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "UPDATE spine.outbox "
                "SET state = 'dead_letter', "
                "    payload_ref = payload_ref || jsonb_build_object("
                "        'aggregate_cap_hold', jsonb_build_object('held', true)) "
                "WHERE tenant_id = %s AND outbox_id = %s",
                (T1, oid_dl),
            )
        with conn.cursor() as cur:
            dec_dl, _ = agg.check_windowed_aggregate_cap(
                cur,
                tenant_id=T1,
                notice_id=nid_dl,
                cap=150,
                window_seconds=86400,
                window_clock=now + timedelta(minutes=1),
            )
        self.assertTrue(dec_dl.allowed)
        self.assertFalse(dec_dl.held_prior)

    def test_p1_pg_order_pending_outbox_items_dedups_case_variant_rows_and_preserves_sibling_hold(self):
        """Local Attacker [P1]: uppercase+lowercase duplicate pending outbox
        rows (allowed by 0097 raw-text unique index) deduplicate cleanly to the
        earliest row without crashing schedule_pending_notices(), and a held
        sibling row blocks an unheld duplicate row for the same notice_id."""
        conn = self._app_conn()
        now = self._next_now()
        self._stand_down_all_live(conn, now)

        # 1) Unheld duplicate uppercase + lowercase pending rows -> deduped to earliest
        nid_u, oid_u_lower = self._create_approved_notice(
            space="space-l1a-a1",
            urgency="urgent",
            safety_adjacent=True,
            member_prefix="dup-unheld",
            phone_index=6,
            now=now,
        )
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, payload_ref, created_at) "
                "VALUES (%s, 'notice.dispatch', %s::jsonb, %s) RETURNING outbox_id",
                (T1, json.dumps({"notice_id": nid_u.upper()}), now + timedelta(seconds=5)),
            )
            oid_u_upper = str(cur.fetchone()[0])

        # 2) Duplicate pending rows where earlier lowercase row is unheld, later uppercase row is held -> BOTH excluded!
        nid_h, oid_h_lower = self._create_approved_notice(
            space="space-l1a-a1",
            urgency="routine",
            safety_adjacent=False,
            member_prefix="dup-held",
            phone_index=7,
            now=now + timedelta(seconds=10),
        )
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, payload_ref, created_at) "
                "VALUES (%s, 'notice.dispatch', %s::jsonb, %s) RETURNING outbox_id",
                (
                    T1,
                    json.dumps({
                        "notice_id": nid_h.upper(),
                        "aggregate_cap_hold": {"held": True, "cap": 150},
                    }),
                    now + timedelta(seconds=15),
                ),
            )
            oid_h_upper = str(cur.fetchone()[0])

        batch = se.order_pending_outbox_items(
            conn, tenant_id=T1, now=now + timedelta(minutes=1)
        )
        sched_oids = [it.outbox_id for it in batch.scheduled]
        self.assertIn(oid_u_lower, sched_oids)
        self.assertNotIn(oid_u_upper, sched_oids)
        self.assertNotIn(oid_h_lower, sched_oids)
        self.assertNotIn(oid_h_upper, sched_oids)

    def test_r2_p1_1_pg_legacy_0154_persisted_rows_never_brick_reads_stand_down_expiry_or_activation(self):
        """[P1-1]: Persisted 0154-valid legacy rows carrying reserved scope_zone
        ('intake.damper', 'campus') or newly-banned blank fillers (U+16FE4,
        U+1D159) MUST hydrate cleanly through active_serious_event_modes,
        list_serious_event_episodes, order_pending_outbox_items,
        stand_down_serious_event_mode, expire_serious_event_modes, and never
        block subsequent campus-wide activation."""
        conn = self._app_conn()
        now = self._next_now()
        self._stand_down_all_live(conn, now)

        act_live = now - timedelta(minutes=10)
        exp_live = act_live + timedelta(minutes=60)
        act_elapsed = now - timedelta(minutes=70)
        exp_elapsed = act_elapsed + timedelta(minutes=60)

        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            # 1) Legacy live row with reserved scope_zone='intake.damper'
            cur.execute(
                "INSERT INTO spine.serious_event_modes "
                "(tenant_id, activated_by, reason, scope_zone, activated_at, ttl_minutes, expires_at) "
                "VALUES (%s, 'dean-rivera', 'Legacy damper scope episode', 'intake.damper', %s, 60, %s) "
                "RETURNING mode_id",
                (T1, act_live, exp_live),
            )
            mid_damper = str(cur.fetchone()[0])

            # 2) Legacy live row with reserved scope_zone='campus' and U+16FE4 reason
            cur.execute(
                "INSERT INTO spine.serious_event_modes "
                "(tenant_id, activated_by, reason, scope_zone, activated_at, ttl_minutes, expires_at) "
                "VALUES (%s, 'dean-rivera', %s, 'campus', %s, 60, %s) "
                "RETURNING mode_id",
                (T1, "\U00016fe4", act_live, exp_live),
            )
            mid_campus = str(cur.fetchone()[0])

            # 3) Legacy elapsed campus-wide row (scope_zone IS NULL) with U+1D159 reason
            cur.execute(
                "INSERT INTO spine.serious_event_modes "
                "(tenant_id, activated_by, reason, scope_zone, activated_at, ttl_minutes, expires_at) "
                "VALUES (%s, 'dean-rivera', %s, NULL, %s, 60, %s) "
                "RETURNING mode_id",
                (T1, "\U0001d159", act_elapsed, exp_elapsed),
            )
            mid_elapsed_cw = str(cur.fetchone()[0])

        # Reads succeed without crashing
        live_modes = se.active_serious_event_modes(conn, tenant_id=T1, now=now)
        live_ids = {ep.mode_id for ep in live_modes}
        self.assertIn(mid_damper, live_ids)
        self.assertIn(mid_campus, live_ids)

        all_eps = se.list_serious_event_episodes(conn, tenant_id=T1, limit=50)
        all_ids = {ep.mode_id for ep in all_eps}
        self.assertTrue({mid_damper, mid_campus, mid_elapsed_cw}.issubset(all_ids))

        # Pending outbox ordering succeeds with live legacy rows present
        batch = se.order_pending_outbox_items(conn, tenant_id=T1, now=now)
        self.assertIsNotNone(batch)

        # Even when a graph node literally named 'campus' is an ancestor of a notice's
        # seed, _active_mode_for_notice_on_cursor() excludes legacy reserved scope_zone='campus'
        # so evaluate_notice_dispatch_posture() succeeds cleanly without crashing!
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance) VALUES "
                "(%s, %s, %s, 'campus', 'building', 'Campus Root (L1a)', 'asserted_fact', "
                "'{\"source_document\":\"plan.pdf\"}') ON CONFLICT DO NOTHING",
                (T1, RELEASE, self.ontology),
            )
            cur.execute(
                "INSERT INTO spine.graph_edges (tenant_id, release_id, "
                "ontology_release, edge_type, src_node, dst_node, "
                "epistemic_class, provenance, attrs) VALUES "
                "(%s, %s, %s, 'contains', 'campus', 'bldg-l1a-alpha', 'asserted_fact', "
                "'{\"source_document\":\"plan.pdf\"}', '{}'::jsonb) "
                "ON CONFLICT DO NOTHING",
                (T1, RELEASE, self.ontology),
            )
        legacy_posture_nid, _ = self._create_approved_notice(
            space="space-l1a-a1",
            urgency="urgent",
            safety_adjacent=True,
            member_prefix="legacy-campus-node",
            phone_index=8,
            now=now,
        )
        posture_with_legacy = se.evaluate_notice_dispatch_posture(
            conn, tenant_id=T1, notice_id=legacy_posture_nid, now=now + timedelta(seconds=5)
        )
        self.assertFalse(posture_with_legacy.mode_applied)
        self.assertIsNone(posture_with_legacy.serious_event_mode_id)

        # Renewing a legacy reserved-scope row ('intake.damper') is refused with
        # SeriousEventRefused directing stand-down + fresh activation
        with self.assertRaisesRegex(se.SeriousEventRefused, "stand it down"):
            se.renew_serious_event_mode(
                conn,
                tenant_id=T1,
                mode_id=mid_damper,
                actor_ref="dean-rivera",
                reason="Must not renew legacy reserved scope",
                now=now,
                ttl_minutes=30,
            )

        # Stand-down of legacy scope_zone='intake.damper' succeeds
        ended_damper = se.stand_down_serious_event_mode(
            conn,
            tenant_id=T1,
            mode_id=mid_damper,
            actor_ref="dean-rivera",
            reason="Standing down legacy damper scope",
            now=now,
        )
        self.assertEqual(ended_damper.ended_reason, "stood_down")
        self.assertEqual(ended_damper.scope_zone, "intake.damper")

        # Subsequent campus-wide activation succeeds (auto-expiring elapsed U+1D159 row!)
        fresh_cw = se.activate_serious_event_mode(
            conn,
            tenant_id=T1,
            actor_ref="dean-rivera",
            reason="Fresh campus activation after legacy rows",
            now=now + timedelta(minutes=1),
            ttl_minutes=30,
            scope_zone=None,
        )
        self.assertIsNone(fresh_cw.scope_zone)
        self.addCleanup(
            self._stand_down_all_live, conn, now + timedelta(minutes=2)
        )

        # Auto-expiry cleanly closes legacy scope_zone='campus' (U+16FE4) + fresh_cw
        expired = se.expire_serious_event_modes(
            conn, tenant_id=T1, now=now + timedelta(hours=2)
        )
        expired_ids = {ep.mode_id for ep in expired}
        self.assertIn(mid_campus, expired_ids)
        self.assertIn(fresh_cw.mode_id, expired_ids)

    def test_r2_p1_2_pg_require_serious_event_authority_direct_on_idle_autocommit(self):
        """[P1-2]: Public require_serious_event_authority() called directly on
        an autocommit=True idle spine_app connection MUST NOT raise 25P01
        NoActiveSqlTransaction, and enforces approver / shield / active checks."""
        conn = self._app_conn(autocommit=True)
        self.assertTrue(conn.autocommit)
        self.assertEqual(
            conn.info.transaction_status, psycopg.pq.TransactionStatus.IDLE
        )

        # 1) Authorized campus-wide approver succeeds and leaves connection IDLE
        role = se.require_serious_event_authority(
            conn, tenant_id=T1, actor_ref="dean-rivera", scope_zone=None
        )
        self.assertEqual(role, "approver")
        self.assertEqual(
            conn.info.transaction_status, psycopg.pq.TransactionStatus.IDLE
        )

        # 2) Shield officer refused cleanly with SeriousEventUnauthorized (Ruling 140)
        with self.assertRaisesRegex(se.SeriousEventUnauthorized, "Ruling 140"):
            se.require_serious_event_authority(
                conn, tenant_id=T1, actor_ref="shield-officer", scope_zone=None
            )
        self.assertEqual(
            conn.info.transaction_status, psycopg.pq.TransactionStatus.IDLE
        )

        # 3) Deactivated operator refused cleanly with SeriousEventUnauthorized
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, "
                "password_hash, active) VALUES (%s, 'l1a-deact-direct', "
                "'Deactivated Direct (fictional)', crypt('meridian-sandbox', gen_salt('bf')), "
                "false) ON CONFLICT (tenant_id, handle) DO UPDATE SET active = false",
                (T1,),
            )
            cur.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) "
                "VALUES (%s, 'l1a-deact-direct', 'approver', NULL, 'fixture:l1a') "
                "ON CONFLICT DO NOTHING",
                (T1,),
            )
        with self.assertRaises(se.SeriousEventUnauthorized):
            se.require_serious_event_authority(
                conn, tenant_id=T1, actor_ref="l1a-deact-direct", scope_zone=None
            )
        self.assertEqual(
            conn.info.transaction_status, psycopg.pq.TransactionStatus.IDLE
        )


if __name__ == "__main__":
    unittest.main()
