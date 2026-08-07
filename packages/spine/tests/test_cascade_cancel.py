"""Bounce/DLR docket (d): the cascade cancels its fallback.

The D3 door found the "cascade" was a STAGGER, not a fallback — nothing
read the sibling row's fate, so a member whose SMS arrived still got the
staggered email when the window elapsed. The honest cancel needs the
carrier's answer (a DLR), which arrives at `record_dlr`. When the primary
is CONFIRMED delivered while the fallback still waits, the still-queued
sibling is withdrawn-not-sent — the person has the notice already.

A sibling already AT THE WIRE (sending/gateway_accepted) is deliberately
NOT cancelled: its bytes may be out, and canon's duplicates-over-drops
tolerates that. The cancel prevents a send that has not happened.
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
from packages.spine.notify.send import record_dlr  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
NOW = datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc)


class CascadeCancel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.rel = "cascade-cancel/v1"
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            ont = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (cc)',"
                "'2026-08-08','cc') ON CONFLICT DO NOTHING", (cls.rel,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s) "
                "ON CONFLICT DO NOTHING", (T1, cls.rel, ont,
                '{"source":"synthetic fixture","ingestion_run":"cc"}'))
            for sfx in ("held", "failed", "wire"):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s,%s,%s,%s,'space',%s,'asserted_fact',%s) "
                    "ON CONFLICT DO NOTHING",
                    (T1, cls.rel, ont, f"space-cc-{sfx}", f"CC {sfx}",
                     '{"source_document": "plan.pdf"}'))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def _two_channel_notice(self, sfx, sib_state):
        """A notice with an SMS leg gateway_accepted (awaiting DLR) and an
        email sibling in `sib_state`. Its OWN card, so the seal-count
        assertion sees only this test's cancellation."""
        space = f"space-cc-{sfx}"
        ref = f"cc-{sfx}"
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            self.card = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, "
                "mirrored_at) VALUES (%s,%s,%s,'residence',%s,'sis.housing',"
                "%s,%s)", (T1, ref, space, NOW - timedelta(days=30),
                           NOW - timedelta(hours=1), NOW))
        drafted = assess_and_draft(self.conn, tenant_id=T1,
                                   card_id=self.card, entities=[space],
                                   owner_ref="ops-lead", now=NOW)
        notice = drafted["notice_id"]
        record_approval(self.conn, tenant_id=T1, notice_id=notice,
                        approver_ref="dean-rivera", reason="cc")
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.notices SET state = 'notice_active', "
                        "expiry = now() + interval '1 day' "
                        "WHERE notice_id = %s", (notice,))
            receipt = f"SM-{sfx}"
            cur.execute(
                "INSERT INTO spine.delivery_projections (tenant_id, "
                "notice_id, recipient_ref, channel, endpoint, state, "
                "receipt_ref) VALUES (%s,%s,%s,'sms','+15550153',"
                "'gateway_accepted',%s)", (T1, notice, ref, receipt))
            cur.execute(
                "INSERT INTO spine.delivery_projections (tenant_id, "
                "notice_id, recipient_ref, channel, endpoint, state, "
                "deferred_until) VALUES (%s,%s,%s,'email',"
                "'m@example.edu',%s,now()+interval '10 minutes')",
                (T1, notice, ref, sib_state))
        return notice, ref, receipt

    def _email_state(self, notice, ref):
        with self.conn.cursor() as cur:
            cur.execute("SELECT state, detail FROM "
                        "spine.delivery_projections WHERE notice_id = %s "
                        "AND recipient_ref = %s AND channel = 'email'",
                        (notice, ref))
            return cur.fetchone()

    def test_a_DELIVERED_primary_CANCELS_the_held_fallback(self):
        notice, ref, receipt = self._two_channel_notice("held", "queued")
        record_dlr(self.conn, tenant_id=T1, provider_ref=receipt,
                   status="delivered")
        state, detail = self._email_state(notice, ref)
        self.assertEqual(state, "endpoint_suppressed",
                         "the fallback email fired even though the SMS was "
                         "delivered — the member got the notice twice")
        self.assertIn("delivered first", (detail or "").lower())
        # the cancellation is SEALED per row, not only projected.
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.event_staging WHERE "
                        "card_id = %s AND literal = "
                        "'delivery.endpoint_suppressed' AND "
                        "payload->>'why' = 'sibling_delivered'",
                        (self.card,))
            self.assertEqual(cur.fetchone()[0], 1,
                             "the cancellation left no chain record")

    def test_a_FAILED_primary_does_NOT_cancel_the_fallback(self):
        """The whole point of a fallback: if the primary FAILED, the
        held email must still go."""
        notice, ref, receipt = self._two_channel_notice("failed", "queued")
        record_dlr(self.conn, tenant_id=T1, provider_ref=receipt,
                   status="failed")
        state, _ = self._email_state(notice, ref)
        self.assertEqual(state, "queued",
                         "a FAILED primary cancelled its own fallback — "
                         "the member gets nothing")

    def test_a_sibling_AT_THE_WIRE_is_NOT_cancelled(self):
        """A sibling already sending/accepted may have bytes out;
        duplicates-over-drops tolerates that — the cancel only prevents an
        un-happened send."""
        notice, ref, receipt = self._two_channel_notice(
            "wire", "gateway_accepted")
        record_dlr(self.conn, tenant_id=T1, provider_ref=receipt,
                   status="delivered")
        state, _ = self._email_state(notice, ref)
        self.assertEqual(state, "gateway_accepted",
                         "a sibling already at the wire was reached back "
                         "and cancelled — unsending what may already have "
                         "left")


if __name__ == "__main__":
    unittest.main()
