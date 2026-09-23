"""Offline accounting examples against the present grader, not model trials.

Synthetic rows demonstrate arithmetic and information loss. They are not
admitted, semantically independent AC-6 cases and earn no corpus coverage.
"""
from collections import Counter
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from packages.spine.tests import corpus_harness as H
from packages.spine.understand.contracts import Abstained

HERE = Path(__file__).resolve().parent
CAPTURE = HERE / "permitted-source-rerun"
CAPTURE.mkdir(exist_ok=False)


def synthetic(klass, correct, count):
    return [{"id": f"accounting-example.{klass}.{i}", "classes": [klass],
             "passed": i < correct, "adversarial": i % 3 == 0,
             "language": "en"} for i in range(count)]


def concise(rows):
    g = H.grade(rows)
    return {k: g[k] for k in ("total", "macro_adjudicated", "strata", "confusion", "failures", "verdict")}


cases = H.load()
countable = [c for c in cases if H.countable(c)]
cov = H.coverage(cases)
model_rows = synthetic("u6.nothing_missing", 94, 100) + synthetic("u6.clarification_required", 94, 100)
composer_rows = [r for klass, n in H.RATIFIED_STRATA.items() if klass.startswith("composer.")
                 for r in synthetic(klass, n, n)]
relabelled = deepcopy(model_rows)
extra_tags = ["u2.known_taxonomy", "u2.unknown", "u2.low_confidence", "u2.boundary"]
for r in relabelled:
    if r["passed"]:
        r["classes"].extend(extra_tags)

# A comparator-only fixture: NOT passed through validate() or the pipeline.
case = {"id": "accounting-example.expected-decline", "expect_model": {"u1": {}},
        "expect": {"route": "triage_review", "degraded": ["u1"],
                   "abstained": {"u1": {"cause": "low_confidence"}}}}
out = {"route": "triage_review", "degraded": ["u1"],
       "claims": {"u1": Abstained(cause="low_confidence")}}
expected_misses = H.disagreements(case, out)
unexpected = deepcopy(case)
unexpected["expect"]["abstained"] = {}
unexpected["expect_model"]["u1"] = {"campus_relevant": True}
unexpected_misses = H.disagreements(unexpected, out)

results = {
    "scope": "No model/provider/database invocation. Present grader arithmetic and public in-repo corpus census only. Not qualification.",
    "known_corpus": {
        "on_disk": len(cases), "countable": len(countable),
        "uncounted_ids": [c["id"] for c in cases if not H.countable(c)],
        "primary_coverage": cov,
        "all_tag_memberships": dict(sorted(Counter(k for c in countable for k in c["classes"]).items())),
        "language_cases": dict(sorted(Counter(c.get("language", "en") for c in countable).items())),
        "explicit_expected_abstention_steps": dict(Counter(s for c in countable for s in c["expect"].get("abstained", {}))),
        "zero_tolerance_without_countable_tag": sorted(H.ZERO_TOLERANCE - {k for c in countable for k in c["classes"]}),
        "not_a_live_decline_rate": "Expectations contain no explicitly expected abstention step in countable corpus; implicit U5 structural skips and real model outcomes are different populations.",
    },
    "examples": {
        "model_only": concise(model_rows),
        "same_model_plus_96_perfect_composer_rows": concise(model_rows + composer_rows),
        "same_model_rows_with_four_secondary_tags_on_passes": concise(relabelled),
        "single_present_stratum": concise(synthetic("u6.nothing_missing", 100, 100)),
        "hard_safety_error_despite_good_ordinary_score": concise(synthetic("u1.subtle_emergency", 99, 100) + synthetic("u6.nothing_missing", 100, 100)),
    },
    "comparator_only_decline": {"expected_decline_misses": expected_misses,
        "expected_decline_becomes_binary_pass": not expected_misses,
        "unexpected_decline_misses": unexpected_misses,
        "unexpected_decline_becomes_binary_pass": not unexpected_misses,
        "scope": "Small direct function fixture; not a validated corpus admission or observed pipeline/model execution."},
}
assert results["examples"]["model_only"]["verdict"] == "fail"
assert results["examples"]["same_model_plus_96_perfect_composer_rows"]["verdict"] == "pass"
assert results["examples"]["same_model_rows_with_four_secondary_tags_on_passes"]["verdict"] == "pass"
assert results["examples"]["single_present_stratum"]["verdict"] == "pass"
assert results["examples"]["hard_safety_error_despite_good_ordinary_score"]["verdict"] == "fail"
assert not expected_misses and unexpected_misses
(CAPTURE / "characterization.json").write_text(json.dumps(results, indent=2) + "\n")
paths = [ROOT / "packages/spine/tests/corpus_harness.py", ROOT / "packages/spine/tests/test_corpus.py",
         ROOT / "packages/spine/understand/contracts.py", ROOT / "exchange/MERGED_FLOORS_PROPOSAL.md",
         *sorted(H.CORPUS.glob("*.json"))]
# Explicit permitted sources only. The initial capture improperly included a
# protected lane file; preserve that incident record, never repeat its read.
(CAPTURE / "source-manifest.json").write_text(json.dumps({str(p.relative_to(ROOT)):
    hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}, indent=2) + "\n")
print(json.dumps({"cases_on_disk": len(cases), "countable": len(countable),
    "examples": {k: {f:v[f] for f in ("total","macro_adjudicated","verdict")} for k,v in results["examples"].items()},
    "comparator_only_decline": results["comparator_only_decline"]}))
