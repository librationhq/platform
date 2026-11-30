"""Receipts of real fictional runner results, their copies, and the caller's own values (#800)."""
import copy
import pickle
import unittest
from unittest.mock import patch

from evals.tranche.receipt_capture import capture_receipt
from packages.spine.tests.fictional_pipeline import pipeline_packet
from packages.spine.understand import pipeline
from packages.spine.understand.contracts import evaluated_fields


def rebuilt(claim):
    """The typed claim a compact record of `claim` gives back."""
    return type(claim).model_validate(claim.model_dump(mode="json", exclude_unset=True), strict=True)


def packet_returning(step_name, value):
    """Run the fictional pipeline with the provider callback returning `value` for one step."""
    run = pipeline.run_pipeline

    def with_value(conn, *, call, **kwargs):
        def answer(step, prompt, on_progress):
            original = call(step, prompt, on_progress)
            return value if step == step_name else original

        return run(conn, call=answer, **kwargs)

    with patch.object(pipeline, "run_pipeline", with_value):
        return pipeline_packet()


class RunnerReceiptTest(unittest.TestCase):
    def test_copies_of_a_runner_result_keep_its_evaluated_fields(self):
        for mode, step in (("budget", "u7"), ("ordinary", "u3"), ("ordinary", "u5")):
            native = pipeline_packet(mode)[0]["claims"][step]
            every = type(native).model_fields.keys()
            compact = rebuilt(native)
            recorded = native.model_dump(mode="json", exclude_unset=True).keys()
            with self.subTest(mode=mode, step=step):
                self.assertEqual(compact, native)
                for form, claim in (("native", native), ("copy", copy.copy(native)),
                                    ("deepcopy", copy.deepcopy(native)),
                                    ("pickle", pickle.loads(pickle.dumps(native))),
                                    ("model_copy", native.model_copy()),
                                    ("deep model_copy", native.model_copy(deep=True))):
                    self.assertEqual(capture_receipt(step, claim).observed_fields, every, form)
                for form, claim in (("compact", compact), ("compact pickle", pickle.loads(pickle.dumps(compact))),
                                    ("compact deepcopy", copy.deepcopy(compact))):
                    self.assertEqual(capture_receipt(step, claim).observed_fields, recorded, form)

    def test_a_later_pass_does_not_change_an_earlier_observation_of_its_input(self):
        stored = capture_receipt("u1", {"cause": "refusal"})
        typed = stored.claim
        earlier = capture_receipt("u1", typed)
        self.assertEqual(earlier.observed_fields, {"cause"})

        packet, called = packet_returning("u1", typed)
        self.assertEqual(called, ["u1"])
        returned = packet["claims"]["u1"]
        self.assertEqual(returned, typed)
        self.assertIsNot(returned, typed)
        self.assertEqual(capture_receipt("u1", returned).observed_fields, type(returned).model_fields.keys())

        # The caller's value, its earlier receipt and its record are unchanged.
        self.assertEqual(typed.model_fields_set, {"cause"})
        self.assertEqual(evaluated_fields(typed), frozenset())
        self.assertEqual(capture_receipt("u1", typed).observed_fields, {"cause"})
        self.assertEqual(earlier.observed_fields, {"cause"})
        self.assertEqual(stored.as_record(), {"cause": "refusal"})
        self.assertEqual(typed.model_dump(mode="json", exclude_unset=True), {"cause": "refusal"})


if __name__ == "__main__":
    unittest.main()
