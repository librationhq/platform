"""Phase 3 [P0] Bulk-Export Two-Human Dual Control — live PG18 integration tests.

Exercises `packages.spine.proof.export` (`export_card`, `export_card_scoped`,
`plan_bulk_export`, `compute_export_query_hash`, `export_scope_for_card`) on a
live PostgreSQL 18 database as the runtime `spine_app` role (NOSUPERUSER,
NOBYPASSRLS, FORCE RLS bound) with real `fold_staging`, real Merkle/tenant
checkpoints (`local_tsa_signer`), and real offline `verify_export`:

  - Under-threshold export passes cleanly without `dual_control_request_id` and
    verifies GREEN against a caller-pinned CA.
  - Over-threshold bulk export (> `spine.send_policy.blast_radius_cap`) fails
    closed (`PermissionError`, zero PII) without a countersigned grant, succeeds
    once countersigned by two distinct active authorized humans, stages the
    `consumed` audit event atomically, verifies GREEN, and refuses replay.
  - [P0-1] Live PG18 witness: 151 folded human-actor events with distinct
    `actor_ref`s require dual control; 160 folded `system_job` events with no
    person payload pass without dual control.
  - [P1-2] Live PG18 additive `event_subject_sum` witness: two folded events
    each below cap (`80 + 80 = 160 > 150`) with zero `impact_snapshots` require
    dual control.
  - Live PG18 multi-card `spine.impact_snapshots` additive sum (`80 + 80 = 160`)
    requires dual control on full-chain `export_card`, while `export_card_scoped`
    on a single 80-subject card stays under threshold and a `card_scoped` grant
    cannot replay onto full-chain `export_card`.
  - Live PG18 refusal of pending, expired, deactivated-signer, mismatched-scope,
    and unauthorized-role (`shield_backup`, `on_call`) grants under `spine_app`.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import json
import os
import pathlib
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import dual_control as dc  # noqa: E402
from packages.spine import worker as worker_mod  # noqa: E402
from packages.spine.proof.export import (  # noqa: E402
    compute_export_query_hash,
    export_card,
    export_card_scoped,
    export_scope_for_card,
    plan_bulk_export,
    read_export,
    write_export,
)
from packages.spine.proof.verify import verify_export  # noqa: E402
from packages.spine.store.anchor import (  # noqa: E402
    checkpoint_card,
    checkpoint_tenant,
    local_tsa_signer,
)
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.local_tsa import _generate_local_tsa  # noqa: E402

T_SMALL = "00000000-0000-4000-8000-00000000e501"
T_BULK = "00000000-0000-4000-8000-00000000e502"
T_SPLIT = "00000000-0000-4000-8000-00000000e503"
T_SNAP = "00000000-0000-4000-8000-00000000e504"
T_ACTOR = "00000000-0000-4000-8000-00000000e505"
T_SYS = "00000000-0000-4000-8000-00000000e506"
T_TERM = "00000000-0000-4000-8000-00000000e507"
T_CORR = "00000000-0000-4000-8000-00000000e508"
T_REASSESS = "00000000-0000-4000-8000-00000000e509"

BASE_NOW = datetime(2026, 12, 15, 16, 0, 0, tzinfo=timezone.utc)


class ExportDualControlPGTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.admin = psycopg.connect(db_util.DSN, autocommit=True)
        cls.tsa_dir = tempfile.mkdtemp(prefix="libration-export-dc-tsa-")
        _generate_local_tsa(cls.tsa_dir)
        with open(os.path.join(cls.tsa_dir, "ca.crt"), "rb") as f:
            cls.trusted_ca = f.read()
        cls.signer = staticmethod(local_tsa_signer(cls.tsa_dir))

        for tid, slug, name in (
            (T_SMALL, "exp-dc-small", "Export DC Small College"),
            (T_BULK, "exp-dc-bulk", "Export DC Bulk College"),
            (T_SPLIT, "exp-dc-split", "Export DC Split College"),
            (T_SNAP, "exp-dc-snap", "Export DC Snapshot College"),
            (T_ACTOR, "exp-dc-actor", "Export DC Actor College"),
            (T_SYS, "exp-dc-sys", "Export DC System College"),
            (T_TERM, "exp-dc-term", "Export DC Terminal College"),
            (T_CORR, "exp-dc-corr", "Export DC Correction College"),
            (T_REASSESS, "exp-dc-reassess", "Export DC Reassess College"),
        ):
            cls._seed_tenant_seats(tid, slug, name)

    @classmethod
    def tearDownClass(cls):
        cls.admin.close()
        shutil.rmtree(cls.tsa_dir, ignore_errors=True)
        db_util.stop_db()

    @classmethod
    def _seed_tenant_seats(cls, tenant_id: str, slug: str, display_name: str) -> None:
        with cls.admin.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, %s, %s, true) ON CONFLICT (tenant_id) DO NOTHING",
                (tenant_id, slug, display_name),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, "
                "password_hash, active) VALUES "
                "(%s, 'dc-dean', 'Dean Rivera', crypt('meridian-sandbox', gen_salt('bf')), true), "
                "(%s, 'dc-provost', 'Provost Chen', crypt('meridian-sandbox', gen_salt('bf')), true), "
                "(%s, 'dc-shield', 'Shield Officer', crypt('meridian-sandbox', gen_salt('bf')), true), "
                "(%s, 'dc-backup', 'Shield Backup', crypt('meridian-sandbox', gen_salt('bf')), true), "
                "(%s, 'dc-oncall', 'On Call', crypt('meridian-sandbox', gen_salt('bf')), true) "
                "ON CONFLICT (tenant_id, handle) DO NOTHING",
                (tenant_id, tenant_id, tenant_id, tenant_id, tenant_id),
            )
            cur.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) VALUES "
                "(%s, 'dc-dean', 'approver', NULL, 'test:p3-export-dc'), "
                "(%s, 'dc-provost', 'approver', NULL, 'test:p3-export-dc'), "
                "(%s, 'dc-shield', 'shield_officer', NULL, 'test:p3-export-dc'), "
                "(%s, 'dc-backup', 'shield_backup', NULL, 'test:p3-export-dc'), "
                "(%s, 'dc-oncall', 'on_call', NULL, 'test:p3-export-dc') "
                "ON CONFLICT DO NOTHING",
                (tenant_id, tenant_id, tenant_id, tenant_id, tenant_id),
            )

    def _app_conn(self, tenant_id: str) -> psycopg.Connection:
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute("SET ROLE spine_app")
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
        return conn

    def _create_card(self, tenant_id: str) -> str:
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'triaged') "
                "RETURNING card_id",
                (tenant_id,),
            )
            return str(cur.fetchone()[0])

    def _stage_and_seal(
        self,
        tenant_id: str,
        card_ids: list[str],
        staged_rows: list[tuple[str | None, str, dict]],
    ) -> None:
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            for cid, literal, payload in staged_rows:
                cur.execute(
                    "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
                    "VALUES (%s, %s, %s, %s::jsonb)",
                    (tenant_id, cid, literal, json.dumps(payload)),
                )
        res = fold_staging(self.admin, tenant_id=tenant_id)
        self.assertEqual(res["quarantined"], 0, f"Unexpected quarantine: {res}")
        self.assertEqual(res["sealed"], len(staged_rows), f"Unexpected fold count: {res}")
        for cid in card_ids:
            checkpoint_card(self.admin, tenant_id=tenant_id, card_id=cid, sign=self.signer)
        checkpoint_tenant(self.admin, tenant_id=tenant_id, sign=self.signer)

    def _verify_bundle(self, bundle: dict) -> None:
        d = tempfile.mkdtemp(prefix="libration-export-dc-out-")
        self.addCleanup(shutil.rmtree, d, True)
        path = os.path.join(d, "proof.json")
        write_export(path, bundle)
        verdict = verify_export(read_export(path), trusted_ca_pem=self.trusted_ca)
        self.assertTrue(verdict.ok, f"Export failed verification: {verdict.detail}")

    def test_pg_under_threshold_export_passes_and_verifies_without_dual_control(self):
        card = self._create_card(T_SMALL)
        rows = [
            (
                card,
                "delivery.endpoint_suppressed",
                {
                    "member_ref": f"small-stu-{i:03d}",
                    "channel": "email",
                    "_actor": {"type": "system_job", "ref": "send-worker"},
                },
            )
            for i in range(5)
        ]
        self._stage_and_seal(T_SMALL, [card], rows)
        conn = self._app_conn(T_SMALL)
        bundle = export_card(conn, tenant_id=T_SMALL, card_id=card)
        self.assertEqual(len(bundle["events"]), 5)
        self._verify_bundle(bundle)

    def test_pg_bulk_member_export_enforces_two_human_dual_control_end_to_end(self):
        card = self._create_card(T_BULK)
        rows = [
            (
                card,
                "delivery.endpoint_suppressed",
                {
                    "member_ref": f"bulk-student-{i:04d}@example.edu",
                    "channel": "email",
                    "_actor": {"type": "system_job", "ref": "send-worker"},
                },
            )
            for i in range(155)
        ]
        self._stage_and_seal(T_BULK, [card], rows)
        conn = self._app_conn(T_BULK)

        plan = plan_bulk_export(conn, tenant_id=T_BULK, card_id=card)
        self.assertEqual(plan["subject_count"], 155)
        self.assertTrue(plan["requires_dual_control"])

        # Missing dual-control request refuses fail-closed with zero PII
        with self.assertRaises(PermissionError) as ctx:
            export_card(conn, tenant_id=T_BULK, card_id=card)
        self.assertNotIn("bulk-student", str(ctx.exception))
        self.assertNotIn("@example.edu", str(ctx.exception))

        # Pending (single-signer) refuses
        pending = dc.initiate_bulk_person_export(
            conn,
            tenant_id=T_BULK,
            export_scope=plan["export_scope"],
            subject_count=plan["subject_count"],
            query_hash=plan["query_hash"],
            first_actor_ref="dc-dean",
            reason="Bulk proof export for compliance review",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        with self.assertRaises(PermissionError):
            export_card(
                conn,
                tenant_id=T_BULK,
                card_id=card,
                dual_control_request_id=pending.request_id,
                dual_control_now=BASE_NOW + timedelta(seconds=5),
            )

        # Unauthorized seats (shield_backup, on_call) cannot countersign
        for bad_seat in ("dc-backup", "dc-oncall"):
            with self.assertRaises(PermissionError):
                dc.countersign_dual_control(
                    conn,
                    tenant_id=T_BULK,
                    request_id=pending.request_id,
                    expected_commitment=pending.action_commitment,
                    second_actor_ref=bad_seat,
                    reason="Unauthorized attempt",
                    now=BASE_NOW + timedelta(seconds=10),
                )

        # Countersign by active shield_officer succeeds
        dc.countersign_dual_control(
            conn,
            tenant_id=T_BULK,
            request_id=pending.request_id,
            expected_commitment=pending.action_commitment,
            second_actor_ref="dc-shield",
            reason="Shield officer verified redaction and scope",
            now=BASE_NOW + timedelta(seconds=15),
        )

        # Expired boundary refuses
        with self.assertRaises(PermissionError):
            export_card(
                conn,
                tenant_id=T_BULK,
                card_id=card,
                dual_control_request_id=pending.request_id,
                dual_control_now=BASE_NOW + timedelta(seconds=600),
            )

        # Valid live consumption succeeds and bundle verifies GREEN
        bundle = export_card(
            conn,
            tenant_id=T_BULK,
            card_id=card,
            dual_control_request_id=pending.request_id,
            dual_control_now=BASE_NOW + timedelta(seconds=30),
            executed_by_ref="dc-dean",
        )
        self.assertEqual(len(bundle["events"]), 155)
        self._verify_bundle(bundle)

        # Single-use replay refuses
        with self.assertRaises(PermissionError):
            export_card(
                conn,
                tenant_id=T_BULK,
                card_id=card,
                dual_control_request_id=pending.request_id,
                dual_control_now=BASE_NOW + timedelta(seconds=35),
            )

        # Deactivated signer refuses live even on a freshly countersigned grant
        deact_req = dc.initiate_bulk_person_export(
            conn,
            tenant_id=T_BULK,
            export_scope=plan["export_scope"],
            subject_count=plan["subject_count"],
            query_hash=plan["query_hash"],
            first_actor_ref="dc-dean",
            reason="Second bulk export for deactivation witness",
            ttl_seconds=600,
            now=BASE_NOW + timedelta(seconds=40),
        )
        dc.countersign_dual_control(
            conn,
            tenant_id=T_BULK,
            request_id=deact_req.request_id,
            expected_commitment=deact_req.action_commitment,
            second_actor_ref="dc-provost",
            reason="Provost co-signed",
            now=BASE_NOW + timedelta(seconds=45),
        )
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T_BULK,))
            cur.execute(
                "UPDATE spine.operators SET active = false "
                "WHERE tenant_id = %s AND handle = 'dc-provost'",
                (T_BULK,),
            )
        try:
            with self.assertRaises(PermissionError):
                export_card(
                    conn,
                    tenant_id=T_BULK,
                    card_id=card,
                    dual_control_request_id=deact_req.request_id,
                    dual_control_now=BASE_NOW + timedelta(seconds=50),
                )
        finally:
            with self.admin.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T_BULK,))
                cur.execute(
                    "UPDATE spine.operators SET active = true "
                    "WHERE tenant_id = %s AND handle = 'dc-provost'",
                    (T_BULK,),
                )

    def test_pg_p1_2_additive_event_subject_sum_blocks_split_row_evasion(self):
        card_a = self._create_card(T_SPLIT)
        card_b = self._create_card(T_SPLIT)
        rows = [
            (
                card_a,
                "notice.drafted",
                {
                    "recipient_count": 80,
                    "_actor": {"type": "system_job", "ref": "draft-worker"},
                },
            ),
            (
                card_b,
                "notice.drafted",
                {
                    "recipient_count": 80,
                    "_actor": {"type": "system_job", "ref": "draft-worker"},
                },
            ),
        ]
        self._stage_and_seal(T_SPLIT, [card_a, card_b], rows)
        conn = self._app_conn(T_SPLIT)

        plan = plan_bulk_export(conn, tenant_id=T_SPLIT, card_id=card_a)
        self.assertEqual(plan["subject_count"], 160)
        with self.assertRaises(PermissionError):
            export_card(conn, tenant_id=T_SPLIT, card_id=card_a)

        # Card-scoped export for card_a carries only 80 subjects -> allowed!
        scoped = export_card_scoped(conn, tenant_id=T_SPLIT, card_id=card_a)
        self.assertEqual([e["card_id"] for e in scoped["events"]], [card_a])
        self._verify_bundle(scoped)

        # Full-chain export succeeds once countersigned for subject_count=160
        req = dc.initiate_bulk_person_export(
            conn,
            tenant_id=T_SPLIT,
            export_scope=export_scope_for_card(card_a, scoped=False),
            subject_count=160,
            query_hash=compute_export_query_hash(
                tenant_id=T_SPLIT, card_id=card_a, scoped=False
            ),
            first_actor_ref="dc-dean",
            reason="Authorized split-event full chain export",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        dc.countersign_dual_control(
            conn,
            tenant_id=T_SPLIT,
            request_id=req.request_id,
            expected_commitment=req.action_commitment,
            second_actor_ref="dc-provost",
            reason="Provost verified split-event total 160",
            now=BASE_NOW + timedelta(seconds=10),
        )
        bundle = export_card(
            conn,
            tenant_id=T_SPLIT,
            card_id=card_a,
            dual_control_request_id=req.request_id,
            dual_control_now=BASE_NOW + timedelta(seconds=20),
        )
        self.assertEqual(len(bundle["events"]), 2)
        self._verify_bundle(bundle)

    def test_pg_impact_snapshots_sum_and_cross_mode_non_replay(self):
        card_a = self._create_card(T_SNAP)
        card_b = self._create_card(T_SNAP)
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T_SNAP,))
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES ('snap-rel/v1', 'graph', "
                "'founder (test)', '2026-12-15', 'export dual-control snapshot fixture') "
                "ON CONFLICT (release_id) DO NOTHING"
            )
            for cid, cnt in ((card_a, 80), (card_b, 85)):
                cur.execute(
                    "INSERT INTO spine.impact_snapshots ("
                    "tenant_id, card_id, criteria_version, graph_release_ref, "
                    "memberships_digest, threshold_versions, recipient_count, "
                    "inclusion_traces"
                    ") VALUES (%s, %s, 'v1', 'snap-rel/v1', %s, '{}'::jsonb, %s, '[]'::jsonb)",
                    (T_SNAP, cid, b"\xaa" * 32, cnt),
                )
        rows = [
            (
                card_a,
                "report.received",
                {"_actor": {"type": "system_job", "ref": "intake-job"}},
            ),
            (
                card_b,
                "report.received",
                {"_actor": {"type": "system_job", "ref": "intake-job"}},
            ),
        ]
        self._stage_and_seal(T_SNAP, [card_a, card_b], rows)
        conn = self._app_conn(T_SNAP)

        # Full-chain sums 80 + 85 = 165 > 150 -> refused without dual control
        with self.assertRaises(PermissionError):
            export_card(conn, tenant_id=T_SNAP, card_id=card_a)

        # Scoped export for card_a sees only 80 <= 150 -> allowed
        scoped = export_card_scoped(conn, tenant_id=T_SNAP, card_id=card_a)
        self._verify_bundle(scoped)

        # A card_scoped grant cannot unlock full-chain export_card
        scoped_req = dc.initiate_bulk_person_export(
            conn,
            tenant_id=T_SNAP,
            export_scope=export_scope_for_card(card_a, scoped=True),
            subject_count=165,
            query_hash=compute_export_query_hash(
                tenant_id=T_SNAP, card_id=card_a, scoped=True
            ),
            first_actor_ref="dc-dean",
            reason="Scoped grant that must not unlock full chain",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        dc.countersign_dual_control(
            conn,
            tenant_id=T_SNAP,
            request_id=scoped_req.request_id,
            expected_commitment=scoped_req.action_commitment,
            second_actor_ref="dc-shield",
            reason="Shield co-sign scoped",
            now=BASE_NOW + timedelta(seconds=10),
        )
        with self.assertRaises(ValueError):
            export_card(
                conn,
                tenant_id=T_SNAP,
                card_id=card_a,
                dual_control_request_id=scoped_req.request_id,
                dual_control_now=BASE_NOW + timedelta(seconds=20),
            )

    def test_pg_p0_1_human_actors_gated_while_pure_system_job_chain_passes(self):
        # 151 distinct human actors in spine.events -> REFUSED without dual control
        card_h = self._create_card(T_ACTOR)
        human_rows = [
            (
                card_h,
                "report.received",
                {"_actor": {"type": "human", "ref": f"reporter-{i:04d}"}},
            )
            for i in range(151)
        ]
        self._stage_and_seal(T_ACTOR, [card_h], human_rows)
        conn_h = self._app_conn(T_ACTOR)
        with self.assertRaises(PermissionError):
            export_card(conn_h, tenant_id=T_ACTOR, card_id=card_h)

        # 160 distinct system_job actors with no person payload -> ALLOWED
        card_s = self._create_card(T_SYS)
        sys_rows = [
            (
                card_s,
                "report.received",
                {"_actor": {"type": "system_job", "ref": f"job-{i:04d}"}},
            )
            for i in range(160)
        ]
        self._stage_and_seal(T_SYS, [card_s], sys_rows)
        conn_s = self._app_conn(T_SYS)
        bundle = export_card(conn_s, tenant_id=T_SYS, card_id=card_s)
        self.assertEqual(len(bundle["events"]), 160)
        self._verify_bundle(bundle)

    def test_pg_r2_p0_1_terminal_organ_seals_over_cap_campus_while_export_card_refuses(
        self,
    ):
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T_TERM,))
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, resolve, protect, overlay) "
                "VALUES (%s, 'resolved_pending_proof', 'verified_resolved', "
                "'protect_complete', 'none') RETURNING card_id::text",
                (T_TERM,),
            )
            card_a = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'triaged') "
                "RETURNING card_id::text",
                (T_TERM,),
            )
            card_b = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES ('term-rel/v1', 'graph', "
                "'founder (test)', '2026-12-15', 'terminal over-cap witness') "
                "ON CONFLICT (release_id) DO NOTHING"
            )
            for cid in (card_a, card_b):
                cur.execute(
                    "INSERT INTO spine.impact_snapshots ("
                    "tenant_id, card_id, criteria_version, graph_release_ref, "
                    "memberships_digest, threshold_versions, recipient_count, "
                    "inclusion_traces"
                    ") VALUES (%s, %s, 'v1', 'term-rel/v1', %s, '{}'::jsonb, 80, '[]'::jsonb)",
                    (T_TERM, cid, b"\xbb" * 32),
                )
        rows = [
            (
                card_a,
                "notice.drafted",
                {"recipient_count": 80, "_actor": {"type": "system_job", "ref": "draft-worker"}},
            ),
            (
                card_b,
                "notice.drafted",
                {"recipient_count": 80, "_actor": {"type": "system_job", "ref": "draft-worker"}},
            ),
        ]
        self._stage_and_seal(T_TERM, [card_a, card_b], rows)

        conn = self._app_conn(T_TERM)
        # Public export_card MUST still refuse without two-human dual control (160 > 150)
        with self.assertRaises(PermissionError):
            export_card(conn, tenant_id=T_TERM, card_id=card_a)

        # Worker terminal organ seals proof cleanly via verify_export_for_terminal_seal
        out = worker_mod._terminal(
            conn,
            tenant_id=T_TERM,
            sign=self.signer,
            trusted_ca_pem=self.trusted_ca,
        )
        self.assertEqual(out["resolved"], 1, out)
        self.assertEqual(out["held"], [], out)
        with conn.cursor() as cur:
            cur.execute(
                "SELECT base FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                (T_TERM, card_a),
            )
            self.assertEqual(cur.fetchone()[0], "resolved")

        # Even after sealing, public export_card STILL refuses without dual control
        with self.assertRaises(PermissionError):
            export_card(conn, tenant_id=T_TERM, card_id=card_a)

    def test_pg_r2_p0_2_harmed_recipients_and_p1_2_reassessed_dedup(self):
        # P0-2: correction.issued carrying 160 harmed_recipients refuses export_card
        card_c = self._create_card(T_CORR)
        harmed = [f"pg-harmed-{i:04d}@example.edu" for i in range(160)]
        self._stage_and_seal(
            T_CORR,
            [card_c],
            [
                (
                    card_c,
                    "correction.issued",
                    {
                        "corrects_event_id": "00000000-0000-4000-8000-0000000000cc",
                        "reason": "fictional correction",
                        "harmed_recipients": harmed,
                        "_actor": {"type": "human", "ref": "dc-dean"},
                    },
                )
            ],
        )
        conn_c = self._app_conn(T_CORR)
        with self.assertRaises(PermissionError) as ctx:
            export_card(conn_c, tenant_id=T_CORR, card_id=card_c)
        self.assertNotIn("pg-harmed-", str(ctx.exception))
        self.assertNotIn("@example.edu", str(ctx.exception))

        # P1-2: 16 repeated impact.reassessed events on the same (card, notice_id)
        # with recipient_count=10 stay at subject_count=10 -> export allowed!
        card_r = self._create_card(T_REASSESS)
        notice_id = "00000000-0000-4000-8000-00000000f101"
        reassess_rows = [
            (
                card_r,
                "impact.reassessed",
                {
                    "notice_id": notice_id,
                    "previous_count": 10,
                    "recipient_count": 10,
                    "_actor": {"type": "system_job", "ref": "notify.reassess"},
                },
            )
            for _ in range(16)
        ]
        self._stage_and_seal(T_REASSESS, [card_r], reassess_rows)
        conn_r = self._app_conn(T_REASSESS)
        plan_r = plan_bulk_export(conn_r, tenant_id=T_REASSESS, card_id=card_r)
        self.assertEqual(plan_r["subject_count"], 10)
        bundle_r = export_card(conn_r, tenant_id=T_REASSESS, card_id=card_r)
        self.assertEqual(len(bundle_r["events"]), 16)
        self._verify_bundle(bundle_r)


if __name__ == "__main__":
    unittest.main()
