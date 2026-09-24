"""G-22 arc step 5 — the SEALED PROOF-REPORT EXPORT, round-tripped through a FILE.

The skeptic's real path: a card's sealed proof is written to a FILE, read
back, and verified with NO producer imports and a CALLER-PINNED CA. This
witness exports a real walk (chain -> Merkle -> RFC-3161 anchor) to a temp
FILE, reads it, and `verify_export` PASSES vs the pinned CA; then it TAMPERS
one byte IN THE FILE and the verifier FAILS at the right layer — the file
boundary neither corrupts an honest proof nor heals a tampered one. It also
proves `export_card` REFUSES to mint an export for an UNANCHORED card (no
checkpoint = nothing to prove — a skeptic is never handed a doomed proof).

**ISOLATED TENANT** + a LOCAL test-TSA the caller trusts OUT OF BAND. **NOT
DONE HERE (named, inherited from step 4):** the export carries the tenant's
FULL genesis-rooted chain (the verifier proves genesis-rooting) — proving one
card without leaking the whole chain needs a Merkle consistency proof that
does not exist yet.
"""
import hashlib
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

from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.store.anchor import (  # noqa: E402
    checkpoint_card, local_tsa_signer)
from packages.spine.proof.verify import verify_export  # noqa: E402
from packages.spine.proof.export import (  # noqa: E402
    export_card, write_export, read_export)
from packages.spine.tests import db_util  # noqa: E402

TENANT = "00000000-0000-4000-8000-0000000000c5"
RELEASE = "proof-export-graph/v1"
NOW = datetime(2026, 8, 5, 4, 0, tzinfo=timezone.utc)
APPROVER = "dean-rivera"
#: A checkpoint id that sorts before any `gen_random_uuid()` — so a CLUSTER
#: on the key moves the row carrying it AHEAD of one inserted before it.
SORTS_FIRST = "00000000-0000-4000-8000-000000000c51"


def _generate_local_tsa(d):
    def run(*args):
        subprocess.run(["openssl", *args], check=True, capture_output=True,
                       cwd=d, timeout=30)
    run("req", "-x509", "-newkey", "rsa:2048", "-keyout", "ca.key",
        "-out", "ca.crt", "-days", "1", "-nodes", "-subj", "/CN=Export TSA CA")
    run("req", "-newkey", "rsa:2048", "-keyout", "tsa.key",
        "-out", "tsa.csr", "-nodes", "-subj", "/CN=Export TSA")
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


