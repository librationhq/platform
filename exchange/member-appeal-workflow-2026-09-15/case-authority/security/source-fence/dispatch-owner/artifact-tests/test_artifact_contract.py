"""Independent fictional contracts for nine actual pure source extractions.

No application imports, database substitutes, or replacement encoders.
The root-owned loader supplies the four exact, hash-bound aliases.
"""
import copy
import unittest
from uuid import UUID

from artifact_token_contract import commit_fields
from artifact_origin_contract import FORMAT, FIELDS, origin, artifact_origin
from artifact_legacy import artifact_hash as legacy_hash
from artifact_contract import InvalidApprovalArtifact, artifact_hash


def legacy_artifact():
    return {
        "recipient_count": 2,
        "criteria_version": "fictional-criteria/v1",
        "snapshot_id": "c3000000-1111-4111-8111-000000000103",
        "criteria_trace": {"basis": "fictional-access", "rules": ["first", "second"]},
        "sample": ["fictional-a", "fictional-b"],
        "sample_suppressed": False,
        "k_threshold": 5,
        "template_release": "fictional-release/v1",
        "template_id": "fictional-access-delay",
        "template_slots": {"place": "Fictional Hall", "window": "Example window"},
        "instruction": None,
        "rendered_body": "Fictional access update — example only.",
        "link_rule": "{base}/n/{page_token}: fictional per-recipient link",
    }


def canonical_origin():
    return {
        "source_notice_id": "a1000000-1111-4111-8111-000000000101",
        "source_approval_id": "b2000000-1111-4111-8111-000000000102",
        "source_snapshot_id": "c3000000-1111-4111-8111-000000000103",
        "source_audience_idx": 0,
        "anchor_card_id": "d4000000-1111-4111-8111-000000000104",
        "anchor_audience_idx": 1,
    }


def correction_artifact(captured=None):
    return {**legacy_artifact(), "artifact_format": FORMAT,
            "correction_origin": canonical_origin() if captured is None else captured}


