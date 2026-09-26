"""G-22 seam 1c — THE JOIN: one real card, front to back to PROOF.

The ruled arc's step 1, walked hop by hop: a member's report enters through
the REAL intake (`submit_report`, the damper path) → the front seam walks it
(`understand_and_route`, DURABLE breaker, §5.1's U1-U8 with a stubbed
confident `call`) → **the §5.3 WORK ORDER is drafted from the sealed route**
(`draft_work_order` + `OwnStore`, left honestly OPEN — the ops work is in
flight when the notice is authorized) → the routed outcome's OWN entities +
owner feed the back seam (`assess_and_draft` → a NAMED HUMAN's
`record_approval` → `issue_token` → outbox → `claim_for_send` →
`proceed_to_wire`) — stopping AUTHORIZED-BUT-UNSENT. Then the crown:
`fold_staging` → `checkpoint_card` (a REAL RFC-3161 token from the local
test-TSA) → `export_card` → a FILE → `verify_export` against a PINNED CA —
**the same walked card, PROVABLE by a skeptic with no access to us**; and a
tampered byte of that file FAILS at `chain` (the witness carries its own
sabotage).

**THE ASSIGNMENT HOP IS NOT WALKED, AND THE REASON IS NAMED (the 1c
door's P1 — the ruled sentence lists it):** §5.4's assignment seals
(`assign.assigned` / `assign.acknowledged`) are NOT in the ratified
vocabulary — that ratification is founder-parked Q-18 — so an assignment
hop would be an UNSEALABLE state change and therefore UNPROVABLE; putting
it inside a provable walk would fake exactly what this skeleton exists to
prove. It joins the walk the day Q-18 is ruled.

**THE FIXTURE IS ITS OWN RELEASE** (the 1a/proof witnesses' pattern —
nothing is invented on the seeded campus): `space-join-hall`, a residence
hall with a `route_to` owner seat and three fictional residents in
`spine.memberships` — the engine's real inputs. The seams' data joints are
the point: the walk's `entities` list IS `assess_and_draft`'s, the
Assignment's `owner_ref` IS the notice's owner, and every staged event
binds THIS card, so the tenant chain folds genesis-rooted and COVERAGE
holds.

**NOT DONE HERE (named):** ~~no production glue function~~ **— STRUCK FOR
THE WORK-ORDER HOP, 2026-09-24 (Journey 2 G1; old words kept):**
`worker._draft_work_orders` (organ 9) now drafts the §5.3 order in
production through the same `draft_work_order` + `OwnStore` this witness
calls by hand at ②b; the rest of the sentence still holds — the human
approval gate in the middle is the point, so production runs these seams
at different moments; a future api caller of the walk must land with its
`walk_known` enumeration + its own fires-pattern witness (the piece-3
door's F1 law). The web/ render of the elevated interstitial is piece 4's
other half.
"""
import base64
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.intake.damper import submit_report  # noqa: E402
from packages.spine.walk import understand_and_route  # noqa: E402
from packages.spine.route.resolve import Assignment  # noqa: E402
from packages.spine.understand.contracts import STEPS  # noqa: E402
from packages.spine.understand.health_store import DbProviderHealth  # noqa: E402
from packages.spine.workorder.store import (  # noqa: E402
    OwnStore, draft_work_order)
from packages.spine.workorder.contract import Created  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.token import issue_token, load_token  # noqa: E402
from packages.spine.notify.dispatch import (  # noqa: E402
    claim_for_send, proceed_to_wire)
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.store.anchor import (  # noqa: E402
    checkpoint_card, local_tsa_signer)
from packages.spine.proof.export import (  # noqa: E402
    export_card, read_export, write_export)
from packages.spine.proof.verify import verify_export  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
RELEASE = "walk-join-graph/v1"
#: ratified TODAY so it wins `_release_in_force`'s ratified_at DESC over
#: the migration-seeded campus (the 1a witness's proven pattern).
NOW = datetime(2026, 8, 5, 14, 0, tzinfo=timezone.utc)
APPROVER = "dean-rivera"


