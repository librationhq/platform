"""Live PG18 ``spine_app`` + ``FORCE RLS`` witnesses for Post-#3444 Handoff 55M + 55Y.

Proves against real PostgreSQL 18 + restricted ``spine_app`` + ``FORCE RLS``:
  1. #3492 [P1] ``read_artifact()`` snapshot consistency under concurrent fold:
     - Runs under ``REPEATABLE READ, READ ONLY`` so a concurrent ``fold_staging``
       committing between ``_RUNTIME_READ`` and ``_proof_status`` cannot emit a
       contradictory ``proof_status="sealed"`` vs
       ``runtime_reason="artifact_proof_pending"`` response; the next call after
       fold reports ``("valid", "sealed", None)``.
  2. #3493 [P1] ``_connection()`` strict contract on real PG18 ``spine_app``:
     - Accepts live idle autocommit ``READ COMMITTED``; refuses ``REPEATABLE
       READ``, ``autocommit=False``, and closed connections with
       ``HandoffRefused("connection_contract")`` without leaking dirty ``INTRANS``.
  3. #3549 [P1] synthetic-enclosure & standing-head parity on live PG18:
     - On a non-synthetic campus (after ``tenants.synthetic: true -> false``
       cutover), ``read_artifact()``, ``read_handoffs()``, and
       ``read_card_handoff()`` ALL raise ``HandoffRefused("not_fictional", 409)``.
     - On a synthetic campus, an unrevoked non-head artifact (absent from
       ``spine.emergency_handoff_heads``) reports
       ``effective_status="revoked"``, ``runtime_reason="artifact_revoked"``
       (never ``"valid"``).
  4. Refs #3550 [P1] ``_source_stage()`` via ``read_card_handoff()`` on live PG18:
     - Quarantined ``redirect.deflection_sealed`` with unfolded
       ``redirect.contact_attempted`` -> ``"quarantined_predecessor"`` (not
       ``"awaiting_fold"``).
     - Quarantined ``redirect.deflection_sealed`` with folded
       ``redirect.contact_attempted`` -> ``"quarantined_predecessor"`` (not
       ``"ambiguous_predecessor"``).
     - Folded ``redirect.deflection_sealed`` coexisting with a quarantined
       duplicate ``redirect.deflection_sealed`` for the same ``report_ref`` ->
       ``"quarantined_predecessor"`` (not ``"eligible"``).
     - Clean control -> ``"awaiting_fold"`` before fold, ``"eligible"`` after.

Fictional data only (``example.edu``, synthetic UUIDs, ``555-01xx`` endpoints).
"""
from __future__ import annotations

import json
import pathlib
import sys
import unittest
from unittest import mock
from uuid import uuid4

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402
from psycopg.pq import TransactionStatus  # noqa: E402

from packages.spine.api.session import WitnessedOperator  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.triage import handoff  # noqa: E402


PW = "meridian-sandbox"
FICTIONAL_ENDPOINT = "-".join(("555", "0142"))


def _app_conn(tenant_id: str | None, *, autocommit: bool = True):
    dsn = make_conninfo(db_util.DSN, options="-c role=spine_app")
    conn = psycopg.connect(dsn, autocommit=autocommit)
    if tenant_id is not None:
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
        if not autocommit:
            conn.commit()
    return conn


