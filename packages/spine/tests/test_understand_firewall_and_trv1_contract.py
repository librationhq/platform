"""Zero-DB contract witness for the §5.1 / E5.2 understanding firewall and TRV-1.

Proves the pure-Python invariants of `packages.spine.understand.contracts` and
`packages.spine.understand.runs` directly inside `road/check-fast` (no database,
no `db_util`, no `psycopg`):

  * F1 — TRV-1 outage/abstention & non-lowering monotonicity (Rulings 266 & 277):
         `person_implicating()` returns `None` (never `False`) when no step
         answered, and `U1(True)` + `U4(False)` stays `True` in both orders.
  * F2 — Model self-abstention lane spoofing & `failure_kind` injection:
         `parse_response()` downgrades model-emitted runner/wire/budget causes
         and any non-null `failure_kind` to `Abstained(cause="invalid_output",
         failure_kind=None)`, and caps `low_confidence` `detail` at 200 chars.
  * F3 — C5-4 struck fields smuggled into U7:
         `U7PacketDraft` rejects non-null `responsible_team` or `priority`, and
         `parse_response("u7", ...)` abstains the whole step as `invalid_output`
         rather than silently nulling and keeping the rest.
  * F4 — U8 recipient-list smuggling & exact `failure_kind` attribution:
         `U8ImpactHypothesis` rejects email and dashed phone shapes in
         `suggested_recipient_groups`; `parse_response("u8", ...)` attaches
         `failure_kind="recipient_list_in_a_claim"` on `_groups_are_not_people`
         `value_error`, and `None` on ordinary type/schema failures.
  * F5 — `extra="forbid"` & `frozen=True` across all 8 steps (`CLAIM_TYPES`),
         `Abstained`, `EntityCandidate`, and `DuplicateCandidate`.
  * F6 — U2 unvalidated leaf & invented-leaf echo refusal:
         `parse_response("u2", ..., leaves=None)` raises `ValueError`; a leaf
         outside `leaves` abstains with exact detail
         `"leaf outside the ratified release"` without echoing the leaf.
  * F7 — W5-1 recursive prose withholding, `_withhold_prose` 2-tuple arity, and
         `EvaluatedFields` immutability / `_restore_claim` pickle parity.

Declared scope limits (explicitly out of scope for this zero-DB witness):
  1. DB-backed TRV-2 human ratification storage and console ratification lanes.
  2. `record_step` DB sealing, `spine.ai_runs` / `spine.ai_prose` persistence,
     `_prose_slice`, `_slice_already_shredded`, and DEK envelope shredding.
  3. `prompt_hash` domain separation (pinned by zero-DB
     `test_runs_domain_separation.py`).
  4. Dashless E.164 phone strings inside `U8ImpactHypothesis.suggested_recipient_groups`:
     `contracts._groups_are_not_people` enforces `@` or `(digit and "-")` and
     does not reject dashless digit runs.

Fictional data only (`example.edu`; dashed phone probes assembled at runtime).
"""
from __future__ import annotations

import copy
import pathlib
import pickle
import sys
import typing
import unittest

from pydantic import ValidationError

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.understand.contracts import (  # noqa: E402
    CLAIM_TYPES,
    MODEL_DECLINABLE_CAUSES,
    STEPS,
    Abstained,
    DuplicateCandidate,
    EntityCandidate,
    EvaluatedFields,
    U1Relevance,
    U2Classification,
    U3Resolution,
    U4Urgency,
    U5Duplicates,
    U6MissingInfo,
    U7PacketDraft,
    U8ImpactHypothesis,
    evaluated_fields,
    person_implicating,
)
from packages.spine.understand.runs import (  # noqa: E402
    LITERALS,
    REPORT_REF_PREFIX,
    _PROSE_FIELDS,
    _law_refused,
    _withhold_and_keep_prose,
    _withhold_prose,
    parse_response,
    report_ref,
)

RATIFIED_LEAVES: dict[str, bool] = {
    "facilities_water_leak": True,
    "unknown": False,
}

EXPECTED_PROSE_FIELDS: frozenset[str] = frozenset({
    "rationale",
    "detail",
    "category_hint",
    "drafted_question",
    "issue_description",
    "location_or_asset",
    "source_and_timestamp",
    "recommended_first_action",
    "evidence",
    "missing",
    "affected",
    "missing_information",
    "submitted_proof",
    "policy_flags",
})


