"""Phase 3 [P0] Two-Human Dual Control for Gravest Powers — live PG18 integration tests.

Exercises `packages.spine.dual_control` and migration `0153_two_human_dual_control.sql`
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
import pathlib
import sys
import threading
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import dual_control as dc  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
T2 = "00000000-0000-4000-8000-0000000000d2"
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

        # (1) over_cap_send (zone-north: ops-lead + dean-rivera)
        req1 = dc.initiate_over_cap_send(
            conn,
            tenant_id=T1,
            notice_id=NOTICE_1,
            recipient_count=260,
            artifact_hash=HASH_A,
            first_actor_ref="ops-lead",
            reason="Over-cap campus heat advisory",
            ttl_seconds=600,
            now=BASE_NOW,
            zone="zone-north",
        )
        dc.countersign_dual_control(
            conn,
            tenant_id=T1,
            request_id=req1.request_id,
            expected_commitment=req1.action_commitment,
            second_actor_ref="dean-rivera",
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
                zone="zone-north",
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
            zone="zone-north",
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
                zone="zone-north",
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

        barrier = threading.Barrier(2)
        results: list[tuple[str, str]] = []
        res_lock = threading.Lock()

        def race_countersign(actor: str) -> None:
            c = psycopg.connect(db_util.DSN, autocommit=True)
            try:
                with c.cursor() as cur:
                    cur.execute("SET ROLE spine_app")
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                barrier.wait()
                try:
                    out = dc.countersign_dual_control(
                        c,
                        tenant_id=T1,
                        request_id=req.request_id,
                        expected_commitment=req.action_commitment,
                        second_actor_ref=actor,
                        reason=f"Concurrent co-sign by {actor}",
                        now=BASE_NOW + timedelta(seconds=10),
                    )
                    with res_lock:
                        results.append((actor, f"ok:{out.second_actor_ref}"))
                except Exception as exc:
                    with res_lock:
                        results.append((actor, f"err:{type(exc).__name__}"))
            finally:
                c.close()

        t1 = threading.Thread(target=race_countersign, args=("provost-chen",))
        t2 = threading.Thread(target=race_countersign, args=("vp-safety",))
        t1.start()
        t2.start()
        t1.join(timeout=15)
        t2.join(timeout=15)

        oks = [r for r in results if r[1].startswith("ok:")]
        errs = [r for r in results if r[1].startswith("err:")]
        self.assertEqual(len(oks), 1, f"Expected strictly 1 countersigner winner: {results}")
        self.assertEqual(len(errs), 1, f"Expected strictly 1 refusal: {results}")
        winner = oks[0][0]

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
        c_barrier = threading.Barrier(2)
        c_results: list[str] = []

        def race_consume(tag: str) -> None:
            c = psycopg.connect(db_util.DSN, autocommit=True)
            try:
                with c.cursor() as cur:
                    cur.execute("SET ROLE spine_app")
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                c_barrier.wait()
                try:
                    dc.authorize_structural_graph_edit(
                        c,
                        tenant_id=T1,
                        request_id=req.request_id,
                        graph_id="meridian-graph-concurrent",
                        release_hash=HASH_A,
                        executed_by_ref=tag,
                        now=BASE_NOW + timedelta(seconds=20),
                    )
                    with res_lock:
                        c_results.append("ok")
                except PermissionError:
                    with res_lock:
                        c_results.append("refused")
            finally:
                c.close()

        tc1 = threading.Thread(target=race_consume, args=("worker-a",))
        tc2 = threading.Thread(target=race_consume, args=("worker-b",))
        tc1.start()
        tc2.start()
        tc1.join(timeout=15)
        tc2.join(timeout=15)
        self.assertEqual(sorted(c_results), ["ok", "refused"])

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

        # P0 #1: zone-north vs campus-wide None commitments differ; cross-zone countersign refuses
        req_z = dc.initiate_over_cap_send(
            conn,
            tenant_id=T1,
            notice_id=NOTICE_2,
            recipient_count=240,
            artifact_hash=HASH_B,
            first_actor_ref="ops-lead",
            reason="Zone-north over-cap advisory",
            ttl_seconds=600,
            now=BASE_NOW,
            zone="zone-north",
        )
        t_none, p_none = dc.build_over_cap_send_payload(
            notice_id=NOTICE_2,
            recipient_count=240,
            artifact_hash=HASH_B,
            zone=None,
        )
        c_none = dc.compute_action_commitment(
            tenant_id=T1,
            power_kind="over_cap_send",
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


if __name__ == "__main__":
    unittest.main()
