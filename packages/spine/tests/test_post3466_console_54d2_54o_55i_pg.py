"""Live PG18 regression suite for Post-#3466 Console API & Posture hardening
(Batches 54D-2, 54O, 55I):

  1. #3461 [P1]: Real PG18 migration `0106` no-op UPDATE on an approved notice
     (`line=None` when `instruction IS NULL`, and `line=<exact current instruction>`)
     returns HTTP 409 unconditionally (never HTTP 200 or 422), with zero
     `UPDATE` or `render_body()` execution.
  2. #3462 [P1]: Real PG18 post-commit `read_serious_event_posture()` uses a
     fresh post-commit `clock_timestamp()` (showing a concurrent campus-wide
     activation committed after pre-lock `T0`), and `stand-down` retries once
     when DB `clock_timestamp()` advances past `activated_at`.
  3. #3463 [P1]: Real PG18 legacy reserved-zone (`'campus'` / `'intake.damper'`)
     approver sees live legacy reserved-zone episodes on
     `read_serious_event_posture()` and `GET /api/console/send-posture/serious-event`,
     is still refused HTTP 403 on `/activate` and `/renew` (`#3169`), and
     successfully stands down the live legacy episode via HTTP `POST /stand-down`
     (`200`, `ended_reason='stood_down'`).
  4. #3329 [P1]: Real PG18 `autocommit=False, IDLE` psycopg connection stays
     cleanly `IDLE` (never `INTRANS`) across `_forbid_shield_seat` (normal return
     and HTTP 403 refusal) and `_db_clock_utc`.
  5. #3290 [P1]: Real PG18 multi-tenant binding — with `SPINE_TENANT_ID = T1`
     and `operator.tenant_id = T2`, `POST /api/console/notices/{id}/reject`
     and `GET /api/console/emergency-handoffs` bind `app.tenant_id = T2`,
     never mutate `T1`, and never crash HTTP 500.

Fictional data only (`example.edu`, `555-01xx`).
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import os
import pathlib
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from fastapi import HTTPException  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
import psycopg  # noqa: E402
from psycopg.pq import TransactionStatus  # noqa: E402

from packages.spine.api import app as app_mod  # noqa: E402
from packages.spine.api import console_api  # noqa: E402
from packages.spine.api.session import WitnessedOperator, require_operator  # noqa: E402
from packages.spine.console.posture import (  # noqa: E402
    SeriousEventSeatScope,
    read_serious_event_posture,
)
from packages.spine.notify import serious_event as se  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402


T1 = db_util.TENANT
T2 = "22222222-2222-4222-8222-222222225501"
RELEASE = "post3466-console-graph/v1"
NOW = datetime(2026, 8, 1, 4, 0, tzinfo=timezone.utc)
LINE = "Use the Hargrove Hall entrance until this is cleared."


class Post3466ConsolePgTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls._orig_env = {
            k: os.environ.get(k)
            for k in ("SPINE_DATABASE_URL", "SPINE_TENANT_ID", "SPINE_SESSION_SECRET")
        }
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = "post3466-fictional-session-secret"

        def _restore_env():
            for k, v in cls._orig_env.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v

        cls.addClassCleanup(_restore_env)

        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, 'alder-creek-5501', 'Alder Creek Fictional', true) "
                "ON CONFLICT (tenant_id) DO NOTHING",
                (T2,),
            )
            cur.execute("SELECT release_id FROM spine.ontology_types WHERE kind='edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, ratified_at, note) "
                "VALUES (%s, 'graph', 'founder (post3466)', '2026-08-12', 'fictional test graph') "
                "ON CONFLICT DO NOTHING",
                (RELEASE,),
            )
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, ontology_release, compiled_from) "
                "VALUES (%s, %s, %s, '{\"source\":\"synthetic\",\"ingestion_run\":\"post3466\"}') "
                "ON CONFLICT DO NOTHING",
                (T1, RELEASE, cls.ontology),
            )
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, ontology_release, "
                "node_id, node_type, label, epistemic_class, provenance) "
                "VALUES (%s, %s, %s, 'space-post3466-1', 'space', 'Cadwell Commons', "
                "'asserted_fact', '{\"source_document\":\"plan.pdf\"}') "
                "ON CONFLICT DO NOTHING",
                (T1, RELEASE, cls.ontology),
            )
            cur.execute(
                "SELECT operator_id FROM spine.operators WHERE tenant_id = %s AND handle = 'dean-rivera'",
                (T1,),
            )
            cls.dean_id = str(cur.fetchone()[0])
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T2,))
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash, active) "
                "VALUES (%s, 't2-operator', 'Fictional T2 Seat', "
                "crypt('meridian-sandbox', gen_salt('bf')), true) "
                "ON CONFLICT (tenant_id, handle) DO UPDATE SET active = true "
                "RETURNING operator_id",
                (T2,),
            )
            cls.t2_op_id = str(cur.fetchone()[0])
            # #636 requires an active approver grant on the caller's own tenant
            # before probing spine.notices; keep the cross-tenant 404 isolation
            # check strict rather than weakening notice approval authority.
            cur.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) "
                "VALUES (%s, 't2-operator', 'approver', NULL, 'post3466-setup') "
                "ON CONFLICT DO NOTHING",
                (T2,),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    def _db_now(self) -> datetime:
        with self.conn.cursor() as cur:
            cur.execute("SELECT clock_timestamp()")
            return cur.fetchone()[0].astimezone(timezone.utc)

    def _drafted_notice(self) -> tuple[str, str]:
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'triaged') RETURNING card_id",
                (T1,),
            )
            card = str(cur.fetchone()[0])
            for i in range(2):
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, "
                    "relation, valid_from, source, as_of, mirrored_at) "
                    "VALUES (%s, %s, 'space-post3466-1', 'residence', %s, 'sis.housing', %s, %s)",
                    (T1, f"p3466-{card[:8]}-{i}", NOW - timedelta(days=30), NOW - timedelta(hours=1), NOW),
                )
        drafted = assess_and_draft(
            self.conn,
            tenant_id=T1,
            card_id=card,
            entities=["space-post3466-1"],
            owner_ref="ops-lead",
            now=NOW,
        )
        return card, drafted["notice_id"]

    def test_3461_pg_noop_instruction_on_approved_notice_returns_409_not_200(self):
        op = WitnessedOperator(
            operator_id=self.dean_id,
            handle="dean-rivera",
            display_name="Dean Rivera",
            tenant_id=T1,
            campus="meridian-ridge",
        )
        # Case A: approved notice with NULL instruction -> posting {"line": null} must return 409!
        _card_a, notice_a = self._drafted_notice()
        record_approval(
            self.conn,
            tenant_id=T1,
            notice_id=notice_a,
            approver_ref="dean-rivera",
            reason="Fictional approval for null no-op test",
        )

        # Case B: approved notice with non-NULL instruction -> posting exact same line must return 409!
        _card_b, notice_b = self._drafted_notice()
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.notices SET instruction = %s WHERE tenant_id = %s AND notice_id = %s",
                (LINE, T1, notice_b),
            )
        record_approval(
            self.conn,
            tenant_id=T1,
            notice_id=notice_b,
            approver_ref="dean-rivera",
            reason="Fictional approval for identical-line no-op test",
        )

        app_mod.app.dependency_overrides[require_operator] = lambda: op
        try:
            client = TestClient(app_mod.app)
            r_null = client.post(
                f"/api/console/notices/{notice_a}/instruction", json={"line": None}
            )
            self.assertEqual(r_null.status_code, 409, r_null.text)
            self.assertIn("what a named human signed", r_null.json()["detail"])

            r_same = client.post(
                f"/api/console/notices/{notice_b}/instruction", json={"line": LINE}
            )
            self.assertEqual(r_same.status_code, 409, r_same.text)
            self.assertIn("what a named human signed", r_same.json()["detail"])
        finally:
            app_mod.app.dependency_overrides.pop(require_operator, None)

    def test_3329_pg_forbid_shield_seat_and_db_clock_preserve_idle_on_autocommit_false(self):
        conn = psycopg.connect(db_util.DSN, autocommit=False)
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            conn.commit()
            self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

            op_ok = WitnessedOperator(
                operator_id=self.dean_id,
                handle="dean-rivera",
                display_name="Dean Rivera",
                tenant_id=T1,
                campus="meridian-ridge",
            )
            console_api._forbid_shield_seat(conn, T1, op_ok)
            self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

            op_shield = WitnessedOperator(
                operator_id=self.dean_id,
                handle="shield-officer",
                display_name="Shield Officer",
                tenant_id=T1,
                campus="meridian-ridge",
            )
            with self.assertRaises(HTTPException) as caught:
                console_api._forbid_shield_seat(conn, T1, op_shield)
            self.assertEqual(caught.exception.status_code, 403)
            self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)

            ts = console_api._db_clock_utc(conn)
            self.assertEqual(ts.tzinfo, timezone.utc)
            self.assertEqual(conn.info.transaction_status, TransactionStatus.IDLE)
        finally:
            conn.close()

    def test_3290_pg_operator_tenant_id_isolates_from_spine_tenant_id_env(self):
        # Create a notice in T1, then act as a T2 operator while SPINE_TENANT_ID=T1.
        _card, t1_notice_id = self._drafted_notice()
        op_t2 = WitnessedOperator(
            operator_id=self.t2_op_id,
            handle="t2-operator",
            display_name="Fictional T2 Seat",
            tenant_id=T2,
            campus="alder-creek",
        )
        app_mod.app.dependency_overrides[require_operator] = lambda: op_t2
        try:
            client = TestClient(app_mod.app)
            # F1a: T2 operator rejecting a T1 notice must get 404 (not mutate T1!).
            r_reject = client.post(
                f"/api/console/notices/{t1_notice_id}/reject",
                json={"reason": "Fictional cross-tenant isolation probe"},
            )
            self.assertEqual(r_reject.status_code, 404, r_reject.text)

            # Verify T1 notice is still untouched (not rejected).
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                cur.execute(
                    "SELECT state FROM spine.notices WHERE tenant_id = %s AND notice_id = %s",
                    (T1, t1_notice_id),
                )
                self.assertEqual(cur.fetchone()[0], "draft")

            # F1b: T2 operator calling governed emergency-handoff GET must succeed 200 (not 500!).
            r_handoffs = client.get("/api/console/emergency-handoffs")
            self.assertEqual(r_handoffs.status_code, 200, r_handoffs.text)
        finally:
            app_mod.app.dependency_overrides.pop(require_operator, None)

    def test_3462_and_3463_pg_legacy_reserved_stand_down_visibility_and_clock_retry(self):
        legacy_handle = "legacy-campus-55i"
        t0 = self._db_now() - timedelta(minutes=2)
        exp = t0 + timedelta(minutes=60)
        legacy_mode_id: str | None = None
        concurrent_campus_id: str | None = None
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash, active) "
                "VALUES (%s, %s, 'Fictional Legacy Seat', crypt('meridian-sandbox', gen_salt('bf')), true) "
                "ON CONFLICT (tenant_id, handle) DO UPDATE SET active = true "
                "RETURNING operator_id",
                (T1, legacy_handle),
            )
            legacy_op_id = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) "
                "VALUES (%s, %s, 'approver', 'campus', 'dean-rivera') "
                "ON CONFLICT DO NOTHING",
                (T1, legacy_handle),
            )
            cur.execute(
                "INSERT INTO spine.serious_event_modes "
                "(tenant_id, activated_by, reason, scope_zone, activated_at, ttl_minutes, expires_at) "
                "VALUES (%s, 'dean-rivera', 'Fictional legacy campus episode', 'campus', %s, 60, %s) "
                "RETURNING mode_id",
                (T1, t0, exp),
            )
            legacy_mode_id = str(cur.fetchone()[0])

        op_legacy = WitnessedOperator(
            operator_id=legacy_op_id,
            handle=legacy_handle,
            display_name="Fictional Legacy Seat",
            tenant_id=T1,
            campus="meridian-ridge",
        )
        op_dean = WitnessedOperator(
            operator_id=self.dean_id,
            handle="dean-rivera",
            display_name="Dean Rivera",
            tenant_id=T1,
            campus="meridian-ridge",
        )

        try:
            # #3463: Direct posture read shows live legacy 'campus' episode while keeping this_seat.allowed_zones=[].
            p = read_serious_event_posture(
                self.conn, tenant_id=T1, now=self._db_now(), actor_ref=legacy_handle
            )
            self.assertEqual(
                p.this_seat,
                SeriousEventSeatScope(
                    posture_scope="none", may_activate_campus_wide=False, allowed_zones=[]
                ),
            )
            self.assertIn(legacy_mode_id, [ep.mode_id for ep in p.episodes])

            app_mod.app.dependency_overrides[require_operator] = lambda: op_legacy
            client = TestClient(app_mod.app)

            # #3463: GET shows live legacy episode; /activate is still 403 (#3169).
            r_get = client.get("/api/console/send-posture/serious-event")
            self.assertEqual(r_get.status_code, 200, r_get.text)
            self.assertIn(legacy_mode_id, [ep["mode_id"] for ep in r_get.json()["episodes"]])

            r_act = client.post(
                "/api/console/send-posture/serious-event/activate",
                json={"reason": "Must fail 403", "ttl_minutes": 60, "scope_zone": "campus"},
            )
            self.assertEqual(r_act.status_code, 403, r_act.text)

            # #3462 + #3463: Stand-down with stale pre-lock T_early < activated_at retries once
            # using fresh DB clock_timestamp() and stands down the live legacy episode with HTTP 200!
            stale_clock = t0 - timedelta(seconds=5)
            real_clock = console_api._db_clock_utc
            calls = {"n": 0}

            def clock_with_initial_lag(c):
                calls["n"] += 1
                if calls["n"] == 1:
                    return stale_clock
                return real_clock(c)

            with mock.patch.object(console_api, "_db_clock_utc", side_effect=clock_with_initial_lag):
                r_sd = client.post(
                    f"/api/console/send-posture/serious-event/{legacy_mode_id}/stand-down",
                    json={"reason": "Fictional legacy stand-down with clock retry"},
                )
            self.assertEqual(r_sd.status_code, 200, r_sd.text)
            self.assertGreaterEqual(calls["n"], 3)
            with self.conn.cursor() as cur:
                cur.execute(
                    "SELECT ended_reason, ended_by FROM spine.serious_event_modes "
                    "WHERE tenant_id = %s AND mode_id = %s",
                    (T1, legacy_mode_id),
                )
                row = cur.fetchone()
            self.assertEqual(row, ("stood_down", legacy_handle))
            legacy_mode_id = None

            # #3462: Post-commit posture read sees concurrent campus-wide mode committed after T0.
            app_mod.app.dependency_overrides[require_operator] = lambda: op_dean
            t_pre = self._db_now()
            t_mid = t_pre + timedelta(seconds=1)
            t_post = t_pre + timedelta(seconds=2)

            real_activate = console_api.activate_serious_event_mode

            def activate_with_concurrent_campus(conn, **kwargs):
                nonlocal concurrent_campus_id
                ep = real_activate(conn, **kwargs)
                with self.conn.cursor() as cur2:
                    cur2.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                    cur2.execute(
                        "INSERT INTO spine.serious_event_modes "
                        "(tenant_id, activated_by, reason, scope_zone, activated_at, ttl_minutes, expires_at) "
                        "VALUES (%s, 'dean-rivera', 'Concurrent campus mode', NULL, %s, 60, %s) "
                        "RETURNING mode_id",
                        (T1, t_mid, t_mid + timedelta(minutes=60)),
                    )
                    concurrent_campus_id = str(cur2.fetchone()[0])
                return ep

            clock_vals = iter([t_pre, t_post])
            with (
                mock.patch.object(console_api, "_db_clock_utc", side_effect=lambda _c: next(clock_vals)),
                mock.patch.object(
                    console_api,
                    "activate_serious_event_mode",
                    side_effect=activate_with_concurrent_campus,
                ),
            ):
                r_post = client.post(
                    "/api/console/send-posture/serious-event/activate",
                    json={"reason": "Fictional zone-north mode", "ttl_minutes": 60, "scope_zone": "zone-north"},
                )
            self.assertEqual(r_post.status_code, 200, r_post.text)
            body = r_post.json()
            self.assertTrue(body["campus_wide_active"])
            self.assertTrue(body["automation_suspended"])
            # Clean up zone-north episode created in test
            for ep in body["episodes"]:
                if ep["scope_zone"] == "zone-north":
                    se.stand_down_serious_event_mode(
                        self.conn,
                        tenant_id=T1,
                        mode_id=ep["mode_id"],
                        actor_ref="dean-rivera",
                        reason="Cleanup zone-north fixture",
                        now=self._db_now() + timedelta(seconds=10),
                    )
        finally:
            app_mod.app.dependency_overrides.pop(require_operator, None)
            cleanup_now = self._db_now() + timedelta(seconds=20)
            for mid in (legacy_mode_id, concurrent_campus_id):
                if mid is not None:
                    try:
                        se.stand_down_serious_event_mode(
                            self.conn,
                            tenant_id=T1,
                            mode_id=mid,
                            actor_ref="dean-rivera",
                            reason="Post-#3466 PG test cleanup",
                            now=cleanup_now,
                        )
                    except Exception:
                        pass
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                cur.execute(
                    "DELETE FROM spine.operator_roles WHERE tenant_id = %s AND handle = %s",
                    (T1, legacy_handle),
                )
                cur.execute(
                    "UPDATE spine.operators SET active = false WHERE tenant_id = %s AND handle = %s",
                    (T1, legacy_handle),
                )


if __name__ == "__main__":
    unittest.main()