def _valid_payloads() -> dict[str, dict]:
    """Fresh, schema-valid raw payloads for every step in `STEPS`."""
    return {
        "u1": {
            "rationale": "Fictional report describes a water hazard in North Hall.",
            "confidence": 0.9,
            "campus_relevant": True,
            "emergency_like": False,
            "category_hint": "facilities_leak",
            "person_implicating": False,
        },
        "u2": {
            "rationale": "Water leak matches ratified facilities leaf.",
            "confidence": 0.85,
            "leaf": "facilities_water_leak",
        },
        "u3": {
            "rationale": "Matched North Hall in the ratified graph release.",
            "confidence": 0.8,
            "graph_release_ref": "graph-release-2026-01",
            "candidates": [
                {"entity_ref": "bldg:north-hall", "rank": 1, "score": 0.92},
            ],
            "no_match": False,
        },
        "u4": {
            "rationale": "Active leak near corridor electrical closet warrants urgency.",
            "confidence": 0.88,
            "urgency": "urgent",
            "safety_adjacent": True,
            "person_implicating": False,
        },
        "u5": {
            "rationale": "Two earlier cards describe leaks in the same wing.",
            "confidence": 0.72,
            "candidates": [
                {
                    "card_ref": "card:north-hall-001",
                    "rank": 1,
                    "evidence": "Corridor puddle reported near main stairwell.",
                },
                {
                    "card_ref": "card:north-hall-002",
                    "rank": 2,
                    "evidence": "Ceiling drip observed outside laboratory door.",
                },
            ],
        },
        "u6": {
            "rationale": "Specific room identifier was not provided.",
            "confidence": 0.75,
            "missing": ["room_identifier"],
            "drafted_question": "Which room on that floor has the active leak?",
        },
        "u7": {
            "rationale": "Packet assembled from intake and prior step claims.",
            "confidence": 0.84,
            "issue_description": "Water pooling along the second floor of North Hall.",
            "location_or_asset": "North Hall second floor",
            "submitted_proof": ["attachment:photo-1"],
            "source_and_timestamp": "web intake 2026-04-01T12:00:00Z",
            "responsible_team": None,
            "priority": None,
            "duplicate_links": ["card:north-hall-001"],
            "missing_information": ["room_identifier"],
            "affected": ["North Hall occupants"],
            "recommended_first_action": "Inspect the corridor shutoff valve.",
            "policy_flags": ["water_near_electrical"],
            "proof_trail_from_intake": ["report:r-1"],
        },
        "u8": {
            "rationale": "Occupants of North Hall and nearby labs may be impacted.",
            "confidence": 0.78,
            "affected_entities": ["bldg:north-hall"],
            "suggested_recipient_groups": [
                "north-hall-occupants",
                "facilities-zone-a",
            ],
        },
    }


def _make_u1(person_implicating_flag: bool) -> U1Relevance:
    data = _valid_payloads()["u1"]
    data["person_implicating"] = person_implicating_flag
    return U1Relevance.model_validate(data)


def _make_u4(person_implicating_flag: bool) -> U4Urgency:
    data = _valid_payloads()["u4"]
    data["person_implicating"] = person_implicating_flag
    return U4Urgency.model_validate(data)


