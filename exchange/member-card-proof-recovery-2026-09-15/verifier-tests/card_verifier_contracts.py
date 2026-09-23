"""Independent card-receipt recovery contracts; prepared, never run here.

The finite root harness must load the unchanged helper as
``independent_contract_tests``, configure this module, and execute its suite.
No verifier, producer, database, service or remote TSA is discovered/imported.
LocalTSA generates fictional local keys only during explicitly invoked tests.
"""
from __future__ import annotations

import base64
from copy import deepcopy
import hashlib
from pathlib import Path
import tempfile
import unittest

import independent_contract_tests as foundation


FOUNDATION_SHA256 = "2403f0f10b225c6f1edbf04d6b7d2cb39f52362aa88cb2b957e47bea6acf530b"
_CONFIG = None


def configure(*, verify_export, openssl_path, scratch_root):
    """Match the earlier verifier-test seam; pin the reused helper's bytes."""
    global _CONFIG
    executable, scratch = Path(openssl_path), Path(scratch_root)
    if not callable(verify_export) or not executable.is_absolute():
        raise ValueError("An exact callable and absolute OpenSSL path are required")
    if not scratch.is_absolute() or not scratch.is_dir():
        raise ValueError("The reviewed harness must create owned scratch first")
    if hashlib.sha256(Path(foundation.__file__).read_bytes()).hexdigest() != FOUNDATION_SHA256:
        raise RuntimeError("Independent helper source drift")
    _CONFIG = verify_export, executable, scratch


def signed_digest(checkpoint):
    """Independent historical card commitment; no producer import."""
    return hashlib.sha256(
        checkpoint["root_hash"]
        + checkpoint["seq_from"].to_bytes(8, "big")
        + checkpoint["seq_to"].to_bytes(8, "big")
    ).digest()


