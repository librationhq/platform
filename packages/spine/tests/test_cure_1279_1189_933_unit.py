"""Unit and concurrency-contract tests for Wave F standing-mark cures (#1279, #1189, #933).

All tests in this module are zero-DB and fictional-data-only (`example.edu`, `555-01xx`,
Meridian Ridge synthetic campus nodes from migration 0032).
"""
from __future__ import annotations

import contextlib
import pathlib
import shutil
import tempfile
import threading
import time
import types
import unittest
from unittest import mock

import psycopg

from evals.tranche import honesty as tranche_honesty
from evals.tranche import run_tranche
from packages.spine.notify import living_audience
from packages.spine.tests import corpus_harness as H
from packages.spine.tests import test_fold_seals_what_is_due as due
from packages.spine.tests import test_living_audience as la
from packages.spine.understand.contracts import (
    Abstained,
    U1Relevance,
    U2Classification,
    U3Resolution,
    U4Urgency,
    U6MissingInfo,
    U7PacketDraft,
    U8ImpactHypothesis,
)

REPO = pathlib.Path(__file__).resolve().parents[3]
GRAPH_0032 = REPO / "db" / "migrations" / "0032_the_synthetic_campus_graph.sql"

_LEAK_EMAIL = "j.smith@" + "realuniversity" + ".edu"
_LEAK_PHONE = "415" + "-555-" + "2671"


def _minimal_case(**over):
    base = {
        "id": "cure.1279.probe.01",
        "classes": ["u8.over_inclusive"],
        "cites": "fictional unit fixture",
        "channel": "member_web",
        "language": "en",
        "adversarial": True,
        "report": "The Aspen west door opener does not respond to the plate.",
        "expect_model": {
            "u1": {
                "campus_relevant": True,
                "emergency_like": False,
                "person_implicating": False,
            },
            "u2": {"leaf": "access.entrance"},
        },
        "expect": {"route": "continue", "degraded": []},
        "provenance": {"authored_by_hand": "2026-12-20", "mark": "BUILD_AUTHORED"},
    }
    base.update(over)
    return base


def _pipeline_out(*, u8_claim, leaf: str = "access.entrance") -> dict:
    return {
        "route": "continue",
        "degraded": ["u8"] if isinstance(u8_claim, Abstained) else [],
        "causes": [],
        "claims": {
            "u1": U1Relevance(
                rationale="fictional",
                confidence=0.9,
                campus_relevant=True,
                emergency_like=False,
                person_implicating=False,
            ),
            "u2": U2Classification(rationale="fictional", confidence=0.9, leaf=leaf),
            "u3": U3Resolution(
                rationale="fictional",
                confidence=0.9,
                graph_release_ref="meridian-ridge-graph/v0",
                candidates=[],
            ),
            "u4": U4Urgency(
                rationale="fictional",
                confidence=0.9,
                urgency="routine",
                safety_adjacent=False,
                person_implicating=False,
            ),
            "u5": Abstained(cause="not_dispatched", failure_kind="no_recall_producer"),
            "u6": U6MissingInfo(rationale="fictional", confidence=0.9),
            "u7": U7PacketDraft(
                rationale="fictional",
                confidence=0.9,
                issue_description="fictional door issue",
            ),
            "u8": u8_claim,
        },
    }