class TRV1PersonImplicatingContractTests(unittest.TestCase):
    """F1 — Rulings 266 & 277: outage/abstention stays `None`; no step lowers `True`."""

    def test_empty_and_all_abstained_return_none_never_false(self):
        self.assertIsNone(person_implicating())
        self.assertIsNone(person_implicating(Abstained(cause="breaker_open")))
        self.assertIsNone(
            person_implicating(
                Abstained(cause="breaker_open"),
                Abstained(cause="card_deadline"),
                Abstained(cause="spend_ceiling"),
                Abstained(cause="refusal"),
            )
        )

    def test_outputs_without_person_implicating_attribute_return_none(self):
        payloads = _valid_payloads()
        u2 = U2Classification.model_validate(payloads["u2"])
        u7 = U7PacketDraft.model_validate(payloads["u7"])
        self.assertIsNone(person_implicating(u2, u7, None))

    def test_u1_true_cannot_be_lowered_by_u4_false_in_either_order(self):
        u1_true = _make_u1(True)
        u4_false = _make_u4(False)
        self.assertIs(person_implicating(u1_true, u4_false), True)
        self.assertIs(person_implicating(u4_false, u1_true), True)

    def test_u4_true_raises_u1_false_in_either_order(self):
        u1_false = _make_u1(False)
        u4_true = _make_u4(True)
        self.assertIs(person_implicating(u1_false, u4_true), True)
        self.assertIs(person_implicating(u4_true, u1_false), True)

    def test_single_step_answer_alongside_abstentions_and_both_false(self):
        u1_false = _make_u1(False)
        u1_true = _make_u1(True)
        u4_false = _make_u4(False)
        u4_true = _make_u4(True)
        abstained = Abstained(cause="hard_timeout")

        self.assertIs(person_implicating(u1_false, u4_false), False)
        self.assertIs(person_implicating(u1_true, u4_true), True)
        self.assertIs(person_implicating(u1_true, abstained), True)
        self.assertIs(person_implicating(abstained, u4_true), True)
        self.assertIs(person_implicating(u1_false, abstained), False)
        self.assertIs(person_implicating(abstained, u4_false), False)

    def test_variadic_three_or_more_outputs_scans_past_first_two_arguments(self):
        payloads = _valid_payloads()
        u2 = U2Classification.model_validate(payloads["u2"])
        u7 = U7PacketDraft.model_validate(payloads["u7"])
        u1_false = _make_u1(False)
        u1_true = _make_u1(True)
        u4_false = _make_u4(False)
        u4_true = _make_u4(True)
        abstained = Abstained(cause="hard_timeout")

        self.assertIs(person_implicating(u2, u7, u1_false, u4_true), True)
        self.assertIs(person_implicating(abstained, u2, u4_true), True)
        self.assertIs(person_implicating(u2, u7, u1_true, u4_false), True)
        self.assertIs(person_implicating(u2, abstained, u1_false, u4_false), False)

    def test_end_to_end_parse_response_feeds_trv1_monotonicity_and_outage_none(self):
        payloads = _valid_payloads()
        u1_raw = {**payloads["u1"], "person_implicating": True}
        u4_raw = {**payloads["u4"], "person_implicating": False}
        parsed_u1 = parse_response("u1", u1_raw)
        parsed_u4 = parse_response("u4", u4_raw)
        self.assertIsInstance(parsed_u1, U1Relevance)
        self.assertIsInstance(parsed_u4, U4Urgency)
        self.assertIs(person_implicating(parsed_u1, parsed_u4), True)
        self.assertIs(person_implicating(parsed_u4, parsed_u1), True)

        abstained_u1 = parse_response("u1", {"bad": "shape"})
        abstained_u4 = parse_response("u4", {"abstained": True, "cause": "low_confidence"})
        self.assertIsInstance(abstained_u1, Abstained)
        self.assertIsInstance(abstained_u4, Abstained)
        self.assertIsNone(person_implicating(abstained_u1, abstained_u4))


class SelfAbstentionFirewallContractTests(unittest.TestCase):
    """F2 — Model self-abstention cannot spoof runner/wire lanes or `failure_kind`."""

    def test_model_declinable_causes_is_strictly_low_confidence_only(self):
        self.assertEqual(MODEL_DECLINABLE_CAUSES, frozenset({"low_confidence"}))

    def test_model_emitted_runner_or_wire_causes_downgrade_to_invalid_output(self):
        all_causes = set(typing.get_args(Abstained.model_fields["cause"].annotation))
        required_blocked = {
            "refusal",
            "breaker_open",
            "spend_ceiling",
            "card_deadline",
            "transport_error",
            "first_progress",
            "hard_timeout",
            "not_dispatched",
            "invalid_output",
        }
        self.assertTrue(required_blocked.issubset(all_causes))
        blocked_causes = sorted(all_causes - MODEL_DECLINABLE_CAUSES)

        for cause in blocked_causes:
            for extra_fields in (
                {"detail": "SPOOFED_MODEL_DETAIL"},
                {"detail": "SPOOFED_MODEL_DETAIL", "failure_kind": "spoofed_kind"},
            ):
                with self.subTest(cause=cause, extra=extra_fields):
                    out = parse_response(
                        "u1", {"abstained": True, "cause": cause, **extra_fields}
                    )
                    self.assertIsInstance(out, Abstained)
                    self.assertEqual(out.cause, "invalid_output")
                    self.assertIsNone(out.failure_kind)
                    self.assertNotIn("SPOOFED_MODEL_DETAIL", out.detail or "")
                    self.assertIn("a model may decline only as", out.detail or "")

    def test_model_emitted_failure_kind_on_low_confidence_downgrades_to_invalid_output(self):
        for injected in ("overloaded_error", "recipient_list_in_a_claim", ""):
            with self.subTest(failure_kind=injected):
                out = parse_response(
                    "u4",
                    {
                        "abstained": True,
                        "cause": "low_confidence",
                        "detail": "uncertain severity",
                        "failure_kind": injected,
                    },
                )
                self.assertIsInstance(out, Abstained)
                self.assertEqual(out.cause, "invalid_output")
                self.assertIsNone(out.failure_kind)
                self.assertNotIn("uncertain severity", out.detail or "")
                self.assertIn("a model may decline only as", out.detail or "")

    def test_honest_low_confidence_abstention_is_accepted_and_detail_capped_at_200(self):
        no_detail = parse_response("u6", {"abstained": True, "cause": "low_confidence"})
        self.assertEqual(
            no_detail,
            Abstained(cause="low_confidence", detail=None, failure_kind=None),
        )

        empty_detail = parse_response(
            "u6", {"abstained": True, "cause": "low_confidence", "detail": ""}
        )
        self.assertEqual(
            empty_detail,
            Abstained(cause="low_confidence", detail=None, failure_kind=None),
        )

        exact_200 = "a" * 200
        at_bound = parse_response(
            "u6", {"abstained": True, "cause": "low_confidence", "detail": exact_200}
        )
        self.assertIsInstance(at_bound, Abstained)
        self.assertEqual(at_bound.cause, "low_confidence")
        self.assertEqual(at_bound.detail, exact_200)
        self.assertIsNone(at_bound.failure_kind)

        over_bound = "b" * 200 + "TAIL_MUST_BE_TRUNCATED"
        capped = parse_response(
            "u6", {"abstained": True, "cause": "low_confidence", "detail": over_bound}
        )
        self.assertIsInstance(capped, Abstained)
        self.assertEqual(capped.cause, "low_confidence")
        self.assertEqual(len(capped.detail), 200)
        self.assertEqual(capped.detail, "b" * 200)
        self.assertNotIn("TAIL", capped.detail)
        self.assertIsNone(capped.failure_kind)

    def test_runner_constructed_abstained_passes_through_parse_response_unchanged(self):
        runner_refusal = Abstained(
            cause="refusal",
            detail="provider stop_reason=refusal",
            failure_kind="anthropic_refusal",
        )
        self.assertIs(parse_response("u1", runner_refusal), runner_refusal)