class ProofExport(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s,'proof-export','Proof Export College',"
                "true) ON CONFLICT DO NOTHING", (TENANT,))
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (TENANT,))
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (G-22 step 5)',"
                "'2026-08-05','the proof-export campus') ON CONFLICT DO NOTHING",
                (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (TENANT, RELEASE, cls.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"pe"}'))
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, epistemic_class, "
                "provenance) VALUES (%s,%s,%s,'space-pe-1','space','Export "
                "Hall','asserted_fact','{\"source_document\":\"plan.pdf\"}')",
                (TENANT, RELEASE, cls.ontology))
        cls.tsa_dir = tempfile.mkdtemp(prefix="libration-export-tsa-")
        _generate_local_tsa(cls.tsa_dir)
        with open(os.path.join(cls.tsa_dir, "ca.crt"), "rb") as f:
            cls.trusted_ca = f.read()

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
                    "mirrored_at) VALUES (%s,%s,'space-pe-1','residence',"
                    "%s,'sis.housing',%s,%s)",
                    (TENANT, f"pe-{card[:8]}-{i}", NOW - timedelta(days=30),
                     NOW - timedelta(hours=1), NOW))
        drafted = assess_and_draft(
            self.conn, tenant_id=TENANT, card_id=card,
            entities=["space-pe-1"], owner_ref="ops-lead", now=NOW)
        record_approval(self.conn, tenant_id=TENANT,
                        notice_id=drafted["notice_id"], approver_ref=APPROVER,
                        reason="the outage affects Export Hall")
        return card

    def test_export_round_trips_through_a_FILE_and_a_tampered_FILE_fails(self):
        card = self._walk()
        fold_staging(self.conn, tenant_id=TENANT)

        # export_card REFUSES an unanchored card: no checkpoint, nothing to
        # prove — a skeptic must never be handed a proof that must fail.
        with self.assertRaises(ValueError):
            export_card(self.conn, tenant_id=TENANT, card_id=card)

        checkpoint_card(self.conn, tenant_id=TENANT, card_id=card,
                        sign=local_tsa_signer(self.tsa_dir))
        export = export_card(self.conn, tenant_id=TENANT, card_id=card)

        d = tempfile.mkdtemp(prefix="libration-export-")
        self.addCleanup(shutil.rmtree, d, True)
        path = os.path.join(d, "proof.json")

        # the FILE the skeptic reads verifies, against the PINNED CA.
        write_export(path, export)
        r = verify_export(read_export(path), trusted_ca_pem=self.trusted_ca)
        self.assertTrue(r.ok, f"a real export FILE failed to verify: {r.detail}")

        # tamper ONE base64 char of a row_hash IN THE FILE -> the chain breaks
        # (the file boundary does not heal a tamper).
        with open(path) as f:
            obj = json.load(f)
        rh = obj["events"][0]["row_hash"]
        obj["events"][0]["row_hash"] = ("B" if rh[0] != "B" else "A") + rh[1:]
        with open(path, "w") as f:
            json.dump(obj, f)
        r = verify_export(read_export(path), trusted_ca_pem=self.trusted_ca)
        self.assertEqual(
            r.failed_layer, "chain",
            f"a tampered export FILE was not caught ({r.failed_layer}/{r.detail})")

    def test_the_same_store_yields_the_same_BYTES_across_a_PHYSICAL_REORDER(
            self):
        """**P-1 (door 4470 §7): the export is ordered.** `export_sha256`
        (the hash of the bytes `write_export` writes, which the terminal
        organ seals into `card.proof_finalized`) must be a fact about the
        RECORD. Measured by the door before this: `card_merkle` and
        `checkpoints` were read with no ORDER BY, so the bytes were heap
        order, and a `CLUSTER` — no row changed — moved them.

        THE ISOLATION: a second checkpoint over the SAME root, inserted
        AFTER the first under an id that sorts FIRST, so `CLUSTER … USING
        checkpoints_pkey` provably inverts the two in the heap (asserted
        from `ctid`, or this would measure nothing). Two consecutive exports
        are byte-identical; after the reorder the sha256 is unchanged.
        RED-first: with `ORDER BY issued_at, checkpoint_id` dropped the
        post-CLUSTER sha256 differs. (`card_merkle` is clustered too, but
        its ids are random, so its move is not asserted.)"""
        card = self._walk()
        fold_staging(self.conn, tenant_id=TENANT)
        first = checkpoint_card(self.conn, tenant_id=TENANT, card_id=card,
                                sign=local_tsa_signer(self.tsa_dir))
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.checkpoints (checkpoint_id, tenant_id, "
                "seq_from, seq_to, root_hash, tsa1_ref) SELECT %s, tenant_id, "
                "seq_from, seq_to, root_hash, tsa1_ref FROM spine.checkpoints "
                "WHERE tenant_id = %s AND checkpoint_id = %s",
                (SORTS_FIRST, TENANT, first))
        d = tempfile.mkdtemp(prefix="libration-export-order-")
        self.addCleanup(shutil.rmtree, d, True)
        path = os.path.join(d, "proof.json")

        def exported():
            write_export(path, export_card(self.conn, tenant_id=TENANT,
                                           card_id=card))
            with open(path, "rb") as f:
                return f.read()

        def heap():
            with self.conn.cursor() as cur:
                cur.execute("SELECT checkpoint_id FROM spine.checkpoints "
                            "WHERE tenant_id = %s ORDER BY ctid", (TENANT,))
                return [str(k) for (k,) in cur.fetchall()]

        once, twice = exported(), exported()
        self.assertEqual(once, twice, "two consecutive exports of one store "
                         "are not the same bytes")
        sha = hashlib.sha256(once).hexdigest()
        self.assertEqual(hashlib.sha256(twice).hexdigest(), sha)

        before = heap()
        with self.conn.cursor() as cur:
            cur.execute("CLUSTER spine.checkpoints USING checkpoints_pkey")
            cur.execute("CLUSTER spine.card_merkle USING card_merkle_pkey")
        self.assertNotEqual(heap(), before, "the CLUSTER moved no checkpoint "
                            "in the heap — this witness would measure nothing")
        self.assertEqual(
            hashlib.sha256(exported()).hexdigest(), sha,
            "a physical reorder with no row changed moved the export's bytes "
            "— export_sha256 is a fact about the heap, not the record")


if __name__ == "__main__":
    unittest.main()
