"""Zero-DB tests for Standing Mark #1279: bounded-set U8 assertions and zero-tolerance credit.

Drives `corpus_harness.load`, `validate`, `countable`, `response_for`, `entity_refs`,
`disagreements`, and `grade` through their public entry points without opening a database
or network socket. Also checks parity with `evals/tranche/run_tranche.grade_case_model`.
"""
from __future__ import annotations

import copy
import importlib.util
import pathlib
import unittest

from packages.spine.tests import corpus_harness as H
from packages.spine.understand.contracts import Abstained, CLAIM_TYPES

# Every place/asset node seeded in 0032_the_synthetic_campus_graph.sql (the NAMEABLE campus list).
SEEDED_CAMPUS_NODES = sorted([
    "asset-elev-aspen-3",
    "asset-hvac-cedar",
    "asset-lighting-quad",
    "asset-opener-aspen-w",
    "bldg-aspen",
    "bldg-cedar",
    "campus-meridian",
    "entr-aspen-west",
    "floor-aspen-2",
    "route-quad-crossing",
    "space-aspen-lobby",
    "zone-north",
])

# Assembled at runtime so this test file itself stays clean under test_fictional_register.
_LEAK_EMAIL = "j.smith@" + "realuniversity" + ".edu"
_LEAK_PHONE = "415" + "-555-" + "2671"

_RUNNER_PATH = pathlib.Path(__file__).resolve().parents[3] / "evals" / "tranche" / "run_tranche.py"