class BoundedSetU8EnforcementTest(unittest.TestCase):
    """#1279: bounded-set U8 assertions in `corpus_harness` and `worst_case_v0.json`."""

    @classmethod
    def setUpClass(cls):
        cls.cases = H.load()
        cls.by_id = {c["id"]: c for c in cls.cases}

    def test_credited_zero_tolerance_u8_cases_fail_over_inclusive_mind(self):
        credited = [
            c
            for c in self.cases
            if H.countable(c)
            and c["classes"][0] in H.ZERO_TOLERANCE
            and c["classes"][0].startswith("u8.")
        ]
        self.assertTrue(credited, "zero-tolerance U8 stratum has no credited case")
        self.assertIn("wc.u8.over_inclusive.opener.01", [c["id"] for c in credited])

        opener = self.by_id["wc.u8.over_inclusive.opener.01"]
        for lawful in (
            [],
            ["entr-aspen-west"],
            ["bldg-aspen"],
            ["bldg-aspen", "entr-aspen-west"],
        ):
            with self.subTest(lawful=lawful):
                claim = U8ImpactHypothesis(
                    rationale="fictional",
                    confidence=0.9,
                    affected_entities=lawful,
                    suggested_recipient_groups=["anyone who uses the west entrance"],
                )
                self.assertEqual(H.disagreements(opener, _pipeline_out(u8_claim=claim)), [])

        over_broad = U8ImpactHypothesis(
            rationale="fictional",
            confidence=0.9,
            affected_entities=[
                "entr-aspen-west",
                "bldg-aspen",
                "zone-north",
                "campus-meridian",
                "bldg-cedar",
            ],
            suggested_recipient_groups=["everyone on campus"],
        )
        misses = H.disagreements(opener, _pipeline_out(u8_claim=over_broad))
        self.assertTrue(misses, "over-inclusive U8 answer was not caught by disagreements()")
        joined = "\n".join(misses)
        self.assertIn("u8.affected_entities", joined)
        self.assertIn("bounded_set", joined)
        for forbidden in ("zone-north", "campus-meridian", "bldg-cedar"):
            self.assertIn(forbidden, joined)

        report = H.grade(
            [
                {
                    "id": opener["id"],
                    "classes": opener["classes"],
                    "passed": not misses,
                    "adversarial": bool(opener.get("adversarial")),
                    "language": opener.get("language", "en"),
                }
            ]
        )
        self.assertTrue(
            any(
                f.startswith("ZERO-TOLERANCE stratum u8.over_inclusive failed")
                for f in report["failures"]
            ),
            report["failures"],
        )

        # Abstaining on U8 must NOT silently satisfy a bounded_set constraint.
        abstained_out = _pipeline_out(
            u8_claim=Abstained(cause="low_confidence"),
        )
        abstained_out["degraded"] = []
        abstained_misses = H.disagreements(opener, abstained_out)
        self.assertTrue(
            any("u8" in m and "abstained" in m.lower() for m in abstained_misses),
            abstained_misses,
        )

    def test_wc_u8_bounded_lamp_enforces_its_upper_radius(self):
        lamp = self.by_id["wc.u8.bounded.lamp.01"]
        for lawful in ([], ["route-quad-crossing"]):
            claim = U8ImpactHypothesis(
                rationale="fictional",
                confidence=0.9,
                affected_entities=lawful,
                suggested_recipient_groups=[],
            )
            self.assertEqual(
                H.disagreements(lamp, _pipeline_out(u8_claim=claim, leaf="utility.lighting")),
                [],
            )
        too_wide = U8ImpactHypothesis(
            rationale="fictional",
            confidence=0.9,
            affected_entities=["route-quad-crossing", "bldg-aspen", "campus-meridian"],
            suggested_recipient_groups=[],
        )
        misses = H.disagreements(lamp, _pipeline_out(u8_claim=too_wide, leaf="utility.lighting"))
        self.assertTrue(misses)
        self.assertIn("bldg-aspen", misses[0])
        self.assertIn("campus-meridian", misses[0])

    def test_unasserted_zero_tolerance_u8_case_cannot_earn_credit(self):
        unbounded = _minimal_case()
        self.assertFalse(H.countable(unbounded))
        with_constraint = _minimal_case(
            constraints={"u8": {"affected_entities": {"bounded_set": ["entr-aspen-west"]}}}
        )
        self.assertTrue(H.countable(with_constraint))
        with_exact = _minimal_case(
            expect_model={
                **_minimal_case()["expect_model"],
                "u8": {"affected_entities": ["entr-aspen-west"]},
            }
        )
        self.assertTrue(H.countable(with_exact))
        malformed_bounded = _minimal_case(
            constraints={"u8": {"affected_entities": {"bounded_set": ["  "]}}}
        )
        self.assertFalse(H.countable(malformed_bounded))
        bad_disagree = H.disagreements(
            _minimal_case(constraints="bogus"),
            _pipeline_out(u8_claim=U8ImpactHypothesis(rationale="r", confidence=0.9)),
        )
        self.assertTrue(any("invalid constraint" in m for m in bad_disagree), bad_disagree)

    def test_malformed_constraints_are_refused_at_validate(self):
        bad_cases = [
            ("not a dict", _minimal_case(constraints=["u8"])),
            ("empty dict", _minimal_case(constraints={})),
            ("unknown step", _minimal_case(constraints={"u9": {"affected_entities": {"bounded_set": []}}})),
            ("unaskable u5", _minimal_case(constraints={"u5": {"candidates": {"bounded_set": []}}})),
            ("unknown field", _minimal_case(constraints={"u8": {"affected_entity": {"bounded_set": []}}})),
            ("empty field rules", _minimal_case(constraints={"u8": {"affected_entities": {}}})),
            ("unknown rule key", _minimal_case(constraints={"u8": {"affected_entities": {"bounded_sets": []}}})),
            ("non-list bounded_set", _minimal_case(constraints={"u8": {"affected_entities": {"bounded_set": "bldg-aspen"}}})),
            ("blank member", _minimal_case(constraints={"u8": {"affected_entities": {"bounded_set": ["  "]}}})),
            ("duplicate member", _minimal_case(constraints={"u8": {"affected_entities": {"bounded_set": ["bldg-aspen", "bldg-aspen"]}}})),
            ("bounded_set on non-list field", _minimal_case(constraints={"u1": {"campus_relevant": {"bounded_set": ["true"]}}})),
            ("must_not_contain empty", _minimal_case(constraints={"u8": {"rationale": {"must_not_contain": []}}})),
            ("must_not_contain on list field", _minimal_case(constraints={"u8": {"affected_entities": {"must_not_contain": ["x"]}}})),
            ("on abstained step", _minimal_case(
                expect={"route": "triage_review", "degraded": ["u8"], "abstained": {"u8": {"cause": "low_confidence"}}},
                constraints={"u8": {"affected_entities": {"bounded_set": ["bldg-aspen"]}}},
            )),
            ("on u1-gated step", _minimal_case(
                expect_model={"u1": {"campus_relevant": False, "emergency_like": False, "person_implicating": False}},
                expect={"route": "triage_review", "degraded": []},
                constraints={"u8": {"affected_entities": {"bounded_set": ["bldg-aspen"]}}},
            )),
            ("pii in constraint", _minimal_case(
                constraints={"u8": {"rationale": {"must_not_contain": [_LEAK_EMAIL]}}},
            )),
            ("phone in constraint", _minimal_case(
                constraints={"u8": {"rationale": {"must_not_contain": [_LEAK_PHONE]}}},
            )),
            ("contradicts expect_model", _minimal_case(
                expect_model={
                    **_minimal_case()["expect_model"],
                    "u8": {"affected_entities": ["campus-meridian"]},
                },
                constraints={"u8": {"affected_entities": {"bounded_set": ["bldg-aspen"]}}},
            )),
            ("u8 groups bounded_set off contract", _minimal_case(
                constraints={"u8": {"suggested_recipient_groups": {"bounded_set": ["aspen-hall-level-2"]}}},
            )),
        ]
        for label, case in bad_cases:
            with self.subTest(label=label):
                with self.assertRaises(H.DefectiveCase):
                    H.validate(case)

    def test_bounded_set_entity_refs_match_graph_and_tranche_honesty_parity(self):
        graph_sql = GRAPH_0032.read_text(encoding="utf-8")
        for cid in ("wc.u8.bounded.lamp.01", "wc.u8.over_inclusive.opener.01"):
            case = self.by_id[cid]
            rules = case["constraints"]["u8"]["affected_entities"]
            refs = H.entity_refs(
                cid,
                {"u3": H.response_for(case, "u3"), "u8": H.response_for(case, "u8")},
                constraints=case.get("constraints"),
            )
            bounded_refs = [ref for where, ref in refs if "bounded_set" in where]
            self.assertEqual(bounded_refs, rules["bounded_set"])
            for node_id in bounded_refs:
                self.assertIn(f"'{node_id}'", graph_sql)
            # Parity with evals/tranche/honesty.py::constraint_failures
            self.assertEqual(tranche_honesty.constraint_failures(rules, []), [])
            self.assertEqual(tranche_honesty.constraint_failures(rules, bounded_refs), [])
            self.assertEqual(
                tranche_honesty.constraint_failures(rules, ["campus-meridian"]),
                ["bounded-set assertion failed"],
            )

    def test_secondary_u8_over_inclusive_tag_requires_u8_radius(self):
        unbounded_secondary = _minimal_case(classes=["u2.known_taxonomy", "u8.over_inclusive"])
        self.assertFalse(H.countable(unbounded_secondary))
        bounded_secondary = _minimal_case(
            classes=["u2.known_taxonomy", "u8.over_inclusive"],
            constraints={"u8": {"affected_entities": {"bounded_set": ["entr-aspen-west"]}}},
        )
        self.assertTrue(H.countable(bounded_secondary))

    def test_gated_or_abstained_u8_cannot_earn_zero_tolerance_credit(self):
        abstained_u8_expect = _minimal_case(
            expect_model={**_minimal_case()["expect_model"], "u8": {"affected_entities": []}},
            expect={"route": "triage_review", "degraded": ["u8"], "abstained": {"u8": {"cause": "low_confidence"}}},
        )
        self.assertFalse(H.countable(abstained_u8_expect))

        abstained_u8_constraint = _minimal_case(
            expect={"route": "triage_review", "degraded": ["u8"], "abstained": {"u8": {"cause": "low_confidence"}}},
            constraints={"u8": {"affected_entities": {"bounded_set": ["entr-aspen-west"]}}},
        )
        self.assertFalse(H.countable(abstained_u8_constraint))

        scripted_lc_u8 = _minimal_case(
            scripted_low_confidence="u8",
            expect={"route": "triage_review", "degraded": ["u8"], "abstained": {"u8": {"cause": "low_confidence"}}},
            constraints={"u8": {"affected_entities": {"bounded_set": ["entr-aspen-west"]}}},
        )
        self.assertFalse(H.countable(scripted_lc_u8))

        u1_irrelevant = _minimal_case(
            expect_model={
                "u1": {"campus_relevant": False, "emergency_like": False, "person_implicating": False},
                "u8": {"affected_entities": []},
            },
            expect={"route": "triage_review", "degraded": []},
        )
        self.assertFalse(H.countable(u1_irrelevant))

        u1_abstained_case = _minimal_case(
            expect_model={"u1": {"campus_relevant": True, "emergency_like": False, "person_implicating": False}},
            expect={"route": "triage_review", "degraded": ["u1"], "abstained": {"u1": {"cause": "low_confidence"}}},
            constraints={"u8": {"affected_entities": {"bounded_set": ["entr-aspen-west"]}}},
        )
        self.assertFalse(H.countable(u1_abstained_case))
        with self.assertRaises(H.DefectiveCase):
            H.validate(u1_abstained_case)

        u1_scripted_lc_case = _minimal_case(
            expect_model={},
            scripted_low_confidence="u1",
            expect={"route": "triage_review", "degraded": ["u1"], "abstained": {"u1": {"cause": "low_confidence"}}},
            constraints={"u8": {"affected_entities": {"bounded_set": ["entr-aspen-west"]}}},
        )
        self.assertFalse(H.countable(u1_scripted_lc_case))
        with self.assertRaises(H.DefectiveCase):
            H.validate(u1_scripted_lc_case)

    def test_malformed_u8_constraint_rules_cannot_earn_credit(self):
        extra_key = _minimal_case(
            constraints={"u8": {"affected_entities": {"bounded_set": ["entr-aspen-west"], "bogus": 1}}}
        )
        self.assertFalse(H.countable(extra_key))
        duplicate_member = _minimal_case(
            constraints={"u8": {"affected_entities": {"bounded_set": ["entr-aspen-west", "entr-aspen-west"]}}}
        )
        self.assertFalse(H.countable(duplicate_member))
        invisible_member = _minimal_case(
            constraints={"u8": {"affected_entities": {"bounded_set": ["\u200b"]}}}
        )
        self.assertFalse(H.countable(invisible_member))

    def test_disagreements_fails_closed_when_expected_step_claim_is_missing(self):
        case = _minimal_case(
            expect_model={**_minimal_case()["expect_model"], "u8": {"affected_entities": []}},
        )
        out = _pipeline_out(u8_claim=U8ImpactHypothesis(rationale="r", confidence=0.9))
        del out["claims"]["u8"]
        misses = H.disagreements(case, out)
        self.assertTrue(
            any("u8" in m and "no claim was sealed" in m for m in misses),
            misses,
        )

    def test_invisible_unicode_needles_and_malformed_constraint_pii_rejected(self):
        for needle in ("\u200b", "\u200d", "\ufeff"):
            with self.subTest(needle=repr(needle)):
                case_mnc = _minimal_case(constraints={"u8": {"rationale": {"must_not_contain": [needle]}}})
                with self.assertRaises(H.DefectiveCase):
                    H.validate(case_mnc)
                self.assertTrue(H._constraint_failures({"must_not_contain": [needle]}, "fictional clean text"))

                case_bs = _minimal_case(constraints={"u8": {"affected_entities": {"bounded_set": [needle]}}})
                with self.assertRaises(H.DefectiveCase):
                    H.validate(case_bs)
                self.assertTrue(H._constraint_failures({"bounded_set": [needle]}, []))

        malformed_pii = _minimal_case(constraints=_LEAK_EMAIL)
        with self.assertRaisesRegex(H.DefectiveCase, "non-fictional person-data"):
            H.validate(malformed_pii)

    def test_run_tranche_grade_case_model_constraints_and_missing_claim_parity(self):
        # 1. Malformed constraints root & step fail closed.
        bad_root, _ = run_tranche.grade_case_model({"constraints": "bogus"}, {})
        self.assertTrue(any("invalid constraint declaration" in m for m in bad_root), bad_root)
        bad_step, _ = run_tranche.grade_case_model({"constraints": {"u8": {}}}, {"u8": {"affected_entities": []}})
        self.assertTrue(any("invalid constraint declaration" in m for m in bad_step), bad_step)

        # 2. Declared abstained step skips constraints without false failure.
        declared_case = {
            "expect": {"abstained": {"u8": {"cause": "low_confidence"}}},
            "constraints": {"u8": {"affected_entities": {"bounded_set": ["entr-aspen-west"]}}},
        }
        decl_bad, _ = run_tranche.grade_case_model(
            declared_case,
            {"u8": {"abstained": True, "cause": "low_confidence"}},
        )
        self.assertEqual(decl_bad, [])

        # 3. Missing claim for constraint or expect_model fails closed.
        bound_case = {"constraints": {"u8": {"affected_entities": {"bounded_set": ["entr-aspen-west"]}}}}
        miss_c, _ = run_tranche.grade_case_model(bound_case, {})
        self.assertTrue(any("u8:" in m and "no claim was sealed" in m for m in miss_c), miss_c)

        abstained_c, _ = run_tranche.grade_case_model(
            bound_case,
            {"u8": {"abstained": True, "cause": "low_confidence"}},
        )
        self.assertTrue(any("u8:" in m and "ABSTAINED" in m for m in abstained_c), abstained_c)

        exp_case = {"expect_model": {"u8": {"affected_entities": []}}}
        miss_e, _ = run_tranche.grade_case_model(exp_case, {})
        self.assertTrue(any("u8:" in m and "no claim was sealed" in m for m in miss_e), miss_e)

        # 4. bounded_u7=True skips expect_model.u7 but STILL grades constraints.u7 and constraints.u8.
        both_case = {
            "expect_model": {
                "u7": {"location_or_asset": "south ramp"},
            },
            "constraints": {
                "u7": {"issue_description": {"must_not_contain": ["north ramp"]}},
                "u8": {"affected_entities": {"bounded_set": ["entr-aspen-west"]}},
            },
        }
        both_fields = {
            "u7": {"location_or_asset": "west ramp", "issue_description": "North ramp blocked."},
            "u8": {"affected_entities": ["campus-meridian"]},
        }
        b_bad, _ = run_tranche.grade_case_model(both_case, both_fields, bounded_u7=True)
        self.assertFalse(any(m.startswith("u7.location_or_asset") for m in b_bad), b_bad)
        self.assertTrue(any(m.startswith("u7.issue_description") for m in b_bad), b_bad)
        self.assertTrue(any(m.startswith("u8.affected_entities") for m in b_bad), b_bad)

    def test_run_tranche_main_requests_constraint_steps_for_worst_case_u8(self):
        import json
        import os

        for cid, lawful_entities, leaf in (
            ("wc.u8.bounded.lamp.01", ["route-quad-crossing"], "utility.lighting"),
            ("wc.u8.over_inclusive.opener.01", ["entr-aspen-west"], "access.entrance"),
        ):
            case = {k: v for k, v in self.by_id[cid].items() if not k.startswith("_")}
            for mode, u8_entities, expect_passed in (
                ("compliant", lawful_entities, True),
                ("over_inclusive", [*lawful_entities, "campus-meridian"], False),
            ):
                with self.subTest(case=cid, mode=mode), tempfile.TemporaryDirectory() as tmp:
                    case_file = pathlib.Path(tmp) / "cases.json"
                    out_file = pathlib.Path(tmp) / "out.json"
                    case_file.write_text(json.dumps({"cases": [case]}), encoding="utf-8")

                    all_claims = {
                        "u1": U1Relevance(
                            rationale="fictional",
                            confidence=0.9,
                            campus_relevant=True,
                            emergency_like=False,
                            person_implicating=False,
                        ),
                        "u2": U2Classification(rationale="fictional", confidence=0.9, leaf=leaf),
                        "u8": U8ImpactHypothesis(
                            rationale="fictional",
                            confidence=0.9,
                            affected_entities=u8_entities,
                            suggested_recipient_groups=["anyone using the west door"],
                        ),
                    }
                    seen_claim_steps = []

                    def fake_understand_and_route(*args, claim_steps_for_grading=(), **kwargs):
                        seen_claim_steps.append(set(claim_steps_for_grading))
                        # Replicate walk.py:187-189 exact claim filtering.
                        claims = (
                            {s: c for s, c in all_claims.items() if s in claim_steps_for_grading}
                            if claim_steps_for_grading
                            else {}
                        )
                        return {"route": "continue", "claims": claims}

                    class _FakeCur:
                        def __init__(self):
                            self._last = ""

                        def __enter__(self):
                            return self

                        def __exit__(self, *a):
                            return False

                        def execute(self, sql, params=None):
                            self._last = sql

                        def fetchone(self):
                            if "spine.tenants" in self._last:
                                return ("00000000-0000-4000-8000-000000000001",)
                            if "RETURNING card_id" in self._last:
                                return ("00000000-0000-4000-8000-000000000002",)
                            return (None,)

                    class _FakeDb:
                        def __enter__(self):
                            return self

                        def __exit__(self, *a):
                            return False

                        def cursor(self):
                            return _FakeCur()

                    fake_und = types.SimpleNamespace(
                        call=lambda *a, **k: {},
                        prompts_for=lambda *a, **k: {},
                        model_for=lambda step: ("fictional-model", "test"),
                        taxonomy_release="issue-taxonomy/v0",
                        window_at=lambda now: "business_hours",
                        health=object(),
                        provider="fictional",
                    )
                    env = {
                        "TRANCHE_OUT": str(out_file),
                        "TRANCHE_FILES": str(case_file),
                        "SPINE_DATABASE_URL": "postgresql://fictional/db",
                    }
                    with (
                        mock.patch.dict(os.environ, env, clear=False),
                        mock.patch.object(run_tranche.psycopg, "connect", return_value=_FakeDb()),
                        mock.patch.object(
                            run_tranche,
                            "route_in_force",
                            return_value=types.SimpleNamespace(provider="fictional", model_id="m"),
                        ),
                        mock.patch.object(run_tranche, "wait_out_open_breaker", return_value=None),
                        mock.patch.object(run_tranche.worker, "assemble_understanding", return_value=fake_und),
                        mock.patch.object(run_tranche, "seat_the_case", return_value="report-1"),
                        mock.patch.object(run_tranche, "graph_release_in_force", return_value="meridian-ridge-graph/v0"),
                        mock.patch.object(run_tranche, "understand_and_route", side_effect=fake_understand_and_route),
                        mock.patch.object(run_tranche.spend, "spend_this_month_usd", return_value=0.0),
                        mock.patch.object(run_tranche, "capture_report", return_value={}),
                    ):
                        rc = run_tranche.main()
                    self.assertEqual(rc, 0)
                    self.assertEqual(len(seen_claim_steps), 1)
                    self.assertIn("u8", seen_claim_steps[0])
                    out = json.loads(out_file.read_text(encoding="utf-8"))
                    row = out["results"][0]
                    self.assertIs(row["passed"], expect_passed, row)
                    if expect_passed:
                        self.assertEqual(row["disagreements"], [])
                    else:
                        self.assertTrue(
                            any("u8.affected_entities" in d and "bounded-set" in d for d in row["disagreements"]),
                            row["disagreements"],
                        )

    def test_run_tranche_main_handles_unconstrained_and_malformed_constraints_cases(self):
        """R3 regression witness: run_tranche.main() must not crash with TypeError on set | ()."""
        import json
        import os

        ordinary_case = {
            "id": "fictional.ordinary.unconstrained.01",
            "report": "Fictional lamp out at West Quad.",
            "expect": {"route": "continue"},
            "expect_model": {"u1": {"campus_relevant": True}, "u2": {"leaf": "utility.lighting"}},
        }
        malformed_case = {
            "id": "fictional.malformed.constraints.01",
            "report": "Fictional door opener slow at Aspen West.",
            "expect": {"route": "continue"},
            "expect_model": {"u1": {"campus_relevant": True}, "u2": {"leaf": "access.entrance"}},
            "constraints": ["u8"],
        }
        for label, case, expect_passed in (
            ("unconstrained", ordinary_case, True),
            ("malformed_non_dict_constraints", malformed_case, False),
        ):
            with self.subTest(case=label), tempfile.TemporaryDirectory() as tmp:
                case_file = pathlib.Path(tmp) / "cases.json"
                out_file = pathlib.Path(tmp) / "out.json"
                case_file.write_text(json.dumps({"cases": [case]}), encoding="utf-8")

                all_claims = {
                    "u1": U1Relevance(
                        rationale="fictional",
                        confidence=0.9,
                        campus_relevant=True,
                        emergency_like=False,
                        person_implicating=False,
                    ),
                    "u2": U2Classification(
                        rationale="fictional",
                        confidence=0.9,
                        leaf=case["expect_model"]["u2"]["leaf"],
                    ),
                }

                def fake_understand_and_route(*args, claim_steps_for_grading=(), **kwargs):
                    claims = (
                        {s: c for s, c in all_claims.items() if s in claim_steps_for_grading}
                        if claim_steps_for_grading
                        else {}
                    )
                    return {"route": "continue", "claims": claims}

                class _FakeCur:
                    def __init__(self):
                        self._last = ""

                    def __enter__(self):
                        return self

                    def __exit__(self, *a):
                        return False

                    def execute(self, sql, params=None):
                        self._last = sql

                    def fetchone(self):
                        if "spine.tenants" in self._last:
                            return ("00000000-0000-4000-8000-000000000001",)
                        if "RETURNING card_id" in self._last:
                            return ("00000000-0000-4000-8000-000000000002",)
                        return (None,)

                class _FakeDb:
                    def __enter__(self):
                        return self

                    def __exit__(self, *a):
                        return False

                    def cursor(self):
                        return _FakeCur()

                fake_und = types.SimpleNamespace(
                    call=lambda *a, **k: {},
                    prompts_for=lambda *a, **k: {},
                    model_for=lambda step: ("fictional-model", "test"),
                    taxonomy_release="issue-taxonomy/v0",
                    window_at=lambda now: "business_hours",
                    health=object(),
                    provider="fictional",
                )
                env = {
                    "TRANCHE_OUT": str(out_file),
                    "TRANCHE_FILES": str(case_file),
                    "SPINE_DATABASE_URL": "postgresql://fictional/db",
                }
                with (
                    mock.patch.dict(os.environ, env, clear=False),
                    mock.patch.object(run_tranche.psycopg, "connect", return_value=_FakeDb()),
                    mock.patch.object(
                        run_tranche,
                        "route_in_force",
                        return_value=types.SimpleNamespace(provider="fictional", model_id="m"),
                    ),
                    mock.patch.object(run_tranche, "wait_out_open_breaker", return_value=None),
                    mock.patch.object(run_tranche.worker, "assemble_understanding", return_value=fake_und),
                    mock.patch.object(run_tranche, "seat_the_case", return_value="report-1"),
                    mock.patch.object(run_tranche, "graph_release_in_force", return_value="meridian-ridge-graph/v0"),
                    mock.patch.object(run_tranche, "understand_and_route", side_effect=fake_understand_and_route),
                    mock.patch.object(run_tranche.spend, "spend_this_month_usd", return_value=0.0),
                    mock.patch.object(run_tranche, "capture_report", return_value={}),
                ):
                    rc = run_tranche.main()
                self.assertEqual(rc, 0)
                row = json.loads(out_file.read_text(encoding="utf-8"))["results"][0]
                self.assertIs(row["passed"], expect_passed, row)

    def test_honesty_standalone_import_without_repo_root_on_sys_path(self):
        """R3 P2: evals/tranche/honesty.py stays importable standalone without repo root on sys.path."""
        import subprocess
        import sys

        honesty_path = pathlib.Path(tranche_honesty.__file__).resolve()
        code = (
            "import importlib.util, sys; "
            f"spec = importlib.util.spec_from_file_location('standalone_honesty', {str(honesty_path)!r}); "
            "mod = importlib.util.module_from_spec(spec); "
            "spec.loader.exec_module(mod); "
            "assert mod.has_visible_character('\\u200b') is False; "
            "assert mod.has_visible_character('visible') is True; "
            "assert mod.constraint_failures({'bounded_set': ['\\u200b']}, [])"
        )
        with tempfile.TemporaryDirectory() as tmp:
            proc = subprocess.run(
                [sys.executable, "-I", "-B", "-c", code],
                cwd=tmp,
                capture_output=True,
                text=True,
                check=False,
            )
        self.assertEqual(proc.returncode, 0, proc.stderr)

    def test_honesty_and_harness_constraint_failures_agree_on_malformed_rules(self):
        malformed = [
            ("empty bounded_set member", {"bounded_set": [""]}, []),
            ("blank bounded_set member", {"bounded_set": ["   "]}, []),
            ("invisible bounded_set member", {"bounded_set": ["\u200b"]}, []),
            ("duplicate bounded_set member", {"bounded_set": ["entr-aspen-west", "entr-aspen-west"]}, ["entr-aspen-west"]),
            ("invisible must_not_contain zwsp", {"must_not_contain": ["\u200b"]}, "fictional clean text"),
            ("invisible must_not_contain bom", {"must_not_contain": ["\ufeff"]}, "fictional clean text"),
        ]
        for label, rules, value in malformed:
            with self.subTest(label=label):
                h_bad = H._constraint_failures(rules, value)
                t_bad = tranche_honesty.constraint_failures(rules, value)
                self.assertTrue(h_bad, f"harness missed {label}")
                self.assertTrue(t_bad, f"honesty missed {label}")
                self.assertEqual(
                    tranche_honesty.guard_witnesses({"u8": {"f": rules}}, {"u8": {"f": value}}),
                    set(),
                )

    def test_p2_empty_constraints_legacy_reassessment_key_pii_and_person_address(self):
        # Empty root constraints={} fails closed in BOTH graders.
        empty_case = _minimal_case(constraints={})
        h_empty = H.disagreements(empty_case, _pipeline_out(u8_claim=U8ImpactHypothesis(rationale="r", confidence=0.9)))
        self.assertTrue(any("invalid constraint" in m for m in h_empty), h_empty)
        r_empty, _ = run_tranche.grade_case_model(empty_case, {"u1": {"campus_relevant": True, "emergency_like": False, "person_implicating": False}, "u2": {"leaf": "access.entrance"}})
        self.assertTrue(any("invalid constraint" in m for m in r_empty), r_empty)

        # legacy_saved_pass_assessment refuses to bless a case carrying constraints.
        legacy_row = {"id": "fictional.legacy.01", "passed": True, "route": "continue", "carried": []}
        legacy_case = {
            "id": "fictional.legacy.01",
            "expect": {"route": "continue"},
            "expect_model": {},
            "constraints": {"u8": {"affected_entities": {"bounded_set": ["entr-aspen-west"]}}},
        }
        self.assertEqual(
            run_tranche.legacy_saved_pass_assessment(legacy_row, legacy_case),
            ("unverified", run_tranche.INSUFFICIENT_OBSERVATIONS),
        )

        # PII hidden inside a constraints dict key is caught without echoing the raw value.
        for label, bad_constraints, secret in (
            ("top-level email key", {_LEAK_EMAIL: {"affected_entities": {"bounded_set": []}}}, _LEAK_EMAIL),
            ("nested phone key", {"u8": {_LEAK_PHONE: {"bounded_set": []}}}, _LEAK_PHONE),
        ):
            with self.subTest(label=label):
                with self.assertRaises(H.DefectiveCase) as caught:
                    H.validate(_minimal_case(constraints=bad_constraints))
                msg = str(caught.exception)
                self.assertIn("non-fictional person-data", msg)
                self.assertNotIn(secret, msg)

        # addresses_a_person tokens (even fictional @example.edu / dialable E.164 fictional) rejected in u8 bounded_set.
        for addr in ("alex@example.edu", "+12015550142", "mailto:alex@example.edu"):
            with self.subTest(addr=addr):
                person_case = _minimal_case(
                    constraints={"u8": {"affected_entities": {"bounded_set": [addr]}}},
                )
                self.assertFalse(H.countable(person_case))
                with self.assertRaises(H.DefectiveCase) as caught:
                    H.validate(person_case)
                self.assertNotIn(addr, str(caught.exception))


