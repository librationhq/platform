"""Q-19, RULED ("it depends on what changed") — the SECOND assessment.

`reassess_notice` runs §5.5 again on a card whose notice a named human
already APPROVED, diffs against the approval's sealed snapshot, and does
what the ruling says: a CRITERIA change INVALIDATES (the notice returns to
`pending_approval` under a CAS — a domain event the approver must re-see;
the dispatch fence then refuses the stale authorization); a WITHIN-BAND,
additions-only membership delta under unchanged criteria RIDES the
standing approval (§7d row 7: +10% or +20 members — recorded as an
UNRATIFIED `impact_deltas` row, `kind='reassessed'`, per 0007's own law
that only rule-computed additions ride unratified); OUT-OF-BAND growth —
or ANY removal, which 0007 forbids riding unratified — RE-TOUCHES the
approver (the same CAS back to `pending_approval`). Every branch seals a
fresh snapshot and stages the ratified `impact.reassessed` literal, so
the second look is IN the record whatever it concluded.

Fixture = the 1a pattern (a triaged card + residents on this witness's
own release; the REAL producers end to end). NOT COVERED HERE (named):
the `notice_active` → corrected-revision branch — unreachable until
delivery (G-21) makes `notice_active` reachable; `reassess_notice`
REFUSES it by name rather than pretending.
"""
import json
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.dispatch import (  # noqa: E402
    EpochStale, claim_for_send, current_epoch, proceed_to_wire)
from packages.spine.notify.reassess import reassess_notice  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
RELEASE = "reassess-graph/v1"
NOW = datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc)
APPROVER = "dean-rivera"


