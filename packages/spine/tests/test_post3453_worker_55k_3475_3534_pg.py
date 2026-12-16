"""Post-#3453 Worker Hardening (Batch 55K) — Live PG18 (`spine_app` + `FORCE RLS`) Witnesses.

Verifies against real PostgreSQL 18 under `spine_app` (`NOSUPERUSER`,
`NOBYPASSRLS`, `FORCE ROW LEVEL SECURITY`):
  1. [P2] #3480 — `worker._arm_approved()` SQL:
     - `\\v`/`\\f`-padded confession `snapshot_id` is refused (never armed).
     - Cross-card `snapshot_id`, malformed `snapshot_id`, JSON-null
       `snapshot_id`, and non-object JSONB `ap.artifact` (`[]`, `null`) all fail
       closed (never armed).
     - Existing outbox row carrying `\\v`/`\\f`-padded `notice_id` blocks
       re-arming.
     - Ordinary notice with `\\v`/`\\f`-padded ordinary `snapshot_id`, and
       legacy empty-object `{}` ordinary approval, still arm cleanly.
  2. [P1] #3533 — Canon E9.2 mid-batch serious-event mode suspension on real
     PG18 in both `worker._understand()` (mid-Card-1 before `assess_and_draft`
     and skipping Card 2) and `worker._draft_work_orders()` (after Card 1,
     skipping Card 2).
  3. [P1] #3534 — `worker._connect()` canonicalizes uppercase/braced/`UUID`
     `tenant_id` into PostgreSQL `app.tenant_id` GUC and rejects
     `CrossTenantStr` / forged `object.__new__(uuid.UUID)` / malformed strings
     before connecting.

Fictional data only (`example.edu`, `+12015550172`).
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import json
import pathlib
import sys
import unittest
from unittest import mock
import uuid

ROOT = pathlib.Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.notify.serious_event import activate_serious_event_mode  # noqa: E402
from packages.spine.route.resolve import Assignment  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
T2 = "00000000-0000-4000-8000-000000550099"
T0 = datetime(2026, 12, 16, 12, 0, 0, tzinfo=timezone.utc)


class _CrossTenantStr(str):
    def __new__(cls, raw: str, *, spoof: str):
        obj = super().__new__(cls, raw)
        obj._spoof = spoof
        return obj

    def __str__(self) -> str:
        return self._spoof


class TestPost3453WorkerLivePg(unittest.TestCase):
    """End-to-end PG18 witnesses under `spine_app` (`NOSUPERUSER`, `FORCE RLS`)."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.admin = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.admin.close)
        with cls.admin.cursor() as cur:
            cur.execute("ALTER ROLE spine_app LOGIN PASSWORD 'b55k-worker-pg'")
        cls.addClassCleanup(cls._revoke_app_login)
        cls.app_dsn = (
            f"postgresql://spine_app:b55k-worker-pg@127.0.0.1:"
            f"{db_util.PORT}/postgres"
        )

    @classmethod
    def _revoke_app_login(cls):
        with cls.admin.cursor() as cur:
            cur.execute("ALTER ROLE spine_app NOLOGIN PASSWORD NULL")

    def _app_conn(self, tenant_id: str):
        conn = psycopg.connect(self.app_dsn, autocommit=True)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            who = cur.execute(
                "SELECT current_user, r.rolsuper, r.rolbypassrls "
                "FROM pg_roles r WHERE r.rolname = current_user"
            ).fetchone()
        self.assertEqual(who, ("spine_app", False, False))
        return conn

    def _seed_campus(self, tenant_id: str, slug: str):
        with self.admin.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, %s, %s, true) ON CONFLICT (tenant_id) DO NOTHING",
                (tenant_id, slug, f"{slug} (synthetic)"),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash) "
                "VALUES (%s, 'dean-b55k', 'Dean B55K (fictional)', "
                "crypt('meridian-sandbox', gen_salt('bf'))) "
                "ON CONFLICT (tenant_id, handle) DO NOTHING",
                (tenant_id,),
            )
            cur.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) "
                "VALUES (%s, 'dean-b55k', 'approver', NULL, 'test:b55k') "
                "ON CONFLICT DO NOTHING",
                (tenant_id,),
            )
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, ratified_at, note) "
                "VALUES (%s, 'graph', 'fixture', '2026-12-16', 'b55k fixture') "
                "ON CONFLICT (release_id) DO NOTHING",
                (f"b55k-graph/{tenant_id[-4:]}",),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    def _seed_card(self, conn, tenant_id: str, *, base: str = "active", resolve: str = "owner_assigned") -> str:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, resolve, protect, overlay) "
                "VALUES (%s, %s, %s, 'none', 'none') RETURNING card_id::text",
                (tenant_id, base, resolve),
            )
            return cur.fetchone()[0]

    def _seed_snapshot(self, conn, tenant_id: str, card_id: str, *, harm_correction: bool) -> str:
        release = f"b55k-graph/{tenant_id[-4:]}"
        thresholds = {
            "depth_bound": 2,
            "doubt_expansion": {"doubt": False},
            "freshness_threshold_seconds": 86400,
            "ontology_release": "ont/v1",
            "rules_applied": [],
            "doubt_expansion_ceiling": {
                "consumed": False,
                "ratified_value": "10pct",
                "why": "not consumed",
            },
            "magnitude_seeds": {
                "consumed": False,
                "ratified_value": "5pct",
                "why": "not consumed",
            },
        }
        member_ref = f"member-b55k-{uuid.uuid4().hex[:8]}@example.edu"
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.memberships "
                "(tenant_id, member_ref, entity_ref, relation, valid_from, "
                " source, as_of, mirrored_at) "
                "VALUES (%s, %s, 'space-b55k', 'residence', %s, "
                " 'sis.housing', %s, %s) RETURNING membership_id::text",
                (tenant_id, member_ref, T0 - timedelta(days=30), T0 - timedelta(hours=1), T0),
            )
            mem_id = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.impact_snapshots "
                "(tenant_id, card_id, criteria_version, graph_release_ref, "
                " memberships_digest, threshold_versions, recipient_count, "
                " inclusion_traces, harm_correction) "
                "VALUES (%s, %s::uuid, 'criteria/v1', %s, %s, %s::jsonb, 1, %s::jsonb, %s) "
                "RETURNING snapshot_id::text",
                (
                    tenant_id,
                    card_id,
                    release,
                    b"\x00" * 32,
                    json.dumps(thresholds),
                    json.dumps([{"reason_refs": [mem_id], "high_need": False}]),
                    harm_correction,
                ),
            )
            return cur.fetchone()[0]

    def _seed_approved_notice(
        self, conn, tenant_id: str, card_id: str, *, audience_idx: int, artifact_json: str,
    ) -> str:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx, status) "
                "VALUES (%s, %s::uuid, %s, 'unserved') ON CONFLICT DO NOTHING",
                (tenant_id, card_id, audience_idx),
            )
            cur.execute(
                "INSERT INTO spine.approvals "
                "(tenant_id, card_id, approver_ref, reason, rendering_hash, artifact) "
                "VALUES (%s, %s::uuid, 'dean-b55k', 'fictional approval', %s, %s::jsonb) "
                "RETURNING approval_id::text",
                (tenant_id, card_id, b"\x01" * 32, artifact_json),
            )
            approval_id = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.notices "
                "(tenant_id, card_id, audience_idx, state, owner_ref, "
                " approval_id, expiry, harm_correction) "
                "VALUES (%s, %s::uuid, %s, 'approved', 'dean-b55k', %s::uuid, "
                " now() + interval '2 days', false) "
                "RETURNING notice_id::text",
                (tenant_id, card_id, audience_idx, approval_id),
            )
            return cur.fetchone()[0]

    def test_3480_arm_approved_fails_closed_on_vf_confession_nonjoining_and_nonobject_jsonb(self):
        tenant_id = "00000000-0000-4000-8000-000000553480"
        self._seed_campus(tenant_id, "b55k-3480")
        conn = self._app_conn(tenant_id)

        card_a = self._seed_card(conn, tenant_id)
        card_b = self._seed_card(conn, tenant_id)
        ordinary_snap = self._seed_snapshot(conn, tenant_id, card_a, harm_correction=False)
        confession_snap = self._seed_snapshot(conn, tenant_id, card_a, harm_correction=True)
        other_card_snap = self._seed_snapshot(conn, tenant_id, card_b, harm_correction=False)

        # 1. \v/\f-padded confession snapshot_id -> REFUSED
        n_vf_confession = self._seed_approved_notice(
            conn, tenant_id, card_a, audience_idx=1,
            artifact_json=json.dumps({"snapshot_id": f"\x0b{confession_snap.upper()}\x0c"}),
        )
        # 2. Cross-card snapshot_id (fails join) -> REFUSED
        n_cross_card = self._seed_approved_notice(
            conn, tenant_id, card_a, audience_idx=2,
            artifact_json=json.dumps({"snapshot_id": other_card_snap}),
        )
        # 3. Malformed snapshot_id -> REFUSED
        n_malformed = self._seed_approved_notice(
            conn, tenant_id, card_a, audience_idx=3,
            artifact_json=json.dumps({"snapshot_id": "not-a-uuid"}),
        )
        # 4. Present snapshot_id with JSON null -> REFUSED
        n_null_snap = self._seed_approved_notice(
            conn, tenant_id, card_a, audience_idx=4,
            artifact_json=json.dumps({"snapshot_id": None}),
        )
        # 5. Non-object JSONB array artifact -> REFUSED
        n_array_art = self._seed_approved_notice(
            conn, tenant_id, card_a, audience_idx=5,
            artifact_json="[]",
        )
        # 6. Ordinary notice already on outbox via \v/\f-padded notice_id -> NOT re-armed
        n_already_armed = self._seed_approved_notice(
            conn, tenant_id, card_a, audience_idx=6,
            artifact_json=json.dumps({"snapshot_id": ordinary_snap}),
        )
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, payload_ref) "
                "VALUES (%s, 'notice.dispatch', %s::jsonb)",
                (tenant_id, json.dumps({"notice_id": f"\x0b{n_already_armed.upper()}\x0c"})),
            )
        # 7. Positive control: \v/\f-padded ordinary snapshot_id -> ARMED
        n_vf_ordinary = self._seed_approved_notice(
            conn, tenant_id, card_a, audience_idx=7,
            artifact_json=json.dumps({"snapshot_id": f"\x0b{ordinary_snap.upper()}\x0c"}),
        )
        # 8. Positive control: legacy empty-object approval {} -> ARMED
        n_legacy_empty = self._seed_approved_notice(
            conn, tenant_id, card_a, audience_idx=8,
            artifact_json="{}",
        )

        armed_count = worker._arm_approved(conn, tenant_id=tenant_id, fictional_only=True)
        self.assertEqual(armed_count, 2)

        with conn.cursor() as cur:
            cur.execute(
                "SELECT payload_ref->>'notice_id' FROM spine.outbox "
                "WHERE tenant_id = %s AND side_effect_type = 'notice.dispatch'",
                (tenant_id,),
            )
            armed_ids = {row[0] for row in cur.fetchall()}

        self.assertIn(n_vf_ordinary, armed_ids)
        self.assertIn(n_legacy_empty, armed_ids)
        for refused_id in (
            n_vf_confession,
            n_cross_card,
            n_malformed,
            n_null_snap,
            n_array_art,
        ):
            self.assertNotIn(refused_id, armed_ids)

    def test_3533_mid_batch_serious_event_suspends_understand_and_work_orders_on_pg18(self):
        tenant_id = "00000000-0000-4000-8000-000000553533"
        self._seed_campus(tenant_id, "b55k-3533")
        conn = self._app_conn(tenant_id)
        actor_conn = self._app_conn(tenant_id)

        # Seed two pending cards with visible reports
        c1 = self._seed_card(conn, tenant_id, base="received", resolve="none")
        c2 = self._seed_card(conn, tenant_id, base="received", resolve="none")
        with conn.cursor() as cur:
            for cid, body in ((c1, "Fictional leak report 1"), (c2, "Fictional leak report 2")):
                cur.execute(
                    "INSERT INTO spine.reports "
                    "(tenant_id, card_id, source_channel, verification_tier, "
                    " content_text, reporter_ref, provenance, intake_priority) "
                    "VALUES (%s, %s, 'member_web', 'authenticated_member', %s, "
                    " 'reporter@example.edu', '{}'::jsonb, 'normal')",
                    (tenant_id, cid, body),
                )

        activated_mode_id: list[str] = []
        walked: list[str] = []
        drafted: list[str] = []

        def _walk_and_activate(_conn, *, card_id, **_kw):
            walked.append(card_id)
            ep = activate_serious_event_mode(
                actor_conn,
                tenant_id=tenant_id,
                actor_ref="dean-b55k",
                reason="Mid-batch serious event activation witness",
                now=T0,
                ttl_minutes=60,
            )
            activated_mode_id.append(ep.mode_id)
            return {
                "route": "continue",
                "outcome": Assignment(
                    owner_ref="facilities@example.edu",
                    backups=(),
                    accepted_sla=timedelta(minutes=30),
                    ack_deadline=T0 + timedelta(minutes=30),
                    release_id="g/v1",
                    rule_path=(("rule", "r-b55k", "matched"),),
                ),
                "urgency": "routine",
                "safety_adjacent": False,
                "entities": ["hall-north"],
            }

        und = worker.Understanding(
            call=lambda *a, **kw: None,
            prompts_for=lambda *a, **kw: "",
            model_for=lambda _s: ("m", "v1"),
            taxonomy_release="tax/v1",
            window_at=lambda _n: "business_hours",
            health=mock.MagicMock(),
        )
        with (
            mock.patch.object(worker, "graph_release_in_force", return_value="g/v1"),
            mock.patch.object(worker, "understand_and_route", side_effect=_walk_and_activate),
            mock.patch.object(
                worker, "assess_and_draft",
                side_effect=lambda *a, **kw: (drafted.append(kw["card_id"]), {"notice_id": "n-1"})[1],
            ),
        ):
            u_rep = worker._understand(conn, tenant_id=tenant_id, understanding=und, now=T0)
        self.assertEqual(walked, [c1])
        self.assertEqual(drafted, [])
        self.assertEqual(u_rep["understood"], 1)
        self.assertEqual(u_rep["drafted"], 0)
        self.assertEqual(u_rep.get("suspended_by_serious_event_mode"), activated_mode_id[0])

        # Now test _draft_work_orders mid-batch suspension on a fresh timestamp after expiry
        t_wo = T0 + timedelta(hours=3)
        w1 = self._seed_card(conn, tenant_id, base="active", resolve="owner_assigned")
        w2 = self._seed_card(conn, tenant_id, base="active", resolve="owner_assigned")
        wo_seen: list[str] = []
        wo_mode_id: list[str] = []

        def _wo_then_activate(_conn, *, card_id, **_kw):
            wo_seen.append(card_id)
            ep = activate_serious_event_mode(
                actor_conn,
                tenant_id=tenant_id,
                actor_ref="dean-b55k",
                reason="Mid-batch workorder serious event activation witness",
                now=t_wo,
                ttl_minutes=60,
            )
            wo_mode_id.append(ep.mode_id)
            return ("wo-1", "pushed")

        with mock.patch.object(worker, "draft_work_order", side_effect=_wo_then_activate):
            w_rep = worker._draft_work_orders(conn, tenant_id=tenant_id, now=t_wo)
        self.assertEqual(wo_seen, [w1])
        self.assertEqual(w_rep["drafted"], 1)
        self.assertEqual(w_rep.get("suspended_by_serious_event_mode"), wo_mode_id[0])
        self.assertNotIn(w2, wo_seen)

        # [P1-1] Production `beat(..., now=None)` live wall-clock witness on real PG18:
        # beat starts at T0 (no SE mode live), operator activates SE mode strictly
        # AFTER beat start (`datetime.now(timezone.utc)` during Card 1's pass) ->
        # Card 1 skips assess_and_draft, Card 2 is untouched, and workorder suspends!
        tenant_live = "00000000-0000-4000-8000-000000553539"
        self._seed_campus(tenant_live, "b55k-3533-live")
        live_conn = self._app_conn(tenant_live)
        live_actor = self._app_conn(tenant_live)
        lc1 = self._seed_card(live_conn, tenant_live, base="received", resolve="none")
        lc2 = self._seed_card(live_conn, tenant_live, base="received", resolve="none")
        with live_conn.cursor() as cur:
            for cid, body in ((lc1, "Fictional live report 1"), (lc2, "Fictional live report 2")):
                cur.execute(
                    "INSERT INTO spine.reports "
                    "(tenant_id, card_id, source_channel, verification_tier, "
                    " content_text, reporter_ref, provenance, intake_priority) "
                    "VALUES (%s, %s, 'member_web', 'authenticated_member', %s, "
                    " 'reporter@example.edu', '{}'::jsonb, 'normal')",
                    (tenant_live, cid, body),
                )
        live_walked: list[str] = []
        live_drafted: list[str] = []
        live_mode_ids: list[str] = []

        def _live_walk_activate(_conn, *, card_id, **_kw):
            live_walked.append(card_id)
            # Activate strictly AFTER beat() froze beat-entry `now`!
            ep = activate_serious_event_mode(
                live_actor,
                tenant_id=tenant_live,
                actor_ref="dean-b55k",
                reason="Live wall-clock mid-beat activation witness",
                now=datetime.now(timezone.utc),
                ttl_minutes=60,
            )
            live_mode_ids.append(ep.mode_id)
            return {
                "route": "continue",
                "outcome": Assignment(
                    owner_ref="facilities@example.edu",
                    backups=(),
                    accepted_sla=timedelta(minutes=30),
                    ack_deadline=datetime.now(timezone.utc) + timedelta(minutes=30),
                    release_id="g/v1",
                    rule_path=(("rule", "r-b55k-live", "matched"),),
                ),
                "urgency": "routine",
                "safety_adjacent": False,
                "entities": ["hall-north"],
            }

        with (
            mock.patch.object(worker, "_handoff", return_value={}),
            mock.patch.object(worker, "_expire_serious_event_modes", return_value=[]),
            mock.patch.object(worker, "_expire", return_value={}),
            mock.patch.object(worker, "_sweep", return_value={}),
            mock.patch.object(worker, "_retention_clock", return_value={}),
            mock.patch.object(worker, "_seal", return_value={}),
            mock.patch.object(worker, "sweep_stale", return_value={}),
            mock.patch.object(worker, "_appeal_clock", return_value={}),
            mock.patch.object(worker, "_record_request_clock", return_value={}),
            mock.patch.object(worker, "_mark_beat", return_value=None),
            mock.patch.object(worker, "graph_release_in_force", return_value="g/v1"),
            mock.patch.object(worker, "understand_and_route", side_effect=_live_walk_activate),
            mock.patch.object(
                worker, "assess_and_draft",
                side_effect=lambda *a, **kw: (live_drafted.append(kw["card_id"]), {"notice_id": "n-1"})[1],
            ),
            mock.patch("packages.spine.page_delivery.beat", return_value={}),
        ):
            beat_out = worker.beat(live_conn, tenant_id=tenant_live, understanding=und, now=None)
        self.assertEqual(live_walked, [lc1])
        self.assertEqual(live_drafted, [])
        self.assertEqual(beat_out["understanding"]["understood"], 1)
        self.assertEqual(beat_out["understanding"]["drafted"], 0)
        self.assertEqual(
            beat_out["understanding"].get("suspended_by_serious_event_mode"),
            live_mode_ids[0],
        )
        self.assertEqual(
            beat_out["workorder"].get("suspended_by_serious_event_mode"),
            live_mode_ids[0],
        )

    def test_3534_connect_canonicalizes_guc_and_refuses_spoofed_tenant_id_on_pg18(self):
        for raw in (T1.upper(), f"{{{T1.upper()}}}", uuid.UUID(T1)):
            with self.subTest(raw=type(raw).__name__):
                conn = worker._connect(self.app_dsn, raw)
                self.addCleanup(conn.close)
                with conn.cursor() as cur:
                    cur.execute("SELECT current_setting('app.tenant_id')")
                    self.assertEqual(cur.fetchone()[0], T1)

        for bad in (
            _CrossTenantStr(T2, spoof=T1),
            object.__new__(uuid.UUID),
            "not-a-uuid",
            f"urn:uuid:{T1}",
        ):
            with self.subTest(bad=type(bad).__name__):
                with self.assertRaises(ValueError):
                    worker._connect(self.app_dsn, bad)


if __name__ == "__main__":
    unittest.main()
