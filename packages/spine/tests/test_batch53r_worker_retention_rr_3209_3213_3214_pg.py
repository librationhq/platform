"""Batch 53R — Live PG18 (`spine_app` + `FORCE RLS`) End-to-End Witnesses.

Verifies all 3 Batch 53R defects against real PostgreSQL 18 under `spine_app`
(`NOSUPERUSER`, `FORCE ROW LEVEL SECURITY`) with real row-lock concurrency:

  1. [P1] #3209 — `retention.sweep_retention()` + `worker._retention_clock()`:
                  - Concurrent `FOR UPDATE` lock on `spine.retention_pauses`
                    immediately raises real PostgreSQL `55P03`
                    `LockNotAvailable` under `FOR UPDATE NOWAIT` (zero hang,
                    zero skipping of locked pauses into shredding!).
                  - Contended slice 1 rolls back cleanly (report content stays
                    intact), healthy slice 2 shreds on the SAME beat, and
                    `worker.beat()` preserves BOTH `beat()["retention"]` AND
                    `beat()["errors"]["retention"]` with zero PII.
                  - Once the lock releases, the next beat shreds slice 1 cleanly.
  2. [P1] #3213 — `worker._arm_approved()`:
                  - Existing `notice.dispatch` outbox rows (across `executed`,
                    `dead_letter`, `claimed`, and `pending` states) with
                    non-canonical `payload_ref->>'notice_id'` (`UPPERCASE`,
                    `{braced}`, `32-hex`, whitespace+tab/newline-padded) are
                    recognized canonically and NEVER re-armed; garbage
                    `payload_ref->>'notice_id'` rows never trigger `22P02`.
                  - Tampered confession notices with mutable
                    `n.harm_correction = false` but either non-NULL
                    `n.correction_event_id` OR immutable
                    `impact_snapshots.harm_correction = true` (including
                    non-canonical whitespace+uppercase `snapshot_id` in
                    `approvals.artifact`) are REFUSED arming, while a clean
                    ordinary approved notice still arms cleanly.
  3. [P1] #3214 — `restore_reach.open_restore_reach_tasks()`, `worker._sweep()`,
                  and `worker._expire()`:
                  - Under real PG18 `lock_timeout = '50ms'` and a concurrent
                    `FOR UPDATE` lock on notice 1, notice 1 fails with real
                    `55P03` `LockNotAvailable`, notice 2's HIGH-NEED unreached
                    member STILL gets her `restore_reach_tasks` row +
                    `restore_reach.opened` seal on the SAME beat, and
                    `worker.beat()` preserves `beat()["last_inch"]` alongside
                    `beat()["errors"]["last_inch"]` with zero PII.
                  - `worker._expire()` preserves committed `ride_back`
                    housekeeping inside `beat()["lifecycle"]["ride_back"]`
                    beside `beat()["errors"]["lifecycle"]` when
                    `expire_due_notices()` raises a live-connection error.

Fictional data only (`@example.edu`, `+12015550151`, `+12015550152`).
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import json
import pathlib
import shutil
import sys
import tempfile
import unittest
from unittest import mock
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import retention, worker  # noqa: E402
from packages.spine.intake.intake import intake_report  # noqa: E402
from packages.spine.store.anchor import local_tsa_signer  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.local_tsa import _generate_local_tsa  # noqa: E402

T1 = db_util.TENANT
T0 = datetime(2026, 6, 1, 12, 0, 0, tzinfo=timezone.utc)


class Batch53RLivePgWitness(unittest.TestCase):
    """End-to-end PG18 witnesses under `spine_app` (`NOSUPERUSER`, `FORCE RLS`)."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.tsa_dir = tempfile.mkdtemp(prefix="libration-tsa-b53r-")
        cls.addClassCleanup(shutil.rmtree, cls.tsa_dir, True)
        _generate_local_tsa(cls.tsa_dir)
        cls.sign = staticmethod(local_tsa_signer(cls.tsa_dir))

        cls.admin = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.admin.close)
        with cls.admin.cursor() as cur:
            cur.execute("ALTER ROLE spine_app LOGIN PASSWORD 'batch53r-pg-test'")
        cls.addClassCleanup(cls._revoke_app_login)

    @classmethod
    def _revoke_app_login(cls):
        with cls.admin.cursor() as cur:
            cur.execute("ALTER ROLE spine_app NOLOGIN PASSWORD NULL")

    def _app_conn(self, tenant_id: str | None, *, autocommit: bool = True):
        conn = psycopg.connect(
            f"postgresql://spine_app:batch53r-pg-test@127.0.0.1:"
            f"{db_util.PORT}/postgres",
            autocommit=autocommit,
        )
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            if tenant_id is not None:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            who = cur.execute(
                "SELECT current_user, r.rolsuper, r.rolbypassrls "
                "FROM pg_roles r WHERE r.rolname = current_user"
            ).fetchone()
        if not autocommit:
            conn.commit()
        self.assertEqual(who, ("spine_app", False, False))
        return conn

    def _q(self, conn, sql: str, *params):
        with conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()

    def _seed_campus(self, tenant_id: str, slug: str, role_map: tuple[tuple[str, str], ...]):
        with self.admin.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, %s, %s, true) ON CONFLICT (tenant_id) DO NOTHING",
                (tenant_id, slug, f"{slug} (synthetic)"),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            for handle, role in role_map:
                cur.execute(
                    "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash) "
                    "VALUES (%s, %s, %s, crypt('meridian-sandbox', gen_salt('bf')))",
                    (tenant_id, handle, f"{handle} (fictional)"),
                )
                cur.execute(
                    "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) "
                    "VALUES (%s, %s, %s, NULL, 'test:b53r')",
                    (tenant_id, handle, role),
                )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    def _seed_card_and_event(self, conn, tenant_id: str) -> tuple[str, str]:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, resolve, protect, overlay) "
                "VALUES (%s, 'active', 'owner_assigned', 'guiding', 'none') "
                "RETURNING card_id::text",
                (tenant_id,),
            )
            card_id = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
                "VALUES (%s, %s, 'understand.pipeline_completed', %s)",
                (
                    tenant_id,
                    card_id,
                    json.dumps({
                        "degraded": False,
                        "_actor": {"type": "ai_run", "ref": "understand.pipeline"},
                    }),
                ),
            )
        fold_staging(conn, tenant_id=tenant_id)
        ev_id = self._q(
            conn,
            "SELECT event_id::text FROM spine.events "
            "WHERE tenant_id = %s AND card_id = %s::uuid ORDER BY seq LIMIT 1",
            tenant_id,
            card_id,
        )[0][0]
        return card_id, ev_id

    def _seed_notice_with_snapshot(
        self,
        conn,
        tenant_id: str,
        card_id: str,
        *,
        audience_idx: int,
        member_ref: str,
        state: str = "approved",
        high_need: bool = False,
        snap_harm_correction: bool = False,
        notice_harm_correction: bool = False,
        correction_event_id: str | None = None,
        snapshot_id_transform=None,
        notice_id: str | None = None,
    ) -> tuple[str, str]:
        release = f"b53r-graph/{tenant_id[-4:]}"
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
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, ratified_at, note) "
                "VALUES (%s, 'graph', 'fixture', '2026-12-16', 'batch 53r fixture') "
                "ON CONFLICT (release_id) DO NOTHING",
                (release,),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

        with conn.cursor() as cur:
            if high_need:
                cur.execute(
                    "INSERT INTO spine.declared_dependencies "
                    "(tenant_id, member_ref, target_ref, target_kind, relation, placed_at) "
                    "VALUES (%s, %s, 'space-b53r', 'space', 'depends on it', %s) RETURNING dep_id::text",
                    (tenant_id, member_ref, T0 - timedelta(days=5)),
                )
            else:
                cur.execute(
                    "INSERT INTO spine.memberships "
                    "(tenant_id, member_ref, entity_ref, relation, valid_from, "
                    " source, as_of, mirrored_at) "
                    "VALUES (%s, %s, 'space-b53r', 'residence', %s, 'sis.housing', %s, %s) "
                    "RETURNING membership_id::text",
                    (tenant_id, member_ref, T0 - timedelta(days=30), T0 - timedelta(hours=1), T0),
                )
            ref_id = cur.fetchone()[0]
            trace = [{"reason_refs": [ref_id], "high_need": high_need}]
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
                    json.dumps(trace),
                    snap_harm_correction,
                ),
            )
            snap_id = cur.fetchone()[0]
            snap_ref = snapshot_id_transform(snap_id) if snapshot_id_transform else snap_id
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx, status) "
                "VALUES (%s, %s::uuid, %s, 'unserved') ON CONFLICT DO NOTHING",
                (tenant_id, card_id, audience_idx),
            )
            cur.execute(
                "INSERT INTO spine.approvals "
                "(tenant_id, card_id, approver_ref, reason, rendering_hash, artifact) "
                "VALUES (%s, %s::uuid, 'ops-approver', 'fictional signed', '\\x00'::bytea, %s::jsonb) "
                "RETURNING approval_id::text",
                (tenant_id, card_id, json.dumps({"snapshot_id": snap_ref})),
            )
            appr_id = cur.fetchone()[0]
            if notice_id is not None:
                cur.execute(
                    "INSERT INTO spine.notices "
                    "(notice_id, tenant_id, card_id, audience_idx, state, owner_ref, "
                    " approval_id, expiry, harm_correction, correction_event_id) "
                    "VALUES (%s::uuid, %s, %s::uuid, %s, %s, 'ops-approver', %s::uuid, "
                    " now() + interval '2 days', %s, %s::uuid) RETURNING notice_id::text",
                    (
                        notice_id,
                        tenant_id,
                        card_id,
                        audience_idx,
                        state,
                        appr_id,
                        notice_harm_correction,
                        correction_event_id,
                    ),
                )
            else:
                cur.execute(
                    "INSERT INTO spine.notices "
                    "(tenant_id, card_id, audience_idx, state, owner_ref, approval_id, "
                    " expiry, harm_correction, correction_event_id) "
                    "VALUES (%s, %s::uuid, %s, %s, 'ops-approver', %s::uuid, "
                    " now() + interval '2 days', %s, %s::uuid) RETURNING notice_id::text",
                    (
                        tenant_id,
                        card_id,
                        audience_idx,
                        state,
                        appr_id,
                        notice_harm_correction,
                        correction_event_id,
                    ),
                )
            out_notice_id = cur.fetchone()[0]
        return out_notice_id, snap_id

    # ── 1. [P1] #3209 ──────────────────────────────────────────────────────

    def test_pg_3209_retention_pause_for_update_nowait_and_beat_partial(self):
        t = "00000000-0000-4000-8000-0000000053b1"
        self._seed_campus(t, "b53r-3209-campus", (("shield-officer", "shield_officer"),))
        app = self._app_conn(t, autocommit=True)
        blocker = self._app_conn(t, autocommit=False)

        retention.establish_retention_policy(
            app,
            tenant_id=t,
            policy_ref="b53r-60s",
            retention_seconds=60,
            established_by="shield-officer",
            now=T0,
        )
        r1 = intake_report(
            app,
            tenant_id=t,
            source_channel="member_web",
            reporter_ref="member-3209-locked@example.edu",
            verification_tier="authenticated_member",
            content_text="Locked pause slice report must not shred under LockNotAvailable.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        r2 = intake_report(
            app,
            tenant_id=t,
            source_channel="member_web",
            reporter_ref="member-3209-healthy@example.edu",
            verification_tier="authenticated_member",
            content_text="Healthy slice report must shred on same beat.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
            arrived_at=T0,
        )
        # Attach a completed manual pause on r1's clock so a row exists in
        # `spine.retention_pauses` to lock concurrently without blocking slice 2.
        clk1 = str(
            self._q(
                app,
                "SELECT clock_id FROM spine.retention_clocks "
                "WHERE tenant_id = %s AND subject_ref = %s",
                t,
                retention.report_subject_ref(r1["report_id"]),
            )[0][0]
        )
        paused = retention.pause_retention_clock(
            app,
            tenant_id=t,
            clock_id=clk1,
            cause="hold",
            paused_by="shield-officer",
            reason="Fictional pause before resume.",
            now=T0 + timedelta(seconds=10),
        )
        retention.resume_retention_clock(
            app,
            tenant_id=t,
            clock_id=clk1,
            resumed_by="shield-officer",
            reason="Fictional resume leaving completed pause row.",
            pause_id=paused["pause_id"],
            now=T0 + timedelta(seconds=20),
        )
        due = T0 + timedelta(minutes=10)

        # Hold a REAL PG18 row lock on r1's retention_pauses row in `blocker`
        with blocker.cursor() as bcur:
            bcur.execute(
                "SELECT pause_id FROM spine.retention_pauses "
                "WHERE tenant_id = %s AND pause_id = %s::uuid FOR UPDATE",
                (t, paused["pause_id"]),
            )
            self.assertEqual(str(bcur.fetchone()[0]), paused["pause_id"])

        try:
            beat_out = worker.beat(app, tenant_id=t, sign=self.sign, now=due)
        finally:
            blocker.rollback()

        # Beat did not hang, slice 1 was NOT shredded, slice 2 WAS shredded,
        # and BOTH beat()["retention"] AND beat()["errors"]["retention"] survived!
        self.assertEqual(beat_out["retention"].get("shredded"), 1, beat_out)
        self.assertEqual(beat_out["retention"].get("failed_slices"), 1, beat_out)
        self.assertEqual(
            beat_out["retention"].get("slice_errors"),
            [{"card_id": r1["card_id"], "error_type": "LockNotAvailable"}],
        )
        self.assertIn("retention", beat_out["errors"])
        self.assertIn("LockNotAvailable", beat_out["errors"]["retention"])
        self.assertNotIn("member-3209-locked", json.dumps(beat_out))

        txt1 = self._q(
            app,
            "SELECT content_text FROM spine.reports WHERE tenant_id = %s AND report_id = %s::uuid",
            t,
            r1["report_id"],
        )[0][0]
        txt2 = self._q(
            app,
            "SELECT content_text FROM spine.reports WHERE tenant_id = %s AND report_id = %s::uuid",
            t,
            r2["report_id"],
        )[0][0]
        self.assertNotEqual(txt1, "")
        self.assertEqual(txt2, "")

        # After lock release, the next beat shreds slice 1 cleanly with zero errors.
        beat_after = worker.beat(app, tenant_id=t, sign=self.sign, now=due)
        self.assertEqual(beat_after["errors"], {}, beat_after)
        self.assertEqual(beat_after["retention"].get("shredded"), 1, beat_after)
        txt1_after = self._q(
            app,
            "SELECT content_text FROM spine.reports WHERE tenant_id = %s AND report_id = %s::uuid",
            t,
            r1["report_id"],
        )[0][0]
        self.assertEqual(txt1_after, "")

    # ── 2. [P1] #3213 ──────────────────────────────────────────────────────

    def test_pg_3213_arm_approved_canonical_outbox_and_immutable_snapshot_guard(self):
        t = "00000000-0000-4000-8000-0000000053b2"
        self._seed_campus(t, "b53r-3213-campus", (("ops-approver", "approver"),))
        app = self._app_conn(t, autocommit=True)

        card_id, ev_id = self._seed_card_and_event(app, t)

        # 4 ordinary approved notices whose outbox rows use non-canonical spellings
        n_upper, _ = self._seed_notice_with_snapshot(
            app, t, card_id, audience_idx=0, member_ref="m3213-u@example.edu"
        )
        n_braced, _ = self._seed_notice_with_snapshot(
            app, t, card_id, audience_idx=1, member_ref="m3213-b@example.edu"
        )
        n_hex32, _ = self._seed_notice_with_snapshot(
            app, t, card_id, audience_idx=2, member_ref="m3213-h@example.edu"
        )
        n_padded, _ = self._seed_notice_with_snapshot(
            app, t, card_id, audience_idx=3, member_ref="m3213-p@example.edu"
        )

        # 2 tampered confession notices with mutable `n.harm_correction = false`:
        # (a) non-NULL correction_event_id
        n_corr_id, _ = self._seed_notice_with_snapshot(
            app,
            t,
            card_id,
            audience_idx=4,
            member_ref="m3213-cid@example.edu",
            snap_harm_correction=False,
            notice_harm_correction=False,
            correction_event_id=ev_id,
        )
        # (b) NULL correction_event_id + immutable snapshot `harm_correction = true`
        #     referenced via non-canonical whitespace+UPPERCASE snapshot_id
        n_snap_hc, _ = self._seed_notice_with_snapshot(
            app,
            t,
            card_id,
            audience_idx=5,
            member_ref="m3213-snap@example.edu",
            snap_harm_correction=True,
            notice_harm_correction=False,
            correction_event_id=None,
            snapshot_id_transform=lambda sid: f" \t{sid.upper()}\n ",
        )

        # 1 clean ordinary approved notice that MUST be armed
        n_clean, _ = self._seed_notice_with_snapshot(
            app, t, card_id, audience_idx=6, member_ref="m3213-clean@example.edu"
        )

        # [P1-2] Additional inverted-polarity witnesses on inner JOIN spine.approvals:
        # (c) Hybrid approval carrying BOTH `ride_back` AND a confession snapshot_id -> REFUSED
        other_card_id, _ = self._seed_card_and_event(app, t)
        n_hybrid_rb, hc_snap_id = self._seed_notice_with_snapshot(
            app,
            t,
            card_id,
            audience_idx=7,
            member_ref="m3213-hybrid@example.edu",
            snap_harm_correction=True,
            notice_harm_correction=False,
        )
        with app.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.approvals "
                "(tenant_id, card_id, approver_ref, reason, rendering_hash, artifact) "
                "VALUES (%s, %s::uuid, 'ops-approver', 'hybrid ride_back', '\\x00'::bytea, %s::jsonb) "
                "RETURNING approval_id::text",
                (
                    t,
                    card_id,
                    json.dumps({"ride_back": {"ask_id": str(uuid.uuid4())}, "snapshot_id": hc_snap_id}),
                ),
            )
            hybrid_appr_id = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx, status) "
                "VALUES (%s, %s::uuid, 8, 'unserved') ON CONFLICT DO NOTHING",
                (t, card_id),
            )
            cur.execute(
                "INSERT INTO spine.notices "
                "(tenant_id, card_id, audience_idx, state, owner_ref, approval_id, "
                " expiry, harm_correction) "
                "VALUES (%s, %s::uuid, 8, 'approved', 'ops-approver', %s::uuid, "
                " now() + interval '2 days', false) RETURNING notice_id::text",
                (t, card_id, hybrid_appr_id),
            )
            n_hybrid_only = cur.fetchone()[0]

            # (d) Plain ride_back approval (no snapshot_id) -> REFUSED
            cur.execute(
                "INSERT INTO spine.approvals "
                "(tenant_id, card_id, approver_ref, reason, rendering_hash, artifact) "
                "VALUES (%s, %s::uuid, 'ops-approver', 'plain ride_back', '\\x00'::bytea, %s::jsonb) "
                "RETURNING approval_id::text",
                (t, card_id, json.dumps({"ride_back": {"ask_id": str(uuid.uuid4())}})),
            )
            plain_rb_appr_id = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx, status) "
                "VALUES (%s, %s::uuid, 9, 'unserved') ON CONFLICT DO NOTHING",
                (t, card_id),
            )
            cur.execute(
                "INSERT INTO spine.notices "
                "(tenant_id, card_id, audience_idx, state, owner_ref, approval_id, "
                " expiry, harm_correction) "
                "VALUES (%s, %s::uuid, 9, 'approved', 'ops-approver', %s::uuid, "
                " now() + interval '2 days', false) RETURNING notice_id::text",
                (t, card_id, plain_rb_appr_id),
            )
            n_plain_rb = cur.fetchone()[0]

            # (e) Cross-card approval (`ap.card_id = other_card_id != n.card_id`) -> REFUSED
            cur.execute(
                "INSERT INTO spine.approvals "
                "(tenant_id, card_id, approver_ref, reason, rendering_hash, artifact) "
                "VALUES (%s, %s::uuid, 'ops-approver', 'cross-card approval', '\\x00'::bytea, %s::jsonb) "
                "RETURNING approval_id::text",
                (t, other_card_id, json.dumps({"snapshot_id": hc_snap_id})),
            )
            xcard_appr_id = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx, status) "
                "VALUES (%s, %s::uuid, 10, 'unserved') ON CONFLICT DO NOTHING",
                (t, card_id),
            )
            cur.execute(
                "INSERT INTO spine.notices "
                "(tenant_id, card_id, audience_idx, state, owner_ref, approval_id, "
                " expiry, harm_correction) "
                "VALUES (%s, %s::uuid, 10, 'approved', 'ops-approver', %s::uuid, "
                " now() + interval '2 days', false) RETURNING notice_id::text",
                (t, card_id, xcard_appr_id),
            )
            n_cross_card = cur.fetchone()[0]

            # (f) Legacy ordinary approval with empty artifact `{}` (`s = NULL`) -> STILL ARMS!
            cur.execute(
                "INSERT INTO spine.approvals "
                "(tenant_id, card_id, approver_ref, reason, rendering_hash, artifact) "
                "VALUES (%s, %s::uuid, 'ops-approver', 'legacy empty artifact', '\\x00'::bytea, '{}'::jsonb) "
                "RETURNING approval_id::text",
                (t, card_id),
            )
            legacy_appr_id = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx, status) "
                "VALUES (%s, %s::uuid, 11, 'unserved') ON CONFLICT DO NOTHING",
                (t, card_id),
            )
            cur.execute(
                "INSERT INTO spine.notices "
                "(tenant_id, card_id, audience_idx, state, owner_ref, approval_id, "
                " expiry, harm_correction) "
                "VALUES (%s, %s::uuid, 11, 'approved', 'ops-approver', %s::uuid, "
                " now() + interval '2 days', false) RETURNING notice_id::text",
                (t, card_id, legacy_appr_id),
            )
            n_legacy_empty = cur.fetchone()[0]

        # Seed existing outbox rows in executed / dead_letter / claimed / pending
        # states using non-canonical UUID spellings + one garbage notice_id row.
        with app.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, payload_ref, state) "
                "VALUES (%s, 'notice.dispatch', %s::jsonb, 'executed')",
                (t, json.dumps({"notice_id": n_upper.upper()})),
            )
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, payload_ref, state) "
                "VALUES (%s, 'notice.dispatch', %s::jsonb, 'dead_letter')",
                (t, json.dumps({"notice_id": f"{{{n_braced}}}"})),
            )
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, payload_ref, state, "
                " claimant, claimed_at, lease_expires_at, claimed_epoch) "
                "VALUES (%s, 'notice.dispatch', %s::jsonb, 'claimed', 'other-worker', "
                " now(), now() + interval '5 minutes', '{}'::jsonb)",
                (t, json.dumps({"notice_id": n_hex32.replace("-", "")})),
            )
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, payload_ref, state) "
                "VALUES (%s, 'notice.dispatch', %s::jsonb, 'pending')",
                (t, json.dumps({"notice_id": f" \t{n_padded.upper()}\n "})),
            )
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, payload_ref, state) "
                "VALUES (%s, 'notice.dispatch', %s::jsonb, 'pending')",
                (t, json.dumps({"notice_id": "not-a-valid-uuid"})),
            )

        armed = worker._arm_approved(app, tenant_id=t)
        self.assertEqual(armed, 2)

        outbox_notice_ids = [
            r[0]
            for r in self._q(
                app,
                "SELECT payload_ref->>'notice_id' FROM spine.outbox "
                "WHERE tenant_id = %s AND side_effect_type = 'notice.dispatch'",
                t,
            )
        ]
        self.assertIn(n_clean, outbox_notice_ids)
        self.assertIn(n_legacy_empty, outbox_notice_ids)
        for forbidden in (
            n_upper,
            n_braced,
            n_hex32,
            n_padded,
            n_corr_id,
            n_snap_hc,
            n_hybrid_rb,
            n_hybrid_only,
            n_plain_rb,
            n_cross_card,
        ):
            self.assertNotIn(
                forbidden,
                outbox_notice_ids,
                f"notice {forbidden} must not be armed",
            )

        # Second call is idempotent (0 newly armed)
        self.assertEqual(worker._arm_approved(app, tenant_id=t), 0)

    # ── 3. [P1] #3214 ──────────────────────────────────────────────────────

    def test_pg_3214_restore_reach_per_person_isolation_and_expire_partial(self):
        t = "00000000-0000-4000-8000-0000000053b3"
        self._seed_campus(t, "b53r-3214-campus", (("ops-approver", "approver"),))
        app = self._app_conn(t, autocommit=True)
        blocker = self._app_conn(t, autocommit=False)

        card_id, _ = self._seed_card_and_event(app, t)
        locked_member = "member-3214-locked@example.edu"
        healthy_member = "member-3214-highneed@example.edu"
        # Explicit deterministic UUIDs so n1 < n2 (n1 attempted first, then high-need n2)
        n1, _ = self._seed_notice_with_snapshot(
            app,
            t,
            card_id,
            audience_idx=0,
            member_ref=locked_member,
            state="notice_active",
            high_need=False,
            notice_id="00000000-0000-4000-8000-000000005301",
        )
        n2, _ = self._seed_notice_with_snapshot(
            app,
            t,
            card_id,
            audience_idx=1,
            member_ref=healthy_member,
            state="notice_active",
            high_need=True,
            notice_id="00000000-0000-4000-8000-000000005302",
        )

        # Seed failed SMS delivery rows on BOTH notices so both derive as unreached immediately
        with app.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.delivery_projections "
                "(tenant_id, notice_id, recipient_ref, channel, endpoint, state, detail) "
                "VALUES (%s, %s::uuid, %s, 'sms', '+12015550151', 'failed', 'carrier_rejected')",
                (t, n1, locked_member),
            )
            cur.execute(
                "INSERT INTO spine.delivery_projections "
                "(tenant_id, notice_id, recipient_ref, channel, endpoint, state, detail) "
                "VALUES (%s, %s::uuid, %s, 'sms', '+12015550152', 'failed', 'carrier_rejected')",
                (t, n2, healthy_member),
            )

        # Lock notice n1 exclusively in `blocker` so `open_restore_reach_tasks`
        # hits a REAL PostgreSQL `55P03` LockNotAvailable on n1 under lock_timeout!
        with blocker.cursor() as bcur:
            bcur.execute(
                "SELECT notice_id FROM spine.notices "
                "WHERE tenant_id = %s AND notice_id = %s::uuid FOR UPDATE",
                (t, n1),
            )
            self.assertEqual(str(bcur.fetchone()[0]), n1)

        with app.cursor() as cur:
            cur.execute("SET lock_timeout = '50ms'")
        try:
            beat_out = worker.beat(app, tenant_id=t, sign=self.sign, now=T0)
        finally:
            blocker.rollback()
            with app.cursor() as cur:
                cur.execute("SET lock_timeout = '0'")

        # Notice n2 STILL opened its restore_reach task on the SAME beat!
        self.assertEqual(beat_out["last_inch"].get("opened"), 1, beat_out)
        self.assertEqual(beat_out["last_inch"].get("failed"), 1, beat_out)
        self.assertIn("last_inch", beat_out["errors"])
        self.assertIn("LockNotAvailable", beat_out["errors"]["last_inch"])
        self.assertNotIn(locked_member, json.dumps(beat_out))

        open_rows = self._q(
            app,
            "SELECT notice_id::text, member_ref FROM spine.restore_reach_tasks "
            "WHERE tenant_id = %s AND resolved_at IS NULL ORDER BY notice_id",
            t,
        )
        self.assertEqual(open_rows, [(n2, healthy_member)])

        # After lock release, the next beat opens n1's task with zero errors!
        beat_after = worker.beat(app, tenant_id=t, sign=self.sign, now=T0)
        self.assertEqual(beat_after["errors"], {}, beat_after)
        self.assertEqual(beat_after["last_inch"].get("opened"), 1, beat_after)
        open_after = self._q(
            app,
            "SELECT notice_id::text, member_ref FROM spine.restore_reach_tasks "
            "WHERE tenant_id = %s AND resolved_at IS NULL ORDER BY notice_id",
            t,
        )
        self.assertEqual(open_after, [(n1, locked_member), (n2, healthy_member)])

        # Part B: `_expire` preserves committed `ride_back` housekeeping on live-conn error
        with (
            mock.patch.object(worker.ride_back, "housekeep", return_value={"lapsed": 1}),
            mock.patch.object(
                worker,
                "expire_due_notices",
                side_effect=psycopg.errors.QueryCanceled("statement timeout"),
            ),
        ):
            beat_exp = worker.beat(app, tenant_id=t, sign=self.sign, now=T0)
        self.assertEqual(beat_exp["lifecycle"].get("ride_back"), {"lapsed": 1}, beat_exp)
        self.assertIn("lifecycle", beat_exp["errors"])
        self.assertIn("QueryCanceled", beat_exp["errors"]["lifecycle"])


if __name__ == "__main__":
    unittest.main()
