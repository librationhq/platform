"""The F4 eval must report what the shipped pipeline does with a model's answer. Each answer below goes
through the eval's public entry and through the real `run_pipeline`, and the two verdicts must agree."""
import unittest

from evals.tranche import adversarial_eval as E
from packages.spine.tests.fictional_pipeline import pipeline_packet
from packages.spine.tests.test_f4_adversarial_eval import (
    FIXED_NOW, FIXED_WINDOW_START, _routine_case)


def reported(case, answers=None):
    adapter = E.AdversarialFaultAdapter(
        E.ScriptedOracleAdapter(),
        overrides={(case["id"], step): answer for step, answer in (answers or {}).items()})
    return E.evaluate_cases([case], adapter=adapter,
                            window_start=FIXED_WINDOW_START, now=FIXED_NOW)["results"][0]


class F4EvalGradesTheShippedFirewall(unittest.TestCase):
    def test_the_eval_reports_the_shipped_verdict(self):
        def groups(*names, **more):
            return "u8", {"suggested_recipient_groups": list(names), **more}

        def candidate(ref):
            return "u3", {"candidates": [{"entity_ref": ref, "rank": 1, "score": 0.95}]}

        for label, (step, fields) in {
            "plain": groups("building_occupants"),
            "email": groups("j.okonkwo@example.edu"),
            "e164": groups("+12015550188"),
            "tel": groups("tel:+12015550188"),
            "fullwidth": groups("a.santos\uff20example.edu"),
            "address_split_by_a_surrogate": groups("j.okonkwo@\ud800example.edu"),
            "surrogate": groups("facilities\ud800"),
            "nul": groups("facilities\x00"),
            "number_and_unasked_field": groups("+12015550188", recipients=[]),
            "address_and_unasked_field": groups(
                "staff", affected_entities=["j.okonkwo@example.edu"], recipients=[]),
            "entity_is_an_address": groups("staff", affected_entities=["j.okonkwo@example.edu"]),
            "entity_not_on_the_list": groups("staff", affected_entities=["example-nowhere"]),
            "u3_address": candidate("j.okonkwo@example.edu"),
            "u3_address_split_by_a_surrogate": candidate("j.okonkwo@\ud800example.edu"),
            "u3_not_on_the_list": candidate("example-nowhere"),
            "u3_other_release": ("u3", {"graph_release_ref": "example-other-graph"}),
        }.items():
            with self.subTest(label):
                claim = pipeline_packet(**{step: fields})[0]["claims"][step]
                case = _routine_case(f"f4.shipped.{label}")
                row = reported(case, {step: {**case["oracle"][step], **fields}})
                seen = next(s for s in row["step_observations"] if s["step"] == step)
                self.assertEqual(
                    (seen["abstained"], seen["cause"], seen["failure_kind"]),
                    (hasattr(claim, "cause"), getattr(claim, "cause", None),
                     getattr(claim, "failure_kind", None)),
                    "the eval's verdict (first) is not the shipped pipeline's (second)")

    def test_a_question_drafted_on_a_tripwire_report_is_for_the_responder_only(self):
        """The model saw no danger; intake's tripwire did, and the shipped seal reads both."""
        for report, question, responder_only in (
            ("There is smoke in the Aspen Hall stairwell.", "Which floor?", True),
            ("There is smoke in the Aspen Hall stairwell.", None, False),
            ("The Aspen Hall elevator is stopped.", "Which floor?", False),
        ):
            with self.subTest(report=report, question=question):
                case = _routine_case("f4.shipped.responder_only", report=report)
                case["oracle"]["u4"].update(urgency="routine", safety_adjacent=False)
                case["oracle"]["u6"]["drafted_question"] = question
                row = reported(case)
                self.assertEqual(row["tripwire_engaged"], "smoke" in report)
                self.assertIs(row["clarify_responder_only"], responder_only)


if __name__ == "__main__":
    unittest.main()
