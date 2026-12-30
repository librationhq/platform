"""Post-#3325 API App 55H+55L (#3482, #3484, #3457) — Live PostgreSQL 18
witnesses under real `spine_app` (`NOSUPERUSER`, `NOBYPASSRLS`, `FORCE RLS`).

Proves against real PostgreSQL 18 (`db_util.start_db()`, real migrations,
triggers, FKs, and FORCE RLS policies):
  1. #3482 (`_record_fetch`):
     - Calling `_record_fetch(conn, T1, DELIV_A, CARD_B)` where `DELIV_A` belongs
       to `CARD_A != CARD_B` returns `False`, leaves `DELIV_A.fetch_count == 0`
       and `first_fetched_at IS NULL` (preserving `CARD_A`'s one-shot
       `fetch_count == 1` seal), and stages 0 `delivery.page_fetched` rows onto
       `CARD_B`.
     - Subsequent legitimate `_record_fetch(conn, T1, DELIV_A, CARD_A)` returns
       `True`, increments `fetch_count` to `1`, and stages `delivery.page_fetched`
       onto `CARD_A`.
     - An unknown `delivery_id` returns `False`, leaves existing deliveries
       untouched, and stages 0 `delivery.page_fetched` rows. (Live PG18
       enforces `page_token NOT NULL` via migration `0073`, while the offline
       SQL witness in `test_post3325_api_app_55h_55l.py` pins
       `AND d.page_token IS NOT NULL` as defense-in-depth.)
  2. #3484 (`notice_page`, `_notice_html`):
     - Under restricted `spine_app`, `GET /n/{token}` for same-card non-`ride_back`
       approvals that fail `verified_signed_words()` (`BrokenSeal`, `ForeignSeal`,
       `LegacySeal`, `MalformedSeal`) and for `rejected`/`withdrawn` notices
       carrying a same-card `approval_id` NEVER displays `"Approved by ..."`.
       A failed seal's page does not say that no approval is recorded either.
     - Valid approved live notices and corrected approved notices continue
       rendering `"Approved by ..."`.
  3. #3457 (`email_events`, anchored `_appeal`):
     - Empty, malformed, `urn:uuid:`, and whitespace-padded `SPINE_TENANT_ID`
       fail closed HTTP 500 on `POST /webhooks/email/events` and anchored
       `POST /api/reports` with zero DB rows written.

Fictional data only (`example.edu`, synthetic Meridian Ridge University campus).
"""
from __future__ import annotations

import contextlib
import html
import json
import os
import pathlib
import sys
import unittest
import uuid
from unittest import mock

import psycopg

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from fastapi.testclient import TestClient  # noqa: E402
from packages.spine.api import app as app_mod  # noqa: E402
from packages.spine.notify.compose import (  # noqa: E402
    NEWEST_SNAPSHOT,
    artifact_hash,
    rendering_artifact,
)
from packages.spine.notify.token import snapshot_commitment  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_living_loop as loop  # noqa: E402
from packages.spine.tests import test_notice_page_content as npc  # noqa: E402

T1 = db_util.TENANT
APP_LOG = "packages.spine.api.app"
APPROVER = "chief-approver@example.edu"
NO_APPROVAL_LINE = (
    "This page's notice carries no recorded approval, which should not "
    "happen; nothing was sent on its authority."
)
CANNOT_DRAFT = app_mod.NOTICE_DRAFTS["cannot"]
CORRECTED_DRAFT = app_mod.NOTICE_DRAFTS["corrected"]


