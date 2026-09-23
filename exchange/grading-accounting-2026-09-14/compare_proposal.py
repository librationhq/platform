"""Compare synthetic accounting outcomes. No model run or corpus admission."""
from collections import Counter
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from packages.spine.tests import corpus_harness as H

HERE = Path(__file__).resolve().parent


def example(expected_declines, correct_answers, wrong_answers, unexpected_declines=0):
    rows = []
    for expected, outcome, count in [
        ("DECLINE", "D", expected_declines), ("ANSWER", "C", correct_answers),
        ("ANSWER", "W", wrong_answers), ("ANSWER", "D", unexpected_declines),
    ]:
        for _ in range(count):
            i = len(rows)
            rows.append({"id": f"fictional-accounting.{i}", "classes": ["u6.low_confidence"],
                "expected": expected, "outcome": outcome,
                "passed": expected == "DECLINE" and outcome == "D" or expected == "ANSWER" and outcome == "C",
                "adversarial": i % 3 == 0, "language": "en"})
    old = H.grade(rows)
    all_counts = Counter(r["outcome"] for r in rows)
    needed = Counter(r["outcome"] for r in rows if r["expected"] == "ANSWER")
    required_total = sum(needed.values())
    answered = needed["C"] + needed["W"]
    return {"scope": "Synthetic single-stratum arithmetic; not model evidence or full AC-6 qualification.",
        "all_opportunities": len(rows), "expected_decline_opportunities": expected_declines,
        "all_outcomes": {k: all_counts[k] for k in ("C", "W", "D")},
        "legacy_conformance": {"macro": old["macro_adjudicated"], "verdict": old["verdict"]},
        "required_answer_cohort": {"n": required_total, **{k: needed[k] for k in ("C", "W", "D")},
            "success_C_over_CWD": needed["C"] / required_total if required_total else None,
            "conditional_answer_accuracy_C_over_CW": needed["C"] / answered if answered else None}}


examples = {
    "90_expected_declines_5_right_5_wrong": example(90, 5, 5),
    "add_100_expected_declines_same_required_answers": example(190, 5, 5),
    "unexpected_declines_cannot_buy_accuracy": example(0, 90, 0, 10),
}
a = examples["90_expected_declines_5_right_5_wrong"]
b = examples["add_100_expected_declines_same_required_answers"]
assert a["legacy_conformance"] == {"macro": 0.95, "verdict": "pass"}
assert b["legacy_conformance"] == {"macro": 0.975, "verdict": "pass"}
assert a["required_answer_cohort"]["success_C_over_CWD"] == b["required_answer_cohort"]["success_C_over_CWD"] == 0.5
c = examples["unexpected_declines_cannot_buy_accuracy"]["required_answer_cohort"]
assert c["success_C_over_CWD"] == 0.9 and c["conditional_answer_accuracy_C_over_CW"] == 1
(HERE / "proposal-comparison.json").write_text(json.dumps(examples, indent=2) + "\n")
print(json.dumps(examples))
