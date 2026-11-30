"""A fictional breaker stop whose recorded metadata is absent cannot be shown consistent."""
from copy import deepcopy
import unittest

from evals.tranche.pipeline_observation import reconcile_observation
from packages.spine.tests.test_observation_breaker_attribution import breaker_packet
from packages.spine.tests.test_pipeline_observation import serialized


class ObservationBreakerEvidenceTest(unittest.TestCase):
    def test_missing_breaker_metadata_leaves_consistency_unknown(self):
        native, called = breaker_packet()
        self.assertEqual(called, ["u1"])
        recorded = serialized(native)
        self.assertIs(reconcile_observation(recorded).status, True)

        # Without the field, a dropped provider kind and an explicit null read the same.
        missing = deepcopy(recorded)
        del missing["claims"]["u7"]["failure_kind"]
        compact = native["claims"]["u7"].model_dump(mode="json", exclude_unset=True)
        self.assertEqual(compact, {"cause": "breaker_open"})
        for form, receipt in (("missing one field", missing["claims"]["u7"]),
                              ("compact JSON", compact)):
            with self.subTest(form=form):
                observed = deepcopy(recorded)
                observed["claims"]["u7"] = receipt
                result = reconcile_observation(observed)
                self.assertEqual(result.claims["u7"].as_record(), receipt)
                self.assertEqual((result.status, result.route, result.required_route),
                                 (None, "triage_review", "triage_review"))


if __name__ == "__main__":
    unittest.main()