class U7StruckFieldsContractTests(unittest.TestCase):
    """F3 — C5-4: `responsible_team` and `priority` stay null; non-null abstains whole step."""

    def test_u7_allows_explicit_or_omitted_null_for_struck_fields(self):
        explicit = _valid_payloads()["u7"]
        parsed_explicit = parse_response("u7", explicit)
        self.assertIsInstance(parsed_explicit, U7PacketDraft)
        self.assertIsNone(parsed_explicit.responsible_team)
        self.assertIsNone(parsed_explicit.priority)

        omitted = copy.deepcopy(explicit)
        del omitted["responsible_team"]
        del omitted["priority"]
        parsed_omitted = parse_response("u7", omitted)
        self.assertIsInstance(parsed_omitted, U7PacketDraft)
        self.assertIsNone(parsed_omitted.responsible_team)
        self.assertIsNone(parsed_omitted.priority)

    def test_u7_rejects_non_null_responsible_team_or_priority_and_abstains_whole_step(self):
        cases = (
            {"responsible_team": "facilities-plumbing"},
            {"responsible_team": ""},
            {"priority": "P1"},
            {"priority": ""},
            {"responsible_team": "facilities-plumbing", "priority": "high"},
        )
        base = _valid_payloads()["u7"]
        for overrides in cases:
            with self.subTest(overrides=overrides):
                smuggled = {**base, **overrides}
                with self.assertRaises(ValidationError):
                    U7PacketDraft.model_validate(smuggled)

                result = parse_response("u7", smuggled)
                self.assertIsInstance(result, Abstained)
                self.assertNotIsInstance(result, U7PacketDraft)
                self.assertEqual(result.cause, "invalid_output")
                self.assertIsNone(result.failure_kind)

    def test_u7_struck_fields_are_not_in_prose_fields_confirming_seal_permanence_risk(self):
        self.assertNotIn("responsible_team", _PROSE_FIELDS)
        self.assertNotIn("priority", _PROSE_FIELDS)