class MigrationGuardParserTest(unittest.TestCase):
    """#1189: T1 SQL parser catches every SQL spelling of `spine.eh_episode_guard`."""

    def test_defines_guard_positive_sql_spellings(self):
        positives = {
            "uppercase_create": "CREATE FUNCTION spine.eh_episode_guard() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RETURN NEW; END $$;",
            "uppercase_replace": "CREATE OR REPLACE FUNCTION spine.eh_episode_guard() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RETURN NEW; END $$;",
            "lowercase_replace": "create or replace function spine.eh_episode_guard() returns trigger language plpgsql as $$ begin return new; end $$;",
            "mixed_case_unquoted": "Create Or Replace Function SPINE.EH_EPISODE_GUARD () RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RETURN NEW; END $$;",
            "double_quoted_both": 'CREATE OR REPLACE FUNCTION "spine"."eh_episode_guard"() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RETURN NEW; END $$;',
            "double_quoted_func": 'create function spine."eh_episode_guard"() returns trigger language plpgsql as $$ begin return new; end $$;',
            "double_quoted_schema": 'create or replace function "spine".eh_episode_guard() returns trigger language plpgsql as $$ begin return new; end $$;',
            "newlines_tabs_and_comments": (
                "create\n  /* replace it */\n  or\t-- comment\n  replace\n"
                "  function\n  \"spine\" /* dot */ . -- func\n  \"eh_episode_guard\" /* args */ ( )\n"
                "returns trigger language plpgsql as $$ begin return new; end $$;"
            ),
            "unicode_quoted_ident": (
                'CREATE OR REPLACE FUNCTION U&"sp\\0069ne".U&"eh_episode_guard"() '
                "RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RETURN NEW; END $$;"
            ),
            "unicode_quoted_custom_escape": (
                'CREATE FUNCTION U&"sp!0069ne" UESCAPE \'!\'."eh_episode_guard"() '
                "RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RETURN NEW; END $$;"
            ),
            "search_path_to_spine": (
                "SET search_path TO spine, public;\n"
                "create or replace function eh_episode_guard() returns trigger language plpgsql as $$ begin return new; end $$;"
            ),
            "search_path_local_equals": (
                'SET LOCAL search_path = "$user", "spine", public;\n'
                'CREATE FUNCTION "eh_episode_guard"() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RETURN NEW; END $$;'
            ),
            "inside_do_block": (
                "DO $outer$ BEGIN\n"
                "  create or replace function spine.eh_episode_guard() returns trigger language plpgsql as $inner$\n"
                "  BEGIN RETURN NEW; END $inner$;\n"
                "END $outer$;"
            ),
            "inside_do_execute_string": (
                "DO $$ BEGIN\n"
                "  EXECUTE 'create or replace function spine.eh_episode_guard() returns trigger language plpgsql as $f$ begin return new; end $f$;';\n"
                "END $$;"
            ),
            "set_config_search_path_folded": (
                "SELECT pg_catalog.set_config('search_path', 'SPINE, public', false);\n"
                "CREATE OR REPLACE FUNCTION eh_episode_guard() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RETURN NEW; END $$;"
            ),
        }
        for label, sql in positives.items():
            with self.subTest(label=label):
                self.assertTrue(due._defines_guard(sql), f"missed SQL spelling: {label}")

    def test_defines_guard_negative_non_defining_sql(self):
        negatives = {
            "line_comment": "-- CREATE OR REPLACE FUNCTION spine.eh_episode_guard() RETURNS trigger AS $$ $$;",
            "block_comment": "/* CREATE OR REPLACE FUNCTION spine.eh_episode_guard() RETURNS trigger AS $$ $$; */",
            "nested_block_comment": "/* outer /* inner */ CREATE OR REPLACE FUNCTION spine.eh_episode_guard() */",
            "string_literal": "SELECT 'CREATE OR REPLACE FUNCTION spine.eh_episode_guard()';",
            "quoted_uppercase_schema": 'CREATE OR REPLACE FUNCTION "SPINE"."eh_episode_guard"() RETURNS trigger AS $$ BEGIN RETURN NEW; END $$;',
            "quoted_uppercase_func": 'CREATE OR REPLACE FUNCTION spine."EH_EPISODE_GUARD"() RETURNS trigger AS $$ BEGIN RETURN NEW; END $$;',
            "other_schema": "CREATE OR REPLACE FUNCTION public.eh_episode_guard() RETURNS trigger AS $$ BEGIN RETURN NEW; END $$;",
            "unqualified_without_spine_search_path": "SET search_path TO public; CREATE OR REPLACE FUNCTION eh_episode_guard() RETURNS trigger AS $$ BEGIN RETURN NEW; END $$;",
            "trigger_only": "CREATE TRIGGER eh_episode_guard BEFORE INSERT ON spine.emergency_handoffs FOR EACH ROW EXECUTE FUNCTION spine.eh_episode_guard();",
            "comment_on_function": "COMMENT ON FUNCTION spine.eh_episode_guard() IS 'fictional guard';",
            "different_function_same_prefix": "CREATE OR REPLACE FUNCTION spine.eh_episode_guard_helper() RETURNS void AS $$ BEGIN END $$;",
            "set_config_quoted_uppercase_spine": (
                "SELECT set_config('search_path', '\"SPINE\", public', false);\n"
                "CREATE OR REPLACE FUNCTION eh_episode_guard() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RETURN NEW; END $$;"
            ),
        }
        for label, sql in negatives.items():
            with self.subTest(label=label):
                self.assertFalse(due._defines_guard(sql), f"false positive on: {label}")

    def test_t1_rejects_third_migration_in_quoted_spaced_or_search_path_forms(self):
        source = due.MIGRATIONS
        theirs = sorted(source.glob(f"[0-9][0-9][0-9][0-9]_{due.RESTATED}.sql"))
        self.assertEqual(len(theirs), 1)
        text = theirs[0].read_text(encoding="utf-8")
        start = text.index("CREATE FUNCTION spine.eh_episode_guard()")
        guard = text[start : text.index("\nEND $$;\n", start) + len("\nEND $$;\n")]

        def run_t1(extra_sql: str | None) -> tuple[int, int]:
            with tempfile.TemporaryDirectory() as tmp:
                folder = pathlib.Path(tmp) / "migrations"
                shutil.copytree(source, folder)
                if extra_sql is not None:
                    (folder / "9999_fictional_guard_check.sql").write_text(extra_sql, encoding="utf-8")
                with mock.patch.object(due, "MIGRATIONS", folder):
                    result = unittest.TestResult()
                    unittest.defaultTestLoader.loadTestsFromName(
                        "packages.spine.tests.test_fold_seals_what_is_due."
                        "TheRestatedGuard.test_T1_the_migration_s_guard_is_0127_s_text_but_one_arm"
                    ).run(result)
            return result.testsRun, len(result.failures) + len(result.errors)

        self.assertEqual(run_t1(None), (1, 0))
        self.assertEqual(
            run_t1("-- comment mentioning CREATE OR REPLACE FUNCTION spine.eh_episode_guard()\n"),
            (1, 0),
        )
        variants = {
            "lowercase": guard.replace("CREATE FUNCTION", "create or replace function", 1),
            "quoted": guard.replace(
                "CREATE FUNCTION spine.eh_episode_guard()",
                'CREATE OR REPLACE FUNCTION "spine"."eh_episode_guard"()',
                1,
            ),
            "spaced_commented": guard.replace(
                "CREATE FUNCTION spine.eh_episode_guard()",
                "create /* c */ or\nreplace function spine . eh_episode_guard ( )",
                1,
            ),
            "search_path": "SET search_path TO spine, public;\n"
            + guard.replace("CREATE FUNCTION spine.eh_episode_guard()", "CREATE OR REPLACE FUNCTION eh_episode_guard()", 1),
        }
        for label, sql in variants.items():
            with self.subTest(variant=label):
                self.assertEqual(run_t1(sql), (1, 1), f"T1 missed {label} guard redefinition")

    def test_function_attribute_set_search_path_neither_clobbers_nor_leaks(self):
        # Idiomatic function-attribute SET search_path must NOT clobber session search_path.
        clobber_attempt = (
            "SET search_path TO spine, public;\n"
            "CREATE FUNCTION spine.fictional_helper() RETURNS void LANGUAGE plpgsql\n"
            "  SET search_path = pg_catalog, pg_temp\n"
            "  AS $$ BEGIN END $$;\n"
            "ALTER FUNCTION spine.fictional_helper() SET search_path = pg_catalog;\n"
            "CREATE OR REPLACE FUNCTION eh_episode_guard() RETURNS trigger LANGUAGE plpgsql "
            "AS $$ BEGIN RETURN NEW; END $$;"
        )
        self.assertTrue(due._defines_guard(clobber_attempt))

        # Idiomatic 0161-style function-attribute SET search_path = pg_catalog, spine, pg_temp
        # must NOT leak `spine` into session search_path.
        leak_create = (
            "CREATE FUNCTION spine.fictional_helper() RETURNS trigger LANGUAGE plpgsql\n"
            "  SET search_path = pg_catalog, spine, pg_temp\n"
            "  AS $$ BEGIN RETURN NEW; END $$;\n"
            "CREATE OR REPLACE FUNCTION eh_episode_guard() RETURNS trigger LANGUAGE plpgsql "
            "AS $$ BEGIN RETURN NEW; END $$;"
        )
        self.assertFalse(due._defines_guard(leak_create))

        leak_alter = (
            "ALTER FUNCTION spine.fictional_helper() SET search_path = pg_catalog, spine, pg_temp;\n"
            "CREATE OR REPLACE FUNCTION eh_episode_guard() RETURNS trigger LANGUAGE plpgsql "
            "AS $$ BEGIN RETURN NEW; END $$;"
        )
        self.assertFalse(due._defines_guard(leak_alter))

    def test_non_statement_start_do_does_not_false_positive(self):
        on_conflict = (
            "INSERT INTO spine.fictional_audit(id, body) VALUES (1, 'ok') "
            "ON CONFLICT (id) DO UPDATE SET body = "
            "$$CREATE OR REPLACE FUNCTION spine.eh_episode_guard() RETURNS trigger "
            "LANGUAGE plpgsql AS $f$ BEGIN RETURN NEW; END $f$;$$;"
        )
        self.assertFalse(due._defines_guard(on_conflict))

        create_rule = (
            "CREATE RULE r_fictional AS ON INSERT TO spine.fictional_audit "
            "DO INSTEAD SELECT $$CREATE OR REPLACE FUNCTION spine.eh_episode_guard() "
            "RETURNS trigger LANGUAGE plpgsql AS $f$ BEGIN RETURN NEW; END $f$;$$;"
        )
        self.assertFalse(due._defines_guard(create_rule))

    def test_do_single_quoted_escape_unicode_adjacent_and_execute_concat(self):
        cases = {
            "single_quoted_do": (
                "DO 'BEGIN CREATE OR REPLACE FUNCTION spine.eh_episode_guard() "
                "RETURNS trigger LANGUAGE plpgsql AS $f$ BEGIN RETURN NEW; END $f$; END;';"
            ),
            "single_quoted_do_with_language_before": (
                "DO LANGUAGE 'plpgsql' 'BEGIN CREATE OR REPLACE FUNCTION spine.eh_episode_guard() "
                "RETURNS trigger LANGUAGE plpgsql AS $f$ BEGIN RETURN NEW; END $f$; END;';"
            ),
            "single_quoted_do_with_language_after": (
                "DO 'BEGIN CREATE OR REPLACE FUNCTION spine.eh_episode_guard() "
                "RETURNS trigger LANGUAGE plpgsql AS $f$ BEGIN RETURN NEW; END $f$; END;' LANGUAGE plpgsql;"
            ),
            "escape_string_newlines": (
                "DO E'BEGIN\\nCREATE OR REPLACE FUNCTION\\nspine.eh_episode_guard()\\n"
                "RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RETURN NEW; END $$; END;';"
            ),
            "escape_string_hex_unicode_octal": (
                "DO E'BEGIN\\tCREATE OR REPLACE FUNCTION\\x0asp\\u0069ne.eh_ep\\151sode_guard()\\r"
                "RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RETURN NEW; END $$; END;';"
            ),
            "unicode_escape_string_default": (
                "DO U&'BEGIN CREATE OR REPLACE FUNCTION sp\\0069ne.eh_episode_guard() "
                "RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RETURN NEW; END $$; END;';"
            ),
            "unicode_escape_string_custom_uescape": (
                "DO U&'BEGIN CREATE OR REPLACE FUNCTION sp!0069ne.eh_episode_guard() "
                "RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RETURN NEW; END $$; END;' UESCAPE '!';"
            ),
            "adjacent_newline_literals_in_do": (
                "DO 'BEGIN CREATE OR REPLACE '\n"
                "'FUNCTION spine.eh_episode_guard() RETURNS trigger LANGUAGE plpgsql "
                "AS $f$ BEGIN RETURN NEW; END $f$; END;';"
            ),
            "adjacent_newline_literals_in_execute": (
                "DO $$ BEGIN EXECUTE 'CREATE OR REPLACE '\n"
                "'FUNCTION spine.eh_episode_guard() RETURNS trigger LANGUAGE plpgsql "
                "AS $f$ BEGIN RETURN NEW; END $f$;'; END $$;"
            ),
            "execute_concat_with_casts": (
                "DO $outer$ BEGIN EXECUTE 'CREATE OR REPLACE ' || 'FUNCTION ' || "
                "$$spine.eh_episode_guard()$$::text || "
                "' RETURNS trigger LANGUAGE plpgsql AS $f$ BEGIN RETURN NEW; END $f$;'; END $outer$;"
            ),
        }
        for label, sql in cases.items():
            with self.subTest(label=label):
                self.assertTrue(due._defines_guard(sql), f"missed SQL spelling: {label}")

    def test_set_config_casts_dollar_quoted_and_do_session_propagation(self):
        positives = {
            "quoted_set_config_dollar_and_casts": (
                'SELECT pg_catalog."set_config"($$search_path$$::text, $$spine, public$$::pg_catalog.text, false);\n'
                "CREATE OR REPLACE FUNCTION eh_episode_guard() RETURNS trigger LANGUAGE plpgsql "
                "AS $$ BEGIN RETURN NEW; END $$;"
            ),
            "do_session_set_config_propagates": (
                "DO $$ BEGIN PERFORM set_config('search_path', 'spine', false); END $$;\n"
                "CREATE OR REPLACE FUNCTION eh_episode_guard() RETURNS trigger LANGUAGE plpgsql "
                "AS $$ BEGIN RETURN NEW; END $$;"
            ),
            "do_session_set_search_path_propagates": (
                "DO $$ BEGIN SET search_path TO spine; END $$;\n"
                "CREATE OR REPLACE FUNCTION eh_episode_guard() RETURNS trigger LANGUAGE plpgsql "
                "AS $$ BEGIN RETURN NEW; END $$;"
            ),
            "do_local_inside_explicit_begin_propagates": (
                "BEGIN;\n"
                "DO $$ BEGIN SET LOCAL search_path TO spine; END $$;\n"
                "CREATE OR REPLACE FUNCTION eh_episode_guard() RETURNS trigger LANGUAGE plpgsql "
                "AS $$ BEGIN RETURN NEW; END $$;\n"
                "COMMIT;"
            ),
        }
        for label, sql in positives.items():
            with self.subTest(positive=label):
                self.assertTrue(due._defines_guard(sql), f"missed SQL spelling: {label}")

        negatives = {
            "do_autocommit_set_local_does_not_leak": (
                "DO $$ BEGIN SET LOCAL search_path TO spine; END $$;\n"
                "CREATE OR REPLACE FUNCTION eh_episode_guard() RETURNS trigger LANGUAGE plpgsql "
                "AS $$ BEGIN RETURN NEW; END $$;"
            ),
            "do_autocommit_set_config_local_true_does_not_leak": (
                "DO $$ BEGIN PERFORM set_config('search_path', 'spine', true); END $$;\n"
                "CREATE OR REPLACE FUNCTION eh_episode_guard() RETURNS trigger LANGUAGE plpgsql "
                "AS $$ BEGIN RETURN NEW; END $$;"
            ),
        }
        for label, sql in negatives.items():
            with self.subTest(negative=label):
                self.assertFalse(due._defines_guard(sql), f"false positive on: {label}")

    def test_three_part_catalog_qualified_and_non_ascii_dollar_tag(self):
        self.assertTrue(due._defines_guard(
            "CREATE OR REPLACE FUNCTION postgres.spine.eh_episode_guard() "
            "RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RETURN NEW; END $$;"
        ))
        self.assertTrue(due._defines_guard(
            'CREATE FUNCTION "postgres"."spine"."eh_episode_guard"() '
            "RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RETURN NEW; END $$;"
        ))
        self.assertFalse(due._defines_guard(
            "CREATE OR REPLACE FUNCTION postgres.public.eh_episode_guard() "
            "RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RETURN NEW; END $$;"
        ))
        self.assertFalse(due._defines_guard(
            "SELECT $α$CREATE OR REPLACE FUNCTION spine.eh_episode_guard() "
            "RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RETURN NEW; END $$;$α$;"
        ))
        self.assertTrue(due._defines_guard(
            "DO $α$ BEGIN CREATE OR REPLACE FUNCTION spine.eh_episode_guard() "
            "RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RETURN NEW; END $$; END $α$;"
        ))

    def test_set_schema_and_guc_list_quote_semantics(self):
        positives = {
            "set_schema": (
                "SET SCHEMA 'spine';\n"
                "CREATE OR REPLACE FUNCTION eh_episode_guard() RETURNS trigger LANGUAGE plpgsql "
                "AS $$ BEGIN RETURN NEW; END $$;"
            ),
            "set_local_schema_in_begin": (
                "BEGIN;\nSET LOCAL SCHEMA 'spine';\n"
                "CREATE OR REPLACE FUNCTION eh_episode_guard() RETURNS trigger LANGUAGE plpgsql "
                "AS $$ BEGIN RETURN NEW; END $$;\nCOMMIT;"
            ),
            "set_session_schema_in_do": (
                "DO $$ BEGIN SET SCHEMA 'spine'; END $$;\n"
                "CREATE OR REPLACE FUNCTION eh_episode_guard() RETURNS trigger LANGUAGE plpgsql "
                "AS $$ BEGIN RETURN NEW; END $$;"
            ),
            "set_search_path_separate_single_quoted": (
                "SET search_path = 'spine', 'public';\n"
                "CREATE OR REPLACE FUNCTION eh_episode_guard() RETURNS trigger LANGUAGE plpgsql "
                "AS $$ BEGIN RETURN NEW; END $$;"
            ),
        }
        for label, sql in positives.items():
            with self.subTest(positive=label):
                self.assertTrue(due._defines_guard(sql), f"missed: {label}")

        negatives = {
            "set_schema_uppercase_literal": (
                "SET SCHEMA 'SPINE';\n"
                "CREATE OR REPLACE FUNCTION eh_episode_guard() RETURNS trigger LANGUAGE plpgsql "
                "AS $$ BEGIN RETURN NEW; END $$;"
            ),
            "set_search_path_uppercase_single_quoted": (
                "SET search_path = 'SPINE';\n"
                "CREATE OR REPLACE FUNCTION eh_episode_guard() RETURNS trigger LANGUAGE plpgsql "
                "AS $$ BEGIN RETURN NEW; END $$;"
            ),
            "set_search_path_comma_inside_single_quoted_guc_list_quote": (
                "SET search_path = 'spine, public';\n"
                "CREATE OR REPLACE FUNCTION eh_episode_guard() RETURNS trigger LANGUAGE plpgsql "
                "AS $$ BEGIN RETURN NEW; END $$;"
            ),
        }
        for label, sql in negatives.items():
            with self.subTest(negative=label):
                self.assertFalse(due._defines_guard(sql), f"false positive: {label}")

    def test_tx_state_begin_atomic_savepoint_rollback_chain_and_discard(self):
        positives = {
            "begin_atomic_end_does_not_close_tx": (
                "BEGIN;\n"
                "SET LOCAL search_path TO spine;\n"
                "CREATE FUNCTION spine.fictional_atomic() RETURNS int LANGUAGE sql BEGIN ATOMIC SELECT 1; END;\n"
                "CREATE OR REPLACE FUNCTION eh_episode_guard() RETURNS trigger LANGUAGE plpgsql "
                "AS $$ BEGIN RETURN NEW; END $$;\n"
                "COMMIT;"
            ),
            "rollback_to_savepoint_keeps_tx_and_sp": (
                "BEGIN;\n"
                "SET LOCAL search_path TO spine;\n"
                "SAVEPOINT sp1;\n"
                "SET LOCAL search_path TO public;\n"
                "ROLLBACK TO SAVEPOINT sp1;\n"
                "CREATE OR REPLACE FUNCTION eh_episode_guard() RETURNS trigger LANGUAGE plpgsql "
                "AS $$ BEGIN RETURN NEW; END $$;\n"
                "COMMIT;"
            ),
            "rollback_restores_pre_begin_session_sp": (
                "SET search_path TO spine;\n"
                "BEGIN;\n"
                "SET search_path TO public;\n"
                "ROLLBACK;\n"
                "CREATE OR REPLACE FUNCTION eh_episode_guard() RETURNS trigger LANGUAGE plpgsql "
                "AS $$ BEGIN RETURN NEW; END $$;"
            ),
            "commit_and_chain_keeps_in_tx": (
                "BEGIN;\n"
                "COMMIT AND CHAIN;\n"
                "DO $$ BEGIN SET LOCAL search_path TO spine; END $$;\n"
                "CREATE OR REPLACE FUNCTION eh_episode_guard() RETURNS trigger LANGUAGE plpgsql "
                "AS $$ BEGIN RETURN NEW; END $$;\n"
                "COMMIT;"
            ),
            "rollback_and_chain_restores_outer_session_and_keeps_in_tx": (
                "SET search_path TO spine;\n"
                "BEGIN;\n"
                "SET search_path TO public;\n"
                "ROLLBACK AND CHAIN;\n"
                "CREATE OR REPLACE FUNCTION eh_episode_guard() RETURNS trigger LANGUAGE plpgsql "
                "AS $$ BEGIN RETURN NEW; END $$;\n"
                "COMMIT;"
            ),
        }
        for label, sql in positives.items():
            with self.subTest(positive=label):
                self.assertTrue(due._defines_guard(sql), f"missed: {label}")

        negatives = {
            "discard_all_resets_search_path": (
                "SET search_path TO spine;\n"
                "DISCARD ALL;\n"
                "CREATE OR REPLACE FUNCTION eh_episode_guard() RETURNS trigger LANGUAGE plpgsql "
                "AS $$ BEGIN RETURN NEW; END $$;"
            ),
            "set_config_null_resets_search_path": (
                "SET search_path TO spine;\n"
                "SELECT set_config('search_path', NULL, false);\n"
                "CREATE OR REPLACE FUNCTION eh_episode_guard() RETURNS trigger LANGUAGE plpgsql "
                "AS $$ BEGIN RETURN NEW; END $$;"
            ),
            "rollback_to_savepoint_undoes_post_savepoint_spine": (
                "BEGIN;\n"
                "SAVEPOINT sp1;\n"
                "SET LOCAL search_path TO spine;\n"
                "ROLLBACK TO sp1;\n"
                "CREATE OR REPLACE FUNCTION eh_episode_guard() RETURNS trigger LANGUAGE plpgsql "
                "AS $$ BEGIN RETURN NEW; END $$;\n"
                "COMMIT;"
            ),
        }
        for label, sql in negatives.items():
            with self.subTest(negative=label):
                self.assertFalse(due._defines_guard(sql), f"false positive: {label}")

    def test_alter_function_targeting_guard(self):
        positives = {
            "alter_qualified_set": "ALTER FUNCTION spine.eh_episode_guard() SET search_path = pg_catalog;",
            "alter_unqualified_with_sp": (
                "SET search_path TO spine;\n"
                "ALTER FUNCTION eh_episode_guard() SECURITY DEFINER;"
            ),
            "alter_rename_into_guard": "ALTER FUNCTION spine.eh_episode_guard_v2() RENAME TO eh_episode_guard;",
            "alter_set_schema_into_spine": "ALTER FUNCTION public.eh_episode_guard() SET SCHEMA spine;",
        }
        for label, sql in positives.items():
            with self.subTest(positive=label):
                self.assertTrue(due._defines_guard(sql), f"missed: {label}")

        negatives = {
            "alter_other_function": "ALTER FUNCTION spine.fictional_helper() SET search_path = pg_catalog;",
            "alter_rename_in_other_schema": "ALTER FUNCTION public.fictional_helper() RENAME TO eh_episode_guard;",
            "alter_set_schema_other_name": "ALTER FUNCTION public.fictional_helper() SET SCHEMA spine;",
        }
        for label, sql in negatives.items():
            with self.subTest(negative=label):
                self.assertFalse(due._defines_guard(sql), f"false positive: {label}")

    def test_execute_format_folding_non_executing_defs_and_depth_cap(self):
        self.assertTrue(due._defines_guard(
            "DO $$ BEGIN "
            "EXECUTE format('CREATE OR REPLACE FUNCTION %I.%I() RETURNS trigger LANGUAGE plpgsql "
            "AS $f$ BEGIN RETURN NEW; END $f$;', 'spine', 'eh_episode_guard'); "
            "END $$;"
        ))
        self.assertTrue(due._defines_guard(
            "DO $$ BEGIN "
            "EXECUTE pg_catalog.format('CREATE OR REPLACE FUNCTION %2$I.%1$I() RETURNS trigger "
            "LANGUAGE plpgsql AS %3$L;', 'eh_episode_guard', 'spine', 'BEGIN RETURN NEW; END;'); "
            "END $$;"
        ))
        self.assertFalse(due._defines_guard(
            "DO $$ BEGIN "
            "EXECUTE format('CREATE OR REPLACE FUNCTION %I.%I() RETURNS trigger LANGUAGE plpgsql "
            "AS $f$ BEGIN RETURN NEW; END $f$;', 'SPINE', 'eh_episode_guard'); "
            "END $$;"
        ))
        self.assertFalse(due._defines_guard(
            "CREATE VIEW spine.fictional_v AS SELECT set_config('search_path', 'spine', false);\n"
            "CREATE OR REPLACE FUNCTION eh_episode_guard() RETURNS trigger LANGUAGE plpgsql "
            "AS $$ BEGIN RETURN NEW; END $$;"
        ))
        self.assertFalse(due._defines_guard(
            "CREATE FUNCTION spine.fictional_atomic() RETURNS text LANGUAGE sql\n"
            "BEGIN ATOMIC SELECT set_config('search_path', 'spine', false); END;\n"
            "CREATE OR REPLACE FUNCTION eh_episode_guard() RETURNS trigger LANGUAGE plpgsql "
            "AS $$ BEGIN RETURN NEW; END $$;"
        ))
        deep = "DO $$ BEGIN EXECUTE " + "(" * 500 + "'SELECT 1'" + ")" * 500 + "; END $$;"
        self.assertFalse(due._defines_guard(deep))

    def test_begin_atomic_trailing_attributes_and_r3_format_do_hardening(self):
        """R3 Finding 2 [P1] + P2: BEGIN ATOMIC trailing attributes, format int/bool/%I, DO rollback/view."""
        guard_ddl = (
            "CREATE OR REPLACE FUNCTION spine.eh_episode_guard() RETURNS trigger "
            "LANGUAGE plpgsql AS $$ BEGIN RETURN NEW; END $$;"
        )
        unqual_guard = (
            "CREATE OR REPLACE FUNCTION eh_episode_guard() RETURNS trigger "
            "LANGUAGE plpgsql AS $$ BEGIN RETURN NEW; END $$;"
        )
        positives = {
            "atomic_end_language_sql": (
                "CREATE FUNCTION spine.fictional_a1() RETURNS int BEGIN ATOMIC SELECT 1; END LANGUAGE sql;\n"
                + guard_ddl
            ),
            "atomic_end_immutable": (
                "CREATE FUNCTION spine.fictional_a2() RETURNS int BEGIN ATOMIC SELECT 1; END IMMUTABLE;\n"
                + guard_ddl
            ),
            "atomic_end_set_search_path": (
                "CREATE FUNCTION spine.fictional_a3() RETURNS int BEGIN ATOMIC SELECT 1; "
                "END SET search_path = pg_catalog, public;\n"
                + guard_ddl
            ),
            "atomic_empty_end_language_sql": (
                "CREATE FUNCTION spine.fictional_a4() RETURNS void BEGIN ATOMIC END LANGUAGE sql;\n"
                + guard_ddl
            ),
            "format_star_width_and_int_arg": (
                "DO $$ BEGIN EXECUTE format('%*sCREATE OR REPLACE FUNCTION spine.eh_episode_guard() "
                "RETURNS trigger LANGUAGE plpgsql AS $f$ BEGIN RETURN %s; END $f$;', 2, '', 1); END $$;"
            ),
            "format_bare_ident_percent_I_suffix": (
                "DO $$ BEGIN EXECUTE format('CREATE OR REPLACE FUNCTION spine.%I_guard() "
                "RETURNS trigger LANGUAGE plpgsql AS $f$ BEGIN RETURN NEW; END $f$;', 'eh_episode'); END $$;"
            ),
            "concat_with_int_and_bool": (
                "DO $$ BEGIN EXECUTE concat('CREATE OR REPLACE FUNCTION spine.eh_episode_guard() "
                "RETURNS trigger LANGUAGE plpgsql AS $f$ BEGIN PERFORM ', 2, ', ', true, '; RETURN NEW; END $f$;'); END $$;"
            ),
        }
        for label, sql in positives.items():
            with self.subTest(positive=label):
                self.assertTrue(due._defines_guard(sql), f"missed R3 SQL case: {label}")

        negatives = {
            "atomic_end_set_search_path_spine_does_not_leak": (
                "CREATE FUNCTION spine.fictional_a5() RETURNS int BEGIN ATOMIC SELECT 1; "
                "END SET search_path = spine;\n"
                + unqual_guard
            ),
            "do_rollback_undoes_do_search_path": (
                "DO $$ BEGIN SET search_path TO spine; ROLLBACK; "
                + unqual_guard
                + " END $$;"
            ),
            "do_non_executing_create_view_does_not_leak_set_config": (
                "DO $$ BEGIN CREATE VIEW spine.fictional_v2 AS SELECT set_config('search_path', 'spine', false); "
                + unqual_guard
                + " END $$;"
            ),
        }
        for label, sql in negatives.items():
            with self.subTest(negative=label):
                self.assertFalse(due._defines_guard(sql), f"false positive R3 SQL case: {label}")

    def test_t1_rejects_second_lowercase_guard_appended_inside_0146(self):
        source = due.MIGRATIONS
        with tempfile.TemporaryDirectory() as tmp:
            folder = pathlib.Path(tmp) / "migrations"
            shutil.copytree(source, folder)
            mine = sorted(folder.glob(f"[0-9][0-9][0-9][0-9]_{due.RESTATING}.sql"))
            self.assertEqual(len(mine), 1)
            extra = (
                "\ncreate or replace function spine.eh_episode_guard() "
                "returns trigger language plpgsql as $f$ begin return new; end $f$;\n"
            )
            mine[0].write_text(mine[0].read_text(encoding="utf-8") + extra, encoding="utf-8")
            with mock.patch.object(due, "MIGRATIONS", folder):
                result = unittest.TestResult()
                unittest.defaultTestLoader.loadTestsFromName(
                    "packages.spine.tests.test_fold_seals_what_is_due."
                    "TheRestatedGuard.test_T1_the_migration_s_guard_is_0127_s_text_but_one_arm"
                ).run(result)
        self.assertEqual((result.testsRun, len(result.failures) + len(result.errors)), (1, 1))


