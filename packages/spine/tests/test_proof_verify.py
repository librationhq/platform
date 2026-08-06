"""G-22 arc step 4 — THE STANDALONE VERIFIER, against a real export.

Builds an EXPORT from a real walk (chain → Merkle → RFC-3161 anchor) and
runs `proof/verify.py` over it with NO producer imports — the skeptic's
path. The export PASSES; then each layer is TAMPERED (a payload byte, a
row_hash, a checkpoint root, the token) and the verifier FAILS AT THE
RIGHT LAYER, naming which guarantee broke. A verifier that could not
catch a tamper is theatre; these four tampers are its proof.

**ISOLATED TENANT** + a LOCAL test-TSA CA (the fixture). **NOT DONE
HERE:** the on-disk export FORMAT (step 5) — here the export is a dict
the witness builds from the DB; step 5 seals it to a file a skeptic and
the PULSE demo consume. The production TSA is still a founder/config
choice (step 3).
"""
import copy
import base64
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
from packages.spine.store.anchor import checkpoint_card, local_tsa_signer  # noqa: E402
from packages.spine.proof.verify import verify_export  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

TENANT = "00000000-0000-4000-8000-0000000000c4"
RELEASE = "proof-verify-graph/v1"
NOW = datetime(2026, 8, 5, 4, 0, tzinfo=timezone.utc)
APPROVER = "dean-rivera"


def _generate_local_tsa(d):
    def run(*args):
        subprocess.run(["openssl", *args], check=True, capture_output=True,
                       cwd=d, timeout=30)
    run("req", "-x509", "-newkey", "rsa:2048", "-keyout", "ca.key",
        "-out", "ca.crt", "-days", "1", "-nodes", "-subj", "/CN=Verify TSA CA")
    run("req", "-newkey", "rsa:2048", "-keyout", "tsa.key",
        "-out", "tsa.csr", "-nodes", "-subj", "/CN=Verify TSA")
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


class ProofVerify(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s,'proof-verify','Proof Verify College',"
                "true) ON CONFLICT DO NOTHING", (TENANT,))
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (TENANT,))
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (G-22 step 4)',"
                "'2026-08-05','the proof-verify campus') ON CONFLICT DO NOTHING",
                (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (TENANT, RELEASE, cls.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"pv"}'))
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, epistemic_class, "
                "provenance) VALUES (%s,%s,%s,'space-pv-1','space','Verify "
                "Hall','asserted_fact','{\"source_document\":\"plan.pdf\"}')",
                (TENANT, RELEASE, cls.ontology))
        cls.tsa_dir = tempfile.mkdtemp(prefix="libration-verify-tsa-")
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
                    "mirrored_at) VALUES (%s,%s,'space-pv-1','residence',"
                    "%s,'sis.housing',%s,%s)",
                    (TENANT, f"pv-{card[:8]}-{i}", NOW - timedelta(days=30),
                     NOW - timedelta(hours=1), NOW))
        drafted = assess_and_draft(
            self.conn, tenant_id=TENANT, card_id=card,
            entities=["space-pv-1"], owner_ref="ops-lead", now=NOW)
        record_approval(self.conn, tenant_id=TENANT,
                        notice_id=drafted["notice_id"], approver_ref=APPROVER,
                        reason="the outage affects Verify Hall")
        return card

    def _build_export(self):
        card = self._walk()
        fold_staging(self.conn, tenant_id=TENANT)
        checkpoint_card(self.conn, tenant_id=TENANT, card_id=card,
                        sign=local_tsa_signer(self.tsa_dir))
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT event_id, tenant_id, seq, card_id, literal, "
                "actor_type, actor_ref, payload, canonical_bytes, prev_hash, "
                "row_hash FROM spine.events WHERE tenant_id = %s ORDER BY seq",
                (TENANT,))
            events = []
            for (eid, tid, seq, cid, lit, at, ar, payload, canon,
                 prev, rh) in cur.fetchall():
                events.append({
                    "event_id": str(eid), "tenant_id": str(tid), "seq": seq,
                    "card_id": str(cid) if cid is not None else None,
                    "literal": lit, "actor_type": at, "actor_ref": ar,
                    "payload": payload, "canonical_bytes": bytes(canon),
                    "prev_hash": bytes(prev) if prev is not None else None,
                    "row_hash": bytes(rh),
                })
            cur.execute("SELECT card_id, event_id, leaf_hash FROM "
                        "spine.card_merkle WHERE tenant_id = %s", (TENANT,))
            card_merkle = [{"card_id": str(c), "event_id": str(e),
                            "leaf_hash": bytes(le)} for c, e, le in cur.fetchall()]
            cur.execute("SELECT root_hash, tsa1_ref FROM spine.checkpoints "
                        "WHERE tenant_id = %s", (TENANT,))
            checkpoints = [{"root_hash": bytes(r), "tsa1_ref": t}
                           for r, t in cur.fetchall()]
        with open(os.path.join(self.tsa_dir, "ca.crt"), "rb") as f:
            ca_pem = f.read()
        return {"events": events, "card_merkle": card_merkle,
                "checkpoints": checkpoints, "ca_cert_pem": ca_pem}

    def test_a_real_export_VERIFIES_and_each_TAMPER_fails_at_its_layer(self):
        export = self._build_export()

        # the honest export verifies, every layer.
        r = verify_export(export)
        self.assertTrue(r.ok, f"a real export failed to verify: {r.detail}")

        # (a) CANONICAL — a changed payload no longer produces the stored
        # canonical bytes.
        e = copy.deepcopy(export)
        e["events"][0]["payload"] = {"tampered": "yes"}
        self.assertEqual(verify_export(e).failed_layer, "canonical",
                         "a tampered payload was not caught at canonical")

        # (b) CHAIN — a changed row_hash breaks sha256(prev‖canonical).
        e = copy.deepcopy(export)
        e["events"][-1]["row_hash"] = b"\x00" * 32
        self.assertEqual(verify_export(e).failed_layer, "chain",
                         "a tampered row_hash was not caught at chain")

        # (c) MERKLE — a changed checkpoint root matches no card's root.
        e = copy.deepcopy(export)
        e["checkpoints"][0]["root_hash"] = b"\x11" * 32
        self.assertEqual(verify_export(e).failed_layer, "merkle",
                         "a tampered checkpoint root was not caught at merkle")

        # (d) TIMESTAMP — a corrupted token no longer verifies.
        e = copy.deepcopy(export)
        tok = bytearray(base64.b64decode(e["checkpoints"][0]["tsa1_ref"]))
        tok[100] ^= 0xFF
        e["checkpoints"][0]["tsa1_ref"] = base64.b64encode(bytes(tok)).decode()
        self.assertEqual(verify_export(e).failed_layer, "timestamp",
                         "a corrupted RFC-3161 token was not caught at "
                         "timestamp")


if __name__ == "__main__":
    unittest.main()
