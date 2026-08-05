"""G-22 seam 1a — the BACK of the provable walking skeleton.

A real card walks §5.5's six steps → §5.6 composition → a named human's
approval → §5.7's epoch, stopping at an AUTHORIZED-BUT-UNSENT outbox
item. This is the first end-to-end integration witness in the repo: it
walks a card through the REAL PRODUCERS, not a hand-built fixture of
their output (a door burned that lesson in — a witness built on a
fixture cannot see the producer it is about).

**NOTHING SENDS.** `proceed_to_wire` authorizes a call it does not make;
there is no provider. "Zero provider calls" here proves the epoch, not
AC-2's worker-race leg (which needs a real wire, 200 trials, 2 channels).
"""
import hashlib
import sys
import pathlib
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.token import (  # noqa: E402
    issue_token, snapshot_commitment)
from packages.spine.notify.dispatch import (  # noqa: E402
    claim_for_send, proceed_to_wire)
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
RELEASE = "walking-skeleton-graph/v1"
#: Safely in the real past — the membership mirror's freshness
#: trigger refuses an `as_of` later than the DB's wall-clock now().
NOW = datetime(2026, 8, 5, 4, 0, tzinfo=timezone.utc)
APPROVER = "dean-rivera"          # a named human in the tenant registry


class WalkingSkeletonBackSeam(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            # the release in force for this walk — ratified TODAY so it
            # wins `_release_in_force`'s ratified_at DESC
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind = 'edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (G-22)',"
                "'2026-08-05','the walking-skeleton campus')", (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (T1, RELEASE, cls.ontology,
                 '{"source": "synthetic fixture", "ingestion_run": "g22"}'))
            # one affected space, seeded as a node so the engine reads it
            # through graph.* lawfully
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance) VALUES "
                "(%s,%s,%s,'space-skel-3f','space','Skeleton Hall 3F',"
                "'asserted_fact','{\"source_document\":\"plan.pdf\"}')",
                (T1, RELEASE, cls.ontology))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def _card_with_residents(self, *, people, prefix):
        """A triaged card whose affected space holds `people` fictional
        residents — seeded through `spine.memberships`, the engine's
        real input (fictional register only: @example-shaped refs)."""
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
            for i in range(people):
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,'space-skel-3f','residence',"
                    "%s,'sis.housing',%s,%s)",
                    (T1, f"{prefix}-{i:02d}", NOW - timedelta(days=30),
                     NOW - timedelta(hours=1), NOW))
            # ONE resident declares this space's failure blocks them, so
            # §5.5 step 4 (union declared dependencies) is not a no-op in
            # this fixture and its high_need flag becomes observable.
            cur.execute(
                "INSERT INTO spine.declared_dependencies (tenant_id, "
                "member_ref, target_ref, target_kind, relation, placed_at) "
                "VALUES (%s,%s,'space-skel-3f','space','depends on it',%s)",
                (T1, f"{prefix}-00", NOW - timedelta(days=5)))
        return card

    # ── the seam: a real card from routed to authorized-but-unsent ──
    def test_A_REAL_CARD_WALKS_TO_AN_AUTHORIZED_BUT_UNSENT_OUTBOX_ITEM(self):
        card = self._card_with_residents(people=8, prefix="skel")

        # ① THE MACHINE: assess the audience and draft the notice. It
        #    STOPS here — it never approves.
        drafted = assess_and_draft(
            self.conn, tenant_id=T1, card_id=card,
            entities=["space-skel-3f"], owner_ref="ops-lead", now=NOW)
        self.assertEqual(drafted["recipient_count"], 8,
                         "the six §5.5 steps did not reach the 8 residents "
                         "the campus holds")
        with self.conn.cursor() as cur:
            # the ratified depth bound (§7d row 10 = 4) is SEALED, pinning
            # the constant a sabotage of DEPTH_BOUND would otherwise move
            # invisibly (a single-hop campus reaches the same set at any
            # depth); and step 4 flagged the declaring resident high_need.
            cur.execute("SELECT threshold_versions->>'depth_bound', "
                        "inclusion_traces FROM spine.impact_snapshots "
                        "WHERE snapshot_id = %s", (drafted["snapshot_id"],))
            depth, traces = cur.fetchone()
        self.assertEqual(depth, "4",
                         "the sealed depth bound is not §7d row 10's 4")
        self.assertTrue(any(t.get("high_need") for t in traces),
                        "no high_need holder — union of declared "
                        "dependencies (step 4) did not run")
        with self.conn.cursor() as cur:
            cur.execute("SELECT state, approval_id FROM spine.notices "
                        "WHERE notice_id = %s", (drafted["notice_id"],))
            state, approval_id = cur.fetchone()
        self.assertEqual(state, "draft",
                         "the machine advanced the notice past draft — it "
                         "must stop for a named human")
        self.assertIsNone(approval_id)

        # ② THE NAMED HUMAN: approve. The fixture supplies the human the
        #    covenant requires; the code keeps the gate real.
        approval = record_approval(
            self.conn, tenant_id=T1, notice_id=drafted["notice_id"],
            approver_ref=APPROVER, reason="the elevator outage affects 3F")
        with self.conn.cursor() as cur:
            cur.execute("SELECT snapshot_digest, state FROM spine.approvals a "
                        "JOIN spine.notices n ON n.approval_id = a.approval_id "
                        "WHERE a.approval_id = %s", (approval,))
            sealed, notice_state = cur.fetchone()
        self.assertEqual(notice_state, "approved")
        self.assertEqual(
            bytes(sealed),
            snapshot_commitment(self.conn, tenant_id=T1,
                                snapshot_id=drafted["snapshot_id"]),
            "the approval does not bind the audience the machine sealed")

        # ③ THE WORKER: a case token, an outbox item, claim, and the
        #    epoch's compare-and-proceed — authorizing a wire it makes to
        #    no provider.
        import json
        token = issue_token(self.conn, tenant_id=T1, approval_id=approval,
                            kind="case")
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, "
                "payload_ref) VALUES (%s,'notice.dispatch',%s) "
                "RETURNING outbox_id",
                (T1, json.dumps({"notice_id": drafted["notice_id"]})))
            outbox = str(cur.fetchone()[0])
        claim_for_send(self.conn, tenant_id=T1, outbox_id=outbox,
                       claimant="worker-one", lease_seconds=60)
        proceed_to_wire(self.conn, tenant_id=T1, outbox_id=outbox,
                        claimant="worker-one")

        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.outbox WHERE outbox_id = %s",
                        (outbox,))
            self.assertEqual(cur.fetchone()[0], "executed",
                             "the epoch did not authorize the lawful send")
        # NOTHING SENT: there is no provider, no dispatch record — the
        # skeleton authorizes the wire and stops, exactly as the arc says.
        self.assertTrue(token, "no token — the authorization has no capability")

    def test_THE_MACHINE_NEVER_APPROVES_ITS_OWN_DRAFT(self):
        """The covenant, witnessed directly: `assess_and_draft` produces
        a `draft` with a NULL approval and no token — the machine
        computes who is affected but never decides to reach them."""
        card = self._card_with_residents(people=5, prefix="nomac")
        drafted = assess_and_draft(
            self.conn, tenant_id=T1, card_id=card,
            entities=["space-skel-3f"], owner_ref="ops-lead", now=NOW)
        with self.conn.cursor() as cur:
            cur.execute("SELECT state, approval_id FROM spine.notices "
                        "WHERE notice_id = %s", (drafted["notice_id"],))
            self.assertEqual(cur.fetchone(), ("draft", None))
            cur.execute("SELECT count(*) FROM spine.approvals WHERE "
                        "card_id = %s", (card,))
            self.assertEqual(cur.fetchone()[0], 0,
                             "the machine sealed an approval")


if __name__ == "__main__":
    unittest.main()
