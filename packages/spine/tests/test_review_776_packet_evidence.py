"""Compare the dispatched fictional reply with its own checkpoint and U7 seal."""
import json
import unittest

from packages.spine.tests import db_util, test_tranche_u7_packet_evidence as fixture


class PacketEvidenceReview(unittest.TestCase):
    setUp = fixture.PacketEvidence.setUp
    invoke = fixture.PacketEvidence.invoke

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)

    def saved(self, case, packet, *, omit=(), authored):
        row, (report, run, sealed) = self.invoke(case, packet, omit=omit, authored=authored)
        replay, _ = self.invoke(case, {}, authored=authored, resume=True)
        self.assertEqual(replay, row)
        evidence = row[fixture.PACKET]
        self.assertEqual((evidence["report_id"], evidence["run_id"]), (report, run))
        return row["route"], sealed, evidence

    def test_rejected_abstention_with_packet_fields_preserves_their_bounded_shapes(self):
        abstention = {"abstained": True, "cause": "low_confidence"}
        marker = "fictional corridor beside the blue bracket"
        authored = {"location_or_asset": marker, "affected": ["fixture group"]}
        for case in (self.thin, self.triage):
            with self.subTest(case=case["id"], packet="honest abstention"):
                _, sealed, evidence = self.saved(case, abstention, authored=authored)
                self.assertEqual(sealed["cause"], "low_confidence")
                self.assertEqual(evidence["status"], "abstained")
                self.assertNotIn("fields", evidence)
            for location, fact in ((None, {"kind": "null"}),
                                   (marker, {"kind": "string", "equals_authored": True})):
                packet = dict(abstention, location_or_asset=location)
                with self.subTest(case=case["id"], location=fact):
                    _, sealed, evidence = self.saved(case, packet, authored=authored)
                    self.assertEqual((sealed["cause"], evidence["status"]), ("invalid_output", "rejected"))
                    self.assertNotIn(marker, json.dumps(evidence))
                    self.assertEqual(evidence.get("fields"), {
                        "location_or_asset": fact, "affected": {"kind": "omitted"},
                        fixture.SOURCE: {"kind": "omitted"},
                    })

    def test_authored_empty_packet_lists_distinguish_absent_equal_and_unequal_on_both_routes(self):
        names = ("affected", "submitted_proof", "duplicate_links", "policy_flags", "proof_trail_from_intake")
        authored = {name: [] for name in names}
        for case, route in ((self.thin, "continue"), (self.triage, "triage_review")):
            # These are existing fields of U7PacketDraft. Check the case under the corpus's
            # native loader rules before testing it through the tranche.
            declarations = {**case["expect_model"].get("u7", {}), **authored}
            candidate = dict(case, expect_model=dict(case["expect_model"], u7=declarations))
            fixture.tranche._HARNESS.validate(candidate)
            for supplied, expected in (
                (None, {"kind": "omitted"}),
                ([], {"kind": "array", "equals_authored": True}),
                (["fixture A"], {"kind": "array", "equals_authored": False}),
            ):
                packet = {} if supplied is None else dict.fromkeys(names, supplied)
                with self.subTest(route=route, expected=expected):
                    observed_route, sealed, evidence = self.saved(
                        candidate, packet, omit=names, authored=declarations,
                    )
                    self.assertEqual(observed_route, route)
                    self.assertFalse(sealed.get("abstained", False))
                    self.assertEqual(evidence["status"], "accepted")
                    self.assertNotIn("fixture A", json.dumps(evidence))
                    self.assertEqual({name: evidence["fields"].get(name) for name in names},
                                     dict.fromkeys(names, expected))
