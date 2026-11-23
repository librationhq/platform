"""Fictional claims pickled by the contract before EvaluatedFields existed, read by this one (#800)."""
import base64
import copy
import pickle
import unittest

from evals.tranche.receipt_capture import capture_receipt
from packages.spine.tests.fictional_pipeline import pipeline_packet
from packages.spine.understand.contracts import Abstained, EntityCandidate, U3Resolution, evaluated_fields

# Written with protocol 5 by protected main's contracts.py (blob 6d326a42), from the values below.
EARLIER_PICKLES = {
    "u1": (
        "gAWV0wAAAAAAAACMI3BhY2thZ2VzLnNwaW5lLnVuZGVyc3RhbmQuY29udHJhY3RzlIwJQWJzdGFpbmVklJOUKYGUfZQojAhfX2RpY3RfX5R9"
        "lCiMCWFic3RhaW5lZJSIjAVjYXVzZZSMB3JlZnVzYWyUjAZkZXRhaWyUTowMZmFpbHVyZV9raW5klE51jBJfX3B5ZGFudGljX2V4dHJhX1+U"
        "TowXX19weWRhbnRpY19maWVsZHNfc2V0X1+Uj5QoaAiQjBRfX3B5ZGFudGljX3ByaXZhdGVfX5ROdWIu"
    ),
    "u3": (
        "gAWVnQEAAAAAAACMI3BhY2thZ2VzLnNwaW5lLnVuZGVyc3RhbmQuY29udHJhY3RzlIwMVTNSZXNvbHV0aW9ulJOUKYGUfZQojAhfX2RpY3Rf"
        "X5R9lCiMCXJhdGlvbmFsZZSMIVRoZSBleGFtcGxlIGdhbGxlcnkgbGF0Y2ggc3RpY2tzLpSMCmNvbmZpZGVuY2WURz/szMzMzMzNjBFncmFw"
        "aF9yZWxlYXNlX3JlZpSMDWV4YW1wbGUtZ3JhcGiUjApjYW5kaWRhdGVzlF2UaACMD0VudGl0eUNhbmRpZGF0ZZSTlCmBlH2UKGgFfZQojApl"
        "bnRpdHlfcmVmlIwUZXhhbXBsZS1nYWxsZXJ5LWRvb3KUjARyYW5rlEsBjAVzY29yZZRHP+9cKPXCj1x1jBJfX3B5ZGFudGljX2V4dHJhX1+U"
        "TowXX19weWRhbnRpY19maWVsZHNfc2V0X1+Uj5QoaBNoFmgVkIwUX19weWRhbnRpY19wcml2YXRlX1+UTnViYYwIbm9fbWF0Y2iUiXVoF05o"
        "GI+UKGgKaAloDGgHkGgaTnViLg=="
    ),
}


def made_now():
    return {
        "u1": Abstained(cause="refusal"),
        "u3": U3Resolution(
            rationale="The example gallery latch sticks.", confidence=0.9, graph_release_ref="example-graph",
            candidates=[EntityCandidate(entity_ref="example-gallery-door", rank=1, score=0.98)]),
    }


class EarlierPickleTest(unittest.TestCase):
    def test_an_earlier_pickled_claim_equals_the_same_claim_made_now(self):
        for step, now in made_now().items():
            earlier = pickle.loads(base64.b64decode(EARLIER_PICKLES[step]))
            with self.subTest(step=step):
                self.assertEqual(evaluated_fields(earlier), frozenset())
                self.assertEqual(earlier, now)
                for copied in (copy.copy(earlier), copy.deepcopy(earlier), earlier.model_copy(),
                               pickle.loads(pickle.dumps(earlier))):
                    self.assertEqual(copied, now)
                self.assertEqual(earlier.model_dump(mode="json"), now.model_dump(mode="json"))
        earlier = pickle.loads(base64.b64decode(EARLIER_PICKLES["u1"]))
        self.assertEqual(hash(earlier), hash(made_now()["u1"]))
        self.assertEqual(len({earlier: 0, made_now()["u1"]: 1}), 1)
        nested = pickle.loads(base64.b64decode(EARLIER_PICKLES["u3"]))
        nested.candidates.append(EntityCandidate(entity_ref="example-gallery-annex-door", rank=2, score=0.5))
        self.assertNotEqual(nested, made_now()["u3"])

    def test_an_earlier_pickled_claim_establishes_only_its_set_fields(self):
        for step, now in made_now().items():
            earlier = pickle.loads(base64.b64decode(EARLIER_PICKLES[step]))
            receipt, expected = capture_receipt(step, earlier), capture_receipt(step, now)
            with self.subTest(step=step):
                self.assertEqual(receipt, expected)
                self.assertEqual(receipt.observed_fields, now.model_fields_set)
                self.assertEqual(capture_receipt(step, copy.deepcopy(earlier)), expected)
                self.assertEqual(capture_receipt(step, receipt.as_record()), capture_receipt(step, expected.as_record()))
                self.assertIs(capture_receipt(step, receipt), receipt)
        earlier = pickle.loads(base64.b64decode(EARLIER_PICKLES["u1"]))
        self.assertEqual(hash(capture_receipt("u1", earlier)), hash(capture_receipt("u1", made_now()["u1"])))

        # A genuine output still differs, as a receipt, from equal saved data.
        genuine = pickle.loads(pickle.dumps(pipeline_packet("refusal")[0]["claims"]["u1"]))
        self.assertEqual(genuine, earlier)
        self.assertEqual(capture_receipt("u1", genuine).observed_fields, Abstained.model_fields.keys())
        self.assertNotEqual(capture_receipt("u1", genuine), capture_receipt("u1", earlier))


if __name__ == "__main__":
    unittest.main()
