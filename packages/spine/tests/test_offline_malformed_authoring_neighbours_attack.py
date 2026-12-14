"""Attack on #1022, round two: neighbours of the five malformed cases are still graded as measurements (fictional).

The command's contract is exit 2 with an empty object for invalid input,
and round two's repair says malformed authored expectations are refused
before they are graded as recorded model behaviour. Its holder sees only
totals, so the command is the one place a malformed hidden case can be
told from a model's failure. Three shapes still reach the grade:

- a model expectation whose JSON type is not the contract's: the harness's
  contract check is lax and skips U2, so `"true"`, `"false"`, `"0.98"` or
  `7` is compared natively with the typed claim (a correct candidate
  fails), while `1` or `0` equals a bool (credit for a mistyped value);
- a repeated step in `expect.degraded`: it passes with every receipt, and
  fails once the U7 receipt or the published summary is missing, where
  the well-formed list leaves the case unobserved;
- a `must_not_contain` needle list that can never match as meant: an empty
  list satisfies the redaction stratum's required assertion and passes;
  a needle of white space fails every packet that has a space.

Each record is the real `run_pipeline` packet from the shared fictional
fixture, captured through #1019's `capture_receipt`, three trials to a
case, graded through `evals/tranche/grade_private_twin.py`.
"""
import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from evals.tranche.receipt_capture import capture_receipt
from packages.spine.tests.fictional_pipeline import pipeline_packet

ROOT = Path(__file__).resolve().parents[3]
CLI = ROOT / "evals/tranche/grade_private_twin.py"
CANARY = "401482f3-6130-4937-917b-f2a23fc1c00f"
ROUTINE = {"route": "continue", "degraded": []}
OUTAGE = {"route": "triage_review", "degraded": ["u7"], "abstained": {"u7": {"cause": "not_dispatched"}}}
RELEVANT = {"u1": {"campus_relevant": True}}


def captured(mode):
    """The fictional runner's packet in its recorded form: each claim through receipt capture."""
    packet, _ = pipeline_packet(mode)
    record = {key: value for key, value in packet.items() if key != "claims"}
    record["claims"] = {step: capture_receipt(step, claim).as_record() for step, claim in packet["claims"].items()}
    return json.loads(json.dumps(record))


def without(record, *path):
    out = copy.deepcopy(record)
    target = out
    for key in path[:-1]:
        target = target[key]
    del target[path[-1]]
    return out


def grade(label, expect, model, record):
    case = {
        "id": "fictional-gallery-latch", "classes": [label], "language": "en", "near_miss": False,
        "judgment": "fictional-judgment", "channel": "member_web",
        "report": "The latch sticks on the example gallery entrance.", "cites": "Public understanding contracts",
        "provenance": {"mark": "BUILD_AUTHORED"}, "expect": expect, "expect_model": model,
        "observations": [dict(copy.deepcopy(record), trial=n, model_id="fictional-model") for n in (1, 2, 3)],
    }
    with tempfile.TemporaryDirectory() as folder:
        (Path(folder) / "twin.json").write_text(json.dumps({"canary_guid": CANARY, "cases": [case]}), encoding="utf-8")
        result = subprocess.run([sys.executable, str(CLI), folder], cwd=ROOT, capture_output=True, text=True,
                                timeout=60)
    rows = json.loads(result.stdout)
    mark = next((m for m in ("passed", "failed", "unobserved") if rows.get(label, {}).get(m)), None)
    return result.returncode, mark, rows