def _generate_local_tsa(d):
    def run(*args):
        subprocess.run(["openssl", *args], check=True, capture_output=True,
                       cwd=d, timeout=30)
    run("req", "-x509", "-newkey", "rsa:2048", "-keyout", "ca.key",
        "-out", "ca.crt", "-days", "1", "-nodes", "-subj", "/CN=Join TSA CA")
    run("req", "-newkey", "rsa:2048", "-keyout", "tsa.key",
        "-out", "tsa.csr", "-nodes", "-subj", "/CN=Join TSA")
    with open(os.path.join(d, "ext.cnf"), "w") as f:
        f.write("[ext]\nextendedKeyUsage=critical,timeStamping\n")
    run("x509", "-req", "-in", "tsa.csr", "-CA", "ca.crt", "-CAkey", "ca.key",
        "-CAcreateserial", "-out", "tsa.crt", "-days", "1",
        "-extfile", "ext.cnf", "-extensions", "ext")
    with open(os.path.join(d, "tsa.cnf"), "w") as f:
        f.write("[tsa]\nserial=./serial\ncrypto_device=builtin\n"
                "signer_cert=./tsa.crt\ncerts=./ca.crt\nsigner_key=./tsa.key\n"
                "signer_digest=sha256\ndefault_policy=1.2.3.4.1\n"
                "digests=sha256\naccuracy=secs:1\nclock_precision_digits=0\n"
                "ordering=yes\ntsa_name=yes\ness_cert_id_chain=no\n")
    with open(os.path.join(d, "serial"), "w") as f:
        f.write("01\n")


