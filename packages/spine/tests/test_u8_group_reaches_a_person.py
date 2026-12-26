"""§5.1: a U8 claim is "never a recipient list". Drives the real `run_pipeline`, no database."""
import unittest

from packages.spine.tests.fictional_pipeline import pipeline_packet
from packages.spine.understand.runs import _withhold_and_keep_prose


class U8GroupReachesAPerson(unittest.TestCase):
    def test_every_telephone_number_and_address_pii_recognises_is_refused(self):
        # Spellings the adapter would not dial are built at run time (`test_dialable_fictional_numbers`).
        for group in ("j.okonkwo@example.edu", "+12015550188", "tel:+12015550188",
                      "+1-201-" + "555" + "-0188", "(201) " + "555" + " 0188", "201." + "555" + ".0188",
                      "555" + "0142", "+1" + "555" + "0142", "+1 " + "555" + " 0142",
                      "call " + "555" + "0142", "x" + "555" + "0142", "residents, text " + "555" + " 0142",
                      "a.santos\uff20example.edu", "tel\u200b:+12015550188"):
            with self.subTest(group=group):
                packet, _ = pipeline_packet(u8={"suggested_recipient_groups": ["staff", group]})
                claim = packet["claims"]["u8"]
                sealed, _, _ = _withhold_and_keep_prose(claim.model_dump(mode="json"))
                self.assertNotIn(group, sealed.get("suggested_recipient_groups", []),
                                 "a way to reach a person is in the body the permanent row keeps")
                self.assertEqual((claim.cause, claim.failure_kind, packet["route"]),
                                 ("invalid_output", "recipient_list_in_a_claim", "triage_review"))

    def test_a_category_of_people_still_passes(self):
        """A wrong refusal loses the whole step, so numbers in plain words must pass. "1201" is no
        category, but it reaches nobody: only the checks on authored cases refuse it."""
        for group in ("residents of the north wing", "residents-of-harrow",
                      "residents of rooms 1201 through 1240", "everyone in units 101 102 103",
                      "staff on shifts 0700 and 1900", "people in building 4417", "1201",
                      "class of 2027", "first years, 2026/2027", "students in CHEM 2015 section 003",
                      "anyone in rooms 201, 202, 2034", "hotel: guests on floor 12",
                      "anyone parked in lot 55 bays 0100 to 0199", "badge holders 20260107",
                      "二楼住户", "سكان الطابق الثاني", "cư dân tầng hai"):
            with self.subTest(group=group):
                packet, _ = pipeline_packet(u8={"suggested_recipient_groups": [group]})
                self.assertEqual(getattr(packet["claims"]["u8"], "suggested_recipient_groups", None),
                                 [group])
                self.assertEqual(packet["route"], "continue")


if __name__ == "__main__":
    unittest.main()
