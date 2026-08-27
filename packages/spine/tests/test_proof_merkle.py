"""G-22 arc step 3 — the per-card MERKLE, anchored by a REAL RFC-3161
timestamp.

A card's chained events fold to a Merkle root (RFC 6962: leaf =
`H(0x00 ‖ row_hash)`, node = `H(0x01 ‖ L ‖ R)`), and that root is
timestamped by a genuine RFC-3161 token — written WITH the checkpoint in
one immutable record, because `spine.checkpoints` / `spine.card_merkle`
are INSERT-only (born anchored, no "anchor it later"). This witness
proves it end to end: the root recomputes from the events alone against
HAND-COMPUTED RFC 6962 known-answers, and the stored token is a real
RFC-3161 token that `openssl ts -verify` ACCEPTS over the root and
REJECTS over any other — a skeptic's check, no access to our systems.

**ISOLATED TENANT** (as step 2's witness needs). **NOT DONE HERE:** the
token is signed by a LOCAL test-TSA CA (the fixture); a PRODUCTION
deployment points at a trusted third-party / institutional TSA — a
founder/config choice, not a code change. Step 4 (the standalone
verifier over an export) and 5 (the export) remain.
"""
import base64
import hashlib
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

from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.store.merkle import leaf_hash, merkle_root  # noqa: E402
from packages.spine.store.anchor import (  # noqa: E402
    checkpoint_card, checkpoint_digest, local_tsa_signer, verify_token)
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


def _generate_local_tsa(d):
    """Stand up a LOCAL test-TSA in `d` — a CA, a timeStamping cert, and
    the `openssl ts` config — the infrastructure a real TSA provides. Not
    a mock: `openssl ts -reply` signs genuine RFC-3161 tokens with this
    key, and `openssl ts -verify` accepts them against this CA."""
    def run(*args):
        subprocess.run(["openssl", *args], check=True, capture_output=True,
                       cwd=d, timeout=30)
    run("req", "-x509", "-newkey", "rsa:2048", "-keyout", "ca.key",
        "-out", "ca.crt", "-days", "1", "-nodes",
        "-subj", "/CN=Libration Test TSA CA")
    run("req", "-newkey", "rsa:2048", "-keyout", "tsa.key",
        "-out", "tsa.csr", "-nodes", "-subj", "/CN=Libration Test TSA")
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
        cls.tsa_dir = tempfile.mkdtemp(prefix="libration-test-tsa-")
        _generate_local_tsa(cls.tsa_dir)

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        shutil.rmtree(cls.tsa_dir, ignore_errors=True)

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
                    (TENANT, f"pm-{card[:8]}-{i}", NOW - timedelta(days=30),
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
        self.assertEqual(merkle_root([a, b, c]),
                         _sha(b"\x01", _sha(b"\x01", a, b), c),
                         "MTH of three leaves is not RFC 6962's split")
        # n≥4 by hand too — a card can carry more than three events, and a
        # door noted the witness must not stop where this card happens to.
        d, e = b"d" * 32, b"e" * 32
        n4 = _sha(b"\x01", _sha(b"\x01", a, b), _sha(b"\x01", c, d))
        self.assertEqual(merkle_root([a, b, c, d]), n4,
                         "MTH of four leaves is not node(node(a,b),node(c,d))")
        # n=5 splits at k=4: node(MTH[a..d], e)
        self.assertEqual(merkle_root([a, b, c, d, e]), _sha(b"\x01", n4, e),
                         "MTH of five leaves is not RFC 6962's k=4 split")

    # ── the producer: events → root → a REAL RFC-3161 anchor ──
    def test_A_CARD_CHECKPOINTS_TO_A_ROOT_ANCHORED_BY_A_REAL_RFC3161_TOKEN(self):
        card = self._walk()
        fold_staging(self.conn, tenant_id=TENANT)
        checkpoint_id = checkpoint_card(
            self.conn, tenant_id=TENANT, card_id=card,
            sign=local_tsa_signer(self.tsa_dir))

        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.card_merkle WHERE "
                        "card_id = %s", (card,))
            self.assertEqual(cur.fetchone()[0], 3, "not a leaf per event")
            cur.execute("SELECT root_hash, seq_from, seq_to, tsa1_ref FROM "
                        "spine.checkpoints WHERE checkpoint_id = %s",
                        (checkpoint_id,))
            root_hash, seq_from, seq_to, tsa1 = cur.fetchone()
            self.assertEqual((seq_from, seq_to), (1, 3),
                             "the checkpoint's seq span is not the card's "
                             "three events")
            self.assertIsNotNone(
                tsa1, "the checkpoint is not anchored — tsa1_ref is NULL")
            cur.execute("SELECT row_hash FROM spine.events WHERE card_id = %s "
                        "ORDER BY seq", (card,))
            row_hashes = [bytes(r[0]) for r in cur.fetchall()]

        # RECOMPUTE the root from the events alone (a verifier's path).
        leaves = [_sha(b"\x00", rh) for rh in row_hashes]
        self.assertEqual(bytes(root_hash), merkle_root(leaves),
                         "the sealed root is not the Merkle root of the "
                         "card's events")
        self.assertEqual(leaves, [leaf_hash(rh) for rh in row_hashes],
                         "the producer's leaf_hash disagrees with 0x00‖h")
        tampered = list(leaves)
        tampered[0] = _sha(b"\x00", row_hashes[0] + b"!")
        self.assertNotEqual(merkle_root(tampered), bytes(root_hash),
                            "a changed event left the root unchanged")

        # the stored value is a REAL RFC-3161 token a skeptic verifies OVER
        # THE CHECKPOINT DIGEST (root bound to its seq range, D-141) against
        # the CA alone — no access to our systems.
        token = base64.b64decode(tsa1)
        ca = os.path.join(self.tsa_dir, "ca.crt")
        digest = checkpoint_digest(bytes(root_hash), seq_from, seq_to)
        self.assertTrue(verify_token(token, digest, ca),
                        "the RFC-3161 token does not verify over the "
                        "checkpoint digest (root + seq range)")
        # SABOTAGE (D-141): it must NOT verify over the BARE ROOT — the head
        # commitment binds the seq range INTO what the TSA signed, so a bare
        # root is no longer the message.
        self.assertFalse(verify_token(token, bytes(root_hash), ca),
                         "the token verified over the bare root — the seq "
                         "range is not bound into the signed digest")
        # nor over a DIFFERENT root — the token binds exactly this digest.
        other = hashlib.sha256(b"not the real root").digest()
        self.assertFalse(verify_token(token, other, ca),
                         "the token verified over a digest it never signed — "
                         "the anchor does not bind this checkpoint")


if __name__ == "__main__":
    unittest.main()
