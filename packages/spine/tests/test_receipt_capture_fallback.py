"""Fallback review witness for #800: recapturing a typed view must not invent observed fields (fictional)."""
import unittest

from evals.tranche.receipt_capture import capture_receipt
from packages.spine.understand.contracts import Abstained


class TypedViewRecaptureTest(unittest.TestCase):
    def test_recapturing_a_typed_view_keeps_an_omitted_attribution_unobserved(self):
        """A compact budget stop omits its provider attribution; its typed view comes back as captured evidence."""
        missing = capture_receipt("u7", {"cause": "spend_ceiling", "detail": None})
        explicit = capture_receipt("u7", {"cause": "spend_ceiling", "detail": None, "failure_kind": None})
        self.assertNotEqual(missing, explicit)
        typed_views = (missing.claim, Abstained.model_validate(missing.as_record(), strict=True))
        for typed in typed_views:
            recaptured = capture_receipt("u7", typed)
            self.assertNotIn("failure_kind", recaptured.observed_fields)
            self.assertNotEqual(recaptured, explicit)


if __name__ == "__main__":
    unittest.main()