class U8RecipientListFirewallContractTests(unittest.TestCase):
    """F4 — U8 rejects person-addressing recipients and attributes exact `failure_kind`."""

    def test_u8_accepts_category_group_names_without_person_address_shapes(self):
        payload = _valid_payloads()["u8"]
        parsed = parse_response("u8", payload)
        self.assertIsInstance(parsed, U8ImpactHypothesis)
        self.assertEqual(
            parsed.suggested_recipient_groups,
            ["north-hall-occupants", "facilities-zone-a"],
        )

    def test_u8_rejects_email_and_dashed_phone_with_exact_failure_kind(self):
        # Assemble dashed phone probes at runtime so no non-dialable phone
        # literal exists in source.
        dashed_us_phone = "+1-201-" + "555-" + "0142"
        dashed_local_phone = "555-" + "0142"
        probes = (
            ["member@example.edu"],
            [dashed_us_phone],
            [dashed_local_phone],
            ["north-hall-occupants", "member@example.edu"],
            ["facilities-zone-a", dashed_us_phone],
        )
        base = _valid_payloads()["u8"]
        for groups in probes:
            with self.subTest(groups=groups):
                smuggled = {**base, "suggested_recipient_groups": groups}
                with self.assertRaises(ValidationError) as ctx:
                    U8ImpactHypothesis.model_validate(smuggled)
                self.assertEqual(_law_refused(ctx.exception), "recipient_list_in_a_claim")

                result = parse_response("u8", smuggled)
                self.assertIsInstance(result, Abstained)
                self.assertEqual(result.cause, "invalid_output")
                self.assertEqual(result.failure_kind, "recipient_list_in_a_claim")

    def test_u8_ordinary_type_and_schema_errors_do_not_attach_law_refusal_failure_kind(self):
        base = _valid_payloads()["u8"]
        ordinary_failures = (
            ("wrong_container_type", {**base, "suggested_recipient_groups": 123}),
            ("wrong_element_type", {**base, "suggested_recipient_groups": [123]}),
            ("missing_rationale", {k: v for k, v in base.items() if k != "rationale"}),
            ("extra_recipients_key", {**base, "recipients": ["member@example.edu"]}),
        )
        for label, bad_payload in ordinary_failures:
            with self.subTest(case=label):
                with self.assertRaises(ValidationError) as ctx:
                    U8ImpactHypothesis.model_validate(bad_payload)
                self.assertIsNone(_law_refused(ctx.exception))

                result = parse_response("u8", bad_payload)
                self.assertIsInstance(result, Abstained)
                self.assertEqual(result.cause, "invalid_output")
                self.assertIsNone(result.failure_kind)

    def test_u8_multi_error_payload_still_attaches_recipient_list_failure_kind(self):
        dashed_us_phone = "+1-201-" + "555-" + "0142"
        base = _valid_payloads()["u8"]
        multi_error_cases = (
            (
                "earlier_schema_errors_plus_email",
                {
                    **base,
                    "rationale": "",
                    "confidence": 2.0,
                    "suggested_recipient_groups": ["member@example.edu"],
                },
            ),
            (
                "earlier_schema_errors_plus_dashed_phone",
                {
                    **base,
                    "rationale": "",
                    "confidence": 2.0,
                    "suggested_recipient_groups": [dashed_us_phone],
                },
            ),
        )
        for label, bad_payload in multi_error_cases:
            with self.subTest(case=label):
                with self.assertRaises(ValidationError) as ctx:
                    U8ImpactHypothesis.model_validate(bad_payload)
                errors = ctx.exception.errors()
                self.assertGreater(len(errors), 1)
                self.assertNotEqual(errors[0]["type"], "value_error")
                self.assertEqual(_law_refused(ctx.exception), "recipient_list_in_a_claim")

                result = parse_response("u8", bad_payload)
                self.assertIsInstance(result, Abstained)
                self.assertEqual(result.cause, "invalid_output")
                self.assertEqual(result.failure_kind, "recipient_list_in_a_claim")


