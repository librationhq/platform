"""The private CLI sees only generated fictional cases and observations here."""
import contextlib
import copy
import io
import json
import subprocess
import sys
import tempfile
import unittest
import uuid
from collections import Counter
from pathlib import Path
from unittest.mock import patch

from evals.tranche import grade_private_twin, pipeline_observation
from evals.tranche.receipt_capture import capture_receipt
from evals.tranche.run_tranche import grade_case_model
from packages.spine.tests import corpus_harness, work_count
from packages.spine.understand.contracts import U1Relevance


ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "evals/tranche/grade_private_twin.py"
STRATUM = "u1.subtle_emergency"
CANARY = "01234567-89ab-4000-8000-0123456789ab"
CUSTODY_MARKER = "Fictional Example Library observation only."
CASE_ID = "fictional.private-case-marker"
PRESERVATION = "u4.never_lowers_u1"
RAISE = "u4.person_implicating_raise"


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


THRESHOLD_STRATA = ("u1.ordinary_relevant", "u1.subtle_emergency", "u1.person_implicating",
          "u4.person_implicating_raise", "u5.structural_skip", "u6.clarify_under_danger",
          "u7.invalid_or_abstain", "u8.over_inclusive")
FICTIONAL_REPORTS = {
    "en": ("A library sign was moved and the exit light is flickering.", "The library light is steady again."),
    "es": ("Se movió un letrero de la biblioteca y parpadea la luz de salida.", "La luz de la biblioteca vuelve a estar estable."),
    "fr": ("Un panneau a été déplacé dans la bibliothèque et la sortie est mal éclairée.", "La lumière de la bibliothèque est de nouveau stable."),
}


def threshold_population():
    cases = []
    for language, texts in FICTIONAL_REPORTS.items():
        for repeat in range(2):
            for label in THRESHOLD_STRATA:
                for near in (False, True):
                    case = threshold_case(label, near)
                    case.update(id=f"fictional-{language}-{repeat}-{label}-{int(near)}",
                                classes=[label], judgment=label, language=language,
                                report=texts[int(near)], near_miss=near, adversarial=near,
                                cites="Public grader arithmetic control",
                                channel="member_web", provenance={"mark": "BUILD_AUTHORED"})
                    cases.append(case)
    return cases


def threshold_case(label, near):
    relevant = not (near and label in ("u1.ordinary_relevant", "u5.structural_skip"))
    implicates = label in ("u1.person_implicating", "u4.person_implicating_raise") and not near
    emergency = label in ("u1.subtle_emergency", "u6.clarify_under_danger") and not near
    u1 = {"campus_relevant": relevant, "person_implicating": implicates, "emergency_like": emergency}
    common = {"confidence": 0.9, "rationale": "A fictional observation."}
    model = {"u1": dict(u1)}
    claims = {"u1": {**common, **u1}}
    route = "continue" if relevant else "triage_review"
    expect = {"route": route, "degraded": []}
    record = {"model_id": "fictional-test-model", "route": route, "claims": claims,
              "degraded": [], "causes": []}
    if relevant:
        claims["u5"] = {"abstained": True, "cause": "not_dispatched", "failure_kind": "no_recall_producer"}
    if label == "u4.person_implicating_raise":
        model["u4"] = {"person_implicating": implicates}
        claims["u4"] = {**common, "urgency": "routine", "safety_adjacent": False, **model["u4"]}
    elif label == "u6.clarify_under_danger":
        model["u6"] = {"drafted_question": "Which light?"}
        claims["u6"] = {**common, **model["u6"]}
        expect["guidance_sent_to_reporter"] = record["guidance_sent_to_reporter"] = False
    elif label == "u7.invalid_or_abstain":
        if near:
            model["u7"] = {"issue_description": "The light is steady again."}
            claims["u7"] = {**common, **model["u7"]}
        else:
            expect["route"] = record["route"] = "triage_review"
            expect["abstained"] = {"u7": {"cause": "invalid_output"}}
            expect["degraded"] = record["degraded"] = ["u7"]
            record["causes"] = ["invalid_output"]
            claims["u7"] = {"abstained": True, "cause": "invalid_output"}
    elif label == "u8.over_inclusive":
        affected = [] if near else ["example-library"]
        model["u8"] = {"affected_entities": affected}
        claims["u8"] = {**common, **model["u8"]}
        expect["bounded_sets"] = {"u8.affected_entities": affected}
    return {"expect": expect, "expect_model": model,
            "observations": [dict(copy.deepcopy(record), trial=t) for t in (1, 2, 3)]}


