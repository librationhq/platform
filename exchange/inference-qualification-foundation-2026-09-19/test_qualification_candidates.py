"""Fictional structural candidates; no signer, provider, authority or clock."""
from dataclasses import FrozenInstanceError, replace
import json
import unittest
from uuid import UUID

import qualification_candidates as q


def artifact(name, digit="a"):
    return q.ArtifactRef(name, "fictional-v1", digit * 64)


def manifest():
    return q.BackendManifestCandidate(
        manifest_id=UUID(int=1), version=1,
        scope=q.StageScope("u1", artifact("prompt"), artifact("schema", "b"),
            q.RequestSettings("openai_compat", "model.example.edu", 443,
                "/v1/chat/completions", True, "max_completion_tokens", 100,
                True, True, "medium", 6.0, 30.0), artifact("single-policy", "c")),
        requested_provider="fictional-provider", requested_model_id="request-alias",
        requested_model_version="declared-v1", evaluated_model_id="evaluated-model",
        evaluated_model_version="evaluated-v7", runtime_id="fictional-runtime",
        runtime_version="runtime-v3", identity_evidence=artifact("binding", "d"),
        execution_boundary="cloud", egress_region="fictional-region",
        provider_retention=artifact("retention", "e"),
        capability_profile=artifact("capability", "f"), policy=artifact("policy", "1"),
        inputs_leave_controlled_boundary=True)


def qualification(m=None):
    m = manifest() if m is None else m
    return q.QualificationCandidate(UUID(int=2), 1, q.manifest_commitment(m),
        q.EvaluationEvidence(*(artifact(name, digit) for name, digit in (
            ("corpus", "2"), ("cohort", "3"), ("grading", "4"),
            ("required-floors", "5"), ("achieved-results", "6")))),
        1000, 1000, 2000, q.RollbackRef(UUID(int=3), 4, "7" * 64))


def wire(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True, allow_nan=False).encode("ascii")


