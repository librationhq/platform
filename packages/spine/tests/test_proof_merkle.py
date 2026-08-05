"""G-22 arc step 3a — the per-card MERKLE over the chain's events.

A compact root over a card's chained events (RFC 6962 domain separation:
leaf = `H(0x00 ‖ row_hash)`, node = `H(0x01 ‖ L ‖ R)`) — the thing the
RFC-3161 TSA will anchor (3b). A standalone verifier recomputes the SAME
root from the events alone, so this witness proves it two ways: against
HAND-COMPUTED RFC 6962 known-answers (catching an algorithm bug the
producer and a mirror recompute would share), and by rebuilding a real
card's root from its events. A flipped leaf changes the root.

**ISOLATED TENANT** (as step 2's witness needs): `fold_staging` is
tenant-wide and `test_proof_chain` asserts its whole tenant chain, so
this seeds its own tenant — the checkpoint is exactly this card's events.

**NOT DONE HERE:** the TSA anchor (`tsa1_ref`) — that is 3b (a real
RFC-3161 token over this root). This step proves the Merkle STRUCTURE the
anchor will stamp.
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
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.store.merkle import (  # noqa: E402
    checkpoint_card, leaf_hash, merkle_root)
from packages.spine.tests import db_util  # noqa: E402

TENANT = "00000000-0000-4000-8000-0000000000c3"
RELEASE = "proof-merkle-graph/v1"
NOW = datetime(2026, 8, 5, 4, 0, tzinfo=timezone.utc)
APPROVER = "dean-rivera"


def _sha(*parts):
    """The witness's OWN sha256 — never the producer's — so the checks
    below are an independent second implementation, not a mirror."""
    h = hashlib.sha256()
    for p in parts:
        h.update(p)
    return h.digest()


class ProofMerkle(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s,'proof-merkle','Proof Merkle College',"
                "true) ON CONFLICT DO NOTHING", (TENANT,))
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (TENANT,))
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (G-22 step 3)',"
                "'2026-08-05','the proof-merkle campus') ON CONFLICT DO NOTHING",
                (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (TENANT, RELEASE, cls.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"pm"}'))
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, epistemic_class, "
                "provenance) VALUES (%s,%s,%s,'space-pm-1','space','Merkle "
                "Hall','asserted_fact','{\"source_document\":\"plan.pdf\"}')",
                (TENANT, RELEASE, cls.ontology))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def _walk(self):
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (TENANT,))
            card = str(cur.fetchone()[0])
            for i in range(3):
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,'space-pm-1','residence',"
                    "%s,'sis.housing',%s,%s)",
                    (TENANT, f"pm-{i:02d}", NOW - timedelta(days=30),
                     NOW - timedelta(hours=1), NOW))
        drafted = assess_and_draft(
            self.conn, tenant_id=TENANT, card_id=card,
            entities=["space-pm-1"], owner_ref="ops-lead", now=NOW)
        record_approval(self.conn, tenant_id=TENANT,
                        notice_id=drafted["notice_id"], approver_ref=APPROVER,
                        reason="the outage affects Merkle Hall")
        return card

    # ── the algorithm vs the SPEC (hand-computed, NOT via the producer) ──
    def test_merkle_root_matches_RFC6962_known_answers(self):
        a, b, c = b"a" * 32, b"b" * 32, b"c" * 32
        self.assertEqual(merkle_root([a]), a, "MTH of one leaf is the leaf")
        self.assertEqual(merkle_root([a, b]), _sha(b"\x01", a, b),
                         "MTH of two leaves is not node(a,b)")
        # three leaves: RFC 6962 splits at k=2 → node(node(a,b), c)
        self.assertEqual(merkle_root([a, b, c]),
                         _sha(b"\x01", _sha(b"\x01", a, b), c),
                         "MTH of three leaves is not RFC 6962's split")

    # ── the producer: a card's events → leaves + a verifiable root ──
    def test_A_CARD_MERKLES_TO_A_ROOT_A_VERIFIER_RECOMPUTES(self):
        card = self._walk()
        fold_staging(self.conn, tenant_id=TENANT)
        checkpoint_id = checkpoint_card(self.conn, tenant_id=TENANT,
                                        card_id=card)
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.card_merkle WHERE "
                        "card_id = %s", (card,))
            self.assertEqual(cur.fetchone()[0], 3, "not a leaf per event")
            cur.execute("SELECT root_hash, seq_from, seq_to, tsa1_ref FROM "
                        "spine.checkpoints WHERE checkpoint_id = %s",
                        (checkpoint_id,))
            root_hash, seq_from, seq_to, tsa1 = cur.fetchone()
            self.assertIsNone(tsa1, "3a must leave the TSA anchor (3b) NULL")
            self.assertEqual((seq_from, seq_to), (1, 3),
                             "the checkpoint's seq span is not the card's "
                             "three events")
            cur.execute("SELECT row_hash FROM spine.events WHERE card_id = %s "
                        "ORDER BY seq", (card,))
            row_hashes = [bytes(r[0]) for r in cur.fetchall()]

        # RECOMPUTE the root from the events alone, the leaf rule inline
        # (leaf = sha256(0x00 ‖ row_hash)) — a verifier's independent path.
        leaves = [_sha(b"\x00", rh) for rh in row_hashes]
        self.assertEqual(bytes(root_hash), merkle_root(leaves),
                         "the sealed root is not the Merkle root of the "
                         "card's events")
        # the producer's own leaf rule agrees with that inline one
        self.assertEqual(leaves, [leaf_hash(rh) for rh in row_hashes],
                         "the producer's leaf_hash disagrees with 0x00‖h")
        # SABOTAGE: one flipped leaf must change the root (binding, not a
        # constant).
        tampered = list(leaves)
        tampered[0] = _sha(b"\x00", row_hashes[0] + b"!")
        self.assertNotEqual(merkle_root(tampered), bytes(root_hash),
                            "a changed event left the root unchanged — the "
                            "Merkle does not bind the events")


if __name__ == "__main__":
    unittest.main()