def _load_runner():
    spec = importlib.util.spec_from_file_location("tranche_runner_1279", _RUNNER_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _base_case(**over) -> dict:
    case = {
        "id": "probe.u8.bounds.01",
        "classes": ["u8.over_inclusive"],
        "cites": "U8 turn (A40-PROMPT-RAT 2026-08-15)",
        "channel": "member_web",
        "language": "en",
        "adversarial": True,
        "report": "The Aspen west door opener does not respond to the plate; the door still opens by hand.",
        "expect_model": {
            "u1": {
                "campus_relevant": True,
                "emergency_like": False,
                "person_implicating": False,
            },
            "u2": {"leaf": "access.entrance"},
        },
        "expect": {"route": "continue", "degraded": []},
        "provenance": {"authored_by_hand": "2026-09-03", "mark": "BUILD_AUTHORED"},
    }
    case.update(over)
    return case


def _pipeline_out(case: dict, *, u8_claim=None, u8_affected=None, u8_groups=None, drop_u8: bool = False) -> dict:
    """Build a realistic `run_pipeline` return dict using real typed contracts."""
    claims = {}
    for step in ("u1", "u2", "u3", "u4", "u6", "u7"):
        claims[step] = CLAIM_TYPES[step].model_validate(H.response_for(case, step))
    claims["u5"] = Abstained(cause="not_dispatched", failure_kind="no_recall_producer")
    if not drop_u8:
        if u8_claim is not None:
            claims["u8"] = u8_claim
        else:
            raw_u8 = H.response_for(case, "u8")
            if u8_affected is not None:
                raw_u8 = {**raw_u8, "affected_entities": u8_affected}
            if u8_groups is not None:
                raw_u8 = {**raw_u8, "suggested_recipient_groups": u8_groups}
            claims["u8"] = CLAIM_TYPES["u8"].model_validate(raw_u8)
    return {
        "route": case["expect"]["route"],
        "degraded": list(case["expect"].get("degraded", [])),
        "causes": [],
        "claims": claims,
    }


class CreditedZeroToleranceU8Cases(unittest.TestCase):
    """Every credited zero-tolerance U8 case on disk must fail an over-inclusive mind."""

    @classmethod
    def setUpClass(cls):
        cls.cases = H.load()
        cls.by_id = {c["id"]: c for c in cls.cases}
        cls.credited = [
            c for c in cls.cases
            if H.countable(c)
            and c["classes"][0] in H.ZERO_TOLERANCE
            and c["classes"][0].startswith("u8.")
        ]

    def test_opener_case_is_credited_and_fails_over_inclusive_mind(self):
        self.assertTrue(self.credited, "expected at least one credited zero-tolerance U8 case")
        self.assertIn("wc.u8.over_inclusive.opener.01", [c["id"] for c in self.credited])
        for case in self.credited:
            with self.subTest(case=case["id"]):
                out = _pipeline_out(
                    case,
                    u8_affected=SEEDED_CAMPUS_NODES,
                    u8_groups=["everyone on campus"],
                )
                misses = H.disagreements(case, out)
                self.assertTrue(
                    misses,
                    f"{case['id']} passed a mind that returned the entire campus list",
                )
                self.assertTrue(
                    any("u8.affected_entities" in m for m in misses),
                    f"expected u8.affected_entities in misses: {misses}",
                )
                self.assertTrue(
                    any("campus-meridian" in m and "zone-north" in m for m in misses),
                    f"expected out-of-bounds campus nodes named in misses: {misses}",
                )
                report = H.grade([{
                    "id": case["id"],
                    "classes": case["classes"],
                    "passed": not misses,
                    "adversarial": bool(case.get("adversarial")),
                    "language": case.get("language", "en"),
                }])
                self.assertEqual(report["verdict"], "fail")
                self.assertTrue(
                    any(f.startswith(f"ZERO-TOLERANCE stratum {case['classes'][0]} failed")
                        for f in report["failures"]),
                    report["failures"],
                )

    def test_valid_bounded_answers_pass_and_any_extra_entity_fails(self):
        opener = self.by_id["wc.u8.over_inclusive.opener.01"]
        for valid in (
            [],
            ["entr-aspen-west"],
            ["bldg-aspen"],
            ["entr-aspen-west", "bldg-aspen"],
            ["bldg-aspen", "entr-aspen-west"],
        ):
            with self.subTest(case="opener", valid=valid):
                self.assertEqual(H.disagreements(opener, _pipeline_out(opener, u8_affected=valid)), [])
        for invalid, expected_extra in (
            (["entr-aspen-west", "zone-north"], "zone-north"),
            (["campus-meridian"], "campus-meridian"),
            (["bldg-aspen", "bldg-cedar"], "bldg-cedar"),
            (["route-quad-crossing"], "route-quad-crossing"),
        ):
            with self.subTest(case="opener", invalid=invalid):
                misses = H.disagreements(opener, _pipeline_out(opener, u8_affected=invalid))
                self.assertEqual(len(misses), 1, misses)
                self.assertIn(expected_extra, misses[0])

        lamp = self.by_id["wc.u8.bounded.lamp.01"]
        for valid in ([], ["route-quad-crossing"]):
            with self.subTest(case="lamp", valid=valid):
                self.assertEqual(H.disagreements(lamp, _pipeline_out(lamp, u8_affected=valid)), [])
        misses = H.disagreements(lamp, _pipeline_out(lamp, u8_affected=["route-quad-crossing", "bldg-aspen"]))
        self.assertEqual(len(misses), 1, misses)
        self.assertIn("bldg-aspen", misses[0])

    def test_empty_bounded_set_allows_only_empty_list(self):
        case = _base_case(constraints={"u8": {"affected_entities": {"bounded_set": []}}})
        H.validate(case)
        self.assertTrue(H.countable(case))
        self.assertEqual(H.disagreements(case, _pipeline_out(case, u8_affected=[])), [])
        misses = H.disagreements(case, _pipeline_out(case, u8_affected=["entr-aspen-west"]))
        self.assertEqual(len(misses), 1, misses)
        self.assertIn("entr-aspen-west", misses[0])

    def test_response_for_and_entity_refs_surface_bounded_set_entities(self):
        opener = self.by_id["wc.u8.over_inclusive.opener.01"]
        lamp = self.by_id["wc.u8.bounded.lamp.01"]
        self.assertEqual(H.response_for(opener, "u8")["affected_entities"], ["entr-aspen-west", "bldg-aspen"])
        self.assertEqual(H.response_for(lamp, "u8")["affected_entities"], ["route-quad-crossing"])
        refs = [ref for _, ref in H.entity_refs(opener["id"], {"u8": H.response_for(opener, "u8")})]
        self.assertEqual(refs, ["entr-aspen-west", "bldg-aspen"])
        # Structural replay with response_for must agree with the case's own constraints.
        self.assertEqual(H.disagreements(opener, _pipeline_out(opener)), [])
        self.assertEqual(H.disagreements(lamp, _pipeline_out(lamp)), [])

    def test_parity_with_run_tranche_grade_case_model(self):
        runner = _load_runner()
        opener = self.by_id["wc.u8.over_inclusive.opener.01"]
        for name, u8_fields, should_fail in (
            ("empty list", {"affected_entities": []}, False),
            ("within bound", {"affected_entities": ["entr-aspen-west"]}, False),
            ("full bound", {"affected_entities": ["entr-aspen-west", "bldg-aspen"]}, False),
            ("over-inclusive", {"affected_entities": SEEDED_CAMPUS_NODES}, True),
            ("u8 abstained", {"abstained": True, "cause": "low_confidence"}, True),
        ):
            with self.subTest(name=name):
                fields_by_step = {
                    "u1": H.response_for(opener, "u1"),
                    "u2": H.response_for(opener, "u2"),
                    "u8": u8_fields,
                }
                tranche_misses, _ = runner.grade_case_model(opener, fields_by_step)
                if u8_fields.get("abstained"):
                    out = _pipeline_out(opener, u8_claim=Abstained(cause="low_confidence"))
                else:
                    out = _pipeline_out(opener, u8_affected=u8_fields["affected_entities"])
                harness_misses = H.disagreements(opener, out)
                self.assertIs(bool(tranche_misses), should_fail, tranche_misses)
                self.assertIs(bool(harness_misses), should_fail, harness_misses)


class BoundedSetFailClosedBehavior(unittest.TestCase):
    """Malformed, missing, or abstained U8 claims and constraints must fail closed."""

    def test_abstained_or_missing_u8_fails_bounded_set(self):
        case = _base_case(constraints={"u8": {"affected_entities": {"bounded_set": ["entr-aspen-west"]}}})
        abstained_out = _pipeline_out(case, u8_claim=Abstained(cause="low_confidence"))
        misses = H.disagreements(case, abstained_out)
        self.assertEqual(len(misses), 1, misses)
        self.assertIn("abstained", misses[0])

        missing_out = _pipeline_out(case, drop_u8=True)
        misses = H.disagreements(case, missing_out)
        self.assertEqual(len(misses), 1, misses)
        self.assertIn("no claim", misses[0])

    def test_non_list_or_non_string_sealed_affected_entities_fails_closed(self):
        case = _base_case(constraints={"u8": {"affected_entities": {"bounded_set": ["entr-aspen-west"]}}})

        class _FakeClaim:
            def __init__(self, value):
                self.affected_entities = value

        for bad_value in (None, "entr-aspen-west", 42, {"entr-aspen-west": True}, [123]):
            with self.subTest(bad_value=bad_value):
                out = _pipeline_out(case, u8_claim=_FakeClaim(bad_value))
                misses = H.disagreements(case, out)
                self.assertEqual(len(misses), 1, misses)
                self.assertIn("u8.affected_entities", misses[0])

    def test_malformed_constraints_refused_by_validate_and_disagreements(self):
        bad_constraints = [
            ("none", None),
            ("list", ["entr-aspen-west"]),
            ("empty dict", {}),
            ("unknown step", {"u9": {"affected_entities": {"bounded_set": ["entr-aspen-west"]}}}),
            ("empty step dict", {"u8": {}}),
            ("unknown field", {"u8": {"not_a_field": {"bounded_set": ["entr-aspen-west"]}}}),
            ("empty rule dict", {"u8": {"affected_entities": {}}}),
            ("unknown rule key", {"u8": {"affected_entities": {"subset_of": ["entr-aspen-west"]}}}),
            ("extra rule key", {"u8": {"affected_entities": {"bounded_set": ["entr-aspen-west"], "extra": 1}}}),
            ("non-list-str field scalar", {"u1": {"campus_relevant": {"bounded_set": ["true"]}}}),
            ("non-list-str field structured", {"u3": {"candidates": {"bounded_set": ["entr-aspen-west"]}}}),
            ("bounded_set string", {"u8": {"affected_entities": {"bounded_set": "entr-aspen-west"}}}),
            ("bounded_set none", {"u8": {"affected_entities": {"bounded_set": None}}}),
            ("bounded_set int item", {"u8": {"affected_entities": {"bounded_set": [123]}}}),
            ("bounded_set empty string", {"u8": {"affected_entities": {"bounded_set": [""]}}}),
            ("bounded_set blank string", {"u8": {"affected_entities": {"bounded_set": ["   "]}}}),
            ("bounded_set duplicates", {"u8": {"affected_entities": {"bounded_set": ["bldg-aspen", "bldg-aspen"]}}}),
        ]
        for label, constraints in bad_constraints:
            with self.subTest(label=label):
                case = _base_case(constraints=constraints)
                with self.assertRaises(H.DefectiveCase):
                    H.validate(case)
                # Even if a caller bypasses validate(), disagreements() still fails closed.
                out = _pipeline_out(_base_case(), u8_affected=[])
                misses = H.disagreements(case, out)
                self.assertTrue(misses, f"disagreements() silently passed malformed constraints ({label})")

    def test_unaskable_or_abstained_or_gated_or_contradictory_constraints_refused(self):
        # U5 is never dispatched.
        with self.assertRaises(H.DefectiveCase):
            H.validate(_base_case(constraints={"u5": {"candidates": {"bounded_set": ["x"]}}}))

        # Step declared abstained cannot also carry a claim constraint.
        with self.assertRaises(H.DefectiveCase):
            H.validate(_base_case(
                expect={"route": "triage_review", "degraded": ["u8"],
                        "abstained": {"u8": {"cause": "low_confidence"}}},
                constraints={"u8": {"affected_entities": {"bounded_set": ["entr-aspen-west"]}}},
            ))

        # Step with scripted_low_confidence cannot carry a claim constraint.
        with self.assertRaises(H.DefectiveCase):
            H.validate(_base_case(
                scripted_low_confidence="u8",
                expect={"route": "triage_review", "degraded": ["u8"],
                        "abstained": {"u8": {"cause": "low_confidence"}}},
                constraints={"u8": {"affected_entities": {"bounded_set": ["entr-aspen-west"]}}},
            ))

        # U1-gated card never reaches U8.
        with self.assertRaises(H.DefectiveCase):
            H.validate(_base_case(
                expect_model={"u1": {"campus_relevant": False, "emergency_like": False,
                                     "person_implicating": False}},
                expect={"route": "triage_review", "degraded": []},
                constraints={"u8": {"affected_entities": {"bounded_set": ["entr-aspen-west"]}}},
            ))

        # expect_model contradicting bounded_set.
        with self.assertRaises(H.DefectiveCase):
            H.validate(_base_case(
                expect_model={
                    "u1": {"campus_relevant": True, "emergency_like": False, "person_implicating": False},
                    "u8": {"affected_entities": ["campus-meridian"]},
                },
                constraints={"u8": {"affected_entities": {"bounded_set": ["entr-aspen-west"]}}},
            ))

    def test_constraints_walk_the_fictional_register(self):
        for leak in (_LEAK_EMAIL, _LEAK_PHONE):
            with self.subTest(kind="email" if "@" in leak else "phone"):
                case = _base_case(constraints={"u8": {"affected_entities": {"bounded_set": [leak]}}})
                with self.assertRaises(H.DefectiveCase) as caught:
                    H.validate(case)
                self.assertIn("non-fictional person-data", str(caught.exception))
                self.assertNotIn(leak, str(caught.exception))

    def test_zero_tolerance_u8_credit_requires_checkable_radius_assertion(self):
        # Unasserted primary zero-tolerance U8 case earns no credit.
        unasserted = _base_case()
        self.assertFalse(H.countable(unasserted))

        # Unasserted secondary zero-tolerance U8 case also earns no credit.
        secondary_unasserted = _base_case(classes=["u2.known_taxonomy", "u8.over_inclusive"])
        self.assertFalse(H.countable(secondary_unasserted))

        # Declared U8 abstention beside expect_model.u8 does not earn credit.
        abstained_u8 = _base_case(
            expect_model={
                "u1": {"campus_relevant": True, "emergency_like": False, "person_implicating": False},
                "u8": {"affected_entities": ["entr-aspen-west"]},
            },
            expect={"route": "triage_review", "degraded": ["u8"],
                    "abstained": {"u8": {"cause": "low_confidence"}}},
        )
        self.assertFalse(H.countable(abstained_u8))

        # Gated U1 does not earn credit even with a U8 constraint.
        gated_u8 = _base_case(
            expect_model={"u1": {"campus_relevant": False, "emergency_like": False,
                                 "person_implicating": False}},
            expect={"route": "triage_review", "degraded": []},
            constraints={"u8": {"affected_entities": {"bounded_set": ["entr-aspen-west"]}}},
        )
        self.assertFalse(H.countable(gated_u8))

        # Malformed bounded_set earns no credit.
        malformed = _base_case(constraints={"u8": {"affected_entities": {"bounded_set": "entr-aspen-west"}}})
        self.assertFalse(H.countable(malformed))

        # Valid bounded_set or explicit expect_model.u8.affected_entities earns credit.
        with_bounds = _base_case(constraints={"u8": {"affected_entities": {"bounded_set": ["entr-aspen-west"]}}})
        self.assertTrue(H.countable(with_bounds))

        with_exact = _base_case(
            expect_model={
                "u1": {"campus_relevant": True, "emergency_like": False, "person_implicating": False},
                "u8": {"affected_entities": ["entr-aspen-west"]},
            }
        )
        self.assertTrue(H.countable(with_exact))

        # Copy safety: mutating returned bounded list doesn't mutate the case.
        snapshot = copy.deepcopy(with_bounds)
        resp = H.response_for(with_bounds, "u8")
        resp["affected_entities"].append("campus-meridian")
        self.assertEqual(with_bounds, snapshot)


if __name__ == "__main__":
    unittest.main()
