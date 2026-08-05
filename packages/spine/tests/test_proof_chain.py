"""G-22 arc step 2 — THE PROOF CHAIN over the walk's sealed events.

The provable walking skeleton's first REAL proof: the events the 1a walk
seals — `impact.assessed`, `notice.drafted`, `notice.approved` — fold
into `spine.events` as a per-tenant hash chain, and the chain VERIFIES by
the same recomputation a standalone verifier will make:
`row_hash = sha256(prev_hash ‖ canonical_bytes)`, each row's `prev_hash`
the prior row's `row_hash`. This is the differentiator (D-014): proof
that earns trust — recomputed, not asserted.

**ISOLATED TENANT.** `fold_staging` is per-tenant and folds ALL of a
tenant's staged rows; on the shared campus tenant the chain would
interleave every other test's events and folding would mutate state they
depend on. So this seeds its OWN tenant — the chain is exactly this
walk's three events, seq 1·2·3, and nothing else is touched.

**THE HUMAN IS IN THE CHAIN.** `notice.approved` folds with
`actor_type='human'` and the approver's ref — the covenant made
provable: a verifier sees a NAMED PERSON, not the machine, authorized
the reach.

**NOT DONE HERE (step 4's verifier):** re-deriving `canonical_bytes`
from each event's own columns (proving the bytes reflect the event, not
just that the hashes chain). This step proves the hash LINKAGE over the
stored canonical — the chain itself; the standalone verifier adds the
canonicalization check and runs with no access to our systems.
"""
import hashlib
import json
import sys
import pathlib
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

#: A fresh tenant of this run's own — never the shared campus, so the
#: chain is exactly this walk and folding touches nobody else.
TENANT = "00000000-0000-4000-8000-0000000000c2"
RELEASE = "proof-chain-graph/v1"
NOW = datetime(2026, 8, 5, 4, 0, tzinfo=timezone.utc)
APPROVER = "dean-rivera"


class ProofChain(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s,'proof-chain','Proof Chain College',"
                "true) ON CONFLICT DO NOTHING", (TENANT,))
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (TENANT,))
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (G-22 step 2)',"
                "'2026-08-05','the proof-chain campus') ON CONFLICT DO NOTHING",
                (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (TENANT, RELEASE, cls.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"pc"}'))
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, epistemic_class, "
                "provenance) VALUES (%s,%s,%s,'space-pc-1','space','Proof Hall',"
                "'asserted_fact','{\"source_document\":\"plan.pdf\"}')",
                (TENANT, RELEASE, cls.ontology))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def _walk(self):
        """A real card through the 1a back seam: assess+draft (machine) →
        approve (a named human). Real producers, so the events are the
        ones production seals, not a fixture of them."""
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (TENANT,))
            card = str(cur.fetchone()[0])
            for i in range(3):
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,'space-pc-1','residence',"
                    "%s,'sis.housing',%s,%s)",
                    (TENANT, f"pc-{i:02d}", NOW - timedelta(days=30),
                     NOW - timedelta(hours=1), NOW))
        drafted = assess_and_draft(
            self.conn, tenant_id=TENANT, card_id=card,
            entities=["space-pc-1"], owner_ref="ops-lead", now=NOW)
        record_approval(self.conn, tenant_id=TENANT,
                        notice_id=drafted["notice_id"], approver_ref=APPROVER,
                        reason="the outage affects Proof Hall")
        return card

    def test_THE_WALK_FOLDS_INTO_A_CHAIN_THAT_RECOMPUTES(self):
        self._walk()
        result = fold_staging(self.conn, tenant_id=TENANT)
        self.assertEqual(result["quarantined"], 0,
                         "a walk event was unfoldable (poison)")
        self.assertEqual(
            result["sealed"], 3,
            "the walk did not seal exactly its three events "
            "(impact.assessed, notice.drafted, notice.approved)")

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT seq, literal, actor_type, actor_ref, prev_hash, "
                "row_hash, canonical_bytes FROM spine.events "
                "WHERE tenant_id = %s ORDER BY seq", (TENANT,))
            rows = cur.fetchall()

        self.assertEqual(
            [r[1] for r in rows],
            ["impact.assessed", "notice.drafted", "notice.approved"],
            "the walk's three events did not chain in walk order")
        self.assertEqual([r[0] for r in rows], [1, 2, 3],
                         "the chain seq is not dense from 1")

        # **THE COVENANT IS IN THE SEALED BYTES, not only a column.** The
        # column is what a UI reads; the CHAIN hashes `canonical_bytes`, so
        # the named human must be THERE, or a tamperer could show one
        # approver and seal another and the recompute would stay green. A
        # door proved exactly that gap — so bind BOTH: the column (what the
        # console shows) and the sealed canonical (what the chain proves).
        # Re-deriving the canonical FROM the columns for an ARBITRARY event
        # — catching a column-vs-canonical disagreement in ANY row — is the
        # standalone verifier's job at step 4; here we prove this walk's
        # human is in the bytes the chain seals.
        at, ar = rows[2][2], rows[2][3]
        self.assertEqual((at, ar), ("human", APPROVER),
                         "notice.approved's actor columns do not record the "
                         "named human")
        sealed_actor = json.loads(bytes(rows[2][6]))["actor"]
        self.assertEqual(sealed_actor, {"type": "human", "ref": APPROVER},
                         "the SEALED canonical bytes do not bind the named "
                         "human — the chain would hash a reach nobody owns")

        # **THE PROOF — recompute the chain exactly as a standalone verifier
        # will (D-014):** row_hash = sha256(prev_hash ‖ canonical_bytes),
        # and each prev_hash is the prior row's row_hash. Tamper any event
        # and every hash after it breaks.
        prev = b""
        for seq, _lit, _at, _ar, prev_hash, row_hash, canonical in rows:
            got_prev = bytes(prev_hash) if prev_hash is not None else b""
            self.assertEqual(got_prev, prev,
                             f"seq {seq}: prev_hash is not the prior row's "
                             "row_hash — the chain does not link")
            recomputed = hashlib.sha256(prev + bytes(canonical)).digest()
            self.assertEqual(recomputed, bytes(row_hash),
                             f"seq {seq}: sha256(prev‖canonical) does not "
                             "reproduce row_hash — the seal is unverifiable")
            prev = bytes(row_hash)


if __name__ == "__main__":
    unittest.main()
