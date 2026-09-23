"""An approval binds the review the operator actually received.

Regression basis: ARCHITECTURE.md §5.6 and D-086 content binding. These
HTTP tests use the existing fictional instruction fixture and real database.
No provider sends occur. The first test reproduces the reason-only bypass
without depending on the proposed review endpoint existing.
"""
import os
import base64
import json
import tempfile
import unittest
import uuid
from concurrent.futures import ThreadPoolExecutor
from threading import Event
from time import monotonic
from unittest.mock import patch

import psycopg
from fastapi.testclient import TestClient

from packages.spine.api.app import app
from packages.spine.api.session import _secret
from packages.spine.notify.approval_review import safe_view, opened_commitment
from packages.spine.tests import test_console_instruction as fixtures
from packages.spine.tests import db_util
from packages.spine.notify import compose
from packages.spine.notify.draft import _assess
from packages.spine.notify.draft import assess_and_draft


def prepare_approval_review_fixture(cls):
    """Seed one already-created fictional database for the review fixtures."""
    T1, RELEASE = fixtures.T1, fixtures.RELEASE
    os.environ["SPINE_DATABASE_URL"] = db_util.DSN
    os.environ["SPINE_TENANT_ID"] = T1
    # A FIXED signing secret so sign-in is deterministic (the reason
    # `test_console_approve.py` records: unset, the module signs with an
    # ephemeral per-run key).
    os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
    from fastapi.testclient import TestClient

    from packages.spine.api.app import app
    cls.client = TestClient(app)
    cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
    with cls.conn.cursor() as cur:
        cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
        cur.execute("SELECT release_id FROM spine.ontology_types "
                    "WHERE kind='edge' LIMIT 1")
        cls.ontology = cur.fetchone()[0]
        cur.execute(
            "INSERT INTO spine.releases (release_id, kind, ratified_by, "
            "ratified_at, note) VALUES (%s,'graph','founder (D-086 piece "
            "3)','2026-08-12','the instruction campus') "
            "ON CONFLICT DO NOTHING", (RELEASE,))
        cur.execute(
            "INSERT INTO spine.graph_releases (tenant_id, release_id, "
            "ontology_release, compiled_from) VALUES (%s,%s,%s,%s) "
            "ON CONFLICT DO NOTHING",
            (T1, RELEASE, cls.ontology,
             '{"source":"synthetic fixture","ingestion_run":"instr"}'))
        cur.execute(
            "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
            "ontology_release, node_id, node_type, label, "
            "epistemic_class, provenance) VALUES (%s,%s,%s,"
            "'space-instr-1','space','Cadwell Commons','asserted_fact',"
            "'{\"source_document\":\"plan.pdf\"}') ON CONFLICT DO NOTHING",
            (T1, RELEASE, cls.ontology))


