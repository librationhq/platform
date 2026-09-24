"""Q-34 + Q-35 mechanics (founder-ruled card 4, 2026-08-08).

Q-34: `delivery.release_refused` is ratified (0079). When the post-hold
epoch check refuses a held send's release, the fact is SEALED — not only
written on the row's detail. The seal reads off the CHAIN (the D6-P0
lesson: a witness that stops at event_staging stops one table short; here
we prove the row stages, and separately that the literal is admissible).

Q-35: a sweeper may expire a notice on the human-set clock. `system_job`
actor — ratified vocabulary, never a fifth word — the reason citing the
expiry it enforces, and the held rows end with the notice by the same
lifecycle machinery.
"""
import json
import os
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.lifecycle import (  # noqa: E402
    expire_due_notices)
from packages.spine.notify.send import release_deferred  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
RELEASE = "q34q35-graph/v1"
NOW = datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc)


class Adapter:
    wire = "fake"

    def __init__(self):
        self.sent = []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append(endpoint)
        return f"SM-{client_ref[:8]}"


class Q34Q35(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute("UPDATE spine.send_policy SET value = '{\"cap\": 150}'"
                        " WHERE policy_key = 'blast_radius_cap'")
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (Q34/35)',"
                "'2026-08-08','the q34q35 campus') ON CONFLICT DO NOTHING",
                (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s) "
                "ON CONFLICT DO NOTHING",
                (T1, RELEASE, cls.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"q3435"}'))
            for sfx in ("refuse", "expire", "future"):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s,%s,%s,%s,'space',%s,'asserted_fact',%s) "
                    "ON CONFLICT DO NOTHING",
                    (T1, RELEASE, cls.ontology, f"space-q-{sfx}",
                     f"Q Hall {sfx}", '{"source_document": "plan.pdf"}'))

    @classmethod
    def tearDownClass(cls):
        with cls.conn.cursor() as cur:
            cur.execute("UPDATE spine.send_policy SET value = '{\"cap\": 150}'"
                        " WHERE policy_key = 'blast_radius_cap'")
        cls.conn.close()

    def _active_with_held_row(self, sfx, expiry=None):
        space = f"space-q-{sfx}"
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
            ref = f"q-{sfx}-00"
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, "
                "mirrored_at) VALUES (%s,%s,%s,'residence',%s,'sis.housing',"
                "%s,%s)", (T1, ref, space, NOW - timedelta(days=30),
                           NOW - timedelta(hours=1), NOW))
        drafted = assess_and_draft(self.conn, tenant_id=T1, card_id=card,
                                   entities=[space], owner_ref="ops-lead",
                                   now=NOW)
        notice = drafted["notice_id"]
        record_approval(self.conn, tenant_id=T1, notice_id=notice,
                        approver_ref="dean-rivera",
                        reason="the outage affects Q Hall")
        with self.conn.cursor() as cur:
            # a live case token so verify_hold_epoch's revocation leg
            # passes until we revoke it.
            cur.execute(
                "INSERT INTO spine.approval_tokens (tenant_id, approval_id, "
                "kind, digest) SELECT %s, approval_id, 'case', %s FROM "
                "spine.notices WHERE notice_id = %s",
                (T1, b"q3435-digest", notice))
            cur.execute(
                "UPDATE spine.notices SET state = 'dispatching', "
                "expiry = COALESCE(%s, now() + interval '7 days') "
                "WHERE notice_id = %s", (expiry, notice))
            cur.execute(
                "INSERT INTO spine.delivery_projections (tenant_id, "
                "notice_id, recipient_ref, channel, endpoint, state, "
                "deferred_until, detail) VALUES (%s,%s,%s,'sms','+15550152',"
                "'queued', now() + interval '6 hours', 'held for the "
                "witness')", (T1, notice, ref))
            cur.execute("UPDATE spine.notices SET state = 'notice_active' "
                        "WHERE notice_id = %s", (notice,))
        return notice, card

    def test_a_REFUSED_release_SEALS_delivery_release_refused(self):
        notice, card = self._active_with_held_row("refuse")
        # revoke the case token → verify_hold_epoch refuses the release.
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.approval_tokens SET revoked_at = now() "
                "WHERE tenant_id = %s AND kind = 'case' AND approval_id = "
                "(SELECT approval_id FROM spine.notices WHERE "
                "notice_id = %s)", (T1, notice))
        # bring the clock forward so the row is due.
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.delivery_projections SET "
                        "deferred_until = now() - interval '1 minute' "
                        "WHERE notice_id = %s", (notice,))
        adapter = Adapter()
        out = release_deferred(self.conn, tenant_id=T1, adapter=adapter)
        self.assertEqual(adapter.sent, [], "a refused release still sent")
        mine = [r for r in out if r["notice_id"] == notice]
        self.assertTrue(mine and mine[0].get("epoch_refused"))
        # THE SEAL — read from staging (Q-34's whole point: the fact is on
        # the chain, not only the row's detail).
        with self.conn.cursor() as cur:
            cur.execute("SELECT payload FROM spine.event_staging WHERE "
                        "card_id = %s AND literal = "
                        "'delivery.release_refused'", (card,))
            seals = cur.fetchall()
        self.assertEqual(len(seals), 1,
                         "the refusal was not sealed — an operator asking "
                         "why the batch didn't go has only a row-detail "
                         "string, not a chain fact")
        self.assertEqual(seals[0][0]["notice_id"], notice)
        self.assertIn("revoked", seals[0][0]["reason"].lower())

    def test_the_SWEEPER_expires_a_notice_on_the_human_set_clock(self):
        past = datetime.now(timezone.utc) - timedelta(minutes=1)
        notice, card = self._active_with_held_row("expire", expiry=past)
        out = expire_due_notices(self.conn, tenant_id=T1,
                                 now=datetime.now(timezone.utc))
        self.assertTrue(any(r["notice_id"] == notice for r in out),
                        "the sweeper did not expire a notice whose clock "
                        "had passed")
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.notices WHERE "
                        "notice_id = %s", (notice,))
            self.assertEqual(cur.fetchone()[0], "expired")
            # the held row ended WITH the notice.
            cur.execute("SELECT state FROM spine.delivery_projections "
                        "WHERE notice_id = %s", (notice,))
            self.assertEqual(cur.fetchone()[0], "endpoint_suppressed")
            # the seal carries the SYSTEM JOB actor, never a fifth word.
            cur.execute("SELECT payload FROM spine.event_staging WHERE "
                        "card_id = %s AND literal = 'notice.expired'",
                        (card,))
            payload = cur.fetchone()[0]
        self.assertEqual(payload["_actor"]["type"], "system_job")
        self.assertIn("expiry", payload["reason"].lower())

    def test_the_sweeper_LEAVES_a_notice_whose_clock_has_NOT_passed(self):
        future = datetime.now(timezone.utc) + timedelta(days=3)
        notice, _ = self._active_with_held_row("future", expiry=future)
        expire_due_notices(self.conn, tenant_id=T1,
                           now=datetime.now(timezone.utc))
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.notices WHERE "
                        "notice_id = %s", (notice,))
            self.assertEqual(cur.fetchone()[0], "notice_active",
                             "the sweeper expired a notice still in "
                             "effect — it must enforce the clock, never "
                             "anticipate it")


if __name__ == "__main__":
    unittest.main()
