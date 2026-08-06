"""G-22 arc step 4 — THE STANDALONE VERIFIER, against a real export.

Builds an EXPORT from a real walk (chain → Merkle → RFC-3161 anchor) and
runs `proof/verify.py` over it with NO producer imports — the skeptic's
path. The CA is PINNED by the caller (never read from the export). The
honest export PASSES; then each layer is TAMPERED and the verifier FAILS
AT THE RIGHT LAYER — including a door's forgeries: a token that does not
chain to the pinned CA (TIMESTAMP), and a fabricated UNANCHORED event
riding along (COVERAGE). A verifier that could be satisfied by a
self-authored bundle, or that blesses an unanchored event, is worse than
none — these tampers are its proof.

**ISOLATED TENANT** + a LOCAL test-TSA CA (the fixture) the caller trusts
out of band, and a SECOND, untrusted CA (the forger's). **NOT DONE HERE:**
the on-disk export FORMAT (step 5). The production TSA + which CA a skeptic
pins are founder/config choices (step 3).
"""
import base64
import copy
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
        with open(os.path.join(cls.tsa_dir, "ca.crt"), "rb") as f:
            cls.trusted_ca = f.read()
        # A SECOND, UNTRUSTED CA — the forger's. A token chaining only to
        # this must be rejected when the caller pins the real CA.
        cls.other_dir = tempfile.mkdtemp(prefix="libration-other-ca-")
        subprocess.run(
            ["openssl", "req", "-x509", "-newkey", "rsa:2048", "-keyout",
             "o.key", "-out", "o.crt", "-days", "1", "-nodes", "-subj",
             "/CN=Some Other CA"],
            check=True, capture_output=True, cwd=cls.other_dir, timeout=30)
        with open(os.path.join(cls.other_dir, "o.crt"), "rb") as f:
            cls.other_ca = f.read()

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        shutil.rmtree(cls.tsa_dir, ignore_errors=True)
        shutil.rmtree(cls.other_dir, ignore_errors=True)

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
        return {"events": events, "card_merkle": card_merkle,
                "checkpoints": checkpoints}

    def test_a_real_export_VERIFIES_and_every_forgery_FAILS(self):
        export = self._build_export()
        ca = self.trusted_ca

        # the honest export verifies, against the PINNED CA, every layer.
        r = verify_export(export, trusted_ca_pem=ca)
        self.assertTrue(r.ok, f"a real export failed to verify: {r.detail}")

        # (a) CANONICAL — a changed payload no longer produces the bytes.
        e = copy.deepcopy(export)
        e["events"][0]["payload"] = {"tampered": "yes"}
        self.assertEqual(verify_export(e, trusted_ca_pem=ca).failed_layer,
                         "canonical", "tampered payload not caught")

        # (b) CHAIN — a changed row_hash breaks sha256(prev‖canonical).
        e = copy.deepcopy(export)
        e["events"][-1]["row_hash"] = b"\x00" * 32
        self.assertEqual(verify_export(e, trusted_ca_pem=ca).failed_layer,
                         "chain", "tampered row_hash not caught")

        # (c) MERKLE — a changed checkpoint root matches no card's root.
        e = copy.deepcopy(export)
        e["checkpoints"][0]["root_hash"] = b"\x11" * 32
        self.assertEqual(verify_export(e, trusted_ca_pem=ca).failed_layer,
                         "merkle", "tampered checkpoint root not caught")

        # (d) TIMESTAMP — a corrupted token no longer verifies.
        e = copy.deepcopy(export)
        tok = bytearray(base64.b64decode(e["checkpoints"][0]["tsa1_ref"]))
        tok[100] ^= 0xFF
        e["checkpoints"][0]["tsa1_ref"] = base64.b64encode(bytes(tok)).decode()
        self.assertEqual(verify_export(e, trusted_ca_pem=ca).failed_layer,
                         "timestamp", "corrupted token not caught")

        # (P0) FORGERY — the trust anchor is PINNED by the caller, NOT the
        # export. A token that chains only to some OTHER CA (a forger's own)
        # must be rejected when the skeptic pins the real CA. This is the
        # whole point: a self-authored bundle cannot verify.
        self.assertEqual(
            verify_export(export, trusted_ca_pem=self.other_ca).failed_layer,
            "timestamp",
            "a token not chaining to the PINNED CA was accepted — the "
            "verifier trusted the wrong anchor")

        # (e) COVERAGE — a fabricated UNANCHORED event (a valid canonical +
        # chain, card_id NULL, covered by no checkpoint) must NOT ride
        # inside a green proof.
        e = copy.deepcopy(export)
        last = e["events"][-1]
        envelope = {"tenant_id": last["tenant_id"], "seq": last["seq"] + 1,
                    "card_id": None, "literal": "access.export_generated",
                    "actor": {"type": "system_job", "ref": "forger"},
                    "payload": {"forged": True}}
        canon = json.dumps(envelope, sort_keys=True, separators=(",", ":"),
                           ensure_ascii=True).encode()
        rh = hashlib.sha256(last["row_hash"] + canon).digest()
        e["events"].append({
            "event_id": "ffffffff-ffff-4fff-8fff-ffffffffffff",
            "tenant_id": last["tenant_id"], "seq": last["seq"] + 1,
            "card_id": None, "literal": "access.export_generated",
            "actor_type": "system_job", "actor_ref": "forger",
            "payload": {"forged": True}, "canonical_bytes": canon,
            "prev_hash": last["row_hash"], "row_hash": rh})
        r = verify_export(e, trusted_ca_pem=ca)
        self.assertEqual(r.failed_layer, "coverage",
                         "a fabricated unanchored event rode inside a green "
                         f"proof (result: {r.failed_layer}/{r.detail})")

        # (P1-1) NO ANCHOR — an export with no checkpoint proves nothing.
        e = copy.deepcopy(export)
        e["checkpoints"] = []
        self.assertFalse(verify_export(e, trusted_ca_pem=ca).ok,
                         "an export anchoring nothing verified green")


if __name__ == "__main__":
    unittest.main()
