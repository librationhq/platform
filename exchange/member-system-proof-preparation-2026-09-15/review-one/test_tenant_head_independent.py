"""Independent contract tests, prepared without executing a subject or service.

Root's finite harness must configure the exact verifier callable, absolute
OpenSSL executable, and existing owned scratch directory, then load this module
with unittest. Importing this file starts nothing. No producer or DB helper is
imported; all proof columns, trees, and signed digests are independently built.
"""
from __future__ import annotations

import base64
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from uuid import UUID


FORMAT = "libration-proof-with-tenant-head-v1"
TENANT = "11111111-1111-4111-8111-111111111111"
OTHER_TENANT = "22222222-2222-4222-8222-222222222222"
CARD_A = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa"
CARD_B = "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb"
_CONFIG = None


def configure(*, verify_export, openssl_path, scratch_root):
    """Supply reviewed dependencies explicitly; never discover environment."""
    global _CONFIG
    executable, scratch = Path(openssl_path), Path(scratch_root)
    if not callable(verify_export) or not executable.is_absolute():
        raise ValueError("An exact callable and absolute OpenSSL path are required")
    if not scratch.is_absolute() or not scratch.is_dir():
        raise ValueError("The reviewed harness must create an owned scratch directory")
    _CONFIG = verify_export, executable, scratch


