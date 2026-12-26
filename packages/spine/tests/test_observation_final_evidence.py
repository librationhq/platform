"""Fictional pipeline records at the public typed/JSON boundary."""
import json
import unittest

from evals.tranche.pipeline_observation import reconcile_observation
from packages.spine.tests.test_pipeline_observation import pipeline_packet, serialized
from packages.spine.understand.contracts import Abstained


class ObservationFinalEvidenceTest(unittest.TestCase):
    def test_compact_json_keeps_a_typed_abstention_and_its_routing_evidence(self):
        for mode, step, path, required in (
            ("ordinary", "u5", "ordinary", None),
            ("refusal", "u1", "u1_gated", "triage_review"),
            ("budget", "u7", "budget", "triage_review"),
        ):
            with self.subTest(mode=mode):
                native, _ = pipeline_packet(mode)
                compact = native["claims"][step].model_dump(mode="json", exclude_unset=True)
                self.assertNotIn("abstained", compact)
                self.assertEqual(Abstained.model_validate(compact, strict=True),
                                 native["claims"][step])
                recorded = serialized(native)
                recorded["claims"][step] = compact

                for published in (native["route"], None):
                    with self.subTest(published=published):
                        recorded["route"] = published
                        result = reconcile_observation(json.loads(json.dumps(recorded)))
                        self.assertEqual((result.route, result.required_route, result.path),
                                         (published, required, path))
                        self.assertEqual(result.claims[step].as_record(), compact)
                        if published is None or mode == "budget":
                            self.assertIsNone(result.status)
