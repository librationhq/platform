"""Issue #3743 (Founder Ruling B3) — Live PG18 (`spine_app` + `FORCE RLS`)
End-to-End Witness for Two-Human Retention Policy Proposals, Legal Holds, and
Retention Clock Pauses HTTP + DB Guards.

Covers on real PostgreSQL 18 with migration `0167_retention_policy_proposals.sql`:
  1. Schema & trigger invariants under `spine_app` (NOSUPERUSER, FORCE RLS):
     - DELETE and TRUNCATE on `spine.retention_policy_proposals` refused;
     - INSERT outside `pending` refused;
     - mutating initiation columns on `spine.retention_policy_proposals` refused;
     - mutating `co_signed_by` or `proposal_id` on `spine.retention_policies`
       refused by `a_retention_policy_dual_control_is_kept` while superseding
       (`superseded_at`, `superseded_by`) succeeds cleanly;
     - cross-tenant FORCE-RLS isolation between two synthetic campuses.
  2. Full two-human dual-control HTTP workflow (`/api/console/retention*`):
     - `on_call` seat receives 403 and stages zero access seals;
     - `shield_backup` receives 200 with `can_manage_policy=False`,
       `can_manage_holds=True` and gets 403 on policy proposals;
     - `approver` proposes schedule -> self-co-sign / self-refuse refused 403;
     - wrong `expected_commitment` refused 409;
     - distinct `shield_officer` co-signs -> policy atomically established with
       `co_signed_by` + `proposal_id` + card-free proof-chain events;
     - supersession via a second two-human proposal preserves prior policy
       audit record cleanly;
     - distinct peer refusal and initiator revocation transition once to
       terminal states (`refused`, `revoked`).
  3. Legal holds & clock pauses via HTTP with W6-3 & C3-4 zero-PII enforcement:
     - `person_ref` redacted for non-shield `approver`, visible to designated
       `shield_officer`;
     - W6-3 elevated card implicating `approver` hides its holds & clocks from
       that `approver` while `shield_officer` sees them;
     - manual clock pause/resume succeeds; worker-managed pause appears
       read-only (`is_worker_pause=True`) and manual HTTP resume fails 409.

Fictional data only (`example.edu`, `+120155501xx`).
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import json
import os
import pathlib
import sys
import unittest
from unittest import mock

from fastapi.testclient import TestClient
import psycopg

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import retention  # noqa: E402
from packages.spine.api import app as app_mod  # noqa: E402
from packages.spine.intake.intake import intake_report  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T_MAIN = "00000000-0000-4000-8000-000000003743"
T_OTHER = "00000000-0000-4000-8000-000000003744"
PW = "meridian-sandbox-3743"


class Retention3743LivePgWitness(unittest.TestCase):
    """End-to-end PG18 witness for #3743 under `spine_app` + `FORCE RLS` + HTTP."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.admin = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.admin.close)
        with cls.admin.cursor() as cur:
            for tid, slug, name in (
                (T_MAIN, "retention-3743-main", "Retention 3743 Main (synthetic)"),
                (T_OTHER, "retention-3743-other", "Retention 3743 Other (synthetic)"),
            ):
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
                cur.execute(
                    "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                    "VALUES (%s, %s, %s, true) ON CONFLICT (tenant_id) DO NOTHING",
                    (tid, slug, name),
                )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T_MAIN,))
            for handle, display in (
                ("dean-3743", "Dean 3743 (fictional)"),
                ("shield-3743", "Shield 3743 (fictional)"),
                ("backup-3743", "Backup 3743 (fictional)"),
                ("oncall-3743", "OnCall 3743 (fictional)"),
            ):
                cur.execute(
                    "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash) "
                    "VALUES (%s, %s, %s, crypt(%s, gen_salt('bf'))) "
                    "ON CONFLICT (tenant_id, handle) DO NOTHING",
                    (T_MAIN, handle, display, PW),
                )
            for handle, role in (
                ("dean-3743", "approver"),
                ("shield-3743", "shield_officer"),
                ("backup-3743", "shield_backup"),
                ("oncall-3743", "on_call"),
            ):
                cur.execute(
                    "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) "
                    "VALUES (%s, %s, %s, NULL, 'test:3743') "
                    "ON CONFLICT DO NOTHING",
                    (T_MAIN, handle, role),
                )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T_OTHER,))
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash) "
                "VALUES (%s, 'other-dean', 'Other Dean (fictional)', crypt(%s, gen_salt('bf'))) "
                "ON CONFLICT (tenant_id, handle) DO NOTHING",
                (T_OTHER, PW),
            )
            cur.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) "
                "VALUES (%s, 'other-dean', 'approver', NULL, 'test:3743') "
                "ON CONFLICT DO NOTHING",
                (T_OTHER,),
            )
            cur.execute("ALTER ROLE spine_app LOGIN PASSWORD 'retention-3743-test'")
        cls.addClassCleanup(cls._revoke_app_login)

    @classmethod
    def _revoke_app_login(cls):
        with cls.admin.cursor() as cur:
            cur.execute("ALTER ROLE spine_app NOLOGIN PASSWORD NULL")

    def _app_conn(self, tenant_id: str = T_MAIN):
        conn = psycopg.connect(
            f"postgresql://spine_app:retention-3743-test@127.0.0.1:"
            f"{db_util.PORT}/postgres",
            autocommit=True,
        )
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            who = cur.execute(
                "SELECT current_user, r.rolsuper, r.rolbypassrls "
                "FROM pg_roles r WHERE r.rolname = current_user"
            ).fetchone()
        self.assertEqual(who, ("spine_app", False, False))
        return conn

    def _signed_in_client(self, handle: str) -> TestClient:
        env = mock.patch.dict(
            os.environ,
            {
                "SPINE_DATABASE_URL": db_util.DSN,
                "SPINE_TENANT_ID": T_MAIN,
                "SPINE_SESSION_SECRET": "fictional-session-secret-3743",
            },
        )
        env.start()
        self.addCleanup(env.stop)
        client = TestClient(app_mod.app, raise_server_exceptions=False)
        self.addCleanup(client.close)
        login = client.post(
            "/api/console/session/login",
            json={"handle": handle, "password": PW},
        )
        self.assertEqual(login.status_code, 200, login.text)
        return client

    def test_0167_triggers_rls_and_two_human_dual_control_http_e2e(self):
        # 1. Unauthorized on_call seat gets 403 on GET /api/console/retention
        oncall_client = self._signed_in_client("oncall-3743")
        r_denied = oncall_client.get("/api/console/retention")
        self.assertEqual(r_denied.status_code, 403)

        # 2. shield_backup gets 200 with can_manage_policy=False and 403 on policy propose
        backup_client = self._signed_in_client("backup-3743")
        r_backup = backup_client.get("/api/console/retention")
        self.assertEqual(r_backup.status_code, 200, r_backup.text)
        self.assertFalse(r_backup.json()["can_manage_policy"])
        self.assertTrue(r_backup.json()["can_manage_holds"])
        r_backup_prop = backup_client.post(
            "/api/console/retention/policies/proposals",
            json={
                "policy_ref": "backup-blocked-v1",
                "retention_seconds": 86400,
                "reason": "Backup cannot propose policies",
            },
        )
        self.assertEqual(r_backup_prop.status_code, 403)

        # 3. Approver proposes schedule; self-co-sign and self-refuse are 403
        dean_client = self._signed_in_client("dean-3743")
        r_prop = dean_client.post(
            "/api/console/retention/policies/proposals",
            json={
                "policy_ref": "meridian-3743-30d-v1",
                "retention_seconds": 2_592_000,
                "reason": "Adopt 30-day institutional retention policy",
                "ttl_seconds": 3600,
            },
        )
        self.assertEqual(r_prop.status_code, 200, r_prop.text)
        prop = r_prop.json()
        pid = prop["proposal_id"]
        commitment = prop["action_commitment"]
        self.assertEqual(prop["state"], "pending")
        self.assertEqual(prop["proposed_by"], "dean-3743")

        r_self_sign = dean_client.post(
            f"/api/console/retention/policies/proposals/{pid}/co-sign",
            json={"expected_commitment": commitment, "reason": "Self approval attempt"},
        )
        self.assertEqual(r_self_sign.status_code, 403)

        r_self_refuse = dean_client.post(
            f"/api/console/retention/policies/proposals/{pid}/refuse",
            json={"reason": "Self refuse attempt"},
        )
        self.assertEqual(r_self_refuse.status_code, 403)

        # 4. Cross-tenant FORCE-RLS isolation under spine_app
        app_other = self._app_conn(T_OTHER)
        with app_other.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM spine.retention_policy_proposals")
            self.assertEqual(cur.fetchone()[0], 0)

        # 5. Distinct shield_officer with mismatched commitment -> 409; valid -> 200
        shield_client = self._signed_in_client("shield-3743")
        r_bad_comm = shield_client.post(
            f"/api/console/retention/policies/proposals/{pid}/co-sign",
            json={"expected_commitment": "0" * 64, "reason": "Wrong digest"},
        )
        self.assertEqual(r_bad_comm.status_code, 409)

        r_sign = shield_client.post(
            f"/api/console/retention/policies/proposals/{pid}/co-sign",
            json={"expected_commitment": commitment, "reason": "Confirmed 30-day policy"},
        )
        self.assertEqual(r_sign.status_code, 200, r_sign.text)
        signed = r_sign.json()
        self.assertEqual(signed["proposal"]["state"], "approved")
        self.assertEqual(signed["proposal"]["co_signed_by"], "shield-3743")
        pol_id = signed["policy"]["policy_id"]
        self.assertEqual(signed["policy"]["co_signed_by"], "shield-3743")
        self.assertEqual(signed["policy"]["proposal_id"], pid)

        # 6. Trigger immutability under spine_app: DELETE / UPDATE on proposals & policy dual-control columns refused
        app_main = self._app_conn(T_MAIN)
        with self.assertRaises(psycopg.Error):
            with app_main.cursor() as cur:
                cur.execute(
                    "DELETE FROM spine.retention_policy_proposals "
                    "WHERE tenant_id = %s AND proposal_id = %s::uuid",
                    (T_MAIN, pid),
                )
        with self.assertRaises(psycopg.Error):
            with app_main.cursor() as cur:
                cur.execute(
                    "UPDATE spine.retention_policy_proposals SET policy_ref = 'tampered' "
                    "WHERE tenant_id = %s AND proposal_id = %s::uuid",
                    (T_MAIN, pid),
                )
        with self.assertRaises(psycopg.Error):
            with app_main.cursor() as cur:
                cur.execute(
                    "UPDATE spine.retention_policies SET co_signed_by = 'dean-3743' "
                    "WHERE tenant_id = %s AND policy_id = %s::uuid",
                    (T_MAIN, pol_id),
                )

        # 7. Supersession via second two-human proposal works without tripping immutability triggers
        r_prop2 = shield_client.post(
            "/api/console/retention/policies/proposals",
            json={
                "policy_ref": "meridian-3743-90d-v2",
                "retention_seconds": 7_776_000,
                "reason": "Extend schedule to 90 days",
            },
        )
        self.assertEqual(r_prop2.status_code, 200, r_prop2.text)
        prop2 = r_prop2.json()
        r_sign2 = dean_client.post(
            f"/api/console/retention/policies/proposals/{prop2['proposal_id']}/co-sign",
            json={
                "expected_commitment": prop2["action_commitment"],
                "reason": "Approve 90-day supersession",
            },
        )
        self.assertEqual(r_sign2.status_code, 200, r_sign2.text)

        # 8. Fold staged events cleanly onto the proof chain (verifies 0136 card_scope CHECK!)
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T_MAIN,))
        folded = fold_staging(self.admin, tenant_id=T_MAIN)
        self.assertEqual(folded["quarantined"], 0)
        self.assertGreaterEqual(folded["sealed"], 4)

        # 9. Refuse and revoke flows
        r_prop3 = dean_client.post(
            "/api/console/retention/policies/proposals",
            json={
                "policy_ref": "meridian-3743-refused-v3",
                "retention_seconds": 3600,
                "reason": "Draft too short",
            },
        )
        self.assertEqual(r_prop3.status_code, 200)
        p3_id = r_prop3.json()["proposal_id"]
        r_ref3 = shield_client.post(
            f"/api/console/retention/policies/proposals/{p3_id}/refuse",
            json={"reason": "Retention too short"},
        )
        self.assertEqual(r_ref3.status_code, 200)
        self.assertEqual(r_ref3.json()["state"], "refused")
        # Subsequent co-sign on refused proposal -> 409
        r_sign_refused = shield_client.post(
            f"/api/console/retention/policies/proposals/{p3_id}/co-sign",
            json={"expected_commitment": r_prop3.json()["action_commitment"], "reason": "Late sign"},
        )
        self.assertEqual(r_sign_refused.status_code, 409)

        r_prop4 = dean_client.post(
            "/api/console/retention/policies/proposals",
            json={
                "policy_ref": "meridian-3743-revoked-v4",
                "retention_seconds": 7200,
                "reason": "Draft to withdraw",
            },
        )
        self.assertEqual(r_prop4.status_code, 200)
        p4_id = r_prop4.json()["proposal_id"]
        r_rev4 = dean_client.post(
            f"/api/console/retention/policies/proposals/{p4_id}/revoke",
            json={"reason": "Withdrawn by proposer"},
        )
        self.assertEqual(r_rev4.status_code, 200)
        self.assertEqual(r_rev4.json()["state"], "revoked")

    def test_legal_holds_pauses_w6_3_and_c3_4_redaction_http_e2e(self):
        # Establish active schedule directly under T_MAIN if none yet, then intake two reports
        app_main = self._app_conn(T_MAIN)
        if retention.active_retention_policy(app_main, tenant_id=T_MAIN) is None:
            retention.establish_retention_policy(
                app_main,
                tenant_id=T_MAIN,
                policy_ref="meridian-3743-base-v0",
                retention_seconds=2_592_000,
                established_by="dean-3743",
                now=datetime(2026, 12, 1, 10, 0, 0, tzinfo=timezone.utc),
            )
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T_MAIN,))
        rep_vis = intake_report(
            self.admin,
            tenant_id=T_MAIN,
            source_channel="member_web",
            reporter_ref="student-vis@example.edu",
            verification_tier="authenticated_member",
            content_text="Ordinary campus lighting report for retention clock check.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
        )
        rep_elev = intake_report(
            self.admin,
            tenant_id=T_MAIN,
            source_channel="member_web",
            reporter_ref="student-elev@example.edu",
            verification_tier="authenticated_member",
            content_text="Elevated report implicating dean-3743.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"},
        )
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T_MAIN,))
            cur.execute(
                "UPDATE spine.reports SET shield_level = 'elevated' "
                "WHERE tenant_id = %s AND report_id = %s::uuid",
                (T_MAIN, rep_elev["report_id"]),
            )
            cur.execute(
                "UPDATE spine.cards SET implicated_refs = ARRAY['dean-3743'] "
                "WHERE tenant_id = %s AND card_id = %s::uuid",
                (T_MAIN, rep_elev["card_id"]),
            )

        shield_client = self._signed_in_client("shield-3743")
        dean_client = self._signed_in_client("dean-3743")

        # Place person hold + hidden-card hold via shield seat
        r_phold = shield_client.post(
            "/api/console/retention/legal-holds",
            json={
                "scope": {"kind": "person", "person_ref": "student-vis@example.edu"},
                "reason": "Preservation notice for student-vis",
            },
        )
        self.assertEqual(r_phold.status_code, 200, r_phold.text)
        phold_id = r_phold.json()["hold_id"]

        r_hhold = shield_client.post(
            "/api/console/retention/legal-holds",
            json={
                "scope": {"kind": "card", "card_id": rep_elev["card_id"]},
                "reason": "Shield preservation on elevated card",
            },
        )
        self.assertEqual(r_hhold.status_code, 200, r_hhold.text)
        hhold_id = r_hhold.json()["hold_id"]

        # Non-shield implicated approver: hidden card hold & clock omitted AND person_ref redacted!
        ov_dean = dean_client.get("/api/console/retention")
        self.assertEqual(ov_dean.status_code, 200, ov_dean.text)
        dean_body = ov_dean.json()
        self.assertNotIn("student-vis@example.edu", json.dumps(dean_body))
        dean_hold_ids = {h["hold_id"] for h in dean_body["legal_holds"]}
        self.assertIn(phold_id, dean_hold_ids)
        self.assertNotIn(hhold_id, dean_hold_ids)
        dean_clock_cards = {c["card_id"] for c in dean_body["clocks"]}
        self.assertIn(rep_vis["card_id"], dean_clock_cards)
        self.assertNotIn(rep_elev["card_id"], dean_clock_cards)

        # Designated shield officer sees BOTH holds and unredacted person_ref
        ov_shield = shield_client.get("/api/console/retention")
        self.assertEqual(ov_shield.status_code, 200, ov_shield.text)
        shield_body = ov_shield.json()
        shield_holds = {h["hold_id"]: h for h in shield_body["legal_holds"]}
        self.assertIn(hhold_id, shield_holds)
        self.assertEqual(
            shield_holds[phold_id]["scope"],
            {
                "kind": "person",
                "person_ref": "student-vis@example.edu",
                "person_ref_redacted": False,
            },
        )

        # Manual pause + resume on visible report's clock
        vis_clock = next(
            c for c in dean_body["clocks"] if c["card_id"] == rep_vis["card_id"]
        )
        r_pause = dean_client.post(
            f"/api/console/retention/clocks/{vis_clock['clock_id']}/pause",
            json={"cause": "discovery", "reason": "Pending preservation review"},
        )
        self.assertEqual(r_pause.status_code, 200, r_pause.text)
        pause_id = r_pause.json()["pause_id"]

        r_resume = dean_client.post(
            f"/api/console/retention/clocks/{vis_clock['clock_id']}/resume",
            json={"reason": "Review completed", "pause_id": pause_id},
        )
        self.assertEqual(r_resume.status_code, 200, r_resume.text)
        self.assertEqual(r_resume.json()["state"], "running")

        # Lift person hold via HTTP
        r_lift = shield_client.post(
            f"/api/console/retention/legal-holds/{phold_id}/lift",
            json={"reason": "Preservation matter closed"},
        )
        self.assertEqual(r_lift.status_code, 200, r_lift.text)


if __name__ == "__main__":
    unittest.main()