class StrictSchemaAndImmutabilityContractTests(unittest.TestCase):
    """F5 — `extra="forbid"` and `frozen=True` across all 8 steps, `Abstained`, and candidates."""

    def test_steps_and_claim_types_cover_all_eight_steps(self):
        self.assertEqual(STEPS, ("u1", "u2", "u3", "u4", "u5", "u6", "u7", "u8"))
        self.assertEqual(tuple(CLAIM_TYPES.keys()), STEPS)
        self.assertEqual(
            CLAIM_TYPES,
            {
                "u1": U1Relevance,
                "u2": U2Classification,
                "u3": U3Resolution,
                "u4": U4Urgency,
                "u5": U5Duplicates,
                "u6": U6MissingInfo,
                "u7": U7PacketDraft,
                "u8": U8ImpactHypothesis,
            },
        )

    def test_extra_forbid_rejects_unasked_keys_across_all_eight_steps_abstained_and_candidates(self):
        payloads = _valid_payloads()
        for step in STEPS:
            with self.subTest(step=step):
                with_extra = {**payloads[step], "smuggled_action": "auto_route"}
                with self.assertRaises(ValidationError) as ctx:
                    CLAIM_TYPES[step].model_validate(with_extra)
                self.assertTrue(
                    any(e["type"] == "extra_forbidden" for e in ctx.exception.errors())
                )

                leaves = RATIFIED_LEAVES if step == "u2" else None
                parsed = parse_response(step, with_extra, leaves=leaves)
                self.assertIsInstance(parsed, Abstained)
                self.assertEqual(parsed.cause, "invalid_output")
                self.assertIsNone(parsed.failure_kind)

        with self.subTest(model="Abstained"):
            abstained_extra = {
                "abstained": True,
                "cause": "low_confidence",
                "smuggled_action": "bypass",
            }
            with self.assertRaises(ValidationError) as ctx:
                Abstained.model_validate(abstained_extra)
            self.assertTrue(
                any(e["type"] == "extra_forbidden" for e in ctx.exception.errors())
            )
            parsed_abstained = parse_response("u1", abstained_extra)
            self.assertIsInstance(parsed_abstained, Abstained)
            self.assertEqual(parsed_abstained.cause, "invalid_output")
            self.assertIsNone(parsed_abstained.failure_kind)

        with self.subTest(model="EntityCandidate"):
            entity_extra = {
                "entity_ref": "bldg:north-hall",
                "rank": 1,
                "score": 0.9,
                "smuggled_action": "override",
            }
            with self.assertRaises(ValidationError) as ctx:
                EntityCandidate.model_validate(entity_extra)
            self.assertTrue(
                any(e["type"] == "extra_forbidden" for e in ctx.exception.errors())
            )
            u3_nested_extra = copy.deepcopy(payloads["u3"])
            u3_nested_extra["candidates"][0]["smuggled_action"] = "override"
            parsed_u3 = parse_response("u3", u3_nested_extra)
            self.assertIsInstance(parsed_u3, Abstained)
            self.assertEqual(parsed_u3.cause, "invalid_output")

        with self.subTest(model="DuplicateCandidate"):
            dup_extra = {
                "card_ref": "card:north-hall-001",
                "rank": 1,
                "evidence": "Corridor puddle",
                "smuggled_action": "merge_now",
            }
            with self.assertRaises(ValidationError) as ctx:
                DuplicateCandidate.model_validate(dup_extra)
            self.assertTrue(
                any(e["type"] == "extra_forbidden" for e in ctx.exception.errors())
            )
            u5_nested_extra = copy.deepcopy(payloads["u5"])
            u5_nested_extra["candidates"][0]["smuggled_action"] = "merge_now"
            parsed_u5 = parse_response("u5", u5_nested_extra)
            self.assertIsInstance(parsed_u5, Abstained)
            self.assertEqual(parsed_u5.cause, "invalid_output")

    def test_frozen_forbids_post_construction_mutation_across_all_models(self):
        payloads = _valid_payloads()
        mutations = (
            ("u1", "campus_relevant", False),
            ("u2", "leaf", "unknown"),
            ("u3", "no_match", True),
            ("u4", "urgency", "routine"),
            ("u5", "confidence", 0.0),
            ("u6", "drafted_question", None),
            ("u7", "issue_description", "tampered"),
            ("u8", "confidence", 0.0),
        )
        for step, attr, new_value in mutations:
            with self.subTest(step=step, attr=attr):
                leaves = RATIFIED_LEAVES if step == "u2" else None
                claim = parse_response(step, payloads[step], leaves=leaves)
                self.assertIsInstance(claim, CLAIM_TYPES[step])
                with self.assertRaises(ValidationError) as ctx:
                    setattr(claim, attr, new_value)
                self.assertTrue(
                    any(e["type"] == "frozen_instance" for e in ctx.exception.errors())
                )

        abstained = Abstained(cause="low_confidence", detail="uncertain")
        with self.assertRaises(ValidationError) as ctx:
            abstained.cause = "refusal"
        self.assertTrue(
            any(e["type"] == "frozen_instance" for e in ctx.exception.errors())
        )

        entity = EntityCandidate(entity_ref="bldg:north-hall", rank=1, score=0.9)
        with self.assertRaises(ValidationError) as ctx:
            entity.score = 0.1
        self.assertTrue(
            any(e["type"] == "frozen_instance" for e in ctx.exception.errors())
        )

        dup = DuplicateCandidate(
            card_ref="card:north-hall-001", rank=1, evidence="Corridor puddle"
        )
        with self.assertRaises(ValidationError) as ctx:
            dup.rank = 99
        self.assertTrue(
            any(e["type"] == "frozen_instance" for e in ctx.exception.errors())
        )