class QualificationCandidateContracts(unittest.TestCase):
    def test_both_actual_adapter_shapes_roundtrip_without_defaults(self):
        one = manifest()
        two = replace(one, scope=replace(one.scope, settings=q.RequestSettings(
            "anthropic", "model.example.edu", 443, "/v1/messages", True,
            "max_tokens", 100, True, None, None, 6.0, 30.0)))
        for value in (one, two):
            with self.subTest(wire=value.scope.settings.wire):
                self.assertEqual(value, q.parse_manifest(q.manifest_bytes(value)))
                self.assertEqual(q.manifest_bytes(value), q.manifest_bytes(q.parse_manifest(q.manifest_bytes(value))))
        self.assertNotEqual(q.manifest_commitment(one), q.manifest_commitment(two))

    def test_exact_manifest_binding_includes_every_mutable_field(self):
        m = manifest()
        c = qualification(m)
        self.assertIsNone(q.require_manifest_binding(c, m))
        changes = (
            replace(m, version=2), replace(m, requested_model_id="another-alias"),
            replace(m, evaluated_model_version="evaluated-v8"),
            replace(m, runtime_version="runtime-v4"),
            replace(m, identity_evidence=artifact("binding", "8")),
            replace(m, execution_boundary="campus_controlled"),
            replace(m, egress_region="another-region"),
            replace(m, provider_retention=artifact("retention", "8")),
            replace(m, capability_profile=artifact("capability", "8")),
            replace(m, policy=artifact("policy", "8")),
            replace(m, inputs_leave_controlled_boundary=False),
            replace(m, scope=replace(m.scope, stage="u4")),
            replace(m, scope=replace(m.scope, prompt=artifact("prompt", "8"))),
            replace(m, scope=replace(m.scope, schema=artifact("schema", "8"))),
            replace(m, scope=replace(m.scope, execution_policy=artifact("single-policy", "8"))),
            replace(m, scope=replace(m.scope, settings=replace(m.scope.settings, token_limit=101))),
        )
        for changed in changes:
            with self.assertRaises(q.CandidateRefused):
                q.require_manifest_binding(c, changed)

    def test_qualification_roundtrip_and_evidence_are_exact_not_scored(self):
        c = qualification()
        self.assertEqual(c, q.parse_qualification(q.qualification_signing_bytes(c)))
        for field in ("corpus", "cohort", "grading", "required_floors", "achieved_results"):
            changed = replace(c, evidence=replace(c.evidence, **{field: artifact(field, "8")}))
            self.assertNotEqual(q.qualification_commitment(c), q.qualification_commitment(changed))
        # The reference does not prove its report meets any floor.
        self.assertFalse(hasattr(c, "qualified"))
        self.assertFalse(hasattr(c, "eligible"))

    def test_signature_envelope_has_no_circular_payload_and_no_key_policy(self):
        c = qualification()
        first = q.UnverifiedSignature("fictional-format", "fixture-key-a", b"not-a-valid-signature")
        second = replace(first, key_ref="fixture-key-b", signature=b"also-not-valid")
        unsigned = q.qualification_signing_bytes(c)
        for signature in (first, second):
            decoded, retained = q.parse_envelope(q.envelope_bytes(c, signature))
            self.assertEqual(decoded, c)
            self.assertEqual(retained, signature)
            self.assertEqual(q.qualification_signing_bytes(decoded), unsigned)
        self.assertNotEqual(q.envelope_commitment(c, first), q.envelope_commitment(c, second))
        self.assertNotEqual(q.qualification_commitment(c), q.envelope_commitment(c, first))
        self.assertNotIn(b"fixture-key", unsigned)
        self.assertNotIn(b"signature", unsigned)

    def test_well_formed_tampering_remains_untrusted_not_signature_verified(self):
        c = qualification()
        signature = q.UnverifiedSignature("fictional-format", "fixture-key", b"fiction")
        envelope = json.loads(q.envelope_bytes(c, signature))
        envelope["body"]["payload"]["generation"] = 2
        changed, same_signature = q.parse_envelope(wire(envelope))
        self.assertEqual(same_signature, signature)
        self.assertNotEqual(q.qualification_signing_bytes(c), q.qualification_signing_bytes(changed))
        self.assertNotEqual(q.envelope_commitment(c, signature), q.envelope_commitment(changed, signature))
        for obj in (c, changed, signature):
            self.assertFalse(hasattr(obj, "verified"))
            self.assertFalse(hasattr(obj, "attested"))

    def test_unknown_identity_is_not_a_requested_identity_or_attestation(self):
        unknown = replace(manifest(), evaluated_model_id=None, evaluated_model_version=None,
                          runtime_id=None, runtime_version=None, identity_evidence=None)
        parsed = q.parse_manifest(q.manifest_bytes(unknown))
        self.assertIsNone(parsed.evaluated_model_id)
        self.assertIsNone(parsed.runtime_id)
        self.assertEqual(parsed.requested_model_id, "request-alias")
        value = json.loads(q.manifest_bytes(parsed))
        self.assertEqual(value["provenance"], "application-recorded")
        value["provenance"] = "attested"
        with self.assertRaises(q.CandidateRefused):
            q.parse_manifest(wire(value))
        partial = replace(unknown, runtime_id="runtime-with-no-version")
        self.assertEqual(q.parse_manifest(q.manifest_bytes(partial)), partial)
        self.assertIsNone(partial.runtime_version)

    def test_strict_types_reject_bool_numbers_and_subclasses(self):
        class Identifier(str):
            pass
        m, c = manifest(), qualification()
        invalid = (
            lambda: replace(m, version=True), lambda: replace(m, manifest_id=str(m.manifest_id)),
            lambda: replace(m, requested_provider=Identifier("provider")),
            lambda: replace(m, inputs_leave_controlled_boundary=1),
            lambda: replace(c, generation=True), lambda: replace(c, issued_at_ms=1.0),
            lambda: replace(m.scope.settings, token_limit=True),
            lambda: replace(m.scope.settings, port=True),
            lambda: replace(m.scope.settings, stream=1),
            lambda: replace(m.scope.settings, first_progress_seconds=True),
            lambda: replace(m.scope.settings, hard_timeout_seconds=float("inf")),
            lambda: replace(m.scope.settings, hard_timeout_seconds=float("nan")),
            lambda: replace(m.scope.settings, hard_timeout_seconds=10**1000),
            lambda: replace(m.scope.settings, token_limit_field=Identifier("max_completion_tokens")),
        )
        for call in invalid:
            with self.assertRaises(q.CandidateRefused):
                call()

    def test_unknown_missing_or_secret_configuration_fields_refuse(self):
        raw = json.loads(q.manifest_bytes(manifest()))
        for extra in ("api_key", "headers", "messages", "tools", "prompt", "report", "temperature"):
            changed = json.loads(wire(raw))
            changed["body"]["scope"]["settings"][extra] = "fictional-sensitive-sentinel"
            with self.assertRaises(q.CandidateRefused) as caught:
                q.parse_manifest(wire(changed))
            self.assertNotIn("sentinel", str(caught.exception))
        del raw["body"]["scope"]["settings"]["reasoning_effort"]
        with self.assertRaises(q.CandidateRefused):
            q.parse_manifest(wire(raw))

    def test_canonical_parser_rejects_duplicates_whitespace_spelling_and_nonfinite(self):
        raw = q.manifest_bytes(manifest())
        wrong = (
            b" " + raw, raw.replace(b'"version":1', b'"version":1,"version":1', 1),
            raw.replace(b'"version":1', b'"version":1.0', 1),
            raw.replace(b'"hard_timeout_seconds":30.0', b'"hard_timeout_seconds":3e1'),
            raw.replace(b'"hard_timeout_seconds":30.0', b'"hard_timeout_seconds":NaN'),
            raw.replace(b'"hard_timeout_seconds":30.0', b'"hard_timeout_seconds":1e999'),
            raw.replace(b'"stage":"u1"', b'"stage":"u9"'),
            raw.replace(b'"plan":"single"', b'"plan":"independent_ensemble"'),
            raw.replace(b'00000000-0000-0000-0000-000000000001', b'{00000000-0000-0000-0000-000000000001}'),
        )
        for value in wrong:
            self.assertNotEqual(raw, value)
            with self.assertRaises(q.CandidateRefused):
                q.parse_manifest(value)

    def test_wire_resource_limits_are_bounded_and_fail_flat(self):
        for parser in (q.parse_manifest, q.parse_qualification, q.parse_envelope):
            for raw in (b"", b"x" * (q.MAX_DOCUMENT_BYTES + 1), b"[" * 2000 + b"]" * 2000,
                        "not-bytes", bytearray(b"{}")):
                with self.assertRaises(q.CandidateRefused) as caught:
                    parser(raw)
                self.assertEqual(str(caught.exception), "Qualification candidate refused.")
        for signature in (b"", b"x" * (q.MAX_SIGNATURE_BYTES + 1), "not-bytes"):
            with self.assertRaises(q.CandidateRefused):
                q.UnverifiedSignature("fictional", "fixture-key", signature)
        maximum = q.UnverifiedSignature("fictional", "fixture-key", b"x" * q.MAX_SIGNATURE_BYTES)
        self.assertEqual(q.parse_envelope(q.envelope_bytes(qualification(), maximum))[1], maximum)

    def test_signature_base64_and_exact_envelope_shape(self):
        original = json.loads(q.envelope_bytes(qualification(), q.UnverifiedSignature("fictional", "key", b"a")))
        for signature in ("YR==", "YQ", "YQ===", "!", "", True):
            changed = json.loads(wire(original))
            changed["body"]["signature"]["signature"] = signature
            with self.assertRaises(q.CandidateRefused):
                q.parse_envelope(wire(changed))
        original["body"]["signature"]["verified"] = True
        with self.assertRaises(q.CandidateRefused):
            q.parse_envelope(wire(original))

    def test_times_and_rollback_are_retained_without_currentness_or_lifetime_policy(self):
        c = qualification()
        for changed in (replace(c, issued_at_ms=0, not_before_ms=0, expires_at_ms=(1 << 63) - 1),
                        replace(c, issued_at_ms=1500, rollback=None)):
            self.assertEqual(q.parse_qualification(q.qualification_signing_bytes(changed)), changed)
        for change in (dict(expires_at_ms=1000), dict(not_before_ms=2001), dict(issued_at_ms=-1),
                       dict(expires_at_ms=1 << 63),
                       dict(rollback=q.RollbackRef(c.qualification_id, c.generation, "8" * 64))):
            with self.assertRaises(q.CandidateRefused):
                replace(c, **change)
        changed = replace(c, rollback=replace(c.rollback, generation=5))
        self.assertNotEqual(q.qualification_commitment(c), q.qualification_commitment(changed))

    def test_values_are_nested_immutable_and_representation_does_not_echo_metadata(self):
        m, c = manifest(), qualification()
        for obj, name, value in ((m, "version", 2), (m.scope, "stage", "u4"),
                                 (m.scope.settings, "token_limit", 2),
                                 (c.evidence.corpus, "name", "changed")):
            with self.assertRaises((FrozenInstanceError, AttributeError)):
                setattr(obj, name, value)
        self.assertNotIn("request-alias", repr(m))
        mutable = json.loads(q.manifest_bytes(m))
        mutable["body"]["requested_model_id"] = "another"
        self.assertEqual(m.requested_model_id, "request-alias")

    def test_technical_identifiers_cannot_carry_arbitrary_prose_and_errors_do_not_echo(self):
        for value in ("contains spaces and person text", "newline\nsecret", "x" * 257, "", "é"):
            with self.assertRaises(q.CandidateRefused) as caught:
                replace(manifest(), requested_model_id=value)
            self.assertNotIn(value or "impossible-sentinel", str(caught.exception))
        settings = manifest().scope.settings
        for change in (dict(host="https://model.example.edu/secret"),
                       dict(path="/v1?api_key=secret"), dict(port=65536),
                       dict(token_limit_field="max_tokens"), dict(include_usage=False)):
            with self.assertRaises(q.CandidateRefused):
                replace(settings, **change)
