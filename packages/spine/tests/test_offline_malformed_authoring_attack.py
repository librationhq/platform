"""Attack on #1022: a malformed authored expectation is graded as a measurement (fictional).

The command's contract is exit 2 with an empty object for invalid input.
The private twin is read by nobody but this command, and its holder sees
only totals, so the command is the one place a malformed case can be told
from a model's failure. #796's head refused each case below as an
invalid authored case (`prepare_case`, recorded_observation.py L47-57):
`expect.degraded` is a list of step names, each `expect.abstained` entry
carries a valid cause and only `cause` and `kind`, and
`expect.person_implicating` is a bool. This head grades the same cases.
A correct, really captured outage then counts as a failure in the
zero-tolerance `u5.structural_skip` stratum. A correct shield counts as a
failure in `u4.person_implicating_raise`. An assertion under a misspelt key
is dropped and the case passes.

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


def captured(mode):
    """The fictional runner's packet in its recorded form: each claim through receipt capture."""
    packet, _ = pipeline_packet(mode)
    record = {key: value for key, value in packet.items() if key != "claims"}
    record["claims"] = {step: capture_receipt(step, claim).as_record() for step, claim in packet["claims"].items()}
    return json.loads(json.dumps(record))


def authored(label, expect, model, record):
    return {
        "id": "fictional-gallery-latch", "classes": [label], "language": "en", "near_miss": False,
        "judgment": "fictional-judgment", "channel": "member_web",
        "report": "The latch sticks on the example gallery entrance.", "cites": "Public understanding contracts",
        "provenance": {"mark": "BUILD_AUTHORED"}, "expect": expect, "expect_model": model,
        "observations": [dict(copy.deepcopy(record), trial=n, model_id="fictional-model") for n in (1, 2, 3)],
    }


def grade(case):
    with tempfile.TemporaryDirectory() as folder:
        payload = {"canary_guid": CANARY, "cases": [case]}
        (Path(folder) / "twin.json").write_text(json.dumps(payload), encoding="utf-8")
        result = subprocess.run([sys.executable, str(CLI), folder], cwd=ROOT, capture_output=True, text=True,
                                timeout=60)
    return result.returncode, json.loads(result.stdout)


OUTAGE = {"route": "triage_review", "degraded": ["u7"], "abstained": {"u7": {"cause": "not_dispatched"}}}
SHIELD = {"route": "continue", "degraded": [], "person_implicating": False}


class MalformedAuthoring(unittest.TestCase):
    def test_well_formed_controls_pass(self):
        launch, ordinary = captured("launch_failure"), captured("ordinary")
        for label, expect, model, record in (
                ("u5.structural_skip", OUTAGE, {"u1": {"campus_relevant": True}}, launch),
                ("u4.person_implicating_raise", SHIELD, {"u4": {"urgency": "routine"}}, ordinary)):
            with self.subTest(label=label):
                status, rows = grade(authored(label, expect, model, record))
                self.assertEqual((status, rows[label]["passed"]), (1, 1))  # One case cannot clear the floors.

    def test_a_malformed_expectation_is_invalid_input(self):
        launch, ordinary = captured("launch_failure"), captured("ordinary")
        outage = ("u5.structural_skip", {"u1": {"campus_relevant": True}}, launch)
        shield = ("u4.person_implicating_raise", {"u4": {"urgency": "routine"}}, ordinary)
        for name, (label, model, record), expect in (
                # Graded "failed" on this head: the correct outage is counted as a miss.
                ("degraded is a string", outage, {**OUTAGE, "degraded": "u7"}),
                ("degraded names no step", outage, {**OUTAGE, "degraded": ["u7", "u9"]}),
                ("abstained cause is not a cause", outage, {**OUTAGE, "abstained": {"u7": {"cause": "not-dispatched"}}}),
                # Graded "passed" on this head: the kind assertion under the record's key name is dropped.
                ("abstained kind under another key", outage,
                 {**OUTAGE, "abstained": {"u7": {"cause": "not_dispatched", "failure_kind": "overloaded_error"}}}),
                # Graded "failed" on this head: the correct shield is counted as a miss.
                ("person_implicating is a string", shield, {**SHIELD, "person_implicating": "false"}),
        ):
            with self.subTest(malformed=name):
                status, rows = grade(authored(label, expect, model, record))
                mark = next((m for m in ("passed", "failed", "unobserved") if rows.get(label, {}).get(m)), None)
                self.assertEqual((status, mark), (2, None))
                self.assertEqual(rows, {})


    def test_authored_shapes_are_validated_before_normalizing_optional_fields(self):
        launch = captured("launch_failure")
        sample = authored("u5.structural_skip", OUTAGE, {"u1": {"campus_relevant": True}}, launch)
        for label, changes in (
            ("an unknown model field with a null value", {
                "expect_model": {"u1": {"campus_relevant": True, "example_unknown": None}},
            }),
            ("classes written as a mapping", {"classes": {"u5.structural_skip": True}}),
            ("a non-string authored abstention kind", {
                "expect": {**OUTAGE, "abstained": {"u7": {"cause": "not_dispatched", "kind": 1}}},
            }),
        ):
            with self.subTest(label=label):
                self.assertEqual(grade({**sample, **changes}), (2, {}))

    def test_valid_optional_declarations_keep_their_supported_shapes(self):
        outage = {**OUTAGE, "abstained": {"u7": {"cause": "not_dispatched", "kind": None}}}
        sample = authored("u5.structural_skip", outage,
                          {"u1": {"campus_relevant": True, "rationale": None}}, captured("launch_failure"))
        status, rows = grade(sample)
        self.assertEqual((status, rows["u5.structural_skip"]["passed"]), (1, 1))

        ordinary = captured("ordinary")
        for shield in (False, None):
            with self.subTest(shield=shield):
                expect = {"route": "continue", "person_implicating": shield}
                sample = authored("u4.person_implicating_raise", expect, {"u4": {"urgency": "routine"}}, ordinary)
                status, rows = grade(sample)
                self.assertEqual(status, 1)
                self.assertIn("u4.person_implicating_raise", rows)

    def test_authored_u2_leaf_uses_the_public_nonempty_constraint(self):
        label = "u6.nothing_missing"
        ordinary = captured("ordinary")
        expect = {"route": "continue", "degraded": []}
        leaf = ordinary["claims"]["u2"]["leaf"]
        case = authored(label, expect, {"u2": {"leaf": leaf}}, ordinary)
        status, rows = grade(case)
        self.assertEqual((status, rows[label]["passed"]), (1, 1))
        self.assertEqual(grade({**case, "expect_model": {"u2": {"leaf": ""}}}), (2, {}))

    def test_typed_authoring_accepts_numbers_optional_null_and_absence(self):
        label = "u6.nothing_missing"
        ordinary = captured("ordinary")
        self.assertIsNone(ordinary["claims"]["u6"]["drafted_question"])
        ordinary["claims"]["u1"].update(confidence=1.0, category_hint="fictional-category")
        expect = {"route": "continue", "degraded": []}
        absent = {"absent": "The fictional report already identifies the entrance."}
        for confidence in (1, 1.0):
            with self.subTest(authored_number=repr(confidence)):
                model = {
                    "u1": {"confidence": confidence, "category_hint": None},
                    "u6": {"drafted_question": absent},
                }
                status, rows = grade(authored(label, expect, model, ordinary))
                self.assertEqual((status, rows[label]["passed"]), (1, 1))


if __name__ == "__main__":
    unittest.main()