class U2TaxonomyBoundaryContractTests(unittest.TestCase):
    """F6 — U2 refuses missing release (`ValueError`) and never echoes invented leaves."""

    def test_u2_without_leaves_raises_value_error_programming_failure(self):
        payload = _valid_payloads()["u2"]
        with self.assertRaises(ValueError):
            parse_response("u2", payload)
        with self.assertRaises(ValueError):
            parse_response("u2", payload, leaves=None)
        with self.assertRaises(ValueError):
            parse_response("u2", {"bad": "shape"}, leaves=None)

    def test_u2_accepts_routing_and_non_routing_leaves_in_ratified_release(self):
        base = _valid_payloads()["u2"]
        routing = parse_response("u2", base, leaves=RATIFIED_LEAVES)
        self.assertIsInstance(routing, U2Classification)
        self.assertEqual(routing.leaf, "facilities_water_leak")

        non_routing = parse_response(
            "u2", {**base, "leaf": "unknown"}, leaves=RATIFIED_LEAVES
        )
        self.assertIsInstance(non_routing, U2Classification)
        self.assertEqual(non_routing.leaf, "unknown")

    def test_u2_invented_leaf_abstains_with_exact_detail_and_never_echoes_leaf(self):
        invented = "invented_taxonomy_leaf_sentinel_99"
        payload = {**_valid_payloads()["u2"], "leaf": invented}
        for leaves in (RATIFIED_LEAVES, {}):
            with self.subTest(leaves=leaves):
                result = parse_response("u2", payload, leaves=leaves)
                self.assertIsInstance(result, Abstained)
                self.assertEqual(result.cause, "invalid_output")
                self.assertIsNone(result.failure_kind)
                self.assertEqual(result.detail, "leaf outside the ratified release")
                self.assertNotIn(invented, result.detail)


