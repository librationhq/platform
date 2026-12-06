"""The selected grading command keeps #824's whole-pass evidence rules (fictional).

The record is the real runner's downstream open breaker from #824's
round-two witness: U1 answered, then six steps sealed `breaker_open` with a
null kind and a null detail. The case names only U7's abstention. A missing
receipt or field leaves the pass unobserved; a measured wrong route, or a
provider kind on another breaker receipt, still fails it.
"""
import copy
import unittest

from packages.spine.tests.test_offline_whole_pass_attack_r2 import STOPPED, breaker_case, grade
from packages.spine.understand.contracts import CLAIM_TYPES


def without(record, *steps):
    partial = copy.deepcopy(record)
    partial["claims"] = {step: claim for step, claim in partial["claims"].items() if step not in steps}
    return partial


class SelectedWholePassEvidence(unittest.TestCase):
    def test_incomplete_breaker_evidence_is_unobserved(self):
        record, expect = breaker_case()
        self.assertEqual(grade(expect, record), "passed")
        partials = {f"{step} receipt removed": without(record, step) for step in STOPPED}
        for step in ("u3", "u7"):
            for field in ("failure_kind", "detail"):
                partial = copy.deepcopy(record)
                del partial["claims"][step][field]
                partials[f"{step} {field} removed"] = partial
        partials["only u1, u5 and u7 kept"] = without(record, *(set(CLAIM_TYPES) - {"u1", "u5", "u7"}))
        for name, partial in partials.items():
            with self.subTest(partial=name):
                self.assertEqual(grade(expect, partial), "unobserved")

    def test_a_measured_contradiction_still_fails_beside_a_missing_receipt(self):
        record, expect = breaker_case()
        for erased in STOPPED:
            other = next(step for step in STOPPED if step != erased)
            rerouted = {**without(record, erased), "route": "continue"}
            wired = without(record, erased)
            wired["claims"][other]["failure_kind"] = "overloaded_error"
            for name, partial in (("route continue", rerouted), (f"{other} kind overloaded_error", wired)):
                with self.subTest(erased=erased, contradiction=name):
                    self.assertEqual(grade(expect, partial), "failed")


if __name__ == "__main__":
    unittest.main()