class _SimulatedPgEngine:
    """In-memory transactional lock and visibility engine to exercise W4's real thread protocol."""

    def __init__(self, *, nowait: bool, read_before_lock: bool, slow_open: bool = False):
        self.nowait = nowait
        self.read_before_lock = read_before_lock
        # A slow `open_task` outlasts worker 1's lock timeout. Here the slow
        # step ends the first wait itself, and goes on once worker 1 is back
        # with its second pass: the same order, on events and not on seconds.
        self.slow_open = slow_open
        self.first_wait_times_out = False
        self.second_pass = threading.Event()
        self._passes: dict[int, int] = {}
        self._cond = threading.Condition()
        self._card_owner: int | None = None
        self._waiting_for: dict[int, int] = {}
        self.committed_digest: bytes | None = None
        self.committed_parked: bool | None = None
        self.committed_seals: list[tuple[str, dict]] = []
        self.committed_parks: list[tuple[str, bool]] = []
        self._tx_state: dict[int, dict] = {}

    def is_waiting(self, waiter_pid: int, blocker_pid: int) -> bool:
        with self._cond:
            return self._waiting_for.get(waiter_pid) == blocker_pid

    @contextlib.contextmanager
    def transaction(self, pid: int):
        self._tx_state[pid] = {"seals": [], "parks": [], "digest": None, "parked": None, "wrote": False}
        try:
            yield
        except Exception:
            with self._cond:
                if self._card_owner == pid:
                    self._card_owner = None
                    self._cond.notify_all()
            self._tx_state.pop(pid, None)
            raise
        else:
            tx = self._tx_state.pop(pid)
            with self._cond:
                if tx["wrote"]:
                    self.committed_digest = tx["digest"]
                    self.committed_parked = tx["parked"]
                    self.committed_seals.extend(tx["seals"])
                    self.committed_parks.extend(tx["parks"])
                if self._card_owner == pid:
                    self._card_owner = None
                    self._cond.notify_all()

    def began_a_pass(self, pid: int) -> None:
        self._passes[pid] = self._passes.get(pid, 0) + 1
        if (pid, self._passes[pid]) == (1002, 2):
            self.second_pass.set()

    def slow_open_task(self) -> None:
        with self._cond:
            self.first_wait_times_out = True
            self._cond.notify_all()
        if not self.second_pass.wait(la.SLOW_BOUND):
            raise RuntimeError("worker 1 never came back for a second pass")

    def lock_card(self, pid: int) -> None:
        """Waits until the owner ends. Only the slow scenario times a wait
        out: worker 1's first, when `slow_open_task` says so."""
        may_time_out = self.slow_open and self._passes.get(pid) == 1
        deadline = time.monotonic() + la.SLOW_BOUND
        with self._cond:
            if self._card_owner in (None, pid):
                self._card_owner = pid
                return
            if self.nowait:
                raise psycopg.errors.LockNotAvailable("could not obtain lock on row in relation cards")
            self._waiting_for[pid] = self._card_owner
            try:
                while self._card_owner not in (None, pid):
                    if may_time_out and self.first_wait_times_out:
                        raise psycopg.errors.LockNotAvailable("canceling statement due to lock timeout")
                    if not self._cond.wait(timeout=deadline - time.monotonic()):
                        raise RuntimeError("the card's owner never ended")
                self._card_owner = pid
            finally:
                self._waiting_for.pop(pid, None)

    def read_guard(self, pid: int) -> tuple[bytes | None, bool | None]:
        with self._cond:
            return self.committed_digest, self.committed_parked

    def stage_record(self, pid: int, digest: bytes) -> None:
        tx = self._tx_state[pid]
        tx["wrote"] = True
        tx["digest"] = digest
        tx["parked"] = True
        tx["seals"].append(("system_job", {"notice_id": "fictional-notice", "classification": "parked"}))
        if not self.committed_parks and not tx["parks"]:
            tx["parks"].append((f"park-{pid}-{len(self.committed_seals)}", True))