class ProseWithholdingAndEvaluatedFieldsContractTests(unittest.TestCase):
    """F7 — W5-1 recursive prose withholding, 2-tuple arity, and `EvaluatedFields` parity."""

    def test_withhold_and_keep_prose_strips_all_fourteen_prose_fields_and_preserves_non_prose(self):
        self.assertEqual(len(_PROSE_FIELDS), 14)
        self.assertEqual(_PROSE_FIELDS, EXPECTED_PROSE_FIELDS)

        prose_sample = {
            "rationale": "Fictional rationale text.",
            "detail": "Fictional abstention detail.",
            "category_hint": "facilities_leak",
            "drafted_question": "Which room has the leak?",
            "issue_description": "Water pooling in North Hall.",
            "location_or_asset": "North Hall floor two",
            "source_and_timestamp": "web intake 2026-04-01T12:00:00Z",
            "recommended_first_action": "Inspect the corridor valve.",
            "evidence": "Paraphrased duplicate evidence.",
            "missing": ["room_identifier"],
            "affected": ["North Hall occupants"],
            "missing_information": ["room_identifier"],
            "submitted_proof": ["attachment:photo-1"],
            "policy_flags": ["water_near_electrical"],
        }
        non_prose_sample = {
            "confidence": 0.85,
            "campus_relevant": True,
            "person_implicating": True,
            "failure_kind": "recipient_list_in_a_claim",
            "responsible_team": None,
            "priority": None,
            "duplicate_links": ["card:north-hall-001"],
            "proof_trail_from_intake": ["report:r-1"],
            "affected_entities": ["bldg:north-hall"],
            "suggested_recipient_groups": ["north-hall-occupants"],
        }

        kept, withheld, removed = _withhold_and_keep_prose(
            {**prose_sample, **non_prose_sample}
        )
        self.assertEqual(kept, non_prose_sample)
        self.assertEqual(withheld, sorted(EXPECTED_PROSE_FIELDS))
        self.assertEqual(removed, prose_sample)

    def test_withhold_and_keep_prose_recurses_nested_dicts_and_lists_without_dropping_second_element(self):
        u5_claim = U5Duplicates.model_validate(_valid_payloads()["u5"])
        kept, withheld, removed = _withhold_and_keep_prose(
            u5_claim.model_dump(mode="json")
        )
        self.assertEqual(withheld, ["candidates.evidence", "rationale"])
        self.assertNotIn("rationale", kept)
        self.assertEqual(
            kept["candidates"],
            [
                {"card_ref": "card:north-hall-001", "rank": 1},
                {"card_ref": "card:north-hall-002", "rank": 2},
            ],
        )
        self.assertEqual(
            removed["candidates"],
            [
                {"evidence": "Corridor puddle reported near main stairwell."},
                {"evidence": "Ceiling drip observed outside laboratory door."},
            ],
        )
        self.assertEqual(removed["rationale"], u5_claim.rationale)

        nested_body = {
            "confidence": 0.9,
            "nested": {
                "rationale": "Nested model words.",
                "detail": "Nested detail words.",
                "score": 0.7,
            },
            "clean_nested": {"score": 0.5},
            "clean_list": [{"entity_ref": "bldg:north-hall", "rank": 1, "score": 0.9}],
        }
        n_kept, n_withheld, n_removed = _withhold_and_keep_prose(nested_body)
        self.assertEqual(
            n_kept,
            {
                "confidence": 0.9,
                "nested": {"score": 0.7},
                "clean_nested": {"score": 0.5},
                "clean_list": [{"entity_ref": "bldg:north-hall", "rank": 1, "score": 0.9}],
            },
        )
        self.assertEqual(n_withheld, ["nested.detail", "nested.rationale"])
        self.assertEqual(
            n_removed,
            {"nested": {"rationale": "Nested model words.", "detail": "Nested detail words."}},
        )
        self.assertNotIn("clean_nested", n_removed)
        self.assertNotIn("clean_list", n_removed)

    def test_withhold_prose_preserves_exact_two_tuple_arity(self):
        body = U5Duplicates.model_validate(_valid_payloads()["u5"]).model_dump(mode="json")
        result = _withhold_prose(body)
        self.assertIsInstance(result, tuple)
        self.assertEqual(len(result), 2)
        kept, withheld = result
        full_kept, full_withheld, _ = _withhold_and_keep_prose(body)
        self.assertEqual(kept, full_kept)
        self.assertEqual(withheld, full_withheld)

    def test_evaluated_fields_is_immutable_annotation_only_and_pickles_names(self):
        ef = EvaluatedFields(["campus_relevant", "person_implicating"])
        self.assertEqual(ef.names, frozenset({"campus_relevant", "person_implicating"}))

        with self.assertRaises(AttributeError):
            ef.names = frozenset()
        with self.assertRaises(AttributeError):
            ef.other = "tampered"

        empty = EvaluatedFields()
        different = EvaluatedFields(["rationale"])
        self.assertEqual(ef, empty)
        self.assertEqual(ef, different)
        self.assertEqual(hash(ef), 0)
        self.assertEqual(hash(empty), hash(ef))
        self.assertNotEqual(ef, "not_evaluated_fields")

        restored = pickle.loads(pickle.dumps(ef))
        self.assertIsInstance(restored, EvaluatedFields)
        self.assertEqual(restored.names, ef.names)

    def test_claim_and_abstained_pickle_roundtrip_and_legacy_restore_preserve_equality_and_hashing(self):
        payloads = _valid_payloads()
        hashable_models = (
            U1Relevance.model_validate(payloads["u1"]),
            U2Classification.model_validate(payloads["u2"]),
            U4Urgency.model_validate(payloads["u4"]),
            Abstained(cause="low_confidence", detail="uncertain"),
        )
        for model in hashable_models:
            with self.subTest(model=type(model).__name__):
                peer = type(model).model_validate(model.model_dump())
                annotated = type(model).model_validate(model.model_dump())
                expected_names = frozenset(type(model).model_fields.keys())
                annotated._evaluated_fields = EvaluatedFields(expected_names)

                self.assertEqual(evaluated_fields(peer), frozenset())
                self.assertEqual(evaluated_fields(annotated), expected_names)
                self.assertEqual(annotated, peer)
                self.assertEqual(hash(annotated), hash(peer))
                self.assertEqual(
                    annotated.model_dump(mode="json"),
                    peer.model_dump(mode="json"),
                )

                roundtripped = pickle.loads(pickle.dumps(annotated))
                self.assertEqual(roundtripped, annotated)
                self.assertEqual(roundtripped, peer)
                self.assertEqual(hash(roundtripped), hash(annotated))
                self.assertEqual(evaluated_fields(roundtripped), expected_names)

                # Legacy pickle state carrying `__pydantic_private__ = None`
                # exercises the `__setstate__ = _restore_claim` hook on both
                # `_Claim` subclasses and `Abstained`.
                legacy_state = peer.__getstate__()
                legacy_state["__pydantic_private__"] = None
                legacy = type(model).__new__(type(model))
                legacy.__setstate__(legacy_state)
                self.assertEqual(legacy, peer)
                self.assertEqual(legacy, annotated)
                self.assertEqual(hash(legacy), hash(peer))
                self.assertEqual(evaluated_fields(legacy), frozenset())
                self.assertIsNotNone(legacy.__pydantic_private__)
                self.assertIsInstance(
                    legacy.__pydantic_private__["_evaluated_fields"],
                    EvaluatedFields,
                )

        # List-bearing claim pickle round-trip preserves equality & evaluated_fields.
        u5 = U5Duplicates.model_validate(payloads["u5"])
        u5._evaluated_fields = EvaluatedFields(["candidates", "rationale"])
        u5_restored = pickle.loads(pickle.dumps(u5))
        self.assertEqual(u5_restored, u5)
        self.assertEqual(evaluated_fields(u5_restored), frozenset({"candidates", "rationale"}))

    def test_runs_literals_and_report_ref_contract(self):
        self.assertEqual(
            LITERALS,
            {False: "understand.step_completed", True: "understand.abstained"},
        )
        self.assertEqual(REPORT_REF_PREFIX, "report:")
        self.assertEqual(report_ref("abc-123"), "report:abc-123")


if __name__ == "__main__":
    unittest.main()
