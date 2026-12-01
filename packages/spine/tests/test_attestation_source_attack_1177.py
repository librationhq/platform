"""The reviewer's round-three witness on #1177 at 8a34de47: the export helper of
`test_attestation_source` no longer sees an act recorded on the wrong card.

On main `SignedExport._export` anchors the one card it exports. Every other
card must then already be whole, so a row that an act left on a card nobody
acted on turns the published verifier RED (merkle) and the test fails. #1177's
helper anchors EVERY card that holds an unanchored event before it exports, so
it signs over such a row and the test passes. It needed to admit one kind of
row only: the `access.export_generated` seal of an earlier export.

The fault is held open by construction: a `verification.confirmed` staged on
the other card, as an attestation that also wrote there would leave it. The
control, in the same test, is the same export without that row. Fictional data
only.
"""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests.test_attestation_source import (  # noqa: E402
    AttestationExport, fixtures)


class TheHelperSeesAnActOnTheWrongCard(AttestationExport, unittest.TestCase):

    @unittest.expectedFailure
    def test_a_confirmation_recorded_on_a_card_nobody_attested_is_seen(self):
        """EXPECTED_FAILURE: the export helper admits on another card only the seal of an earlier export, so an act recorded on a card nobody acted on is seen; no writer records such an act today, and the reviewer found no open issue that owns this.
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_attestation_source.py
        EXPECTED_FAILURE_PATH: packages/spine/verification.py
        """
        other, _ = self._route()
        self._export(other)
        card, _ = self._route()
        self._post_attestation(card)
        # the control: the same walk, with no stray row, exports GREEN
        self._export(card)
        self.fixture._stage(other, "verification.confirmed", {
            "class": "operator_attestation",
            "leaf": "condition.security_hardware",
            "evidence": "a fictional stray row",
            "_actor": {"type": "human", "ref": fixtures.HANDLE},
        })
        # it folds whole: what `_export` refuses below is never a quarantine
        self.assertEqual(fold_staging(
            self.fixture.conn, tenant_id=fixtures.T)["quarantined"], 0)
        try:
            self._export(card)
        except AssertionError:
            return
        self.fail("a `verification.confirmed` recorded on a card nobody "
                  "attested was anchored by the test's own helper and "
                  "verified GREEN; main's helper refuses it")


if __name__ == "__main__":
    unittest.main()
