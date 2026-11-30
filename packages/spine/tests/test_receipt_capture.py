"""Verify the retained evidence boundary with fictional understanding receipts."""
import json
import unittest

from evals.tranche.receipt_capture import ReceiptEvidence, capture_receipt
from packages.spine.tests.fictional_pipeline import pipeline_packet
from packages.spine.understand.contracts import Abstained, CLAIM_TYPES


COMMON = {"rationale": "The example gallery latch sticks.", "confidence": 0.96}
CLAIMS = {
    "u1": {"campus_relevant": True, "emergency_like": False, "person_implicating": False},
    "u2": {"leaf": "access.entrance"},
    "u3": {"graph_release_ref": "example-graph", "candidates": [
        {"entity_ref": "example-gallery-door", "rank": 1, "score": 0.98},
    ]},
    "u4": {"urgency": "routine", "safety_adjacent": False, "person_implicating": False},
    "u5": {"candidates": [{"card_ref": "example-old-card", "rank": 1, "evidence": "Same latch."}]},
    "u6": {"missing": ["building"], "drafted_question": None},
    "u7": {"issue_description": "A latch sticks.", "submitted_proof": ["example photo"]},
    "u8": {"affected_entities": ["example-gallery-door"], "suggested_recipient_groups": ["staff"]},
}


