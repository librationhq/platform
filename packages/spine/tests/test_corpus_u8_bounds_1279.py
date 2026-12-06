"""Zero-DB tests for Standing Mark #1279: bounded-set U8 assertions and zero-tolerance credit.

Drives `corpus_harness.load`, `validate`, `countable`, `response_for`, `entity_refs`,
`disagreements`, and `grade` through their public entry points without opening a database
or network socket. Also checks parity with `evals/tranche/run_tranche.grade_case_model`.
"""
from __future__ import annotations

import copy
import importlib.util
import io
import json
import os
import pathlib
import tempfile
import types
import unittest
from contextlib import redirect_stdout
from unittest import mock

from packages.spine import walk as spine_walk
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

        for bad_value in (None, "", "entr-aspen-west", 42, {"entr-aspen-west": True}, [123]):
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

        # M12: expect_model ABSENT sentinel beside bounded_set constraint is refused.
        with self.assertRaises(H.DefectiveCase):
            H.validate(_base_case(
                expect_model={
                    "u1": {"campus_relevant": True, "emergency_like": False, "person_implicating": False},
                    "u8": {"affected_entities": {"absent": "cannot assert absence beside a bounded set"}},
                },
                constraints={"u8": {"affected_entities": {"bounded_set": ["entr-aspen-west"]}}},
            ))

        # P2: simultaneous expect_model.u8.affected_entities + constraints.u8.affected_entities.bounded_set
        # is refused by validate (so a phantom entity in bounded_set can never hide behind expect_model).
        with self.assertRaises(H.DefectiveCase):
            H.validate(_base_case(
                expect_model={
                    "u1": {"campus_relevant": True, "emergency_like": False, "person_implicating": False},
                    "u8": {"affected_entities": ["entr-aspen-west"]},
                },
                constraints={"u8": {"affected_entities": {"bounded_set": ["entr-aspen-west", "phantom-node-99"]}}},
            ))

        # M11: multi-report scenarios carrying constraints are refused.
        multi_report = {
            "id": "probe.multi.constraints.01",
            "classes": ["u1.ordinary_relevant"],
            "cites": "U1 turn (A40-PROMPT-RAT 2026-08-15)",
            "language": "en",
            "adversarial": False,
            "reports": [{
                "report": "The Aspen west door opener does not respond.",
                "received_at": "2026-08-14T09:00:00Z",
                "channel": "member_web",
                "tier": "authenticated_member",
            }],
            "expect_after_each": [{
                "overlay": "none",
                "queue_tier": "normal",
                "deflection_seal": False,
            }],
            "expect_model": {
                "u1": {"campus_relevant": True, "emergency_like": False, "person_implicating": False},
            },
            "expect": {"route": "continue"},
            "provenance": {"authored_by_hand": "2026-09-03", "mark": "BUILD_AUTHORED"},
        }
        H.validate(multi_report)
        with self.assertRaises(H.DefectiveCase) as caught_multi:
            H.validate({
                **multi_report,
                "constraints": {"u8": {"affected_entities": {"bounded_set": ["entr-aspen-west"]}}},
            })
        self.assertIn("multi-report", str(caught_multi.exception))

        # U1 declared abstained in expect.abstained also ends the pass before U8.
        with self.assertRaises(H.DefectiveCase):
            H.validate(_base_case(
                expect={"route": "triage_review", "degraded": ["u1"],
                        "abstained": {"u1": {"cause": "low_confidence"}}},
                constraints={"u8": {"affected_entities": {"bounded_set": ["entr-aspen-west"]}}},
            ))

    def test_entity_refs_surfaces_phantom_bounded_set_entities_with_or_without_expect_model(self):
        # Without expect_model.u8.affected_entities (the ordinary validated shape):
        only_bounds = _base_case(
            constraints={"u8": {"affected_entities": {"bounded_set": ["entr-aspen-west", "phantom-node-99"]}}},
        )
        refs_via_response = [
            ref for _, ref in H.entity_refs(only_bounds["id"], {"u8": H.response_for(only_bounds, "u8")})
        ]
        self.assertIn("phantom-node-99", refs_via_response)

        # Even if an unvalidated case carries BOTH expect_model.u8.affected_entities AND
        # constraints.u8.affected_entities.bounded_set, entity_refs surfaces the phantom node too.
        both = _base_case(
            expect_model={
                "u1": {"campus_relevant": True, "emergency_like": False, "person_implicating": False},
                "u8": {"affected_entities": ["entr-aspen-west"]},
            },
            constraints={"u8": {"affected_entities": {"bounded_set": ["entr-aspen-west", "phantom-node-99"]}}},
        )
        refs_with_kw = [
            ref for _, ref in H.entity_refs(
                both["id"],
                {"u8": H.response_for(both, "u8")},
                constraints=both["constraints"],
            )
        ]
        self.assertIn("entr-aspen-west", refs_with_kw)
        self.assertIn("phantom-node-99", refs_with_kw)

        # And passing a fake conn with known campus nodes to phantom_entities flags phantom-node-99.
        class _Cur:
            def __enter__(self): return self
            def __exit__(self, *a): return False
            def execute(self, *_): pass
            def fetchall(self): return [(n,) for n in SEEDED_CAMPUS_NODES]

        class _Conn:
            def cursor(self): return _Cur()

        found_only = H.phantom_entities(
            _Conn(),
            "00000000-0000-4000-8000-000000000001",
            H.entity_refs(only_bounds["id"], {"u8": H.response_for(only_bounds, "u8")}),
        )
        self.assertEqual(len(found_only), 1, found_only)
        self.assertIn("phantom-node-99", found_only[0])

        found_both = H.phantom_entities(
            _Conn(),
            "00000000-0000-4000-8000-000000000001",
            H.entity_refs(both["id"], {"u8": H.response_for(both, "u8")}, constraints=both["constraints"]),
        )
        self.assertEqual(len(found_both), 1, found_both)
        self.assertIn("phantom-node-99", found_both[0])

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

        # M13: scripted_low_confidence == "u8" beside expect_model.u8.affected_entities earns no credit.
        scripted_u8 = _base_case(
            scripted_low_confidence="u8",
            expect_model={
                "u1": {"campus_relevant": True, "emergency_like": False, "person_implicating": False},
                "u8": {"affected_entities": ["entr-aspen-west"]},
            },
            expect={"route": "triage_review", "degraded": ["u8"],
                    "abstained": {"u8": {"cause": "low_confidence"}}},
        )
        self.assertFalse(H.countable(scripted_u8))
        # Also without expect.abstained so scripted_low_confidence == "u8" is tested in isolation.
        scripted_u8_only = _base_case(
            scripted_low_confidence="u8",
            expect_model={
                "u1": {"campus_relevant": True, "emergency_like": False, "person_implicating": False},
                "u8": {"affected_entities": ["entr-aspen-west"]},
            },
        )
        self.assertFalse(H.countable(scripted_u8_only))

        # P1: U1 abstention, scripted decline, or off-contract U1 gates out U8 and earns no credit,
        # whether the radius is authored via expect_model.u8.affected_entities or constraints.u8.
        for radius_label, radius_patch in (
            ("expect_model", {"expect_model": {"u8": {"affected_entities": ["entr-aspen-west"]}}}),
            ("constraints", {"constraints": {"u8": {"affected_entities": {"bounded_set": ["entr-aspen-west"]}}}}),
        ):
            # (a) scripted_low_confidence == "u1"
            u1_scripted = _base_case(
                scripted_low_confidence="u1",
                expect_model={**radius_patch.get("expect_model", {})},
                **({k: v for k, v in radius_patch.items() if k != "expect_model"}),
            )
            with self.subTest(p1="scripted_low_confidence=u1", radius=radius_label):
                self.assertFalse(H.countable(u1_scripted))

            # (b) expect.abstained declares "u1"
            u1_abstained = _base_case(
                expect={"route": "triage_review", "degraded": ["u1"],
                        "abstained": {"u1": {"cause": "low_confidence"}}},
                expect_model={
                    "u1": {"campus_relevant": True, "emergency_like": False, "person_implicating": False},
                    **radius_patch.get("expect_model", {}),
                },
                **({k: v for k, v in radius_patch.items() if k != "expect_model"}),
            )
            with self.subTest(p1="expect.abstained.u1", radius=radius_label):
                self.assertFalse(H.countable(u1_abstained))

            # (c) off-contract U1 (campus_relevant="not-a-bool") abstains invalid_output and gates pass
            u1_off_contract = _base_case(
                expect_model={
                    "u1": {"campus_relevant": "not-a-bool", "emergency_like": False, "person_implicating": False},
                    **radius_patch.get("expect_model", {}),
                },
                **({k: v for k, v in radius_patch.items() if k != "expect_model"}),
            )
            with self.subTest(p1="off-contract u1", radius=radius_label):
                self.assertFalse(H.countable(u1_off_contract))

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

    def test_countable_hardened_against_none_and_non_mapping_fields(self):
        valid_bounds = {"u8": {"affected_entities": {"bounded_set": ["entr-aspen-west"]}}}
        malformed_cases = [
            ("expect_model.u1 is None", _base_case(expect_model={"u1": None}, constraints=valid_bounds)),
            ("expect_model.u1 is str", _base_case(expect_model={"u1": "bad"}, constraints=valid_bounds)),
            ("expect_model.u8 is None", _base_case(expect_model={"u8": None}, constraints=valid_bounds)),
            ("expect_model is None", _base_case(expect_model=None, constraints=valid_bounds)),
            ("expect is None", _base_case(expect=None, constraints=valid_bounds)),
            ("expect.abstained is None", _base_case(
                expect={"route": "continue", "abstained": None}, constraints=valid_bounds)),
            ("expect.abstained is bare string", _base_case(
                expect={"route": "continue", "abstained": "u8"}, constraints=valid_bounds)),
            ("expect.abstained is list", _base_case(
                expect={"route": "continue", "abstained": ["u8"]}, constraints=valid_bounds)),
            ("classes is bare string", _base_case(classes="u8.over_inclusive", constraints=valid_bounds)),
        ]
        for label, case in malformed_cases:
            with self.subTest(label=label):
                self.assertFalse(H.countable(case))

    def test_validate_hardened_against_none_and_bare_string_fields(self):
        valid_bounds = {"u8": {"affected_entities": {"bounded_set": ["entr-aspen-west"]}}}
        bad_cases = [
            ("expect.abstained is None (no constraints)", _base_case(
                expect={"route": "continue", "abstained": None})),
            ("expect.abstained is None (with constraints)", _base_case(
                expect={"route": "continue", "abstained": None}, constraints=valid_bounds)),
            ("expect.abstained is bare string (no constraints)", _base_case(
                expect={"route": "continue", "abstained": "u8"})),
            ("expect.abstained is bare string (with constraints)", _base_case(
                expect={"route": "continue", "abstained": "u8"}, constraints=valid_bounds)),
            ("expect.abstained is list", _base_case(
                expect={"route": "continue", "abstained": ["u8"]}, constraints=valid_bounds)),
            ("expect.abstained has unknown step", _base_case(
                expect={"route": "continue", "abstained": {"u9": {"cause": "low_confidence"}}})),
            ("expect.abstained entry is None", _base_case(
                expect={"route": "continue", "abstained": {"u8": None}})),
            ("expect_model.u1 is None", _base_case(expect_model={"u1": None}, constraints=valid_bounds)),
            ("expect_model is None", _base_case(expect_model=None)),
            ("expect is None", _base_case(expect=None)),
            ("classes is bare string", _base_case(classes="u8.over_inclusive")),
        ]
        for label, case in bad_cases:
            with self.subTest(label=label):
                with self.assertRaises(H.DefectiveCase):
                    H.validate(case)

    def test_malformed_constraints_parity_between_harness_and_run_tranche(self):
        runner = _load_runner()
        bad_constraints = [
            ("none", None),
            ("list", ["entr-aspen-west"]),
            ("empty dict", {}),
            ("unknown step", {"u9": {"affected_entities": {"bounded_set": ["entr-aspen-west"]}}}),
            ("empty step dict", {"u8": {}}),
            ("none step value", {"u8": None}),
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
                out = _pipeline_out(_base_case(), u8_affected=[])
                harness_misses = H.disagreements(case, out)
                fields_by_step = {
                    step: runner.claim_fields(claim)
                    for step, claim in out["claims"].items()
                }
                runner_misses, _ = runner.grade_case_model(case, fields_by_step)
                self.assertTrue(harness_misses, f"harness silently passed {label}")
                self.assertTrue(runner_misses, f"runner silently passed {label} (harness had {harness_misses})")


class TrancheRunnerConfidentUnlandedU8Bounds(unittest.TestCase):
    """P0-1: `run_tranche.main()` must pass constraint steps into `claim_steps_for_grading`."""

    @classmethod
    def setUpClass(cls):
        cls.by_id = {c["id"]: c for c in H.load()}

    def _run_main_confident_unlanded(self, case: dict, u8_affected: list[str]) -> tuple[dict, dict]:
        runner = _load_runner()
        out = _pipeline_out(case, u8_affected=u8_affected)
        pipeline_result = {
            "route": "continue",
            "landed": False,
            "claims": out["claims"],
            "runs": {"u2": "run-u2-fixture"},
        }
        walked_records: list[dict] = []

        def real_walk_with_mocked_io(conn, **kw):
            with mock.patch.object(spine_walk, "run_pipeline", return_value=pipeline_result), \
                    mock.patch.object(spine_walk, "_advance_to_triaged"), \
                    mock.patch.object(spine_walk, "route_card", return_value={"routed": True}):
                result = spine_walk.understand_and_route(conn, **kw)
            walked_records.append(result)
            return result

        conn = mock.MagicMock()
        conn.__enter__.return_value = conn
        conn.cursor.return_value.__enter__.return_value.fetchone.return_value = ("tenant-fixture",)
        understanding = types.SimpleNamespace(
            call=mock.Mock(side_effect=AssertionError("fixture never calls a provider")),
            prompts_for=mock.Mock(),
            model_for=mock.Mock(),
            taxonomy_release="fixture-tax",
            window_at=lambda now: "business_hours",
            health=None,
            provider="fixture",
        )
        with tempfile.TemporaryDirectory() as folder:
            cases_path = pathlib.Path(folder, "cases.json")
            out_path = pathlib.Path(folder, "out.json").resolve()
            cases_path.write_text(json.dumps({"cases": [case]}), encoding="utf-8")
            env = {
                "SPINE_DATABASE_URL": "fictional-db",
                "TRANCHE_FILES": str(cases_path),
                "TRANCHE_OUT": str(out_path),
            }
            with mock.patch.dict(os.environ, env), \
                    redirect_stdout(io.StringIO()), \
                    mock.patch.object(runner.psycopg, "connect", return_value=conn), \
                    mock.patch.object(runner, "route_in_force",
                                      return_value=types.SimpleNamespace(provider="fixture", model_id="fixture")), \
                    mock.patch.object(runner.worker, "assemble_understanding", return_value=understanding), \
                    mock.patch.object(runner.spend, "spend_this_month_usd", return_value=0.01), \
                    mock.patch.object(runner, "wait_out_open_breaker"), \
                    mock.patch.object(runner, "seat_the_case"), \
                    mock.patch.object(runner, "graph_release_in_force", return_value="meridian-ridge-graph/v0"), \
                    mock.patch.object(runner, "capture_report", return_value={"billed_usd": 0.01}), \
                    mock.patch.object(runner, "understand_and_route", side_effect=real_walk_with_mocked_io):
                rc = runner.main()
            self.assertEqual(rc, 0)
            summary = json.loads(out_path.read_text(encoding="utf-8"))
        self.assertEqual(len(walked_records), 1)
        return summary, walked_records[0]

    def test_both_zero_tolerance_u8_cases_grade_u8_on_confident_unlanded_runs(self):
        scenarios = (
            ("wc.u8.over_inclusive.opener.01", ["entr-aspen-west"], True),
            ("wc.u8.over_inclusive.opener.01", [], True),
            ("wc.u8.over_inclusive.opener.01", ["entr-aspen-west", "zone-north"], False),
            ("wc.u8.bounded.lamp.01", ["route-quad-crossing"], True),
            ("wc.u8.bounded.lamp.01", [], True),
            ("wc.u8.bounded.lamp.01", ["route-quad-crossing", "bldg-aspen"], False),
        )
        for case_id, u8_affected, expect_pass in scenarios:
            with self.subTest(case_id=case_id, u8_affected=u8_affected):
                case = self.by_id[case_id]
                summary, walked = self._run_main_confident_unlanded(case, u8_affected)
                self.assertEqual((walked["route"], walked["landed"]), ("continue", False))
                self.assertIn("u8", walked.get("claims", {}), "walk.py dropped u8 because claim_steps omitted constraints")
                (row,) = summary["results"]
                self.assertIs(row["passed"], expect_pass, row["disagreements"])
                if expect_pass:
                    self.assertEqual(row["disagreements"], [])
                else:
                    self.assertTrue(
                        any("u8.affected_entities" in d for d in row["disagreements"]),
                        row["disagreements"],
                    )


if __name__ == "__main__":
    unittest.main()