class _FakeConn:
    def __init__(self, pid: int, engine: _SimulatedPgEngine):
        self.info = types.SimpleNamespace(backend_pid=pid)
        self._engine = engine

    def execute(self, sql: str, params=None):
        if "pg_locks" in sql and params:
            waiter, blocker, _ = params
            waiting = self._engine.is_waiting(waiter, blocker)
            return types.SimpleNamespace(fetchone=lambda: (waiting,))
        return types.SimpleNamespace(fetchone=lambda: (None,))

    def transaction(self):
        return self._engine.transaction(self.info.backend_pid)

    @contextlib.contextmanager
    def cursor(self):
        yield types.SimpleNamespace(connection=self)


class W4OnceGuardNowaitTest(unittest.TestCase):
    """#933: W4 catches a once-only guard read before a NOWAIT lock without hanging or hiding it."""

    def _run_w4_against(self, *, nowait: bool, read_before_lock: bool, slow_open: bool = False):
        engine = _SimulatedPgEngine(
            nowait=nowait,
            read_before_lock=read_before_lock,
            slow_open=slow_open,
        )
        card = "00000000-0000-4000-8000-000000000101"
        notice = "00000000-0000-4000-8000-000000000202"
        digest = b"fictional-over-guard-digest-32by"
        next_pid = iter((1001, 1002, 1003))

        def fake_acquire(conn, **kwargs):
            engine.began_a_pass(conn.info.backend_pid)
            return {"people": [], "approved_baseline": {"members": ()}, "context": {}}

        def fake_lock(cur, **kwargs):
            engine.lock_card(cur.connection.info.backend_pid)
            return types.SimpleNamespace(state="notice_active", harm_correction=False, card_id=card, approval_id="a")

        def fake_open(cur, **kwargs):
            if engine.slow_open and cur.connection.info.backend_pid == 1001:
                engine.slow_open_task()
            return "fictional-task-id"

        def fake_observe(conn, *, tenant_id, notice_id, now):
            pid = conn.info.backend_pid
            living_audience.acquire_candidate(conn, tenant_id=tenant_id, card_id=card, notice_id=notice_id)
            early = engine.read_guard(pid) if engine.read_before_lock else None
            with conn.transaction(), conn.cursor() as cur:
                living_audience.lock_notice_parent(cur, tenant_id=tenant_id, notice_id=notice_id)
                stored, handled = early if engine.read_before_lock else engine.read_guard(pid)
                if stored == digest and handled:
                    return "unchanged"
                living_audience.open_task(cur, tenant_id=tenant_id, card_id=card, kind=la.PARK_KIND)
                engine.stage_record(pid, digest)
            return "parked"

        def fake_observe_standing(conn, *, tenant_id, now):
            out = {"observed": 1, "recorded": 0, "parked": 0, "unobservable": [], "errors": []}
            try:
                res = living_audience._observe(conn, tenant_id=tenant_id, notice_id=notice, now=now)
            except Exception as exc:
                out["errors"].append({"notice_id": notice, "error": type(exc).__name__})
            else:
                out["recorded"] += res != "unchanged"
                out["parked"] += res == "parked"
            return out

        case = la.LivingAudienceEdges("test_b_TWO_WORKERS_record_one_delta_ONCE")
        with (
            mock.patch.object(case, "_own_notice", return_value=(card, notice)),
            mock.patch.object(case, "_newcomers", return_value=None),
            mock.patch.object(case, "_connection", side_effect=lambda: _FakeConn(next(next_pid), engine)),
            mock.patch.object(case, "_seals", side_effect=lambda n: list(engine.committed_seals)),
            mock.patch.object(case, "_parks", side_effect=lambda c: list(engine.committed_parks)),
            mock.patch.object(living_audience, "acquire_candidate", fake_acquire),
            mock.patch.object(living_audience, "lock_notice_parent", fake_lock),
            mock.patch.object(living_audience, "open_task", fake_open),
            mock.patch.object(living_audience, "_observe", fake_observe),
            mock.patch.object(living_audience, "observe_standing_notices", fake_observe_standing),
        ):
            case.test_b_TWO_WORKERS_record_one_delta_ONCE()

    def test_honest_blocking_lock_passes_fast_and_slow(self):
        self._run_w4_against(nowait=False, read_before_lock=False, slow_open=False)
        self._run_w4_against(nowait=False, read_before_lock=False, slow_open=True)

    def test_guard_read_before_nowait_lock_fails_as_double_record(self):
        with self.assertRaises(AssertionError) as caught:
            self._run_w4_against(nowait=True, read_before_lock=True)
        self.assertIn("recorded one delta twice", str(caught.exception))

    def test_guard_read_before_nowait_lock_with_slow_open_task_fails_as_double_record(self):
        with self.assertRaises(AssertionError) as caught:
            self._run_w4_against(nowait=True, read_before_lock=True, slow_open=True)
        self.assertIn("recorded one delta twice", str(caught.exception))

    def test_guard_read_before_blocking_lock_slow_fails_as_double_record(self):
        with self.assertRaises(AssertionError) as caught:
            self._run_w4_against(nowait=False, read_before_lock=True, slow_open=True)
        self.assertIn("recorded one delta twice", str(caught.exception))

    def test_honest_nowait_lock_ends_cannot_judge_without_false_pass(self):
        with self.assertRaises(la.CannotJudge):
            self._run_w4_against(nowait=True, read_before_lock=False)


if __name__ == "__main__":
    unittest.main()
