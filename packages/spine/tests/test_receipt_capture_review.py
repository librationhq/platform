"""Check public operations on fictional receipt evidence."""
import unittest

from evals.tranche.receipt_capture import ReceiptEvidence, capture_receipt
from packages.spine.understand.contracts import EntityCandidate, U3Resolution


class ReceiptCaptureReviewTest(unittest.TestCase):
    def test_direct_construction_keeps_candidates_present_at_capture(self):
        native = U3Resolution(rationale="example", confidence=1.0, graph_release_ref="example")
        candidate = EntityCandidate(entity_ref="example-asset", rank=1, score=1.0)
        native.candidates.append(candidate)
        via_function = capture_receipt("u3", native)
        via_constructor = capture_receipt("u3", ReceiptEvidence(native))
        native.candidates.clear()

        self.assertEqual(via_function.claim.candidates, [candidate])
        self.assertEqual(via_constructor.claim.candidates, via_function.claim.candidates)
        self.assertEqual(via_constructor.as_record()["candidates"], via_function.as_record()["candidates"])

    def test_direct_construction_validates_a_populated_default_list(self):
        native = U3Resolution(rationale="example", confidence=1.0, graph_release_ref="example")
        native.candidates.append("example")
        with self.assertRaises(ValueError):
            capture_receipt("u3", native)
        with self.assertRaises(ValueError):
            ReceiptEvidence(native)

    def test_comparing_evidence_keeps_missing_attribution_distinct_from_null(self):
        recorded = {"cause": "spend_ceiling", "detail": None}
        missing = capture_receipt("u7", recorded)
        explicit = capture_receipt("u7", {**recorded, "failure_kind": None})
        self.assertNotEqual(missing.as_record(), explicit.as_record())
        self.assertNotEqual(missing.observed_fields, explicit.observed_fields)
        self.assertNotEqual({"u7": missing}, {"u7": explicit})
