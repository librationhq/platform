"""Attack witness for #1019: a receipt of the real pipeline's U6 claim keeps an omitted draft unobserved (fictional).

Protected main's tranche grader reads a U6 claim whose model omitted `drafted_question` as having no draft
observation, and an explicit null as an observed absence (#848). A receipt captured from the same pipeline
output must let a later grader reach the same judgment.
"""
import unittest
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from unittest.mock import patch

from evals.tranche.receipt_capture import capture_receipt
from packages.spine.tests.fictional_pipeline import pipeline_packet
from packages.spine.understand import pipeline

_SRC = Path(__file__).resolve().parents[3] / "evals/tranche/run_tranche.py"
_SPEC = spec_from_file_location("omitted_draft_tranche", _SRC)
R = module_from_spec(_SPEC)
_SPEC.loader.exec_module(R)

ABSENT = {"absent": "The fictional report already names the gallery entrance."}
CASE = {"expect_model": {"u6": {"drafted_question": ABSENT}}}


def u6_from_the_pipeline(**fields):
    """The real fictional pipeline's U6 claim when the provider's U6 answer carries exactly `fields`."""
    run = pipeline.run_pipeline

    def with_u6(conn, *, call, **kwargs):
        def answer(step, prompt, on_progress):
            original = call(step, prompt, on_progress)
            if step != "u6":
                return original
            return {"rationale": "The example gallery latch sticks.", "confidence": 0.96, **fields}

        return run(conn, call=answer, **kwargs)

    with patch.object(pipeline, "run_pipeline", with_u6):
        packet, called = pipeline_packet()
    assert "u6" in called
    return packet["claims"]["u6"]


class OmittedDraftReceiptTest(unittest.TestCase):
    def test_a_receipt_keeps_an_omitted_draft_unobserved(self):
        genuine = u6_from_the_pipeline(missing=[])
        self.assertNotIn("drafted_question", genuine.model_fields_set)
        live = R.grade_case_model(CASE, {"u6": R.claim_fields(genuine)})[0]
        self.assertEqual(live, ["u6.drafted_question: missing observation"])

        receipt = capture_receipt("u6", genuine)
        self.assertNotIn("drafted_question", receipt.observed_fields)
        self.assertNotIn("drafted_question", receipt.as_record())
        self.assertEqual(R.grade_case_model(CASE, {"u6": receipt.as_record()})[0], live)

    def test_an_omitted_draft_and_an_observed_null_keep_distinct_receipts(self):
        omitted = capture_receipt("u6", u6_from_the_pipeline(missing=[]))
        observed_null = capture_receipt("u6", u6_from_the_pipeline(missing=[], drafted_question=None))
        self.assertNotEqual(omitted, observed_null)
        self.assertNotEqual(omitted.as_record(), observed_null.as_record())

    def test_an_observed_null_draft_stays_observed(self):
        genuine = u6_from_the_pipeline(missing=[], drafted_question=None)
        receipt = capture_receipt("u6", genuine)
        self.assertIn("drafted_question", receipt.observed_fields)
        self.assertIsNone(receipt.as_record()["drafted_question"])
        live = R.grade_case_model(CASE, {"u6": R.claim_fields(genuine)})[0]
        self.assertEqual(live, [])
        self.assertEqual(R.grade_case_model(CASE, {"u6": receipt.as_record()})[0], live)


if __name__ == "__main__":
    unittest.main()