class JoinSeam(unittest.TestCase):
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
                "ratified_at, note) VALUES (%s,'graph','founder (G-22 1c)',"
                "'2026-08-05','the join campus')", (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (T1, RELEASE, cls.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"join"}'))
            for node, kind, label in (
                    ("space-join-hall", "space", "Join Hall"),
                    ("space-join-annex", "space", "Join Annex"),
                    ("seat-join-owner", "duty_seat", "Join Facilities Desk")):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s,%s,%s,%s,%s,%s,'asserted_fact',"
                    "'{\"source_document\":\"plan.pdf\"}')",
                    (T1, RELEASE, cls.ontology, node, kind, label))
            # the hall routes to its owner seat — the resolver reads
            # route_to ON the resolved entity (measured; no ancestry walk).
            cur.execute(
                "INSERT INTO spine.graph_edges (tenant_id, release_id, "
                "ontology_release, edge_type, src_node, dst_node, "
                "epistemic_class, provenance, attrs) VALUES "
                "(%s,%s,%s,'route_to','space-join-hall','seat-join-owner',"
                "'asserted_fact','{\"source_document\":\"plan.pdf\"}',"
                "'{\"issue_class\":\"utility.electric_power\"}')",
                (T1, RELEASE, cls.ontology))
            # three fictional residents — the criteria engine's REAL input.
            for i in range(3):
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,'space-join-hall',"
                    "'residence',%s,'sis.housing',%s,%s)",
                    (T1, f"join-{i:02d}", NOW - timedelta(days=30),
                     NOW - timedelta(hours=1), NOW))
        cls.tsa_dir = tempfile.mkdtemp(prefix="libration-join-tsa-")
        _generate_local_tsa(cls.tsa_dir)
        with open(os.path.join(cls.tsa_dir, "ca.crt"), "rb") as f:
            cls.trusted_ca = f.read()

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()
        shutil.rmtree(cls.tsa_dir, ignore_errors=True)

    @staticmethod
    def _confident(step):
        base = {"rationale": "because", "confidence": 0.9}
        return {**{
            "u1": {**base, "campus_relevant": True, "emergency_like": False,
                   "person_implicating": False},
            "u2": {**base, "leaf": "utility.electric_power"},
            "u3": {**base,
                   "graph_release_ref": RELEASE,
                   "candidates": [
                       {"entity_ref": "space-join-hall", "rank": 1,
                        "score": 0.95},
                       {"entity_ref": "space-join-annex", "rank": 2,
                        "score": 0.20}]},
            "u4": {**base, "urgency": "urgent", "safety_adjacent": False,
                   "person_implicating": False},
            "u5": {**base},
            "u6": {**base},
            "u7": {**base, "issue_description": "the hall lost power"},
            "u8": {**base},
        }[step]}

    def test_ONE_CARD_walks_INTAKE_to_UNSENT_and_is_PROVABLE(self):
        # ① INTAKE — the real damper door; the server's own provenance.
        out = submit_report(
            self.conn, tenant_id=T1, source_channel="member_web",
            reporter_ref="join-reporter@example.edu",
            verification_tier="unverified",
            content_text="The hall lost all power tonight and the outlets "
                         "in every room are dead.",
            occurred_at=None,
            provenance={"source": "member_web", "chain": "direct",
                        "time": NOW.isoformat()})
        self.assertEqual(out["disposition"], "admitted", out)
        card = out["card_id"]
        with self.conn.cursor() as cur:
            cur.execute("SELECT base FROM spine.cards WHERE card_id = %s",
                        (card,))
            self.assertEqual(cur.fetchone()[0], "received",
                             "intake must hand the walk a received card")

        # ② THE FRONT SEAM — understood and routed, DURABLE breaker.
        walked = understand_and_route(
            self.conn, tenant_id=T1, card_id=card,
            call=lambda step, prompt, on_progress: self._confident(step),
            prompts={s: f"prompt for {s}" for s in STEPS},
            input_refs=[f"report:{out['report_id']}"],
            model_for=lambda s: ("stub-model", "v0"),
            taxonomy_release="issue-taxonomy/v0",
            calendar_window="business_hours", now=NOW,
            health=DbProviderHealth(
                lambda: psycopg.connect(db_util.DSN, autocommit=True)))
        self.assertEqual(walked["route"], "continue")
        self.assertIsInstance(walked["outcome"], Assignment)
        self.assertEqual(walked["outcome"].owner_ref, "seat-join-owner")
        self.assertEqual(walked["entities"], ["space-join-hall"])

        # ②b THE §5.3 WORK ORDER — the ruled sentence's next hop: the
        #    packet composes from THIS card's sealed route (never raw
        #    content), the lease admits one draft, and the order stays
        #    OPEN — the ops work is in flight while the notice goes out.
        wo_id, wo_outcome = draft_work_order(
            self.conn, tenant_id=T1, card_id=card,
            port=OwnStore(self.conn, T1))
        self.assertIsInstance(wo_outcome, Created,
                              "the own-store port did not accept the packet")
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.work_orders WHERE "
                        "tenant_id = %s AND wo_id = %s", (T1, wo_id))
            self.assertIsNotNone(cur.fetchone(),
                                 "no work-order row for the walked card")

        # ③ THE BACK SEAM — the walk's OWN outputs are the joints: its
        #    entities seed the audience, its Assignment owner owns the
        #    notice. The machine drafts and STOPS.
        drafted = assess_and_draft(
            self.conn, tenant_id=T1, card_id=card,
            entities=walked["entities"],
            owner_ref=walked["outcome"].owner_ref, now=NOW)
        self.assertEqual(drafted["recipient_count"], 3,
                         "the audience is not the hall's three residents")
        with self.conn.cursor() as cur:
            cur.execute("SELECT state, owner_ref FROM spine.notices "
                        "WHERE notice_id=%s", (drafted["notice_id"],))
            state, owner = cur.fetchone()
            self.assertEqual(state, "draft",
                             "the machine advanced past draft on its own")
            # the owner JOINT read back: the Assignment's owner IS the
            # notice's owner (the 1c door's P3 — wired but unasserted).
            self.assertEqual(owner, "seat-join-owner",
                             "the notice's owner is not the Assignment's")
            # release COHERENCE route→assess (the goal-body's 1c line,
            # witnessed at its observable seam: the audience was computed
            # on the SAME graph release the route sealed; the full pin —
            # passing route's release INTO assess — is docketed, not
            # built).
            cur.execute("SELECT payload->>'graph_release' FROM "
                        "spine.event_staging WHERE card_id = %s AND "
                        "literal = 'route.resolved'", (card,))
            route_release = cur.fetchone()[0]
            cur.execute("SELECT graph_release_ref FROM "
                        "spine.impact_snapshots WHERE snapshot_id = %s",
                        (drafted["snapshot_id"],))
            self.assertEqual(
                cur.fetchone()[0], route_release,
                "the audience was assessed on a DIFFERENT graph release "
                "than the route sealed — the drift the epoch fence only "
                "covers claim→wire")

        # ④ THE NAMED HUMAN approves; then token → outbox → claim →
        #    proceed_to_wire. AUTHORIZED, UNSENT. (The outbox row is a
        #    hand INSERT because no send-worker/producer exists in the
        #    repo yet — the 1a witness's admitted pattern, inherited.)
        approval = record_approval(
            self.conn, tenant_id=T1, notice_id=drafted["notice_id"],
            approver_ref=APPROVER,
            reason="the outage affects every Join Hall resident")
        token = issue_token(self.conn, tenant_id=T1, approval_id=approval,
                            kind="case")
        # loaded through THE ONLY LAWFUL PRODUCER — it validates or raises
        # (the 1c door's P3: truthiness where strength was available).
        self.assertEqual(load_token(self.conn, tenant_id=T1,
                                    token_id=token).kind, "case")
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, "
                "payload_ref) VALUES (%s,'notice.dispatch',%s) "
                "RETURNING outbox_id",
                (T1, json.dumps({"notice_id": drafted["notice_id"]})))
            outbox = str(cur.fetchone()[0])
        claim_for_send(self.conn, tenant_id=T1, outbox_id=outbox,
                       claimant="worker-join", lease_seconds=60)
        proceed_to_wire(self.conn, tenant_id=T1, outbox_id=outbox,
                        claimant="worker-join")
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.outbox WHERE outbox_id=%s",
                        (outbox,))
            self.assertEqual(cur.fetchone()[0], "executed",
                             "the epoch did not authorize the lawful send")
            cur.execute("SELECT state FROM spine.notices WHERE notice_id=%s",
                        (drafted["notice_id"],))
            self.assertEqual(
                cur.fetchone()[0], "approved",
                "the notice moved past approved — something SENT; the "
                "skeleton stops at the authorized wire")

        # ⑤ THE CROWN — the SAME walked card, sealed and PROVABLE: fold
        #    the tenant chain (genesis-rooted — the baseline was zero),
        #    anchor the card with a REAL RFC-3161 token, export to a FILE,
        #    and verify as the skeptic (pinned CA, no DB, no trust in us).
        fold_staging(self.conn, tenant_id=T1)
        checkpoint_card(self.conn, tenant_id=T1, card_id=card,
                        sign=local_tsa_signer(self.tsa_dir))
        export = export_card(self.conn, tenant_id=T1, card_id=card)
        d = tempfile.mkdtemp(prefix="libration-join-proof-")
        self.addCleanup(shutil.rmtree, d, True)
        path = os.path.join(d, "proof.json")
        write_export(path, export)
        loaded = read_export(path)
        verdict = verify_export(loaded, trusted_ca_pem=self.trusted_ca)
        self.assertTrue(
            verdict.ok,
            f"the walked card's own proof does not verify: "
            f"{verdict.failed_layer}/{verdict.detail}")
        # the proof's SHAPE, not just its validity (the 1c door's P3): the
        # export carries the journey's load-bearing moments — the human
        # approval and the work-order hop are IN the verified chain.
        literals = {(e["literal"], e["actor_type"]) for e in loaded["events"]}
        self.assertIn(("notice.approved", "human"), literals,
                      "the verified chain carries no human approval")
        self.assertTrue(any(lit.startswith("workorder.")
                            for lit, _ in literals),
                        "the verified chain carries no work-order hop")

        # …and the file cannot be quietly rewritten: one tampered byte of
        # a row_hash FAILS at chain (the witness's standing sabotage).
        with open(path) as f:
            obj = json.load(f)
        rh = obj["events"][0]["row_hash"]
        obj["events"][0]["row_hash"] = ("B" if rh[0] != "B" else "A") + rh[1:]
        with open(path, "w") as f:
            json.dump(obj, f)
        verdict = verify_export(read_export(path),
                                trusted_ca_pem=self.trusted_ca)
        self.assertEqual(
            verdict.failed_layer, "chain",
            "a tampered proof of the walked card was not caught "
            f"({verdict.failed_layer}/{verdict.detail})")


if __name__ == "__main__":
    unittest.main()
