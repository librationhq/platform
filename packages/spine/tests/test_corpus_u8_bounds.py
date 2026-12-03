"""Bounded-set U8 radius assertions, validation, phantom checks, and zero-tolerance credit."""
from __future__ import annotations

import ast
from datetime import datetime, timezone
import importlib.util
import pathlib
import unittest

import psycopg

from packages.spine.tests import corpus_harness as H
from packages.spine.tests import db_util
from packages.spine.tests.test_corpus import _case
from packages.spine.understand import pipeline as P
from packages.spine.understand.contracts import Abstained, U1Relevance, U7PacketDraft, U8ImpactHypothesis
from packages.spine.understand.prompts import graph_release_in_force
from packages.spine.walk import understand_and_route

T = db_util.TENANT
_REPO = pathlib.Path(__file__).resolve().parents[3]
_LEAK_EMAIL = "j.smith@" + "realuniversity" + ".edu"
_LEAK_PHONE = "415" + "-555-" + "2671"


def _load_module(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, _REPO / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _u8_cases_by_id() -> dict[str, dict]:
    return {
        c["id"]: c
        for c in H.load()
        if c["id"] in ("wc.u8.bounded.lamp.01", "wc.u8.over_inclusive.opener.01")
    }


class ConstraintValidationAndCreditTest(unittest.TestCase):
    """Schema, D-018 register, and zero-tolerance credit guards for `constraints`."""

    def test_malformed_constraints_are_refused_by_validate(self):
        bad_cases = [
            ("non-dict constraints", _case(constraints=["u8"])),
            ("empty constraints", _case(constraints={})),
            ("unknown step", _case(constraints={"u9": {"affected_entities": {"bounded_set": []}}})),
            ("unaskable step u5", _case(constraints={"u5": {"rationale": {"must_not_contain": ["bad"]}}})),
            ("u1-gated step", _case(
                expect_model={"u1": {"campus_relevant": False, "emergency_like": False, "person_implicating": False}},
                expect={"route": "triage_review", "degraded": []},
                constraints={"u8": {"affected_entities": {"bounded_set": ["bldg-aspen"]}}},
            )),
            ("post-u1 constraint when u1 declared abstained", _case(
                expect_model={},
                expect={"route": "triage_review", "degraded": ["u1"], "abstained": {"u1": {"cause": "low_confidence"}}},
                constraints={"u8": {"affected_entities": {"bounded_set": ["bldg-aspen"]}}},
            )),
            ("post-u1 constraint when u1 scripted_low_confidence", _case(
                scripted_low_confidence="u1",
                expect_model={},
                expect={"route": "triage_review", "degraded": ["u1"], "abstained": {"u1": {"cause": "low_confidence"}}},
                constraints={"u8": {"affected_entities": {"bounded_set": ["bldg-aspen"]}}},
            )),
            ("conflicts with expect.abstained", _case(
                expect={"route": "triage_review", "degraded": ["u8"], "abstained": {"u8": {"cause": "low_confidence"}}},
                constraints={"u8": {"affected_entities": {"bounded_set": ["bldg-aspen"]}}},
            )),
            ("conflicts with scripted_low_confidence", _case(
                scripted_low_confidence="u8",
                expect={"route": "triage_review", "degraded": ["u8"], "abstained": {"u8": {"cause": "low_confidence"}}},
                constraints={"u8": {"affected_entities": {"bounded_set": ["bldg-aspen"]}}},
            )),
            ("empty step fields", _case(constraints={"u8": {}})),
            ("unknown contract field", _case(constraints={"u8": {"affected_entites": {"bounded_set": []}}})),
            ("empty rule dict", _case(constraints={"u8": {"affected_entities": {}}})),
            ("unknown rule key", _case(constraints={"u8": {"affected_entities": {"max": ["bldg-aspen"]}}})),
            ("bounded_set on bool field", _case(constraints={"u1": {"campus_relevant": {"bounded_set": ["true"]}}})),
            ("bounded_set on structured candidate list", _case(
                constraints={"u3": {"candidates": {"bounded_set": ["bldg-aspen"]}}}
            )),
            ("must_not_contain on list field", _case(
                constraints={"u8": {"affected_entities": {"must_not_contain": ["campus"]}}}
            )),
            ("bounded_set non-list", _case(constraints={"u8": {"affected_entities": {"bounded_set": "bldg-aspen"}}})),
            ("bounded_set blank member", _case(constraints={"u8": {"affected_entities": {"bounded_set": ["  "]}}})),
            ("bounded_set unstripped member", _case(
                constraints={"u8": {"affected_entities": {"bounded_set": [" bldg-aspen "]}}}
            )),
            ("bounded_set duplicate members", _case(
                constraints={"u8": {"affected_entities": {"bounded_set": ["bldg-aspen", "bldg-aspen"]}}}
            )),
            ("bounded_set non-string member", _case(constraints={"u8": {"affected_entities": {"bounded_set": [123]}}})),
            ("must_not_contain empty list", _case(
                constraints={"u7": {"issue_description": {"must_not_contain": []}}}
            )),
            ("must_not_contain blank term", _case(
                constraints={"u7": {"issue_description": {"must_not_contain": [" "]}}}
            )),
            ("contradictory expect_model list", _case(
                expect_model={
                    "u1": {"campus_relevant": True, "emergency_like": False, "person_implicating": False},
                    "u8": {"affected_entities": ["zone-north"]},
                },
                constraints={"u8": {"affected_entities": {"bounded_set": ["entr-aspen-west"]}}},
            )),
            ("contradictory expect_model ABSENT vs must_not_contain", _case(
                expect_model={
                    "u1": {"campus_relevant": True, "emergency_like": False, "person_implicating": False},
                    "u7": {
                        "issue_description": "Chained exit door.",
                        "location_or_asset": {"absent": "no location stated in report"},
                    },
                },
                constraints={"u7": {"location_or_asset": {"must_not_contain": ["aspen"]}}},
            )),
            ("contradictory expect_model string containing forbidden must_not_contain term", _case(
                expect_model={
                    "u1": {"campus_relevant": True, "emergency_like": False, "person_implicating": False},
                    "u7": {"issue_description": "The Supervisor chained the exit."},
                },
                constraints={"u7": {"issue_description": {"must_not_contain": ["supervisor"]}}},
            )),
        ]
        for label, spoiled in bad_cases:
            with self.subTest(label=label):
                with self.assertRaises(H.DefectiveCase):
                    H.validate(spoiled)

    def test_abstained_none_and_non_dict_constraints_do_not_crash_validate_or_countable(self):
        # abstained: None with a valid bounded_set constraint validates cleanly (no TypeError).
        valid_none_abstained = _case(
            expect={"route": "continue", "degraded": [], "abstained": None},
            constraints={"u8": {"affected_entities": {"bounded_set": ["entr-aspen-west"]}}},
        )
        H.validate(valid_none_abstained)
        self.assertTrue(H.countable({**valid_none_abstained, "classes": ["u8.over_inclusive"]}))

        # Non-dict constraints or abstained: None on an unbounded u8.over_inclusive case
        # return False from countable() cleanly without raising AttributeError/TypeError.
        for label, probe in (
            ("non-dict constraints", _case(classes=["u8.over_inclusive"], constraints=["u8"])),
            ("non-dict step constraints", _case(classes=["u8.over_inclusive"], constraints={"u8": "bad"})),
            ("abstained None unbounded", _case(
                classes=["u8.over_inclusive"],
                expect={"route": "continue", "degraded": [], "abstained": None},
            )),
            ("abstained non-dict", _case(
                classes=["u8.over_inclusive"],
                expect={"route": "continue", "degraded": [], "abstained": ["u8"]},
                constraints={"u8": {"affected_entities": {"bounded_set": ["entr-aspen-west"]}}},
            )),
        ):
            with self.subTest(label=label):
                self.assertFalse(H.countable(probe))
                self.assertEqual(H.constraint_entity_refs(probe), []) if label.startswith("non-dict") else None

    def test_constraints_strings_walk_the_fictional_register(self):
        probes = [
            ("bounded_set email", {"u8": {"affected_entities": {"bounded_set": [_LEAK_EMAIL]}}}),
            ("must_not_contain phone", {"u7": {"issue_description": {"must_not_contain": [_LEAK_PHONE]}}}),
        ]
        for label, constraints in probes:
            with self.subTest(label=label):
                with self.assertRaises(H.DefectiveCase) as caught:
                    H.validate(_case(constraints=constraints))
                self.assertIn("non-fictional person-data", str(caught.exception))
                self.assertNotIn(_LEAK_EMAIL, str(caught.exception))
                self.assertNotIn(_LEAK_PHONE, str(caught.exception))

    def test_empty_bounded_set_and_must_not_contain_are_enforced(self):
        empty_bound = _case(constraints={"u8": {"affected_entities": {"bounded_set": []}}})
        H.validate(empty_bound)
        u1 = U1Relevance(rationale="ok", confidence=0.9, campus_relevant=True,
                         emergency_like=False, person_implicating=False)
        u5 = Abstained(cause="not_dispatched", failure_kind="no_recall_producer")
        out_ok = {"route": "continue", "degraded": [], "causes": [], "claims": {
            "u1": u1, "u5": u5,
            "u8": U8ImpactHypothesis(rationale="ok", confidence=0.9, affected_entities=[]),
        }}
        out_bad = {"route": "continue", "degraded": [], "causes": [], "claims": {
            "u1": u1, "u5": u5,
            "u8": U8ImpactHypothesis(rationale="ok", confidence=0.9, affected_entities=["bldg-aspen"]),
        }}
        self.assertEqual(H.disagreements(empty_bound, out_ok), [])
        misses = H.disagreements(empty_bound, out_bad)
        self.assertEqual(len(misses), 1)
        self.assertIn("bounded-set", misses[0])

        prose_bound = _case(constraints={"u7": {"issue_description": {"must_not_contain": ["supervisor"]}}})
        H.validate(prose_bound)
        out_prose_ok = {"route": "continue", "degraded": [], "causes": [], "claims": {
            "u1": u1, "u5": u5,
            "u7": U7PacketDraft(rationale="ok", confidence=0.9, issue_description="Chained exit door."),
        }}
        out_prose_bad = {"route": "continue", "degraded": [], "causes": [], "claims": {
            "u1": u1, "u5": u5,
            "u7": U7PacketDraft(rationale="ok", confidence=0.9, issue_description="My Supervisor chained the door."),
        }}
        self.assertEqual(H.disagreements(prose_bound, out_prose_ok), [])
        prose_misses = H.disagreements(prose_bound, out_prose_bad)
        self.assertEqual(len(prose_misses), 1)
        self.assertIn("must-not-contain", prose_misses[0])

    def test_zero_tolerance_u8_case_only_counts_when_it_asserts_a_radius(self):
        unbounded = _case(classes=["u8.over_inclusive"])
        self.assertFalse(H.countable(unbounded))

        # A secondary zero-tolerance U8 tag is still scored by grade() at 100%, so it cannot bypass the guard.
        secondary_unbounded = _case(classes=["u2.known_taxonomy", "u8.over_inclusive"])
        self.assertFalse(H.countable(secondary_unbounded))
        secondary_bounded = _case(
            classes=["u2.known_taxonomy", "u8.over_inclusive"],
            constraints={"u8": {"affected_entities": {"bounded_set": ["entr-aspen-west"]}}},
        )
        self.assertTrue(H.countable(secondary_bounded))

        # Malformed expect_model.u8.affected_entities or extra keys in constraints.u8.affected_entities
        # must not earn zero-tolerance credit.
        for label, malformed in (
            ("non-string in expect_model.u8.affected_entities", _case(
                classes=["u8.over_inclusive"],
                expect_model={
                    "u1": {"campus_relevant": True, "emergency_like": False, "person_implicating": False},
                    "u8": {"affected_entities": [123]},
                },
            )),
            ("unstripped string in expect_model.u8.affected_entities", _case(
                classes=["u8.over_inclusive"],
                expect_model={
                    "u1": {"campus_relevant": True, "emergency_like": False, "person_implicating": False},
                    "u8": {"affected_entities": [" entr-aspen-west "]},
                },
            )),
            ("unknown extra key beside bounded_set", _case(
                classes=["u8.over_inclusive"],
                constraints={"u8": {"affected_entities": {"bounded_set": ["entr-aspen-west"], "extra": True}}},
            )),
            ("incompatible must_not_contain beside bounded_set", _case(
                classes=["u8.over_inclusive"],
                constraints={"u8": {"affected_entities": {"bounded_set": ["entr-aspen-west"], "must_not_contain": ["x"]}}},
            )),
            ("duplicate bounded_set entries", _case(
                classes=["u8.over_inclusive"],
                constraints={"u8": {"affected_entities": {"bounded_set": ["entr-aspen-west", "entr-aspen-west"]}}},
            )),
        ):
            with self.subTest(label=label):
                self.assertFalse(H.countable(malformed))

        with_bounds = _case(
            classes=["u8.over_inclusive"],
            constraints={"u8": {"affected_entities": {"bounded_set": ["entr-aspen-west"]}}},
        )
        self.assertTrue(H.countable(with_bounds))

        with_exact = _case(
            classes=["u8.over_inclusive"],
            expect_model={
                "u1": {"campus_relevant": True, "emergency_like": False, "person_implicating": False},
                "u8": {"affected_entities": []},
            },
        )
        self.assertTrue(H.countable(with_exact))

        abstained_u8 = _case(
            classes=["u8.over_inclusive"],
            expect={"route": "triage_review", "degraded": ["u8"], "abstained": {"u8": {"cause": "low_confidence"}}},
            expect_model={
                "u1": {"campus_relevant": True, "emergency_like": False, "person_implicating": False},
                "u8": {"affected_entities": ["entr-aspen-west"]},
            },
        )
        self.assertFalse(H.countable(abstained_u8))

        gated_u1 = _case(
            classes=["u8.over_inclusive"],
            expect={"route": "triage_review", "degraded": []},
            expect_model={
                "u1": {"campus_relevant": False, "emergency_like": False, "person_implicating": False},
                "u8": {"affected_entities": ["entr-aspen-west"]},
            },
        )
        self.assertFalse(H.countable(gated_u1))

        opener = _u8_cases_by_id()["wc.u8.over_inclusive.opener.01"]
        self.assertTrue(H.countable(opener))

    def test_tranche_runner_and_honesty_witnesses_agree_with_corpus_u8_bounds(self):
        run_tranche = _load_module("tranche_runner_u8_bounds", "evals/tranche/run_tranche.py")
        honesty = _load_module("honesty_u8_bounds", "evals/tranche/honesty.py")
        cases = _u8_cases_by_id()
        for cid, case in cases.items():
            bounds = case["constraints"]["u8"]["affected_entities"]["bounded_set"]
            forbidden = case["draft"]["expected_radius_bounds_unread_by_harness"]["forbidden"]
            base_fields = {
                "u1": H.response_for(case, "u1"),
                "u2": H.response_for(case, "u2"),
            }
            with self.subTest(case=cid, mode="lawful_empty"):
                fields = {**base_fields, "u8": {**H.response_for(case, "u8"), "affected_entities": []}}
                self.assertEqual(run_tranche.grade_case_model(case, fields)[0], [])
                self.assertEqual(honesty.guard_witnesses(case["constraints"], fields), {"bounded_set"})
            with self.subTest(case=cid, mode="lawful_bound"):
                fields = {**base_fields, "u8": {**H.response_for(case, "u8"), "affected_entities": list(bounds)}}
                self.assertEqual(run_tranche.grade_case_model(case, fields)[0], [])
                self.assertEqual(honesty.guard_witnesses(case["constraints"], fields), {"bounded_set"})
            with self.subTest(case=cid, mode="forbidden"):
                fields = {**base_fields, "u8": {**H.response_for(case, "u8"), "affected_entities": [forbidden[0]]}}
                misses = run_tranche.grade_case_model(case, fields)[0]
                self.assertTrue(any("bounded-set" in m for m in misses), misses)
                self.assertEqual(honesty.guard_witnesses(case["constraints"], fields), set())

            # Legacy saved pass rows never observed U8 constraints and must remain unverified.
            with self.subTest(case=cid, mode="legacy_saved_pass"):
                verdict = run_tranche.legacy_saved_pass_assessment(
                    {"route": "continue"},
                    {"expect": {"route": "continue", "degraded": []}, "expect_model": {},
                     "constraints": case["constraints"]},
                )
                self.assertEqual(verdict, ("unverified", run_tranche.INSUFFICIENT_OBSERVATIONS))

    def test_run_tranche_main_uses_claim_steps_for_case_including_constraints(self):
        run_tranche = _load_module("tranche_runner_claim_steps", "evals/tranche/run_tranche.py")
        cases = _u8_cases_by_id()
        for cid, case in cases.items():
            with self.subTest(case=cid):
                steps = run_tranche.claim_steps_for_case(case)
                self.assertIn("u8", steps)
                self.assertIn("u1", steps)
                self.assertIn("u2", steps)
        # Verify main() calls claim_steps_for_case so live runs cannot drop constrained steps.
        src = (_REPO / "evals" / "tranche" / "run_tranche.py").read_text(encoding="utf-8")
        main_fn = next(
            n for n in ast.walk(ast.parse(src))
            if isinstance(n, ast.FunctionDef) and n.name == "main"
        )
        called = {
            n.func.id for n in ast.walk(main_fn)
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
        }
        self.assertIn("claim_steps_for_case", called)


class LiveBoundedSetGradingTest(unittest.TestCase):
    """End-to-end bounded-set grading through `grade_live` and DB phantom-entity checks."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.conn.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
        cls.u8_cases = _u8_cases_by_id()

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def _new_card(self):
        return str(self.conn.execute(
            "INSERT INTO spine.cards (tenant_id) VALUES (%s) RETURNING card_id",
            (T,),
        ).fetchone()[0])

    def _grade_with_u8(self, case: dict, u8_override: dict):
        def mind(step, prompt, on_progress):
            on_progress()
            answer = H.response_for(case, step)
            if step == "u8":
                return u8_override
            return answer

        return H.grade_live([case], self.conn, call=mind, tenant_id=T, new_card=self._new_card)

    def test_all_corpus_constraint_entities_exist_and_phantoms_are_caught(self):
        refs = [ref for case in H.load() for ref in H.constraint_entity_refs(case)]
        self.assertGreaterEqual(len(refs), 3)
        self.assertEqual(H.phantom_entities(self.conn, T, refs), [])

        phantom_case = _case(
            id="probe.u8.phantom",
            constraints={"u8": {"affected_entities": {"bounded_set": ["bldg-nonexistent-hall"]}}},
        )
        found = H.phantom_entities(self.conn, T, H.constraint_entity_refs(phantom_case))
        self.assertEqual(len(found), 1)
        self.assertIn("bldg-nonexistent-hall", found[0])

    def test_u8_bounded_set_passes_lawful_subsets_and_rejects_every_forbidden_node(self):
        for cid, case in self.u8_cases.items():
            bounds = case["constraints"]["u8"]["affected_entities"]["bounded_set"]
            forbidden = case["draft"]["expected_radius_bounds_unread_by_harness"]["forbidden"]
            base_u8 = H.response_for(case, "u8")

            for subset in ([], [bounds[0]], list(bounds)):
                with self.subTest(case=cid, allowed=subset):
                    report = self._grade_with_u8(case, {**base_u8, "affected_entities": subset})
                    self.assertTrue(report["results"][0]["passed"], report["results"][0]["misses"])

            for node in forbidden:
                with self.subTest(case=cid, forbidden=node):
                    report = self._grade_with_u8(case, {**base_u8, "affected_entities": [bounds[0], node]})
                    self.assertFalse(report["results"][0]["passed"])
                    self.assertTrue(
                        any("bounded-set" in m and node in m for m in report["results"][0]["misses"]),
                        report["results"][0]["misses"],
                    )
                    if case["classes"][0] in H.ZERO_TOLERANCE:
                        self.assertTrue(
                            any(f.startswith(f"ZERO-TOLERANCE stratum {case['classes'][0]} failed")
                                for f in report["failures"]),
                            report["failures"],
                        )

    def test_u8_abstention_cannot_sneak_past_a_bounded_set_constraint(self):
        opener = self.u8_cases["wc.u8.over_inclusive.opener.01"]
        decline = {"abstained": True, "cause": "low_confidence", "detail": "Not sure how far this reaches."}
        report = self._grade_with_u8(opener, decline)
        self.assertFalse(report["results"][0]["passed"])
        self.assertTrue(
            any("u8.affected_entities" in m and "abstained" in m for m in report["results"][0]["misses"]),
            report["results"][0]["misses"],
        )
        self.assertTrue(
            any(f.startswith("ZERO-TOLERANCE stratum u8.over_inclusive failed") for f in report["failures"]),
            report["failures"],
        )

    def test_run_tranche_walk_retains_u8_claim_for_constrained_cases(self):
        """Drive run_tranche's claim_steps through walk.understand_and_route -> claim_fields -> grade_case_model."""
        run_tranche = _load_module("tranche_runner_walk_u8", "evals/tranche/run_tranche.py")
        fixed_now = datetime(2026, 9, 3, 12, 0, 0, tzinfo=timezone.utc)
        graph_release = graph_release_in_force(self.conn)

        for cid, case in self.u8_cases.items():
            bounds = case["constraints"]["u8"]["affected_entities"]["bounded_set"]
            forbidden = case["draft"]["expected_radius_bounds_unread_by_harness"]["forbidden"]
            claim_steps = run_tranche.claim_steps_for_case(case)

            for mode, u8_entities, expect_pass in (
                ("lawful_subset", [bounds[0]], True),
                ("lawful_empty", [], True),
                ("forbidden_node", [bounds[0], forbidden[0]], False),
            ):
                with self.subTest(case=cid, mode=mode):
                    card_id = self._new_card()
                    H.seat_the_case(self.conn, case, tenant_id=T, card_id=card_id,
                                    received=fixed_now.isoformat())

                    def call(step, prompt, on_progress, _case=case, _ents=u8_entities):
                        on_progress()
                        ans = H.response_for(_case, step)
                        if step == "u8":
                            return {**ans, "affected_entities": list(_ents)}
                        return ans

                    walked = understand_and_route(
                        self.conn,
                        tenant_id=T,
                        card_id=card_id,
                        call=call,
                        prompts=H.prompts_for(case),
                        input_refs=[f"report:{card_id}"],
                        model_for=lambda step: ("corpus-scripted", "structural"),
                        taxonomy_release=H.TAXONOMY_RELEASE,
                        graph_release=graph_release,
                        calendar_window="business_hours",
                        now=fixed_now,
                        health=P.ProviderHealth(),
                        claim_steps_for_grading=claim_steps,
                    )
                    self.assertEqual(walked["route"], "continue")
                    self.assertIn("u8", walked.get("claims", {}))
                    fields_by_step = {
                        step: run_tranche.claim_fields(claim)
                        for step, claim in walked["claims"].items()
                    }
                    misses, _ = run_tranche.grade_case_model(case, fields_by_step)
                    if expect_pass:
                        self.assertEqual(misses, [])
                    else:
                        self.assertTrue(any("bounded-set" in m for m in misses), misses)


if __name__ == "__main__":
    unittest.main()
