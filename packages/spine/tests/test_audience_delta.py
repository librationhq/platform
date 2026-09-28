"""PR64 failure witnesses defined by the independent A-only specification.

These test an UNUSED pure evaluator, not the current reassess caller, an
applicable complete B2 policy, a send, or G-A14-a completion. Literal expected
sets/booleans come from the reviewed finite cases, not implementation helpers.
Named one-hunk sabotage evidence is separate; absence/import failure alone is
not a numerical red. No incumbent assertion or public entry point is replaced.
"""
import copy
import io
import json
import pickle
import unittest
from contextlib import redirect_stderr, redirect_stdout

from packages.spine.notify.audience_delta import DiagnosticError, evaluate


def known(value):
    return {"kind": "known", "value": value}


def unknown(reason="unprovided"):
    return {"kind": "unknown", "reason": reason}


def members(n):
    return [f"f{i:04d}" for i in range(1, n + 1)]


def parameters(guard, widened=False, provisional=False):
    # Deliberate literals independent of the production seed/comparator helpers.
    p, absolute = (15, 75) if widened else ((5, 25) if guard == "b2" else (10, 20))
    ref = "D048-row20" if widened else ("D048-row6" if guard == "b2" else "D048-row7")
    return {"comparator_version": "b2-directional-strict-v1" if guard == "b2" else "b5-cumulative-inclusive-v1",
            "ratio": {"numerator": p, "denominator": 100}, "absolute_limit": absolute,
            "parameter_generation": "fixture-parameters-v1",
            "basis": {"kind": "provisional" if provisional else "ratified",
                      "basis_ref": "proposal-fixture" if provisional else ref}}


def put_set(request, role, values=None, completeness="complete", coverage=None):
    context = copy.deepcopy(request["context"])
    view_role = {"B": "approval", "P": "prior", "C": "candidate"}.get(role)
    generation = request["views"][view_role]["generation"] if view_role else role + "-generation"
    if completeness == "unknown":
        request["sets"][role] = {"context": context, "completeness": "unknown", "reason": "unavailable"}
    else:
        request["sets"][role] = {"context": context, "completeness": completeness,
                                 "generation": generation, "members": list(values or [])}
    if not view_role:
        return
    request["reason_links"] = [r for r in request["reason_links"] if r["role"] != role]
    request["reason_coverage"][role] = coverage or {"complete": "declared-complete", "partial": "declared-partial", "unknown": "unknown"}[completeness]
    if completeness != "unknown":
        for member in sorted(set(values or [])):
            request["reason_links"].append({"role": role, "view_id": request["views"][view_role]["view_id"],
                "generation": generation, "context": copy.deepcopy(context), "member_ref": member,
                "kind": "membership", "reason_ref": "reason-" + member,
                "source_ref": "sis-fictional-fixture", "origin_generation": "batch-one"})


def fixture(n=100):
    context = {"tenant_id": "fictional-tenant", "card_id": "fictional-card",
               "notice_id": "fictional-notice", "audience_idx": 0, "lineage": "ordinary"}
    epoch = {"approval_id": "fictional-approval", "epoch_id": "approval-epoch-one"}
    now = "2026-01-02T12:00:00.000000Z"
    window = {"window_id": "impact-window", "generation": "window-one",
              "start": "2026-01-01T00:00:00.000000Z", "end": "2026-02-01T00:00:00.000000Z"}
    views = {}
    for role in ("approval", "prior", "candidate"):
        views[role] = {"view_id": role + "-view", "generation": role + "-generation",
                      "context": copy.deepcopy(context), "observed_at": now,
                      "approval_epoch": known(copy.deepcopy(epoch)), "window": known(copy.deepcopy(window))}
        for key in ("graph_ref", "ontology_ref", "criteria_ref", "content_ref", "source_generation"):
            views[role][key] = known(key + "-fixture-v1")
    result = {"spec_version": "audience-diagnostic-v1", "context": context,
              "approval_epoch": known(epoch), "views": views, "sets": {}, "reason_links": [],
              "reason_coverage": {}, "b2": known(parameters("b2")), "b5": known(parameters("b5")),
              "history": known({"mode": "complete-distinct-identities-unchanged-epoch-v1", "completeness": "complete",
                  "approval_epoch": known(copy.deepcopy(epoch)), "h_generation": known("H-generation"),
                  "prior_generation": known("prior-generation"), "history_basis_ref": known("fictional-accounting-history")}),
              "quality": {}, "calendar": known({"calendar_ref": "fictional-academic-calendar", "calendar_generation": "calendar-one",
                  "basis": {"kind": "ratified", "basis_ref": "fictional-calendar-ratification"}, "completeness": "complete",
                  "coverage": {"start": "2026-01-01T00:00:00.000000Z", "end": "2027-01-01T00:00:00.000000Z"},
                  "evaluation_instant": now, "view_id": "candidate-view", "generation": "candidate-generation",
                  "applicability_version": "calendar-applicability-v1", "windows": []})}
    for role in ("B", "P", "C", "H"):
        put_set(result, role, members(n))
    for role in ("E", "W"):
        put_set(result, role, [])
    for key, judgment in (("freshness", "acceptable"), ("provenance", "complete"), ("sync", "healthy")):
        result["quality"][key] = known({"judgment": judgment, "judgment_ref": key + "-judgment",
            "assessor_basis_ref": "fictional-quality-basis", "assessed_at": now,
            "view_id": "candidate-view", "generation": "candidate-generation"})
    return result