class ApprovalReview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        prepare_approval_review_fixture(cls)

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    setUp = fixtures.InstructionRoute.setUp
    _drafted = fixtures.InstructionRoute._drafted
    _sign_in = fixtures.InstructionRoute._sign_in
    _type = fixtures.InstructionRoute._type

    def _review(self, notice):
        response = self.client.post(
            f"/api/console/notices/{notice}/approval-review",
            json={"reason":"Reviewed these words and this audience."})
        self.assertEqual(response.status_code, 200, response.text)
        outer = response.json()
        self.__dict__.setdefault("action_reviews", {})[outer["approval"]["commitment"]] = outer["commitment"]
        return outer["approval"]

    def test_review_withholds_restricted_data_for_small_and_larger_audiences(self):
        # Real declarations through the production assessor, never hand-made
        # artifact flags. A witnessed identity is not a graph-role grant.
        ordinary_card, ordinary = self._drafted()
        self._sign_in()
        ordinary_review = self._review(ordinary)
        for count in (1, 6):
            target = f"space-private-review-{count}"
            self.conn.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, epistemic_class, "
                "provenance) VALUES (%s,%s,%s,%s,'space','Cadwell Commons',"
                "'asserted_fact','{\"source_document\":\"plan.pdf\"}')",
                (fixtures.T1, fixtures.RELEASE, self.ontology, target))
            card = self.conn.execute(
                "INSERT INTO spine.cards (tenant_id, base) VALUES (%s,'triaged') "
                "RETURNING card_id", (fixtures.T1,)).fetchone()[0]
            references = []
            for index in range(count):
                reference = self.conn.execute(
                    "INSERT INTO spine.declared_dependencies "
                    "(tenant_id,member_ref,target_ref,target_kind,relation,placed_at) "
                    "VALUES (%s,%s,%s,'space','I depend on this entrance',%s) "
                    "RETURNING dep_id",
                    (fixtures.T1, f"private-review-{count}-{index}",
                     target, fixtures.NOW)).fetchone()[0]
                references.append(str(reference))
            drafted = assess_and_draft(
                self.conn, tenant_id=fixtures.T1, card_id=str(card),
                entities=[target], owner_ref="ops-lead", now=fixtures.NOW)
            for actor in ("ops-lead", "dean-rivera"):
                with self.subTest(count=count, actor=actor):
                    self.assertEqual(self._sign_in(handle=actor).status_code, 200)
                    review = self._review(drafted["notice_id"])
                    self.assertNotIn("artifact", review)
                    self.assertNotIn("snapshot_digest", review)
                    self.assertEqual(set(review), set(ordinary_review))
                    self.assertEqual(set(review["view"]), set(ordinary_review["view"]))
                    self.assertEqual(review["view"]["recipient_count"], count)
                    serialized = str(review)
                    for forbidden in ("declared", "high_need", "criteria_trace",
                                      "sample", *references):
                        self.assertNotIn(forbidden, serialized)
            self._assert_unsigned(str(card), drafted["notice_id"])
        self._assert_unsigned(ordinary_card, ordinary)

    def _approve(self, notice, review):
        return self.client.post(
            f"/api/console/notices/{notice}/approve",
            json={"reason": "Reviewed these words and this audience.",
                  "review_commitment": review["commitment"],
                  "action_commitment":self.action_reviews.get(review["commitment"], "0" * 64)})

    def _assert_unusable_review(self, response):
        self.assertEqual(response.status_code, 409, response.text)
        self.assertEqual(response.json()["detail"],
                         "This review cannot be used for this approval. "
                         "This attempt did not record an approval. "
                         "Review it again before confirming.")

    def _assert_unsigned(self, card, notice):
        with self.conn.cursor() as cur:
            cur.execute("SELECT state, approval_id FROM spine.notices "
                        "WHERE tenant_id=%s AND notice_id=%s",
                        (fixtures.T1, notice))
            self.assertEqual(cur.fetchone(), ("draft", None))
            cur.execute("SELECT count(*) FROM spine.approvals "
                        "WHERE tenant_id=%s AND card_id=%s",
                        (fixtures.T1, card))
            self.assertEqual(cur.fetchone()[0], 0)
            cur.execute("SELECT count(*) FROM spine.event_staging "
                        "WHERE tenant_id=%s AND card_id=%s "
                        "AND literal='notice.approved'", (fixtures.T1, card))
            self.assertEqual(cur.fetchone()[0], 0)

    def test_reason_only_cannot_approve_unreviewed_replacement(self):
        card, notice = self._drafted()
        self.assertEqual(self._sign_in().status_code, 200)
        self.assertEqual(self._type(notice, line=fixtures.LINE).status_code, 200)
        shown = self.client.get(f"/api/console/cards/{card}/notices")
        self.assertIn(fixtures.LINE, shown.text)
        replacement = "Use the Cadwell Commons entrance until this is cleared."
        self.assertEqual(self._type(notice, line=replacement).status_code, 200)
        response = self.client.post(
            f"/api/console/notices/{notice}/approve",
            json={"reason": "Reviewed the displayed instruction."})
        self.assertEqual(response.status_code, 422, response.text)
        self._assert_unsigned(card, notice)

    def test_review_requires_a_session_and_missing_notice_is_flat(self):
        card, notice = self._drafted()
        response = self.client.get(
            f"/api/console/notices/{notice}/approval-review")
        self.assertEqual(response.status_code, 401, response.text)
        self.assertEqual(self._sign_in().status_code, 200)
        missing = self.client.get(
            f"/api/console/notices/{uuid.uuid4()}/approval-review")
        self.assertEqual(missing.status_code, 404, missing.text)
        self._assert_unsigned(card, notice)

    def test_second_operator_cannot_replace_the_first_operators_review(self):
        card, notice = self._drafted()
        self.assertEqual(self._sign_in().status_code, 200)
        self.assertEqual(self._type(notice, line=fixtures.LINE).status_code, 200)
        review = self._review(notice)
        self.assertIn(fixtures.LINE, review["view"]["rendered_body"])
        other = TestClient(app)
        self.assertEqual(other.post(
            "/api/console/session/login",
            json={"handle": "ops-lead", "password": fixtures.PW}
        ).status_code, 200)
        replacement = "Use the Cadwell Commons entrance until this is cleared."
        self.assertEqual(other.post(
            f"/api/console/notices/{notice}/instruction",
            json={"line": replacement}).status_code, 200)
        refused = self._approve(notice, review)
        self.assertEqual(refused.status_code, 409, refused.text)
        self._assert_unsigned(card, notice)

    def test_unchanged_review_seals_the_exact_artifact_and_witnessed_actor(self):
        card, notice = self._drafted()
        self.assertEqual(self._sign_in().status_code, 200)
        self.assertEqual(self._type(notice, line=fixtures.LINE).status_code, 200)
        review = self._review(notice)
        self.assertEqual(review["notice_id"], notice)
        self.assertEqual(review["approver_ref"], fixtures.SEAT)
        approved = self._approve(notice, review)
        self.assertEqual(approved.status_code, 200, approved.text)
        with self.conn.cursor() as cur:
            cur.execute("SELECT approver_ref, artifact FROM spine.approvals "
                        "WHERE tenant_id=%s AND card_id=%s",
                        (fixtures.T1, card))
            rows = cur.fetchall()
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0][0], fixtures.SEAT)
            self.assertEqual(safe_view(rows[0][1]), review["view"])
            cur.execute("SELECT payload FROM spine.event_staging "
                        "WHERE tenant_id=%s AND card_id=%s "
                        "AND literal='notice.approved'", (fixtures.T1, card))
            payload = cur.fetchone()[0]
            self.assertEqual(payload["review_commitment"], review["commitment"])

    def test_review_from_another_notice_is_not_transferable(self):
        first_card, first = self._drafted()
        second_card, second = self._drafted()
        self.assertEqual(self._sign_in().status_code, 200)
        first_review = self._review(first)
        approved = self._approve(first, first_review)
        self.assertEqual(approved.status_code, 200, approved.text)
        retained = self.conn.execute(
            "SELECT approval_id, artifact FROM spine.approvals "
            "WHERE tenant_id=%s AND card_id=%s",
            (fixtures.T1, first_card)).fetchall()
        self.assertEqual(len(retained), 1)
        refused = self._approve(second, first_review)
        self._assert_unsigned(second_card, second)
        # A successful, unrelated approval survives this refused attempt.
        self.assertEqual(self.conn.execute(
            "SELECT approval_id, artifact FROM spine.approvals "
            "WHERE tenant_id=%s AND card_id=%s",
            (fixtures.T1, first_card)).fetchall(), retained)
        self._assert_unusable_review(refused)

    def test_hidden_rendering_change_requires_a_new_review(self):
        card, notice = self._drafted()
        self._sign_in()
        review = self._review(notice)
        with patch.object(compose, "K_THRESHOLD", compose.K_THRESHOLD + 1):
            # The visible projection is identical; the complete retained
            # artifact changes. Snapshot identity alone would miss this.
            changed = self._review(notice)
            self.assertEqual(changed["view"], review["view"])
            self.assertNotEqual(changed["commitment"], review["commitment"])
            self.assertEqual(self._approve(notice, review).status_code, 409)
        self._assert_unsigned(card, notice)

    def test_key_rotation_stales_review_without_changing_visible_content(self):
        card, notice = self._drafted()
        self._sign_in()
        review = self._review(notice)
        with patch.dict(os.environ, {"SPINE_SESSION_SECRET": "rotated-fictional-key"}):
            self._sign_in()  # A valid session under the newly seated key.
            refused = self._approve(notice, review)
            self._assert_unsigned(card, notice)
            fresh = self._review(notice)
            self.assertEqual(fresh["view"], review["view"])
            # Key rotation changed the binding, not the notice or audience.
            self._assert_unusable_review(refused)
            self.assertEqual(self._approve(notice, fresh).status_code, 200)

    def test_opening_is_private_immutable_and_reconstructs_without_live_key(self):
        from packages.spine.store.fold import fold_staging
        from packages.spine.store.anchor import checkpoint_card, local_tsa_signer
        from packages.spine.tests.test_proof_export import _generate_local_tsa

        card, notice = self._drafted()
        self._sign_in()
        review = self._review(notice)
        response = self._approve(notice, review)
        self.assertEqual(response.status_code, 200, response.text)
        artifact, digest, opening = self.conn.execute(
            "SELECT artifact, snapshot_digest, review_opening FROM spine.approvals "
            "WHERE tenant_id=%s AND card_id=%s", (fixtures.T1, card)).fetchone()
        self.assertEqual(len(opening), 32)
        self.assertEqual(self.conn.execute(
            "SELECT count(*) FROM spine.schema_migrations WHERE version='0124'"
        ).fetchone()[0], 1)
        payload = self.conn.execute(
            "SELECT payload FROM spine.event_staging WHERE tenant_id=%s AND "
            "card_id=%s AND literal='notice.approved'", (fixtures.T1, card)).fetchone()[0]
        # Uses retained values only; no current key, live renderer or database
        # lookup is involved in this reconstruction.
        private_review = {**payload["review_terms"], "artifact": artifact,
                          "snapshot_digest": bytes(digest).hex()}
        self.assertEqual(opened_commitment(private_review, bytes(opening)),
                         review["commitment"])
        with self.assertRaises(psycopg.Error):
            self.conn.execute("UPDATE spine.approvals SET review_opening=%s "
                              "WHERE tenant_id=%s AND card_id=%s",
                              (b"x" * 32, fixtures.T1, card))
        with self.assertRaises(psycopg.errors.CheckViolation):
            self.conn.execute(
                "INSERT INTO spine.approvals (tenant_id,card_id,approver_ref,"
                "reason,rendering_hash,artifact,snapshot_digest,review_opening) "
                "SELECT tenant_id,card_id,approver_ref,reason,rendering_hash,"
                "artifact,snapshot_digest,%s FROM spine.approvals WHERE "
                "tenant_id=%s AND card_id=%s", (b"bad", fixtures.T1, card))
        fold_staging(self.conn, tenant_id=fixtures.T1)
        with tempfile.TemporaryDirectory(prefix="approval-review-tsa-") as tsa:
            _generate_local_tsa(tsa)
            checkpoint_card(self.conn, tenant_id=fixtures.T1, card_id=card,
                            sign=local_tsa_signer(tsa))
        export = self.client.get(f"/api/console/cards/{card}/export")
        self.assertEqual(export.status_code, 200, export.text)
        reads = [json.dumps(review), response.text, export.text,
                 self.client.get(f"/api/console/cards/{card}/ledger").text,
                 self.client.get(f"/api/console/cards/{card}/notices").text]
        reads.extend(base64.b64decode(event["canonical_bytes"]).decode()
                     for event in export.json()["events"])
        for read in reads:
            for private_value in ("review_opening", '"opening"',
                                  bytes(opening).hex(),
                                  base64.b64encode(opening).decode(),
                                  bytes(digest).hex()):
                self.assertNotIn(private_value, read)

    def test_existing_internal_approval_has_no_review_opening(self):
        card, notice = self._drafted()
        compose.record_approval(self.conn, tenant_id=fixtures.T1,
                                notice_id=notice, approver_ref=fixtures.SEAT,
                                reason="Existing internal authority.")
        opening = self.conn.execute(
            "SELECT review_opening FROM spine.approvals WHERE tenant_id=%s "
            "AND card_id=%s", (fixtures.T1, card)).fetchone()[0]
        self.assertIsNone(opening)

    def test_session_change_requires_the_new_operator_to_review(self):
        card, notice = self._drafted()
        self.assertEqual(self._sign_in().status_code, 200)
        review = self._review(notice)
        self.assertEqual(self._sign_in(handle="ops-lead").status_code, 200)
        refused = self._approve(notice, review)
        self._assert_unsigned(card, notice)
        self.assertEqual(self._review(notice)["view"], review["view"])
        self._assert_unusable_review(refused)

    def _connection(self):
        connection = psycopg.connect(db_util.DSN, autocommit=True)
        connection.execute("SELECT set_config('app.tenant_id',%s,false)",
                           (fixtures.T1,))
        return connection

    def _wait_for_blocker(self, waiting, blocker):
        deadline = monotonic() + 5
        blockers = []
        while monotonic() < deadline:
            blockers = self.conn.execute("SELECT pg_blocking_pids(%s)",
                                        (waiting.info.backend_pid,)).fetchone()[0]
            if blocker.info.backend_pid in blockers:
                return
            Event().wait(0.01)
        self.fail(f"No measured lock wait: blockers={blockers}")

    def _seal(self, connection, card):
        return _assess(connection, tenant_id=fixtures.T1, card_id=card,
                       entities=["space-instr-1"], now=fixtures.NOW)

    def _sign(self, connection, notice, review):
        return compose.record_approval(
            connection, tenant_id=fixtures.T1, notice_id=notice,
            approver_ref=fixtures.SEAT, reason="Reviewed the exact evidence.",
            review_commitment=review["commitment"], review_key=_secret())

    def test_concurrent_snapshot_winner_refuses_old_same_count_review(self):
        card, notice = self._drafted()
        self._sign_in()
        review = self._review(notice)
        with self._connection() as writer, self._connection() as signer:
            with ThreadPoolExecutor(max_workers=1) as pool:
                with writer.transaction():
                    newer = self._seal(writer, card)
                    self.assertEqual(newer["recipient_count"],
                                     review["view"]["recipient_count"])
                    signing = pool.submit(self._sign, signer, notice, review)
                    self._wait_for_blocker(signer, writer)
                with self.assertRaisesRegex(
                        ValueError, "This attempt did not record an approval"):
                    signing.result(timeout=5)
        self._assert_unsigned(card, notice)

    def test_approval_winner_serializes_snapshot_insert_until_commit(self):
        card, notice = self._drafted()
        self._sign_in()
        review = self._review(notice)
        entered, release = Event(), Event()
        original = compose.rendering_artifact

        def pause_render(connection, **kwargs):
            artifact = original(connection, **kwargs)
            entered.set()
            if not release.wait(5):
                raise RuntimeError("test failed to release approval")
            return artifact

        with self._connection() as signer, self._connection() as writer:
            with ThreadPoolExecutor(max_workers=2) as pool:
                with patch.object(compose, "rendering_artifact", pause_render):
                    signing = pool.submit(self._sign, signer, notice, review)
                    try:
                        self.assertTrue(entered.wait(5))
                        inserting = pool.submit(self._seal, writer, card)
                        self._wait_for_blocker(writer, signer)
                    finally:
                        release.set()
                    signing.result(timeout=5)
                    newer = inserting.result(timeout=5)
        self.assertNotEqual(newer["snapshot_id"], review["view"]["snapshot_id"])
        artifact = self.conn.execute(
            "SELECT artifact FROM spine.approvals WHERE tenant_id=%s AND card_id=%s",
            (fixtures.T1, card)).fetchone()[0]
        self.assertEqual(safe_view(artifact), review["view"])

    def test_approval_winner_blocks_instruction_change_and_seals_coherent_words(self):
        card, notice = self._drafted()
        self._sign_in()
        self._type(notice, line=fixtures.LINE)
        review = self._review(notice)
        entered, release = Event(), Event()
        original = compose.rendering_artifact

        def pause_render(connection, **kwargs):
            artifact = original(connection, **kwargs)
            entered.set()
            if not release.wait(5):
                raise RuntimeError("test failed to release approval")
            return artifact

        with self._connection() as signer, self._connection() as writer:
            with ThreadPoolExecutor(max_workers=2) as pool:
                with patch.object(compose, "rendering_artifact", pause_render):
                    signing = pool.submit(self._sign, signer, notice, review)
                    try:
                        self.assertTrue(entered.wait(5))
                        changing = pool.submit(
                            writer.execute,
                            "UPDATE spine.notices SET instruction=%s "
                            "WHERE tenant_id=%s AND notice_id=%s",
                            ("Use the Cadwell Commons entrance.", fixtures.T1, notice))
                        self._wait_for_blocker(writer, signer)
                    finally:
                        release.set()
                    signing.result(timeout=5)
                    with self.assertRaises(psycopg.DatabaseError):
                        changing.result(timeout=5)
        artifact = self.conn.execute(
            "SELECT artifact FROM spine.approvals WHERE tenant_id=%s AND card_id=%s",
            (fixtures.T1, card)).fetchone()[0]
        self.assertEqual(safe_view(artifact), review["view"])
        self.assertEqual(artifact["instruction"], fixtures.LINE)

    def test_failed_event_write_rolls_back_approval_and_notice_together(self):
        card, notice = self._drafted()
        self._sign_in()
        review = self._review(notice)

        class BrokenCursor:
            def __init__(self, cursor):
                self.cursor = cursor
            def __enter__(self):
                self.cursor.__enter__()
                return self
            def __exit__(self, *args):
                return self.cursor.__exit__(*args)
            def __getattr__(self, name):
                return getattr(self.cursor, name)
            def execute(self, query, *args, **kwargs):
                if "INSERT INTO spine.event_staging" in query and "notice.approved" in query:
                    raise RuntimeError("injected event write failure")
                return self.cursor.execute(query, *args, **kwargs)

        class BrokenConnection:
            def __getattr__(_self, name):
                return getattr(self.conn, name)
            def cursor(_self):
                return BrokenCursor(self.conn.cursor())

        with self.assertRaisesRegex(RuntimeError, "injected event write failure"):
            self._sign(BrokenConnection(), notice, review)
        self._assert_unsigned(card, notice)


if __name__ == "__main__":
    unittest.main()