class CardReceiptRecovery(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if _CONFIG is None:
            raise RuntimeError("Use the separately reviewed finite root harness")
        verifier, executable, scratch = _CONFIG
        cls.verifier = staticmethod(verifier)
        cls.temporary = tempfile.TemporaryDirectory(prefix="card-recovery-review-", dir=scratch)
        cls.addClassCleanup(cls.temporary.cleanup)
        directory = Path(cls.temporary.name)
        cls.trusted = foundation.LocalTSA(directory / "trusted", executable)
        cls.foreign = foundation.LocalTSA(directory / "foreign", executable)
        cls.bundles = {
            "legacy": foundation.card_bundle(
                foundation.chain([foundation.CARD_A, foundation.CARD_B, foundation.CARD_A]),
                cls.trusted),
            "tenant": foundation.add_tenant_head(foundation.card_bundle(
                foundation.chain([foundation.CARD_A, None, foundation.CARD_A,
                                  foundation.CARD_B, None]), cls.trusted), cls.trusted),
        }
        cls.foreign_tokens = {
            name: cls.foreign.token(signed_digest(bundle["checkpoints"][0]))
            for name, bundle in cls.bundles.items()
        }

    def verify(self, bundle, *, trusted=None, expected_head=None):
        return self.verifier(deepcopy(bundle),
                             trusted_ca_pem=self.trusted.ca_pem if trusted is None else trusted,
                             expected_head=expected_head)

    def accepted(self, bundle, **kwargs):
        result = self.verify(bundle, **kwargs)
        self.assertTrue(result.ok, result.detail)
        return result

    def refused(self, bundle, *, layer=None, **kwargs):
        # An unexpected parser exception fails the test, not the proof input.
        result = self.verify(bundle, **kwargs)
        self.assertFalse(result.ok, result.detail)
        self.assertIsNotNone(result.failed_layer)
        if layer is not None:
            self.assertEqual(result.failed_layer, layer, result.detail)
        return result

    def token_failures(self, name):
        return {
            "null": None,
            "empty": "",
            "bad_base64": "%%%",
            "non_der": base64.b64encode(b"fictional invalid DER").decode("ascii"),
            "other_authority": self.foreign_tokens[name],
        }

    @staticmethod
    def replace_first(bundle, candidates):
        result = deepcopy(bundle)
        result["checkpoints"] = deepcopy(candidates) + result["checkpoints"][1:]
        return result

    def test_same_root_valid_repair_survives_each_stored_token_and_both_orders(self):
        for name, bundle in self.bundles.items():
            good = bundle["checkpoints"][0]
            for failure, token in self.token_failures(name).items():
                bad = {**good, "tsa1_ref": token}
                for ordering, candidates in (("bad_good", [bad, good]), ("good_bad", [good, bad])):
                    with self.subTest(format=name, token=failure, order=ordering):
                        self.accepted(self.replace_first(bundle, candidates))

    def test_invalid_receipts_without_an_independently_valid_replacement_still_refuse(self):
        for name, bundle in self.bundles.items():
            good = bundle["checkpoints"][0]
            for failure, token in self.token_failures(name).items():
                with self.subTest(format=name, token=failure):
                    self.refused(self.replace_first(bundle, [{**good, "tsa1_ref": token}]))

    def wrong_range(self, bundle):
        good = bundle["checkpoints"][0]
        # Card A actually spans tenant seq 1..3; 2..3 is structurally valid
        # and within either chain, but omits its first event from the claim.
        self.assertEqual((good["seq_from"], good["seq_to"]), (1, 3))
        wrong = {**good, "seq_from": 2}
        wrong["tsa1_ref"] = self.trusted.token(signed_digest(wrong))
        return wrong

    def test_wrong_actual_range_refuses_even_when_its_distinct_digest_is_validly_signed(self):
        for name, bundle in self.bundles.items():
            with self.subTest(format=name):
                self.refused(self.replace_first(bundle, [self.wrong_range(bundle)]))

    def test_valid_actual_range_survives_same_root_wrong_range_in_either_order(self):
        for name, bundle in self.bundles.items():
            good, wrong = bundle["checkpoints"][0], self.wrong_range(bundle)
            for ordering, candidates in (("wrong_good", [wrong, good]), ("good_wrong", [good, wrong])):
                with self.subTest(format=name, order=ordering):
                    self.accepted(self.replace_first(bundle, candidates))

    def test_structurally_malformed_checkpoint_is_not_a_stored_nullable_token(self):
        for name, bundle in self.bundles.items():
            good = bundle["checkpoints"][0]
            missing = deepcopy(good)
            del missing["tsa1_ref"]
            malformed = {
                "missing_token_key": missing,
                "non_object": None,
                "root_is_text": {**good, "root_hash": good["root_hash"].hex()},
                "boolean_range": {**good, "seq_from": True},
            }
            for defect, bad in malformed.items():
                with self.subTest(format=name, defect=defect):
                    self.refused(self.replace_first(bundle, [good, bad]), layer="format")

    def test_growing_card_requires_its_new_root_and_tolerates_invalid_prior_token(self):
        for name, bundle in self.bundles.items():
            old = foundation.card_bundle(bundle["events"][:1], self.trusted)["checkpoints"][0]
            current = bundle["checkpoints"][0]
            self.assertNotEqual(old["root_hash"], current["root_hash"])
            self.assertEqual((old["seq_from"], old["seq_to"]), (1, 1))
            for token_label, token in (("valid_old", old["tsa1_ref"]), ("null_old", None)):
                with self.subTest(format=name, old_token=token_label):
                    retained = deepcopy(bundle)
                    retained["checkpoints"].append({**old, "tsa1_ref": token})
                    self.accepted(retained)
            with self.subTest(format=name, missing_current_root=True):
                self.refused(self.replace_first(bundle, [old]))

    def test_repair_does_not_excuse_canonical_chain_leaf_or_external_head_damage(self):
        for name, bundle in self.bundles.items():
            good = bundle["checkpoints"][0]
            repaired = self.replace_first(bundle, [{**good, "tsa1_ref": None}, good])
            head = repaired["events"][-1]
            exact = {"seq": head["seq"], "row_hash": head["row_hash"]}
            self.accepted(repaired, expected_head=exact)
            for defect in ("canonical", "chain", "leaf", "external_head", "external_ca"):
                with self.subTest(format=name, defect=defect):
                    damaged = deepcopy(repaired)
                    kwargs = {}
                    if defect == "canonical":
                        damaged["events"][0]["payload"]["fictional"] = False
                    elif defect == "chain":
                        damaged["events"][1]["prev_hash"] = bytes(32)
                    elif defect == "leaf":
                        damaged["card_merkle"][0]["leaf_hash"] = bytes(32)
                    elif defect == "external_head":
                        kwargs["expected_head"] = {"seq": exact["seq"], "row_hash": bytes(32)}
                    else:
                        # The claimed CA in the bundle must not override the caller.
                        damaged["ca_cert_pem"] = self.trusted.ca_pem
                        kwargs["trusted"] = self.foreign.ca_pem
                    self.refused(damaged, **kwargs)

    def test_repaired_cards_do_not_waive_the_required_tenant_anchor(self):
        bundle = self.bundles["tenant"]
        good = bundle["checkpoints"][0]
        repaired = self.replace_first(bundle, [good, {**good, "tsa1_ref": None}])
        for defect in ("missing", "wrong_authority"):
            with self.subTest(tenant_anchor=defect):
                damaged = deepcopy(repaired)
                if defect == "missing":
                    damaged["tenant_checkpoints"] = []
                else:
                    damaged["tenant_checkpoints"][0]["tsa1_ref"] = self.foreign.token(
                        foundation.tenant_digest(foundation.TENANT,
                            damaged["events"][-1]["seq"], damaged["events"][-1]["row_hash"]))
                self.refused(damaged)


if __name__ == "__main__":
    raise SystemExit("Prepared only: root must review and configure the finite harness")