class ReceiptCaptureTest(unittest.TestCase):
    def test_all_claims_keep_the_native_and_recorded_fields_each_source_establishes(self):
        self.assertEqual(CLAIMS.keys(), CLAIM_TYPES.keys())
        for step, fields in CLAIMS.items():
            record = {**COMMON, **fields}
            native = CLAIM_TYPES[step].model_validate(record, strict=True)
            with self.subTest(step=step):
                # A model validated from a record establishes exactly the record's fields.
                native_receipt = capture_receipt(step, native)
                self.assertEqual(native_receipt.observed_fields, record.keys())
                self.assertEqual(native_receipt.as_record(), record)
                recorded_receipt = capture_receipt(step, record)
                self.assertEqual(recorded_receipt.observed_fields, record.keys())
                self.assertEqual(recorded_receipt.as_record(), record)
                self.assertEqual(capture_receipt(step, recorded_receipt).as_record(), record)
                self.assertEqual(
                    capture_receipt(step, json.loads(json.dumps(recorded_receipt.as_record()))).as_record(),
                    record,
                )
                self.assertIs(type(recorded_receipt.claim), CLAIM_TYPES[step])

        # A real runner result keeps every field, its evaluated defaults included.
        runner, _ = pipeline_packet()
        self.assertNotIn("no_match", runner["claims"]["u3"].model_fields_set)
        for step, native in runner["claims"].items():
            with self.subTest(runner_step=step):
                native_receipt = capture_receipt(step, native)
                self.assertEqual(native_receipt.observed_fields, type(native).model_fields.keys())
                self.assertEqual(native_receipt.as_record(), native.model_dump(mode="json"))

    def test_full_and_compact_abstentions_keep_their_observed_marker_and_null(self):
        for step, cause, kind in (
            ("u5", "not_dispatched", "no_recall_producer"),
            ("u1", "refusal", None),
            ("u7", "spend_ceiling", None),
        ):
            native = Abstained(cause=cause, failure_kind=kind)
            compact = native.model_dump(mode="json", exclude_unset=True)
            full = native.model_dump(mode="json")
            with self.subTest(step=step):
                self.assertNotIn("abstained", compact)
                self.assertNotIn("detail", compact)
                self.assertIsNone(full["detail"])
                for raw, want in ((native, compact), (full, full), (compact, compact)):
                    receipt = capture_receipt(step, raw)
                    self.assertEqual(receipt.claim, native)
                    self.assertEqual(receipt.observed_fields, want.keys())
                    self.assertEqual(receipt.as_record(), want)
                    self.assertEqual(capture_receipt(step, receipt.as_record()).as_record(), want)

                # The runner's genuine abstention keeps its evaluated marker and nulls.
                mode = {"u5": "ordinary", "u1": "refusal", "u7": "budget"}[step]
                genuine = pipeline_packet(mode)[0]["claims"][step]
                self.assertEqual((genuine.cause, genuine.failure_kind), (cause, kind))
                genuine_full = genuine.model_dump(mode="json")
                receipt = capture_receipt(step, genuine)
                self.assertEqual(receipt.claim, genuine)
                self.assertEqual(receipt.observed_fields, genuine_full.keys())
                self.assertEqual(receipt.as_record(), genuine_full)
                self.assertEqual(capture_receipt(step, receipt.as_record()).as_record(), genuine_full)

    def test_nested_inputs_and_exported_views_do_not_change_the_snapshot(self):
        record = {**COMMON, "graph_release_ref": "example-graph", "candidates": [
            {"entity_ref": "example-gallery-door", "rank": 1, "score": 0.98},
        ]}
        native = CLAIM_TYPES["u3"].model_validate(record, strict=True)
        native_receipt = capture_receipt("u3", native)
        json_receipt = capture_receipt("u3", record)
        before = json_receipt.as_record()
        native.candidates.clear()
        record["candidates"][0]["rank"] = 2
        record["candidates"].clear()
        for receipt in (native_receipt, json_receipt):
            receipt.claim.candidates.clear()
            exported = receipt.as_record()
            exported["candidates"][0]["rank"] = 3
            exported["candidates"].clear()
            self.assertEqual(receipt.as_record()["candidates"], before["candidates"])
            self.assertEqual(capture_receipt("u3", receipt).as_record(), receipt.as_record())

    def test_manually_provided_evidence_validates_and_detaches_before_recapture(self):
        native = CLAIM_TYPES["u3"].model_validate({**COMMON, **CLAIMS["u3"]})
        provided = ReceiptEvidence(native)
        captured = capture_receipt("u3", provided)
        before = native.model_dump(mode="json", exclude_unset=True)
        self.assertNotIn("no_match", before)
        native.candidates.clear()
        for receipt in (provided, captured):
            self.assertEqual(receipt.as_record(), before)
            self.assertEqual(receipt.observed_fields, before.keys())
            self.assertEqual(capture_receipt("u3", receipt.as_record()).as_record(), before)

        native = CLAIM_TYPES["u6"].model_validate({**COMMON, **CLAIMS["u6"]})
        provided = ReceiptEvidence(native)
        self.assertIsNone(capture_receipt("u6", provided).as_record()["drafted_question"])
        native.missing.append(1)
        with self.assertRaises(ValueError):
            ReceiptEvidence(native)

    def test_hashable_evidence_distinguishes_absent_provider_field_from_null(self):
        record = {"cause": "spend_ceiling", "detail": None}
        missing = capture_receipt("u7", record)
        explicit_null = capture_receipt("u7", {**record, "failure_kind": None})
        self.assertEqual(len({missing, explicit_null}), 2)
        for receipt in (missing, explicit_null):
            replay = capture_receipt("u7", receipt.as_record())
            self.assertEqual(replay, receipt)
            self.assertEqual(hash(replay), hash(receipt))

    def test_strict_capture_rejects_invalid_receipts_without_coercing_them(self):
        bad = (
            ("unknown", {"cause": "refusal"}),
            ("u1", None),
            ("u1", CLAIM_TYPES["u2"].model_validate({**COMMON, **CLAIMS["u2"]})),
            ("u1", {**COMMON, **CLAIMS["u1"], "campus_relevant": "true"}),
            ("u1", {"abstained": False, "cause": "refusal"}),
            ("u1", {"abstained": 1, "cause": "refusal"}),
            ("u1", {"abstained": True}),
            ("u1", {"cause": "not_a_cause"}),
            ("u1", {"cause": "refusal", "campus_relevant": True}),
            ("u3", {**COMMON, "graph_release_ref": "example-graph", "candidates": [
                {"entity_ref": "example-gallery-door", "rank": "1", "score": 0.98},
            ]}),
        )
        for step, receipt in bad:
            with self.subTest(step=step, value_type=type(receipt).__name__):
                with self.assertRaises(ValueError):
                    capture_receipt(step, receipt)

        native = CLAIM_TYPES["u6"].model_validate({**COMMON, **CLAIMS["u6"]})
        native.missing.append(1)
        with self.assertRaises(ValueError):
            capture_receipt("u6", native)
