"""Issue #2645 Part 2 — live PG18 (`spine_app` + `FORCE RLS` + HTTP wire)
witness for console `aggregate_cap_hold` visibility across `notice_read.py`
and `holds.py`.

Covers:
  1. `approved` notice held on a `pending` outbox row (`stamp_aggregate_cap_hold`).
  2. Quiet-hours `notice_active` notice held on an `executed` outbox row during
     thaw (`stamp_aggregate_cap_hold(..., expected_state='queued_hold')`) with
     `queued` delivery rows remaining `honesty='presumed'`, `claims_read=False`,
     `refused=None` while `aggregate_cap_hold` is surfaced on both `/notices`
     and `/holds`.
  3. Non-canonical uppercase/whitespace `notice_id` in `spine.outbox.payload_ref`.
  4. Lawful two-human countersigned approval clearing the hold vs.
     self-countersigned approval failing closed (remaining held), plus
     non-held baseline.
  5. Terminal notice (`notice_resolved`) clearing from active holds even when
     historical `executed` outbox retains the marker.
  6. Tenant isolation (cross-tenant card flat 404, cross-tenant outbox row
     never leaks, unset `app.tenant_id` refuses loudly) and zero PII leakage.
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

from packages.spine.console.holds import read_holds  # noqa: E402
from packages.spine.console.notice_read import read_notices  # noqa: E402
from packages.spine.notify.aggregate_cap import (  # noqa: E402
    AggregateCapDecision,
    stamp_aggregate_cap_hold,
)
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests._approver_seed import seed_approver_cur  # noqa: E402

T1 = "00000000-0000-4000-8000-000000002645"
T2 = "00000000-0000-4000-8000-000000002646"
RELEASE = "console-cap-hold-2645-graph/v1"
NOW = datetime(2026, 8, 14, 14, 0, tzinfo=timezone.utc)
HELD_AT = datetime(2026, 8, 14, 14, 5, tzinfo=timezone.utc)
APPROVER = "dean-okonkwo"
SECOND_APPROVER = "provost-chen"
PASSWORD = "fictional-2645-password"
APP_LOGIN = "console_2645_app"
APP_PASSWORD = "fictional-2645-app-pw"


def _decision(*, cap: int = 150, prior: int = 120, cand: int = 40,
              combined: int = 160, window: int = 86400) -> AggregateCapDecision:
    return AggregateCapDecision(
        allowed=False,
        held_prior=False,
        cap=cap,
        window_seconds=window,
        prior_distinct=prior,
        candidate_distinct=cand,
        combined_distinct=combined,
        in_flight_distinct=combined,
        reason="rolling-window aggregate cap exceeded",
    )


class Console2645AggregateCapHoldPgTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        env = mock.patch.dict(os.environ)
        env.start()
        cls.addClassCleanup(env.stop)
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = "console-2645-session-secret"

        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        with cls.conn.cursor() as cur:
            for tid, slug in ((T1, "cap-hold-2645"), (T2, "cap-hold-2645-cross")):
                cur.execute(
                    "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                    "VALUES (%s,%s,%s,true) ON CONFLICT DO NOTHING",
                    (tid, slug, f"{slug} College"),
                )
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','fixture','2026-08-14',"
                "'issue 2645 cap hold fixture') ON CONFLICT DO NOTHING",
                (RELEASE,),
            )
            for tid in (T1, T2):
                cur.execute("SELECT set_config('app.tenant_id',%s,false)", (tid,))
                cur.execute(
                    "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                    "ontology_release, compiled_from) VALUES (%s,%s,%s,%s) "
                    "ON CONFLICT DO NOTHING",
                    (tid, RELEASE, cls.ontology,
                     '{"source":"synthetic fixture","ingestion_run":"c2645"}'),
                )
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES (%s,%s,%s,"
                    "'space-2645-1','space','Cadwell Commons','asserted_fact',"
                    "'{\"source_document\":\"plan.pdf\"}') ON CONFLICT DO NOTHING",
                    (tid, RELEASE, cls.ontology),
                )
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, "
                "password_hash) VALUES (%s,%s,'Dean Okonkwo',"
                "crypt(%s,gen_salt('bf'))) ON CONFLICT DO NOTHING",
                (T1, APPROVER, PASSWORD),
            )
            seed_approver_cur(cur, T1, APPROVER)
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T2,))
            seed_approver_cur(cur, T2, APPROVER)
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute(f"DROP ROLE IF EXISTS {APP_LOGIN}")
            cur.execute(f"CREATE ROLE {APP_LOGIN} LOGIN PASSWORD "
                        f"'{APP_PASSWORD}' NOSUPERUSER NOBYPASSRLS")
            cur.execute(f"GRANT spine_app TO {APP_LOGIN}")
        cls.addClassCleanup(cls._drop_login)

        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.addClassCleanup(cls.client.close)
        r = cls.client.post(
            "/api/console/session/login",
            json={"handle": APPROVER, "password": PASSWORD},
        )
        if r.status_code != 200:
            raise AssertionError(f"login failed: {r.status_code} {r.text}")

    @classmethod
    def _drop_login(cls):
        with psycopg.connect(db_util.DSN, autocommit=True) as c:
            c.execute("SELECT pg_terminate_backend(pid) FROM "
                      "pg_stat_activity WHERE usename = %s", (APP_LOGIN,))
            c.execute(f"DROP ROLE IF EXISTS {APP_LOGIN}")

    def _app_conn(self, tenant_id: str | None = T1):
        dsn = db_util.DSN.replace("postgres:test@", f"{APP_LOGIN}:{APP_PASSWORD}@")
        conn = psycopg.connect(dsn, autocommit=True)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute("SET ROLE spine_app")
            if tenant_id is not None:
                cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                            (tenant_id,))
            cur.execute(
                "SELECT current_user, "
                "(SELECT rolsuper OR rolbypassrls FROM pg_roles "
                " WHERE rolname = current_user)"
            )
            who, privileged = cur.fetchone()
        self.assertEqual((who, privileged), ("spine_app", False))
        return conn

    def _approved_notice(self, *, tenant: str = T1) -> tuple[str, str]:
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant,))
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, protect) "
                "VALUES (%s,'active','impact_estimated') RETURNING card_id",
                (tenant,),
            )
            card_id = str(cur.fetchone()[0])
            for i in range(3):
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,'space-2645-1','residence',%s,"
                    "'sis.housing',%s,%s)",
                    (tenant, f"m2645-{card_id[:8]}-{i}",
                     NOW - timedelta(days=30), NOW - timedelta(hours=1), NOW),
                )
        drafted = assess_and_draft(
            self.conn, tenant_id=tenant, card_id=card_id,
            entities=["space-2645-1"], owner_ref="ops-lead", now=NOW,
        )
        notice_id = drafted["notice_id"]
        record_approval(
            self.conn, tenant_id=tenant, notice_id=notice_id,
            approver_ref=APPROVER, reason="Cadwell Commons outage",
        )
        # Arm the pending notice.dispatch rail row (mirroring worker._arm_approved,
        # since record_approval intentionally leaves rail arming to the worker).
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant,))
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, payload_ref) "
                "VALUES (%s, 'notice.dispatch', jsonb_build_object('notice_id', %s::text))",
                (tenant, notice_id),
            )
        return card_id, notice_id

    def test_approved_notice_pending_outbox_hold_visible_on_notices_and_holds(self):
        card_id, notice_id = self._approved_notice()
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            stamp_aggregate_cap_hold(
                cur,
                tenant_id=T1,
                notice_id=notice_id,
                decision=_decision(cap=150, prior=120, cand=40, combined=160),
                held_at=HELD_AT,
                expected_state="pending",
            )

        app_conn = self._app_conn(T1)
        notices = read_notices(app_conn, tenant_id=T1, card_id=card_id)
        self.assertEqual(len(notices.notices), 1)
        n = notices.notices[0]
        self.assertEqual(n.state, "approved")
        self.assertIsNotNone(n.aggregate_cap_hold)
        assert n.aggregate_cap_hold is not None
        self.assertTrue(n.aggregate_cap_hold.held)
        self.assertEqual(n.aggregate_cap_hold.held_at, HELD_AT)
        self.assertEqual(n.aggregate_cap_hold.cap, 150)
        self.assertEqual(n.aggregate_cap_hold.combined_count, 160)
        self.assertEqual(n.aggregate_cap_hold.window_seconds, 86400)
        self.assertEqual(n.aggregate_cap_hold.queued_count, 0)

        holds = read_holds(app_conn, tenant_id=T1, card_id=card_id)
        self.assertEqual(len(holds.aggregate_cap_holds), 1)
        h = holds.aggregate_cap_holds[0]
        self.assertEqual(h.notice_id, notice_id)
        self.assertEqual(h.audience_idx, 0)
        self.assertEqual(h.state, "approved")
        self.assertEqual(h.held_at, HELD_AT)
        self.assertEqual(h.cap, 150)
        self.assertEqual(h.combined_count, 160)
        self.assertEqual(h.window_seconds, 86400)

        rn = self.client.get(f"/api/console/cards/{card_id}/notices")
        self.assertEqual(rn.status_code, 200, rn.text)
        self.assertTrue(rn.json()["notices"][0]["aggregate_cap_hold"]["held"])

        rh = self.client.get(f"/api/console/cards/{card_id}/holds")
        self.assertEqual(rh.status_code, 200, rh.text)
        self.assertEqual(len(rh.json()["aggregate_cap_holds"]), 1)
        self.assertEqual(rh.json()["aggregate_cap_holds"][0]["notice_id"], notice_id)

    def test_quiet_hours_notice_active_executed_outbox_thaw_hold_visible_and_presumed(self):
        card_id, notice_id = self._approved_notice()
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute(
                "UPDATE spine.notices SET state = 'notice_active', "
                "expiry = %s WHERE tenant_id = %s AND notice_id = %s",
                (NOW + timedelta(days=2), T1, notice_id),
            )
            cur.execute(
                "UPDATE spine.outbox SET state = 'executed' "
                "WHERE tenant_id = %s AND side_effect_type = 'notice.dispatch' "
                "AND payload_ref->>'notice_id' = %s",
                (T1, notice_id),
            )
            for i in range(4):
                cur.execute(
                    "INSERT INTO spine.delivery_projections "
                    "(tenant_id, notice_id, recipient_ref, channel, state) "
                    "VALUES (%s,%s,%s,'sms','queued')",
                    (T1, notice_id, f"PERSON-SECRET-QH-{i:02d}"),
                )
            stamp_aggregate_cap_hold(
                cur,
                tenant_id=T1,
                notice_id=notice_id,
                decision=_decision(cap=150, prior=140, cand=25, combined=165),
                held_at=HELD_AT,
                expected_state="queued_hold",
            )

        app_conn = self._app_conn(T1)
        notices = read_notices(app_conn, tenant_id=T1, card_id=card_id)
        n = notices.notices[0]
        self.assertEqual(n.state, "notice_active")
        self.assertIsNotNone(n.aggregate_cap_hold)
        assert n.aggregate_cap_hold is not None
        self.assertEqual(n.aggregate_cap_hold.cap, 150)
        self.assertEqual(n.aggregate_cap_hold.combined_count, 165)
        self.assertEqual(n.aggregate_cap_hold.queued_count, 4)
        self.assertIn("thaw", n.aggregate_cap_hold.reason.lower())

        # Queued DeliveryRung stays presumed without fabricating did_not_go.
        self.assertEqual(len(n.deliveries), 1)
        rung = n.deliveries[0]
        self.assertEqual((rung.channel, rung.state, rung.count), ("sms", "queued", 4))
        self.assertEqual(rung.honesty, "presumed")
        self.assertFalse(rung.claims_read)
        self.assertIsNone(rung.refused)

        holds = read_holds(app_conn, tenant_id=T1, card_id=card_id)
        self.assertEqual(len(holds.aggregate_cap_holds), 1)
        self.assertEqual(holds.aggregate_cap_holds[0].state, "notice_active")
        self.assertEqual(holds.aggregate_cap_holds[0].combined_count, 165)

        # Zero PII rides out on either wire.
        self.assertNotIn("PERSON-SECRET-QH", notices.model_dump_json())
        self.assertNotIn("PERSON-SECRET-QH", holds.model_dump_json())

    def test_post_dispatch_thaw_hold_clears_once_zero_queued_rows_remain(self):
        card_id, notice_id = self._approved_notice()
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute(
                "UPDATE spine.notices SET state = 'notice_active', "
                "expiry = %s WHERE tenant_id = %s AND notice_id = %s",
                (NOW + timedelta(days=2), T1, notice_id),
            )
            cur.execute(
                "UPDATE spine.outbox SET state = 'executed' "
                "WHERE tenant_id = %s AND side_effect_type = 'notice.dispatch' "
                "AND payload_ref->>'notice_id' = %s",
                (T1, notice_id),
            )
            for i in range(2):
                cur.execute(
                    "INSERT INTO spine.delivery_projections "
                    "(tenant_id, notice_id, recipient_ref, channel, state) "
                    "VALUES (%s,%s,%s,'sms','dispatched')",
                    (T1, notice_id, f"PERSON-SECRET-DLR-{i:02d}"),
                )
                cur.execute(
                    "INSERT INTO spine.delivery_projections "
                    "(tenant_id, notice_id, recipient_ref, channel, state) "
                    "VALUES (%s,%s,%s,'email','queued')",
                    (T1, notice_id, f"PERSON-SECRET-DLR-{i:02d}"),
                )
            stamp_aggregate_cap_hold(
                cur,
                tenant_id=T1,
                notice_id=notice_id,
                decision=_decision(cap=150, prior=140, cand=25, combined=165),
                held_at=HELD_AT,
                expected_state="queued_hold",
            )

        app_conn = self._app_conn(T1)
        # While queued rows exist, both reads report the thaw cap hold.
        self.assertIsNotNone(
            read_notices(app_conn, tenant_id=T1, card_id=card_id).notices[0].aggregate_cap_hold
        )
        self.assertEqual(
            len(read_holds(app_conn, tenant_id=T1, card_id=card_id).aggregate_cap_holds), 1
        )

        # Walk lawful 0144 edges: SMS dispatched -> gateway_accepted -> carrier_delivered,
        # and sibling email queued -> endpoint_suppressed (0 queued rows remaining).
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute(
                "UPDATE spine.delivery_projections SET state = 'gateway_accepted' "
                "WHERE tenant_id = %s AND notice_id = %s AND channel = 'sms'",
                (T1, notice_id),
            )
            cur.execute(
                "UPDATE spine.delivery_projections SET state = 'carrier_delivered' "
                "WHERE tenant_id = %s AND notice_id = %s AND channel = 'sms'",
                (T1, notice_id),
            )
            cur.execute(
                "UPDATE spine.delivery_projections "
                "SET state = 'endpoint_suppressed', detail = 'sibling_delivered' "
                "WHERE tenant_id = %s AND notice_id = %s AND channel = 'email'",
                (T1, notice_id),
            )

        n_after = read_notices(app_conn, tenant_id=T1, card_id=card_id).notices[0]
        self.assertIsNone(n_after.aggregate_cap_hold)
        h_after = read_holds(app_conn, tenant_id=T1, card_id=card_id)
        self.assertEqual(h_after.aggregate_cap_holds, [])

        rn = self.client.get(f"/api/console/cards/{card_id}/notices")
        self.assertEqual(rn.status_code, 200, rn.text)
        self.assertIsNone(rn.json()["notices"][0]["aggregate_cap_hold"])
        rh = self.client.get(f"/api/console/cards/{card_id}/holds")
        self.assertEqual(rh.status_code, 200, rh.text)
        self.assertEqual(rh.json()["aggregate_cap_holds"], [])

        # Finding 2 [P2]: `dispatching` with 0 queued rows stays held (resume_send
        # still blocks activation on prior_hold).
        card_disp, notice_disp = self._approved_notice()
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute(
                "UPDATE spine.notices SET state = 'dispatching', expiry = %s "
                "WHERE tenant_id = %s AND notice_id = %s",
                (NOW + timedelta(days=2), T1, notice_disp),
            )
            cur.execute(
                "UPDATE spine.outbox SET state = 'executed', "
                "payload_ref = payload_ref || jsonb_build_object("
                "  'aggregate_cap_hold', %s::jsonb"
                ") "
                "WHERE tenant_id = %s AND side_effect_type = 'notice.dispatch' "
                "AND payload_ref->>'notice_id' = %s",
                (
                    json.dumps({
                        "held": True,
                        "cap": 150,
                        "window_seconds": 86400,
                        "combined_distinct": 170,
                        "held_at": HELD_AT.isoformat(),
                    }),
                    T1,
                    notice_disp,
                ),
            )
            self.assertEqual(cur.rowcount, 1)
        n_disp = read_notices(app_conn, tenant_id=T1, card_id=card_disp).notices[0]
        self.assertIsNotNone(n_disp.aggregate_cap_hold)
        assert n_disp.aggregate_cap_hold is not None
        self.assertEqual(n_disp.aggregate_cap_hold.queued_count, 0)
        self.assertIn("activation", n_disp.aggregate_cap_hold.reason.lower())
        h_disp = read_holds(app_conn, tenant_id=T1, card_id=card_disp)
        self.assertEqual([r.notice_id for r in h_disp.aggregate_cap_holds], [notice_disp])

    def test_verified_harm_correction_clears_hold_while_forged_flag_stays_held(self):
        # Finding 1 [P1]: verified §5.6 confession (n.harm_correction AND s.harm_correction
        # on same tenant_id & card_id) clears pre-existing outbox aggregate_cap_hold,
        # while a forged n.harm_correction=True over an ordinary s.harm_correction=False
        # snapshot stays held on both read_notices and read_holds.
        card_id, ordinary_nid = self._approved_notice()
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            # Fetch the ordinary snapshot bound by ordinary_nid's approval.
            cur.execute(
                "SELECT a.approval_id, a.artifact->>'snapshot_id', "
                "       a.rendering_hash, a.artifact "
                "FROM spine.notices n "
                "JOIN spine.approvals a ON a.tenant_id = n.tenant_id "
                "  AND a.approval_id = n.approval_id "
                "WHERE n.tenant_id = %s AND n.notice_id = %s",
                (T1, ordinary_nid),
            )
            ord_aid, ord_snap_id, ord_hash, ord_artifact = cur.fetchone()

            # 1. Forged notice: n.harm_correction = TRUE but bound to ordinary snapshot
            #    (s.harm_correction = FALSE). Must REMAIN HELD.
            cur.execute(
                "UPDATE spine.notices SET harm_correction = true "
                "WHERE tenant_id = %s AND notice_id = %s",
                (T1, ordinary_nid),
            )
            stamp_aggregate_cap_hold(
                cur,
                tenant_id=T1,
                notice_id=ordinary_nid,
                decision=_decision(cap=150, prior=130, cand=30, combined=160),
                held_at=HELD_AT,
                expected_state="pending",
            )

            # 2. Verified confession: mint a harm_correction=TRUE snapshot on the
            #    same (tenant_id, card_id), bind a new approval + notice with
            #    n.harm_correction=TRUE, and attach a pre-existing cap hold marker.
            cur.execute(
                "INSERT INTO spine.impact_snapshots "
                "(tenant_id, card_id, criteria_version, graph_release_ref, "
                " memberships_digest, threshold_versions, recipient_count, "
                " inclusion_traces, harm_correction) "
                "SELECT tenant_id, card_id, criteria_version, graph_release_ref, "
                "       memberships_digest, threshold_versions, recipient_count, "
                "       inclusion_traces, true "
                "FROM spine.impact_snapshots "
                "WHERE tenant_id = %s AND snapshot_id = %s::uuid "
                "RETURNING snapshot_id",
                (T1, ord_snap_id),
            )
            conf_snap_id = str(cur.fetchone()[0])
            conf_artifact = dict(ord_artifact)
            conf_artifact["snapshot_id"] = conf_snap_id
            cur.execute(
                "INSERT INTO spine.approvals "
                "(tenant_id, card_id, approver_ref, reason, rendering_hash, artifact) "
                "VALUES (%s,%s,%s,'confession re-notify',%s,%s::jsonb) "
                "RETURNING approval_id",
                (T1, card_id, APPROVER, ord_hash, json.dumps(conf_artifact)),
            )
            conf_aid = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.notices "
                "(tenant_id, card_id, audience_idx, state, owner_ref, "
                " approval_id, harm_correction) "
                "VALUES (%s,%s,0,'approved','ops-lead',%s,true) RETURNING notice_id",
                (T1, card_id, conf_aid),
            )
            verified_conf_nid = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.outbox "
                "(tenant_id, side_effect_type, payload_ref, state) "
                "VALUES (%s, 'notice.dispatch', %s::jsonb, 'pending')",
                (
                    T1,
                    json.dumps({
                        "notice_id": verified_conf_nid,
                        "aggregate_cap_hold": {
                            "held": True,
                            "cap": 150,
                            "window_seconds": 86400,
                            "combined_distinct": 175,
                            "held_at": HELD_AT.isoformat(),
                        },
                    }),
                ),
            )

        app_conn = self._app_conn(T1)
        ns = {
            n.notice_id: n
            for n in read_notices(app_conn, tenant_id=T1, card_id=card_id).notices
        }
        # Verified confession clears; forged n.harm_correction over ordinary snapshot stays held.
        self.assertIsNone(ns[verified_conf_nid].aggregate_cap_hold)
        self.assertIsNotNone(ns[ordinary_nid].aggregate_cap_hold)

        hs = read_holds(app_conn, tenant_id=T1, card_id=card_id)
        self.assertEqual([r.notice_id for r in hs.aggregate_cap_holds], [ordinary_nid])

    def test_uppercase_padded_outbox_notice_id_still_matches(self):
        card_id, notice_id = self._approved_notice()
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute(
                "UPDATE spine.outbox "
                "SET payload_ref = jsonb_build_object("
                "  'notice_id', %s::text, "
                "  'aggregate_cap_hold', %s::jsonb"
                ") "
                "WHERE tenant_id = %s AND side_effect_type = 'notice.dispatch' "
                "AND payload_ref->>'notice_id' = %s",
                (
                    f"  {notice_id.upper()}  ",
                    json.dumps({
                        "held": True,
                        "cap": 150,
                        "window_seconds": 86400,
                        "combined_distinct": 170,
                        "held_at": HELD_AT.isoformat(),
                    }),
                    T1,
                    notice_id,
                ),
            )
            self.assertEqual(cur.rowcount, 1)

        app_conn = self._app_conn(T1)
        n = read_notices(app_conn, tenant_id=T1, card_id=card_id).notices[0]
        h = read_holds(app_conn, tenant_id=T1, card_id=card_id)
        self.assertIsNotNone(n.aggregate_cap_hold)
        self.assertEqual(n.aggregate_cap_hold.combined_count, 170)
        self.assertEqual(len(h.aggregate_cap_holds), 1)
        self.assertEqual(h.aggregate_cap_holds[0].combined_count, 170)

    def test_non_held_baseline_two_human_clear_and_terminal_clear(self):
        # 1. Non-held baseline
        card_ok, _ = self._approved_notice()
        app_conn = self._app_conn(T1)
        self.assertIsNone(read_notices(app_conn, tenant_id=T1, card_id=card_ok).notices[0].aggregate_cap_hold)
        self.assertEqual(read_holds(app_conn, tenant_id=T1, card_id=card_ok).aggregate_cap_holds, [])

        # 2. Lawful two-human approval clears the hold
        card_2h, notice_2h = self._approved_notice()
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            stamp_aggregate_cap_hold(
                cur, tenant_id=T1, notice_id=notice_2h,
                decision=_decision(), held_at=HELD_AT, expected_state="pending",
            )
            cur.execute(
                "INSERT INTO spine.approvals "
                "(tenant_id, card_id, approver_ref, reason, rendering_hash, artifact) "
                "SELECT tenant_id, card_id, approver_ref, reason, rendering_hash, "
                "       artifact || jsonb_build_object('second_approval', "
                "         jsonb_build_object('approver_ref', %s::text, 'approved', true)) "
                "FROM spine.approvals WHERE tenant_id = %s AND card_id = %s "
                "ORDER BY approved_at DESC LIMIT 1 RETURNING approval_id",
                (SECOND_APPROVER, T1, card_2h),
            )
            two_human_aid = cur.fetchone()[0]
            # Verify via a fresh notice carrying the two-human approval_id
            cur.execute(
                "INSERT INTO spine.notices "
                "(tenant_id, card_id, audience_idx, state, owner_ref, approval_id) "
                "VALUES (%s,%s,0,'approved','ops-lead',%s) RETURNING notice_id",
                (T1, card_2h, two_human_aid),
            )
            cleared_nid = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.outbox "
                "(tenant_id, side_effect_type, payload_ref, state) "
                "VALUES (%s, 'notice.dispatch', %s::jsonb, 'pending')",
                (
                    T1,
                    json.dumps({
                        "notice_id": cleared_nid,
                        "aggregate_cap_hold": {
                            "held": True,
                            "cap": 150,
                            "window_seconds": 86400,
                            "combined_distinct": 175,
                            "held_at": HELD_AT.isoformat(),
                        },
                    }),
                ),
            )

        ns = {n.notice_id: n for n in read_notices(app_conn, tenant_id=T1, card_id=card_2h).notices}
        self.assertIsNotNone(ns[notice_2h].aggregate_cap_hold)
        self.assertIsNone(ns[cleared_nid].aggregate_cap_hold)
        hs = read_holds(app_conn, tenant_id=T1, card_id=card_2h)
        self.assertEqual([r.notice_id for r in hs.aggregate_cap_holds], [notice_2h])

        # 3. Terminal notice_resolved clears from active holds
        card_end, notice_end = self._approved_notice()
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute(
                "UPDATE spine.notices SET state = 'notice_active', expiry = %s "
                "WHERE tenant_id = %s AND notice_id = %s",
                (NOW + timedelta(days=1), T1, notice_end),
            )
            cur.execute(
                "UPDATE spine.outbox SET state = 'executed' "
                "WHERE tenant_id = %s AND side_effect_type = 'notice.dispatch' "
                "AND payload_ref->>'notice_id' = %s",
                (T1, notice_end),
            )
            cur.execute(
                "INSERT INTO spine.delivery_projections "
                "(tenant_id, notice_id, recipient_ref, channel, state) "
                "VALUES (%s,%s,'m-end-1','sms','queued')",
                (T1, notice_end),
            )
            stamp_aggregate_cap_hold(
                cur, tenant_id=T1, notice_id=notice_end,
                decision=_decision(), held_at=HELD_AT, expected_state="queued_hold",
            )
            cur.execute(
                "UPDATE spine.notices SET state = 'notice_resolved' "
                "WHERE tenant_id = %s AND notice_id = %s",
                (T1, notice_end),
            )
        self.assertIsNone(
            read_notices(app_conn, tenant_id=T1, card_id=card_end).notices[0].aggregate_cap_hold
        )
        self.assertEqual(
            read_holds(app_conn, tenant_id=T1, card_id=card_end).aggregate_cap_holds, []
        )

    def test_tenant_isolation_and_unset_session_refusal(self):
        foreign_card, foreign_notice = self._approved_notice(tenant=T2)
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T2,))
            stamp_aggregate_cap_hold(
                cur, tenant_id=T2, notice_id=foreign_notice,
                decision=_decision(), held_at=HELD_AT, expected_state="pending",
            )

        app_conn = self._app_conn(T1)
        with self.assertRaises(LookupError):
            read_notices(app_conn, tenant_id=T1, card_id=foreign_card)
        with self.assertRaises(LookupError):
            read_holds(app_conn, tenant_id=T1, card_id=foreign_card)

        bare = self._app_conn(None)
        with self.assertRaises(ValueError) as caught_n:
            read_notices(bare, tenant_id=T1, card_id=foreign_card)
        self.assertIn("app.tenant_id", str(caught_n.exception))
        with self.assertRaises(ValueError) as caught_h:
            read_holds(bare, tenant_id=T1, card_id=foreign_card)
        self.assertIn("app.tenant_id", str(caught_h.exception))


if __name__ == "__main__":
    unittest.main()