class Reassess(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (Q-19)',"
                "'2026-08-06','the reassess campus')", (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (T1, RELEASE, cls.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"q19"}'))
            # ONE SPACE PER TEST — a mirrored membership is a recorded
            # belief the schema forbids deleting (supersede-only trigger),
            # so tests isolate by DISTINCT spaces, never by cleanup.
            for sfx in ("ride", "band", "crit", "ref"):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s,%s,%s,%s,'space',%s,'asserted_fact',"
                    "'{\"source_document\":\"plan.pdf\"}')",
                    (T1, RELEASE, cls.ontology, f"space-q19-{sfx}",
                     f"Reassess Hall {sfx}"))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def _member(self, space, ref):
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, "
                "mirrored_at) VALUES (%s,%s,%s,'residence',%s,"
                "'sis.housing',%s,%s)",
                (T1, ref, space, NOW - timedelta(days=30),
                 NOW - timedelta(hours=1), NOW))

    def _approved_notice(self, prefix, people=3):
        space = f"space-q19-{prefix}"
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
        for i in range(people):
            self._member(space, f"{prefix}-{i:02d}")
        drafted = assess_and_draft(
            self.conn, tenant_id=T1, card_id=card, entities=[space],
            owner_ref="ops-lead", now=NOW)
        record_approval(self.conn, tenant_id=T1,
                        notice_id=drafted["notice_id"], approver_ref=APPROVER,
                        reason="the outage affects Reassess Hall")
        return card, drafted

    def test_a_WITHIN_BAND_addition_RIDES_the_standing_approval(self):
        card, drafted = self._approved_notice("ride", people=3)
        self._member("space-q19-ride", "ride-new-03")     # +1 ≤ max(10%, 20)
        out = reassess_notice(
            self.conn, tenant_id=T1, card_id=card,
            notice_id=drafted["notice_id"], entities=["space-q19-ride"], now=NOW)
        self.assertEqual(out["classification"], "rides", out)
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.notices WHERE notice_id=%s",
                        (drafted["notice_id"],))
            self.assertEqual(cur.fetchone()[0], "approved",
                             "a within-band addition must RIDE, not re-gate")
            cur.execute("SELECT kind, direction, ratified_by FROM "
                        "spine.impact_deltas WHERE card_id=%s", (card,))
            kind, direction, ratified_by = cur.fetchone()
            self.assertEqual((kind, direction), ("reassessed", "addition"))
            self.assertIsNone(ratified_by,
                              "a rule-computed addition rides UNRATIFIED "
                              "(0007's own law)")
            cur.execute("SELECT count(*) FROM spine.event_staging WHERE "
                        "card_id=%s AND literal='impact.reassessed'", (card,))
            self.assertEqual(cur.fetchone()[0], 1,
                             "the second look is not in the record")
        # THE WIRE-TRUTH, not the false witness the door refused: the
        # notice stays approved and `current_epoch` alone reads green —
        # but the ride's own fresh seal moved the card's newest snapshot,
        # so the REAL fence (`proceed_to_wire`'s signed-vs-newest leg)
        # refuses FOREVER. Fail-closed (nobody unseen reachable); the
        # ride is RECORD-ONLY until the band-aware leg lands with G-21.
        current_epoch(self.conn, tenant_id=T1,
                      notice_id=drafted["notice_id"])
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, "
                "payload_ref) VALUES (%s,'notice.dispatch',%s) "
                "RETURNING outbox_id",
                (T1, json.dumps({"notice_id": drafted["notice_id"]})))
            outbox = str(cur.fetchone()[0])
        claim_for_send(self.conn, tenant_id=T1, outbox_id=outbox,
                       claimant="worker-q19", lease_seconds=60)
        with self.assertRaises(EpochStale):
            proceed_to_wire(self.conn, tenant_id=T1, outbox_id=outbox,
                            claimant="worker-q19")

    def test_OUT_OF_BAND_growth_RETOUCHES_the_approver(self):
        card, drafted = self._approved_notice("band", people=3)
        for i in range(21):                          # +21 > max(10%, 20)
            self._member("space-q19-band", f"band-new-{i:02d}")
        out = reassess_notice(
            self.conn, tenant_id=T1, card_id=card,
            notice_id=drafted["notice_id"], entities=["space-q19-band"], now=NOW)
        self.assertEqual(out["classification"], "retouch", out)
        with self.conn.cursor() as cur:
            cur.execute("SELECT state, approval_id FROM spine.notices "
                        "WHERE notice_id=%s", (drafted["notice_id"],))
            state, approval_id = cur.fetchone()
            self.assertEqual(state, "pending_approval",
                             "out-of-band growth must re-touch the approver")
            self.assertIsNone(approval_id, "the stale approval still rides")
        # THE FENCE NOW REFUSES the stale authorization — the invalidation
        # composes with dispatch honestly.
        with self.assertRaises(EpochStale):
            current_epoch(self.conn, tenant_id=T1,
                          notice_id=drafted["notice_id"])
        # ...and the ruled FRESH GATE has a DOOR (door F3): the approver
        # re-sees and re-approves — approve is the statespec's own lawful
        # exit from pending_approval, now implemented.
        approval2 = record_approval(
            self.conn, tenant_id=T1, notice_id=drafted["notice_id"],
            approver_ref=APPROVER, reason="re-seen after the growth")
        self.assertTrue(approval2)
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.notices WHERE notice_id=%s",
                        (drafted["notice_id"],))
            self.assertEqual(cur.fetchone()[0], "approved",
                             "the fresh gate did not re-open")

    def test_a_CRITERIA_change_INVALIDATES(self):
        card, drafted = self._approved_notice("crit", people=3)
        out = reassess_notice(
            self.conn, tenant_id=T1, card_id=card,
            notice_id=drafted["notice_id"], entities=["space-q19-crit"], now=NOW,
            criteria_version="criteria/v2-test")
        self.assertEqual(out["classification"], "invalidated", out)
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.notices WHERE notice_id=%s",
                        (drafted["notice_id"],))
            self.assertEqual(cur.fetchone()[0], "pending_approval",
                             "a criteria change must invalidate the approval")

    def test_REFUSALS_are_loud_and_named(self):
        card, drafted = self._approved_notice("ref", people=3)
        # the G-21-deferred branch, by name — approval kept: the schema's
        # own approval_before_flight CHECK forbids an in-flight notice
        # without one, which is the covenant working.
        with self.conn.cursor() as cur:
            # expiry too: the schema's expiry_in_flight CHECK enforces
            # §5.6's full triad (owner · approval · expiry) on any
            # in-flight notice — both refusals here are the covenant.
            cur.execute("UPDATE spine.notices SET state='notice_active', "
                        "expiry = now() + interval '7 days' "
                        "WHERE notice_id=%s", (drafted["notice_id"],))
        with self.assertRaises(ValueError) as caught:
            reassess_notice(self.conn, tenant_id=T1, card_id=card,
                            notice_id=drafted["notice_id"],
                            entities=["space-q19-ref"], now=NOW)
        self.assertIn("G-21", str(caught.exception),
                      "the corrected-revision deferral is not named")
        with self.conn.cursor() as cur:   # a draft notice: nothing to ride
            cur.execute("UPDATE spine.notices SET state='draft', "
                        "approval_id=NULL WHERE notice_id=%s",
                        (drafted["notice_id"],))
        with self.assertRaises(ValueError):
            reassess_notice(self.conn, tenant_id=T1, card_id=card,
                            notice_id=drafted["notice_id"],
                            entities=["space-q19-ref"], now=NOW)


if __name__ == "__main__":
    unittest.main()
