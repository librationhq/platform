"""A model's answer holding text `jsonb` cannot store (a NUL, a lone surrogate) abstains instead of
failing the seal. Drives the real `run_pipeline`, no database; `_pg` beside this file seals for real."""
import json
import unittest

from packages.spine.tests.fictional_pipeline import pipeline_packet
from packages.spine.understand.client import _loads_strict
from packages.spine.understand.runs import _withhold_and_keep_prose, parse_response


def read_off_the_wire(escaped):
    """The provider's own JSON reader keeps both as escapes."""
    return _loads_strict(f'"{escaped}"')


class UnstorableTextInAClaim(unittest.TestCase):
    def test_every_step_that_answers_with_it_abstains(self):
        for escape in (r"\ud800", r"\udc00", r"\u0000"):
            text = read_off_the_wire("staff" + escape)
            for step, fields in {
                "u1": {"category_hint": text},
                "u3": {"candidates": [{"entity_ref": text, "rank": 1, "score": 0.98}]},
                "u4": {"rationale": text},
                "u6": {"drafted_question": text},
                "u7": {"proof_trail_from_intake": ["report:1", text]},
                "u8": {"suggested_recipient_groups": [text]},
            }.items():
                with self.subTest(escape=escape, step=step):
                    packet, _ = pipeline_packet(**{step: fields})
                    claim = packet["claims"][step]
                    kept, _, prose = _withhold_and_keep_prose(claim.model_dump(mode="json"))
                    self.assertNotRegex(json.dumps([kept, prose], ensure_ascii=False),
                                        "[\ud800-\udfff]|\\\\u0000")
                    self.assertEqual((getattr(claim, "cause", None), packet["route"]),
                                     ("invalid_output", "triage_review"))

    def test_a_declination_that_carries_it_is_refused_too(self):
        declined = {"abstained": True, "cause": "low_confidence", "detail": "unsure"}
        self.assertEqual(parse_response("u4", declined).cause, "low_confidence")
        for escape in (r"\ud800", r"\u0000"):
            with self.subTest(escape=escape):
                claim = parse_response("u4", {**declined, "detail": read_off_the_wire(escape)})
                self.assertEqual(claim.cause, "invalid_output")

    def test_text_the_record_can_store_still_passes(self):
        for escaped in (r"staff \ud83d\udd25", r"line one\nline two", r"the literal \\u0000",
                        "سكان الطابق الثاني"):
            with self.subTest(escaped=escaped):
                text = read_off_the_wire(escaped)
                packet, _ = pipeline_packet(u8={"suggested_recipient_groups": [text]})
                self.assertEqual(packet["claims"]["u8"].suggested_recipient_groups, [text])
                self.assertEqual(packet["route"], "continue")


if __name__ == "__main__":
    unittest.main()
