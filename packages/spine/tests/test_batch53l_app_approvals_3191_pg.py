"""Batch 53L ([P1] #3191) — Live PostgreSQL 18 witnesses for `spine.approvals`
joins in `packages/spine/api/app.py` (`notice_page` and `_NOTICE_WORDS`).

Proves against real PostgreSQL 18 (`db_util.start_db()`, real migrations, real
triggers and FKs) under BOTH superuser (`BYPASSRLS`) and restricted `spine_app`
(`NOSUPERUSER`, `NOBYPASSRLS`, `FORCE RLS`) that:
  1. A notice pointing to a same-tenant approval belonging to a DIFFERENT card
     (`a.card_id <> n.card_id`) — even when both cards' notices share identical
     content columns so `verified_signed_words` would otherwise pass — NEVER
     matches in `GET /n/{token}` (`notice_page`) or `_notice_words(..., approved=True)`:
     no approver attribution leaks, signed words are withheld, and `(no_approval)`
     is logged.
  2. A notice pointing to a SAME-card ride-back approval (`a.card_id = n.card_id`
     AND `a.artifact ? 'ride_back'`) NEVER matches in `GET /n/{token}` or
     `_notice_words(..., approved=True)`: no approver attribution leaks, signed
     words are withheld, and `(no_approval)` (not `(legacy)`) is logged.
  3. A valid same-card non-ride-back notice approval continues rendering the
     approver line and exact verified signed words under `spine_app`.

Fictional data only (`example.edu`, synthetic Meridian Ridge University campus).
"""
from __future__ import annotations

import contextlib
import html
import json
import pathlib
import sys
import unittest
import uuid
from unittest import mock

import psycopg

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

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
NO_APPROVAL_LINE = (
    "This page's notice carries no recorded approval, which should not "
    "happen; nothing was sent on its authority."
)
CANNOT_DRAFT = app_mod.NOTICE_DRAFTS["cannot"]
CORRECTED_DRAFT = app_mod.NOTICE_DRAFTS["corrected"]


