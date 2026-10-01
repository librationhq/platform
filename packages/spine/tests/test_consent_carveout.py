"""D4 door P0-1 — A CONSENT OPT-OUT NEVER SILENCES AN EMERGENCY.

The D4 door found the gravest possible defect in the pivot: after a member
texts STOP, the outbound mint suppressed EVERY notice to them — including
an urgent evacuation alert — because the opt-out branch carried no urgency
carve-out. Canon (ARCHITECTURE.md:833) is explicit that the FCC school
ruling exempts the emergency exception from consent: "routine notices are
expressly not emergencies". A member who opts out of routine texts is
still on the evacuation list because they live in the building.

These witness the band as RATIFIED — Q-38 RULED by the founder 2026-08-08,
confirming it exactly as built: safety-adjacent / urgent / critical
OVERRIDE the opt-out; routine / elevated HONOR it (an opt-out is a
member's affirmative act, stronger than a quiet-hours comfort, so
`elevated` honors it — deliberately narrower than Q-32's quiet-hours band).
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
from packages.spine.notify import send as send_mod  # noqa: E402
from packages.spine.notify.send import run_send  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
RELEASE = "consent-carveout-graph/v1"
NOW = datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc)


class Adapter:
    wire = "fake"

    def __init__(self):
        self.sent = []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append(endpoint)
        return f"SM-{client_ref[:8]}"


class ConsentCarveout(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            # a configured clock so the ROUTINE control does not trip
            # Q-31's un-configured-campus refusal — this suite is about
            # CONSENT, not the quiet-hours window.
            cur.execute("UPDATE spine.tenants SET timezone = "
                        "'America/Los_Angeles' WHERE tenant_id = %s", (T1,))
            # a window that does NOT cover the present moment, so the
            # routine control SUPPRESSES on opt-out rather than deferring
            # on quiet hours — the subject is consent, and a held row
            # would make sent==[] pass for the wrong reason.
            cur.execute("UPDATE spine.send_policy SET value = "
                        "'{\"start\": \"03:00\", \"end\": \"03:01\"}' "
                        "WHERE policy_key = 'quiet_hours'")
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (D4-P0-1)',"
                "'2026-08-08','the carve-out campus') ON CONFLICT DO NOTHING",
                (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s) "
                "ON CONFLICT DO NOTHING",
                (T1, RELEASE, cls.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"co"}'))
            for sfx in ("urgent", "routine"):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s,%s,%s,%s,'space',%s,'asserted_fact',%s) "
                    "ON CONFLICT DO NOTHING",
                    (T1, RELEASE, cls.ontology, f"space-co-{sfx}",
                     f"Carveout Hall {sfx}",
                     '{"source_document": "plan.pdf"}'))

    @classmethod
    def tearDownClass(cls):
        with cls.conn.cursor() as cur:
            cur.execute("UPDATE spine.tenants SET timezone = NULL "
                        "WHERE tenant_id = %s", (T1,))
            cur.execute("UPDATE spine.send_policy SET value = "
                        "'{\"start\": \"22:00\", \"end\": \"07:00\"}' "
                        "WHERE policy_key = 'quiet_hours'")
        cls.conn.close()

    def _opted_out_notice(self, sfx, urgency):
        space = f"space-co-{sfx}"
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
            ref = f"co-{sfx}-00"
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, "
                "mirrored_at) VALUES (%s,%s,%s,'residence',%s,'sis.housing',"
                "%s,%s)", (T1, ref, space, NOW - timedelta(days=30),
                           NOW - timedelta(hours=1), NOW))
            # the member has OPTED OUT — exactly what a STOP text writes.
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at, opted_out) "
                "VALUES (%s,%s,'sms','+15550150','member_sms_stop',%s,%s,"
                "true)", (T1, ref, NOW - timedelta(hours=1), NOW))
        drafted = assess_and_draft(self.conn, tenant_id=T1, card_id=card,
                                   entities=[space], owner_ref="ops-lead",
                                   now=NOW, urgency=urgency)
        record_approval(self.conn, tenant_id=T1,
                        notice_id=drafted["notice_id"],
                        approver_ref="dean-rivera",
                        reason="the outage affects Carveout Hall")
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, "
                "payload_ref) VALUES (%s,'notice.dispatch',%s) "
                "RETURNING outbox_id",
                (T1, json.dumps({"notice_id": drafted["notice_id"]})))
            outbox = str(cur.fetchone()[0])
        return drafted["notice_id"], outbox

    def _state(self, notice):
        with self.conn.cursor() as cur:
            cur.execute("SELECT state, detail FROM "
                        "spine.delivery_projections WHERE notice_id = %s",
                        (notice,))
            return cur.fetchone()

    def test_an_URGENT_notice_REACHES_an_opted_out_member(self):
        notice, outbox = self._opted_out_notice("urgent", "urgent")
        adapter = Adapter()
        run_send(self.conn, tenant_id=T1, outbox_id=outbox,
                 claimant="w-co-u", adapter=adapter)
        self.assertEqual(adapter.sent, ["+15550150"],
                         "an URGENT notice was suppressed by a consent "
                         "opt-out — a member missed an evacuation alert "
                         "they were on the list for")
        state, _ = self._state(notice)
        self.assertEqual(state, send_mod._ACCEPT_STATE["sms"])

    def test_a_ROUTINE_notice_HONORS_the_opt_out(self):
        notice, outbox = self._opted_out_notice("routine", "routine")
        adapter = Adapter()
        run_send(self.conn, tenant_id=T1, outbox_id=outbox,
                 claimant="w-co-r", adapter=adapter)
        self.assertEqual(adapter.sent, [],
                         "a ROUTINE notice ignored the opt-out — the "
                         "comfort feature overrode the member's own act")
        state, detail = self._state(notice)
        self.assertEqual(state, "endpoint_suppressed")
        self.assertEqual(detail, "opted_out")


if __name__ == "__main__":
    unittest.main()