class Post3444Handoff55m55yPgTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.su_conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.su_conn.close)

    def _fresh_fictional_tenant(self, slug_suffix: str):
        tid = str(uuid4())
        with self.su_conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, %s, %s, true)",
                (tid, f"post3444-{slug_suffix}", f"Post3444 {slug_suffix} College"),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
            ont = cur.execute(
                "SELECT release_id FROM spine.ontology_types WHERE kind='edge' LIMIT 1"
            ).fetchone()[0]
            rel = f"post3444-graph-{slug_suffix}/v1"
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, ratified_at, note) "
                "VALUES (%s, 'graph', 'founder (post3444)', '2026-12-16', 'post3444 fixture')",
                (rel,),
            )
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, ontology_release, compiled_from) "
                "VALUES (%s, %s, %s, '{\"source\":\"synthetic\",\"run\":\"post3444\"}')",
                (tid, rel, ont),
            )
            dean_oid = str(cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash) "
                "VALUES (%s, 'dean-rivera', 'Dean Rivera', crypt(%s, gen_salt('bf'))) "
                "RETURNING operator_id",
                (tid, PW),
            ).fetchone()[0])
        dean = WitnessedOperator(
            operator_id=dean_oid,
            handle="dean-rivera",
            display_name="Dean Rivera",
            tenant_id=tid,
            campus=f"post3444-{slug_suffix}",
        )
        return tid, dean

    def _artifact_body(self) -> dict:
        return {
            "request_id": str(uuid4()),
            "replaces_artifact_id": None,
            "reason": "Fictional Post-3444 standing handoff ratification.",
            "owner_handle": "dean-rivera",
            "contacts": [{"contact_ref": "campus-desk", "endpoint": FICTIONAL_ENDPOINT}],
            "template_id": handoff.TEMPLATE_ID,
            "mode": "fake_auto",
        }

    def _seed_web_report_card(self, tid: str) -> tuple[str, str]:
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
            card_id = str(cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, overlay) "
                "VALUES (%s, 'received', 'contact_attempted') RETURNING card_id",
                (tid,),
            ).fetchone()[0])
            report_id = str(cur.execute(
                "INSERT INTO spine.reports "
                "(tenant_id, card_id, source_channel, verification_tier, content_text, provenance, intake_priority) "
                "VALUES (%s, %s, 'member_web', 'unverified', 'Fictional web safety report.', '{}', 'tripwire_lexicon') "
                "RETURNING report_id",
                (tid, card_id),
            ).fetchone()[0])
        return card_id, report_id

    def test_3492_read_artifact_repeatable_read_blocks_concurrent_fold_contradiction(self):
        tid, dean = self._fresh_fictional_tenant("3492-rr")
        app = _app_conn(tid)
        self.addCleanup(app.close)

        status, art = handoff.ratify_artifact(
            app, tenant_id=tid, operator=dean, body=self._artifact_body(),
        )
        self.assertEqual(status, 201)
        aid = art["artifact_id"]

        # Intercept _proof_status so a concurrent connection folds staging AFTER
        # _RUNTIME_READ ran inside read_artifact()'s transaction.
        real_proof_status = handoff._proof_status
        seen_tx_iso: list[tuple[str, str]] = []

        def fold_between_runtime_read_and_proof_status(cur, tenant_id, row):
            iso = cur.execute("SHOW transaction_isolation").fetchone()[0]
            ro = cur.execute("SHOW transaction_read_only").fetchone()[0]
            seen_tx_iso.append((iso, ro))
            fold_conn = _app_conn(tid)
            try:
                fold_staging(fold_conn, tenant_id=tid)
            finally:
                fold_conn.close()
            return real_proof_status(cur, tenant_id, row)

        with mock.patch.object(
            handoff, "_proof_status", side_effect=fold_between_runtime_read_and_proof_status
        ):
            during_fold = handoff.read_artifact(app, tenant_id=tid, artifact_id=aid)

        self.assertEqual(seen_tx_iso, [("repeatable read", "on")])
        # Single REPEATABLE READ snapshot: both SQL and Python see pre-fold pending!
        self.assertEqual(during_fold["proof_status"], "pending")
        self.assertEqual(during_fold["runtime_reason"], "artifact_proof_pending")
        self.assertEqual(during_fold["effective_status"], "artifact_proof_pending")
        self.assertIs(app.info.transaction_status, TransactionStatus.IDLE)

        # Next call after fold sees sealed + valid cleanly.
        after_fold = handoff.read_artifact(app, tenant_id=tid, artifact_id=aid)
        self.assertEqual(after_fold["proof_status"], "sealed")
        self.assertIsNone(after_fold["runtime_reason"])
        self.assertEqual(after_fold["effective_status"], "valid")

    def test_3493_connection_contract_enforced_on_real_spine_app_connection(self):
        tid, _dean = self._fresh_fictional_tenant("3493-conn")
        ok = _app_conn(tid, autocommit=True)
        self.addCleanup(ok.close)
        handoff._connection(ok)
        self.assertIs(ok.info.transaction_status, TransactionStatus.IDLE)

        non_ac = _app_conn(tid, autocommit=False)
        self.addCleanup(non_ac.close)
        with self.assertRaises(handoff.HandoffRefused) as c1:
            handoff.read_handoffs(non_ac, tenant_id=tid)
        self.assertEqual(c1.exception.code, "connection_contract")
        self.assertIs(non_ac.info.transaction_status, TransactionStatus.IDLE)

        rr = _app_conn(tid, autocommit=True)
        self.addCleanup(rr.close)
        rr.isolation_level = psycopg.IsolationLevel.REPEATABLE_READ
        with self.assertRaises(handoff.HandoffRefused) as c2:
            handoff.read_handoffs(rr, tenant_id=tid)
        self.assertEqual(c2.exception.code, "connection_contract")

        closed_conn = _app_conn(tid, autocommit=True)
        closed_conn.close()
        with self.assertRaises(handoff.HandoffRefused) as c3:
            handoff.read_handoffs(closed_conn, tenant_id=tid)
        self.assertEqual(c3.exception.code, "connection_contract")

    def test_3549_non_synthetic_reads_refused_and_non_head_unrevoked_artifact_not_valid(self):
        tid, dean = self._fresh_fictional_tenant("3549-enc")
        app = _app_conn(tid)
        self.addCleanup(app.close)

        _, art = handoff.ratify_artifact(
            app, tenant_id=tid, operator=dean, body=self._artifact_body(),
        )
        aid = art["artifact_id"]
        fold_staging(app, tenant_id=tid)
        card_id, _ = self._seed_web_report_card(tid)

        # Control on synthetic campus: artifact is head -> valid
        head_read = handoff.read_artifact(app, tenant_id=tid, artifact_id=aid)
        self.assertEqual(head_read["effective_status"], "valid")
        self.assertIsNone(head_read["runtime_reason"])

        # Remove head row WITHOUT revoking artifact (simulates non-head unrevoked artifact)
        with self.su_conn.transaction(), self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, true)", (tid,))
            cur.execute("ALTER TABLE spine.emergency_handoff_heads DISABLE TRIGGER eh_head_guard")
            try:
                cur.execute(
                    "DELETE FROM spine.emergency_handoff_heads WHERE tenant_id=%s AND artifact_id=%s",
                    (tid, aid),
                )
            finally:
                cur.execute("ALTER TABLE spine.emergency_handoff_heads ENABLE ALWAYS TRIGGER eh_head_guard")

        non_head = handoff.read_artifact(app, tenant_id=tid, artifact_id=aid)
        self.assertEqual(non_head["effective_status"], "revoked")
        self.assertEqual(non_head["runtime_reason"], "artifact_revoked")
        self.assertIsNone(non_head["revocation"])

        # Cutover synthetic: true -> false; ALL 3 read entry points must refuse not_fictional!
        with self.su_conn.cursor() as cur:
            cur.execute("UPDATE spine.tenants SET synthetic=false WHERE tenant_id=%s", (tid,))

        for label, fn in (
            ("read_artifact", lambda: handoff.read_artifact(app, tenant_id=tid, artifact_id=aid)),
            ("read_handoffs", lambda: handoff.read_handoffs(app, tenant_id=tid)),
            ("read_card_handoff", lambda: handoff.read_card_handoff(app, tenant_id=tid, card_id=card_id)),
        ):
            with self.subTest(entry=label):
                with self.assertRaises(handoff.HandoffRefused) as caught:
                    fn()
                self.assertEqual(caught.exception.code, "not_fictional")
                self.assertEqual(caught.exception.status, 409)

    def test_3550_source_stage_classifies_quarantined_deflection_sealed_as_quarantined_predecessor(self):
        tid, _dean = self._fresh_fictional_tenant("3550-q")
        app = _app_conn(tid)
        self.addCleanup(app.close)

        actor = {"type": "system_job", "ref": "member_web_surface"}

        # Control: clean deflection_sealed + contact_attempted -> awaiting_fold, then eligible
        c_ctrl, r_ctrl = self._seed_web_report_card(tid)
        p_ctrl = {"surface": "member_web", "report_ref": r_ctrl, "_actor": actor}
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
                "VALUES (%s, %s, 'redirect.deflection_sealed', %s::jsonb)",
                (tid, c_ctrl, json.dumps(p_ctrl)),
            )
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
                "VALUES (%s, %s, 'redirect.contact_attempted', %s::jsonb)",
                (tid, c_ctrl, json.dumps(p_ctrl)),
            )
        before_fold = handoff.read_card_handoff(app, tenant_id=tid, card_id=c_ctrl)
        self.assertEqual(before_fold["eligibility"], "awaiting_fold")
        fold_staging(app, tenant_id=tid)
        after_fold = handoff.read_card_handoff(app, tenant_id=tid, card_id=c_ctrl)
        self.assertEqual(after_fold["eligibility"], "eligible")

        # Scenario 1 & 2: quarantined deflection_sealed with unfolded then folded contact_attempted
        c1, r1 = self._seed_web_report_card(tid)
        p1 = {"surface": "member_web", "report_ref": r1, "_actor": actor}
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
            cur.execute(
                "INSERT INTO spine.staging_quarantine (tenant_id, reason, staging_row) "
                "VALUES (%s, 'fictional_quarantine_test', %s::jsonb)",
                (tid, json.dumps({
                    "staging_id": str(uuid4()),
                    "literal": "redirect.deflection_sealed",
                    "payload": p1,
                })),
            )
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
                "VALUES (%s, %s, 'redirect.contact_attempted', %s::jsonb)",
                (tid, c1, json.dumps(p1)),
            )
        # Before fold: must be quarantined_predecessor (not awaiting_fold)
        r1_unfolded = handoff.read_card_handoff(app, tenant_id=tid, card_id=c1)
        self.assertEqual(r1_unfolded["eligibility"], "quarantined_predecessor")
        # After contact_attempted folds: must still be quarantined_predecessor (not ambiguous_predecessor)
        fold_staging(app, tenant_id=tid)
        r1_folded = handoff.read_card_handoff(app, tenant_id=tid, card_id=c1)
        self.assertEqual(r1_folded["eligibility"], "quarantined_predecessor")

        # Scenario 3: valid folded deflection_sealed + contact_attempted AND quarantined duplicate deflection_sealed
        c3, r3 = self._seed_web_report_card(tid)
        p3 = {"surface": "member_web", "report_ref": r3, "_actor": actor}
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
                "VALUES (%s, %s, 'redirect.deflection_sealed', %s::jsonb)",
                (tid, c3, json.dumps(p3)),
            )
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
                "VALUES (%s, %s, 'redirect.contact_attempted', %s::jsonb)",
                (tid, c3, json.dumps(p3)),
            )
        fold_staging(app, tenant_id=tid)
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
            cur.execute(
                "INSERT INTO spine.staging_quarantine (tenant_id, reason, staging_row) "
                "VALUES (%s, 'fictional_quarantine_dup', %s::jsonb)",
                (tid, json.dumps({
                    "staging_id": str(uuid4()),
                    "literal": "redirect.deflection_sealed",
                    "payload": p3,
                })),
            )
        r3_dup = handoff.read_card_handoff(app, tenant_id=tid, card_id=c3)
        self.assertEqual(r3_dup["eligibility"], "quarantined_predecessor")


if __name__ == "__main__":
    unittest.main()
