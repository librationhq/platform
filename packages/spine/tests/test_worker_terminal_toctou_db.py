"""Live PostgreSQL witnesses for #2118: worker._terminal() locked belt predicates.

Proves on real PostgreSQL (including `spine_app` RLS and two-connection concurrency)
that:
  1. A concurrent `issue_correction()` naming harmed recipients during
     `verify_export_for_terminal_seal()` causes `reterminalize` to refuse under
     the card lock instead of permanently closing the card with unconfessed harm.
  2. `issue_correction()` takes a conflicting `FOR NO KEY UPDATE` lock on
     `spine.cards`, serializing against an in-flight `commit_action("reterminalize")`.
  3. A concurrent dispatched notice arriving during `verify_export_for_terminal_seal()`
     invalidates `BACK_TO_TRIAGE` and causes `reopen_verdict_error` to refuse under
     the card lock.
  4. A concurrent zero-audience rest hold (`draft_armed`) arriving before
     `resolve_pending_proof` acquires the card lock holds the card at `rest`.
  5. A concurrent newer `ride_back_asks` row arriving during
     `verify_export_for_terminal_seal()` causes `close_unverified` to refuse under
     the card lock.
"""
from __future__ import annotations

import json
import pathlib
import shutil
import tempfile
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from unittest import mock

import psycopg

from packages.spine import worker
from packages.spine.console.holds import read_holds
from packages.spine.notify.correction import issue_correction
from packages.spine.tests import db_util
from packages.spine.tests._approved_notice_seed import seed_approved_notice_cur
from packages.spine.tests.local_tsa import _generate_local_tsa

NOW = datetime(2026, 12, 6, 12, 0, tzinfo=timezone.utc)


class WorkerTerminalToctouDbTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        tsa = tempfile.mkdtemp(prefix="libration-terminal-toctou-tsa-")
        cls.addClassCleanup(shutil.rmtree, tsa, ignore_errors=True)
        _generate_local_tsa(tsa)
        sign, _ = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": tsa})
        cls.sign = staticmethod(sign)
        with open(pathlib.Path(tsa) / "ca.crt", "rb") as fh:
            cls.ca = fh.read()

    def _campus(self, tenant: str, slug: str):
        """Create a synthetic tenant and return `(admin_conn, app_conn, concurrent_conn)`."""
        admin = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(admin.close)
        with admin.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, %s, %s, true)",
                (tenant, slug, f"{slug} (synthetic)"),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant,))

        conns = []
        for _ in range(2):
            c = psycopg.connect(db_util.DSN, autocommit=True)
            self.addCleanup(c.close)
            with c.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant,))
                cur.execute("SET ROLE spine_app")
            conns.append(c)
        return admin, conns[0], conns[1]

    @staticmethod
    def _stage(conn, tenant: str, card: str, literal: str, payload: dict) -> None:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
                "VALUES (%s, %s, %s, %s)",
                (tenant, card, literal, json.dumps(payload)),
            )

    @staticmethod
    def _base(conn, tenant: str, card: str) -> str:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT base FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                (tenant, card),
            )
            return cur.fetchone()[0]

    @staticmethod
    def _staged_count(conn, tenant: str, literal: str) -> int:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal = %s",
                (tenant, literal),
            )
            return cur.fetchone()[0]

    def _seed_reopened_ready(self, admin, tenant: str) -> tuple[str, str]:
        """Seed a reopened card whose one confession completed and reached its harmed person."""
        release = f"toctou-return/{tenant[-4:]}"
        member = f"toctou-{uuid.uuid4().hex[:8]}"
        correction_id = str(uuid.uuid4())
        with admin.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, resolve, protect, overlay, "
                "prior_terminal, created_at) VALUES (%s, 'reopened_for_correction', "
                "'verified_resolved', 'protect_complete', 'none', 'resolved', %s) "
                "RETURNING card_id::text",
                (tenant, NOW),
            )
            card = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx, status) "
                "VALUES (%s, %s, 0, 'served')",
                (tenant, card),
            )
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, ratified_at, note) "
                "VALUES (%s, 'graph', 'founder (fixture)', '2026-08-07', 'fictional toctou') "
                "ON CONFLICT (release_id) DO NOTHING",
                (release,),
            )
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, "
                "relation, valid_from, source, as_of, mirrored_at) "
                "VALUES (%s, %s, 'space-toctou', 'residence', %s, 'sis.housing', %s, %s) "
                "RETURNING membership_id::text",
                (tenant, member, NOW - timedelta(days=30), NOW - timedelta(hours=1), NOW),
            )
            trace = [{"reason_refs": [cur.fetchone()[0]], "high_need": False}]
            cur.execute(
                "INSERT INTO spine.impact_snapshots (tenant_id, card_id, criteria_version, "
                "graph_release_ref, memberships_digest, threshold_versions, recipient_count, "
                "inclusion_traces, harm_correction) "
                "VALUES (%s, %s, 'criteria/v1', %s, %s, '{}', 1, %s, true) "
                "RETURNING snapshot_id::text",
                (tenant, card, release, b"\x00" * 32, json.dumps(trace)),
            )
            snapshot = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, reason, "
                "rendering_hash, artifact) VALUES (%s, %s, 'fictional-dean', "
                "'fictional confession', '\\x00'::bytea, %s::jsonb) RETURNING approval_id",
                (tenant, card, json.dumps({"snapshot_id": snapshot})),
            )
            cur.execute(
                "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, state, "
                "owner_ref, approval_id, expiry, harm_correction, correction_event_id) "
                "VALUES (%s, %s, 0, 'notice_resolved', 'facilities-day', %s, "
                "%s, true, %s) RETURNING notice_id::text",
                (tenant, card, cur.fetchone()[0], NOW + timedelta(days=2), correction_id),
            )
            notice = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.delivery_projections (tenant_id, notice_id, "
                "recipient_ref, channel, state) VALUES (%s, %s, %s, 'sms', 'gateway_accepted')",
                (tenant, notice, member),
            )
        self._stage(admin, tenant, card, "understand.pipeline_completed", {
            "degraded": False,
            "_actor": {"type": "ai_run", "ref": "understand.pipeline"},
        })
        self._stage(admin, tenant, card, "card.reopened", {
            "prior_terminal": "resolved", "reason": "fictional harm review",
            "_actor": {"type": "human", "ref": "fictional-dean"},
        })
        self._stage(admin, tenant, card, "notice.resolved", {
            "notice_id": notice, "actor_ref": "fictional-dean",
            "reason": "fictional confession reached", "held_rows_withdrawn": 0,
            "_actor": {"type": "human", "ref": "fictional-dean"},
        })
        worker.beat(admin, tenant_id=tenant, sign=self.sign, now=NOW)
        with admin.cursor() as cur:
            cur.execute(
                "SELECT event_id::text FROM spine.events WHERE tenant_id = %s "
                "AND card_id = %s AND literal = 'understand.pipeline_completed' LIMIT 1",
                (tenant, card),
            )
            event_id = cur.fetchone()[0]
        return card, event_id

    def test_concurrent_issue_correction_during_export_prevents_reterminalize(self):
        """Real issue_correction() committing during verify_export_for_terminal_seal() holds reterminalize."""
        tenant = "00000000-0000-4000-8000-000000211801"
        admin, conn, conn2 = self._campus(tenant, "toctou-reterminalize-corr")
        card, event_id = self._seed_reopened_ready(admin, tenant)
        with admin.cursor() as cur:
            signed_notice = seed_approved_notice_cur(cur, tenant, card)
        real_verify = worker.verify_export_for_terminal_seal

        def issue_during_export(*args, **kwargs):
            issue_correction(
                conn2, tenant_id=tenant, card_id=card, corrects_event_id=event_id,
                reason="fictional additional harmed resident found during export",
                actor_ref="fictional-dean",
                harmed_recipients=["fictional-harmed-2"],
                corrects_notice_id=signed_notice,
            )
            return real_verify(*args, **kwargs)

        with mock.patch.object(
            worker, "verify_export_for_terminal_seal", side_effect=issue_during_export
        ):
            out = worker.beat(
                conn, tenant_id=tenant, sign=self.sign,
                trusted_ca_pem=self.ca, now=NOW,
            )
        self.assertEqual(out["errors"], {}, out)
        self.assertEqual(out["terminal"], {
            "resolved": 0, "returned": 0,
            "held": [{"card_id": card, "layer": "guard", "detail": "reterminalize"}],
        })
        self.assertEqual(self._base(conn, tenant, card), "reopened_for_correction")
        self.assertEqual(self._staged_count(conn, tenant, "card.reterminalized"), 0)
        holds = [(h.reason, h.people)
                 for h in read_holds(conn, tenant_id=tenant, card_id=card).correction_holds]
        self.assertEqual(holds, [("correction_not_sealed", 1)])

        # Next beat folds the staged correction; the card STILL stays reopened awaiting confession.
        out2 = worker.beat(
            conn, tenant_id=tenant, sign=self.sign,
            trusted_ca_pem=self.ca, now=NOW,
        )
        self.assertEqual(out2["errors"], {}, out2)
        self.assertEqual(out2["terminal"]["returned"], 0)
        self.assertEqual(self._base(conn, tenant, card), "reopened_for_correction")
        holds2 = [(h.reason, h.people)
                  for h in read_holds(conn, tenant_id=tenant, card_id=card).correction_holds]
        self.assertEqual(holds2, [("awaiting_confession", 1)])

    def test_issue_correction_conflicts_with_card_lock_during_reterminalize(self):
        """issue_correction() must contend on spine.cards FOR NO KEY UPDATE."""
        tenant = "00000000-0000-4000-8000-000000211802"
        admin, conn, conn2 = self._campus(tenant, "toctou-issue-corr-lock")
        card, event_id = self._seed_reopened_ready(admin, tenant)
        with admin.cursor() as cur:
            signed_notice = seed_approved_notice_cur(cur, tenant, card)

        with conn.transaction():
            conn.execute(
                "SELECT 1 FROM spine.cards WHERE tenant_id = %s AND card_id = %s "
                "FOR NO KEY UPDATE",
                (tenant, card),
            )
            conn2.execute("SET lock_timeout = '150ms'")
            try:
                with self.assertRaises(psycopg.errors.LockNotAvailable):
                    issue_correction(
                        conn2, tenant_id=tenant, card_id=card,
                        corrects_event_id=event_id,
                        reason="fictional concurrent correction",
                        actor_ref="fictional-dean",
                        harmed_recipients=["fictional-harmed-3"],
                        corrects_notice_id=signed_notice,
                    )
            finally:
                conn2.execute("SET lock_timeout = '0'")

        # Once the card lock releases, issue_correction() commits cleanly.
        self.assertTrue(issue_correction(
            conn2, tenant_id=tenant, card_id=card, corrects_event_id=event_id,
            reason="fictional correction after lock release",
            actor_ref="fictional-dean",
            harmed_recipients=["fictional-harmed-3"],
            corrects_notice_id=signed_notice,
        ))

    def test_concurrent_dispatched_notice_during_export_prevents_reopen_verdict_error(self):
        """A notice dispatched and ended during verify_export_for_terminal_seal() invalidates BACK_TO_TRIAGE."""
        tenant = "00000000-0000-4000-8000-000000211803"
        admin, conn, conn2 = self._campus(tenant, "toctou-verdict-error")
        with admin.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, resolve, protect, overlay, "
                "prior_terminal, created_at) VALUES (%s, 'reopened_for_correction', 'in_progress', "
                "'protect_complete', 'none', 'closed_not_campus', %s) RETURNING card_id::text",
                (tenant, NOW),
            )
            card = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx, status) "
                "VALUES (%s, %s, 0, 'served')",
                (tenant, card),
            )
        self._stage(admin, tenant, card, "understand.pipeline_completed", {
            "degraded": False,
            "_actor": {"type": "ai_run", "ref": "understand.pipeline"},
        })
        self._stage(admin, tenant, card, "card.reopened", {
            "prior_terminal": "closed_not_campus", "reason": "fictional verdict error",
            "_actor": {"type": "human", "ref": "fictional-dean"},
        })
        worker.beat(admin, tenant_id=tenant, sign=self.sign, now=NOW)
        real_verify = worker.verify_export_for_terminal_seal

        def dispatch_during_export(*args, **kwargs):
            with conn2.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, "
                    "reason, rendering_hash, artifact) VALUES (%s, %s, 'fictional-dean', "
                    "'fictional notice', '\\x00'::bytea, '{}'::jsonb) RETURNING approval_id",
                    (tenant, card),
                )
                cur.execute(
                    "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, state, "
                    "owner_ref, approval_id, expiry) VALUES (%s, %s, 0, 'notice_resolved', "
                    "'facilities-day', %s, %s)",
                    (tenant, card, cur.fetchone()[0], NOW + timedelta(days=2)),
                )
            return real_verify(*args, **kwargs)

        with mock.patch.object(
            worker, "verify_export_for_terminal_seal", side_effect=dispatch_during_export
        ):
            out = worker.beat(
                conn, tenant_id=tenant, sign=self.sign,
                trusted_ca_pem=self.ca, now=NOW,
            )
        self.assertEqual(out["errors"], {}, out)
        self.assertEqual(out["terminal"], {
            "resolved": 0, "returned": 0,
            "held": [{"card_id": card, "layer": "guard", "detail": "reopen_verdict_error"}],
        })
        self.assertEqual(self._base(conn, tenant, card), "reopened_for_correction")
        self.assertEqual(self._staged_count(conn, tenant, "card.reterminalized"), 0)

    def test_concurrent_rest_hold_before_resolve_pending_proof_lock_holds_at_rest(self):
        """A draft_armed rest hold arriving before resolve_pending_proof locks holds at rest."""
        tenant = "00000000-0000-4000-8000-000000211804"
        admin, conn, conn2 = self._campus(tenant, "toctou-rest-hold")
        with admin.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, resolve, protect, overlay, created_at) "
                "VALUES (%s, 'active', 'verified_resolved', 'protect_complete', 'none', %s) "
                "RETURNING card_id::text",
                (tenant, NOW),
            )
            card = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx, status, "
                "discharge_reason, discharged_by) VALUES (%s, %s, 0, 'discharged', "
                "'fictional zero audience', 'fictional-dean')",
                (tenant, card),
            )
            cur.execute(
                "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, state, "
                "owner_ref) VALUES (%s, %s, 0, 'pending_approval', 'facilities-day') "
                "RETURNING notice_id::text",
                (tenant, card),
            )
            notice = cur.fetchone()[0]
        self._stage(admin, tenant, card, "understand.pipeline_completed", {
            "degraded": False,
            "_actor": {"type": "ai_run", "ref": "understand.pipeline"},
        })
        worker.beat(admin, tenant_id=tenant, sign=self.sign, now=NOW)
        real_commit = worker.commit_action
        armed = {"done": False}

        def arm_before_commit(*args, **kwargs):
            if not armed["done"] and len(args) >= 4 and args[3] == "resolve_pending_proof":
                armed["done"] = True
                with conn2.cursor() as cur:
                    cur.execute(
                        "INSERT INTO spine.outbox (tenant_id, side_effect_type, payload_ref) "
                        "VALUES (%s, 'notice.dispatch', jsonb_build_object('notice_id', %s::text))",
                        (tenant, notice),
                    )
            return real_commit(*args, **kwargs)

        with mock.patch.object(worker, "commit_action", side_effect=arm_before_commit):
            out = worker.beat(
                conn, tenant_id=tenant, sign=self.sign,
                trusted_ca_pem=self.ca, now=NOW,
            )
        self.assertEqual(out["errors"], {}, out)
        self.assertEqual(out["terminal"], {
            "resolved": 0, "returned": 0,
            "held": [{"card_id": card, "layer": "rest", "detail": f"draft_armed {notice}"}],
        })
        self.assertEqual(self._base(conn, tenant, card), "active")
        self.assertEqual(self._staged_count(conn, tenant, "card.proof_finalized"), 0)

    def test_concurrent_newer_ask_during_export_prevents_close_unverified(self):
        """A newer non-lapsed ride-back ask arriving during verify_export_for_terminal_seal() holds close_unverified."""
        tenant = "00000000-0000-4000-8000-000000211805"
        admin, conn, conn2 = self._campus(tenant, "toctou-close-unverified")
        with admin.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, resolve, protect, overlay, created_at) "
                "VALUES (%s, 'active', 'work_done', 'protect_complete', 'none', %s) "
                "RETURNING card_id::text",
                (tenant, NOW),
            )
            card = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx, status) "
                "VALUES (%s, %s, 0, 'served')",
                (tenant, card),
            )
            cur.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
                "reporter_ref, verification_tier, shield_level, content_text, "
                "provenance, intake_priority) VALUES (%s, %s, 'member_web', "
                "'fictional.reporter@example.edu', 'unverified', 'default', "
                "'fictional entrance issue', '{}', 'normal') RETURNING report_id::text",
                (tenant, card),
            )
            report = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, reason, "
                "rendering_hash, artifact) VALUES (%s, %s, 'fictional-dean', "
                "'fictional ride-back 1', '\\x00'::bytea, '{}'::jsonb) "
                "RETURNING approval_id::text",
                (tenant, card),
            )
            approval_1 = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.ride_back_asks (tenant_id, card_id, report_id, "
                "approval_id, leaf, channel, state, window_ends_at, created_at) "
                "VALUES (%s, %s, %s, %s, 'access.entrance', 'sms', 'lapsed', %s, %s)",
                (tenant, card, report, approval_1,
                 NOW - timedelta(hours=1), NOW - timedelta(hours=74)),
            )
        self._stage(admin, tenant, card, "understand.pipeline_completed", {
            "degraded": False,
            "_actor": {"type": "ai_run", "ref": "understand.pipeline"},
        })
        worker.beat(admin, tenant_id=tenant, sign=self.sign, now=NOW)
        real_verify = worker.verify_export_for_terminal_seal

        def supersede_ask_during_export(*args, **kwargs):
            with conn2.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, "
                    "reason, rendering_hash, artifact) VALUES (%s, %s, 'fictional-dean', "
                    "'fictional ride-back 2', '\\x00'::bytea, '{}'::jsonb) "
                    "RETURNING approval_id::text",
                    (tenant, card),
                )
                approval_2 = cur.fetchone()[0]
                cur.execute(
                    "INSERT INTO spine.ride_back_asks (tenant_id, card_id, report_id, "
                    "approval_id, leaf, channel, state, why, created_at) "
                    "VALUES (%s, %s, %s, %s, 'access.entrance', 'sms', 'withdrawn', "
                    "'fictional superseded during export', %s)",
                    (tenant, card, report, approval_2, NOW),
                )
            return real_verify(*args, **kwargs)

        with mock.patch.object(
            worker, "verify_export_for_terminal_seal", side_effect=supersede_ask_during_export
        ):
            out = worker.beat(
                conn, tenant_id=tenant, sign=self.sign,
                trusted_ca_pem=self.ca, now=NOW,
            )
        self.assertEqual(out["errors"], {}, out)
        self.assertEqual(out["terminal"], {
            "resolved": 0, "returned": 0,
            "held": [{"card_id": card, "layer": "guard", "detail": "close_unverified"}],
        })
        self.assertEqual(self._base(conn, tenant, card), "active")
        self.assertEqual(self._staged_count(conn, tenant, "verification.unobtainable"), 0)


if __name__ == "__main__":
    unittest.main()