class ArtifactContractTests(unittest.TestCase):
    def test_actual_commitment_preserves_field_boundaries_and_order(self):
        pairs = [
            ((b"ab", b"c"), (b"a", b"bc")),
            ((b"a", b"b"), (b"b", b"a")),
            ((), (b"",)),
            ((b"",), (b"", b"")),
            ((b"", b"a"), (b"a", b"")),
        ]
        for left, right in pairs:
            with self.subTest(left=left, right=right):
                a, b = commit_fields(left), commit_fields(right)
                self.assertIs(type(a), bytes)
                self.assertEqual(len(a), 32)
                self.assertEqual(len(b), 32)
                self.assertNotEqual(a, b)
                self.assertEqual(a, commit_fields(left))

    def test_legacy_hash_parity_nulls_order_extra_fields_and_all_inputs(self):
        base = legacy_artifact()
        cases = [base]
        for instruction in (None, "", "null", "Fictional typed instruction."):
            cases.append({**base, "instruction": instruction})
        cases.extend([
            {**base, "template_release": None, "template_id": None,
             "template_slots": None},
            {**base, "criteria_trace": None, "sample": None},
            {**base, "uncommitted_extra": {"example": "fictional-only"}},
        ])
        for number, value in enumerate(cases):
            with self.subTest(case=number):
                before = copy.deepcopy(value)
                self.assertEqual(artifact_hash(value), legacy_hash(value))
                self.assertEqual(value, before)
                self.assertEqual(len(artifact_hash(value)), 32)
        self.assertEqual(artifact_hash(cases[-1]), artifact_hash(base))
        null_hashes = {artifact_hash({**base, "instruction": value})
                       for value in (None, "", "null")}
        self.assertEqual(len(null_hashes), 3)
        reordered = dict(reversed(list(base.items())))
        for key in ("criteria_trace", "template_slots"):
            reordered[key] = dict(reversed(list(base[key].items())))
        self.assertEqual(artifact_hash(reordered), artifact_hash(base))
        self.assertEqual(legacy_hash(reordered), legacy_hash(base))
        changes = {
            "recipient_count": 3,
            "criteria_version": "fictional-criteria/v2",
            "snapshot_id": "e5000000-1111-4111-8111-000000000105",
            "criteria_trace": {"basis": "fictional-access", "rules": ["second", "first"]},
            "sample": ["fictional-b", "fictional-a"],
            "sample_suppressed": True,
            "k_threshold": 6,
            "template_release": "fictional-release/v2",
            "template_id": "fictional-alternate",
            "template_slots": {"place": "Fictional Annex", "window": "Example window"},
            "instruction": "Fictional typed instruction.",
            "rendered_body": "A different fictional access update.",
            "link_rule": "A different fictional capability-link rule.",
        }
        self.assertEqual(set(changes), set(base))
        for key, value in changes.items():
            with self.subTest(changed_input=key):
                altered = {**base, key: value}
                self.assertNotEqual(artifact_hash(altered), artifact_hash(base))
                self.assertEqual(artifact_hash(altered), legacy_hash(altered))

    def test_correction_version_gating_and_distinct_commitment(self):
        value = correction_artifact()
        before = copy.deepcopy(value)
        self.assertIs(type(artifact_hash(value)), bytes)
        self.assertEqual(len(artifact_hash(value)), 32)
        self.assertNotEqual(artifact_hash(value), artifact_hash(legacy_artifact()))
        self.assertEqual(value, before)
        invalid = [
            {**legacy_artifact(), "correction_origin": canonical_origin()},
            {**legacy_artifact(), "artifact_format": FORMAT},
            {**value, "artifact_format": "fictional-unknown-format/v2"},
            {**value, "artifact_format": None},
            {**value, "correction_origin": None},
        ]
        for number, record in enumerate(invalid):
            with self.subTest(case=number):
                with self.assertRaises(InvalidApprovalArtifact):
                    artifact_hash(record)

    def test_every_captured_origin_and_anchor_field_changes_the_hash(self):
        captured = canonical_origin()
        base = correction_artifact(captured)
        first = artifact_hash(base)
        for key in captured:
            replacement = (2 if key.endswith("_idx") else
                           "e5000000-1111-4111-8111-000000000105")
            changed = correction_artifact({**captured, key: replacement})
            with self.subTest(field=key):
                self.assertNotEqual(artifact_hash(changed), first)
                self.assertEqual(legacy_hash(changed), legacy_hash(base))
        for key in ("source_audience_idx", "anchor_audience_idx"):
            for boundary in (-(2**31), 2**31 - 1):
                with self.subTest(field=key, boundary=boundary):
                    value = {**captured, key: boundary}
                    self.assertEqual(artifact_origin(value), value)
                    self.assertEqual(len(artifact_hash(correction_artifact(value))), 32)

    def test_actual_origin_parser_normalizes_but_signed_form_must_be_canonical(self):
        captured = canonical_origin()
        source = {key: captured[key] for key in FIELDS}
        self.assertEqual(origin(source), source)
        self.assertEqual(artifact_origin(captured), captured)
        for key in ("source_notice_id", "source_approval_id", "source_snapshot_id", "anchor_card_id"):
            for spelling in (captured[key].upper(), "{" + captured[key] + "}",
                             captured[key].replace("-", ""), UUID(captured[key])):
                with self.subTest(field=key, spelling_type=type(spelling).__name__):
                    noncanonical = {**captured, key: spelling}
                    self.assertEqual(artifact_origin(noncanonical), captured)
                    if key in FIELDS:
                        self.assertEqual(origin({name: noncanonical[name] for name in FIELDS}), source)
                    with self.assertRaises(InvalidApprovalArtifact):
                        artifact_hash(correction_artifact(noncanonical))
        malformed = [None, [], {**captured, "extra": "fictional"},
                     {key: val for key, val in captured.items() if key != "source_snapshot_id"},
                     {**captured, "source_notice_id": "fictional-not-a-uuid"},
                     {**captured, "anchor_card_id": 4}]
        for key in ("source_audience_idx", "anchor_audience_idx"):
            malformed.extend({**captured, key: value}
                             for value in (True, False, 1.0, "1", -(2**31)-1, 2**31))
        for number, value in enumerate(malformed):
            with self.subTest(malformed=number):
                with self.assertRaises(ValueError):
                    artifact_origin(value)
                record = {**legacy_artifact(), "artifact_format": FORMAT,
                          "correction_origin": value}
                with self.assertRaises(InvalidApprovalArtifact):
                    artifact_hash(record)

    def test_explicit_artifact_prerequisites_use_the_actual_typed_refusal(self):
        self.assertTrue(issubclass(InvalidApprovalArtifact, ValueError))
        for value in (None, [], "fictional", 7):
            with self.subTest(non_object=type(value).__name__):
                with self.assertRaises(InvalidApprovalArtifact):
                    artifact_hash(value)
        base = legacy_artifact()
        for key in base:
            with self.subTest(missing=key):
                with self.assertRaises(InvalidApprovalArtifact):
                    artifact_hash({name: value for name, value in base.items() if name != key})
        for key in ("criteria_version", "snapshot_id", "rendered_body", "link_rule"):
            for value in (None, 1, b"fictional", []):
                with self.subTest(text_field=key, wrong_type=type(value).__name__):
                    with self.assertRaises(InvalidApprovalArtifact):
                        artifact_hash({**base, key: value})

    def test_real_json_errors_outside_the_typed_boundary_are_not_reclassified(self):
        for build in (legacy_artifact, correction_artifact):
            with self.subTest(form=build.__name__, failure="unsupported object"):
                value = build()
                value["criteria_trace"] = {"fictional": object()}
                with self.assertRaises(TypeError) as caught:
                    artifact_hash(value)
                self.assertIs(type(caught.exception), TypeError)
                self.assertNotIsInstance(caught.exception, InvalidApprovalArtifact)
            with self.subTest(form=build.__name__, failure="circular JSON"):
                value = build()
                circular = []
                circular.append(circular)
                value["sample"] = circular
                with self.assertRaises(ValueError) as caught:
                    artifact_hash(value)
                self.assertIs(type(caught.exception), ValueError)
                self.assertNotIsInstance(caught.exception, InvalidApprovalArtifact)
