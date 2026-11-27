"""Round-three attack witness for #1021: the scope scan's exemption of the legacy reassessment.

`TestTheScopeDisclosureAgainstTheReference._fresh_scope_body` now drops the function named
`legacy_saved_pass_assessment` from the source it inventories. The scan's job is to notice when
the fresh runner gains a grading comparison that the SCOPE paragraph still calls ungraded. These
tests feed the scan a source in which the fresh path reaches a comparison through that function.
"""
import ast
import pathlib
from unittest import TestCase, expectedFailure

from packages.spine.tests import test_tranche_stop_law as stop_law

RUNNER = pathlib.Path(__file__).resolve().parents[3] / "evals" / "tranche" / "run_tranche.py"

EXEMPT = '''
def legacy_saved_pass_assessment(row, case):
    if sorted((case.get("expect") or {}).get("degraded") or []) != sorted(row.get("degraded") or []):
        return "disagreed", "the published pass does not match"
    return None
'''
FRESH_CALL = '''

def main():
    for case in cases:
        walked = understand_and_route(case)
        verdict = legacy_saved_pass_assessment({**walked}, case)
        if verdict:
            disagreements.append(verdict[1])
'''


def inventoried(source):
    # Reached through the module, so this file does not collect the scope tests a second time.
    scan = stop_law.TestTheScopeDisclosureAgainstTheReference
    body = scan._fresh_scope_body(source).lower()
    return {name for name, mark in scan.MARKERS.values() if mark.lower() in body}


class ScopeScanExemptionAttack(TestCase):
    @expectedFailure
    def test_a_fresh_comparison_reached_through_the_exempt_function_is_inventoried(self):
        """EXPECTED_FAILURE: The scope scan exempts legacy_saved_pass_assessment by name, so a fresh grading comparison written inside it and called from the fresh path is not inventoried. Nothing in the fresh path calls that function today, and nobody has said fresh grading may.
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_tranche_stop_law.py
        EXPECTED_FAILURE_PATH: evals/tranche/run_tranche.py
        """
        self.assertIn("degraded", inventoried(EXEMPT + FRESH_CALL))

    # ---- controls ----

    def test_the_same_comparison_in_fresh_code_is_inventoried(self):
        self.assertIn("degraded", inventoried(FRESH_CALL.replace(
            "verdict = legacy_saved_pass_assessment({**walked}, case)",
            'verdict = sorted(walked.get("degraded") or []) != []')))

    def test_today_the_exempt_function_is_reached_only_from_the_saved_pass_reassessment(self):
        tree = ast.parse(RUNNER.read_text(encoding="utf-8"))
        callers = {}
        for function in (node for node in tree.body if isinstance(node, ast.FunctionDef)):
            for call in ast.walk(function):
                if isinstance(call, ast.Call) and isinstance(call.func, ast.Name):
                    callers.setdefault(call.func.id, set()).add(function.name)
        self.assertEqual(callers.get("legacy_saved_pass_assessment"), {"saved_pass_assessment"})
        self.assertEqual(callers.get("saved_pass_assessment"), {"resume_results"})