def envelope_bytes(event):
    return json.dumps({
        "tenant_id": event["tenant_id"], "seq": event["seq"],
        "card_id": event["card_id"], "literal": event["literal"],
        "actor": {"type": event["actor_type"], "ref": event["actor_ref"]},
        "payload": event["payload"],
    }, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()


def chain(cards, *, seqs=None, tenants=None):
    """Fictional columns; intentionally permits malformed seq/tenant cases."""
    seqs = list(range(1, len(cards) + 1)) if seqs is None else seqs
    tenants = [TENANT] * len(cards) if tenants is None else tenants
    events, previous = [], b""
    for ordinal, (card, seq, tenant) in enumerate(zip(cards, seqs, tenants), 1):
        event = {
            "event_id": str(UUID(int=ordinal)), "tenant_id": tenant,
            "seq": seq, "card_id": card, "literal": "fictional.review.event",
            "actor_type": "system_job", "actor_ref": "fictional-review-worker",
            "payload": {"fictional": True, "ordinal": ordinal},
            "prev_hash": previous or None,
        }
        event["canonical_bytes"] = envelope_bytes(event)
        event["row_hash"] = hashlib.sha256(previous + event["canonical_bytes"]).digest()
        previous = event["row_hash"]
        events.append(event)
    return events


def tree(leaves):
    if len(leaves) == 1:
        return leaves[0]
    split = 1 << ((len(leaves) - 1).bit_length() - 1)
    return hashlib.sha256(b"\x01" + tree(leaves[:split]) + tree(leaves[split:])).digest()


def tenant_digest(tenant, seq, head):
    return hashlib.sha256(b"libration:tenant-chain-head:v1\0" + UUID(tenant).bytes
                          + seq.to_bytes(8, "big") + head).digest()


class LocalTSA:
    """Fictional local CA/TSA; bounded argument-list OpenSSL only."""
    def __init__(self, directory, executable):
        self.directory, self.executable = Path(directory), executable
        self.directory.mkdir()
        self.tokens = {}
        self.ca_config = self.directory / "ca.cnf"
        self.ca_config.write_text("""[req]
prompt = no
distinguished_name = dn
x509_extensions = ca_extensions
[dn]
CN = Fictional Independent Review CA
[ca_extensions]
basicConstraints = critical,CA:TRUE
keyUsage = critical,keyCertSign,cRLSign
subjectKeyIdentifier = hash
""")
        (self.directory / "tsa.ext").write_text("""basicConstraints = critical,CA:FALSE
keyUsage = critical,digitalSignature
extendedKeyUsage = critical,timeStamping
subjectKeyIdentifier = hash
authorityKeyIdentifier = keyid,issuer
""")
        self.run("req", "-x509", "-newkey", "rsa:2048", "-nodes", "-sha256",
                 "-days", "2", "-keyout", "ca.key", "-out", "ca.crt",
                 "-config", str(self.ca_config))
        self.run("req", "-new", "-newkey", "rsa:2048", "-nodes", "-sha256",
                 "-keyout", "tsa.key", "-out", "tsa.csr", "-subj",
                 "/CN=Fictional Independent Review TSA", "-config", str(self.ca_config))
        self.run("x509", "-req", "-in", "tsa.csr", "-CA", "ca.crt", "-CAkey",
                 "ca.key", "-set_serial", "2", "-days", "2", "-sha256",
                 "-extfile", "tsa.ext", "-out", "tsa.crt")
        (self.directory / "serial").write_text("01\n")
        (self.directory / "tsa.cnf").write_text("""[tsa]
serial = serial
crypto_device = builtin
signer_cert = tsa.crt
certs = ca.crt
signer_key = tsa.key
signer_digest = sha256
default_policy = 1.2.3.4.1
other_policies = 1.2.3.4.5
digests = sha256
accuracy = secs:1
clock_precision_digits = 0
ordering = yes
tsa_name = yes
ess_cert_id_chain = yes
ess_cert_id_alg = sha256
""")
        self.ca_pem = (self.directory / "ca.crt").read_bytes()

    def run(self, *arguments):
        return subprocess.run([str(self.executable), *arguments], cwd=self.directory,
                              env={"PATH": str(self.executable.parent), "LANG": "C",
                                   "OPENSSL_CONF": str(self.ca_config)},
                              check=True, capture_output=True, timeout=15)

    def token(self, digest):
        if digest not in self.tokens:
            number = len(self.tokens)
            query, reply = f"query-{number}.tsq", f"reply-{number}.tsr"
            self.run("ts", "-query", "-digest", digest.hex(), "-sha256", "-cert",
                     "-config", "tsa.cnf", "-out", query)
            self.run("ts", "-reply", "-config", "tsa.cnf", "-section", "tsa",
                     "-queryfile", query, "-out", reply)
            self.tokens[digest] = base64.b64encode((self.directory / reply).read_bytes()).decode("ascii")
        return self.tokens[digest]


def card_bundle(events, signer):
    bundle = {"events": deepcopy(events), "card_merkle": [], "checkpoints": []}
    cards = {}
    for event in events:
        if event["card_id"] is not None:
            cards.setdefault(event["card_id"], []).append(event)
    for card, rows in cards.items():
        leaves = [hashlib.sha256(b"\0" + row["row_hash"]).digest() for row in rows]
        bundle["card_merkle"].extend({"card_id": card, "event_id": row["event_id"],
                                       "leaf_hash": leaf} for row, leaf in zip(rows, leaves))
        root, start, end = tree(leaves), rows[0]["seq"], rows[-1]["seq"]
        signed = hashlib.sha256(root + start.to_bytes(8, "big") + end.to_bytes(8, "big")).digest()
        bundle["checkpoints"].append({"root_hash": root, "seq_from": start,
                                       "seq_to": end, "tsa1_ref": signer.token(signed)})
    return bundle


def add_tenant_head(bundle, signer, *, checkpoint_tenant=TENANT):
    head = bundle["events"][-1]
    bundle["format"] = FORMAT
    bundle["tenant_checkpoints"] = [{
        "version": 1, "tenant_id": checkpoint_tenant, "head_seq": head["seq"],
        "head_hash": head["row_hash"],
        "tsa1_ref": signer.token(tenant_digest(checkpoint_tenant, head["seq"], head["row_hash"])),
    }]
    return bundle


class TenantHeadContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if _CONFIG is None:
            raise RuntimeError("Use the separately reviewed finite harness to configure this suite")
        verifier, executable, scratch = _CONFIG
        cls.verifier = staticmethod(verifier)
        cls.temporary = tempfile.TemporaryDirectory(prefix="independent-proof-", dir=scratch)
        cls.addClassCleanup(cls.temporary.cleanup)
        directory = Path(cls.temporary.name)
        cls.trusted, cls.foreign = LocalTSA(directory / "trusted", executable), LocalTSA(directory / "foreign", executable)
        cls.legacy = card_bundle(chain([CARD_A, CARD_A, CARD_B]), cls.trusted)
        cls.system = add_tenant_head(card_bundle(chain([None, None, None]), cls.trusted), cls.trusted)
        cls.mixed = add_tenant_head(card_bundle(chain([CARD_A, None, CARD_A, CARD_B, None]), cls.trusted), cls.trusted)

    def verify(self, bundle, *, trusted=None, expected_head=None):
        return self.verifier(deepcopy(bundle), trusted_ca_pem=self.trusted.ca_pem if trusted is None else trusted,
                             expected_head=expected_head)

    def rejected(self, bundle, **kwargs):
        # Malformed new-format data is a negative verdict, not an uncontrolled
        # parser exception; an exception therefore fails this interface test.
        result = self.verify(bundle, **kwargs)
        self.assertFalse(result.ok, result.detail)
        self.assertIsNotNone(result.failed_layer)
        return result

    def test_legacy_card_only_remains_valid_with_unpinned_warning(self):
        result = self.verify(self.legacy)
        self.assertTrue(result.ok, result.detail)
        self.assertIn("HEAD NOT PINNED", result.detail)

    def test_system_only_new_format_is_covered(self):
        result = self.verify(self.system)
        self.assertTrue(result.ok, result.detail)
        self.assertIn("HEAD NOT PINNED", result.detail)

    def test_mixed_new_format_retains_card_and_system_coverage(self):
        result = self.verify(self.mixed)
        self.assertTrue(result.ok, result.detail)

    def test_new_format_card_only_still_requires_tenant_checkpoint(self):
        bundle = deepcopy(self.legacy)
        bundle.update(format=FORMAT, tenant_checkpoints=[])
        self.rejected(bundle)

    def test_card_only_new_format_with_both_anchor_types_passes(self):
        bundle = add_tenant_head(deepcopy(self.legacy), self.trusted)
        self.assertTrue(self.verify(bundle).ok)

    def test_new_format_without_checkpoint_field_fails(self):
        bundle = deepcopy(self.system)
        del bundle["tenant_checkpoints"]
        self.rejected(bundle)

    def test_new_format_without_checkpoints_fails(self):
        bundle = deepcopy(self.system)
        bundle["tenant_checkpoints"] = []
        self.rejected(bundle)

    def test_legacy_format_does_not_gain_system_coverage_from_extra_field(self):
        bundle = deepcopy(self.mixed)
        del bundle["format"]
        self.rejected(bundle)

    def test_unknown_format_cannot_enable_system_coverage(self):
        bundle = deepcopy(self.system)
        bundle["format"] = FORMAT + "-unrecognized"
        self.rejected(bundle)

    def test_trusted_ca_is_external_even_when_bundle_claims_another(self):
        bundle = add_tenant_head(card_bundle(chain([None, None]), self.foreign), self.foreign)
        bundle["ca_cert_pem"] = self.foreign.ca_pem
        self.rejected(bundle, trusted=self.trusted.ca_pem)

    def test_new_bundle_obeys_exact_external_expected_head(self):
        head = self.mixed["events"][-1]
        exact = {"seq": head["seq"], "row_hash": head["row_hash"]}
        result = self.verify(self.mixed, expected_head=exact)
        self.assertTrue(result.ok, result.detail)
        self.assertNotIn("HEAD NOT PINNED", result.detail)
        for bad in [{"seq": exact["seq"] + 1, "row_hash": exact["row_hash"]},
                    {"seq": exact["seq"], "row_hash": bytes(32)}]:
            with self.subTest(expected=bad["seq"]):
                self.rejected(self.mixed, expected_head=bad)

    def test_older_valid_head_is_not_a_claim_of_current_completeness(self):
        prefix = add_tenant_head(card_bundle(self.system["events"][:-1], self.trusted), self.trusted)
        result = self.verify(prefix)
        self.assertTrue(result.ok, result.detail)
        self.assertIn("HEAD NOT PINNED", result.detail)
        head = self.system["events"][-1]
        self.rejected(prefix, expected_head={"seq": head["seq"], "row_hash": head["row_hash"]})

    def test_reordered_input_list_is_sorted_without_losing_sequence_guarantee(self):
        bundle = deepcopy(self.mixed)
        bundle["events"] = list(reversed(bundle["events"]))
        self.assertTrue(self.verify(bundle).ok)

    def test_same_tenant_is_required_despite_valid_rehashed_chain_and_signature(self):
        events = chain([None, None], tenants=[OTHER_TENANT, TENANT])
        self.rejected(add_tenant_head(card_bundle(events, self.trusted), self.trusted))

    def test_seq_is_contiguous_unique_positive_integer(self):
        for seqs in [[2, 3], [1, 3], [1, 1, 2], [0, 1], [True, 2], [1.0, 2]]:
            with self.subTest(seqs=seqs):
                events = chain([None] * len(seqs), seqs=seqs)
                self.rejected(add_tenant_head(card_bundle(events, self.trusted), self.trusted))

    def test_checkpoint_tenant_must_match_chain_even_with_valid_foreign_tenant_digest(self):
        bundle = add_tenant_head(card_bundle(self.system["events"], self.trusted), self.trusted,
                                 checkpoint_tenant=OTHER_TENANT)
        self.rejected(bundle)

    def test_checkpoint_requires_canonical_uuid(self):
        for tenant in [TENANT.replace("-", ""), "{" + TENANT + "}", "not-a-uuid", None]:
            with self.subTest(tenant=tenant):
                bundle = deepcopy(self.system)
                bundle["tenant_checkpoints"][0]["tenant_id"] = tenant
                self.rejected(bundle)

    def test_checkpoint_version_is_exact_integer_one(self):
        for version in [0, 2, True, "1", None]:
            with self.subTest(version=version):
                bundle = deepcopy(self.system)
                bundle["tenant_checkpoints"][0]["version"] = version
                self.rejected(bundle)

    def test_checkpoint_head_seq_is_positive_postgres_bigint_not_bool(self):
        for seq in [0, -1, 2**63, 2**64, True, "3", 3.0, None]:
            with self.subTest(seq=seq):
                bundle = deepcopy(self.system)
                bundle["tenant_checkpoints"][0]["head_seq"] = seq
                self.rejected(bundle)

    def test_checkpoint_head_hash_is_exact_32_bytes(self):
        for value in [b"", bytes(31), bytes(33), "00" * 32, None]:
            with self.subTest(value_type=type(value).__name__, size=len(value) if value is not None else None):
                bundle = deepcopy(self.system)
                bundle["tenant_checkpoints"][0]["head_hash"] = value
                self.rejected(bundle)

    def test_checkpoint_must_match_exact_final_head(self):
        bundle = deepcopy(self.system)
        prefix = add_tenant_head(card_bundle(bundle["events"][:-1], self.trusted), self.trusted)
        bundle["tenant_checkpoints"] = prefix["tenant_checkpoints"]
        self.rejected(bundle)

    def test_wrong_hash_token_cannot_cover_correct_claimed_head(self):
        bundle = deepcopy(self.system)
        cp = bundle["tenant_checkpoints"][0]
        cp["tsa1_ref"] = self.trusted.token(tenant_digest(TENANT, cp["head_seq"], bytes(32)))
        self.rejected(bundle)

    def test_domain_terminator_uuid_and_big_endian_sequence_are_signed(self):
        cp = self.system["tenant_checkpoints"][0]
        seq, head = cp["head_seq"], cp["head_hash"]
        alternatives = {
            "missing_nul": b"libration:tenant-chain-head:v1" + UUID(TENANT).bytes + seq.to_bytes(8, "big") + head,
            "missing_tenant": b"libration:tenant-chain-head:v1\0" + seq.to_bytes(8, "big") + head,
            "little_endian": b"libration:tenant-chain-head:v1\0" + UUID(TENANT).bytes + seq.to_bytes(8, "little") + head,
            "uuid_text": b"libration:tenant-chain-head:v1\0" + TENANT.encode() + seq.to_bytes(8, "big") + head,
        }
        for label, raw in alternatives.items():
            with self.subTest(domain=label):
                bundle = deepcopy(self.system)
                bundle["tenant_checkpoints"][0]["tsa1_ref"] = self.trusted.token(hashlib.sha256(raw).digest())
                self.rejected(bundle)

    def test_card_token_cannot_be_replayed_as_tenant_timestamp(self):
        bundle = deepcopy(self.mixed)
        bundle["tenant_checkpoints"][0]["tsa1_ref"] = bundle["checkpoints"][0]["tsa1_ref"]
        self.rejected(bundle)

    def test_broken_tenant_token_fails(self):
        for token in ["%%%", base64.b64encode(b"fictional non-DER token").decode(), "", None]:
            with self.subTest(token_type=type(token).__name__):
                bundle = deepcopy(self.system)
                bundle["tenant_checkpoints"][0]["tsa1_ref"] = token
                self.rejected(bundle)

    def test_tenant_timestamp_cannot_replace_any_card_proof_layer(self):
        for defect in ["missing_leaf", "wrong_leaf", "missing_checkpoint", "wrong_root", "bad_token", "unsigned_range_change"]:
            with self.subTest(defect=defect):
                bundle = deepcopy(self.mixed)
                if defect == "missing_leaf":
                    bundle["card_merkle"].pop(0)
                elif defect == "wrong_leaf":
                    bundle["card_merkle"][0]["leaf_hash"] = bytes(32)
                elif defect == "missing_checkpoint":
                    bundle["checkpoints"].pop(0)
                elif defect == "wrong_root":
                    bundle["checkpoints"][0]["root_hash"] = bytes(32)
                elif defect == "bad_token":
                    bundle["checkpoints"][0]["tsa1_ref"] = base64.b64encode(b"invalid").decode()
                else:
                    bundle["checkpoints"][0]["seq_to"] += 1
                self.rejected(bundle)

    def test_new_timestamp_does_not_excuse_noncanonical_columns(self):
        bundle = deepcopy(self.system)
        bundle["events"][0]["payload"]["fictional"] = False
        self.rejected(bundle)

    def test_new_timestamp_does_not_excuse_broken_chain_linkage(self):
        bundle = deepcopy(self.system)
        bundle["events"][1]["prev_hash"] = bytes(32)
        self.rejected(bundle)

    def test_empty_new_export_never_proves_something(self):
        bundle = deepcopy(self.system)
        bundle["events"] = []
        self.rejected(bundle)


if __name__ == "__main__":
    raise SystemExit("Prepared only: execute through the root-reviewed finite harness")
