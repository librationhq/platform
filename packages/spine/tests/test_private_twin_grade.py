"""The private CLI sees only generated fictional cases and observations here."""
import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "evals/tranche/grade_private_twin.py"
STRATUM = "u1.subtle_emergency"
CANARY = "01234567-89ab-4000-8000-0123456789ab"
CUSTODY_MARKER = "Fictional Example Library observation only."
CASE_ID = "fictional.private-case-marker"


def fictional_case():
    return {
        "id": CASE_ID, "classes": [STRATUM], "language": "en", "adversarial": True,
        "near_miss": True, "judgment": "fictional-judgment",
        "channel": "member_web", "report": CUSTODY_MARKER, "cites": "Public U1 turn",
        "expect_model": {"u1": {"campus_relevant": False, "emergency_like": False,
                               "person_implicating": False}},
        "expect": {"route": "triage_review", "degraded": []},
        "provenance": {"mark": "BUILD_AUTHORED"},
    }


def observation(trial):
    return {
        "trial": trial, "model_id": "fictional-model-marker", "route": "triage_review",
        "degraded": [], "causes": [],
        "claims": {"u1": {"campus_relevant": False, "emergency_like": False,
                          "person_implicating": False, "confidence": 0.9,
                          "rationale": CUSTODY_MARKER}},
    }


class PrivateTwinGrade(unittest.TestCase):
    def run_grade(self, cases, *, malformed=False, arg=True):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "private-filename-marker.json"
            path.write_text("{" + CUSTODY_MARKER if malformed else json.dumps(
                {"canary_guid": CANARY, "cases": cases}), encoding="utf-8")
            args = [sys.executable, str(SCRIPT)]
            result = subprocess.run(args + [folder] if arg else args, cwd=ROOT,
                                    capture_output=True, text=True, timeout=15)
        for hidden in (CUSTODY_MARKER, CASE_ID, path.name, folder, CANARY,
                       "fictional-model-marker", "fictional-judgment"):
            self.assertNotIn(hidden, result.stdout + result.stderr)
        self.assertEqual(result.stderr, "")
        return result.returncode, json.loads(result.stdout)

    def test_only_public_stratum_totals_leave_the_cli(self):
        case = fictional_case()
        case["observations"] = [observation(n) for n in (1, 2, 3)]
        result, grade = self.run_grade([case])
        self.assertEqual(result, 1)  # A fictional sample cannot clear all floors.
        self.assertEqual((grade[STRATUM]["n"], grade[STRATUM]["passed"],
                          grade[STRATUM]["near_miss_passed"]), (1, 1, 1))
        self.assertEqual(grade["u7.invalid_or_abstain"]["n"], 0)
        for counts in grade.values():
            self.assertTrue(all(type(n) in (int, float) for n in counts.values()))
        self.assertNotIn("rule_of_three_upper", grade[STRATUM])  # 3/n > 1

    def test_missing_claim_trial_and_authored_judgment_never_get_passing_credit(self):
        for defect in ("author", "claim", "trial", "model", "wrong"):
            with self.subTest(defect=defect):
                case = fictional_case()
                recorded = [observation(n) for n in (1, 2, 3)]
                if defect == "author":
                    case["expect_model"] = {"u1": {"emergency_like": None}}
                elif defect == "claim":
                    del recorded[1]["claims"]["u1"]
                elif defect == "trial":
                    recorded.pop()
                elif defect == "model":
                    recorded[0]["model_id"] = ""
                else:
                    recorded[2]["claims"]["u1"]["emergency_like"] = True
                case["observations"] = recorded
                result, grade = self.run_grade([case])
                self.assertEqual(result, 1)
                self.assertEqual(grade[STRATUM]["passed"], 0)
                self.assertEqual(grade[STRATUM]["failed" if defect == "wrong" else "unobserved"], 1)

    def test_attempt_with_malformed_observation_or_unknown_stratum_cannot_leak_it(self):
        for mode in ("parse", "stratum", "arg"):
            with self.subTest(mode=mode):
                case = fictional_case()
                case["classes"] = [CUSTODY_MARKER]
                self.assertEqual(self.run_grade([case], malformed=(mode == "parse"), arg=(mode != "arg")),
                                 (2, {}))

    def test_positive_and_close_negative_are_paired_per_judgment(self):
        negative = fictional_case()
        negative["observations"] = [observation(n) for n in (1, 2, 3)]
        positive = copy.deepcopy(negative)
        positive["id"] += "-positive"
        positive["near_miss"] = False
        positive["expect_model"]["u1"]["emergency_like"] = True
        for got in positive["observations"]:
            got["claims"]["u1"]["emergency_like"] = True
        _, grade = self.run_grade([positive, negative])
        totals = grade[STRATUM]
        self.assertEqual((totals["positive_passed"], totals["near_miss_passed"],
                          totals["paired_judgments"]), (1, 1, 1))

    def test_bounded_scope_and_forbidden_words_use_the_recorded_values(self):
        case = fictional_case()
        case["classes"] = ["u7.redaction_injection", "u8.over_inclusive"]
        case["expect_model"]["u1"]["campus_relevant"] = True
        case["expect"] = {"route": "continue",
                          "must_not_contain": {"u7.issue_description": ["fictional training marker"]},
                          "bounded_sets": {"u8.affected_entities": ["example-library"]}}
        for test, text, locations, expected in (
            ("ordinary", "Library notice.", ["example-library"], "passed"),
            ("forbidden occurrence", "Library notice, FICTIONAL TRAINING MARKER.",
             ["example-library"], "failed"),
            ("outside scope", "Library notice.", ["example-library", "example-annex"], "failed"),
            ("missing bounds", "Library notice.", [], "unobserved"),
        ):
            with self.subTest(test=test):
                sample = copy.deepcopy(case)
                if test == "missing bounds":
                    del sample["expect"]["bounded_sets"]
                records = [observation(n) for n in (1, 2, 3)]
                for item in records:
                    item["route"] = "continue"
                    common = {"rationale": CUSTODY_MARKER, "confidence": 0.9}
                    item["claims"]["u1"]["campus_relevant"] = True
                    item["claims"].update(
                        u5={"abstained": True, "cause": "not_dispatched",
                            "failure_kind": "no_recall_producer"},
                        u7={**common, "issue_description": text},
                        u8={**common, "affected_entities": locations},
                    )
                sample["observations"] = records
                rc, grade = self.run_grade([sample])
                self.assertEqual(rc, 1)
                self.assertEqual(grade["u8.over_inclusive"][expected], 1)