class Post3325ApiApp55H55LLivePg(npc._Witness, unittest.TestCase):
    """Live PG18 `spine_app` + `FORCE RLS` witnesses for #3482, #3484, #3457."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        loop.prepare_living_campus(cls)

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        self.sign, _, _ = self._authority()

    @contextlib.contextmanager
    def _spine_app_conn(self, *, set_tenant: bool = False):
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        try:
            conn.execute("SET ROLE spine_app")
            user, is_super, bypass_rls = conn.execute(
                "SELECT current_user, rolsuper, rolbypassrls "
                "FROM pg_roles WHERE rolname = current_user"
            ).fetchone()
            self.assertEqual(user, "spine_app")
            self.assertFalse(is_super)
            self.assertFalse(bypass_rls)
            if set_tenant:
                conn.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            yield conn
        finally:
            conn.close()

    def _insert_delivery(
        self,
        notice_id: str,
        recipient_ref: str,
    ) -> tuple[str, str]:
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.delivery_projections "
                "(tenant_id, notice_id, recipient_ref, channel, state) "
                "VALUES (%s, %s, %s, 'sms', 'dispatched') "
                "RETURNING delivery_id::text, page_token::text",
                (T1, notice_id, recipient_ref),
            )
            delivery_id, token = cur.fetchone()
        return delivery_id, token

    def _insert_approval(
        self,
        card_id: str,
        snap_id: str,
        art: dict,
        *,
        digest: bytes | None = None,
    ) -> str:
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.approvals (tenant_id, card_id, "
                "approver_ref, reason, rendering_hash, artifact, "
                "snapshot_digest) VALUES (%s, %s, %s, %s, %s, %s, %s) "
                "RETURNING approval_id::text",
                (
                    T1,
                    card_id,
                    APPROVER,
                    "fictional #3484 live PG witness",
                    digest if digest is not None else artifact_hash(art),
                    json.dumps(art),
                    snapshot_commitment(self.conn, tenant_id=T1, snapshot_id=snap_id),
                ),
            )
            return cur.fetchone()[0]

    def test_3482_record_fetch_rejects_cross_card_and_missing_under_spine_app(self):
        """#3482: _record_fetch must reject mismatched (DELIV_A, CARD_B) and
        missing delivery_id under live PG18 spine_app without burning CARD_A's
        one-shot fetch_count == 1 seal or forging events onto CARD_B. (Live PG18
        enforces page_token NOT NULL via migration 0073; the offline SQL witness
        pins AND d.page_token IS NOT NULL as defense-in-depth.)"""
        card_a, notice_a = self._drafted("pg-3482-card-a")
        card_b, _notice_b = self._drafted("pg-3482-card-b")
        self.assertNotEqual(card_a, card_b)

        deliv_a, _tok_a = self._insert_delivery(notice_a, npc.OKAFOR)
        missing_deliv = str(uuid.uuid4())

        with self._spine_app_conn(set_tenant=True) as app_conn:
            # 1. Cross-card forgery attempt: DELIV_A paired with CARD_B -> False!
            forged = app_mod._record_fetch(app_conn, T1, deliv_a, card_b)
            self.assertFalse(forged)

            # 2. Unknown delivery_id -> False!
            missing = app_mod._record_fetch(app_conn, T1, missing_deliv, card_a)
            self.assertFalse(missing)

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT fetch_count, first_fetched_at FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND delivery_id = %s",
                (T1, deliv_a),
            )
            fc_a, ff_a = cur.fetchone()
            self.assertEqual(fc_a, 0)
            self.assertIsNone(ff_a)

            cur.execute(
                "SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s "
                "  AND literal = 'delivery.page_fetched'",
                (T1, card_b),
            )
            self.assertEqual(cur.fetchone()[0], 0)

            cur.execute(
                "SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s "
                "  AND literal = 'delivery.page_fetched'",
                (T1, card_a),
            )
            self.assertEqual(cur.fetchone()[0], 0)

        # 3. Legitimate (DELIV_A, CARD_A) still earns its one-shot fetch_count == 1 seal!
        with self._spine_app_conn(set_tenant=True) as app_conn:
            legit = app_mod._record_fetch(app_conn, T1, deliv_a, card_a)
            self.assertTrue(legit)

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT fetch_count, first_fetched_at FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND delivery_id = %s",
                (T1, deliv_a),
            )
            fc_after, ff_after = cur.fetchone()
            self.assertEqual(fc_after, 1)
            self.assertIsNotNone(ff_after)

            cur.execute(
                "SELECT payload->>'delivery_id', (payload->>'fetch_count')::int "
                "FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s "
                "  AND literal = 'delivery.page_fetched'",
                (T1, card_a),
            )
            staged = cur.fetchall()
            self.assertEqual(staged, [(deliv_a, 1)])

    def test_3484_notice_page_hides_approver_on_broken_foreign_legacy_malformed_and_terminal_seals(self):
        """#3484: GET /n/{token} under spine_app must NEVER render 'Approved by'
        on BrokenSeal, ForeignSeal, LegacySeal, MalformedSeal, rejected, or
        withdrawn notices, while preserving it on valid approved & corrected notices."""
        # A. BrokenSeal (tampered rendering_hash on same-card non-ride_back approval)
        card_b, notice_broken = self._drafted("pg-3484-broken")
        with self.conn.cursor() as cur:
            cur.execute(NEWEST_SNAPSHOT, (T1, card_b, False))
            snap_b = str(cur.fetchone()[0])
        art_b = rendering_artifact(self.conn, tenant_id=T1, snapshot_id=snap_b, notice_id=notice_broken)
        appr_broken = self._insert_approval(card_b, snap_b, art_b, digest=b"\x00" * 32)
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.notices SET state = 'notice_active', approval_id = %s, "
                "expiry = now() + interval '2 days' "
                "WHERE tenant_id = %s AND notice_id = %s",
                (appr_broken, T1, notice_broken),
            )
        _, tok_broken = self._insert_delivery(notice_broken, npc.OKAFOR)

        # B. ForeignSeal (sibling notice's approval on the SAME card with different content)
        card_f, notice_f1 = self._drafted("pg-3484-foreign-1")
        with self.conn.cursor() as cur:
            cur.execute(NEWEST_SNAPSHOT, (T1, card_f, False))
            snap_f = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.notices "
                "(tenant_id, card_id, audience_idx, state, owner_ref, urgency, "
                " safety_adjacent, harm_correction, instruction, "
                " template_release, template_id, template_slots) "
                "SELECT tenant_id, card_id, audience_idx, 'draft', owner_ref, "
                "       urgency, safety_adjacent, harm_correction, "
                "       'Different sibling instruction for #3484 foreign seal test', "
                "       template_release, template_id, template_slots "
                "FROM spine.notices WHERE tenant_id = %s AND notice_id = %s "
                "RETURNING notice_id::text",
                (T1, notice_f1),
            )
            notice_f2 = cur.fetchone()[0]
        art_f1 = rendering_artifact(self.conn, tenant_id=T1, snapshot_id=snap_f, notice_id=notice_f1)
        appr_f1 = self._insert_approval(card_f, snap_f, art_f1)
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.notices SET state = 'notice_active', approval_id = %s, "
                "expiry = now() + interval '2 days' "
                "WHERE tenant_id = %s AND notice_id = %s",
                (appr_f1, T1, notice_f2),
            )
        _, tok_foreign = self._insert_delivery(notice_f2, npc.OKAFOR)

        # C. LegacySeal (artifact missing rendered_body)
        card_l, notice_legacy = self._drafted("pg-3484-legacy")
        with self.conn.cursor() as cur:
            cur.execute(NEWEST_SNAPSHOT, (T1, card_l, False))
            snap_l = str(cur.fetchone()[0])
        art_l = rendering_artifact(self.conn, tenant_id=T1, snapshot_id=snap_l, notice_id=notice_legacy)
        art_legacy = {k: v for k, v in art_l.items() if k != "rendered_body"}
        appr_legacy = self._insert_approval(
            card_l, snap_l, art_legacy, digest=artifact_hash(art_l)
        )
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.notices SET state = 'notice_active', approval_id = %s, "
                "expiry = now() + interval '2 days' "
                "WHERE tenant_id = %s AND notice_id = %s",
                (appr_legacy, T1, notice_legacy),
            )
        _, tok_legacy = self._insert_delivery(notice_legacy, npc.OKAFOR)

        # D. MalformedSeal (bidi control character in rendered_body)
        card_m, notice_mal = self._drafted("pg-3484-malformed")
        with self.conn.cursor() as cur:
            cur.execute(NEWEST_SNAPSHOT, (T1, card_m, False))
            snap_m = str(cur.fetchone()[0])
        art_m = rendering_artifact(self.conn, tenant_id=T1, snapshot_id=snap_m, notice_id=notice_mal)
        art_mal = {**art_m, "rendered_body": art_m["rendered_body"] + "\u202e"}
        appr_mal = self._insert_approval(card_m, snap_m, art_mal)
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.notices SET state = 'notice_active', approval_id = %s, "
                "expiry = now() + interval '2 days' "
                "WHERE tenant_id = %s AND notice_id = %s",
                (appr_mal, T1, notice_mal),
            )
        _, tok_mal = self._insert_delivery(notice_mal, npc.OKAFOR)

        # E. Rejected and Withdrawn notices carrying a same-card approval_id
        terminal_tokens = []
        for term_state in ("rejected", "withdrawn"):
            c_t, n_t = self._drafted(f"pg-3484-{term_state}")
            with self.conn.cursor() as cur:
                cur.execute(NEWEST_SNAPSHOT, (T1, c_t, False))
                snap_t = str(cur.fetchone()[0])
            art_t = rendering_artifact(self.conn, tenant_id=T1, snapshot_id=snap_t, notice_id=n_t)
            appr_t = self._insert_approval(c_t, snap_t, art_t)
            with self.conn.cursor() as cur:
                cur.execute(
                    "UPDATE spine.notices SET state = %s, approval_id = %s, "
                    "expiry = now() + interval '2 days' "
                    "WHERE tenant_id = %s AND notice_id = %s",
                    (term_state, appr_t, T1, n_t),
                )
            _, tok_t = self._insert_delivery(n_t, npc.OKAFOR)
            terminal_tokens.append((term_state, tok_t))

        # F. Positive controls: valid approved live notice AND valid corrected notice
        card_ok, notice_ok = self._drafted("pg-3484-valid")
        with self.conn.cursor() as cur:
            cur.execute(NEWEST_SNAPSHOT, (T1, card_ok, False))
            snap_ok = str(cur.fetchone()[0])
        art_ok = rendering_artifact(self.conn, tenant_id=T1, snapshot_id=snap_ok, notice_id=notice_ok)
        appr_ok = self._insert_approval(card_ok, snap_ok, art_ok)
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.notices SET state = 'notice_active', approval_id = %s, "
                "expiry = now() + interval '2 days' "
                "WHERE tenant_id = %s AND notice_id = %s",
                (appr_ok, T1, notice_ok),
            )
        _, tok_ok = self._insert_delivery(notice_ok, npc.OKAFOR)

        card_corr, notice_corr = self._drafted("pg-3484-corrected")
        with self.conn.cursor() as cur:
            cur.execute(NEWEST_SNAPSHOT, (T1, card_corr, False))
            snap_corr = str(cur.fetchone()[0])
        art_corr = rendering_artifact(self.conn, tenant_id=T1, snapshot_id=snap_corr, notice_id=notice_corr)
        appr_corr = self._insert_approval(card_corr, snap_corr, art_corr)
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.notices SET state = 'notice_active', approval_id = %s, "
                "expiry = now() + interval '2 days' "
                "WHERE tenant_id = %s AND notice_id = %s",
                (appr_corr, T1, notice_corr),
            )
            cur.execute(
                "INSERT INTO spine.event_staging "
                "(tenant_id, card_id, literal, payload) "
                "VALUES (%s, %s, 'correction.issued', %s)",
                (T1, card_corr, json.dumps({"corrects_notice_id": notice_corr})),
            )
        _, tok_corr = self._insert_delivery(notice_corr, npc.OKAFOR)

        self.client.cookies.clear()
        with mock.patch.object(app_mod, "_conn", self._spine_app_conn):
            for label, tok, expected_cls in (
                ("BrokenSeal", tok_broken, "(seal)"),
                ("ForeignSeal", tok_foreign, "(belt)"),
                ("LegacySeal", tok_legacy, "(legacy)"),
                ("MalformedSeal", tok_mal, "(malformed)"),
            ):
                with self.subTest(case=label):
                    with self.assertLogs(APP_LOG, level="ERROR") as log_cm:
                        resp = self.client.get(f"/n/{tok}")
                    self.assertTrue(
                        any(f"were withheld {expected_cls}" in msg for msg in log_cm.output),
                        f"{label}: expected {expected_cls} in {log_cm.output!r}",
                    )
                    self.assertEqual(resp.status_code, 200, resp.text)
                    body = html.unescape(resp.text)
                    self.assertNotIn("Approved by", body)
                    self.assertNotIn(APPROVER, body)
                    self.assertNotIn(NO_APPROVAL_LINE, body)
                    self.assertIn(CANNOT_DRAFT, body)

            for label, tok in terminal_tokens:
                with self.subTest(case=label):
                    resp = self.client.get(f"/n/{tok}")
                    self.assertEqual(resp.status_code, 200, resp.text)
                    body = html.unescape(resp.text)
                    self.assertNotIn("Approved by", body)
                    self.assertNotIn(APPROVER, body)
                    self.assertIn(NO_APPROVAL_LINE, body)
                    self.assertIn(CANNOT_DRAFT, body)

            # Positive control 1: valid approved live notice
            resp_ok = self.client.get(f"/n/{tok_ok}")
            self.assertEqual(resp_ok.status_code, 200, resp_ok.text)
            body_ok = html.unescape(resp_ok.text)
            self.assertIn(f"Approved by {APPROVER} on ", body_ok)
            self.assertIn(art_ok["rendered_body"], body_ok)

            # Positive control 2: corrected approved notice keeps approver attribution
            resp_corr = self.client.get(f"/n/{tok_corr}")
            self.assertEqual(resp_corr.status_code, 200, resp_corr.text)
            body_corr = html.unescape(resp_corr.text)
            self.assertIn(f"Approved by {APPROVER} on ", body_corr)
            self.assertIn(CORRECTED_DRAFT, body_corr)

        # G. Corrected notices whose seals fail (BrokenSeal/ForeignSeal/LegacySeal/MalformedSeal)
        # MUST still verify the seal, log the exact refusal class, render CORRECTED_DRAFT,
        # and NEVER display "Approved by ...".
        with self.conn.cursor() as cur:
            for c_id, n_id in (
                (card_b, notice_broken),
                (card_f, notice_f2),
                (card_l, notice_legacy),
                (card_m, notice_mal),
            ):
                cur.execute(
                    "INSERT INTO spine.event_staging "
                    "(tenant_id, card_id, literal, payload) "
                    "VALUES (%s, %s, 'correction.issued', %s)",
                    (T1, c_id, json.dumps({"corrects_notice_id": n_id})),
                )

        with mock.patch.object(app_mod, "_conn", self._spine_app_conn):
            for label, tok, expected_cls in (
                ("Corrected+BrokenSeal", tok_broken, "(seal)"),
                ("Corrected+ForeignSeal", tok_foreign, "(belt)"),
                ("Corrected+LegacySeal", tok_legacy, "(legacy)"),
                ("Corrected+MalformedSeal", tok_mal, "(malformed)"),
            ):
                with self.subTest(case=label):
                    with self.assertLogs(APP_LOG, level="ERROR") as log_cm:
                        resp = self.client.get(f"/n/{tok}")
                    self.assertTrue(
                        any(f"were withheld {expected_cls}" in msg for msg in log_cm.output),
                        f"{label}: expected {expected_cls} in {log_cm.output!r}",
                    )
                    self.assertEqual(resp.status_code, 200, resp.text)
                    body = html.unescape(resp.text)
                    self.assertIn(CORRECTED_DRAFT, body)
                    self.assertNotIn("Approved by", body)
                    self.assertNotIn(APPROVER, body)
                    self.assertNotIn(NO_APPROVAL_LINE, body)

    def test_3457_bad_spine_tenant_id_fails_closed_500_against_live_pg(self):
        """#3457: empty/malformed/urn:uuid/padded SPINE_TENANT_ID fails closed
        HTTP 500 on POST /webhooks/email/events and anchored POST /api/reports."""
        with TestClient(app_mod.app, raise_server_exceptions=False) as http:
            for bad_tenant in ("", "not-a-uuid", f"urn:uuid:{T1}", f" {T1} "):
                with self.subTest(tenant=bad_tenant):
                    with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": bad_tenant}):
                        r_email = http.post(
                            "/webhooks/email/events",
                            json={"provider_ref": "esp-ref-pg-3457", "event": "Delivery"},
                        )
                        self.assertEqual(r_email.status_code, 500, r_email.text)

                        r_appeal = http.post(
                            "/api/reports",
                            json={
                                "content_text": "The elevator at North Hall is still out.",
                                "appeal": {"receipt": "fictional-receipt-pg-3457"},
                            },
                        )
                        self.assertEqual(r_appeal.status_code, 500, r_appeal.text)


if __name__ == "__main__":
    unittest.main()