class Batch53LAppApprovals3191LivePg(npc._Witness, unittest.TestCase):
    """Live PG18 witness for #3191 under real schema, triggers, and RLS."""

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
    def _spine_app_conn_factory(self):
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
            yield conn
        finally:
            conn.close()

    def _insert_delivery(self, notice_id: str, recipient_ref: str) -> tuple[str, str]:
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

    def test_cross_card_approval_rejected_by_notice_page_and_notice_words_pg(self):
        """Card A's notice pointing to card B's valid approval (same content
        columns) must NOT leak card B's approver or signed words under real PG18."""
        card_a, notice_a = self._drafted("pg-3191-card-a")
        card_b, notice_b = self._drafted("pg-3191-card-b")
        self.assertNotEqual(card_a, card_b)

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT template_release, template_id, template_slots, instruction "
                "FROM spine.notices WHERE tenant_id = %s AND notice_id = %s",
                (T1, notice_a),
            )
            cols_a = cur.fetchone()
            cur.execute(
                "SELECT template_release, template_id, template_slots, instruction "
                "FROM spine.notices WHERE tenant_id = %s AND notice_id = %s",
                (T1, notice_b),
            )
            cols_b = cur.fetchone()
        self.assertEqual(
            cols_a,
            cols_b,
            "precondition: both drafts share identical content columns so "
            "verified_signed_words would pass if the SQL join leaked card B's approval",
        )

        with self.conn.cursor() as cur:
            cur.execute(NEWEST_SNAPSHOT, (T1, card_b, False))
            snap_b = str(cur.fetchone()[0])
        art_b = rendering_artifact(
            self.conn, tenant_id=T1, snapshot_id=snap_b, notice_id=notice_b
        )
        leaked_words = art_b["rendered_body"]
        cross_approver = "dean-other-card@example.edu"

        # Insert valid approval on card_b, then point draft notice_a at it.
        # (FK notices_tenant_approval_fkey only checks (tenant_id, approval_id),
        # and 0106 trigger permits setting approval_id from 'draft'.)
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.approvals (tenant_id, card_id, "
                "approver_ref, reason, rendering_hash, artifact, "
                "snapshot_digest) VALUES (%s, %s, %s, %s, %s, %s, %s) "
                "RETURNING approval_id::text",
                (
                    T1,
                    card_b,
                    cross_approver,
                    "fictional card B approval for #3191 witness",
                    artifact_hash(art_b),
                    json.dumps(art_b),
                    snapshot_commitment(self.conn, tenant_id=T1, snapshot_id=snap_b),
                ),
            )
            approval_b = cur.fetchone()[0]
            cur.execute(
                "UPDATE spine.notices "
                "SET state = 'notice_active', approval_id = %s, "
                "    expiry = now() + interval '2 days' "
                "WHERE tenant_id = %s AND notice_id = %s AND state = 'draft'",
                (approval_b, T1, notice_a),
            )
            self.assertEqual(cur.rowcount, 1)
        self.addCleanup(
            self.conn.execute,
            "UPDATE spine.notices SET state = 'notice_resolved' "
            "WHERE tenant_id = %s AND notice_id = %s",
            (T1, notice_a),
        )

        delivery_id, token = self._insert_delivery(notice_a, npc.OKAFOR)

        # 1. Public route GET /n/{token} under restricted spine_app
        self.client.cookies.clear()
        with (
            mock.patch.object(app_mod, "_conn", self._spine_app_conn_factory),
            self.assertLogs(APP_LOG, "ERROR") as logged,
        ):
            r = self.client.get(f"/n/{token}")
        self.assertEqual(r.status_code, 200, r.text)
        body = html.unescape(r.text)
        self.assertNotIn(cross_approver, body)
        self.assertNotIn("Approved by", body)
        self.assertIn(NO_APPROVAL_LINE, body)
        self.assertNotIn(leaked_words, body)
        self.assertIn(CANNOT_DRAFT, body)
        self.assertTrue(
            any(notice_a in m and "(no_approval)" in m for m in logged.output),
            logged.output,
        )

        # 2. Direct `_notice_words(..., approved=True)` under BOTH superuser and spine_app
        for as_app in (False, True):
            with self.subTest(role="spine_app" if as_app else "superuser"):
                conn = psycopg.connect(db_util.DSN, autocommit=True)
                self.addCleanup(conn.close)
                with conn.cursor() as cur:
                    if as_app:
                        cur.execute("SET ROLE spine_app")
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                with self.assertLogs(APP_LOG, "ERROR") as direct_log:
                    said = app_mod._notice_words(
                        conn, T1, delivery_id, "notice_active", True
                    )
                self.assertIsNone(said.words)
                self.assertEqual(said.withheld, "cannot")
                self.assertTrue(said.fictional)
                self.assertTrue(
                    any(notice_a in m and "(no_approval)" in m for m in direct_log.output),
                    direct_log.output,
                )

    def test_same_card_ride_back_approval_rejected_by_notice_page_and_notice_words_pg(self):
        """A same-card ride-back approval (`artifact ? 'ride_back'`) must NOT
        match in `notice_page` or `_notice_words` under real PG18."""
        card, notice = self._drafted("pg-3191-ride-back")
        with self.conn.cursor() as cur:
            cur.execute(NEWEST_SNAPSHOT, (T1, card, False))
            snap = str(cur.fetchone()[0])
        base_art = rendering_artifact(
            self.conn, tenant_id=T1, snapshot_id=snap, notice_id=notice
        )
        hybrid_art = {
            **base_art,
            "ride_back": {
                "class": "reporter_ride_back",
                "leaf": "facility_access",
                "report_id": "00000000-0000-4000-8000-0000000053bb",
            },
        }
        rb_approver = "dean-ride-back-3191@example.edu"

        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.approvals (tenant_id, card_id, "
                "approver_ref, reason, rendering_hash, artifact, "
                "snapshot_digest) VALUES (%s, %s, %s, %s, %s, %s, %s) "
                "RETURNING approval_id::text",
                (
                    T1,
                    card,
                    rb_approver,
                    "fictional same-card ride-back approval for #3191 witness",
                    artifact_hash(hybrid_art),
                    json.dumps(hybrid_art),
                    snapshot_commitment(self.conn, tenant_id=T1, snapshot_id=snap),
                ),
            )
            rb_approval = cur.fetchone()[0]
            cur.execute(
                "UPDATE spine.notices "
                "SET state = 'notice_active', approval_id = %s, "
                "    expiry = now() + interval '2 days' "
                "WHERE tenant_id = %s AND notice_id = %s AND state = 'draft'",
                (rb_approval, T1, notice),
            )
            self.assertEqual(cur.rowcount, 1)
        self.addCleanup(
            self.conn.execute,
            "UPDATE spine.notices SET state = 'notice_resolved' "
            "WHERE tenant_id = %s AND notice_id = %s",
            (T1, notice),
        )

        delivery_id, token = self._insert_delivery(notice, npc.OKAFOR)

        # 1. Public route GET /n/{token} under restricted spine_app
        self.client.cookies.clear()
        with (
            mock.patch.object(app_mod, "_conn", self._spine_app_conn_factory),
            self.assertLogs(APP_LOG, "ERROR") as logged,
        ):
            r = self.client.get(f"/n/{token}")
        self.assertEqual(r.status_code, 200, r.text)
        body = html.unescape(r.text)
        self.assertNotIn(rb_approver, body)
        self.assertNotIn("Approved by", body)
        self.assertIn(NO_APPROVAL_LINE, body)
        self.assertNotIn(base_art["rendered_body"], body)
        self.assertIn(CANNOT_DRAFT, body)
        self.assertTrue(
            any(notice in m and "(no_approval)" in m for m in logged.output),
            logged.output,
        )
        self.assertFalse(
            any("(legacy)" in m for m in logged.output),
            logged.output,
        )

        # 2. Direct `_notice_words(..., approved=True)` under BOTH superuser and spine_app
        for as_app in (False, True):
            with self.subTest(role="spine_app" if as_app else "superuser"):
                conn = psycopg.connect(db_util.DSN, autocommit=True)
                self.addCleanup(conn.close)
                with conn.cursor() as cur:
                    if as_app:
                        cur.execute("SET ROLE spine_app")
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                with self.assertLogs(APP_LOG, "ERROR") as direct_log:
                    said = app_mod._notice_words(
                        conn, T1, delivery_id, "notice_active", True
                    )
                self.assertIsNone(said.words)
                self.assertEqual(said.withheld, "cannot")
                self.assertTrue(said.fictional)
                self.assertTrue(
                    any(notice in m and "(no_approval)" in m for m in direct_log.output),
                    direct_log.output,
                )
                self.assertFalse(
                    any("(legacy)" in m for m in direct_log.output),
                    direct_log.output,
                )

        # 3. Corrected notice with the same bogus ride-back approval still renders
        #    HTTP 200 with CORRECTED_DRAFT and NO_APPROVAL_LINE (proving LEFT JOIN
        #    keeps the notice row alive on live PG18).
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, %s, 'correction.issued', %s)",
                (
                    T1,
                    card,
                    json.dumps(
                        {
                            "corrects_event_id": str(uuid.uuid4()),
                            "corrects_notice_id": notice,
                            "reason": "fictional correction for #3191 live PG witness",
                            "harmed_recipients": [],
                        }
                    ),
                ),
            )
        self.client.cookies.clear()
        with mock.patch.object(app_mod, "_conn", self._spine_app_conn_factory):
            r_corr = self.client.get(f"/n/{token}")
        self.assertEqual(r_corr.status_code, 200, r_corr.text)
        corr_body = html.unescape(r_corr.text)
        self.assertNotIn(rb_approver, corr_body)
        self.assertNotIn("Approved by", corr_body)
        self.assertIn(NO_APPROVAL_LINE, corr_body)
        self.assertIn(CORRECTED_DRAFT, corr_body)

    def test_valid_same_card_notice_approval_still_works_under_spine_app_pg(self):
        """Positive control: a real notice approved through the console still
        renders its approver and signed words under restricted `spine_app`."""
        _, _, expected_words, token, rows = self._sent("pg-3191-valid")
        _, delivery_id, _ = rows[npc.OKAFOR]

        self.client.cookies.clear()
        with mock.patch.object(app_mod, "_conn", self._spine_app_conn_factory):
            r = self.client.get(f"/n/{token}")
        self.assertEqual(r.status_code, 200, r.text)
        page = npc.Page(r.text)
        self.assertIsNotNone(page.quote)
        self.assertEqual(page.quote[1], expected_words)
        self.assertIn("Approved by", r.text)
        self.assertNotIn(NO_APPROVAL_LINE, r.text)

        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute("SET ROLE spine_app")
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        said = app_mod._notice_words(conn, T1, delivery_id, "notice_active", True)
        self.assertIsNone(said.withheld)
        self.assertEqual(said.words, expected_words)


if __name__ == "__main__":
    unittest.main()
