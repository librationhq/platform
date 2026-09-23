"""Additive test prepared before the current correction-anchor compatibility fix.

Select only the named new method; the inherited original suite is selected from
its original module. No API/DB execution has occurred.
"""
from unittest.mock import patch
from uuid import uuid4

from packages.spine.correction_origin import FORMAT
from packages.spine.tests import test_member_record as original


class MemberRecordCorrection(original.MemberRecord):
    def test_versioned_correction_cannot_borrow_another_obligation_anchor(self):
        real_hash = original.artifact_hash

        def different_anchor(artifact):
            artifact.update({"artifact_format": FORMAT, "correction_origin": {
                "source_notice_id": str(uuid4()), "source_approval_id": str(uuid4()),
                "source_snapshot_id": str(uuid4()), "source_audience_idx": 0,
                "anchor_card_id": str(uuid4()), "anchor_audience_idx": 0,
            }})
            return real_hash(artifact)

        with patch.object(original, "artifact_hash", different_anchor):
            self.notice_fixture([self.member], body="Wrong obligation must not release these words.")
        self.login()
        body = self.assert_page(self.read("notices"), "notices")
        self.assertEqual(len(body["items"]), 1)
        self.assertEqual(body["items"][0]["guidance"], {"availability": "unavailable", "text": None})
