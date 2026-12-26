"""Phase 3 [P0] Two-Human Dual Control for Gravest Powers — live PG18 integration tests.

Exercises `packages.spine.dual_control` and migration `0157_two_human_dual_control.sql`
on a live PostgreSQL 18 database as the runtime `spine_app` role (NOSUPERUSER,
NOBYPASSRLS, FORCE RLS bound):

  - All four gravest powers end-to-end (`over_cap_send`, `structural_graph_edit`,
    `bulk_person_export`, `privileged_capability_grant`)
  - Self-countersign rejection across direct, case, NFKC fullwidth, and
    handle-vs-UUID evasions
  - Unauthorized seat refusal (`on_call` only, zoned approver on campus-wide
    power) and post-signing seat deactivation refusal
  - Action commitment mismatch, parameter tampering, cross-power replay, and
    single-use consumption replay refusal
  - Explicit refusal by a second eligible human permanently closing the request
  - Exact expiry boundary enforcement (both Python and DB trigger)
  - Idempotent retry by the same second signer
  - True concurrent second-signers AND concurrent consumers behind
    `threading.Barrier(2)` across separate `spine_app` PG connections
  - Cross-tenant isolation under `FORCE RLS` + `assert_session_tenant`
  - DB-level immutability & trigger checks (direct `countersigned` INSERT
    refused, DELETE/TRUNCATE refused under ordinary AND `replica` mode,
    `SET search_path = pg_catalog, pg_temp` pinned on trigger function)
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
import pathlib
import shutil
import sys
import tempfile
import threading
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import dual_control as dc  # noqa: E402
from packages.spine import roles as roles_mod  # noqa: E402
from packages.spine.notify.aggregate_cap import AggregateCapExceeded  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.dispatch import (  # noqa: E402
    EpochStale,
    NotFictional,
    claim_for_send,
    current_epoch,
    prepare_proceed_to_wire,
    proceed_to_wire,
    verify_hold_epoch,
)
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify import freeze as freeze_mod  # noqa: E402
from packages.spine.proof.export import (  # noqa: E402
    export_card,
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
from packages.spine.tests import lock_waits  # noqa: E402
from packages.spine.tests.local_tsa import _generate_local_tsa  # noqa: E402

T1 = db_util.TENANT
T2 = "00000000-0000-4000-8000-0000000000d2"
T3 = "00000000-0000-4000-8000-0000000000d3"
T4 = "00000000-0000-4000-8000-0000000000d4"
T5 = "00000000-0000-4000-8000-0000000000d5"
T3_RELEASE = "dc-proof-graph/v1"
BASE_NOW = datetime(2026, 12, 7, 15, 0, 0, tzinfo=timezone.utc)

HASH_A = hashlib.sha256(b"pg-artifact-alpha").digest()
HASH_B = hashlib.sha256(b"pg-artifact-beta").digest()
NOTICE_1 = "11111111-1111-4111-8111-111111111111"
NOTICE_2 = "22222222-2222-4222-8222-222222222222"


class DualControlPGTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.admin = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.admin.cursor() as cur:
            # Seed a second and third campus-wide approver + an inactive approver on T1,
            # plus a second synthetic tenant T2 with its own approvers.
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, "
                "password_hash, active) VALUES "
                "(%s, 'provost-chen', 'Provost Chen', crypt('meridian-sandbox', gen_salt('bf')), true), "
                "(%s, 'vp-safety', 'VP Safety', crypt('meridian-sandbox', gen_salt('bf')), true), "
                "(%s, 'former-dean', 'Former Dean', crypt('meridian-sandbox', gen_salt('bf')), false) "
                "ON CONFLICT (tenant_id, handle) DO NOTHING",
                (T1, T1, T1),
            )
            cur.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) VALUES "
                "(%s, 'provost-chen', 'approver', NULL, 'test:p3-dual-control'), "
                "(%s, 'vp-safety', 'approver', NULL, 'test:p3-dual-control'), "
                "(%s, 'former-dean', 'approver', NULL, 'test:p3-dual-control') "
                "ON CONFLICT DO NOTHING",
                (T1, T1, T1),
            )
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, 'dual-control-rival', 'Dual Control Rival Campus', true) "
                "ON CONFLICT (tenant_id) DO NOTHING",
                (T2,),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T2,))
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, "
                "password_hash, active) VALUES "
                "(%s, 'rival-dean', 'Rival Dean', crypt('meridian-sandbox', gen_salt('bf')), true), "
                "(%s, 'rival-provost', 'Rival Provost', crypt('meridian-sandbox', gen_salt('bf')), true) "
                "ON CONFLICT (tenant_id, handle) DO NOTHING",
                (T2, T2),
            )
            cur.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) VALUES "
                "(%s, 'rival-dean', 'approver', NULL, 'test:p3-dual-control'), "
                "(%s, 'rival-provost', 'approver', NULL, 'test:p3-dual-control') "
                "ON CONFLICT DO NOTHING",
                (T2, T2),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    @classmethod
    def tearDownClass(cls):
        cls.admin.close()
        db_util.stop_db()

    def _app_conn(self, tenant_id: str | None = T1) -> psycopg.Connection:
        """Open a real `spine_app` (NOSUPERUSER, NOBYPASSRLS) connection."""
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute("SET ROLE spine_app")
            if tenant_id is not None:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            else:
                cur.execute("SELECT set_config('app.tenant_id', '', false)")
        return conn

    # ── 1. All four gravest powers under `spine_app` + FORCE RLS ────────

    def test_all_four_gravest_powers_under_spine_app(self):
        conn = self._app_conn(T1)

        # (1) over_cap_send (campus-wide: dean-rivera + provost-chen)
        req1 = dc.initiate_over_cap_send(
            conn,
            tenant_id=T1,
            notice_id=NOTICE_1,
            recipient_count=260,
            artifact_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Over-cap campus heat advisory",
            ttl_seconds=600,
            now=BASE_NOW,
            zone=None,
        )
        dc.countersign_dual_control(
            conn,
            tenant_id=T1,
            request_id=req1.request_id,
            expected_commitment=req1.action_commitment,
            second_actor_ref="provost-chen",
            reason="Verified audience count and notice wording",
            now=BASE_NOW + timedelta(seconds=15),
        )
        # Tampered recipient count fails closed
        with self.assertRaises(ValueError):
            dc.authorize_over_cap_send(
                conn,
                tenant_id=T1,
                request_id=req1.request_id,
                notice_id=NOTICE_1,
                recipient_count=261,
                artifact_hash=HASH_A,
                executed_by_ref="dispatch-worker",
                now=BASE_NOW + timedelta(seconds=20),
                zone=None,
            )
        consumed1 = dc.authorize_over_cap_send(
            conn,
            tenant_id=T1,
            request_id=req1.request_id,
            notice_id=NOTICE_1,
            recipient_count=260,
            artifact_hash=HASH_A,
            executed_by_ref="dispatch-worker",
            now=BASE_NOW + timedelta(seconds=25),
            zone=None,
        )
        self.assertEqual(consumed1.state, "consumed")
        # Single-use replay refused
        with self.assertRaises(PermissionError):
            dc.authorize_over_cap_send(
                conn,
                tenant_id=T1,
                request_id=req1.request_id,
                notice_id=NOTICE_1,
                recipient_count=260,
                artifact_hash=HASH_A,
                executed_by_ref="dispatch-worker",
                now=BASE_NOW + timedelta(seconds=30),
                zone=None,
            )

        # (2) structural_graph_edit (campus-wide: dean-rivera + provost-chen)
        req2 = dc.initiate_structural_graph_edit(
            conn,
            tenant_id=T1,
            graph_id="meridian-graph-2026-12",
            release_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Add emergency shelter node and routing edges",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        dc.countersign_dual_control(
            conn,
            tenant_id=T1,
            request_id=req2.request_id,
            expected_commitment=req2.action_commitment,
            second_actor_ref="provost-chen",
            reason="Verified structural diff",
            now=BASE_NOW + timedelta(seconds=20),
        )
        consumed2 = dc.authorize_structural_graph_edit(
            conn,
            tenant_id=T1,
            request_id=req2.request_id,
            graph_id="meridian-graph-2026-12",
            release_hash=HASH_A,
            executed_by_ref="dean-rivera",
            now=BASE_NOW + timedelta(seconds=30),
        )
        self.assertEqual(consumed2.state, "consumed")

        # (3) bulk_person_export (campus-wide: dean-rivera + shield-officer)
        req3 = dc.initiate_bulk_person_export(
            conn,
            tenant_id=T1,
            export_scope="exit-portability-2026q4",
            subject_count=510,
            query_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Annual exit portability drill export",
            ttl_seconds=900,
            now=BASE_NOW,
        )
        dc.countersign_dual_control(
            conn,
            tenant_id=T1,
            request_id=req3.request_id,
            expected_commitment=req3.action_commitment,
            second_actor_ref="shield-officer",
            reason="Verified reporter shield exclusion",
            now=BASE_NOW + timedelta(seconds=20),
        )
        consumed3 = dc.authorize_bulk_person_export(
            conn,
            tenant_id=T1,
            request_id=req3.request_id,
            export_scope="exit-portability-2026q4",
            subject_count=510,
            query_hash=HASH_A,
            executed_by_ref="export-worker",
            now=BASE_NOW + timedelta(seconds=30),
        )
        self.assertEqual(consumed3.state, "consumed")

        # (4) privileged_capability_grant (zone-north: ops-lead + dean-rivera)
        req4 = dc.initiate_privileged_capability_grant(
            conn,
            tenant_id=T1,
            grantee_ref="r-okafor",
            capability_name="approver",
            zone="zone-north",
            first_actor_ref="ops-lead",
            reason="Temporary break coverage in zone-north",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        dc.countersign_dual_control(
            conn,
            tenant_id=T1,
            request_id=req4.request_id,
            expected_commitment=req4.action_commitment,
            second_actor_ref="dean-rivera",
            reason="Confirmed time-bounded delegation",
            now=BASE_NOW + timedelta(seconds=20),
        )
        consumed4 = dc.authorize_privileged_capability_grant(
            conn,
            tenant_id=T1,
            request_id=req4.request_id,
            grantee_ref="r-okafor",
            capability_name="approver",
            zone="zone-north",
            executed_by_ref="dean-rivera",
            now=BASE_NOW + timedelta(seconds=30),
        )
        self.assertEqual(consumed4.state, "consumed")

    # ── 2. Self-countersign evasions, unauthorized & inactive seats ─────

    def test_self_countersign_unauthorized_and_deactivated_seats(self):
        conn = self._app_conn(T1)
        with conn.cursor() as cur:
            cur.execute(
                "SELECT operator_id FROM spine.operators "
                "WHERE tenant_id = %s AND handle = 'dean-rivera'",
                (T1,),
            )
            dean_uuid = str(cur.fetchone()[0])

        req = dc.initiate_structural_graph_edit(
            conn,
            tenant_id=T1,
            graph_id="meridian-graph-self",
            release_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Self-countersign PG guard test",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        for trick in (
            "dean-rivera",
            "DEAN-RIVERA",
            "\uff44\uff45\uff41\uff4e\uff0d\uff52\uff49\uff56\uff45\uff52\uff41",
            dean_uuid,
            dean_uuid.upper(),
        ):
            with self.subTest(trick=trick):
                with self.assertRaises(PermissionError):
                    dc.countersign_dual_control(
                        conn,
                        tenant_id=T1,
                        request_id=req.request_id,
                        expected_commitment=req.action_commitment,
                        second_actor_ref=trick,
                        reason="Self-sign attempt",
                        now=BASE_NOW + timedelta(seconds=5),
                    )

        # Unauthorized seats refused
        for bad_actor in ("r-okafor", "ops-lead", "former-dean"):
            with self.subTest(bad_actor=bad_actor):
                with self.assertRaises(PermissionError):
                    dc.countersign_dual_control(
                        conn,
                        tenant_id=T1,
                        request_id=req.request_id,
                        expected_commitment=req.action_commitment,
                        second_actor_ref=bad_actor,
                        reason="Unauthorized actor attempt",
                        now=BASE_NOW + timedelta(seconds=5),
                    )

        # Countersign lawfully, then deactivate second signer -> consume MUST refuse
        dc.countersign_dual_control(
            conn,
            tenant_id=T1,
            request_id=req.request_id,
            expected_commitment=req.action_commitment,
            second_actor_ref="vp-safety",
            reason="Countersign before seat deactivation",
            now=BASE_NOW + timedelta(seconds=10),
        )
        try:
            with self.admin.cursor() as cur:
                cur.execute(
                    "UPDATE spine.operators SET active = false "
                    "WHERE tenant_id = %s AND handle = 'vp-safety'",
                    (T1,),
                )
            with self.assertRaises(PermissionError):
                dc.authorize_structural_graph_edit(
                    conn,
                    tenant_id=T1,
                    request_id=req.request_id,
                    graph_id="meridian-graph-self",
                    release_hash=HASH_A,
                    executed_by_ref="dean-rivera",
                    now=BASE_NOW + timedelta(seconds=20),
                )
        finally:
            with self.admin.cursor() as cur:
                cur.execute(
                    "UPDATE spine.operators SET active = true "
                    "WHERE tenant_id = %s AND handle = 'vp-safety'",
                    (T1,),
                )

    # ── 3. Explicit refusal & expiry ────────────────────────────────────

    def test_explicit_refusal_and_expiry(self):
        conn = self._app_conn(T1)
        req = dc.initiate_bulk_person_export(
            conn,
            tenant_id=T1,
            export_scope="refusal-probe-scope",
            subject_count=300,
            query_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Export request to be refused",
            ttl_seconds=300,
            now=BASE_NOW,
        )
        refused = dc.refuse_dual_control(
            conn,
            tenant_id=T1,
            request_id=req.request_id,
            refused_by_ref="shield-officer",
            reason="Insufficient minimization for export scope",
            now=BASE_NOW + timedelta(seconds=10),
        )
        self.assertEqual(refused.state, "refused")
        with self.assertRaises(PermissionError):
            dc.countersign_dual_control(
                conn,
                tenant_id=T1,
                request_id=req.request_id,
                expected_commitment=req.action_commitment,
                second_actor_ref="provost-chen",
                reason="Attempting to override refusal",
                now=BASE_NOW + timedelta(seconds=20),
            )

        # Expiry at exact boundary
        exp_req = dc.initiate_structural_graph_edit(
            conn,
            tenant_id=T1,
            graph_id="meridian-graph-expiry",
            release_hash=HASH_B,
            first_actor_ref="dean-rivera",
            reason="Short TTL expiry check",
            ttl_seconds=30,
            now=BASE_NOW,
        )
        with self.assertRaises(PermissionError):
            dc.countersign_dual_control(
                conn,
                tenant_id=T1,
                request_id=exp_req.request_id,
                expected_commitment=exp_req.action_commitment,
                second_actor_ref="provost-chen",
                reason="Arrived at exact expiry",
                now=BASE_NOW + timedelta(seconds=30),
            )

    # ── 4. Concurrent second-signers & concurrent consumers (Barrier(2)) ─

    def _both_at_the_request(self, request_id, first, second):
        """Run two acts, each on its own session, that start while this test
        holds the request's row, and let them go once BOTH are seen waiting in
        the locking read of that row. The statement matters: an act that read
        the row without locking it would wait too, later, at its UPDATE."""
        out = {}

        def run(tag, act):
            try:
                out[tag] = act(conns[tag])
            except Exception as exc:  # noqa: BLE001 - the test judges it
                out[tag] = exc

        conns = {tag: self._app_conn(T1) for tag, _ in (first, second)}
        threads = {
            tag: threading.Thread(target=run, args=(tag, act), name=tag, daemon=True)
            for tag, act in (first, second)
        }
        with psycopg.connect(db_util.DSN) as holder:
            holder.execute(
                "SELECT 1 FROM spine.dual_control_requests "
                "WHERE request_id = %s::uuid FOR UPDATE", (request_id,))
            for tag, thread in threads.items():
                thread.start()
                self.assertTrue(
                    lock_waits.seen_waiting(
                        holder, thread, waiter=conns[tag],
                        query="request_id = $2 FOR UPDATE"),
                    f"{tag} never waited for the request: {out}")
        lock_waits.finish(self, *threads.values())
        return out

    def test_concurrent_second_signers_and_consumers_barrier_2(self):
        conn_init = self._app_conn(T1)
        req = dc.initiate_structural_graph_edit(
            conn_init,
            tenant_id=T1,
            graph_id="meridian-graph-concurrent",
            release_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Live PG FOR UPDATE serialization check",
            ttl_seconds=600,
            now=BASE_NOW,
        )

        def countersign(actor: str):
            return lambda c: dc.countersign_dual_control(
                c,
                tenant_id=T1,
                request_id=req.request_id,
                expected_commitment=req.action_commitment,
                second_actor_ref=actor,
                reason=f"Concurrent co-sign by {actor}",
                now=BASE_NOW + timedelta(seconds=10),
            )

        signed = self._both_at_the_request(
            req.request_id,
            ("provost-chen", countersign("provost-chen")),
            ("vp-safety", countersign("vp-safety")),
        )
        oks = [who for who, got in signed.items() if not isinstance(got, Exception)]
        errs = [got for got in signed.values() if isinstance(got, Exception)]
        self.assertEqual(len(oks), 1, f"Expected strictly 1 countersigner winner: {signed}")
        self.assertEqual(signed[oks[0]].second_actor_ref, oks[0])
        self.assertIsInstance(errs[0], ValueError, signed)
        self.assertIn("countersigned by another operator", str(errs[0]))
        winner = oks[0]

        # Idempotent retry by the winning second signer succeeds cleanly
        retried = dc.countersign_dual_control(
            conn_init,
            tenant_id=T1,
            request_id=req.request_id,
            expected_commitment=req.action_commitment,
            second_actor_ref=winner,
            reason="Idempotent retry after network timeout",
            now=BASE_NOW + timedelta(seconds=12),
        )
        self.assertEqual(retried.second_actor_ref, winner)

        # Now race two concurrent consumers on the same countersigned request
        def consume(tag: str):
            return lambda c: dc.authorize_structural_graph_edit(
                c,
                tenant_id=T1,
                request_id=req.request_id,
                graph_id="meridian-graph-concurrent",
                release_hash=HASH_A,
                executed_by_ref=tag,
                now=BASE_NOW + timedelta(seconds=20),
            )

        used = self._both_at_the_request(
            req.request_id, ("worker-a", consume("worker-a")), ("worker-b", consume("worker-b")))
        refused = [got for got in used.values() if isinstance(got, Exception)]
        self.assertEqual(len(refused), 1, used)
        self.assertIsInstance(refused[0], PermissionError, used)
        self.assertIn("already been consumed", str(refused[0]))

    # ── 5. Cross-tenant FORCE RLS isolation ─────────────────────────────

    def test_cross_tenant_force_rls_isolation(self):
        conn_t1 = self._app_conn(T1)
        conn_t2 = self._app_conn(T2)

        req = dc.initiate_structural_graph_edit(
            conn_t1,
            tenant_id=T1,
            graph_id="meridian-graph-rls",
            release_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Tenant T1 private dual-control request",
            ttl_seconds=600,
            now=BASE_NOW,
        )

        # Under spine_app with app.tenant_id = T2, T1's row is invisible (0 rows)
        with conn_t2.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.dual_control_requests "
                "WHERE request_id = %s",
                (req.request_id,),
            )
            self.assertEqual(cur.fetchone()[0], 0)

        # Passing T1 on a T2 session fails assert_session_tenant
        with self.assertRaises(ValueError):
            dc.countersign_dual_control(
                conn_t2,
                tenant_id=T1,
                request_id=req.request_id,
                expected_commitment=req.action_commitment,
                second_actor_ref="rival-dean",
                reason="Cross-tenant session attack",
                now=BASE_NOW + timedelta(seconds=5),
            )

        # Passing T2 with T1's request_id sees nothing and fails closed
        with self.assertRaises(ValueError):
            dc.countersign_dual_control(
                conn_t2,
                tenant_id=T2,
                request_id=req.request_id,
                expected_commitment=req.action_commitment,
                second_actor_ref="rival-dean",
                reason="Cross-tenant id probe",
                now=BASE_NOW + timedelta(seconds=5),
            )

    # ── 6. DB-level trigger, search_path pin, and replica-mode refusal ──

    def test_db_trigger_search_path_and_immutability_under_replica(self):
        with self.admin.cursor() as cur:
            cur.execute(
                "SELECT proconfig FROM pg_catalog.pg_proc p "
                "JOIN pg_catalog.pg_namespace n ON n.oid = p.pronamespace "
                "WHERE n.nspname = 'spine' AND p.proname = 'a_dual_control_request_is_kept'"
            )
            proconfig = cur.fetchone()[0]
            self.assertIn("search_path=pg_catalog, pg_temp", proconfig)

        # Direct INSERT in countersigned state is refused by trigger
        with psycopg.connect(db_util.DSN) as c:
            with c.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                with self.assertRaises(psycopg.errors.CheckViolation) as caught:
                    cur.execute(
                        "INSERT INTO spine.dual_control_requests ("
                        "tenant_id, power_kind, target_ref, action_commitment, "
                        "action_payload, state, first_actor_ref, first_operator_id, "
                        "reason, created_at, ttl_seconds, expires_at, "
                        "second_actor_ref, second_operator_id, second_reason, countersigned_at"
                        ") SELECT %s, 'structural_graph_edit', 'forged', %s, '{}'::jsonb, "
                        "'countersigned', 'dean-rivera', o1.operator_id, 'forged', %s, 60, %s, "
                        "'provost-chen', o2.operator_id, 'forged', %s "
                        "FROM spine.operators o1, spine.operators o2 "
                        "WHERE o1.tenant_id = %s AND o1.handle = 'dean-rivera' "
                        "AND o2.tenant_id = %s AND o2.handle = 'provost-chen'",
                        (T1, HASH_A, BASE_NOW, BASE_NOW + timedelta(seconds=60), BASE_NOW, T1, T1),
                    )
                self.assertIn("a_dual_control_request_is_kept", str(caught.exception))
            c.rollback()

        # DELETE and TRUNCATE refused even under session_replication_role = replica
        conn = self._app_conn(T1)
        req = dc.initiate_structural_graph_edit(
            conn,
            tenant_id=T1,
            graph_id="meridian-graph-immut",
            release_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Immutability trigger witness",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        for sql_stmt in (
            f"DELETE FROM spine.dual_control_requests WHERE request_id = '{req.request_id}'",
            "TRUNCATE spine.dual_control_requests",
            f"UPDATE spine.dual_control_requests SET target_ref = 'tampered' WHERE request_id = '{req.request_id}'",
        ):
            with psycopg.connect(db_util.DSN) as c:
                with c.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                    cur.execute("SET LOCAL session_replication_role = 'replica'")
                    with self.assertRaises(psycopg.errors.CheckViolation) as caught:
                        cur.execute(sql_stmt)
                    self.assertIn("a_dual_control_request_is_kept", str(caught.exception))
                c.rollback()

    # ── 7. Surgical cure PG18 witnesses (zone binding, causal clocks, DB CHECKs) ─

    def test_zone_binding_causal_ordering_and_db_checks_under_spine_app(self):
        conn = self._app_conn(T1)

        # P0 #1 & R2-P0-2: zone-north vs campus-wide None commitments differ
        # on privileged_capability_grant; over_cap_send rejects non-None zone
        req_z = dc.initiate_privileged_capability_grant(
            conn,
            tenant_id=T1,
            grantee_ref="r-okafor",
            capability_name="approver",
            zone="zone-north",
            first_actor_ref="ops-lead",
            reason="Zone-north capability grant advisory",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        t_none, p_none = dc.build_privileged_capability_grant_payload(
            grantee_ref="r-okafor",
            capability_name="approver",
            zone=None,
        )
        c_none = dc.compute_action_commitment(
            tenant_id=T1,
            power_kind="privileged_capability_grant",
            target_ref=t_none,
            action_payload=p_none,
            zone=None,
        )
        self.assertNotEqual(req_z.action_commitment, c_none)
        with self.assertRaises(ValueError):
            dc.countersign_dual_control(
                conn,
                tenant_id=T1,
                request_id=req_z.request_id,
                expected_commitment=c_none,
                second_actor_ref="dean-rivera",
                reason="Cross-zone commitment mismatch",
                now=BASE_NOW + timedelta(seconds=10),
            )

        # P0 #1 DB CHECK: campus-wide power with non-NULL zone refused by CHECK
        with psycopg.connect(db_util.DSN) as c:
            with c.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                with self.assertRaises(psycopg.errors.CheckViolation) as caught:
                    cur.execute(
                        "INSERT INTO spine.dual_control_requests ("
                        "tenant_id, power_kind, target_ref, action_commitment, "
                        "action_payload, zone, state, first_actor_ref, first_operator_id, "
                        "reason, created_at, ttl_seconds, expires_at"
                        ") SELECT %s, 'structural_graph_edit', 'zoned-graph', %s, '{}'::jsonb, "
                        "'zone-north', 'pending', 'dean-rivera', o.operator_id, 'bad zone', "
                        "%s, 60, %s FROM spine.operators o "
                        "WHERE o.tenant_id = %s AND o.handle = 'dean-rivera'",
                        (T1, HASH_A, BASE_NOW, BASE_NOW + timedelta(seconds=60), T1),
                    )
                self.assertIn("dual_control_campus_wide_has_no_zone", str(caught.exception))
            c.rollback()

        # P0 #2: causal timestamp ordering on countersign, refuse, and consume
        req_c = dc.initiate_structural_graph_edit(
            conn,
            tenant_id=T1,
            graph_id="meridian-graph-causal-pg",
            release_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="PG causal ordering witness",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        with self.assertRaises(ValueError):
            dc.countersign_dual_control(
                conn,
                tenant_id=T1,
                request_id=req_c.request_id,
                expected_commitment=req_c.action_commitment,
                second_actor_ref="provost-chen",
                reason="Backdated countersign",
                now=BASE_NOW - timedelta(seconds=1),
            )
        with self.assertRaises(ValueError):
            dc.refuse_dual_control(
                conn,
                tenant_id=T1,
                request_id=req_c.request_id,
                refused_by_ref="provost-chen",
                reason="Backdated refusal",
                now=BASE_NOW - timedelta(seconds=1),
            )
        dc.countersign_dual_control(
            conn,
            tenant_id=T1,
            request_id=req_c.request_id,
            expected_commitment=req_c.action_commitment,
            second_actor_ref="provost-chen",
            reason="Lawful co-sign at +30s",
            now=BASE_NOW + timedelta(seconds=30),
        )
        with self.assertRaises(ValueError):
            dc.authorize_structural_graph_edit(
                conn,
                tenant_id=T1,
                request_id=req_c.request_id,
                graph_id="meridian-graph-causal-pg",
                release_hash=HASH_A,
                executed_by_ref="dean-rivera",
                now=BASE_NOW + timedelta(seconds=29),
            )
        # DB trigger directly refuses backdated consumed_at < countersigned_at
        with psycopg.connect(db_util.DSN) as c:
            with c.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                with self.assertRaises(psycopg.errors.CheckViolation) as caught:
                    cur.execute(
                        "UPDATE spine.dual_control_requests "
                        "SET state = 'consumed', consumed_at = %s, consumed_by_ref = 'dean-rivera' "
                        "WHERE tenant_id = %s AND request_id = %s",
                        (BASE_NOW + timedelta(seconds=29), T1, req_c.request_id),
                    )
                self.assertIn("a_dual_control_request_is_kept", str(caught.exception))
            c.rollback()

        # DB CHECK directly refuses expires_at != created_at + ttl_seconds * 1s
        with psycopg.connect(db_util.DSN) as c:
            with c.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                with self.assertRaises(psycopg.errors.CheckViolation) as caught:
                    cur.execute(
                        "INSERT INTO spine.dual_control_requests ("
                        "tenant_id, power_kind, target_ref, action_commitment, "
                        "action_payload, state, first_actor_ref, first_operator_id, "
                        "reason, created_at, ttl_seconds, expires_at"
                        ") SELECT %s, 'structural_graph_edit', 'bad-exp', %s, '{}'::jsonb, "
                        "'pending', 'dean-rivera', o.operator_id, 'inflated expiry', "
                        "%s, 60, %s FROM spine.operators o "
                        "WHERE o.tenant_id = %s AND o.handle = 'dean-rivera'",
                        (T1, HASH_A, BASE_NOW, BASE_NOW + timedelta(seconds=120), T1),
                    )
                self.assertIn("dual_control_expiry_after_creation", str(caught.exception))
            c.rollback()

    # ── 8. Round 2 Hardening PG18 Witnesses (D1–D8) ─────────────────────

    def test_pg_d1_is_visible_text_check_refuses_invisible_and_bidi_text(self):
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT operator_id FROM spine.operators "
                "WHERE tenant_id = %s AND handle = 'dean-rivera'",
                (T1,),
            )
            dean_id = str(cur.fetchone()[0])

        # Direct SQL INSERT with zero-width space or bidi override refused by spine.is_visible_text CHECK
        for bad_reason in ("\u200b", "approved \u202e reversed", "\u3000"):
            with self.subTest(bad_reason=repr(bad_reason)):
                with psycopg.connect(db_util.DSN) as c:
                    with c.cursor() as cur:
                        cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                        with self.assertRaises(psycopg.errors.CheckViolation) as caught:
                            cur.execute(
                                "INSERT INTO spine.dual_control_requests ("
                                "tenant_id, power_kind, target_ref, action_commitment, "
                                "action_payload, state, first_actor_ref, first_operator_id, "
                                "reason, created_at, ttl_seconds, expires_at"
                                ") VALUES (%s, 'structural_graph_edit', 'vis-probe', %s, '{}'::jsonb, "
                                "'pending', 'dean-rivera', %s, %s, %s, 60, %s)",
                                (T1, HASH_A, dean_id, bad_reason, BASE_NOW, BASE_NOW + timedelta(seconds=60)),
                            )
                        self.assertIn("dual_control_reason_present", str(caught.exception))
                    c.rollback()

        for bad_target in ("\u200b", "target\u202erev"):
            with self.subTest(bad_target=repr(bad_target)):
                with psycopg.connect(db_util.DSN) as c:
                    with c.cursor() as cur:
                        cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                        with self.assertRaises(psycopg.errors.CheckViolation) as caught:
                            cur.execute(
                                "INSERT INTO spine.dual_control_requests ("
                                "tenant_id, power_kind, target_ref, action_commitment, "
                                "action_payload, state, first_actor_ref, first_operator_id, "
                                "reason, created_at, ttl_seconds, expires_at"
                                ") VALUES (%s, 'structural_graph_edit', %s, %s, '{}'::jsonb, "
                                "'pending', 'dean-rivera', %s, 'valid reason', %s, 60, %s)",
                                (T1, bad_target, HASH_A, dean_id, BASE_NOW, BASE_NOW + timedelta(seconds=60)),
                            )
                        self.assertIn("dual_control_target_ref_present", str(caught.exception))
                    c.rollback()

    def test_pg_d2_connection_contract_refuses_repeatable_read_and_autocommit_false(self):
        conn = self._app_conn(T1)
        req = dc.initiate_structural_graph_edit(
            conn,
            tenant_id=T1,
            graph_id="meridian-graph-pg-d2",
            release_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="PG connection contract witness",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        dc.countersign_dual_control(
            conn,
            tenant_id=T1,
            request_id=req.request_id,
            expected_commitment=req.action_commitment,
            second_actor_ref="provost-chen",
            reason="Valid countersign for PG D2",
            now=BASE_NOW + timedelta(seconds=10),
        )

        # PG_D2A: REPEATABLE READ refused (prevents stale snapshot consumption after deactivation)
        rr_conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(rr_conn.close)
        with rr_conn.cursor() as cur:
            cur.execute("SET ROLE spine_app")
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute("SET SESSION CHARACTERISTICS AS TRANSACTION ISOLATION LEVEL REPEATABLE READ")
        with self.assertRaisesRegex(ValueError, "READ COMMITTED"):
            dc.authorize_structural_graph_edit(
                rr_conn,
                tenant_id=T1,
                request_id=req.request_id,
                graph_id="meridian-graph-pg-d2",
                release_hash=HASH_A,
                executed_by_ref="dean-rivera",
                now=BASE_NOW + timedelta(seconds=20),
            )

        # PG_D2B: autocommit=False refused (prevents caller rollback-replay of single-use consumption)
        non_ac = psycopg.connect(db_util.DSN, autocommit=False)
        self.addCleanup(non_ac.close)
        with non_ac.cursor() as cur:
            cur.execute("SET ROLE spine_app")
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        non_ac.commit()
        with self.assertRaisesRegex(ValueError, "autocommit"):
            dc.authorize_structural_graph_edit(
                non_ac,
                tenant_id=T1,
                request_id=req.request_id,
                graph_id="meridian-graph-pg-d2",
                release_hash=HASH_A,
                executed_by_ref="dean-rivera",
                now=BASE_NOW + timedelta(seconds=20),
            )

        # Also refused inside an open `with conn.transaction():` block (INTRANS)
        with conn.transaction():
            with self.assertRaisesRegex(ValueError, "no transaction open"):
                dc.authorize_structural_graph_edit(
                    conn,
                    tenant_id=T1,
                    request_id=req.request_id,
                    graph_id="meridian-graph-pg-d2",
                    release_hash=HASH_A,
                    executed_by_ref="dean-rivera",
                    now=BASE_NOW + timedelta(seconds=20),
                )

    def test_pg_d3_operator_id_fk_and_handle_mismatch_refused_under_spine_app(self):
        conn = self._app_conn(T1)
        with conn.cursor() as cur:
            cur.execute(
                "SELECT handle, operator_id FROM spine.operators "
                "WHERE tenant_id = %s AND handle IN ('dean-rivera', 'provost-chen')",
                (T1,),
            )
            ids = {h: str(oid) for h, oid in cur.fetchall()}

        # 1. Forged operator UUID (does not exist in spine.operators) refused under spine_app
        #    (BEFORE trigger spine.a_dual_control_request_is_kept fires ahead of the composite FK)
        forged_uuid = "99999999-9999-4999-8999-999999999991"
        with conn.cursor() as cur:
            with self.assertRaises(
                (psycopg.errors.ForeignKeyViolation, psycopg.errors.CheckViolation)
            ) as caught:
                cur.execute(
                    "INSERT INTO spine.dual_control_requests ("
                    "tenant_id, power_kind, target_ref, action_commitment, "
                    "action_payload, state, first_actor_ref, first_operator_id, "
                    "reason, created_at, ttl_seconds, expires_at"
                    ") VALUES (%s, 'structural_graph_edit', 'forged-op-fk', %s, '{}'::jsonb, "
                    "'pending', 'dean-rivera', %s, 'forged operator uuid', %s, 60, %s)",
                    (T1, HASH_A, forged_uuid, BASE_NOW, BASE_NOW + timedelta(seconds=60)),
                )
            msg = str(caught.exception)
            self.assertTrue(
                "dual_control_first_operator_seat" in msg
                or "first_operator_id does not match first_actor_ref" in msg,
                msg,
            )

        # 2. Swapped (handle, operator_id) pair (both valid in spine.operators, but mismatched) refused by trigger!
        with conn.cursor() as cur:
            with self.assertRaises(psycopg.errors.CheckViolation) as caught:
                cur.execute(
                    "INSERT INTO spine.dual_control_requests ("
                    "tenant_id, power_kind, target_ref, action_commitment, "
                    "action_payload, state, first_actor_ref, first_operator_id, "
                    "reason, created_at, ttl_seconds, expires_at"
                    ") VALUES (%s, 'structural_graph_edit', 'swapped-op-pair', %s, '{}'::jsonb, "
                    "'pending', 'dean-rivera', %s, 'mismatched pair', %s, 60, %s)",
                    (T1, HASH_A, ids["provost-chen"], BASE_NOW, BASE_NOW + timedelta(seconds=60)),
                )
            self.assertIn("first_operator_id does not match first_actor_ref", str(caught.exception))

    def test_pg_d4_proof_sealing_export_verify_and_live_dispatch_freeze_doors(self):
        def _restore_admin_tenant():
            with self.admin.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        self.addCleanup(_restore_admin_tenant)

        # Isolated synthetic campus T3 for full proof chain -> checkpoint_tenant -> export -> verify
        with self.admin.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, 'dc-proof-campus', 'Dual Control Proof Campus', true) "
                "ON CONFLICT (tenant_id) DO NOTHING",
                (T3,),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T3,))
            cur.execute("SELECT release_id FROM spine.ontology_types WHERE kind = 'edge' LIMIT 1")
            ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, ratified_at, note) "
                "VALUES (%s, 'graph', 'test (dc-d4)', '2026-12-07', 'dc proof campus') "
                "ON CONFLICT (release_id) DO NOTHING",
                (T3_RELEASE,),
            )
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, ontology_release, compiled_from) "
                "VALUES (%s, %s, %s, '{\"source\":\"synthetic\",\"ingestion_run\":\"dc-d4\"}') "
                "ON CONFLICT DO NOTHING",
                (T3, T3_RELEASE, ontology),
            )
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, ontology_release, "
                "node_id, node_type, label, epistemic_class, provenance) "
                "VALUES (%s, %s, %s, 'space-dc-big', 'space', 'Big Hall', 'asserted_fact', "
                "'{\"source_document\":\"plan.pdf\"}') ON CONFLICT DO NOTHING",
                (T3, T3_RELEASE, ontology),
            )
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash, active) VALUES "
                "(%s, 'dc-dean', 'DC Dean', crypt('meridian-sandbox', gen_salt('bf')), true), "
                "(%s, 'dc-provost', 'DC Provost', crypt('meridian-sandbox', gen_salt('bf')), true), "
                "(%s, 'dc-shield', 'DC Shield', crypt('meridian-sandbox', gen_salt('bf')), true) "
                "ON CONFLICT (tenant_id, handle) DO NOTHING",
                (T3, T3, T3),
            )
            cur.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) VALUES "
                "(%s, 'dc-dean', 'approver', NULL, 'test:dc-d4'), "
                "(%s, 'dc-provost', 'approver', NULL, 'test:dc-d4'), "
                "(%s, 'dc-shield', 'shield_officer', NULL, 'test:dc-d4') "
                "ON CONFLICT DO NOTHING",
                (T3, T3, T3),
            )
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'triaged') RETURNING card_id",
                (T3,),
            )
            card_id = str(cur.fetchone()[0])
            for i in range(155):
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, relation, "
                    "valid_from, source, as_of, mirrored_at) VALUES "
                    "(%s, %s, 'space-dc-big', 'residence', %s, "
                    "'sis.housing', now() - interval '1 hour', now() - interval '1 minute')",
                    (
                        T3,
                        f"dc-big-{card_id[:8]}-{i:03d}",
                        BASE_NOW - timedelta(days=30),
                    ),
                )

        # (1) Live Dispatch Over-Cap Door (>150 recipients)
        drafted = assess_and_draft(
            self.admin,
            tenant_id=T3,
            card_id=card_id,
            entities=["space-dc-big"],
            owner_ref="dc-dean",
            now=BASE_NOW,
        )
        record_approval(
            self.admin,
            tenant_id=T3,
            notice_id=drafted["notice_id"],
            approver_ref="dc-dean",
            reason="Over-cap campus heat advisory for Big Hall",
        )
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T3,))
            cur.execute(
                "SELECT a.rendering_hash FROM spine.notices n "
                "JOIN spine.approvals a ON a.tenant_id = n.tenant_id AND a.approval_id = n.approval_id "
                "WHERE n.tenant_id = %s AND n.notice_id = %s",
                (T3, drafted["notice_id"]),
            )
            rendering_hash = bytes(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, payload_ref) "
                "VALUES (%s, 'notice.dispatch', %s) RETURNING outbox_id",
                (T3, json.dumps({"notice_id": drafted["notice_id"]})),
            )
            outbox_id = str(cur.fetchone()[0])

        # Without dual control, dispatch refuses over-cap (>150)
        with self.assertRaises(EpochStale):
            claim_for_send(
                self.admin,
                tenant_id=T3,
                outbox_id=outbox_id,
                claimant="w-dc-overcap",
                lease_seconds=60,
            )

        # With countersigned over_cap_send dual control, dispatch claims AND wires AND consumes
        app_t3 = self._app_conn(T3)
        dc_overcap = dc.initiate_over_cap_send(
            app_t3,
            tenant_id=T3,
            notice_id=drafted["notice_id"],
            recipient_count=155,
            artifact_hash=rendering_hash,
            first_actor_ref="dc-dean",
            reason="Over-cap dispatch dual-control initiation",
            ttl_seconds=600,
            now=BASE_NOW,
            zone=None,
        )
        dc.countersign_dual_control(
            app_t3,
            tenant_id=T3,
            request_id=dc_overcap.request_id,
            expected_commitment=dc_overcap.action_commitment,
            second_actor_ref="dc-provost",
            reason="Confirmed 155 recipients and rendering hash",
            now=BASE_NOW + timedelta(seconds=10),
        )
        claim_for_send(
            self.admin,
            tenant_id=T3,
            outbox_id=outbox_id,
            claimant="w-dc-overcap",
            lease_seconds=60,
            dual_control_request_id=dc_overcap.request_id,
            dual_control_now=BASE_NOW + timedelta(seconds=15),
        )
        proceed_to_wire(
            self.admin,
            tenant_id=T3,
            outbox_id=outbox_id,
            claimant="w-dc-overcap",
            dual_control_request_id=dc_overcap.request_id,
            dual_control_now=BASE_NOW + timedelta(seconds=20),
        )
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T3,))
            cur.execute("SELECT state FROM spine.outbox WHERE outbox_id = %s", (outbox_id,))
            self.assertEqual(cur.fetchone()[0], "executed")
            cur.execute(
                "SELECT state, consumed_by_ref FROM spine.dual_control_requests WHERE request_id = %s",
                (dc_overcap.request_id,),
            )
            self.assertEqual(cur.fetchone(), ("consumed", "w-dc-overcap"))

        # Also exercise verify_hold_epoch for an over-cap notice in dispatching state
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T3,))
            cur.execute(
                "UPDATE spine.notices SET state = 'dispatching' "
                "WHERE tenant_id = %s AND notice_id = %s",
                (T3, drafted["notice_id"]),
            )
        # Same-notice already-consumed grant pinned on the executed outbox row
        # succeeds while signers are active and TTL is live!
        verify_hold_epoch(
            self.admin,
            tenant_id=T3,
            notice_id=drafted["notice_id"],
            dual_control_now=BASE_NOW + timedelta(seconds=25),
        )
        # Fresh countersigned grant for hold release is CONSUMED on first release
        # (R2-P1-7: no infinite unconsumed replay!)
        dc_hold = dc.initiate_over_cap_send(
            app_t3,
            tenant_id=T3,
            notice_id=drafted["notice_id"],
            recipient_count=155,
            artifact_hash=rendering_hash,
            first_actor_ref="dc-dean",
            reason="Over-cap hold release dual-control initiation",
            ttl_seconds=600,
            now=BASE_NOW,
            zone=None,
        )
        dc.countersign_dual_control(
            app_t3,
            tenant_id=T3,
            request_id=dc_hold.request_id,
            expected_commitment=dc_hold.action_commitment,
            second_actor_ref="dc-provost",
            reason="Confirmed hold release for 155 recipients",
            now=BASE_NOW + timedelta(seconds=10),
        )
        verify_hold_epoch(
            self.admin,
            tenant_id=T3,
            notice_id=drafted["notice_id"],
            dual_control_request_id=dc_hold.request_id,
            dual_control_now=BASE_NOW + timedelta(seconds=25),
        )
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T3,))
            cur.execute(
                "SELECT state FROM spine.dual_control_requests WHERE request_id = %s",
                (dc_hold.request_id,),
            )
            self.assertEqual(cur.fetchone()[0], "consumed")
            # R2-P1-7: Deactivating a signer causes even same-notice consumed
            # hold verification to fail closed with EpochStale!
            cur.execute(
                "UPDATE spine.operators SET active = false "
                "WHERE tenant_id = %s AND handle = 'dc-provost'",
                (T3,),
            )
        try:
            with self.assertRaises(EpochStale):
                verify_hold_epoch(
                    self.admin,
                    tenant_id=T3,
                    notice_id=drafted["notice_id"],
                    dual_control_request_id=dc_hold.request_id,
                    dual_control_now=BASE_NOW + timedelta(seconds=26),
                )
        finally:
            with self.admin.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T3,))
                cur.execute(
                    "UPDATE spine.operators SET active = true "
                    "WHERE tenant_id = %s AND handle = 'dc-provost'",
                    (T3,),
                )

        # (2) Live Freeze Door: throw global freeze, lift via platform-role dual-control `lift_global_freeze`
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T3,))
            cur.execute(
                "SELECT COALESCE((SELECT (value->>'frozen')::boolean "
                "FROM spine.send_policy WHERE policy_key = 'global_send_freeze'), false)"
            )
            was_frozen = cur.fetchone()[0]
        if not was_frozen:
            freeze_mod.set_freeze(
                self.admin,
                actor_ref="dc-dean",
                reason="Test throw before dual-control lift",
                frozen=True,
                tenant_id=None,
            )
        try:
            frz_req = freeze_mod.initiate_global_freeze_change(
                self.admin,
                tenant_id=T3,
                frozen=False,
                first_actor_ref="dc-dean",
                reason="Verified platform clear; request global freeze lift",
                ttl_seconds=600,
                now=BASE_NOW,
            )
            with self.assertRaises(PermissionError):
                freeze_mod.lift_global_freeze(
                    self.admin,
                    tenant_id=T3,
                    request_id=frz_req.request_id,
                    actor_ref="dc-dean",
                    reason="Premature un-countersigned lift",
                    now=BASE_NOW + timedelta(seconds=5),
                )
            with self.assertRaises(PermissionError):
                dc.countersign_dual_control(
                    app_t3,
                    tenant_id=T3,
                    request_id=frz_req.request_id,
                    expected_commitment=frz_req.action_commitment,
                    second_actor_ref="dc-provost",
                    reason="Tenant spine_app cannot countersign global freeze",
                    now=BASE_NOW + timedelta(seconds=10),
                )
            dc.countersign_dual_control(
                self.admin,
                tenant_id=T3,
                request_id=frz_req.request_id,
                expected_commitment=frz_req.action_commitment,
                second_actor_ref="dc-provost",
                reason="Confirmed safe to lift global freeze",
                now=BASE_NOW + timedelta(seconds=10),
            )
            lifted = freeze_mod.lift_global_freeze(
                self.admin,
                tenant_id=T3,
                request_id=frz_req.request_id,
                actor_ref="dc-dean",
                reason="Lifting global freeze under two-human dual control",
                now=BASE_NOW + timedelta(seconds=15),
            )
            self.assertEqual(lifted.state, "consumed")
            with self.admin.cursor() as cur:
                cur.execute(
                    "SELECT (value->>'frozen')::boolean FROM spine.send_policy "
                    "WHERE policy_key = 'global_send_freeze'"
                )
                self.assertFalse(cur.fetchone()[0])
        finally:
            with self.admin.cursor() as cur:
                cur.execute(
                    "SELECT (value->>'frozen')::boolean FROM spine.send_policy "
                    "WHERE policy_key = 'global_send_freeze'"
                )
                if cur.fetchone()[0]:
                    freeze_mod.set_freeze(
                        self.admin,
                        actor_ref="dc-dean",
                        reason="Test cleanup lift",
                        frozen=False,
                        tenant_id=None,
                    )

        # Also stage a `refused` and a `revoked` lifecycle act on T3 so ALL FIVE
        # acts (`initiated`, `countersigned`, `refused`, `revoked`, `consumed`)
        # are folded, checkpointed, exported, and verified!
        ref_req = dc.initiate_structural_graph_edit(
            app_t3,
            tenant_id=T3,
            graph_id="dc-d4-refused-graph",
            release_hash=HASH_B,
            first_actor_ref="dc-dean",
            reason="Refusal proof seal witness",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        dc.refuse_dual_control(
            app_t3,
            tenant_id=T3,
            request_id=ref_req.request_id,
            refused_by_ref="dc-provost",
            reason="Refused for proof seal witness",
            now=BASE_NOW + timedelta(seconds=5),
        )
        rev_req = dc.initiate_structural_graph_edit(
            app_t3,
            tenant_id=T3,
            graph_id="dc-d4-revoked-graph",
            release_hash=HASH_B,
            first_actor_ref="dc-dean",
            reason="Revocation proof seal witness",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        dc.revoke_dual_control(
            app_t3,
            tenant_id=T3,
            request_id=rev_req.request_id,
            revoked_by_ref="dc-dean",
            reason="Revoked request for proof seal witness",
            now=BASE_NOW + timedelta(seconds=30),
        )

        # (3) Atomic Proof Sealing -> Consume -> Fold -> Checkpoint -> Export -> Verify
        bulk_req = dc.initiate_bulk_person_export(
            app_t3,
            tenant_id=T3,
            export_scope=f"card:{card_id}",
            subject_count=155,
            query_hash=HASH_A,
            first_actor_ref="dc-dean",
            reason="Dual-control bulk proof export witness",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        dc.countersign_dual_control(
            app_t3,
            tenant_id=T3,
            request_id=bulk_req.request_id,
            expected_commitment=bulk_req.action_commitment,
            second_actor_ref="dc-shield",
            reason="Shield officer verified proof export scope",
            now=BASE_NOW + timedelta(seconds=10),
        )
        dc.authorize_bulk_person_export(
            app_t3,
            tenant_id=T3,
            request_id=bulk_req.request_id,
            export_scope=f"card:{card_id}",
            subject_count=155,
            query_hash=HASH_A,
            executed_by_ref="dc-export-worker",
            now=BASE_NOW + timedelta(seconds=25),
            consume=True,
        )
        # Fold all staged events (card + dual-control lifecycle events) into spine.events
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T3,))
        fold_res = fold_staging(self.admin, tenant_id=T3)
        self.assertEqual(fold_res["quarantined"], 0, f"Dual-control events quarantined: {fold_res}")
        self.assertGreaterEqual(fold_res["sealed"], 8)

        tsa_dir = tempfile.mkdtemp(prefix="libration-dc-tsa-")
        self.addCleanup(shutil.rmtree, tsa_dir, True)
        _generate_local_tsa(tsa_dir)
        with open(os.path.join(tsa_dir, "ca.crt"), "rb") as f:
            trusted_ca = f.read()
        signer = local_tsa_signer(tsa_dir)
        checkpoint_card(self.admin, tenant_id=T3, card_id=card_id, sign=signer)
        checkpoint_tenant(self.admin, tenant_id=T3, sign=signer)

        # T3 carries 155 recipients (> blast_radius_cap=150): ungranted export_card
        # must fail closed, then a valid two-human bulk_person_export grant unlocks it.
        with self.assertRaises(PermissionError):
            export_card(self.admin, tenant_id=T3, card_id=card_id)
        export_plan = plan_bulk_export(self.admin, tenant_id=T3, card_id=card_id)
        self.assertTrue(export_plan["requires_dual_control"])
        export_grant = dc.initiate_bulk_person_export(
            app_t3,
            tenant_id=T3,
            export_scope=export_plan["export_scope"],
            subject_count=export_plan["subject_count"],
            query_hash=export_plan["query_hash"],
            first_actor_ref="dc-dean",
            reason="Dual-control bulk proof export witness for T3",
            ttl_seconds=600,
            now=BASE_NOW + timedelta(seconds=26),
        )
        dc.countersign_dual_control(
            app_t3,
            tenant_id=T3,
            request_id=export_grant.request_id,
            expected_commitment=export_grant.action_commitment,
            second_actor_ref="dc-shield",
            reason="Shield officer verified T3 bulk proof export scope",
            now=BASE_NOW + timedelta(seconds=30),
        )
        full_export = export_card(
            self.admin,
            tenant_id=T3,
            card_id=card_id,
            dual_control_request_id=export_grant.request_id,
            dual_control_now=BASE_NOW + timedelta(seconds=35),
            executed_by_ref="dc-export-worker",
        )

        out_dir = tempfile.mkdtemp(prefix="libration-dc-export-")
        self.addCleanup(shutil.rmtree, out_dir, True)
        path = os.path.join(out_dir, "dc_proof.json")
        write_export(path, full_export)
        verdict = verify_export(read_export(path), trusted_ca_pem=trusted_ca)
        self.assertTrue(verdict.ok, f"Sealed dual-control proof export failed verify: {verdict.detail}")

        dc_events = [
            e for e in full_export["events"]
            if e["literal"] == dc.DUAL_CONTROL_EVENT_LITERAL
            and isinstance(e["payload"], dict)
            and e["payload"].get("scope") == "dual_control"
        ]
        acts = {e["payload"]["act"] for e in dc_events}
        self.assertEqual(
            acts,
            {"initiated", "countersigned", "refused", "revoked", "consumed"},
        )
        self.assertIsNotNone(full_export["checkpoints"])

    def test_pg_d5_d6_d7_d8_hardening_witnesses(self):
        conn = self._app_conn(T1)

        # D5: self-grant, ghost/inactive grantee, zoned shield_officer, target_ref collision
        with self.assertRaises(PermissionError):
            dc.initiate_privileged_capability_grant(
                conn,
                tenant_id=T1,
                grantee_ref="dean-rivera",
                capability_name="approver",
                zone=None,
                first_actor_ref="dean-rivera",
                reason="PG self-grant attempt",
                ttl_seconds=600,
                now=BASE_NOW,
            )
        for bad_grantee in ("ghost-seat-pg", "former-dean"):
            with self.assertRaises(PermissionError):
                dc.initiate_privileged_capability_grant(
                    conn,
                    tenant_id=T1,
                    grantee_ref=bad_grantee,
                    capability_name="approver",
                    zone="zone-north",
                    first_actor_ref="ops-lead",
                    reason="PG ghost/inactive grantee",
                    ttl_seconds=600,
                    now=BASE_NOW,
                )
        with self.assertRaises(ValueError):
            dc.initiate_privileged_capability_grant(
                conn,
                tenant_id=T1,
                grantee_ref="r-okafor",
                capability_name="shield_officer",
                zone="zone-north",
                first_actor_ref="ops-lead",
                reason="PG zoned shield_officer breach",
                ttl_seconds=600,
                now=BASE_NOW,
            )

        # D6: float rejected; exact nested JSONB round-trip preserves commitment on PG18
        with self.assertRaises(ValueError):
            dc.initiate_dual_control(
                conn,
                tenant_id=T1,
                power_kind=dc.POWER_STRUCTURAL_GRAPH_EDIT,
                target_ref="pg-float-reject",
                action_payload={"threshold": 1.0},
                first_actor_ref="dean-rivera",
                reason="PG float rejection",
                ttl_seconds=600,
                now=BASE_NOW,
            )
        exact_payload = {
            "graph_id": "pg-jsonb-exact",
            "counts": [0, 1, -42, 1000000],
            "flags": {"a": True, "b": False, "c": None},
            "decimal_str": "1.50",
        }
        req_json = dc.initiate_dual_control(
            conn,
            tenant_id=T1,
            power_kind=dc.POWER_STRUCTURAL_GRAPH_EDIT,
            target_ref="pg-jsonb-exact",
            action_payload=exact_payload,
            first_actor_ref="dean-rivera",
            reason="PG JSONB exact round-trip",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        recomputed = dc.compute_action_commitment(
            tenant_id=T1,
            power_kind=dc.POWER_STRUCTURAL_GRAPH_EDIT,
            target_ref="pg-jsonb-exact",
            action_payload=dict(req_json.action_payload),
        )
        self.assertEqual(req_json.action_commitment, recomputed)

        # D7: revoke live countersigned grant + DB trigger freezes terminal 'revoked'
        req_rev = dc.initiate_structural_graph_edit(
            conn,
            tenant_id=T1,
            graph_id="pg-d7-revoke",
            release_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="PG live revocation witness",
            ttl_seconds=3600,
            now=BASE_NOW,
        )
        dc.countersign_dual_control(
            conn,
            tenant_id=T1,
            request_id=req_rev.request_id,
            expected_commitment=req_rev.action_commitment,
            second_actor_ref="provost-chen",
            reason="Co-signed before revocation",
            now=BASE_NOW + timedelta(seconds=10),
        )
        revoked = dc.revoke_dual_control(
            conn,
            tenant_id=T1,
            request_id=req_rev.request_id,
            revoked_by_ref="provost-chen",
            reason="Revoking live grant before execution",
            now=BASE_NOW + timedelta(seconds=20),
        )
        self.assertEqual(revoked.state, "revoked")
        with self.assertRaises(PermissionError):
            dc.authorize_structural_graph_edit(
                conn,
                tenant_id=T1,
                request_id=req_rev.request_id,
                graph_id="pg-d7-revoke",
                release_hash=HASH_A,
                executed_by_ref="dean-rivera",
                now=BASE_NOW + timedelta(seconds=25),
            )
        # DB trigger directly refuses leaving terminal 'revoked' state
        with psycopg.connect(db_util.DSN) as c:
            with c.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                with self.assertRaises(psycopg.errors.CheckViolation) as caught:
                    cur.execute(
                        "UPDATE spine.dual_control_requests "
                        "SET state = 'consumed', consumed_at = %s, consumed_by_ref = 'dean-rivera' "
                        "WHERE tenant_id = %s AND request_id = %s",
                        (BASE_NOW + timedelta(seconds=30), T1, req_rev.request_id),
                    )
                self.assertIn("a_dual_control_request_is_kept", str(caught.exception))
            c.rollback()

        # D8: unauthorized actor gets PermissionError before commitment check + backdated retry refused
        req_d8 = dc.initiate_structural_graph_edit(
            conn,
            tenant_id=T1,
            graph_id="pg-d8-oracle",
            release_hash=HASH_B,
            first_actor_ref="dean-rivera",
            reason="PG D8 oracle & monotonic retry",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        with self.assertRaises(PermissionError):
            dc.countersign_dual_control(
                conn,
                tenant_id=T1,
                request_id=req_d8.request_id,
                expected_commitment=b"\x00" * 32,
                second_actor_ref="r-okafor",
                reason="Unauthorized commitment oracle probe",
                now=BASE_NOW + timedelta(seconds=5),
            )
        dc.countersign_dual_control(
            conn,
            tenant_id=T1,
            request_id=req_d8.request_id,
            expected_commitment=req_d8.action_commitment,
            second_actor_ref="provost-chen",
            reason="Countersigned at +30s",
            now=BASE_NOW + timedelta(seconds=30),
        )
        with self.assertRaises(ValueError):
            dc.countersign_dual_control(
                conn,
                tenant_id=T1,
                request_id=req_d8.request_id,
                expected_commitment=req_d8.action_commitment,
                second_actor_ref="provost-chen",
                reason="Backdated retry at +20s",
                now=BASE_NOW + timedelta(seconds=20),
            )
        with self.assertRaises(ValueError):
            dc.initiate_structural_graph_edit(
                conn,
                tenant_id=T1,
                graph_id="pg-d8-overflow",
                release_hash=HASH_B,
                first_actor_ref="dean-rivera",
                reason="Overflow probe",
                ttl_seconds=60,
                now=datetime.max.replace(tzinfo=timezone.utc),
            )
        with self.assertRaises(ValueError):
            dc.authorize_structural_graph_edit(
                conn,
                tenant_id=T1,
                request_id=req_d8.request_id,
                graph_id="pg-d8-oracle",
                release_hash=HASH_B,
                executed_by_ref="   ",
                now=BASE_NOW + timedelta(seconds=35),
                consume=False,
            )

    # ── 9. Round 2 Attacker Cures PG18 Witnesses (R2-F1, R2-F2, R2-F3) ──

    def test_pg_r2_f1_atomic_rollback_and_under_cap_non_burn(self):
        def _restore_admin_tenant():
            with self.admin.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        self.addCleanup(_restore_admin_tenant)

        # Ensure T3 campus, operators, graph, and spaces exist (self-contained)
        with self.admin.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, 'dc-proof-campus', 'Dual Control Proof Campus', true) "
                "ON CONFLICT (tenant_id) DO NOTHING",
                (T3,),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T3,))
            cur.execute("SELECT release_id FROM spine.ontology_types WHERE kind = 'edge' LIMIT 1")
            ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, ratified_at, note) "
                "VALUES (%s, 'graph', 'test (dc-r2f1)', '2026-12-07', 'dc r2-f1 campus') "
                "ON CONFLICT (release_id) DO NOTHING",
                (T3_RELEASE,),
            )
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, ontology_release, compiled_from) "
                "VALUES (%s, %s, %s, '{\"source\":\"synthetic\",\"ingestion_run\":\"dc-r2f1\"}') "
                "ON CONFLICT DO NOTHING",
                (T3, T3_RELEASE, ontology),
            )
            for node_id, label in (
                ("space-dc-r2f1-big", "R2F1 Big Hall"),
                ("space-dc-r2f1-small", "R2F1 Small Hall"),
            ):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, ontology_release, "
                    "node_id, node_type, label, epistemic_class, provenance) "
                    "VALUES (%s, %s, %s, %s, 'space', %s, 'asserted_fact', "
                    "'{\"source_document\":\"plan.pdf\"}') ON CONFLICT DO NOTHING",
                    (T3, T3_RELEASE, ontology, node_id, label),
                )
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash, active) VALUES "
                "(%s, 'dc-dean', 'DC Dean', crypt('meridian-sandbox', gen_salt('bf')), true), "
                "(%s, 'dc-provost', 'DC Provost', crypt('meridian-sandbox', gen_salt('bf')), true), "
                "(%s, 'dc-shield', 'DC Shield', crypt('meridian-sandbox', gen_salt('bf')), true) "
                "ON CONFLICT (tenant_id, handle) DO NOTHING",
                (T3, T3, T3),
            )
            cur.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) VALUES "
                "(%s, 'dc-dean', 'approver', NULL, 'test:dc-r2f1'), "
                "(%s, 'dc-provost', 'approver', NULL, 'test:dc-r2f1'), "
                "(%s, 'dc-shield', 'shield_officer', NULL, 'test:dc-r2f1') "
                "ON CONFLICT DO NOTHING",
                (T3, T3, T3),
            )
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'triaged') RETURNING card_id",
                (T3,),
            )
            big_card = str(cur.fetchone()[0])
            for i in range(155):
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, relation, "
                    "valid_from, source, as_of, mirrored_at) VALUES "
                    "(%s, %s, 'space-dc-r2f1-big', 'residence', %s, "
                    "'sis.housing', now() - interval '1 hour', now() - interval '1 minute')",
                    (
                        T3,
                        f"dc-r2f1-big-{big_card[:8]}-{i:03d}",
                        BASE_NOW - timedelta(days=30),
                    ),
                )
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'triaged') RETURNING card_id",
                (T3,),
            )
            small_card = str(cur.fetchone()[0])
            for i in range(3):
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, relation, "
                    "valid_from, source, as_of, mirrored_at) VALUES "
                    "(%s, %s, 'space-dc-r2f1-small', 'residence', %s, "
                    "'sis.housing', now() - interval '1 hour', now() - interval '1 minute')",
                    (
                        T3,
                        f"dc-r2f1-sm-{small_card[:8]}-{i:03d}",
                        BASE_NOW - timedelta(days=30),
                    ),
                )

        def _consumed_staged_count(request_id: str) -> int:
            with self.admin.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T3,))
                cur.execute(
                    "SELECT count(*) FROM spine.event_staging "
                    "WHERE tenant_id = %s AND literal = %s "
                    "  AND payload->>'request_id' = %s AND payload->>'act' = 'consumed'",
                    (T3, dc.DUAL_CONTROL_EVENT_LITERAL, request_id),
                )
                return cur.fetchone()[0]

        def _req_state(request_id: str) -> str:
            with self.admin.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T3,))
                cur.execute(
                    "SELECT state FROM spine.dual_control_requests "
                    "WHERE tenant_id = %s AND request_id = %s",
                    (T3, request_id),
                )
                return cur.fetchone()[0]

        # (1) dispatch.py: expired lease in proceed_to_wire rolls back consumption + event_staging, and retry succeeds
        big_draft = assess_and_draft(
            self.admin,
            tenant_id=T3,
            card_id=big_card,
            entities=["space-dc-r2f1-big"],
            owner_ref="dc-dean",
            now=BASE_NOW,
        )
        record_approval(
            self.admin,
            tenant_id=T3,
            notice_id=big_draft["notice_id"],
            approver_ref="dc-dean",
            reason="R2-F1 over-cap rollback test",
        )
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T3,))
            cur.execute(
                "SELECT a.rendering_hash FROM spine.notices n "
                "JOIN spine.approvals a ON a.tenant_id = n.tenant_id AND a.approval_id = n.approval_id "
                "WHERE n.tenant_id = %s AND n.notice_id = %s",
                (T3, big_draft["notice_id"]),
            )
            big_hash = bytes(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, payload_ref) "
                "VALUES (%s, 'notice.dispatch', %s) RETURNING outbox_id",
                (T3, json.dumps({"notice_id": big_draft["notice_id"]})),
            )
            big_outbox = str(cur.fetchone()[0])

        app_t3 = self._app_conn(T3)
        dc_big = dc.initiate_over_cap_send(
            app_t3,
            tenant_id=T3,
            notice_id=big_draft["notice_id"],
            recipient_count=155,
            artifact_hash=big_hash,
            first_actor_ref="dc-dean",
            reason="Over-cap grant for expired-lease rollback witness",
            ttl_seconds=600,
            now=BASE_NOW,
            zone=None,
        )
        dc.countersign_dual_control(
            app_t3,
            tenant_id=T3,
            request_id=dc_big.request_id,
            expected_commitment=dc_big.action_commitment,
            second_actor_ref="dc-provost",
            reason="Co-signed over-cap grant",
            now=BASE_NOW + timedelta(seconds=10),
        )
        # Claim with an already-expired lease (-10s)
        claim_for_send(
            self.admin,
            tenant_id=T3,
            outbox_id=big_outbox,
            claimant="w-r2f1-exp",
            lease_seconds=-10,
            dual_control_request_id=dc_big.request_id,
            dual_control_now=BASE_NOW + timedelta(seconds=15),
        )
        with self.assertRaises(EpochStale):
            proceed_to_wire(
                self.admin,
                tenant_id=T3,
                outbox_id=big_outbox,
                claimant="w-r2f1-exp",
                dual_control_request_id=dc_big.request_id,
                dual_control_now=BASE_NOW + timedelta(seconds=20),
            )
        self.assertEqual(_req_state(dc_big.request_id), "countersigned")
        self.assertEqual(_consumed_staged_count(dc_big.request_id), 0)
        # Re-claim with valid lease and retry -> succeeds!
        claim_for_send(
            self.admin,
            tenant_id=T3,
            outbox_id=big_outbox,
            claimant="w-r2f1-ok",
            lease_seconds=60,
            dual_control_request_id=dc_big.request_id,
            dual_control_now=BASE_NOW + timedelta(seconds=25),
        )
        proceed_to_wire(
            self.admin,
            tenant_id=T3,
            outbox_id=big_outbox,
            claimant="w-r2f1-ok",
            dual_control_request_id=dc_big.request_id,
            dual_control_now=BASE_NOW + timedelta(seconds=30),
        )
        self.assertEqual(_req_state(dc_big.request_id), "consumed")
        self.assertEqual(_consumed_staged_count(dc_big.request_id), 1)

        # (2) dispatch.py: under-cap send MUST NOT burn a caller-supplied dual_control_request_id.
        # Isolate onto fresh synthetic tenant T4 so prior over-cap sends on T3
        # do not enter #655's 86400s rolling-window denominator for T4.
        with self.admin.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, 'dc-undercap-campus', 'Dual Control Under-Cap Campus', true) "
                "ON CONFLICT (tenant_id) DO NOTHING",
                (T4,),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T4,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, ontology_release, compiled_from) "
                "VALUES (%s, %s, %s, '{\"source\":\"synthetic\",\"ingestion_run\":\"dc-r2f1-t4\"}') "
                "ON CONFLICT DO NOTHING",
                (T4, T3_RELEASE, ontology),
            )
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, ontology_release, "
                "node_id, node_type, label, epistemic_class, provenance) "
                "VALUES (%s, %s, %s, 'space-dc-r2f1-small', 'space', 'R2F1 Small Hall', "
                "'asserted_fact', '{\"source_document\":\"plan.pdf\"}') ON CONFLICT DO NOTHING",
                (T4, T3_RELEASE, ontology),
            )
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash, active) VALUES "
                "(%s, 'dc-dean', 'DC Dean', crypt('meridian-sandbox', gen_salt('bf')), true), "
                "(%s, 'dc-provost', 'DC Provost', crypt('meridian-sandbox', gen_salt('bf')), true) "
                "ON CONFLICT (tenant_id, handle) DO NOTHING",
                (T4, T4),
            )
            cur.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) VALUES "
                "(%s, 'dc-dean', 'approver', NULL, 'test:dc-r2f1-t4'), "
                "(%s, 'dc-provost', 'approver', NULL, 'test:dc-r2f1-t4') "
                "ON CONFLICT DO NOTHING",
                (T4, T4),
            )
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'triaged') RETURNING card_id",
                (T4,),
            )
            t4_small_card = str(cur.fetchone()[0])
            for i in range(3):
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, relation, "
                    "valid_from, source, as_of, mirrored_at) VALUES "
                    "(%s, %s, 'space-dc-r2f1-small', 'residence', %s, "
                    "'sis.housing', now() - interval '1 hour', now() - interval '1 minute')",
                    (
                        T4,
                        f"dc-r2f1-sm-{t4_small_card[:8]}-{i:03d}",
                        BASE_NOW - timedelta(days=30),
                    ),
                )
        sm_draft = assess_and_draft(
            self.admin,
            tenant_id=T4,
            card_id=t4_small_card,
            entities=["space-dc-r2f1-small"],
            owner_ref="dc-dean",
            now=BASE_NOW,
        )
        record_approval(
            self.admin,
            tenant_id=T4,
            notice_id=sm_draft["notice_id"],
            approver_ref="dc-dean",
            reason="Under-cap non-burn witness",
        )
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T4,))
            cur.execute(
                "SELECT a.rendering_hash FROM spine.notices n "
                "JOIN spine.approvals a ON a.tenant_id = n.tenant_id AND a.approval_id = n.approval_id "
                "WHERE n.tenant_id = %s AND n.notice_id = %s",
                (T4, sm_draft["notice_id"]),
            )
            sm_hash = bytes(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, payload_ref) "
                "VALUES (%s, 'notice.dispatch', %s) RETURNING outbox_id",
                (T4, json.dumps({"notice_id": sm_draft["notice_id"]})),
            )
            sm_outbox = str(cur.fetchone()[0])
        app_t4 = self._app_conn(T4)
        dc_unused = dc.initiate_over_cap_send(
            app_t4,
            tenant_id=T4,
            notice_id=sm_draft["notice_id"],
            recipient_count=3,
            artifact_hash=sm_hash,
            first_actor_ref="dc-dean",
            reason="Unused grant for under-cap send",
            ttl_seconds=600,
            now=BASE_NOW,
            zone=None,
        )
        dc.countersign_dual_control(
            app_t4,
            tenant_id=T4,
            request_id=dc_unused.request_id,
            expected_commitment=dc_unused.action_commitment,
            second_actor_ref="dc-provost",
            reason="Co-signed unused grant",
            now=BASE_NOW + timedelta(seconds=10),
        )
        claim_for_send(
            self.admin,
            tenant_id=T4,
            outbox_id=sm_outbox,
            claimant="w-r2f1-sm",
            lease_seconds=60,
        )
        proceed_to_wire(
            self.admin,
            tenant_id=T4,
            outbox_id=sm_outbox,
            claimant="w-r2f1-sm",
            dual_control_request_id=dc_unused.request_id,
            dual_control_now=BASE_NOW + timedelta(seconds=20),
        )
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T4,))
            cur.execute(
                "SELECT state FROM spine.dual_control_requests "
                "WHERE tenant_id = %s AND request_id = %s",
                (T4, dc_unused.request_id),
            )
            self.assertEqual(cur.fetchone()[0], "countersigned")
            cur.execute(
                "SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal = %s "
                "  AND payload->>'request_id' = %s AND payload->>'act' = 'consumed'",
                (T4, dc.DUAL_CONTROL_EVENT_LITERAL, dc_unused.request_id),
            )
            self.assertEqual(cur.fetchone()[0], 0)
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T3,))

        # (3) freeze.py: non-autocommit refused while IDLE + bidi reason CheckViolation rolls back consumption
        with self.admin.cursor() as cur:
            cur.execute(
                "SELECT COALESCE((SELECT (value->>'frozen')::boolean "
                "FROM spine.send_policy WHERE policy_key = 'global_send_freeze'), false)"
            )
            was_frozen = cur.fetchone()[0]
        if not was_frozen:
            freeze_mod.set_freeze(
                self.admin,
                actor_ref="dc-dean",
                reason="Throw freeze for R2-F1 rollback witness",
                frozen=True,
                tenant_id=None,
            )
        try:
            with self.admin.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T3,))
            frz_req = freeze_mod.initiate_global_freeze_change(
                self.admin,
                tenant_id=T3,
                frozen=False,
                first_actor_ref="dc-dean",
                reason="R2-F1 global freeze lift request",
                ttl_seconds=600,
                now=BASE_NOW,
            )
            dc.countersign_dual_control(
                self.admin,
                tenant_id=T3,
                request_id=frz_req.request_id,
                expected_commitment=frz_req.action_commitment,
                second_actor_ref="dc-provost",
                reason="Co-signed R2-F1 lift",
                now=BASE_NOW + timedelta(seconds=10),
            )
            non_ac = psycopg.connect(db_util.DSN, autocommit=False)
            self.addCleanup(non_ac.close)
            with non_ac.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T3,))
            non_ac.commit()
            with self.assertRaises(ValueError):
                freeze_mod.lift_global_freeze(
                    non_ac,
                    tenant_id=T3,
                    request_id=frz_req.request_id,
                    actor_ref="dc-dean",
                    reason="Non-autocommit lift",
                    now=BASE_NOW + timedelta(seconds=15),
                )
            self.assertEqual(
                non_ac.info.transaction_status,
                psycopg.pq.TransactionStatus.IDLE,
            )
            # (a) Bidi-reversed reason is caught pre-DB by validate_visible_reason (ValueError)
            # without touching or consuming the grant.
            with self.assertRaises(ValueError):
                freeze_mod.lift_global_freeze(
                    self.admin,
                    tenant_id=T3,
                    request_id=frz_req.request_id,
                    actor_ref="dc-dean",
                    reason="lifting \u202e reversed",
                    now=BASE_NOW + timedelta(seconds=16),
                )
            self.assertEqual(_req_state(frz_req.request_id), "countersigned")
            self.assertEqual(_consumed_staged_count(frz_req.request_id), 0)
            # (b) Genuine DB-level failure inside the freeze UPDATE rolls back BOTH
            # dual_control_requests ('countersigned') and spine.event_staging (0 staged rows).
            with self.admin.cursor() as cur:
                cur.execute(
                    "CREATE OR REPLACE FUNCTION spine._tmp_dc_r2f1_abort() "
                    "RETURNS trigger LANGUAGE plpgsql AS $$ "
                    "BEGIN "
                    "  IF NEW.policy_key = 'global_send_freeze' THEN "
                    "    RAISE EXCEPTION 'simulated freeze write failure' "
                    "      USING ERRCODE = 'check_violation'; "
                    "  END IF; "
                    "  RETURN NEW; "
                    "END; $$"
                )
                cur.execute(
                    "DROP TRIGGER IF EXISTS tmp_dc_r2f1_abort ON spine.send_policy"
                )
                cur.execute(
                    "CREATE TRIGGER tmp_dc_r2f1_abort "
                    "BEFORE UPDATE ON spine.send_policy "
                    "FOR EACH ROW EXECUTE FUNCTION spine._tmp_dc_r2f1_abort()"
                )
            try:
                with self.assertRaises(psycopg.errors.CheckViolation):
                    freeze_mod.lift_global_freeze(
                        self.admin,
                        tenant_id=T3,
                        request_id=frz_req.request_id,
                        actor_ref="dc-dean",
                        reason="Valid lift aborted by DB trigger for rollback witness",
                        now=BASE_NOW + timedelta(seconds=16),
                    )
            finally:
                with self.admin.cursor() as cur:
                    cur.execute(
                        "DROP TRIGGER IF EXISTS tmp_dc_r2f1_abort ON spine.send_policy"
                    )
                    cur.execute(
                        "DROP FUNCTION IF EXISTS spine._tmp_dc_r2f1_abort()"
                    )
            self.assertEqual(_req_state(frz_req.request_id), "countersigned")
            self.assertEqual(_consumed_staged_count(frz_req.request_id), 0)
            # Retry with valid reason succeeds
            lifted = freeze_mod.lift_global_freeze(
                self.admin,
                tenant_id=T3,
                request_id=frz_req.request_id,
                actor_ref="dc-dean",
                reason="Clean lift after rolled-back DB trigger attempt",
                now=BASE_NOW + timedelta(seconds=17),
            )
            self.assertEqual(lifted.state, "consumed")
            self.assertEqual(_consumed_staged_count(frz_req.request_id), 1)
        finally:
            with self.admin.cursor() as cur:
                cur.execute(
                    "SELECT (value->>'frozen')::boolean FROM spine.send_policy "
                    "WHERE policy_key = 'global_send_freeze'"
                )
                if cur.fetchone()[0]:
                    freeze_mod.set_freeze(
                        self.admin,
                        actor_ref="dc-dean",
                        reason="R2-F1 cleanup lift",
                        frozen=False,
                        tenant_id=None,
                    )

    def test_pg_r2_f2_and_r2_f3_split_brain_and_cross_zone_rejected_under_spine_app(self):
        conn = self._app_conn(T1)

        # R2-F2: direct spine_app INSERT with split-brain action_commitment (for self-grant)
        # and decoy action_payload (for r-okafor) MUST be rejected on countersign AND consume!
        target_self, payload_self = dc.build_privileged_capability_grant_payload(
            grantee_ref="provost-chen",
            capability_name="approver",
            zone=None,
        )
        self_comm = dc.compute_action_commitment(
            tenant_id=T1,
            power_kind=dc.POWER_PRIVILEGED_CAPABILITY_GRANT,
            target_ref=target_self,
            action_payload=payload_self,
            zone=None,
        )
        decoy_payload = json.dumps({
            "grantee_ref": "r-okafor",
            "capability_name": "approver",
            "zone": None,
        })
        with conn.cursor() as cur:
            cur.execute(
                "SELECT operator_id FROM spine.operators "
                "WHERE tenant_id = %s AND handle = 'dean-rivera'",
                (T1,),
            )
            dean_id = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.dual_control_requests ("
                "tenant_id, power_kind, target_ref, action_commitment, "
                "action_payload, zone, state, first_actor_ref, first_operator_id, "
                "reason, created_at, ttl_seconds, expires_at"
                ") VALUES (%s, 'privileged_capability_grant', %s, %s, %s::jsonb, NULL, "
                "'pending', 'dean-rivera', %s, 'Split-brain attack row', %s, 600, %s) "
                "RETURNING request_id",
                (T1, target_self, self_comm, decoy_payload, dean_id, BASE_NOW, BASE_NOW + timedelta(seconds=600)),
            )
            split_req_id = str(cur.fetchone()[0])

        with self.assertRaisesRegex(ValueError, "does not match action_commitment"):
            dc.countersign_dual_control(
                conn,
                tenant_id=T1,
                request_id=split_req_id,
                expected_commitment=self_comm,
                second_actor_ref="provost-chen",
                reason="Attempting to countersign split-brain self-grant",
                now=BASE_NOW + timedelta(seconds=10),
            )

        # Even if directly transitioned to countersigned via SQL, authorize MUST reject it!
        with conn.cursor() as cur:
            cur.execute(
                "SELECT operator_id FROM spine.operators "
                "WHERE tenant_id = %s AND handle = 'provost-chen'",
                (T1,),
            )
            provost_id = str(cur.fetchone()[0])
            cur.execute(
                "UPDATE spine.dual_control_requests "
                "SET state = 'countersigned', second_actor_ref = 'provost-chen', "
                "second_operator_id = %s, second_reason = 'Direct SQL countersign', "
                "countersigned_at = %s "
                "WHERE tenant_id = %s AND request_id = %s",
                (provost_id, BASE_NOW + timedelta(seconds=10), T1, split_req_id),
            )
        with self.assertRaisesRegex(ValueError, "does not match action_commitment"):
            dc.authorize_privileged_capability_grant(
                conn,
                tenant_id=T1,
                request_id=split_req_id,
                grantee_ref="provost-chen",
                capability_name="approver",
                zone=None,
                executed_by_ref="dean-rivera",
                now=BASE_NOW + timedelta(seconds=20),
                consume=True,
            )

        # R2-F3: two zone-north approvers CANNOT grant campus-wide (zone=None) or zone-south!
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash, active) "
                "VALUES (%s, 'north-lead-2', 'North Lead 2', crypt('meridian-sandbox', gen_salt('bf')), true) "
                "ON CONFLICT (tenant_id, handle) DO NOTHING",
                (T1,),
            )
            cur.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) "
                "VALUES (%s, 'north-lead-2', 'approver', 'zone-north', 'test:dc-r2f3') "
                "ON CONFLICT DO NOTHING",
                (T1,),
            )
        for bad_payload in (
            {"grantee_ref": "r-okafor", "capability_name": "approver", "zone": None},
            {"grantee_ref": "r-okafor", "capability_name": "approver", "zone": "zone-south"},
            {"grantee_ref": "r-okafor", "capability_name": "approver"},
        ):
            with self.subTest(bad_payload=bad_payload):
                with self.assertRaises(ValueError):
                    dc.initiate_dual_control(
                        conn,
                        tenant_id=T1,
                        power_kind=dc.POWER_PRIVILEGED_CAPABILITY_GRANT,
                        target_ref="capgrant|8:r-okafor|8:approver|zone:10:zone-north",
                        action_payload=bad_payload,
                        first_actor_ref="ops-lead",
                        reason="PG cross-zone escalation attempt",
                        ttl_seconds=600,
                        now=BASE_NOW,
                        zone="zone-north",
                    )

        # Even if inserted directly via SQL with matching commitment, countersign refuses zone mismatch
        esc_payload = {"grantee_ref": "r-okafor", "capability_name": "approver", "zone": None}
        esc_target = "capgrant|8:r-okafor|8:approver|campus"
        esc_comm = dc.compute_action_commitment(
            tenant_id=T1,
            power_kind=dc.POWER_PRIVILEGED_CAPABILITY_GRANT,
            target_ref=esc_target,
            action_payload=esc_payload,
            zone="zone-north",
        )
        with conn.cursor() as cur:
            cur.execute(
                "SELECT operator_id FROM spine.operators "
                "WHERE tenant_id = %s AND handle = 'ops-lead'",
                (T1,),
            )
            ops_id = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.dual_control_requests ("
                "tenant_id, power_kind, target_ref, action_commitment, "
                "action_payload, zone, state, first_actor_ref, first_operator_id, "
                "reason, created_at, ttl_seconds, expires_at"
                ") VALUES (%s, 'privileged_capability_grant', %s, %s, %s::jsonb, 'zone-north', "
                "'pending', 'ops-lead', %s, 'Forged cross-zone escalation', %s, 600, %s) "
                "RETURNING request_id",
                (T1, esc_target, esc_comm, json.dumps(esc_payload), ops_id, BASE_NOW, BASE_NOW + timedelta(seconds=600)),
            )
            esc_req_id = str(cur.fetchone()[0])

        with self.assertRaisesRegex(ValueError, "zone must match request zone"):
            dc.countersign_dual_control(
                conn,
                tenant_id=T1,
                request_id=esc_req_id,
                expected_commitment=esc_comm,
                second_actor_ref="north-lead-2",
                reason="Attempting cross-zone countersign",
                now=BASE_NOW + timedelta(seconds=10),
            )

    # ── 10. Round 3 Live PG18 Hardening Witnesses (R2-P0-1 .. R2-P2-8) ──

    def test_pg_r3_all_eight_hardening_witnesses(self):
        conn_t1 = self._app_conn(T1)
        conn_t2 = self._app_conn(T2)

        with self.admin.cursor() as cur:
            cur.execute("SELECT current_setting('app.tenant_id', true)")
            prev_admin_tenant = cur.fetchone()[0] or ""

        def _restore_admin_tenant() -> None:
            with self.admin.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (prev_admin_tenant,))

        self.addCleanup(_restore_admin_tenant)

        # ── R2-P0-1: fold_staging quarantines omitted/blank/ZWSP human `_actor`
        #    on `access.holder_registered` while sealing valid human + explicit system_job!
        T4 = "00000000-0000-4000-8000-00000000dc04"
        with self.admin.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, 'dc-r3-fold', 'Dual Control R3 Fold Campus', true) "
                "ON CONFLICT (tenant_id) DO NOTHING",
                (T4,),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T4,))
            cur.execute("DELETE FROM spine.staging_quarantine WHERE tenant_id = %s", (T4,))
            fold_staging(self.admin, tenant_id=T4)
            cur.execute("DELETE FROM spine.staging_quarantine WHERE tenant_id = %s", (T4,))
            bad_payloads = [
                {"scope": "dual_control", "act": "initiated"},
                {"scope": "dual_control", "act": "initiated", "_actor": {"type": "human", "ref": ""}},
                {"scope": "dual_control", "act": "initiated", "_actor": {"type": "human", "ref": "\u200b"}},
            ]
            for bp in bad_payloads:
                cur.execute(
                    "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
                    "VALUES (%s, NULL, 'access.holder_registered', %s::jsonb)",
                    (T4, json.dumps(bp)),
                )
        res_bad = fold_staging(self.admin, tenant_id=T4)
        self.assertEqual(res_bad, {"sealed": 0, "quarantined": 3})

        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T4,))
            for gp in (
                {"scope": "dual_control", "act": "initiated", "_actor": {"type": "human", "ref": "dean-rivera"}},
                {"scope": "dual_control", "act": "consumed", "_actor": {"type": "system_job", "ref": "dispatch-fence"}},
            ):
                cur.execute(
                    "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
                    "VALUES (%s, NULL, 'access.holder_registered', %s::jsonb)",
                    (T4, json.dumps(gp)),
                )
        res_good = fold_staging(self.admin, tenant_id=T4)
        self.assertEqual(res_good, {"sealed": 2, "quarantined": 0})

        # ── R2-P0-2: Two zone-north-only approvers CANNOT authorize over_cap_send
        #    (neither via Python, nor via dispatch, nor via direct SQL INSERT)!
        with self.assertRaises(ValueError):
            dc.initiate_over_cap_send(
                conn_t1,
                tenant_id=T1,
                notice_id=NOTICE_2,
                recipient_count=155,
                artifact_hash=HASH_A,
                first_actor_ref="ops-lead",
                reason="Zone-north over-cap escalation attempt",
                ttl_seconds=600,
                now=BASE_NOW,
                zone="zone-north",
            )
        with self.assertRaises(PermissionError):
            dc.initiate_over_cap_send(
                conn_t1,
                tenant_id=T1,
                notice_id=NOTICE_2,
                recipient_count=155,
                artifact_hash=HASH_A,
                first_actor_ref="ops-lead",
                reason="Zoned-only approver attempting campus-wide over-cap",
                ttl_seconds=600,
                now=BASE_NOW,
                zone=None,
            )
        with self.assertRaises(ValueError):
            current_epoch(
                self.admin,
                tenant_id=T1,
                notice_id=NOTICE_2,
                dual_control_request_id=NOTICE_1,
                dual_control_zone="zone-north",
            )
        with psycopg.connect(db_util.DSN) as c:
            with c.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                with self.assertRaises(psycopg.errors.CheckViolation) as caught:
                    cur.execute(
                        "INSERT INTO spine.dual_control_requests ("
                        "tenant_id, power_kind, target_ref, action_commitment, "
                        "action_payload, zone, state, first_actor_ref, first_operator_id, "
                        "reason, created_at, ttl_seconds, expires_at"
                        ") SELECT %s, 'over_cap_send', %s, %s, '{}'::jsonb, "
                        "'zone-north', 'pending', 'dean-rivera', o.operator_id, 'zoned over-cap', "
                        "%s, 60, %s FROM spine.operators o "
                        "WHERE o.tenant_id = %s AND o.handle = 'dean-rivera'",
                        (T1, NOTICE_2, HASH_A, BASE_NOW, BASE_NOW + timedelta(seconds=60), T1),
                    )
                self.assertIn("dual_control_campus_wide_has_no_zone", str(caught.exception))
            c.rollback()

        # ── R2-P0-3: Rival tenant T2 under spine_app CANNOT touch platform global_send_freeze;
        #    single-actor tenant lift refused under spine_app; dual-control tenant lift succeeds!
        with self.assertRaises(PermissionError):
            freeze_mod.initiate_global_freeze_change(
                conn_t2,
                tenant_id=T2,
                frozen=False,
                first_actor_ref="rival-dean",
                reason="Rival tenant hijack attempt",
                ttl_seconds=600,
                now=BASE_NOW,
            )
        with self.assertRaises(PermissionError):
            freeze_mod.set_freeze(
                conn_t2,
                actor_ref="rival-dean",
                reason="Rival tenant single-actor global bypass",
                frozen=False,
                tenant_id=None,
            )
        # Tenant-scoped freeze throw & lift under spine_app behave uniformly
        # per Founder Ruling R2 (0083 named human + typed reason), non-bool
        # `frozen` strings are still refused, and opt-in dual-control lift succeeds!
        with conn_t1.cursor() as cur:
            cur.execute("SELECT COALESCE((SELECT frozen FROM spine.tenant_send_freeze WHERE tenant_id = %s), false)", (T1,))
            t1_was_frozen = cur.fetchone()[0]
        if not t1_was_frozen:
            freeze_mod.set_freeze(
                conn_t1,
                actor_ref="dean-rivera",
                reason="Campus safety brake under spine_app",
                frozen=True,
                tenant_id=T1,
            )
        try:
            for bad_frozen in ("false", "0", "off", "no", "f", 0, 1):
                with self.subTest(bad_frozen=bad_frozen):
                    with self.assertRaises(ValueError):
                        freeze_mod.set_freeze(
                            conn_t1,
                            actor_ref="single-bypasser",
                            reason="Non-bool frozen string bypass under spine_app",
                            frozen=bad_frozen,  # type: ignore[arg-type]
                            tenant_id=T1,
                        )
            # Ruling R2 single-named-human lift succeeds uniformly under spine_app
            freeze_mod.set_freeze(
                conn_t1,
                actor_ref="dean-rivera",
                reason="Ruling R2 campus freeze lift under spine_app",
                frozen=False,
                tenant_id=T1,
            )
            # Re-throw so we also verify opt-in two-human dual-control tenant lift
            freeze_mod.set_freeze(
                conn_t1,
                actor_ref="dean-rivera",
                reason="Campus safety brake before dual-control lift",
                frozen=True,
                tenant_id=T1,
            )
            with conn_t1.cursor() as cur:
                cur.execute("SELECT frozen FROM spine.tenant_send_freeze WHERE tenant_id = %s", (T1,))
                self.assertTrue(cur.fetchone()[0])
            tf_req = freeze_mod.initiate_tenant_freeze_change(
                conn_t1,
                tenant_id=T1,
                frozen=False,
                first_actor_ref="dean-rivera",
                reason="Dual-control tenant lift under spine_app",
                ttl_seconds=600,
                now=BASE_NOW,
            )
            dc.countersign_dual_control(
                conn_t1,
                tenant_id=T1,
                request_id=tf_req.request_id,
                expected_commitment=tf_req.action_commitment,
                second_actor_ref="provost-chen",
                reason="Confirmed safe to lift T1 send freeze",
                now=BASE_NOW + timedelta(seconds=10),
            )
            lifted_t1 = freeze_mod.lift_tenant_freeze(
                conn_t1,
                tenant_id=T1,
                request_id=tf_req.request_id,
                actor_ref="dean-rivera",
                reason="Lifting T1 freeze under two-human dual control",
                now=BASE_NOW + timedelta(seconds=15),
            )
            self.assertEqual(lifted_t1.state, "consumed")
        finally:
            with self.admin.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                cur.execute("SELECT COALESCE((SELECT frozen FROM spine.tenant_send_freeze WHERE tenant_id = %s), false)", (T1,))
                if cur.fetchone()[0]:
                    freeze_mod.set_freeze(
                        self.admin,
                        actor_ref="dean-rivera",
                        reason="R3 test cleanup lift",
                        frozen=False,
                        tenant_id=T1,
                    )

        # ── R2-P1-5: pending -> revoked CANNOT fabricate countersignature fields under spine_app!
        pend_req = dc.initiate_structural_graph_edit(
            conn_t1,
            tenant_id=T1,
            graph_id="graph-r3-p1-5",
            release_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="Pending revocation fabrication probe",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        with conn_t1.cursor() as cur:
            cur.execute(
                "SELECT operator_id FROM spine.operators WHERE tenant_id = %s AND handle = 'provost-chen'",
                (T1,),
            )
            provost_id = str(cur.fetchone()[0])
            cur.execute(
                "SELECT operator_id FROM spine.operators WHERE tenant_id = %s AND handle = 'dean-rivera'",
                (T1,),
            )
            dean_id = str(cur.fetchone()[0])
        with self.assertRaises(psycopg.errors.CheckViolation) as caught:
            with conn_t1.cursor() as cur:
                cur.execute(
                    "UPDATE spine.dual_control_requests "
                    "SET state = 'revoked', "
                    "second_actor_ref = 'provost-chen', second_operator_id = %s, "
                    "second_reason = 'Fabricated co-sign', countersigned_at = %s, "
                    "revoked_by_ref = 'dean-rivera', revoked_operator_id = %s, "
                    "revoked_reason = 'Revoking with forged co-sign', revoked_at = %s "
                    "WHERE tenant_id = %s AND request_id = %s",
                    (
                        provost_id,
                        BASE_NOW + timedelta(seconds=5),
                        dean_id,
                        BASE_NOW + timedelta(seconds=10),
                        T1,
                        pend_req.request_id,
                    ),
                )
        self.assertIn("cannot fabricate countersignature fields", str(caught.exception))

        # ── R2-P1-6: Inactive operator refused (never system_job); active UUID stores canonical handle!
        p16_req = dc.initiate_structural_graph_edit(
            conn_t1,
            tenant_id=T1,
            graph_id="graph-r3-p1-6",
            release_hash=HASH_A,
            first_actor_ref="dean-rivera",
            reason="P1-6 PG witness",
            ttl_seconds=600,
            now=BASE_NOW,
        )
        dc.countersign_dual_control(
            conn_t1,
            tenant_id=T1,
            request_id=p16_req.request_id,
            expected_commitment=p16_req.action_commitment,
            second_actor_ref="provost-chen",
            reason="Co-signed for P1-6 PG witness",
            now=BASE_NOW + timedelta(seconds=10),
        )
        with self.assertRaises(PermissionError):
            dc.authorize_structural_graph_edit(
                conn_t1,
                tenant_id=T1,
                request_id=p16_req.request_id,
                graph_id="graph-r3-p1-6",
                release_hash=HASH_A,
                executed_by_ref="former-dean",
                now=BASE_NOW + timedelta(seconds=15),
            )
        consumed_uuid = dc.authorize_structural_graph_edit(
            conn_t1,
            tenant_id=T1,
            request_id=p16_req.request_id,
            graph_id="graph-r3-p1-6",
            release_hash=HASH_A,
            executed_by_ref=dean_id,
            now=BASE_NOW + timedelta(seconds=20),
        )
        self.assertEqual(consumed_uuid.consumed_by_ref, "dean-rivera")
        with conn_t1.cursor() as cur:
            cur.execute(
                "SELECT payload->'_actor'->>'type', payload->'_actor'->>'ref' "
                "FROM spine.event_staging "
                "WHERE tenant_id = %s AND payload->>'request_id' = %s AND payload->>'act' = 'consumed'",
                (T1, p16_req.request_id),
            )
            self.assertEqual(cur.fetchone(), ("human", "dean-rivera"))

        # ── R2-P2-8: DB CHECK refuses U+2800 Braille Blank and 'infinity'::timestamptz!
        with psycopg.connect(db_util.DSN) as c:
            with c.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                with self.assertRaises(psycopg.errors.CheckViolation) as caught_braille:
                    cur.execute(
                        "INSERT INTO spine.dual_control_requests ("
                        "tenant_id, power_kind, target_ref, action_commitment, "
                        "action_payload, zone, state, first_actor_ref, first_operator_id, "
                        "reason, created_at, ttl_seconds, expires_at"
                        ") VALUES (%s, 'structural_graph_edit', 'braille-probe', %s, '{}'::jsonb, "
                        "NULL, 'pending', 'dean-rivera', %s, U&'\\2800', %s, 60, %s)",
                        (T1, HASH_A, dean_id, BASE_NOW, BASE_NOW + timedelta(seconds=60)),
                    )
                self.assertIn("dual_control_no_invisible_fillers", str(caught_braille.exception))
            c.rollback()
            with c.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                with self.assertRaises(psycopg.errors.CheckViolation) as caught_inf:
                    cur.execute(
                        "INSERT INTO spine.dual_control_requests ("
                        "tenant_id, power_kind, target_ref, action_commitment, "
                        "action_payload, zone, state, first_actor_ref, first_operator_id, "
                        "reason, created_at, ttl_seconds, expires_at"
                        ") VALUES (%s, 'structural_graph_edit', 'inf-probe', %s, '{}'::jsonb, "
                        "NULL, 'pending', 'dean-rivera', %s, 'Infinity probe', "
                        "'infinity'::timestamptz, 60, 'infinity'::timestamptz)",
                        (T1, HASH_A, dean_id),
                    )
                self.assertIn("dual_control_timestamps_finite", str(caught_inf.exception))
            c.rollback()

    def test_pg_r4_p0_verify_hold_epoch_fictional_only_rolls_back_dual_control_on_live_tenant(self):
        """#2299 P0 live PG18 witness: verify_hold_epoch(..., fictional_only=True,
        dual_control_request_id=...) on a live (synthetic=FALSE) tenant MUST
        raise NotFictional (never swallowed into EpochStale) and roll back BOTH
        spine.dual_control_requests ('countersigned') and spine.event_staging."""
        def _restore_admin_tenant():
            with self.admin.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        self.addCleanup(_restore_admin_tenant)

        with self.admin.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, 'dc-live-cutover-campus', 'Dual Control Live Cutover Campus', true) "
                "ON CONFLICT (tenant_id) DO NOTHING",
                (T5,),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T5,))
            cur.execute("SELECT release_id FROM spine.ontology_types WHERE kind = 'edge' LIMIT 1")
            ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, ratified_at, note) "
                "VALUES (%s, 'graph', 'test (dc-r4)', '2026-12-15', 'dc r4 live cutover') "
                "ON CONFLICT (release_id) DO NOTHING",
                (T3_RELEASE,),
            )
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, ontology_release, compiled_from) "
                "VALUES (%s, %s, %s, '{\"source\":\"synthetic\",\"ingestion_run\":\"dc-r4\"}') "
                "ON CONFLICT DO NOTHING",
                (T5, T3_RELEASE, ontology),
            )
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, ontology_release, "
                "node_id, node_type, label, epistemic_class, provenance) "
                "VALUES (%s, %s, %s, 'space-dc-r4-live', 'space', 'R4 Live Hall', "
                "'asserted_fact', '{\"source_document\":\"plan.pdf\"}') ON CONFLICT DO NOTHING",
                (T5, T3_RELEASE, ontology),
            )
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash, active) VALUES "
                "(%s, 'dc-dean', 'DC Dean', crypt('meridian-sandbox', gen_salt('bf')), true), "
                "(%s, 'dc-provost', 'DC Provost', crypt('meridian-sandbox', gen_salt('bf')), true) "
                "ON CONFLICT (tenant_id, handle) DO NOTHING",
                (T5, T5),
            )
            cur.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) VALUES "
                "(%s, 'dc-dean', 'approver', NULL, 'test:dc-r4'), "
                "(%s, 'dc-provost', 'approver', NULL, 'test:dc-r4') "
                "ON CONFLICT DO NOTHING",
                (T5, T5),
            )
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'triaged') RETURNING card_id",
                (T5,),
            )
            live_card = str(cur.fetchone()[0])
            for i in range(155):
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, relation, "
                    "valid_from, source, as_of, mirrored_at) VALUES "
                    "(%s, %s, 'space-dc-r4-live', 'residence', %s, "
                    "'sis.housing', now() - interval '1 hour', now() - interval '1 minute')",
                    (
                        T5,
                        f"dc-r4-live-{live_card[:8]}-{i:03d}",
                        BASE_NOW - timedelta(days=30),
                    ),
                )

        drafted = assess_and_draft(
            self.admin,
            tenant_id=T5,
            card_id=live_card,
            entities=["space-dc-r4-live"],
            owner_ref="dc-dean",
            now=BASE_NOW,
        )
        record_approval(
            self.admin,
            tenant_id=T5,
            notice_id=drafted["notice_id"],
            approver_ref="dc-dean",
            reason="R4 fictional_only cutover witness",
        )
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T5,))
            cur.execute(
                "SELECT a.rendering_hash FROM spine.notices n "
                "JOIN spine.approvals a ON a.tenant_id = n.tenant_id AND a.approval_id = n.approval_id "
                "WHERE n.tenant_id = %s AND n.notice_id = %s",
                (T5, drafted["notice_id"]),
            )
            rendering_hash = bytes(cur.fetchone()[0])
            cur.execute(
                "UPDATE spine.notices SET state = 'dispatching' "
                "WHERE tenant_id = %s AND notice_id = %s",
                (T5, drafted["notice_id"]),
            )

        app_t5 = self._app_conn(T5)
        dc_live = dc.initiate_over_cap_send(
            app_t5,
            tenant_id=T5,
            notice_id=drafted["notice_id"],
            recipient_count=155,
            artifact_hash=rendering_hash,
            first_actor_ref="dc-dean",
            reason="Live campus over-cap hold release",
            ttl_seconds=600,
            now=BASE_NOW,
            zone=None,
        )
        dc.countersign_dual_control(
            app_t5,
            tenant_id=T5,
            request_id=dc_live.request_id,
            expected_commitment=dc_live.action_commitment,
            second_actor_ref="dc-provost",
            reason="Co-signed live campus hold release",
            now=BASE_NOW + timedelta(seconds=10),
        )

        # Cut T5 over to live (synthetic = FALSE).
        with self.admin.cursor() as cur:
            cur.execute(
                "UPDATE spine.tenants SET synthetic = false WHERE tenant_id = %s",
                (T5,),
            )

        # Fictional-only worker MUST raise NotFictional and roll back BOTH
        # dual_control_requests ('countersigned') and spine.event_staging.
        with self.assertRaises(NotFictional):
            verify_hold_epoch(
                self.admin,
                tenant_id=T5,
                notice_id=drafted["notice_id"],
                fictional_only=True,
                dual_control_request_id=dc_live.request_id,
                dual_control_now=BASE_NOW + timedelta(seconds=20),
            )
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T5,))
            cur.execute(
                "SELECT state FROM spine.dual_control_requests "
                "WHERE tenant_id = %s AND request_id = %s",
                (T5, dc_live.request_id),
            )
            self.assertEqual(cur.fetchone()[0], "countersigned")
            cur.execute(
                "SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal = %s "
                "  AND payload->>'request_id' = %s AND payload->>'act' = 'consumed'",
                (T5, dc.DUAL_CONTROL_EVENT_LITERAL, dc_live.request_id),
            )
            self.assertEqual(cur.fetchone()[0], 0)

        # Non-fictional worker on the same live campus succeeds and consumes once.
        verify_hold_epoch(
            self.admin,
            tenant_id=T5,
            notice_id=drafted["notice_id"],
            fictional_only=False,
            dual_control_request_id=dc_live.request_id,
            dual_control_now=BASE_NOW + timedelta(seconds=21),
        )
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T5,))
            cur.execute(
                "SELECT state FROM spine.dual_control_requests "
                "WHERE tenant_id = %s AND request_id = %s",
                (T5, dc_live.request_id),
            )
            self.assertEqual(cur.fetchone()[0], "consumed")
            cur.execute(
                "SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal = %s "
                "  AND payload->>'request_id' = %s AND payload->>'act' = 'consumed'",
                (T5, dc.DUAL_CONTROL_EVENT_LITERAL, dc_live.request_id),
            )
            self.assertEqual(cur.fetchone()[0], 1)

        # Even on an already-consumed grant, a fictional-only worker on live T5
        # still refuses with NotFictional.
        with self.assertRaises(NotFictional):
            verify_hold_epoch(
                self.admin,
                tenant_id=T5,
                notice_id=drafted["notice_id"],
                fictional_only=True,
                dual_control_request_id=dc_live.request_id,
                dual_control_now=BASE_NOW + timedelta(seconds=25),
            )

    def test_pg_r2_sidekick_block_cures_end_to_end(self):
        """Round 2 Side-Kick BLOCK live PG18 verification covering:
        - [P0-2] & [P2-8c]: Ruling 140 shield-seat exclusion (shield_officer and
          shield_backup, even when dual-roled with approver) on freeze ceremonies.
        - [P0-3] & [P1-4] & [P2-8a]: Rolling-window breach (80+100=180 > 150)
          honors over_cap_send dual control (including uppercase UUID in
          prepare_proceed_to_wire), AND a 160-person dual-control send does NOT
          poison the 24h single-signature rolling window for a subsequent 50-person
          single-sig send.
        - [P1-6]: psycopg.IsolationLevel.REPEATABLE_READ rejected before opening
          a transaction on a real autocommit PG18 connection.
        - [P1-7]: session_replication_role='replica' INSERT succeeds for historical
          consumed/refused/revoked rows while UPDATE/DELETE/TRUNCATE remain refused.
        - [P2-8b]: All 5 supplementary Unicode blank fillers rejected by 0157 DB
          CHECK `dual_control_no_invisible_fillers`.
        """
        T6 = "00000000-0000-4000-8000-0000000000d6"
        with self.admin.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, 'dc-r2-cures', 'DC R2 Cures Campus', true) "
                "ON CONFLICT (tenant_id) DO NOTHING",
                (T6,),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T6,))
            cur.execute("SELECT release_id FROM spine.ontology_types WHERE kind = 'edge' LIMIT 1")
            ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, ratified_at, note) "
                "VALUES (%s, 'graph', 'test (dc-r2)', '2026-12-15', 'dc r2 cures') "
                "ON CONFLICT (release_id) DO NOTHING",
                (T3_RELEASE,),
            )
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, ontology_release, compiled_from) "
                "VALUES (%s, %s, %s, '{\"source\":\"synthetic\",\"ingestion_run\":\"dc-r2\"}') "
                "ON CONFLICT DO NOTHING",
                (T6, T3_RELEASE, ontology),
            )
            for node_id, label in (
                ("space-r2-80", "R2 Hall 80"),
                ("space-r2-100", "R2 Hall 100"),
                ("space-r2-160", "R2 Hall 160"),
                ("space-r2-50", "R2 Hall 50"),
            ):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, ontology_release, "
                    "node_id, node_type, label, epistemic_class, provenance) "
                    "VALUES (%s, %s, %s, %s, 'space', %s, 'asserted_fact', "
                    "'{\"source_document\":\"plan.pdf\"}') ON CONFLICT DO NOTHING",
                    (T6, T3_RELEASE, ontology, node_id, label),
                )
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash, active) VALUES "
                "(%s, 'r2-dean', 'R2 Dean', crypt('meridian-sandbox', gen_salt('bf')), true), "
                "(%s, 'r2-provost', 'R2 Provost', crypt('meridian-sandbox', gen_salt('bf')), true), "
                "(%s, 'r2-dual-shield', 'R2 Dual Shield', crypt('meridian-sandbox', gen_salt('bf')), true), "
                "(%s, 'r2-dual-backup', 'R2 Dual Backup', crypt('meridian-sandbox', gen_salt('bf')), true) "
                "ON CONFLICT (tenant_id, handle) DO NOTHING",
                (T6, T6, T6, T6),
            )
            cur.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) VALUES "
                "(%s, 'r2-dean', 'approver', NULL, 'test:dc-r2'), "
                "(%s, 'r2-provost', 'approver', NULL, 'test:dc-r2'), "
                "(%s, 'r2-dual-shield', 'approver', NULL, 'test:dc-r2'), "
                "(%s, 'r2-dual-shield', 'shield_officer', NULL, 'test:dc-r2'), "
                "(%s, 'r2-dual-backup', 'approver', NULL, 'test:dc-r2'), "
                "(%s, 'r2-dual-backup', 'shield_backup', NULL, 'test:dc-r2') "
                "ON CONFLICT DO NOTHING",
                (T6, T6, T6, T6, T6, T6),
            )
            for node_id, prefix, count in (
                ("space-r2-80", "r2-m80", 80),
                ("space-r2-100", "r2-m100", 100),
                ("space-r2-160", "r2-m160", 160),
                ("space-r2-50", "r2-m50", 50),
            ):
                for i in range(count):
                    cur.execute(
                        "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, relation, "
                        "valid_from, source, as_of, mirrored_at) VALUES "
                        "(%s, %s, %s, 'residence', %s, 'sis.housing', "
                        "now() - interval '1 hour', now() - interval '1 minute')",
                        (T6, f"{prefix}-{i:03d}", node_id, BASE_NOW - timedelta(days=30)),
                    )

        app_t6 = self._app_conn(T6)
        try:
            # ── [P1-6]: IsolationLevel.REPEATABLE_READ rejected BEFORE opening tx ──
            rr_conn = psycopg.connect(db_util.DSN, autocommit=True)
            try:
                with rr_conn.cursor() as cur:
                    cur.execute("SET ROLE spine_app")
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T6,))
                rr_conn.isolation_level = psycopg.IsolationLevel.REPEATABLE_READ
                with self.assertRaises(ValueError):
                    dc.initiate_structural_graph_edit(
                        rr_conn,
                        tenant_id=T6,
                        graph_id="graph-r2-rr-probe",
                        release_hash=HASH_A,
                        first_actor_ref="r2-dean",
                        reason="PG18 REPEATABLE_READ rejection probe",
                        ttl_seconds=600,
                        now=BASE_NOW,
                    )
                self.assertEqual(
                    rr_conn.info.transaction_status,
                    psycopg.pq.TransactionStatus.IDLE,
                )
            finally:
                rr_conn.close()

            # ── [P2-8c]: Shield-seat exclusion on freeze ceremonies (even dual-roled) ──
            for shield_handle in ("r2-dual-shield", "r2-dual-backup"):
                with self.assertRaises(roles_mod.ShieldSeatRefused):
                    freeze_mod.initiate_tenant_freeze_change(
                        app_t6,
                        tenant_id=T6,
                        frozen=False,
                        first_actor_ref=shield_handle,
                        reason="PG18 shield initiate probe",
                        ttl_seconds=600,
                        now=BASE_NOW,
                    )
            f_req = freeze_mod.initiate_tenant_freeze_change(
                app_t6,
                tenant_id=T6,
                frozen=False,
                first_actor_ref="r2-dean",
                reason="PG18 shield countersign/execute probe",
                ttl_seconds=600,
                now=BASE_NOW,
            )
            for shield_handle in ("r2-dual-shield", "r2-dual-backup"):
                with self.assertRaises(roles_mod.ShieldSeatRefused):
                    dc.countersign_dual_control(
                        app_t6,
                        tenant_id=T6,
                        request_id=f_req.request_id,
                        expected_commitment=f_req.action_commitment,
                        second_actor_ref=shield_handle,
                        reason="PG18 shield countersign probe",
                        now=BASE_NOW + timedelta(seconds=5),
                    )
            dc.countersign_dual_control(
                app_t6,
                tenant_id=T6,
                request_id=f_req.request_id,
                expected_commitment=f_req.action_commitment,
                second_actor_ref="r2-provost",
                reason="PG18 lawful countersign",
                now=BASE_NOW + timedelta(seconds=10),
            )
            freeze_mod.set_freeze(
                app_t6,
                actor_ref="r2-dean",
                reason="PG18 freeze before shield lift probe",
                frozen=True,
                tenant_id=T6,
            )
            try:
                for shield_handle in ("r2-dual-shield", "r2-dual-backup"):
                    with self.assertRaises(roles_mod.ShieldSeatRefused):
                        freeze_mod.lift_tenant_freeze(
                            app_t6,
                            tenant_id=T6,
                            request_id=f_req.request_id,
                            actor_ref=shield_handle,
                            reason="PG18 shield lift attempt",
                            now=BASE_NOW + timedelta(seconds=15),
                        )
            finally:
                freeze_mod.set_freeze(
                    app_t6,
                    actor_ref="r2-dean",
                    reason="PG18 cleanup lift",
                    frozen=False,
                    tenant_id=T6,
                )

            # ── [P0-3] + [P1-4] + [P2-8a]: Rolling-window 80+100=180 & 160-person DC non-poisoning ──
            def _make_approved_notice(node_id: str, label: str) -> tuple[str, str, bytes]:
                with self.admin.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T6,))
                    cur.execute(
                        "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'triaged') RETURNING card_id",
                        (T6,),
                    )
                    cid = str(cur.fetchone()[0])
                d = assess_and_draft(
                    self.admin,
                    tenant_id=T6,
                    card_id=cid,
                    entities=[node_id],
                    owner_ref="r2-dean",
                    now=BASE_NOW,
                )
                record_approval(
                    self.admin,
                    tenant_id=T6,
                    notice_id=d["notice_id"],
                    approver_ref="r2-dean",
                    reason=f"PG18 {label}",
                )
                with self.admin.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T6,))
                    cur.execute(
                        "INSERT INTO spine.outbox (tenant_id, side_effect_type, payload_ref) "
                        "VALUES (%s, 'notice.dispatch', %s) RETURNING outbox_id::text",
                        (T6, json.dumps({"notice_id": d["notice_id"]})),
                    )
                    oid = cur.fetchone()[0]
                    cur.execute(
                        "SELECT a.rendering_hash FROM spine.notices n "
                        "JOIN spine.approvals a ON a.tenant_id = n.tenant_id AND a.approval_id = n.approval_id "
                        "WHERE n.tenant_id = %s AND n.notice_id = %s",
                        (T6, d["notice_id"]),
                    )
                    rhash = bytes(cur.fetchone()[0])
                return d["notice_id"], oid, rhash

            # 1) Notice 1 (160 people, > cap 150) sent under two-human DC -> MUST NOT poison single-sig window!
            n160, o160, h160 = _make_approved_notice("space-r2-160", "160-person DC send")
            dc_160 = dc.initiate_over_cap_send(
                app_t6,
                tenant_id=T6,
                notice_id=n160,
                recipient_count=160,
                artifact_hash=h160,
                first_actor_ref="r2-dean",
                reason="PG18 160-person over-cap send",
                ttl_seconds=600,
                now=BASE_NOW,
                zone=None,
            )
            dc.countersign_dual_control(
                app_t6,
                tenant_id=T6,
                request_id=dc_160.request_id,
                expected_commitment=dc_160.action_commitment,
                second_actor_ref="r2-provost",
                reason="Confirmed 160-person DC send",
                now=BASE_NOW + timedelta(seconds=5),
            )
            claim_for_send(
                self.admin,
                tenant_id=T6,
                outbox_id=o160,
                claimant="w-r2-160",
                lease_seconds=60,
                dual_control_request_id=dc_160.request_id,
                dual_control_now=BASE_NOW + timedelta(seconds=10),
            )
            # [P2-8a]: uppercase UUID in prepare_proceed_to_wire succeeds!
            prepare_proceed_to_wire(
                self.admin,
                tenant_id=T6,
                outbox_id=o160,
                claimant="w-r2-160",
                dual_control_request_id=dc_160.request_id.upper(),
                dual_control_now=BASE_NOW + timedelta(seconds=12),
            )
            proceed_to_wire(
                self.admin,
                tenant_id=T6,
                outbox_id=o160,
                claimant="w-r2-160",
                dual_control_request_id=dc_160.request_id.upper(),
                dual_control_now=BASE_NOW + timedelta(seconds=15),
            )

            # [P1-4]: Subsequent 80-person single-signature send SUCCEEDS (160-person DC send did NOT poison window!)
            n80, o80, _h80 = _make_approved_notice("space-r2-80", "80-person single-sig after 160 DC")
            claim_for_send(
                self.admin,
                tenant_id=T6,
                outbox_id=o80,
                claimant="w-r2-80",
                lease_seconds=60,
            )
            proceed_to_wire(
                self.admin,
                tenant_id=T6,
                outbox_id=o80,
                claimant="w-r2-80",
            )

            # [P0-3]: Next 100-person notice (80 + 100 = 180 > 150, single_over_cap=False):
            # refuses without DC (AggregateCapExceeded), SUCCEEDS WITH countersigned over_cap_send DC!
            n100, o100, h100 = _make_approved_notice("space-r2-100", "100-person rolling-window breach")
            with self.assertRaises(AggregateCapExceeded):
                current_epoch(self.admin, tenant_id=T6, notice_id=n100)
            dc_100 = dc.initiate_over_cap_send(
                app_t6,
                tenant_id=T6,
                notice_id=n100,
                recipient_count=100,
                artifact_hash=h100,
                first_actor_ref="r2-dean",
                reason="PG18 rolling-window 80+100=180 override",
                ttl_seconds=600,
                now=BASE_NOW,
                zone=None,
            )
            dc.countersign_dual_control(
                app_t6,
                tenant_id=T6,
                request_id=dc_100.request_id,
                expected_commitment=dc_100.action_commitment,
                second_actor_ref="r2-provost",
                reason="Confirmed rolling-window override",
                now=BASE_NOW + timedelta(seconds=5),
            )
            claim_for_send(
                self.admin,
                tenant_id=T6,
                outbox_id=o100,
                claimant="w-r2-100",
                lease_seconds=60,
                dual_control_request_id=dc_100.request_id,
                dual_control_now=BASE_NOW + timedelta(seconds=10),
            )
            proceed_to_wire(
                self.admin,
                tenant_id=T6,
                outbox_id=o100,
                claimant="w-r2-100",
                dual_control_request_id=dc_100.request_id,
                dual_control_now=BASE_NOW + timedelta(seconds=15),
            )

            # Subsequent 50-person single-sig notice ALSO succeeds (80 + 50 = 130 <= 150, because
            # BOTH 160-person and 100-person DC sends are exempt from single-sig window!).
            n50, o50, _h50 = _make_approved_notice("space-r2-50", "50-person single-sig")
            claim_for_send(
                self.admin,
                tenant_id=T6,
                outbox_id=o50,
                claimant="w-r2-50",
                lease_seconds=60,
            )
            proceed_to_wire(
                self.admin,
                tenant_id=T6,
                outbox_id=o50,
                claimant="w-r2-50",
            )

            # ── [P1-7]: session_replication_role = 'replica' restore INSERTs succeed,
            #    while UPDATE/DELETE/TRUNCATE remain refused ──
            with self.admin.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T6,))
                cur.execute(
                    "SELECT operator_id FROM spine.operators WHERE tenant_id = %s AND handle = 'r2-dean'",
                    (T6,),
                )
                dean_id = str(cur.fetchone()[0])
                cur.execute(
                    "SELECT operator_id FROM spine.operators WHERE tenant_id = %s AND handle = 'r2-provost'",
                    (T6,),
                )
                provost_id = str(cur.fetchone()[0])

            with self.admin.transaction(), self.admin.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T6,))
                cur.execute("SET LOCAL session_replication_role = 'replica'")
                # Historical consumed row restores cleanly
                cur.execute(
                    "INSERT INTO spine.dual_control_requests ("
                    "tenant_id, power_kind, target_ref, action_commitment, action_payload, "
                    "zone, state, first_actor_ref, first_operator_id, reason, created_at, "
                    "ttl_seconds, expires_at, second_actor_ref, second_operator_id, "
                    "second_reason, countersigned_at, consumed_at, consumed_by_ref"
                    ") VALUES (%s, 'structural_graph_edit', 'graph-replica-consumed', %s, "
                    "'{\"graph_id\":\"graph-replica-consumed\"}', NULL, 'consumed', "
                    "'r2-dean', %s, 'Replica restore consumed row', %s, 600, %s, "
                    "'r2-provost', %s, 'Replica co-sign', %s, %s, 'r2-dean') "
                    "RETURNING request_id",
                    (
                        T6, HASH_A, dean_id, BASE_NOW,
                        BASE_NOW + timedelta(seconds=600),
                        provost_id, BASE_NOW + timedelta(seconds=5),
                        BASE_NOW + timedelta(seconds=10),
                    ),
                )
                restored_id = str(cur.fetchone()[0])
                # Historical refused row restores cleanly
                cur.execute(
                    "INSERT INTO spine.dual_control_requests ("
                    "tenant_id, power_kind, target_ref, action_commitment, action_payload, "
                    "zone, state, first_actor_ref, first_operator_id, reason, created_at, "
                    "ttl_seconds, expires_at, refused_by_ref, refused_operator_id, "
                    "refusal_reason, refused_at"
                    ") VALUES (%s, 'structural_graph_edit', 'graph-replica-refused', %s, "
                    "'{\"graph_id\":\"graph-replica-refused\"}', NULL, 'refused', "
                    "'r2-dean', %s, 'Replica restore refused row', %s, 600, %s, "
                    "'r2-provost', %s, 'Replica refusal', %s)",
                    (
                        T6, HASH_A, dean_id, BASE_NOW,
                        BASE_NOW + timedelta(seconds=600),
                        provost_id, BASE_NOW + timedelta(seconds=5),
                    ),
                )
                # Historical revoked row restores cleanly
                cur.execute(
                    "INSERT INTO spine.dual_control_requests ("
                    "tenant_id, power_kind, target_ref, action_commitment, action_payload, "
                    "zone, state, first_actor_ref, first_operator_id, reason, created_at, "
                    "ttl_seconds, expires_at, revoked_by_ref, revoked_operator_id, "
                    "revoked_reason, revoked_at"
                    ") VALUES (%s, 'structural_graph_edit', 'graph-replica-revoked', %s, "
                    "'{\"graph_id\":\"graph-replica-revoked\"}', NULL, 'revoked', "
                    "'r2-dean', %s, 'Replica restore revoked row', %s, 600, %s, "
                    "'r2-dean', %s, 'Replica revocation', %s)",
                    (
                        T6, HASH_A, dean_id, BASE_NOW,
                        BASE_NOW + timedelta(seconds=600),
                        dean_id, BASE_NOW + timedelta(seconds=5),
                    ),
                )
                # DELETE, UPDATE, and TRUNCATE remain UNCONDITIONALLY refused even under replica!
                for bad_sql, bad_params in (
                    ("DELETE FROM spine.dual_control_requests WHERE request_id = %s", (restored_id,)),
                    ("UPDATE spine.dual_control_requests SET reason = 'tampered' WHERE request_id = %s", (restored_id,)),
                    ("TRUNCATE spine.dual_control_requests", None),
                ):
                    with self.assertRaises(psycopg.errors.CheckViolation):
                        with self.admin.transaction():
                            cur.execute(bad_sql, bad_params)

            # ── [P2-8b]: All 5 supplementary Unicode blank fillers rejected by 0157 DB CHECK ──
            for ch in ("\U00013441", "\U00013442", "\U00016FE4", "\U0001BC9D", "\U0001D159"):
                with self.subTest(filler=f"U+{ord(ch):04X}"):
                    with self.assertRaises(psycopg.errors.CheckViolation) as cv:
                        with self.admin.transaction():
                            with self.admin.cursor() as cur:
                                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T6,))
                                cur.execute(
                                    "INSERT INTO spine.dual_control_requests ("
                                    "tenant_id, power_kind, target_ref, action_commitment, "
                                    "action_payload, zone, state, first_actor_ref, "
                                    "first_operator_id, reason, created_at, ttl_seconds, expires_at"
                                    ") VALUES (%s, 'structural_graph_edit', 'graph-filler', %s, "
                                    "'{}', NULL, 'pending', 'r2-dean', %s, %s, %s, 600, %s)",
                                    (
                                        T6, HASH_A, dean_id, f"filler {ch} test",
                                        BASE_NOW, BASE_NOW + timedelta(seconds=600),
                                    ),
                                )
                    self.assertIn("dual_control_no_invisible_fillers", str(cv.exception))
        finally:
            app_t6.close()

    def test_pg_r3_final_cures_all_core_findings(self):
        """Live PG18 integration assertions for core Side-Kick Round 2 & Round 3 cures:
        [P1-2] Hold-thaw consumed over_cap_send grant (no o.claimed_epoch pin)
               exempts 24h rolling window AND resolves across subsequent cascade beats
        [P1-3] Ruling 140 shield-seat exclusion across ALL operational powers
               (initiate, countersign, refuse, revoke, consume, authorize consume=False)
               and inactive-operator refusal on consume=False across all 4 authorize_*
        [P2-3] Side-Kick R3: Hold renewal Beat 2 iterates all candidate unexpired
               consumed grants ordered by consumed_at DESC, expires_at DESC so a
               longer-TTL grant with a deactivated signer cannot shadow a fresh
               shorter-TTL renewal
        [P2-4] Under-cap claim racing sibling commit while carrying valid caller
               dual_control_request_id releases as EpochStale WITHOUT sticky hold,
               and retry claims cleanly with the grant pinned
        [P2-5] Freeze-lift ceremonies reject invisible blank fillers (U+13441/U+2800/U+3164)
               and release_deferred canonicalizes uppercase UUID keys in dual_control_request_ids
        """
        from packages.spine.notify.aggregate_cap import check_windowed_aggregate_cap
        from packages.spine.notify.send import release_deferred, resume_send

        T7 = "00000000-0000-4000-8000-0000000000d7"

        with self.admin.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, 'dc-r3-main', 'DC R3 Main Campus', true) "
                "ON CONFLICT (tenant_id) DO NOTHING",
                (T7,),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T7,))
            cur.execute("SELECT release_id FROM spine.ontology_types WHERE kind = 'edge' LIMIT 1")
            ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, ratified_at, note) "
                "VALUES (%s, 'graph', 'test (dc-r3)', '2026-12-15', 'dc r3 cures') "
                "ON CONFLICT (release_id) DO NOTHING",
                (T3_RELEASE,),
            )
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, ontology_release, compiled_from) "
                "VALUES (%s, %s, %s, '{\"source\":\"synthetic\",\"ingestion_run\":\"dc-r3\"}') "
                "ON CONFLICT DO NOTHING",
                (T7, T3_RELEASE, ontology),
            )
            for node_id, label in (
                ("space-r3-100a", "R3 Hall 100A"),
                ("space-r3-80a", "R3 Hall 80A"),
                ("space-r3-60a", "R3 Hall 60A"),
                ("space-r3-100b", "R3 Hall 100B"),
                ("space-r3-80b", "R3 Hall 80B"),
                ("space-r3-160u", "R3 Hall 160U"),
            ):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, ontology_release, "
                    "node_id, node_type, label, epistemic_class, provenance) "
                    "VALUES (%s, %s, %s, %s, 'space', %s, 'asserted_fact', "
                    "'{\"source_document\":\"plan.pdf\"}') ON CONFLICT DO NOTHING",
                    (T7, T3_RELEASE, ontology, node_id, label),
                )
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash, active) VALUES "
                "(%s, 'r3-dean', 'R3 Dean', crypt('meridian-sandbox', gen_salt('bf')), true), "
                "(%s, 'r3-provost', 'R3 Provost', crypt('meridian-sandbox', gen_salt('bf')), true), "
                "(%s, 'r3-counsel', 'R3 Counsel', crypt('meridian-sandbox', gen_salt('bf')), true), "
                "(%s, 'r3-dual-shield', 'R3 Dual Shield', crypt('meridian-sandbox', gen_salt('bf')), true), "
                "(%s, 'r3-dual-backup', 'R3 Dual Backup', crypt('meridian-sandbox', gen_salt('bf')), true), "
                "(%s, 'r3-inactive', 'R3 Inactive', crypt('meridian-sandbox', gen_salt('bf')), false), "
                "(%s, 'r3-grantee', 'R3 Grantee', crypt('meridian-sandbox', gen_salt('bf')), true) "
                "ON CONFLICT (tenant_id, handle) DO NOTHING",
                (T7, T7, T7, T7, T7, T7, T7),
            )
            # 0137 `operator_roles_one_shield_seat_each` allows at most ONE
            # `shield_officer` and ONE `shield_backup` per tenant: seat
            # `r3-dual-shield` as T7's sole `shield_officer` (+ `approver`) and
            # `r3-dual-backup` as T7's sole `shield_backup` (+ `approver`).
            cur.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) VALUES "
                "(%s, 'r3-dean', 'approver', NULL, 'test:dc-r3'), "
                "(%s, 'r3-provost', 'approver', NULL, 'test:dc-r3'), "
                "(%s, 'r3-counsel', 'approver', NULL, 'test:dc-r3'), "
                "(%s, 'r3-dual-shield', 'approver', NULL, 'test:dc-r3'), "
                "(%s, 'r3-dual-shield', 'shield_officer', NULL, 'test:dc-r3'), "
                "(%s, 'r3-dual-backup', 'approver', NULL, 'test:dc-r3'), "
                "(%s, 'r3-dual-backup', 'shield_backup', NULL, 'test:dc-r3'), "
                "(%s, 'r3-inactive', 'approver', NULL, 'test:dc-r3'), "
                "(%s, 'r3-grantee', 'on_call', NULL, 'test:dc-r3') "
                "ON CONFLICT DO NOTHING",
                (T7, T7, T7, T7, T7, T7, T7, T7, T7),
            )
            self.assertTrue(roles_mod.is_shield_seat(cur, T7, "r3-dual-shield"))
            self.assertTrue(roles_mod.is_shield_seat(cur, T7, "r3-dual-backup"))
            for node_id, prefix, count in (
                ("space-r3-100a", "r3-a100", 100),
                ("space-r3-80a", "r3-a80", 80),
                ("space-r3-60a", "r3-a60", 60),
                ("space-r3-100b", "r3-b100", 100),
                ("space-r3-80b", "r3-b80", 80),
                ("space-r3-160u", "r3-u160", 160),
            ):
                for i in range(count):
                    cur.execute(
                        "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, relation, "
                        "valid_from, source, as_of, mirrored_at) VALUES "
                        "(%s, %s, %s, 'residence', %s, 'sis.housing', "
                        "now() - interval '1 hour', now() - interval '1 minute')",
                        (T7, f"{prefix}-{i:03d}", node_id, BASE_NOW - timedelta(days=30)),
                    )

        app_t7 = self._app_conn(T7)

        try:
            # ── [P1-3]: Shield-seat exclusion across ALL operational powers & consume=False ──
            for sh in ("r3-dual-shield", "r3-dual-backup"):
                with self.assertRaises(roles_mod.ShieldSeatRefused):
                    dc.initiate_structural_graph_edit(
                        app_t7, tenant_id=T7, graph_id="r3-g-shield",
                        release_hash=HASH_A, first_actor_ref=sh,
                        reason="PG18 shield graph initiate", ttl_seconds=600, now=BASE_NOW,
                    )
                with self.assertRaises(roles_mod.ShieldSeatRefused):
                    dc.initiate_privileged_capability_grant(
                        app_t7, tenant_id=T7, grantee_ref="r3-grantee",
                        capability_name="approver", zone=None, first_actor_ref=sh,
                        reason="PG18 shield cap initiate", ttl_seconds=600, now=BASE_NOW,
                    )
            g_req = dc.initiate_structural_graph_edit(
                app_t7, tenant_id=T7, graph_id="r3-g-op",
                release_hash=HASH_A, first_actor_ref="r3-dean",
                reason="PG18 valid graph edit", ttl_seconds=600, now=BASE_NOW,
            )
            c_req = dc.initiate_privileged_capability_grant(
                app_t7, tenant_id=T7, grantee_ref="r3-grantee",
                capability_name="approver", zone="zone-north", first_actor_ref="r3-dean",
                reason="PG18 valid cap grant", ttl_seconds=600, now=BASE_NOW,
            )
            for req_obj in (g_req, c_req):
                with self.assertRaises(roles_mod.ShieldSeatRefused):
                    dc.countersign_dual_control(
                        app_t7, tenant_id=T7, request_id=req_obj.request_id,
                        expected_commitment=req_obj.action_commitment,
                        second_actor_ref="r3-dual-shield",
                        reason="PG18 shield countersign", now=BASE_NOW + timedelta(seconds=5),
                    )
                with self.assertRaises(roles_mod.ShieldSeatRefused):
                    dc.revoke_dual_control(
                        app_t7, tenant_id=T7, request_id=req_obj.request_id,
                        revoked_by_ref="r3-dual-backup",
                        reason="PG18 shield revoke", now=BASE_NOW + timedelta(seconds=5),
                    )
            dc.countersign_dual_control(
                app_t7, tenant_id=T7, request_id=g_req.request_id,
                expected_commitment=g_req.action_commitment,
                second_actor_ref="r3-provost", reason="PG18 co-sign graph",
                now=BASE_NOW + timedelta(seconds=5),
            )
            dc.countersign_dual_control(
                app_t7, tenant_id=T7, request_id=c_req.request_id,
                expected_commitment=c_req.action_commitment,
                second_actor_ref="r3-provost", reason="PG18 co-sign cap",
                now=BASE_NOW + timedelta(seconds=5),
            )
            b_req = dc.initiate_bulk_person_export(
                app_t7, tenant_id=T7, export_scope="r3-scope",
                subject_count=200, query_hash=HASH_A,
                first_actor_ref="r3-dean", reason="PG18 valid bulk",
                ttl_seconds=600, now=BASE_NOW,
            )
            dc.countersign_dual_control(
                app_t7, tenant_id=T7, request_id=b_req.request_id,
                expected_commitment=b_req.action_commitment,
                second_actor_ref="r3-dual-shield", reason="PG18 shield bulk co-sign",
                now=BASE_NOW + timedelta(seconds=5),
            )
            for flag in (False, True):
                with self.assertRaises(roles_mod.ShieldSeatRefused):
                    dc.authorize_structural_graph_edit(
                        app_t7, tenant_id=T7, request_id=g_req.request_id,
                        graph_id="r3-g-op", release_hash=HASH_A,
                        executed_by_ref="r3-dual-shield",
                        now=BASE_NOW + timedelta(seconds=10), consume=flag,
                    )
                with self.assertRaises(roles_mod.ShieldSeatRefused):
                    dc.authorize_privileged_capability_grant(
                        app_t7, tenant_id=T7, request_id=c_req.request_id,
                        grantee_ref="r3-grantee", capability_name="approver",
                        zone="zone-north", executed_by_ref="r3-dual-backup",
                        now=BASE_NOW + timedelta(seconds=10), consume=flag,
                    )
            # Inactive operator refused on consume=False across structural_graph_edit,
            # bulk_person_export, and privileged_capability_grant
            with self.assertRaises(PermissionError):
                dc.authorize_structural_graph_edit(
                    app_t7, tenant_id=T7, request_id=g_req.request_id,
                    graph_id="r3-g-op", release_hash=HASH_A,
                    executed_by_ref="r3-inactive",
                    now=BASE_NOW + timedelta(seconds=10), consume=False,
                )
            with self.assertRaises(PermissionError):
                dc.authorize_bulk_person_export(
                    app_t7, tenant_id=T7, request_id=b_req.request_id,
                    export_scope="r3-scope", subject_count=200, query_hash=HASH_A,
                    executed_by_ref="r3-inactive",
                    now=BASE_NOW + timedelta(seconds=10), consume=False,
                )
            with self.assertRaises(PermissionError):
                dc.authorize_privileged_capability_grant(
                    app_t7, tenant_id=T7, request_id=c_req.request_id,
                    grantee_ref="r3-grantee", capability_name="approver",
                    zone="zone-north", executed_by_ref="r3-inactive",
                    now=BASE_NOW + timedelta(seconds=10), consume=False,
                )
            # Active shield seat IS allowed on bulk_person_export(consume=False)
            b_ok = dc.authorize_bulk_person_export(
                app_t7, tenant_id=T7, request_id=b_req.request_id,
                export_scope="r3-scope", subject_count=200, query_hash=HASH_A,
                executed_by_ref="r3-dual-shield",
                now=BASE_NOW + timedelta(seconds=10), consume=False,
            )
            self.assertEqual(b_ok.state, "countersigned")

            # ── Helper to mint approved notices on T7 ──
            def _make_t7_notice(node_id: str, label: str) -> tuple[str, str, bytes]:
                with self.admin.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T7,))
                    cur.execute(
                        "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'triaged') RETURNING card_id",
                        (T7,),
                    )
                    cid = str(cur.fetchone()[0])
                d = assess_and_draft(
                    self.admin, tenant_id=T7, card_id=cid,
                    entities=[node_id], owner_ref="r3-dean", now=BASE_NOW,
                )
                record_approval(
                    self.admin, tenant_id=T7, notice_id=d["notice_id"],
                    approver_ref="r3-dean", reason=f"PG18 {label}",
                )
                with self.admin.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T7,))
                    cur.execute(
                        "INSERT INTO spine.outbox (tenant_id, side_effect_type, payload_ref) "
                        "VALUES (%s, 'notice.dispatch', %s) RETURNING outbox_id::text",
                        (T7, json.dumps({"notice_id": d["notice_id"]})),
                    )
                    oid = cur.fetchone()[0]
                    cur.execute(
                        "SELECT a.rendering_hash FROM spine.notices n "
                        "JOIN spine.approvals a ON a.tenant_id = n.tenant_id AND a.approval_id = n.approval_id "
                        "WHERE n.tenant_id = %s AND n.notice_id = %s",
                        (T7, d["notice_id"]),
                    )
                    rhash = bytes(cur.fetchone()[0])
                return d["notice_id"], oid, rhash

            # ── [P2-4]: Under-cap claim racing cap drop / sibling commit ──
            # (a) VALID caller dual_control_request_id -> releases as plain EpochStale
            #     WITHOUT stamping a sticky aggregate_cap_hold, and retry pins cleanly;
            # (b) INVALID (uncountersigned) grant -> stamps aggregate_cap_hold and
            #     raises AggregateCapExceeded.
            with self.admin.cursor() as cur:
                cur.execute(
                    "SELECT value FROM spine.send_policy WHERE policy_key = 'blast_radius_cap'"
                )
                orig_cap_policy = cur.fetchone()[0]
            try:
                n_race, o_race, h_race = _make_t7_notice("space-r3-100b", "P2-4 race 100")
                dc_race = dc.initiate_over_cap_send(
                    app_t7, tenant_id=T7, notice_id=n_race, recipient_count=100,
                    artifact_hash=h_race, first_actor_ref="r3-dean",
                    reason="PG18 P2-4 pre-signed grant", ttl_seconds=600, now=BASE_NOW, zone=None,
                )
                dc.countersign_dual_control(
                    app_t7, tenant_id=T7, request_id=dc_race.request_id,
                    expected_commitment=dc_race.action_commitment,
                    second_actor_ref="r3-provost", reason="PG18 P2-4 co-sign",
                    now=BASE_NOW + timedelta(seconds=5),
                )
                # Temporarily raise cap to 200 so o_race (100) claims unpinned AND
                # sibling n_sib (80) lawfully executes (100 + 80 = 180 <= 200), then
                # lower cap back to 150 before o_race reaches prepare_proceed_to_wire.
                with self.admin.cursor() as cur:
                    cur.execute(
                        "UPDATE spine.send_policy SET value = '{\"cap\": 200}'::jsonb "
                        "WHERE policy_key = 'blast_radius_cap'"
                    )
                ep_race = claim_for_send(
                    self.admin, tenant_id=T7, outbox_id=o_race,
                    claimant="w-r3-race", lease_seconds=60,
                    dual_control_request_id=dc_race.request_id,
                    dual_control_now=BASE_NOW + timedelta(seconds=10),
                )
                self.assertNotIn("dual_control_request_id", ep_race["policy_cap"])
                n_sib, o_sib, _h_sib = _make_t7_notice("space-r3-80b", "P2-4 sibling 80")
                claim_for_send(
                    self.admin, tenant_id=T7, outbox_id=o_sib,
                    claimant="w-r3-sib", lease_seconds=60,
                )
                proceed_to_wire(
                    self.admin, tenant_id=T7, outbox_id=o_sib, claimant="w-r3-sib",
                )
                with self.admin.cursor() as cur:
                    cur.execute(
                        "UPDATE spine.send_policy SET value = %s::jsonb "
                        "WHERE policy_key = 'blast_radius_cap'",
                        (json.dumps(orig_cap_policy),),
                    )
                # (a) VALID grant: prepare_proceed_to_wire releases as plain EpochStale
                #     WITHOUT stamping sticky aggregate_cap_hold!
                with self.assertRaises(EpochStale) as caught_race:
                    prepare_proceed_to_wire(
                        self.admin, tenant_id=T7, outbox_id=o_race,
                        claimant="w-r3-race",
                        dual_control_request_id=dc_race.request_id,
                        dual_control_now=BASE_NOW + timedelta(seconds=15),
                    )
                self.assertNotIsInstance(caught_race.exception, AggregateCapExceeded)
                with self.admin.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T7,))
                    cur.execute(
                        "SELECT state, payload_ref->'aggregate_cap_hold' FROM spine.outbox "
                        "WHERE tenant_id = %s AND outbox_id = %s",
                        (T7, o_race),
                    )
                    st_race, hold_race = cur.fetchone()
                    self.assertEqual(st_race, "pending")
                    self.assertIsNone(hold_race)
                # Retry claims cleanly with dc_race pinned and proceeds to wire!
                ep_retry = claim_for_send(
                    self.admin, tenant_id=T7, outbox_id=o_race,
                    claimant="w-r3-race", lease_seconds=60,
                    dual_control_request_id=dc_race.request_id,
                    dual_control_now=BASE_NOW + timedelta(seconds=20),
                )
                self.assertEqual(ep_retry["policy_cap"]["dual_control_request_id"], dc_race.request_id)
                proceed_to_wire(
                    self.admin, tenant_id=T7, outbox_id=o_race,
                    claimant="w-r3-race",
                    dual_control_request_id=dc_race.request_id,
                    dual_control_now=BASE_NOW + timedelta(seconds=25),
                )
                # (b) INVALID (uncountersigned/pending) grant: MUST stamp sticky
                #     aggregate_cap_hold and raise AggregateCapExceeded!
                n_bad, o_bad, h_bad = _make_t7_notice("space-r3-100b", "P2-4 invalid grant 100")
                dc_bad = dc.initiate_over_cap_send(
                    app_t7, tenant_id=T7, notice_id=n_bad, recipient_count=100,
                    artifact_hash=h_bad, first_actor_ref="r3-dean",
                    reason="PG18 P2-4 pending grant negative witness",
                    ttl_seconds=600, now=BASE_NOW, zone=None,
                )
                with self.admin.cursor() as cur:
                    cur.execute(
                        "UPDATE spine.send_policy SET value = '{\"cap\": 200}'::jsonb "
                        "WHERE policy_key = 'blast_radius_cap'"
                    )
                claim_for_send(
                    self.admin, tenant_id=T7, outbox_id=o_bad,
                    claimant="w-r3-bad", lease_seconds=60,
                )
                with self.admin.cursor() as cur:
                    cur.execute(
                        "UPDATE spine.send_policy SET value = %s::jsonb "
                        "WHERE policy_key = 'blast_radius_cap'",
                        (json.dumps(orig_cap_policy),),
                    )
                with self.assertRaises(AggregateCapExceeded):
                    prepare_proceed_to_wire(
                        self.admin, tenant_id=T7, outbox_id=o_bad,
                        claimant="w-r3-bad",
                        dual_control_request_id=dc_bad.request_id,
                        dual_control_now=BASE_NOW + timedelta(seconds=25),
                    )
                with self.admin.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T7,))
                    cur.execute(
                        "SELECT state, payload_ref->'aggregate_cap_hold' FROM spine.outbox "
                        "WHERE tenant_id = %s AND outbox_id = %s",
                        (T7, o_bad),
                    )
                    st_bad, hold_bad = cur.fetchone()
                    self.assertEqual(st_bad, "pending")
                    self.assertIsInstance(hold_bad, dict)
                    self.assertIs(hold_bad.get("held"), True)
            finally:
                with self.admin.cursor() as cur:
                    cur.execute(
                        "UPDATE spine.send_policy SET value = %s::jsonb "
                        "WHERE policy_key = 'blast_radius_cap'",
                        (json.dumps(orig_cap_policy),),
                    )

            # ── [P1-2]: Hold-thaw DC (no claimed_epoch pin) exempts window & resolves on cascade beat ──
            # n_hold (100 people) was dispatched yesterday (>24h ago, under-cap, no claimed_epoch DC pin)
            # and wakes up while n_sib (80 people) is inside the 24h window -> 80 + 100 = 180 > 150.
            n_hold, o_hold, h_hold = _make_t7_notice("space-r3-100a", "P1-2 hold-thaw 100")
            with self.admin.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T7,))
                old_ts = (datetime.now(timezone.utc) - timedelta(hours=30)).isoformat()
                cur.execute(
                    "UPDATE spine.outbox SET state = 'executed', "
                    "payload_ref = payload_ref || jsonb_build_object('dispatched_at', %s::text), "
                    "claimed_at = now() - interval '30 hours', "
                    "claimed_epoch = '{\"policy_cap\":{\"cap\":150}}'::jsonb "
                    "WHERE tenant_id = %s AND outbox_id = %s",
                    (old_ts, T7, o_hold),
                )
                cur.execute(
                    "UPDATE spine.notices SET state = 'notice_active', "
                    "expiry = now() + interval '7 days' "
                    "WHERE tenant_id = %s AND notice_id = %s",
                    (T7, n_hold),
                )
                phone_prefix = "+1212" + "55501"
                for i in range(100):
                    cur.execute(
                        "INSERT INTO spine.delivery_projections "
                        "(tenant_id, notice_id, recipient_ref, channel, state, endpoint, "
                        " created_at, updated_at, accepted_at) VALUES "
                        "(%s, %s, %s, 'sms', 'dispatched', %s, "
                        " now() - interval '5 minutes', now() - interval '5 minutes', "
                        " now() - interval '5 minutes')",
                        (T7, n_hold, f"r3-a100-{i:03d}", f"{phone_prefix}{i % 100:02d}"),
                    )
            dc_hold = dc.initiate_over_cap_send(
                app_t7, tenant_id=T7, notice_id=n_hold, recipient_count=100,
                artifact_hash=h_hold, first_actor_ref="r3-dean",
                reason="PG18 P1-2 hold-thaw override", ttl_seconds=600, now=BASE_NOW, zone=None,
            )
            dc.countersign_dual_control(
                app_t7, tenant_id=T7, request_id=dc_hold.request_id,
                expected_commitment=dc_hold.action_commitment,
                second_actor_ref="r3-provost", reason="PG18 P1-2 co-sign",
                now=BASE_NOW + timedelta(seconds=5),
            )
            # Beat 1: consumes dc_hold via dispatch-hold (without writing o.claimed_epoch)
            verify_hold_epoch(
                self.admin, tenant_id=T7, notice_id=n_hold,
                dual_control_request_id=dc_hold.request_id,
                dual_control_now=BASE_NOW + timedelta(seconds=10),
            )
            # Beat 2 (email cascade beat): dual_control_request_id=None MUST resolve consumed grant!
            verify_hold_epoch(
                self.admin, tenant_id=T7, notice_id=n_hold,
                dual_control_request_id=None,
                dual_control_now=BASE_NOW + timedelta(seconds=20),
            )
            # Local Attacker [P1]: even when outbox.claimed_epoch pins an EXPIRED older
            # grant dc_old, a subsequent unexpired renewal dc_new consumed on Beat 1
            # MUST win on Beat 2 (dual_control_request_id=None)!
            dc_old = dc.initiate_over_cap_send(
                app_t7, tenant_id=T7, notice_id=n_hold, recipient_count=100,
                artifact_hash=h_hold, first_actor_ref="r3-dean",
                reason="PG18 expired pinned grant witness", ttl_seconds=10,
                now=BASE_NOW - timedelta(seconds=300), zone=None,
            )
            dc.countersign_dual_control(
                app_t7, tenant_id=T7, request_id=dc_old.request_id,
                expected_commitment=dc_old.action_commitment,
                second_actor_ref="r3-provost", reason="PG18 expired grant co-sign",
                now=BASE_NOW - timedelta(seconds=295),
            )
            dc.authorize_over_cap_send(
                app_t7, tenant_id=T7, request_id=dc_old.request_id,
                notice_id=n_hold, recipient_count=100, artifact_hash=h_hold,
                executed_by_ref="dispatch-fence",
                now=BASE_NOW - timedelta(seconds=294), consume=True,
            )
            with self.admin.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T7,))
                cur.execute(
                    "UPDATE spine.outbox SET claimed_epoch = "
                    "jsonb_build_object('policy_cap', jsonb_build_object('cap', 150, 'dual_control_request_id', %s::text)) "
                    "WHERE tenant_id = %s AND outbox_id = %s",
                    (dc_old.request_id, T7, o_hold),
                )
            # dc_old is expired at BASE_NOW + 25s, dc_hold is unexpired -> Beat 2 MUST pick dc_hold!
            verify_hold_epoch(
                self.admin, tenant_id=T7, notice_id=n_hold,
                dual_control_request_id=None,
                dual_control_now=BASE_NOW + timedelta(seconds=25),
            )
            # ── Side-Kick R3 [P2-3]: Longer-TTL grant with deactivated signer vs fresh shorter-TTL renewal ──
            # dc_long has 24h TTL (86400s), consumed by r3-dean + r3-provost, pinned in outbox.
            dc_long = dc.initiate_over_cap_send(
                app_t7, tenant_id=T7, notice_id=n_hold, recipient_count=100,
                artifact_hash=h_hold, first_actor_ref="r3-dean",
                reason="PG18 P2-3 long 24h grant before signer deactivation", ttl_seconds=86400,
                now=BASE_NOW + timedelta(seconds=26), zone=None,
            )
            dc.countersign_dual_control(
                app_t7, tenant_id=T7, request_id=dc_long.request_id,
                expected_commitment=dc_long.action_commitment,
                second_actor_ref="r3-provost", reason="PG18 P2-3 long grant co-sign",
                now=BASE_NOW + timedelta(seconds=27),
            )
            dc.authorize_over_cap_send(
                app_t7, tenant_id=T7, request_id=dc_long.request_id,
                notice_id=n_hold, recipient_count=100, artifact_hash=h_hold,
                executed_by_ref="dispatch-fence",
                now=BASE_NOW + timedelta(seconds=28), consume=True,
            )
            with self.admin.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T7,))
                cur.execute(
                    "UPDATE spine.outbox SET claimed_epoch = "
                    "jsonb_build_object('policy_cap', jsonb_build_object('cap', 150, 'dual_control_request_id', %s::text)) "
                    "WHERE tenant_id = %s AND outbox_id = %s",
                    (dc_long.request_id, T7, o_hold),
                )
                # Deactivate r3-provost while dc_long still has ~24h before expires_at!
                cur.execute(
                    "UPDATE spine.operators SET active = false "
                    "WHERE tenant_id = %s AND handle = 'r3-provost'",
                    (T7,),
                )
            try:
                # Fresh 10m (600s) renewal dc_short by r3-dean + r3-counsel (expires_at << dc_long.expires_at!)
                dc_short = dc.initiate_over_cap_send(
                    app_t7, tenant_id=T7, notice_id=n_hold, recipient_count=100,
                    artifact_hash=h_hold, first_actor_ref="r3-dean",
                    reason="PG18 P2-3 short 10m renewal after provost deactivation", ttl_seconds=600,
                    now=BASE_NOW + timedelta(seconds=30), zone=None,
                )
                dc.countersign_dual_control(
                    app_t7, tenant_id=T7, request_id=dc_short.request_id,
                    expected_commitment=dc_short.action_commitment,
                    second_actor_ref="r3-counsel", reason="PG18 P2-3 short renewal co-sign",
                    now=BASE_NOW + timedelta(seconds=32),
                )
                # Beat 1: consumes fresh 10m renewal dc_short
                verify_hold_epoch(
                    self.admin, tenant_id=T7, notice_id=n_hold,
                    dual_control_request_id=dc_short.request_id,
                    dual_control_now=BASE_NOW + timedelta(seconds=35),
                )
                # Beat 2 (dual_control_request_id=None): MUST recover via dc_short despite longer-TTL deactivated dc_long!
                verify_hold_epoch(
                    self.admin, tenant_id=T7, notice_id=n_hold,
                    dual_control_request_id=None,
                    dual_control_now=BASE_NOW + timedelta(seconds=40),
                )
                # Local Attacker [P2]: When newer dc_short's active signer loses its `approver` role,
                # two-phase verification locks all candidate operators BEFORE locking operator_roles
                # and recovers cleanly via dc_long without lock-order inversion!
                with self.admin.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T7,))
                    cur.execute(
                        "UPDATE spine.operators SET active = true "
                        "WHERE tenant_id = %s AND handle IN ('r3-provost', 'r3-counsel')",
                        (T7,),
                    )
                    cur.execute(
                        "DELETE FROM spine.operator_roles "
                        "WHERE tenant_id = %s AND handle = 'r3-counsel' AND role = 'approver'",
                        (T7,),
                    )
                verify_hold_epoch(
                    self.admin, tenant_id=T7, notice_id=n_hold,
                    dual_control_request_id=None,
                    dual_control_now=BASE_NOW + timedelta(seconds=42),
                )
                with self.admin.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T7,))
                    cur.execute(
                        "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) "
                        "VALUES (%s, 'r3-counsel', 'approver', NULL, 'test:dc-r3') "
                        "ON CONFLICT DO NOTHING",
                        (T7,),
                    )
                # Reverse fallback: re-activate r3-provost & deactivate r3-counsel -> Beat 2 skips deactivated dc_short and recovers via dc_long!
                with self.admin.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T7,))
                    cur.execute(
                        "UPDATE spine.operators SET active = true WHERE tenant_id = %s AND handle = 'r3-provost'",
                        (T7,),
                    )
                    cur.execute(
                        "UPDATE spine.operators SET active = false WHERE tenant_id = %s AND handle = 'r3-counsel'",
                        (T7,),
                    )
                verify_hold_epoch(
                    self.admin, tenant_id=T7, notice_id=n_hold,
                    dual_control_request_id=None,
                    dual_control_now=BASE_NOW + timedelta(seconds=45),
                )
                # Explicit deactivated dc_short MUST STILL fail closed!
                with self.assertRaises(EpochStale):
                    verify_hold_epoch(
                        self.admin, tenant_id=T7, notice_id=n_hold,
                        dual_control_request_id=dc_short.request_id,
                        dual_control_now=BASE_NOW + timedelta(seconds=46),
                    )
                # When ALL candidate grants have a deactivated signer, Beat 2 MUST fail closed!
                with self.admin.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T7,))
                    cur.execute(
                        "UPDATE spine.operators SET active = false WHERE tenant_id = %s AND handle = 'r3-provost'",
                        (T7,),
                    )
                with self.assertRaises(EpochStale):
                    verify_hold_epoch(
                        self.admin, tenant_id=T7, notice_id=n_hold,
                        dual_control_request_id=None,
                        dual_control_now=BASE_NOW + timedelta(seconds=50),
                    )
            finally:
                with self.admin.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T7,))
                    cur.execute(
                        "UPDATE spine.operators SET active = true "
                        "WHERE tenant_id = %s AND handle IN ('r3-provost', 'r3-counsel')",
                        (T7,),
                    )
                    cur.execute(
                        "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) "
                        "VALUES (%s, 'r3-counsel', 'approver', NULL, 'test:dc-r3') "
                        "ON CONFLICT DO NOTHING",
                        (T7,),
                    )
            # Non-poisoning: fresh 60-person single-sig notice succeeds (80 + 60 = 140 <= 150,
            # because n_hold's 100 dispatched rows are EXEMPT via consumed over_cap_send grant!)
            n_60, _o_60, _h_60 = _make_t7_notice("space-r3-60a", "P1-2 non-poison 60")
            with self.admin.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T7,))
                dec_60, _ = check_windowed_aggregate_cap(
                    cur, tenant_id=T7, notice_id=n_60, cap=150, window_seconds=86400,
                    include_live_claims=True,
                )
            self.assertTrue(
                dec_60.allowed,
                f"Hold-thaw DC notice poisoned 24h rolling window: {dec_60}",
            )
            self.assertEqual(dec_60.prior_distinct, 80)

            # ── [P2-5]: Freeze-lift rejects invisible blank fillers & release_deferred uppercase UUID keys ──
            frz_r3 = freeze_mod.initiate_tenant_freeze_change(
                app_t7, tenant_id=T7, frozen=False, first_actor_ref="r3-dean",
                reason="PG18 P2-5 freeze lift blank test", ttl_seconds=600, now=BASE_NOW,
            )
            dc.countersign_dual_control(
                app_t7, tenant_id=T7, request_id=frz_r3.request_id,
                expected_commitment=frz_r3.action_commitment,
                second_actor_ref="r3-provost", reason="PG18 P2-5 co-sign lift",
                now=BASE_NOW + timedelta(seconds=5),
            )
            freeze_mod.set_freeze(
                app_t7, actor_ref="r3-dean", reason="PG18 P2-5 throw freeze",
                frozen=True, tenant_id=T7,
            )
            try:
                for filler in ("\U00013441", "\u2800", "\u3164"):
                    with self.assertRaises(ValueError):
                        freeze_mod.lift_tenant_freeze(
                            app_t7, tenant_id=T7, request_id=frz_r3.request_id,
                            actor_ref="r3-dean", reason=filler,
                            now=BASE_NOW + timedelta(seconds=10),
                        )
            finally:
                freeze_mod.set_freeze(
                    app_t7, actor_ref="r3-dean", reason="PG18 P2-5 cleanup lift",
                    frozen=False, tenant_id=T7,
                )

            # Local Attacker [P2]: split-witness invisible pairs refused on set_freeze
            for split_bad in ("\u00ad\U00013441", "\ue000\u2800", "\u00ad\u3164"):
                with self.assertRaisesRegex(ValueError, "never anonymous"):
                    freeze_mod.set_freeze(
                        app_t7, actor_ref="r3-dean", reason=split_bad,
                        frozen=True, tenant_id=T7,
                    )

            # release_deferred with uppercase UUID key in dual_control_request_ids
            n_u, _o_u, h_u = _make_t7_notice("space-r3-160u", "P2-5 uppercase key 160")
            dc_u = dc.initiate_over_cap_send(
                app_t7, tenant_id=T7, notice_id=n_u, recipient_count=160,
                artifact_hash=h_u, first_actor_ref="r3-dean",
                reason="PG18 P2-5 uppercase key hold release", ttl_seconds=600,
                now=BASE_NOW, zone=None,
            )
            dc.countersign_dual_control(
                app_t7, tenant_id=T7, request_id=dc_u.request_id,
                expected_commitment=dc_u.action_commitment,
                second_actor_ref="r3-provost", reason="PG18 P2-5 uppercase key co-sign",
                now=BASE_NOW + timedelta(seconds=5),
            )
            with self.admin.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T7,))
                cur.execute(
                    "UPDATE spine.notices SET state = 'notice_active', "
                    "expiry = now() + interval '7 days' "
                    "WHERE tenant_id = %s AND notice_id = %s",
                    (T7, n_u),
                )
                cur.execute(
                    "INSERT INTO spine.delivery_projections "
                    "(tenant_id, notice_id, recipient_ref, channel, state, endpoint, "
                    " deferred_until) VALUES "
                    "(%s, %s, 'r3-u160-000', 'sms', 'queued', '+12125550199', "
                    " now() - interval '1 minute')",
                    (T7, n_u),
                )

            class _R3Adapter:
                wire = "fake"
                def __init__(self):
                    self.sent: list[str] = []
                def send(self, *, endpoint, body, client_ref):
                    self.sent.append(endpoint)
                    return f"SM-{client_ref[:8]}"

            adapter = _R3Adapter()
            rel_out = release_deferred(
                self.admin,
                tenant_id=T7,
                adapter=adapter,
                dual_control_request_ids={n_u.upper(): dc_u.request_id.upper()},
                dual_control_now=BASE_NOW + timedelta(seconds=10),
            )
            u_entry = [r for r in rel_out if r.get("notice_id") == n_u]
            self.assertEqual(len(u_entry), 1, f"release_deferred output: {rel_out}")
            self.assertNotIn("epoch_refused", u_entry[0], f"uppercase UUID key dropped: {u_entry[0]}")
            with self.admin.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T7,))
                cur.execute(
                    "SELECT state FROM spine.dual_control_requests WHERE request_id = %s",
                    (dc_u.request_id,),
                )
                self.assertEqual(cur.fetchone()[0], "consumed")

            # ── Local Attacker [P1]: resume_send & release_deferred forward dual_control_now
            #    even when dual_control_request_id is None (Beat 2 auto-resolution) ──
            # Create a consumed over-cap grant that is UNEXPIRED under live clock_timestamp()
            # (db_now + 590s) but EXPIRED under explicit dual_control_now (db_now + 700s):
            # if dual_control_now were dropped, live PG18 would fail open and send!
            n_p1, _o_p1, h_p1 = _make_t7_notice("space-r3-160u", "P1 Beat-2 clock 160")
            with self.admin.cursor() as cur:
                cur.execute("SELECT clock_timestamp()")
                db_now = cur.fetchone()[0]
            dc_p1 = dc.initiate_over_cap_send(
                app_t7, tenant_id=T7, notice_id=n_p1, recipient_count=160,
                artifact_hash=h_p1, first_actor_ref="r3-dean",
                reason="PG18 P1 Beat-2 dual_control_now witness", ttl_seconds=600,
                now=db_now - timedelta(seconds=10), zone=None,
            )
            dc.countersign_dual_control(
                app_t7, tenant_id=T7, request_id=dc_p1.request_id,
                expected_commitment=dc_p1.action_commitment,
                second_actor_ref="r3-provost", reason="PG18 P1 Beat-2 co-sign",
                now=db_now - timedelta(seconds=5),
            )
            dc.authorize_over_cap_send(
                app_t7, tenant_id=T7, request_id=dc_p1.request_id,
                notice_id=n_p1, recipient_count=160, artifact_hash=h_p1,
                executed_by_ref="dispatch-fence",
                now=db_now - timedelta(seconds=2), consume=True,
            )
            with self.admin.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T7,))
                cur.execute(
                    "UPDATE spine.notices SET state = 'dispatching', "
                    "expiry = now() + interval '7 days' "
                    "WHERE tenant_id = %s AND notice_id = %s",
                    (T7, n_p1),
                )
                cur.execute(
                    "INSERT INTO spine.delivery_projections "
                    "(tenant_id, notice_id, recipient_ref, channel, state, endpoint, "
                    " deferred_until) VALUES "
                    "(%s, %s, 'r3-u160-001', 'sms', 'queued', '+12125550198', "
                    " now() - interval '1 minute')",
                    (T7, n_p1),
                )
            expired_clock = db_now + timedelta(seconds=700)
            adapter_p1 = _R3Adapter()
            with self.assertRaises(EpochStale):
                resume_send(
                    self.admin,
                    tenant_id=T7,
                    notice_id=n_p1,
                    adapter=adapter_p1,
                    dual_control_request_id=None,
                    dual_control_now=expired_clock,
                )
            self.assertEqual(
                adapter_p1.sent, [],
                "resume_send dropped dual_control_now on Beat 2 and failed open!",
            )
            rel_p1 = release_deferred(
                self.admin,
                tenant_id=T7,
                adapter=adapter_p1,
                dual_control_request_id=None,
                dual_control_now=expired_clock,
            )
            p1_entry = [r for r in rel_p1 if r.get("notice_id") == n_p1]
            self.assertEqual(len(p1_entry), 1, f"release_deferred P1 output: {rel_p1}")
            self.assertIn(
                "epoch_refused", p1_entry[0],
                f"release_deferred dropped dual_control_now on Beat 2 and failed open: {p1_entry[0]}",
            )
            self.assertEqual(adapter_p1.sent, [])
            # Positive control: unexpired explicit dual_control_now succeeds on Beat 2
            # (does not raise EpochStale and activates n_p1 from 'dispatching' -> 'notice_active')
            resumed_p1 = resume_send(
                self.admin,
                tenant_id=T7,
                notice_id=n_p1,
                adapter=adapter_p1,
                dual_control_request_id=None,
                dual_control_now=db_now + timedelta(seconds=5),
            )
            self.assertEqual(resumed_p1.get("notice_id"), n_p1, f"unexpected resume_send result: {resumed_p1}")
            with self.admin.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T7,))
                cur.execute(
                    "SELECT state FROM spine.notices WHERE tenant_id = %s AND notice_id = %s",
                    (T7, n_p1),
                )
                self.assertEqual(cur.fetchone()[0], "notice_active")

            # ── Side-Kick R1 [P1-1]: countersign_dual_control initial + retry on capability grant ──
            cap_p11 = dc.initiate_privileged_capability_grant(
                app_t7, tenant_id=T7, grantee_ref="r3-grantee", capability_name="approver",
                zone=None, first_actor_ref="r3-dean", reason="PG18 SK-R1 P1-1 cap grant",
                ttl_seconds=600, now=BASE_NOW,
            )
            cs_p11 = dc.countersign_dual_control(
                app_t7, tenant_id=T7, request_id=cap_p11.request_id,
                expected_commitment=cap_p11.action_commitment,
                second_actor_ref="r3-provost", reason="PG18 SK-R1 P1-1 initial co-sign",
                now=BASE_NOW + timedelta(seconds=5),
            )
            self.assertEqual(cs_p11.state, "countersigned")
            cs_p11_retry = dc.countersign_dual_control(
                app_t7, tenant_id=T7, request_id=cap_p11.request_id,
                expected_commitment=cap_p11.action_commitment,
                second_actor_ref="r3-provost", reason="PG18 SK-R1 P1-1 retry co-sign",
                now=BASE_NOW + timedelta(seconds=10),
            )
            self.assertEqual(cs_p11_retry.state, "countersigned")

            # ── Side-Kick R1 [P1-3]: spine_app blocked from policy:global_send_freeze in BOTH API and 0157 trigger ──
            with self.assertRaises(PermissionError):
                dc.initiate_dual_control(
                    app_t7, tenant_id=T7, power_kind=dc.POWER_OVER_CAP_SEND,
                    target_ref="policy:global_send_freeze",
                    action_payload={"policy_key": "global_send_freeze", "frozen": False},
                    first_actor_ref="r3-dean", reason="PG18 spine_app direct API bypass",
                    ttl_seconds=600, now=BASE_NOW, zone=None,
                )
            with self.assertRaises(PermissionError):
                dc.initiate_dual_control(
                    app_t7, tenant_id=T7, power_kind=dc.POWER_OVER_CAP_SEND,
                    target_ref="policy:decoy",
                    action_payload={"policy_key": "global_send_freeze", "frozen": False},
                    first_actor_ref="r3-dean", reason="PG18 spine_app policy_key bypass",
                    ttl_seconds=600, now=BASE_NOW, zone=None,
                )
            with self.admin.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T7,))
                cur.execute(
                    "SELECT operator_id::text FROM spine.operators "
                    "WHERE tenant_id = %s AND handle = 'r3-dean'",
                    (T7,),
                )
                r3_dean_id = cur.fetchone()[0]
                cur.execute(
                    "SELECT operator_id::text FROM spine.operators "
                    "WHERE tenant_id = %s AND handle = 'r3-provost'",
                    (T7,),
                )
                r3_provost_id = cur.fetchone()[0]
            # Direct raw SQL INSERT under spine_app MUST fail with InsufficientPrivilege from 0157 trigger!
            for raw_target, raw_payload in (
                ("policy:global_send_freeze", '{"policy_key":"global_send_freeze","frozen":false}'),
                ("policy:decoy", '{"policy_key":"global_send_freeze","frozen":false}'),
            ):
                with self.assertRaises(psycopg.errors.InsufficientPrivilege):
                    with app_t7.cursor() as cur:
                        cur.execute(
                            "INSERT INTO spine.dual_control_requests ("
                            "tenant_id, power_kind, target_ref, action_commitment, action_payload, "
                            "zone, state, first_actor_ref, first_operator_id, reason, created_at, "
                            "ttl_seconds, expires_at) VALUES ("
                            "%s, 'over_cap_send', %s, %s, %s::jsonb, NULL, 'pending', "
                            "'r3-dean', %s, 'Raw SQL bypass probe', %s, 600, %s)",
                            (
                                T7, raw_target, HASH_A, raw_payload,
                                r3_dean_id, BASE_NOW, BASE_NOW + timedelta(seconds=600),
                            ),
                        )
            # Platform superuser initiates global_send_freeze; spine_app CANNOT countersign (API or raw UPDATE) or consume!
            with self.admin.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T7,))
            gf_req = freeze_mod.initiate_global_freeze_change(
                self.admin, tenant_id=T7, frozen=False, first_actor_ref="r3-dean",
                reason="PG18 SK-R1 P1-3 platform-owned global freeze request",
                ttl_seconds=600, now=BASE_NOW,
            )
            with self.assertRaises(PermissionError):
                dc.countersign_dual_control(
                    app_t7, tenant_id=T7, request_id=gf_req.request_id,
                    expected_commitment=gf_req.action_commitment,
                    second_actor_ref="r3-provost", reason="spine_app countersign bypass",
                    now=BASE_NOW + timedelta(seconds=5),
                )
            with self.assertRaises(psycopg.errors.InsufficientPrivilege):
                with app_t7.cursor() as cur:
                    cur.execute(
                        "UPDATE spine.dual_control_requests SET state = 'countersigned', "
                        "second_actor_ref = 'r3-provost', second_operator_id = %s, "
                        "second_reason = 'Raw SQL UPDATE bypass', countersigned_at = %s "
                        "WHERE tenant_id = %s AND request_id = %s",
                        (r3_provost_id, BASE_NOW + timedelta(seconds=5), T7, gf_req.request_id),
                    )
            dc.countersign_dual_control(
                self.admin, tenant_id=T7, request_id=gf_req.request_id,
                expected_commitment=gf_req.action_commitment,
                second_actor_ref="r3-provost", reason="Platform superuser co-sign",
                now=BASE_NOW + timedelta(seconds=5),
            )
            with self.assertRaises(PermissionError):
                dc.consume_dual_control(
                    app_t7, tenant_id=T7, request_id=gf_req.request_id,
                    power_kind=dc.POWER_OVER_CAP_SEND,
                    target_ref="policy:global_send_freeze",
                    action_payload={"policy_key": "global_send_freeze", "frozen": False},
                    executed_by_ref="r3-dean", now=BASE_NOW + timedelta(seconds=10), zone=None,
                )

            # ── Side-Kick R1 [P1-2]: singular dual_control_request_id isolation + sticky #655 hold ──
            n_sib_a, _o_sib_a, h_sib_a = _make_t7_notice("space-r3-160u", "SK-R1 P1-2 sib A")
            n_sib_b, _o_sib_b, h_sib_b = _make_t7_notice("space-r3-160u", "SK-R1 P1-2 sib B")
            dc_sib_a = dc.initiate_over_cap_send(
                app_t7, tenant_id=T7, notice_id=n_sib_a, recipient_count=160,
                artifact_hash=h_sib_a, first_actor_ref="r3-dean",
                reason="PG18 P1-2 sib A grant", ttl_seconds=600, now=db_now - timedelta(seconds=10), zone=None,
            )
            dc.countersign_dual_control(
                app_t7, tenant_id=T7, request_id=dc_sib_a.request_id,
                expected_commitment=dc_sib_a.action_commitment,
                second_actor_ref="r3-provost", reason="PG18 P1-2 sib A co-sign",
                now=db_now - timedelta(seconds=5),
            )
            dc_sib_b = dc.initiate_over_cap_send(
                app_t7, tenant_id=T7, notice_id=n_sib_b, recipient_count=160,
                artifact_hash=h_sib_b, first_actor_ref="r3-dean",
                reason="PG18 P1-2 sib B consumed grant", ttl_seconds=600, now=db_now - timedelta(seconds=10), zone=None,
            )
            dc.countersign_dual_control(
                app_t7, tenant_id=T7, request_id=dc_sib_b.request_id,
                expected_commitment=dc_sib_b.action_commitment,
                second_actor_ref="r3-provost", reason="PG18 P1-2 sib B co-sign",
                now=db_now - timedelta(seconds=5),
            )
            dc.authorize_over_cap_send(
                app_t7, tenant_id=T7, request_id=dc_sib_b.request_id,
                notice_id=n_sib_b, recipient_count=160, artifact_hash=h_sib_b,
                executed_by_ref="dispatch-fence", now=db_now - timedelta(seconds=2), consume=True,
            )
            with self.admin.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T7,))
                for nid_s, mref, ph in (
                    (n_sib_a, "r3-u160-002", "+12125550197"),
                    (n_sib_b, "r3-u160-003", "+12125550196"),
                ):
                    cur.execute(
                        "UPDATE spine.notices SET state = 'notice_active', "
                        "expiry = now() + interval '7 days' "
                        "WHERE tenant_id = %s AND notice_id = %s",
                        (T7, nid_s),
                    )
                    cur.execute(
                        "INSERT INTO spine.delivery_projections "
                        "(tenant_id, notice_id, recipient_ref, channel, state, endpoint, deferred_until) "
                        "VALUES (%s, %s, %s, 'sms', 'queued', %s, now() - interval '1 minute')",
                        (T7, nid_s, mref, ph),
                    )
            # Passing BOTH singular & mapping raises ValueError
            with self.assertRaises(ValueError):
                release_deferred(
                    self.admin, tenant_id=T7, adapter=_R3Adapter(),
                    dual_control_request_id=dc_sib_a.request_id,
                    dual_control_request_ids={n_sib_a: dc_sib_a.request_id},
                )
            # Singular dc_sib_a applies ONLY to n_sib_a; sibling n_sib_b auto-resolves dc_sib_b cleanly!
            rel_sib = release_deferred(
                self.admin, tenant_id=T7, adapter=_R3Adapter(),
                dual_control_request_id=dc_sib_a.request_id,
                dual_control_now=db_now + timedelta(seconds=5),
            )
            rel_by_nid = {r["notice_id"]: r for r in rel_sib}
            self.assertIn(n_sib_a, rel_by_nid)
            self.assertIn(n_sib_b, rel_by_nid)
            self.assertNotIn("epoch_refused", rel_by_nid[n_sib_a], f"n_sib_a refused: {rel_by_nid[n_sib_a]}")
            self.assertNotIn("epoch_refused", rel_by_nid[n_sib_b], f"n_sib_b clobbered by dc_sib_a: {rel_by_nid[n_sib_b]}")

            # Rolling-window breach on under-per-send-cap notice (100 <= 150, 80+100=180 > 150)
            # passed a mismatched DC grant MUST still stamp #655 sticky aggregate_cap_hold!
            n_sticky, o_sticky, _h_sticky = _make_t7_notice("space-r3-100a", "SK-R1 P1-2 sticky hold 100")
            with self.admin.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T7,))
                old_sticky_ts = (datetime.now(timezone.utc) - timedelta(hours=30)).isoformat()
                cur.execute(
                    "UPDATE spine.outbox SET state = 'executed', "
                    "payload_ref = payload_ref || jsonb_build_object('dispatched_at', %s::text), "
                    "claimed_at = now() - interval '30 hours', "
                    "claimed_epoch = '{\"policy_cap\":{\"cap\":150}}'::jsonb "
                    "WHERE tenant_id = %s AND outbox_id = %s",
                    (old_sticky_ts, T7, o_sticky),
                )
                cur.execute(
                    "UPDATE spine.notices SET state = 'notice_active', "
                    "expiry = now() + interval '7 days' "
                    "WHERE tenant_id = %s AND notice_id = %s",
                    (T7, n_sticky),
                )
                sticky_prefix = "+1212" + "55501"
                for i in range(100):
                    cur.execute(
                        "INSERT INTO spine.delivery_projections "
                        "(tenant_id, notice_id, recipient_ref, channel, state, endpoint, deferred_until) "
                        "VALUES (%s, %s, %s, 'sms', 'queued', %s, now() - interval '5 minutes')",
                        (T7, n_sticky, f"r3-a100-{i:03d}", f"{sticky_prefix}{i % 100:02d}"),
                    )
            with self.assertRaises(EpochStale):
                verify_hold_epoch(
                    self.admin, tenant_id=T7, notice_id=n_sticky,
                    dual_control_request_id=dc_sib_a.request_id,  # mismatched grant!
                    dual_control_now=db_now + timedelta(seconds=10),
                )
            with self.admin.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T7,))
                cur.execute(
                    "SELECT payload_ref ? 'aggregate_cap_hold' FROM spine.outbox "
                    "WHERE tenant_id = %s AND outbox_id = %s",
                    (T7, o_sticky),
                )
                self.assertTrue(
                    cur.fetchone()[0],
                    "verify_hold_epoch skipped #655 sticky aggregate_cap_hold when mismatched DC failed!",
                )

            # ── Side-Kick R1 [P1-4] & [P2-5]: naive dual_control_now + freeze boundary guards ──
            with self.assertRaises(ValueError) as naive_ctx:
                verify_hold_epoch(
                    self.admin, tenant_id=T7, notice_id=n_sib_b,
                    dual_control_request_id=None,
                    dual_control_now=datetime(2026, 12, 7, 12, 0, 0),  # naive!
                )
            self.assertNotIsInstance(naive_ctx.exception, EpochStale)
            with self.assertRaises(ValueError):
                freeze_mod.lift_tenant_freeze(
                    app_t7, tenant_id=T7, request_id=dc_sib_a.request_id,
                    actor_ref=123, reason="non-str actor", now=BASE_NOW,  # type: ignore[arg-type]
                )
            with self.assertRaises(ValueError):
                freeze_mod.set_freeze(
                    app_t7, actor_ref="r3-dean", reason="mismatched dc tenant",
                    frozen=False, tenant_id=T7,
                    dual_control_request_id=dc_sib_a.request_id,
                    dual_control_tenant_id=T1, dual_control_now=BASE_NOW,
                )
            with self.assertRaises(ValueError):
                dc.validate_tenant_id(f"urn:uuid:{T7}")

            # ── Side-Kick R2 / R3 FINAL [P1-1]: claim_for_send Path A & Path B stamp sticky #655 hold ──
            # n_sib (80 recipients) is already executed inside the 24h window; space-r3-100a (100 <= 150)
            # breaches rolling window (80 + 100 = 180 > 150).
            from unittest import mock as _mock
            from packages.spine.notify import dispatch as _dispatch_mod
            from packages.spine.notify.aggregate_cap import AggregateCapDecision as _AggDec
            from packages.spine.notify.send import run_send

            # Path A: mismatched DC grant fails in initial current_epoch -> stamps sticky hold + raises EpochStale
            n_r3_p1a, o_r3_p1a, _h_r3_p1a = _make_t7_notice("space-r3-100a", "SK-R2 P1-1 Path A 100")
            with self.assertRaises(EpochStale) as p1a_ctx:
                claim_for_send(
                    self.admin, tenant_id=T7, outbox_id=o_r3_p1a,
                    claimant="w-sk-r2-p1a", lease_seconds=60,
                    dual_control_request_id=dc_sib_a.request_id,  # mismatched grant!
                    dual_control_now=db_now + timedelta(seconds=10),
                )
            self.assertNotIsInstance(p1a_ctx.exception, AggregateCapExceeded)
            with self.admin.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T7,))
                cur.execute(
                    "SELECT payload_ref->'aggregate_cap_hold'->>'held' FROM spine.outbox "
                    "WHERE tenant_id = %s AND outbox_id = %s",
                    (T7, o_r3_p1a),
                )
                self.assertEqual(
                    cur.fetchone()[0], "true",
                    "claim_for_send Path A skipped #655 sticky aggregate_cap_hold on EpochStale!",
                )
            # Once the 24h window slides past n_sib, single-sig claim MUST remain blocked by sticky hold!
            with self.assertRaises(AggregateCapExceeded):
                claim_for_send(
                    self.admin, tenant_id=T7, outbox_id=o_r3_p1a,
                    claimant="w-sk-r2-p1a-after", lease_seconds=60,
                    window_clock=datetime.now(timezone.utc) + timedelta(hours=30),
                )

            # Path B: unlocked current_epoch allows, locked tx hits rolling breach -> need_dc_pin=True ->
            # current_epoch(..., _pin_dual_control=True) fails on bogus DC -> stamps sticky hold + raises EpochStale
            n_r3_p1b, o_r3_p1b, _h_r3_p1b = _make_t7_notice("space-r3-100a", "SK-R2 P1-1 Path B 100")
            _orig_check_cap = _dispatch_mod.check_windowed_aggregate_cap
            _p1b_calls = {"n": 0}

            def _p1b_race_check(cur, **kw):
                _p1b_calls["n"] += 1
                if _p1b_calls["n"] == 1:
                    return (
                        _AggDec(
                            allowed=True, held_prior=False, cap=150, window_seconds=86400,
                            prior_distinct=0, candidate_distinct=100, combined_distinct=100,
                            in_flight_distinct=0,
                        ),
                        datetime.now(timezone.utc),
                    )
                return _orig_check_cap(cur, **kw)

            with _mock.patch.object(_dispatch_mod, "check_windowed_aggregate_cap", side_effect=_p1b_race_check):
                with self.assertRaises(EpochStale) as p1b_ctx:
                    claim_for_send(
                        self.admin, tenant_id=T7, outbox_id=o_r3_p1b,
                        claimant="w-sk-r2-p1b", lease_seconds=60,
                        dual_control_request_id="00000000-0000-4000-8000-00000000dead",  # bogus grant!
                        dual_control_now=db_now + timedelta(seconds=10),
                    )
            self.assertNotIsInstance(p1b_ctx.exception, AggregateCapExceeded)
            self.assertGreaterEqual(_p1b_calls["n"], 3)
            with self.admin.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T7,))
                cur.execute(
                    "SELECT payload_ref->'aggregate_cap_hold'->>'held' FROM spine.outbox "
                    "WHERE tenant_id = %s AND outbox_id = %s",
                    (T7, o_r3_p1b),
                )
                self.assertEqual(
                    cur.fetchone()[0], "true",
                    "claim_for_send Path B skipped #655 sticky aggregate_cap_hold on EpochStale!",
                )
            with self.assertRaises(AggregateCapExceeded):
                claim_for_send(
                    self.admin, tenant_id=T7, outbox_id=o_r3_p1b,
                    claimant="w-sk-r2-p1b-after", lease_seconds=60,
                    window_clock=datetime.now(timezone.utc) + timedelta(hours=30),
                )

            # Local Attacker delta [P1-1]: active send freeze or expired notice + VALID
            # over_cap_send grant on rolling-window breach MUST raise plain EpochStale and
            # leave outbox.payload_ref->'aggregate_cap_hold' IS NULL (never permanently bricked!).
            n_r3_frz, o_r3_frz, h_r3_frz = _make_t7_notice("space-r3-100a", "SK-R3 delta freeze 100")
            dc_frz = dc.initiate_over_cap_send(
                app_t7, tenant_id=T7, notice_id=n_r3_frz, recipient_count=100,
                artifact_hash=h_r3_frz, first_actor_ref="r3-dean",
                reason="PG18 SK-R3 delta valid grant during temp freeze", ttl_seconds=600,
                now=db_now - timedelta(seconds=10), zone=None,
            )
            dc.countersign_dual_control(
                app_t7, tenant_id=T7, request_id=dc_frz.request_id,
                expected_commitment=dc_frz.action_commitment,
                second_actor_ref="r3-provost", reason="PG18 SK-R3 delta co-sign",
                now=db_now - timedelta(seconds=5),
            )
            freeze_mod.set_freeze(
                app_t7, actor_ref="r3-dean", reason="PG18 SK-R3 delta temporary freeze",
                frozen=True, tenant_id=T7,
            )
            try:
                with self.assertRaises(EpochStale) as frz_ctx:
                    claim_for_send(
                        self.admin, tenant_id=T7, outbox_id=o_r3_frz,
                        claimant="w-sk-r3-frz", lease_seconds=60,
                        dual_control_request_id=dc_frz.request_id,
                        dual_control_now=db_now + timedelta(seconds=10),
                    )
                self.assertNotIsInstance(frz_ctx.exception, AggregateCapExceeded)
                self.assertNotIsInstance(frz_ctx.exception, _dispatch_mod._DualControlEpochStale)
                with self.admin.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T7,))
                    cur.execute(
                        "SELECT payload_ref->'aggregate_cap_hold' FROM spine.outbox "
                        "WHERE tenant_id = %s AND outbox_id = %s",
                        (T7, o_r3_frz),
                    )
                    self.assertIsNone(
                        cur.fetchone()[0],
                        "Temporary freeze stamped permanent sticky aggregate_cap_hold!",
                    )
            finally:
                freeze_mod.set_freeze(
                    app_t7, actor_ref="r3-dean", reason="PG18 SK-R3 delta lift temporary freeze",
                    frozen=False, tenant_id=T7,
                )
            # Once freeze lifts, the notice claims cleanly with dc_frz pinned!
            ep_after_frz = claim_for_send(
                self.admin, tenant_id=T7, outbox_id=o_r3_frz,
                claimant="w-sk-r3-frz-ok", lease_seconds=60,
                dual_control_request_id=dc_frz.request_id,
                dual_control_now=db_now + timedelta(seconds=15),
            )
            self.assertEqual(ep_after_frz["policy_cap"]["dual_control_request_id"], dc_frz.request_id)

            # Expired notice + valid over_cap_send grant on rolling-window breach MUST NOT stamp hold
            n_r3_exp, o_r3_exp, h_r3_exp = _make_t7_notice("space-r3-100a", "SK-R3 delta expired 100")
            dc_exp = dc.initiate_over_cap_send(
                app_t7, tenant_id=T7, notice_id=n_r3_exp, recipient_count=100,
                artifact_hash=h_r3_exp, first_actor_ref="r3-dean",
                reason="PG18 SK-R3 delta valid grant on expired notice", ttl_seconds=600,
                now=db_now - timedelta(seconds=10), zone=None,
            )
            dc.countersign_dual_control(
                app_t7, tenant_id=T7, request_id=dc_exp.request_id,
                expected_commitment=dc_exp.action_commitment,
                second_actor_ref="r3-provost", reason="PG18 SK-R3 delta expired co-sign",
                now=db_now - timedelta(seconds=5),
            )
            with self.admin.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T7,))
                cur.execute(
                    "UPDATE spine.notices SET expiry = now() - interval '1 minute' "
                    "WHERE tenant_id = %s AND notice_id = %s",
                    (T7, n_r3_exp),
                )
            with self.assertRaises(EpochStale) as exp_ctx:
                claim_for_send(
                    self.admin, tenant_id=T7, outbox_id=o_r3_exp,
                    claimant="w-sk-r3-exp", lease_seconds=60,
                    dual_control_request_id=dc_exp.request_id,
                    dual_control_now=db_now + timedelta(seconds=10),
                )
            self.assertNotIsInstance(exp_ctx.exception, AggregateCapExceeded)
            self.assertNotIsInstance(exp_ctx.exception, _dispatch_mod._DualControlEpochStale)
            with self.admin.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T7,))
                cur.execute(
                    "SELECT payload_ref->'aggregate_cap_hold' FROM spine.outbox "
                    "WHERE tenant_id = %s AND outbox_id = %s",
                    (T7, o_r3_exp),
                )
                self.assertIsNone(
                    cur.fetchone()[0],
                    "Expired notice stamped sticky aggregate_cap_hold!",
                )

            # ── Side-Kick R2 / R3 FINAL [P1-2]: release_deferred len(due)==1 isolation + invalid UUID ──
            # Clear any pre-existing queued rows in T7 (queued -> endpoint_suppressed is lawful in 0144)
            # so len(due) == 1 strictly holds n_len1_b alone.
            with self.admin.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T7,))
                cur.execute(
                    "UPDATE spine.delivery_projections SET state = 'endpoint_suppressed', "
                    "detail = 'test_len1_setup' WHERE tenant_id = %s AND state = 'queued'",
                    (T7,),
                )
            n_len1_b, o_len1_b, h_len1_b = _make_t7_notice("space-r3-160u", "SK-R2 P1-2 len1 B")
            dc_len1_b = dc.initiate_over_cap_send(
                app_t7, tenant_id=T7, notice_id=n_len1_b, recipient_count=160,
                artifact_hash=h_len1_b, first_actor_ref="r3-dean",
                reason="PG18 SK-R2 P1-2 len1 B Beat-2 grant", ttl_seconds=600,
                now=db_now - timedelta(seconds=10), zone=None,
            )
            dc.countersign_dual_control(
                app_t7, tenant_id=T7, request_id=dc_len1_b.request_id,
                expected_commitment=dc_len1_b.action_commitment,
                second_actor_ref="r3-provost", reason="PG18 SK-R2 P1-2 len1 B co-sign",
                now=db_now - timedelta(seconds=5),
            )
            dc.authorize_over_cap_send(
                app_t7, tenant_id=T7, request_id=dc_len1_b.request_id,
                notice_id=n_len1_b, recipient_count=160, artifact_hash=h_len1_b,
                executed_by_ref="dispatch-fence", now=db_now - timedelta(seconds=2), consume=True,
            )
            with self.admin.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T7,))
                cur.execute(
                    "UPDATE spine.notices SET state = 'notice_active', "
                    "expiry = now() + interval '7 days' "
                    "WHERE tenant_id = %s AND notice_id = %s",
                    (T7, n_len1_b),
                )
                cur.execute(
                    "INSERT INTO spine.delivery_projections "
                    "(tenant_id, notice_id, recipient_ref, channel, state, endpoint, deferred_until) "
                    "VALUES (%s, %s, 'r3-u160-004', 'sms', 'queued', '+12125550195', now() - interval '1 minute')",
                    (T7, n_len1_b),
                )
            # Malformed singular dual_control_request_id raises ValueError when len(due) == 1
            with self.assertRaises(ValueError):
                release_deferred(
                    self.admin, tenant_id=T7, adapter=_R3Adapter(),
                    dual_control_request_id="not-a-uuid",
                )
            # Singular dc_sib_a (bound to n_sib_a) MUST NOT clobber sole due notice n_len1_b!
            rel_len1 = release_deferred(
                self.admin, tenant_id=T7, adapter=_R3Adapter(),
                dual_control_request_id=dc_sib_a.request_id,
                dual_control_now=db_now + timedelta(seconds=5),
            )
            self.assertEqual(len(rel_len1), 1, f"expected sole due notice, got {rel_len1}")
            self.assertEqual(rel_len1[0]["notice_id"], n_len1_b)
            self.assertNotIn("epoch_refused", rel_len1[0], f"n_len1_b clobbered by dc_sib_a: {rel_len1[0]}")
            with self.admin.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T7,))
                cur.execute(
                    "SELECT count(*) FROM spine.event_staging "
                    "WHERE tenant_id = %s AND literal = 'delivery.release_refused' "
                    "AND payload->>'notice_id' = %s",
                    (T7, n_len1_b),
                )
                self.assertEqual(cur.fetchone()[0], 0)
                cur.execute(
                    "SELECT payload_ref ? 'aggregate_cap_hold' FROM spine.outbox "
                    "WHERE tenant_id = %s AND outbox_id = %s",
                    (T7, o_len1_b),
                )
                self.assertFalse(cur.fetchone()[0])
            # Now len(due) == 0: malformed singular dual_control_request_id STILL raises ValueError!
            with self.assertRaises(ValueError):
                release_deferred(
                    self.admin, tenant_id=T7, adapter=_R3Adapter(),
                    dual_control_request_id="not-a-uuid",
                )

            # ── Side-Kick R2 / R3 FINAL [P2-3]: pg_catalog.pg_roles shadowing immunity + naive dual_control_now ──
            try:
                with app_t7.cursor() as cur:
                    cur.execute("CREATE TEMP TABLE pg_roles (rolname text, rolsuper boolean)")
                    cur.execute("INSERT INTO pg_roles (rolname, rolsuper) VALUES ('spine_app', true)")
                self.assertFalse(
                    freeze_mod._is_platform_role(app_t7),
                    "freeze._is_platform_role was fooled by pg_temp.pg_roles shadowing!",
                )
                with self.assertRaises(PermissionError):
                    dc.initiate_dual_control(
                        app_t7, tenant_id=T7, power_kind=dc.POWER_OVER_CAP_SEND,
                        target_ref="policy:global_send_freeze",
                        action_payload={"policy_key": "global_send_freeze", "frozen": False},
                        first_actor_ref="r3-dean", reason="PG18 pg_temp.pg_roles shadow probe",
                        ttl_seconds=600, now=BASE_NOW, zone=None,
                    )
            finally:
                with app_t7.cursor() as cur:
                    cur.execute("DROP TABLE IF EXISTS pg_temp.pg_roles")

            naive_dt = datetime(2026, 12, 7, 12, 0, 0)
            with self.assertRaises(ValueError):
                run_send(
                    self.admin, tenant_id=T7, outbox_id=o_len1_b, claimant="w-naive",
                    adapter=_R3Adapter(), dual_control_request_id=None,
                    dual_control_now=naive_dt,
                )
            with self.assertRaises(ValueError):
                resume_send(
                    self.admin, tenant_id=T7, notice_id=n_len1_b,
                    adapter=_R3Adapter(), dual_control_request_id=None,
                    dual_control_now=naive_dt,
                )
            with self.assertRaises(ValueError):
                release_deferred(
                    self.admin, tenant_id=T7, adapter=_R3Adapter(),
                    dual_control_request_id=None, dual_control_now=naive_dt,
                )
        finally:
            app_t7.close()


if __name__ == "__main__":
    unittest.main()