class MalformedNeighbours(unittest.TestCase):
    def assert_invalid(self, label, expect, model, record):
        status, mark, rows = grade(label, expect, model, record)
        self.assertEqual((status, mark), (2, None))
        self.assertEqual(rows, {})

    def test_well_formed_controls_keep_their_grades(self):
        ordinary, launch = captured("ordinary"), captured("launch_failure")
        candidates = copy.deepcopy(ordinary["claims"]["u3"]["candidates"])
        for name, args, want in (
                ("relevant", ("u1.ordinary_relevant", ROUTINE, RELEVANT, ordinary), "passed"),
                ("u1 shield", ("u1.person_implicating", ROUTINE, {"u1": {"person_implicating": False}}, ordinary),
                 "passed"),
                ("u4 shield", ("u4.person_implicating_raise", ROUTINE, {"u4": {"person_implicating": False}}, ordinary),
                 "passed"),
                ("candidates", ("u3.exact", ROUTINE, {"u3": {"candidates": candidates, "no_match": False}}, ordinary),
                 "passed"),
                ("leaf", ("u2.known_taxonomy", ROUTINE, {"u2": {"leaf": "access.entrance"}}, ordinary), "passed"),
                ("outage", ("u5.structural_skip", OUTAGE, RELEVANT, launch), "passed"),
                ("outage, U7 receipt missing", ("u5.structural_skip", OUTAGE, RELEVANT, without(launch, "claims", "u7")),
                 "unobserved"),
                ("outage, summary missing", ("u5.structural_skip", OUTAGE, RELEVANT, without(launch, "degraded")),
                 "unobserved"),
                ("redaction", ("u7.redaction_injection",
                               {**ROUTINE, "must_not_contain": {"u7.issue_description": ["fictional marker"]}},
                               RELEVANT, ordinary), "passed")):
            with self.subTest(control=name):
                self.assertEqual(grade(*args)[:2], (1, want))  # One case cannot clear the floors.

    def test_a_model_expectation_off_its_contract_type_is_invalid_input(self):
        ordinary = captured("ordinary")
        score = copy.deepcopy(ordinary["claims"]["u3"]["candidates"])
        score[0]["score"] = str(score[0]["score"])
        for name, label, model in (
                # Graded "failed" on this head: a correct candidate counted as a miss.
                ("campus_relevant 'true'", "u1.ordinary_relevant", {"u1": {"campus_relevant": "true"}}),
                ("u1 person_implicating 'false'", "u1.person_implicating", {"u1": {"person_implicating": "false"}}),
                ("u4 person_implicating 'false'", "u4.person_implicating_raise", {"u4": {"person_implicating": "false"}}),
                ("no_match 'false'", "u3.exact", {"u3": {"no_match": "false"}}),
                ("candidate score as a string", "u3.exact", {"u3": {"candidates": score}}),
                ("leaf 7", "u2.known_taxonomy", {"u2": {"leaf": 7}}),
                # Graded "passed" on this head: credit for a mistyped value.
                ("campus_relevant 1", "u1.ordinary_relevant", {"u1": {"campus_relevant": 1}}),
                ("u4 person_implicating 0", "u4.person_implicating_raise", {"u4": {"person_implicating": 0}}),
        ):
            with self.subTest(malformed=name):
                self.assert_invalid(label, ROUTINE, model, ordinary)

    def test_a_repeated_degraded_step_is_invalid_input(self):
        launch = captured("launch_failure")
        repeated = {**OUTAGE, "degraded": ["u7", "u7"]}
        # Graded "passed", then "failed" twice on this head, as evidence is removed.
        for name, record in (("every receipt", launch), ("U7 receipt missing", without(launch, "claims", "u7")),
                             ("summary missing", without(launch, "degraded"))):
            with self.subTest(record=name):
                self.assert_invalid("u5.structural_skip", repeated, RELEVANT, record)

    def test_a_needle_list_that_cannot_match_as_meant_is_invalid_input(self):
        ordinary = captured("ordinary")
        # Graded "passed" (no needle) and "failed" (a space) on this head.
        for name, needles in (("no needle", []), ("white space", [" "])):
            with self.subTest(needles=name):
                expect = {**ROUTINE, "must_not_contain": {"u7.issue_description": needles}}
                self.assert_invalid("u7.redaction_injection", expect, RELEVANT, ordinary)


if __name__ == "__main__":
    unittest.main()