def components(direction, ending):
    # None means not evaluated, never false.
    answer = []
    for name in ("percentage_", "absolute_", "or_"):
        cell = direction[name + ending]
        answer.append(cell["value"] if cell["status"] == "known" else None)
    return tuple(answer)


class AudienceDiagnosticContract(unittest.TestCase):
    def refused(self, request, code):
        with self.assertRaises(DiagnosticError) as captured:
            evaluate(request)
        self.assertEqual(captured.exception.code, code)
        return captured.exception

    def test_strict_directional_and_inclusive_cumulative_boundaries(self):
        cases = [(100, 5, (False, False, False), (True, True, True)),
                 (100, 6, (True, False, True), (True, True, True)),
                 (1000, 25, (False, False, False), (True, False, True)),
                 (1000, 26, (False, True, True), (True, False, True)),
                 (100, 20, (True, False, True), (False, True, True)),
                 (100, 21, (True, False, True), (False, False, False)),
                 (255, 25, (True, False, True), (True, False, True)),
                 (255, 26, (True, True, True), (False, False, False))]
        for size, additions, b2, b5 in cases:
            with self.subTest(size=size, additions=additions):
                request = fixture(size)
                put_set(request, "C", members(size + additions))
                result = evaluate(request)
                self.assertEqual(components(result["b2_seed_diagnostics"]["D048-row6"]["value"]["addition"], "exceeds"), b2)
                self.assertEqual(components(result["b5_diagnostic"]["value"], "within"), b5)
                self.assertEqual(result["b5_diagnostic"]["value"]["growth"], additions)
                self.assertEqual(result["b2_full_policy"]["status"], "not_evaluated")

    def test_identity_swaps_and_provenance_have_different_meanings(self):
        request = fixture()
        put_set(request, "C", members(100)[1:] + ["f0101"])
        result = evaluate(request)
        delta = result["delta"]["value"]
        self.assertEqual(tuple(delta["additions"]), ("f0101",))
        self.assertEqual(tuple(delta["proposed_removals"]), ("f0001",))
        self.assertEqual((delta["gross"], delta["net"], len(delta["retained"])), (2, 0, 99))
        self.assertEqual(result["b5_diagnostic"]["value"]["growth"], 1)
        # Different P/C attachment generations must not invent provenance churn.
        self.assertEqual(evaluate(fixture())["provenance_changes"]["members"]["f0001"]["value"], "equal")
        request = fixture()
        link = next(r for r in request["reason_links"] if r["role"] == "C" and r["member_ref"] == "f0001")
        request["reason_links"].append(copy.deepcopy(link))
        self.assertEqual(evaluate(request)["provenance_changes"]["members"]["f0001"]["value"], "equal")
        request["reason_links"][-1]["reason_ref"] = "different-fictional-reason"
        result = evaluate(request)
        self.assertEqual(result["provenance_changes"]["members"]["f0001"]["value"], "different")
        self.assertEqual(result["delta"]["value"]["gross"], 0)
        put_set(request, "C", members(100)[1:] + ["F0001"])
        self.assertEqual(tuple(evaluate(request)["delta"]["value"]["additions"]), ("F0001",))

    def test_withdrawal_and_narrower_live_set_cannot_replenish_history(self):
        request = fixture()
        put_set(request, "H", members(120))
        put_set(request, "W", members(120)[100:])
        put_set(request, "C", members(100) + ["f0121"])
        result = evaluate(request)
        self.assertEqual(result["b5_diagnostic"]["value"]["growth"], 21)
        self.assertEqual(components(result["b5_diagnostic"]["value"], "within"), (False, False, False))
        request["history"] = unknown()
        result = evaluate(request)
        self.assertEqual(tuple(result["delta"]["value"]["additions"]), ("f0121",))
        self.assertEqual(result["b5_diagnostic"]["status"], "not_evaluated")
        request = fixture()
        put_set(request, "H", members(120))
        put_set(request, "W", ["f0110"])
        put_set(request, "C", members(100) + ["f0110"])
        result = evaluate(request)
        self.assertEqual(result["b5_diagnostic"]["value"]["growth"], 20)
        self.assertEqual(tuple(result["contact_qualifiers"]["withdrawn_additions"]["value"]), ("f0110",))
        put_set(request, "E", ["f0110"])
        put_set(request, "W", completeness="unknown")
        result = evaluate(request)
        self.assertEqual(tuple(result["contact_qualifiers"]["endpoint_suppressed_additions"]["value"]), ("f0110",))
        self.assertEqual(result["contact_qualifiers"]["withdrawn_additions"]["status"], "not_evaluated")

    def test_unknown_operand_cannot_hide_a_known_subset_contradiction(self):
        request = fixture(2)
        put_set(request, "H", ["f0001"])
        put_set(request, "P", completeness="unknown")
        request["history"] = unknown()
        self.refused(request, "B-not-subset-H")
        request = fixture(2)
        put_set(request, "B", completeness="unknown")
        put_set(request, "H", ["f0001"])
        put_set(request, "P", ["f0002"])
        self.refused(request, "P-not-subset-H")
        for role in ("E", "W"):
            request = fixture(1)
            put_set(request, role, ["f0002"])
            put_set(request, "B", completeness="unknown")
            self.refused(request, role + "-not-subset-H")

    def test_empty_partial_unknown_and_coverage_are_distinct(self):
        request = fixture()
        put_set(request, "C", [])
        result = evaluate(request)
        self.assertEqual(result["delta"]["value"]["net"], -100)
        self.assertEqual(result["b5_diagnostic"]["value"]["growth"], 0)
        self.assertEqual(components(result["b2_seed_diagnostics"]["D048-row6"]["value"]["removal"], "exceeds"), (True, True, True))
        for values in (["f0001"], []):
            put_set(request, "C", values, "partial")
            result = evaluate(request)
            self.assertEqual(result["delta"]["status"], "partial")
            self.assertNotIn("proposed_removals", result["delta"])
            self.assertEqual(result["b5_diagnostic"]["status"], "not_evaluated")
        put_set(request, "C", completeness="unknown")
        result = evaluate(request)
        self.assertEqual(result["delta"]["status"], "not_evaluated")
        self.assertEqual(result["cardinalities"]["B"]["value"], 100)
        for completeness in ("partial", "unknown"):
            request = fixture()
            put_set(request, "C", ["f0001"], completeness, "declared-complete")
            self.refused(request, "contradictory-reason-coverage")

    def test_zero_denominators_retain_known_absolute_information(self):
        for additions, b2, b5 in [(26, (None, True, True), (None, False, None)),
                                   (5, (None, False, None), (None, True, True))]:
            request = fixture(0)
            put_set(request, "C", members(additions))
            result = evaluate(request)
            self.assertEqual(components(result["b2_seed_diagnostics"]["D048-row6"]["value"]["addition"], "exceeds"), b2)
            self.assertEqual(components(result["b5_diagnostic"]["value"], "within"), b5)
            self.assertIn("zero-baseline-policy-not-settled", result["b2_full_policy"]["reasons"])

    def test_calendar_selection_never_erases_hypothetical_or_cumulative_results(self):
        request = fixture()
        put_set(request, "C", members(106))
        request["calendar"] = unknown()
        result = evaluate(request)
        self.assertEqual(result["calendar_selection"]["status"], "not_evaluated")
        self.assertEqual(components(result["b2_seed_diagnostics"]["D048-row6"]["value"]["addition"], "exceeds"), (True, False, True))
        self.assertEqual(components(result["b2_seed_diagnostics"]["D048-row20"]["value"]["addition"], "exceeds"), (False, False, False))
        request["calendar"] = fixture()["calendar"]
        calendar = request["calendar"]["value"]
        window = {"window_ref": "fictional-churn", "generation": "one",
                  "start": "2026-01-02T12:00:00.000000Z", "end": "2026-01-03T12:00:00.000000Z",
                  "parameters": parameters("b2", widened=True)}
        calendar["windows"] = [window, copy.deepcopy(window)]
        result = evaluate(request)
        self.assertEqual(result["calendar_selection"]["value"]["seed_ref"], "D048-row20")
        self.assertEqual(result["b5_diagnostic"]["value"]["parameters"]["absolute_limit"], 20)
        calendar["windows"].append({**copy.deepcopy(window), "window_ref": "second-fictional-window"})
        self.assertEqual(evaluate(request)["calendar_selection"]["status"], "not_evaluated")
        calendar["windows"] = [window]
        for basis in ("unverified", "provisional"):
            calendar["basis"]["kind"] = basis
            self.assertEqual(evaluate(request)["calendar_selection"]["status"], "not_evaluated")
        calendar["basis"]["kind"] = "ratified"
        calendar["evaluation_instant"] = request["views"]["candidate"]["observed_at"] = window["end"]
        self.assertEqual(evaluate(request)["calendar_selection"]["value"]["seed_ref"], "D048-row6")
        calendar["completeness"] = "partial"
        self.assertEqual(evaluate(request)["calendar_selection"]["status"], "not_evaluated")

    def test_known_mismatch_survives_unrelated_unknown_and_future_versions(self):
        request = fixture()
        request["views"]["candidate"]["criteria_ref"] = known("changed-criteria")
        request["quality"]["freshness"] = unknown()
        request["b2"]["value"]["comparator_version"] = "future-v2"
        result = evaluate(request)
        self.assertIs(result["version_comparisons"]["criteria_same"]["value"], False)
        self.assertEqual(result["b2_supplied_diagnostics"]["status"], "not_evaluated")
        self.assertEqual(result["b2_seed_diagnostics"]["D048-row6"]["status"], "known")
        self.assertIn("quality-freshness-unknown", result["limitations"])
        request["b2"] = known(parameters("b2", provisional=True))
        self.assertEqual(evaluate(request)["b2_supplied_diagnostics"]["value"]["parameters"]["basis_for_evaluator"], "provisional")
        request["views"]["candidate"]["graph_ref"] = unknown()
        self.assertEqual(evaluate(request)["version_comparisons"]["graph_same"]["status"], "not_evaluated")

    def test_exact_types_known_seed_conflicts_and_structural_refusals(self):
        for key, bad_value in (("absolute_limit", True), ("absolute_limit", -1), ("absolute_limit", 5.0),
                               ("comparator_version", ""), ("comparator_version", "bad\nversion")):
            request = fixture(1)
            request["b2"] = known(parameters("b2", provisional=True))
            request["b2"]["value"][key] = bad_value
            with self.assertRaises(DiagnosticError):
                evaluate(request)
        for value in (0, False, float("nan"), "100"):
            request = fixture(1)
            request["b2"]["value"]["ratio"]["denominator"] = value
            with self.assertRaises(DiagnosticError):
                evaluate(request)
        request = fixture(1)
        request["b2"]["value"]["ratio"]["numerator"] = 15
        request["b2"]["value"]["absolute_limit"] = 75
        self.refused(request, "conflicting-known-basis")
        request = fixture(1)
        request["sets"]["C"]["count"] = 1
        self.refused(request, "missing-or-extra-field")
        request = fixture(1)
        del request["context"]["notice_id"]
        self.refused(request, "missing-or-extra-field")

    def test_set_reason_history_and_epoch_bindings_are_checked(self):
        request = fixture(2)
        request["sets"]["C"]["generation"] = "stale-set"
        self.refused(request, "stale-set-attachment")
        for key in ("view_id", "generation"):
            request = fixture(2)
            request["reason_links"][0][key] = "wrong-view"
            self.refused(request, "reason-view-mismatch")
        request = fixture(2)
        request["reason_links"][-1]["reason_ref"] = "reason-f0001"
        self.refused(request, "conflicting-reason-binding")
        request = fixture(2)
        request["history"]["value"]["h_generation"] = known("stale-history")
        put_set(request, "P", completeness="unknown")
        self.refused(request, "history-generation-mismatch")
        request = fixture(2)
        request["views"]["candidate"]["approval_epoch"]["value"]["epoch_id"] = "different-epoch"
        self.refused(request, "conflicting-epoch")
        request = fixture(2)
        request["views"]["candidate"]["window"]["value"]["end"] = "2026-03-01T00:00:00.000000Z"
        self.refused(request, "conflicting-window")

    def test_owned_results_are_independent_immutable_and_order_independent(self):
        request = fixture(2)
        original = copy.deepcopy(request)
        first = evaluate(request)
        self.assertEqual(request, original)
        request["sets"]["C"]["members"].clear()
        request["context"]["tenant_id"] = "changed-by-caller"
        self.assertEqual(first["cardinalities"]["C"]["value"], 2)
        self.assertEqual(first["binding"]["context"]["tenant_id"], "fictional-tenant")
        with self.assertRaises(TypeError):
            first._data = {}
        with self.assertRaises(TypeError):
            first["delta"]["value"]["retained"]._items = ()
        reordered = copy.deepcopy(original)
        reordered["reason_links"].reverse()
        reordered["sets"]["C"]["members"].reverse()
        reordered["b2"]["value"]["ratio"] = {"numerator": 1, "denominator": 20}
        self.assertEqual(first, evaluate(reordered))

    def test_normal_errors_representations_and_serialization_do_not_dump_inputs(self):
        request = fixture(2)
        stream = io.StringIO()
        with redirect_stdout(stream), redirect_stderr(stream):
            result = evaluate(request)
        self.assertEqual(stream.getvalue(), "")
        for obj in (result, result["binding"], result["delta"]["value"]["retained"], result["provenance_changes"]["members"]):
            self.assertEqual(repr(obj), "<AudienceDiagnostic: sensitive diagnostic data omitted>")
            for serializer in (json.dumps, pickle.dumps):
                with self.assertRaises(TypeError) as captured:
                    serializer(obj)
                self.assertNotIn("fictional-tenant", str(captured.exception))
                self.assertNotIn("f0001", str(captured.exception))
        request["reason_links"][0]["context"]["tenant_id"] = "fictional-sensitive-identifier"
        error = self.refused(request, "context-mismatch")
        self.assertNotIn("fictional-sensitive-identifier", repr(error))
        hooks = []
        class Hook:
            def __repr__(self):
                hooks.append("repr")
                return "fictional-sensitive-identifier"
            def __iter__(self):
                hooks.append("iter")
                return iter(())
        request = fixture(1)
        request["context"]["tenant_id"] = Hook()
        self.refused(request, "unsupported-object")
        self.assertEqual(hooks, [])


    def test_partial_accounting_never_claims_complete_history_binding(self):
        self.assertEqual(evaluate(fixture(1))["history_binding"]["status"], "known")
        for supplied in (["f0001"], []):
            with self.subTest(supplied=supplied):
                request = fixture(1)
                put_set(request, "H", supplied, "partial")
                result = evaluate(request)
                self.assertEqual(result["history_binding"]["status"], "not_evaluated")
                self.assertEqual(result["b5_diagnostic"]["status"], "not_evaluated")
                self.assertEqual(result["delta"]["status"], "known")
                self.assertEqual(result["binding"]["sets"]["H"]["completeness"], "partial")
                self.assertEqual(result["binding"]["history"]["value"]["completeness"], "complete")
        request = fixture(1)
        put_set(request, "H", completeness="unknown")
        self.assertEqual(evaluate(request)["history_binding"]["status"], "not_evaluated")

    def test_normal_attribute_deletion_is_refused_and_results_stay_usable(self):
        for kind in ("mapping", "sequence"):
            with self.subTest(kind=kind):
                result = evaluate(fixture(2))
                target = result if kind == "mapping" else result["delta"]["value"]["retained"]
                before = len(target)
                with self.assertRaisesRegex(TypeError, "^immutable diagnostic$"):
                    if kind == "mapping":
                        del target._data
                    else:
                        del target._items
                self.assertEqual(len(target), before)
                self.assertEqual(result["cardinalities"]["C"]["value"], 2)
                self.assertEqual(tuple(result["delta"]["value"]["retained"]), ("f0001", "f0002"))


if __name__ == "__main__":
    unittest.main()