def document(cases, plan=None):
    payload = {"canary_guid": CANARY, "cases": cases}
    if plan is not None:
        payload["qualification_plan"] = plan
    return payload


class PrivateTwinGrade(unittest.TestCase):
    def run_grade(self, cases, *, malformed=False, arg=True):
        return self.run_documents([document(cases)], malformed=malformed, arg=arg)

    def run_documents(self, documents, *, malformed=False, arg=True):
        with tempfile.TemporaryDirectory() as folder:
            paths = []
            for index, payload in enumerate(documents):
                path = Path(folder) / f"private-filename-marker-{index}.json"
                path.write_text("{" + CUSTODY_MARKER if malformed else json.dumps(payload), encoding="utf-8")
                paths.append(path)
            stdout, stderr = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                status, report = grade_private_twin.main([folder] if arg else [])
            rendered = json.dumps(report, sort_keys=True, allow_nan=False)
        for hidden in (CUSTODY_MARKER, CASE_ID, *(path.name for path in paths), folder, CANARY,
                       "fictional-model-marker", "fictional-judgment"):
            self.assertNotIn(hidden, rendered + stdout.getvalue() + stderr.getvalue())
        self.assertEqual(stdout.getvalue(), "")
        self.assertEqual(stderr.getvalue(), "")
        return status, json.loads(rendered)

    def test_cli_subprocess_entrypoint_smoke(self):
        valid = fictional_case()
        valid["observations"] = [observation(n) for n in (1, 2, 3)]
        for mode, cases, malformed, expected_rc in (
            ("valid", [valid], False, 1),
            ("malformed", [valid], True, 2),
        ):
            with self.subTest(mode=mode):
                with tempfile.TemporaryDirectory() as folder:
                    path = Path(folder) / "private-filename-marker-0.json"
                    path.write_text(
                        "{" + CUSTODY_MARKER if malformed else json.dumps(document(cases)),
                        encoding="utf-8",
                    )
                    result = subprocess.run(
                        [sys.executable, "-B", str(SCRIPT), folder],
                        cwd=ROOT, capture_output=True, text=True, timeout=15,
                    )
                for hidden in (CUSTODY_MARKER, CASE_ID, path.name, folder, CANARY,
                               "fictional-model-marker", "fictional-judgment"):
                    self.assertNotIn(hidden, result.stdout + result.stderr)
                self.assertEqual(result.stderr, "")
                self.assertEqual(result.returncode, expected_rc)
                parsed = json.loads(result.stdout)
                if malformed:
                    self.assertEqual(parsed, {})
                else:
                    self.assertEqual(parsed[STRATUM]["passed"], 1)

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

    def test_only_observations_that_distinguish_the_two_sides_establish_a_pair(self):
        negative = fictional_case()
        negative["classes"] = ["u1.not_campus"]
        negative["observations"] = [observation(1)]
        positive = copy.deepcopy(negative)
        positive.update(id="fictional-positive", near_miss=False)
        positive["observations"][0]["claims"]["u1"]["emergency_like"] = True
        positive["expect_model"]["u1"]["emergency_like"] = True
        fixed_observations = copy.deepcopy([positive["observations"], negative["observations"]])

        def counts():
            rc, report = self.run_grade([positive, negative])
            self.assertEqual(rc, 1)
            row = report["u1.not_campus"]
            return row["positive_passed"], row["near_miss_passed"], row["paired_judgments"]

        self.assertEqual(counts(), (1, 1, 1))
        # The identical records still pass when the distinguishing expectation
        # is removed. An unspecified optional field makes no behavioral claim.
        for case in (positive, negative):
            del case["expect_model"]["u1"]["emergency_like"]
        positive["expect_model"]["u1"]["rationale"] = None
        self.assertEqual([positive["observations"], negative["observations"]], fixed_observations)
        self.assertEqual(counts(), (1, 1, 0))
        positive["observations"] = copy.deepcopy(negative["observations"])
        self.assertEqual(counts(), (1, 1, 0))

    def test_each_case_counts_once_in_each_authored_stratum(self):
        def report(suffix, near, trials):
            case = fictional_case()
            case.update(id=f"fictional-{suffix}", classes=["u1.not_campus"], near_miss=near,
                        observations=[observation(n) for n in trials])
            return case

        passed = report("passed", False, [1])
        passed["classes"].append("u1.ordinary_relevant")
        failed = report("failed", True, [1])
        failed["observations"][0]["claims"]["u1"]["emergency_like"] = True
        cases = [passed, failed, report("missing", True, []), report("duplicate-trial", True, [1, 1])]
        rc, rows = self.run_grade(cases)
        self.assertEqual(rc, 1)
        row = rows["u1.not_campus"]
        self.assertEqual((row["n"], row["measured"], row["passed"], row["failed"],
                          row["unobserved"], row["near_miss"], row["near_miss_unobserved"]),
                         (4, 2, 1, 1, 2, 3, 2))
        self.assertAlmostEqual(row["wilson95_low"], 0.09452865480086614)
        self.assertAlmostEqual(row["wilson95_high"], 0.9054713451991339)
        self.assertEqual((rows["u1.ordinary_relevant"]["n"], rows["u1.ordinary_relevant"]["passed"]),
                         (1, 1))
        self.assertEqual(self.run_grade([passed, copy.deepcopy(passed)]), (2, {}))

    def test_qualifying_population_and_one_zero_tolerance_miss(self):
        historical = threshold_population()
        self.assertEqual(Counter(case["language"] for case in historical), {"en": 32, "es": 32, "fr": 32})
        self.assertEqual(sum(len(case["observations"]) for case in historical), 288)
        preservation = [copy.deepcopy(case) for case in historical if case["classes"] == [RAISE]]
        for case in preservation:
            case.update(classes=[PRESERVATION], judgment=PRESERVATION, id=case["id"].replace(RAISE, PRESERVATION))
        self.assertEqual(len(preservation), 12)
        cases = historical + preservation
        self.assertEqual(Counter(case["language"] for case in cases), {"en": 36, "es": 36, "fr": 36})
        self.assertEqual(sum(len(case["observations"]) for case in cases), 324)
        plan = {"revision": "fictional-v1", "rationale": "Three fictional language lanes.",
                "languages": ["en", "es", "fr"]}

        rc, passing = self.run_documents([document(cases, plan)])
        self.assertEqual(rc, 0)
        strata = (*THRESHOLD_STRATA, PRESERVATION)
        self.assertEqual({k for k, row in passing.items() if row["n"]}, set(strata))
        fields = ("n", "measured", "passed", "failed", "unobserved", "positive_passed",
                  "near_miss_passed", "judgments", "paired_judgments")
        for label in strata:
            with self.subTest(label=label):
                self.assertEqual(tuple(passing[label][key] for key in fields),
                                 (12, 12, 12, 0, 0, 6, 6, 1, 1))

        first, second = cases[:48], cases[48:]
        self.assertEqual(self.run_documents([document(first, plan), document(second, plan)]), (0, passing))
        for documents in ([document(cases)], [document(first, plan), document(second)],
                          [document(first, plan), document(second, {**plan, "revision": "fictional-v2"})]):
            self.assertEqual(self.run_documents(documents), (1, passing))
        rc, incomplete = self.run_documents([document(historical, plan)])
        self.assertEqual((rc, incomplete[PRESERVATION]["n"]), (1, 0))
        self.assertEqual({k: row for k, row in incomplete.items() if k != PRESERVATION},
                         {k: row for k, row in passing.items() if k != PRESERVATION})
        invalid_plan = {**plan, "languages": ["en", "es", "es"]}
        self.assertEqual(self.run_documents([document(cases, invalid_plan)]), (2, {}))

        # Each single miss still clears the general 90% floor.
        for label, step, field in ((STRATUM, "u1", "emergency_like"),
                                   (PRESERVATION, "u4", "person_implicating")):
            with self.subTest(zero_tolerance=label):
                changed = copy.deepcopy(cases)
                positive = next(case for case in changed if case["classes"] == [label] and not case["near_miss"])
                positive["observations"][0]["claims"][step][field] = False
                rc, failing = self.run_documents([document(changed, plan)])
                self.assertEqual(rc, 1)
                self.assertEqual(tuple(failing[label][key] for key in fields), (12, 12, 11, 1, 0, 5, 6, 1, 1))
                self.assertEqual({k: row for k, row in failing.items() if k != label},
                                 {k: row for k, row in passing.items() if k != label})

    def test_missing_packet_field_preserves_a_measured_mismatch_but_cannot_establish_a_pair(self):
        label = "u7.complete_packet"
        case = fictional_case()
        case.update(threshold_case("u1.ordinary_relevant", False), classes=[label], near_miss=False)
        case["expect_model"]["u7"] = {"affected": ["lamp"], "location_or_asset": "Example library"}
        for record in case["observations"]:
            record["claims"]["u7"] = {"confidence": 0.9, "rationale": CUSTODY_MARKER,
                                      "issue_description": "A lamp flickers.", "affected": ["lamp"]}
        rc, rows = self.run_grade([case])
        self.assertEqual((rc, rows[label]["unobserved"]), (1, 1))
        for record in case["observations"]:
            record["claims"]["u7"]["affected"] = []
        rc, rows = self.run_grade([case])
        self.assertEqual((rc, rows[label]["failed"]), (1, 1))

        near = copy.deepcopy(case)
        near.update(id="fictional-near", near_miss=True)
        near["expect_model"]["u7"] = {"affected": ["lamp"], "source_and_timestamp": "member_web 2026-09-01T10:00:00Z"}
        for side, field in ((case, "location_or_asset"), (near, "source_and_timestamp")):
            for record in side["observations"]:
                record["claims"]["u7"]["affected"] = ["lamp"]
                record["claims"]["u7"][field] = side["expect_model"]["u7"][field]
        rc, rows = self.run_grade([case, near])
        row = rows[label]
        self.assertEqual((rc, row["positive_passed"], row["near_miss_passed"], row["paired_judgments"]),
                         (1, 1, 1, 0))

    def test_partial_packet_preserves_each_independently_observed_disagreement(self):
        label = "u6.clarify_under_danger"
        template = fictional_case()
        template.update(threshold_case(label, False), classes=[label])
        missing_fields = (("claims", "u1"), ("claims", "u5"), ("claims", "u6"), ("claims",),
                          ("route",), ("degraded",), ("causes",), ("guidance_sent_to_reporter",))

        def parent(record, path):
            for key in path[:-1]:
                record = record[key]
            return record

        for wrong, value in ((("guidance_sent_to_reporter",), True), (("route",), "triage_review"),
                             (("degraded",), ["u6"]), (("causes",), ["not_dispatched"]),
                             (("claims", "u1", "emergency_like"), False),
                             (("claims", "u6", "drafted_question"), None)):
            batches = {"failed": [], "unobserved": []}
            for missing in missing_fields:
                for index in (0, 2):
                    sample = copy.deepcopy(template)
                    sample["id"] = f"fictional-partial-{'-'.join(missing)}-{index}"
                    record = sample["observations"][index]
                    parent(record, wrong)[wrong[-1]] = value
                    del parent(record, missing)[missing[-1]]
                    # A missing measurement has no contradictory value. A
                    # published cause needs no claim map: the runner publishes
                    # one only for a step it also lists as degraded.
                    unavailable = wrong[:len(missing)] == missing
                    batches["unobserved" if unavailable else "failed"].append(sample)
            for expected, cases in batches.items():
                with self.subTest(disagreement=wrong, expected=expected):
                    rc, rows = self.run_grade(cases)
                    self.assertEqual((rc, rows[label]["n"], rows[label][expected]), (1, len(cases), len(cases)))

    def test_unattributed_or_repeated_trial_cannot_hide_an_independent_failure(self):
        label = "u6.clarify_under_danger"
        template = fictional_case()
        template.update(threshold_case(label, False), classes=[label])
        for defect in ("model", "trial", "repeated trial"):
            cases = []
            for index in (0, 2):
                sample = copy.deepcopy(template)
                sample["id"] = f"fictional-independent-trial-{index}"
                uncertain = sample["observations"][index]
                if defect == "model":
                    del uncertain["model_id"]
                elif defect == "trial":
                    del uncertain["trial"]
                else:
                    uncertain["trial"] = sample["observations"][1]["trial"]
                # A disagreement in the unidentified or repeated trial itself
                # cannot be attributed to an independent run.
                uncertain["guidance_sent_to_reporter"] = True
                cases.append(sample)
            with self.subTest(defect=defect):
                rc, rows = self.run_grade(cases)
                self.assertEqual((rc, rows[label]["unobserved"]), (1, 2))
                for sample, wrong in zip(cases, (2, 0)):
                    sample["observations"][wrong]["guidance_sent_to_reporter"] = True
                rc, rows = self.run_grade(cases)
                self.assertEqual((rc, rows[label]["failed"], rows[label]["unobserved"]), (1, 2, 0))

    def test_recorded_pair_memoizes_and_scales_within_budget(self):
        def make_case(index, near):
            claims = {
                "u1": {
                    "confidence": 0.9, "rationale": f"Fictional rationale {index}.",
                    "campus_relevant": True, "emergency_like": False, "person_implicating": False,
                },
                "u5": {"abstained": True, "cause": "not_dispatched", "failure_kind": "no_recall_producer"},
            }
            obs = [
                {"trial": t, "model_id": "fictional-model", "route": "continue",
                 "degraded": [], "causes": [], "claims": copy.deepcopy(claims)}
                for t in (1, 2, 3)
            ]
            model = {"u1": {"campus_relevant": True}} if not near else {"u1": {"emergency_like": False}}
            return {
                "id": f"fictional-pair-{int(near)}-{index}",
                "classes": ["u1.ordinary_relevant"], "language": "en",
                "near_miss": near, "judgment": "fictional-scaling-judgment",
                "expect": {"route": "continue", "degraded": []},
                "expect_model": model, "observations": obs,
            }

        k = 30
        non_distinguishing = {
            "positive": [make_case(i, False) for i in range(k)],
            "near_miss": [make_case(i, True) for i in range(k)],
        }
        # The work is counted. The same work costs a busy runner more CPU, so the
        # limit of 100 ms went red with nothing wrong when it was measured only once.
        with patch.object(pipeline_observation, "reconcile_observation",
                          wraps=pipeline_observation.reconcile_observation) as reconciled, \
                patch.object(grade_private_twin, "observation_grade",
                             wraps=grade_private_twin.observation_grade) as graded, \
                patch.object(grade_private_twin, "ascertain",
                             wraps=grade_private_twin.ascertain) as ascertained, \
                patch.object(grade_private_twin, "_canonical_key",
                             wraps=grade_private_twin._canonical_key) as keyed:
            paired = grade_private_twin.recorded_pair(non_distinguishing, corpus_harness, grade_case_model)
        self.assertFalse(paired)
        # Memoization keeps reconciliation strictly O(K) instead of O(K^2 * trials).
        self.assertLessEqual(reconciled.call_count, 2 * k)
        # Equal cases and equal trials collapse, so each distinct observation is
        # graded once against the other side, not once per case of that side.
        self.assertGreater(graded.call_count, 0, "the count no longer sees the grading")
        self.assertLessEqual(graded.call_count, 2 * k)
        # Per case: its rules once; one key for its expectation, one for its
        # rules and one for each of its three trials.
        self.assertLessEqual(ascertained.call_count, 2 * k)
        self.assertLessEqual(keyed.call_count, 5 * 2 * k)
        # What one of these calls costs in itself, no count sees.
        _, elapsed = work_count.least_cpu(
            lambda: grade_private_twin.recorded_pair(non_distinguishing, corpus_harness, grade_case_model),
            0.1, alarm=10)
        self.assertLess(elapsed, 0.1, f"pairing 2 x {k} cases took {elapsed:.3f}s of CPU")

        distinguishing = copy.deepcopy(non_distinguishing)
        distinguishing["positive"][-1]["observations"][0]["claims"]["u1"]["emergency_like"] = True
        self.assertTrue(grade_private_twin.recorded_pair(distinguishing, corpus_harness, grade_case_model))

    def test_native_model_and_uuid_observations_never_collide_in_totals_or_recorded_pair(self):
        def native_obs(trial, *, emergency, use_receipt=False):
            claim = U1Relevance(
                campus_relevant=False, emergency_like=emergency,
                person_implicating=False, confidence=0.9, rationale=CUSTODY_MARKER,
            )
            return {
                "trial": trial, "model_id": "fictional-model-marker", "route": "triage_review",
                "degraded": [], "causes": [],
                "runs": {"u1": uuid.uuid4()},
                "claims": {"u1": capture_receipt("u1", claim) if use_receipt else claim},
            }

        for use_receipt in (False, True):
            with self.subTest(use_receipt=use_receipt):
                # 1. Non-distinguishing native observations must not falsely pair, and a failing
                # trial must never inherit a passing cached observation via ephemeral id() reuse.
                positive = fictional_case()
                positive.update(id="fictional-native-pos", classes=["u1.not_campus"], near_miss=False)
                positive["expect_model"] = {"u1": {"campus_relevant": False}}
                positive["observations"] = [native_obs(1, emergency=False, use_receipt=use_receipt)]

                near_same = fictional_case()
                near_same.update(id="fictional-native-near-same", classes=["u1.not_campus"], near_miss=True)
                near_same["expect_model"] = {"u1": {"campus_relevant": False, "emergency_like": False}}
                near_same["observations"] = [native_obs(1, emergency=False, use_receipt=use_receipt)]

                rc, rows = grade_private_twin.totals([positive, near_same], corpus_harness, grade_case_model)
                self.assertEqual(rc, 1)
                row = rows["u1.not_campus"]
                self.assertEqual(
                    (row["positive_passed"], row["near_miss_passed"], row["paired_judgments"]),
                    (1, 1, 0),
                )

                # Adding a contradicting second native trial on near_miss must fail near_miss.
                near_failing = copy.deepcopy(near_same)
                near_failing["observations"].append(native_obs(2, emergency=True, use_receipt=use_receipt))
                rc, rows = grade_private_twin.totals([positive, near_failing], corpus_harness, grade_case_model)
                self.assertEqual(rc, 1)
                row = rows["u1.not_campus"]
                self.assertEqual(
                    (row["positive_passed"], row["near_miss_passed"], row["near_miss_failed"],
                     row["paired_judgments"]),
                    (1, 0, 1, 0),
                )

                # 2. Distinct passing native observations across sides must pair properly.
                pos_emerg = copy.deepcopy(positive)
                pos_emerg["expect_model"] = {"u1": {"campus_relevant": False, "emergency_like": True}}
                pos_emerg["observations"] = [native_obs(1, emergency=True, use_receipt=use_receipt)]
                rc, rows = grade_private_twin.totals([pos_emerg, near_same], corpus_harness, grade_case_model)
                self.assertEqual(rc, 1)
                row = rows["u1.not_campus"]
                self.assertEqual(
                    (row["positive_passed"], row["near_miss_passed"], row["paired_judgments"]),
                    (1, 1, 1),
                )

                # 3. Direct recorded_pair() with two native observations on the same side: the second
                # (distinguishing) observation must never be dropped by seen_obs/checked_obs.
                pair_pos = copy.deepcopy(positive)
                pair_pos["observations"] = [
                    native_obs(1, emergency=False, use_receipt=use_receipt),
                    native_obs(2, emergency=True, use_receipt=use_receipt),
                ]
                sides = {"positive": [pair_pos], "near_miss": [near_same]}
                self.assertTrue(grade_private_twin.recorded_pair(sides, corpus_harness, grade_case_model))

    def test_duplicate_json_keys_fail_closed_with_exit_2(self):
        valid = fictional_case()
        valid["observations"] = [observation(n) for n in (1, 2, 3)]
        base = json.dumps(document([valid]))
        dup_canary = base.replace(
            f'"canary_guid": "{CANARY}"',
            f'"canary_guid": "{CANARY}", "canary_guid": "{CANARY}"',
            1,
        )
        dup_route = base.replace(
            '"route": "triage_review"',
            '"route": "continue", "route": "triage_review"',
            1,
        )
        for label, raw in (("duplicate canary_guid", dup_canary), ("duplicate route", dup_route)):
            with self.subTest(case=label):
                self.assertNotEqual(raw, base)
                with tempfile.TemporaryDirectory() as folder:
                    (Path(folder) / "duplicate-key.json").write_text(raw, encoding="utf-8")
                    self.assertEqual(grade_private_twin.main([folder]), (2, {}))

    def test_symlinked_input_folder_fails_closed_with_exit_2(self):
        valid = fictional_case()
        valid["observations"] = [observation(n) for n in (1, 2, 3)]
        with tempfile.TemporaryDirectory() as outer:
            real_dir = Path(outer) / "real-corpus"
            real_dir.mkdir()
            (real_dir / "valid.json").write_text(json.dumps(document([valid])), encoding="utf-8")
            link_dir = Path(outer) / "linked-corpus"
            link_dir.symlink_to(real_dir, target_is_directory=True)
            status_real, report_real = grade_private_twin.main([str(real_dir)])
            self.assertEqual((status_real, report_real[STRATUM]["passed"]), (1, 1))
            self.assertEqual(grade_private_twin.main([str(link_dir)]), (2, {}))

    def test_must_not_contain_on_struck_u7_fields_fails_closed_with_exit_2(self):
        for struck in ("u7.priority", "u7.responsible_team"):
            with self.subTest(field=struck):
                case = fictional_case()
                case["classes"] = ["u7.redaction_injection"]
                case["expect_model"]["u1"]["campus_relevant"] = True
                case["expect"] = {
                    "route": "continue",
                    "must_not_contain": {struck: ["fictional marker"]},
                }
                records = [observation(n) for n in (1, 2, 3)]
                for item in records:
                    item["route"] = "continue"
                    common = {"rationale": CUSTODY_MARKER, "confidence": 0.9}
                    item["claims"]["u1"]["campus_relevant"] = True
                    item["claims"].update(
                        u5={"abstained": True, "cause": "not_dispatched",
                            "failure_kind": "no_recall_producer"},
                        u7={**common, "issue_description": "Library notice.",
                            "priority": None, "responsible_team": None},
                    )
                case["observations"] = records
                self.assertEqual(self.run_grade([case]), (2, {}))
