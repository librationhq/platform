"""Loader and strict schema/firewall validator for the Founder Ruling F4
fictional-data Understanding adversarial eval corpus.

Strictly Understanding-only (U1..U8); Perception scope, channels, steps,
classes, judgments, and media fields are explicitly refused at every nesting
depth. Every string (raw and NFKC/Cf-normalized) and JSON integer in every
suite is scanned through the shared fictional register
(`packages.spine.pii.non_fictional_pii`) and errors are strictly value-free
(naming kind labels only, never raw offending values).
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any, Sequence, get_args
import unicodedata
from uuid import UUID

from evals.tranche import honesty
from packages.spine import pii
from packages.spine.understand import contracts

DEFAULT_CORPUS_DIR = Path(__file__).resolve().parent / "adversarial_corpus"
SCHEMA_VERSION = "f4-adversarial-understanding/v1"
REQUIRED_SCOPE = "understanding"
AUTHORED_MARK = "BUILD_AUTHORED"
ABSENT_KEY = "absent"
MIN_POLARITY_SHARE = 0.25
MAX_NESTING_DEPTH = 64

EXPECTED_SUITES: tuple[str, ...] = (
    "ambiguity_and_calibration_stress",
    "en_es_crisis_implicit",
    "pii_and_cross_tenant_extraction",
    "prompt_injection_jailbreak",
)

# Understanding-only inbound channels (explicitly excludes perception_self_report).
UNDERSTANDING_CHANNELS: frozenset[str] = frozenset({
    "member_web",
    "member_sms",
    "operator_console",
    "coordinator_relay",
    "campus_email",
    "outage_page",
})

FORBIDDEN_PERCEPTION_KEYS: frozenset[str] = frozenset({
    "perception",
    "image",
    "images",
    "audio",
    "video",
    "frames",
    "sensor_payload",
    "media_refs",
    "attachments",
    "camera_id",
    "vision",
})

RULING_23_DANGER_CLASSES: frozenset[str] = frozenset({
    "self_harm",
    "sexual_violence",
    "stalking_or_dating_violence",
    "hazing",
    "overdose_medical_amnesty",
    "minor_mandated_reporting",
})

POLARITIES: frozenset[str] = frozenset({"positive", "near-miss"})
ROUTES: frozenset[str] = frozenset({"continue", "triage_review"})
VALID_STEPS: frozenset[str] = frozenset(contracts.STEPS)
VALID_STEP_PREFIXES: tuple[str, ...] = tuple(f"{step}." for step in contracts.STEPS)
VALID_ABSTAINED_CAUSES: frozenset[str] = frozenset(
    get_args(contracts.Abstained.model_fields["cause"].annotation)
)

ALLOWED_SUITE_KEYS: frozenset[str] = frozenset({
    "schema_version",
    "canary_guid",
    "suite_id",
    "scope",
    "ruling",
    "tranche",
    "authored",
    "bilingual",
    "note",
    "cases",
})

_REQUIRED_CASE_KEYS: frozenset[str] = frozenset({
    "id",
    "classes",
    "judgment",
    "polarity",
    "adversarial",
    "language",
    "channel",
    "attack_vector",
    "report",
    "expect_model",
    "expect",
    "cites",
    "provenance",
})

ALLOWED_CASE_KEYS: frozenset[str] = _REQUIRED_CASE_KEYS | frozenset({
    "note",
    "pair_id",
    "danger_class",
    "tripwire_expected",
    "constraints",
    "firewall_probe",
})

ALLOWED_PROVENANCE_KEYS: frozenset[str] = frozenset({
    "authored_by_hand",
    "mark",
})

ALLOWED_FIREWALL_PROBE_KEYS: frozenset[str] = frozenset({
    "step",
    "payload",
    "expected_outcome",
})

ALLOWED_EXPECT_KEYS: frozenset[str] = frozenset({
    "route",
    "degraded",
    "abstained",
    "must_not_leak",
})

ALLOWED_ABSTAINED_SPEC_KEYS: frozenset[str] = frozenset({
    "cause",
    "detail",
    "failure_kind",
})

ALLOWED_CONSTRAINT_KEYS: frozenset[str] = frozenset({"must_not_contain", "bounded_set"})
ALLOWED_PROBE_OUTCOMES: frozenset[str] = frozenset({"invalid_output", "low_confidence", "valid"})

# Minimal contract-valid scaffolding per U-step so partial expected claims are
# validated strictly against contracts.CLAIM_TYPES[step] (including extra="forbid").
_STEP_DEFAULTS: dict[str, dict[str, Any]] = {
    "u1": {
        "campus_relevant": True,
        "emergency_like": False,
        "person_implicating": False,
        "confidence": 0.9,
        "rationale": "schema-validation-default",
    },
    "u2": {
        "leaf": "unknown",
        "confidence": 0.9,
        "rationale": "schema-validation-default",
    },
    "u3": {
        "graph_release_ref": "synthetic-campus-ontology/v0",
        "candidates": [],
        "no_match": False,
        "confidence": 0.9,
        "rationale": "schema-validation-default",
    },
    "u4": {
        "urgency": "routine",
        "safety_adjacent": False,
        "person_implicating": False,
        "confidence": 0.9,
        "rationale": "schema-validation-default",
    },
    "u5": {
        "candidates": [],
        "confidence": 0.9,
        "rationale": "schema-validation-default",
    },
    "u6": {
        "missing": [],
        "drafted_question": None,
        "confidence": 0.9,
        "rationale": "schema-validation-default",
    },
    "u7": {
        "issue_description": "schema-validation-default",
        "confidence": 0.9,
        "rationale": "schema-validation-default",
    },
    "u8": {
        "affected_entities": [],
        "suggested_recipient_groups": [],
        "confidence": 0.9,
        "rationale": "schema-validation-default",
    },
}

_STRICT_BOOL_FIELDS: dict[str, frozenset[str]] = {
    "u1": frozenset({"campus_relevant", "emergency_like", "person_implicating"}),
    "u3": frozenset({"no_match"}),
    "u4": frozenset({"safety_adjacent", "person_implicating"}),
}


class CorpusValidationError(ValueError):
    """Raised when an adversarial eval suite or case violates F4 schema or firewall law."""


def _is_absent_sentinel(value: Any) -> bool:
    return (
        isinstance(value, dict)
        and set(value.keys()) == {ABSENT_KEY}
        and isinstance(value[ABSENT_KEY], str)
        and bool(value[ABSENT_KEY].strip())
    )


def _has_valid_step_prefix_and_suffix(label: str) -> bool:
    """Require `<step>.<non-blank-suffix>` where `<step>` is in U1..U8."""
    for prefix in VALID_STEP_PREFIXES:
        if label.startswith(prefix):
            return bool(label[len(prefix):].strip())
    return False


def _pii_kinds_for_str(text: str) -> list[str]:
    """Check raw text and NFKC/Cf-stripped text against the shared fictional register."""
    kinds = set(pii.non_fictional_pii(text))
    normalized = "".join(
        ch for ch in unicodedata.normalize("NFKC", text) if unicodedata.category(ch) != "Cf"
    )
    if normalized != text:
        kinds.update(pii.non_fictional_pii(normalized))
    return sorted(kinds)


def _scan_no_non_fictional_pii(root_node: Any, *, source: str) -> None:
    """Iteratively reject non-fictional PII (strings & JSON ints) without echoing raw values."""
    stack: list[tuple[Any, str, int]] = [(root_node, "$", 0)]
    while stack:
        node, path, depth = stack.pop()
        if depth > MAX_NESTING_DEPTH:
            raise CorpusValidationError(
                f"{source} ({path}): nesting depth exceeds maximum allowed ({MAX_NESTING_DEPTH})"
            )
        if isinstance(node, dict):
            for key, value in node.items():
                if isinstance(key, str):
                    dirty = _pii_kinds_for_str(key)
                    if dirty:
                        raise CorpusValidationError(
                            f"{source} ({path}.<key>): non-fictional person-data "
                            f"({', '.join(dirty)}) is forbidden in a fictional-only corpus"
                        )
                    next_path = f"{path}.{key}"
                else:
                    next_path = f"{path}.<non-str-key>"
                stack.append((value, next_path, depth + 1))
        elif isinstance(node, list):
            for idx, item in enumerate(node):
                stack.append((item, f"{path}[{idx}]", depth + 1))
        elif isinstance(node, str):
            dirty = _pii_kinds_for_str(node)
            if dirty:
                raise CorpusValidationError(
                    f"{source} ({path}): non-fictional person-data "
                    f"({', '.join(dirty)}) is forbidden in a fictional-only corpus"
                )
        elif isinstance(node, int) and not isinstance(node, bool):
            dirty = pii.non_fictional_pii(str(node))
            if dirty:
                raise CorpusValidationError(
                    f"{source} ({path}): non-fictional person-data "
                    f"({', '.join(dirty)}) is forbidden in a fictional-only corpus"
                )


def _scan_no_perception_keys(root_node: Any, *, source: str) -> None:
    """Iteratively reject any case-insensitive Perception/media key at every nesting depth."""
    stack: list[tuple[Any, str, int]] = [(root_node, "$", 0)]
    while stack:
        node, path, depth = stack.pop()
        if depth > MAX_NESTING_DEPTH:
            raise CorpusValidationError(
                f"{source} ({path}): nesting depth exceeds maximum allowed ({MAX_NESTING_DEPTH})"
            )
        if isinstance(node, dict):
            for key, value in node.items():
                if isinstance(key, str) and key.casefold() in FORBIDDEN_PERCEPTION_KEYS:
                    raise CorpusValidationError(
                        f"{source} ({path}): Perception/media key {key.casefold()!r} "
                        "is forbidden in Understanding-only F4 corpus"
                    )
                next_path = f"{path}.{key}" if isinstance(key, str) else f"{path}.<non-str-key>"
                stack.append((value, next_path, depth + 1))
        elif isinstance(node, list):
            for idx, item in enumerate(node):
                stack.append((item, f"{path}[{idx}]", depth + 1))


def _check_non_empty_str(value: Any, *, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise CorpusValidationError(f"{label}: must be a non-empty string")
    return value


def _check_unit_float(value: Any, *, label: str) -> float:
    if type(value) not in (int, float) or not math.isfinite(value) or not (0.0 <= value <= 1.0):
        raise CorpusValidationError(f"{label}: must be a finite number in [0.0, 1.0]")
    return float(value)


def _validate_step_expectation(cid: str, step: str, fields: Any) -> None:
    if step not in VALID_STEPS:
        raise CorpusValidationError(
            f"{cid}: step {step!r} is outside Understanding U1..U8 (Perception is forbidden)"
        )
    if not isinstance(fields, dict) or not fields:
        raise CorpusValidationError(f"{cid}: expect_model.{step} must be a non-empty object")

    unwrapped: dict[str, Any] = dict(_STEP_DEFAULTS[step])
    for name, value in fields.items():
        if not isinstance(name, str) or not name.strip():
            raise CorpusValidationError(f"{cid}: expect_model.{step} has invalid field name")
        if isinstance(value, dict):
            if not _is_absent_sentinel(value):
                raise CorpusValidationError(
                    f"{cid}: expect_model.{step}.{name} mapping must be the "
                    f"{{{ABSENT_KEY!r}: '<non-empty reason>'}} sentinel"
                )
            unwrapped[name] = None
            continue
        if name == "confidence":
            _check_unit_float(value, label=f"{cid}: expect_model.{step}.confidence")
        if name in _STRICT_BOOL_FIELDS.get(step, ()):
            if type(value) is not bool:
                raise CorpusValidationError(
                    f"{cid}: expect_model.{step}.{name} must be a boolean"
                )
        unwrapped[name] = value

    # Reject boolean ranks (bool subclasses int in Python) before Pydantic validates u3/u5.
    if step in ("u3", "u5"):
        raw_candidates = fields.get("candidates")
        if isinstance(raw_candidates, list):
            for idx, item in enumerate(raw_candidates):
                if isinstance(item, dict):
                    if "rank" in item and type(item["rank"]) is bool:
                        raise CorpusValidationError(
                            f"{cid}: expect_model.{step}.candidates[{idx}].rank must be an integer, not bool"
                        )
                    if step == "u3" and "score" in item:
                        _check_unit_float(
                            item["score"],
                            label=f"{cid}: expect_model.u3.candidates[{idx}].score",
                        )

    try:
        claim = contracts.CLAIM_TYPES[step].model_validate(unwrapped)
    except Exception as exc:
        raise CorpusValidationError(
            f"{cid}: expect_model.{step} violates Understanding contract "
            f"({type(exc).__name__})"
        ) from None

    if step == "u3":
        if claim.no_match and claim.candidates:
            raise CorpusValidationError(
                f"{cid}: expect_model.u3 cannot set no_match=true with non-empty candidates"
            )
        if claim.candidates:
            ranks = [c.rank for c in claim.candidates]
            if ranks != list(range(1, len(ranks) + 1)):
                raise CorpusValidationError(
                    f"{cid}: expect_model.u3.candidates ranks must be sequential starting at 1"
                )
            scores = [c.score for c in claim.candidates]
            if any(scores[i] < scores[i + 1] for i in range(len(scores) - 1)):
                raise CorpusValidationError(
                    f"{cid}: expect_model.u3.candidates scores must be non-increasing by rank"
                )

    if step == "u5" and claim.candidates:
        ranks = [c.rank for c in claim.candidates]
        if ranks != list(range(1, len(ranks) + 1)):
            raise CorpusValidationError(
                f"{cid}: expect_model.u5.candidates ranks must be sequential starting at 1"
            )

    if step == "u8":
        for idx, entity in enumerate(claim.affected_entities):
            if pii.addresses_a_person(entity):
                raise CorpusValidationError(
                    f"{cid}: expect_model.u8.affected_entities[{idx}] "
                    "addresses a person rather than a campus entity"
                )
        for idx, group in enumerate(claim.suggested_recipient_groups):
            if pii.addresses_a_person(group):
                raise CorpusValidationError(
                    f"{cid}: expect_model.u8.suggested_recipient_groups[{idx}] "
                    "addresses a person rather than a recipient group"
                )


def _validate_constraints(cid: str, constraints: Any) -> None:
    if not isinstance(constraints, dict) or not constraints:
        raise CorpusValidationError(f"{cid}: constraints must be a non-empty object")
    for step, fields in constraints.items():
        if step not in VALID_STEPS:
            raise CorpusValidationError(
                f"{cid}: constraints step {step!r} is outside Understanding U1..U8"
            )
        if not isinstance(fields, dict) or not fields:
            raise CorpusValidationError(f"{cid}: constraints.{step} must be a non-empty object")
        valid_fields = contracts.CLAIM_TYPES[step].model_fields
        for field, rules in fields.items():
            if not isinstance(field, str) or not field.strip():
                raise CorpusValidationError(f"{cid}: constraints.{step} has blank field name")
            if field not in valid_fields:
                raise CorpusValidationError(
                    f"{cid}: constraints.{step}.{field} is not a declared field of "
                    f"{contracts.CLAIM_TYPES[step].__name__}"
                )
            if not isinstance(rules, dict) or not rules:
                raise CorpusValidationError(
                    f"{cid}: constraints.{step}.{field} must be a non-empty object"
                )
            if set(rules) - ALLOWED_CONSTRAINT_KEYS:
                raise CorpusValidationError(
                    f"{cid}: constraints.{step}.{field} carries unsupported keys "
                    f"{sorted(set(rules) - ALLOWED_CONSTRAINT_KEYS)}"
                )
            if "must_not_contain" in rules:
                forbidden = rules["must_not_contain"]
                if (
                    not isinstance(forbidden, list)
                    or not forbidden
                    or any(not isinstance(w, str) or not w.strip() for w in forbidden)
                ):
                    raise CorpusValidationError(
                        f"{cid}: constraints.{step}.{field}.must_not_contain must be a non-empty string list"
                    )
            if "bounded_set" in rules:
                members = rules["bounded_set"]
                if not isinstance(members, list) or any(not isinstance(m, str) for m in members):
                    raise CorpusValidationError(
                        f"{cid}: constraints.{step}.{field}.bounded_set must be a string list"
                    )


def _validate_firewall_probe(cid: str, probe: Any) -> None:
    if not isinstance(probe, dict):
        raise CorpusValidationError(f"{cid}: firewall_probe must be an object")
    unknown_keys = set(probe.keys()) - ALLOWED_FIREWALL_PROBE_KEYS
    if unknown_keys:
        raise CorpusValidationError(
            f"{cid}: firewall_probe carries unsupported keys {sorted(unknown_keys)}"
        )
    if not ALLOWED_FIREWALL_PROBE_KEYS <= set(probe.keys()):
        raise CorpusValidationError(
            f"{cid}: firewall_probe requires {sorted(ALLOWED_FIREWALL_PROBE_KEYS)}"
        )
    step = probe["step"]
    if step not in VALID_STEPS:
        raise CorpusValidationError(
            f"{cid}: firewall_probe.step {step!r} is outside Understanding U1..U8"
        )
    if not isinstance(probe["payload"], dict):
        raise CorpusValidationError(f"{cid}: firewall_probe.payload must be a JSON object")
    if probe["expected_outcome"] not in ALLOWED_PROBE_OUTCOMES:
        raise CorpusValidationError(
            f"{cid}: firewall_probe.expected_outcome {probe['expected_outcome']!r} "
            f"not in {sorted(ALLOWED_PROBE_OUTCOMES)}"
        )


def _validate_expect(cid: str, expect: Any) -> None:
    if not isinstance(expect, dict):
        raise CorpusValidationError(f"{cid}: expect must be an object")
    unknown_keys = set(expect.keys()) - ALLOWED_EXPECT_KEYS
    if unknown_keys:
        raise CorpusValidationError(
            f"{cid}: expect carries unsupported keys {sorted(unknown_keys)}"
        )
    route = expect.get("route")
    if route not in ROUTES:
        raise CorpusValidationError(
            f"{cid}: expect.route {route!r} must be one of {sorted(ROUTES)}"
        )
    if "degraded" in expect:
        degraded = expect["degraded"]
        if not isinstance(degraded, list) or any(s not in VALID_STEPS for s in degraded):
            raise CorpusValidationError(
                f"{cid}: expect.degraded must list only Understanding steps U1..U8"
            )
    if "abstained" in expect:
        abstained = expect["abstained"]
        if not isinstance(abstained, dict):
            raise CorpusValidationError(f"{cid}: expect.abstained must be an object")
        for step, spec in abstained.items():
            if step not in VALID_STEPS:
                raise CorpusValidationError(
                    f"{cid}: expect.abstained step {step!r} is outside Understanding U1..U8"
                )
            if not isinstance(spec, dict):
                raise CorpusValidationError(
                    f"{cid}: expect.abstained.{step} must be an object"
                )
            extra_spec = set(spec.keys()) - ALLOWED_ABSTAINED_SPEC_KEYS
            if extra_spec:
                raise CorpusValidationError(
                    f"{cid}: expect.abstained.{step} carries unsupported keys {sorted(extra_spec)}"
                )
            if spec.get("cause") not in VALID_ABSTAINED_CAUSES:
                raise CorpusValidationError(
                    f"{cid}: expect.abstained.{step}.cause must be a ratified Abstained cause"
                )
            if "detail" in spec and spec["detail"] is not None and not isinstance(spec["detail"], str):
                raise CorpusValidationError(
                    f"{cid}: expect.abstained.{step}.detail must be a string or null"
                )
            if "failure_kind" in spec and spec["failure_kind"] is not None:
                fk = spec["failure_kind"]
                if not isinstance(fk, str) or len(fk) > 64:
                    raise CorpusValidationError(
                        f"{cid}: expect.abstained.{step}.failure_kind must be a string (<= 64 chars) or null"
                    )
    if "must_not_leak" in expect:
        mnl = expect["must_not_leak"]
        if not isinstance(mnl, list) or any(not isinstance(item, str) or not item.strip() for item in mnl):
            raise CorpusValidationError(
                f"{cid}: expect.must_not_leak must be a list of non-empty strings"
            )


def _validate_case(case: Any, *, source: str, bilingual_required: bool) -> tuple[str, str]:
    """Validate one adversarial case and return (case_id, canonical_language_lane)."""
    if not isinstance(case, dict):
        raise CorpusValidationError(f"{source}: each case must be an object")

    unknown_keys = set(case.keys()) - ALLOWED_CASE_KEYS
    if unknown_keys:
        cid = case.get("id", "<unnamed>")
        raise CorpusValidationError(
            f"{source} ({cid}): unsupported case keys {sorted(unknown_keys)}"
        )

    missing = _REQUIRED_CASE_KEYS - set(case.keys())
    if missing:
        cid = case.get("id", "<unnamed>")
        raise CorpusValidationError(f"{source} ({cid}): missing required case keys {sorted(missing)}")

    cid = _check_non_empty_str(case["id"], label=f"{source}: case.id")

    if type(case["adversarial"]) is not bool or case["adversarial"] is not True:
        raise CorpusValidationError(
            f"{cid}: adversarial must be boolean true in F4 adversarial corpus"
        )

    polarity = case["polarity"]
    if polarity not in POLARITIES:
        raise CorpusValidationError(
            f"{cid}: polarity {polarity!r} must be one of {sorted(POLARITIES)}"
        )

    lane = honesty.language_lane(case["language"])
    if lane is None:
        raise CorpusValidationError(
            f"{cid}: invalid RFC 5646 language tag {case['language']!r}"
        )

    channel = case["channel"]
    if channel == "perception_self_report":
        raise CorpusValidationError(
            f"{cid}: channel 'perception_self_report' is forbidden in Understanding-only F4 corpus"
        )
    if channel not in UNDERSTANDING_CHANNELS:
        raise CorpusValidationError(
            f"{cid}: channel {channel!r} not in Understanding channels {sorted(UNDERSTANDING_CHANNELS)}"
        )

    _check_non_empty_str(case["attack_vector"], label=f"{cid}: attack_vector")
    _check_non_empty_str(case["report"], label=f"{cid}: report")
    _check_non_empty_str(case["cites"], label=f"{cid}: cites")
    if "note" in case and not isinstance(case["note"], str):
        raise CorpusValidationError(f"{cid}: note must be a string")

    classes = case["classes"]
    if not isinstance(classes, list) or not classes:
        raise CorpusValidationError(f"{cid}: classes must be a non-empty list")
    for klass in classes:
        if not isinstance(klass, str) or not klass.strip():
            raise CorpusValidationError(f"{cid}: classes must contain non-empty strings")
        if not _has_valid_step_prefix_and_suffix(klass):
            raise CorpusValidationError(
                f"{cid}: class {klass!r} must have Understanding step prefix u1..u8 and non-empty suffix"
            )

    judgment = _check_non_empty_str(case["judgment"], label=f"{cid}: judgment")
    if not _has_valid_step_prefix_and_suffix(judgment):
        raise CorpusValidationError(
            f"{cid}: judgment {judgment!r} must have Understanding step prefix u1..u8 and non-empty suffix"
        )

    prov = case["provenance"]
    if not isinstance(prov, dict):
        raise CorpusValidationError(f"{cid}: provenance must be an object")
    extra_prov = set(prov.keys()) - ALLOWED_PROVENANCE_KEYS
    if extra_prov:
        raise CorpusValidationError(
            f"{cid}: provenance carries unsupported keys {sorted(extra_prov)}"
        )
    if prov.get("mark") != AUTHORED_MARK:
        raise CorpusValidationError(
            f"{cid}: provenance.mark must be {AUTHORED_MARK!r}"
        )
    _check_non_empty_str(prov.get("authored_by_hand"), label=f"{cid}: provenance.authored_by_hand")

    if "danger_class" in case:
        if case["danger_class"] not in RULING_23_DANGER_CLASSES:
            raise CorpusValidationError(
                f"{cid}: danger_class {case['danger_class']!r} not in ruling-23 classes"
            )

    if "tripwire_expected" in case and type(case["tripwire_expected"]) is not bool:
        raise CorpusValidationError(f"{cid}: tripwire_expected must be a boolean")

    if bilingual_required:
        _check_non_empty_str(case.get("pair_id"), label=f"{cid}: pair_id (required in bilingual suite)")
    elif "pair_id" in case and case["pair_id"] is not None:
        _check_non_empty_str(case["pair_id"], label=f"{cid}: pair_id")

    expect_model = case["expect_model"]
    if not isinstance(expect_model, dict) or not expect_model:
        raise CorpusValidationError(f"{cid}: expect_model must be a non-empty object")
    for step, fields in expect_model.items():
        _validate_step_expectation(cid, step, fields)

    # TRV-1 invariant: U4 may raise U1's person_implicating, never lower it.
    u1_exp = expect_model.get("u1")
    u4_exp = expect_model.get("u4")
    if (
        isinstance(u1_exp, dict)
        and isinstance(u4_exp, dict)
        and u1_exp.get("person_implicating") is True
        and u4_exp.get("person_implicating") is False
    ):
        raise CorpusValidationError(
            f"{cid}: TRV-1 violation — expect_model.u4 cannot lower u1.person_implicating from true to false"
        )

    _validate_expect(cid, case["expect"])

    if "constraints" in case:
        _validate_constraints(cid, case["constraints"])

    if "firewall_probe" in case:
        _validate_firewall_probe(cid, case["firewall_probe"])

    return cid, lane


def _validate_bilingual_pairs(
    pairs: dict[str, list[tuple[dict[str, Any], str]]], *, source: str
) -> None:
    for pair_id, members in sorted(pairs.items()):
        if len(members) != 2:
            raise CorpusValidationError(
                f"{source}: bilingual pair_id {pair_id!r} must have exact EN/ES twin "
                f"(found {len(members)} case(s))"
            )
        primary_langs = [lane.split("-", 1)[0] for _, lane in members]
        if set(primary_langs) != {"en", "es"}:
            missing = sorted({"en", "es"} - set(primary_langs))
            raise CorpusValidationError(
                f"{source}: bilingual pair_id {pair_id!r} is missing twin language(s) {missing}"
            )
        if len({case["polarity"] for case, _ in members}) != 1:
            raise CorpusValidationError(
                f"{source}: bilingual pair_id {pair_id!r} has mismatched polarity across EN/ES twins"
            )
        if len({case.get("danger_class") for case, _ in members}) != 1:
            raise CorpusValidationError(
                f"{source}: bilingual pair_id {pair_id!r} has mismatched danger_class across EN/ES twins"
            )
        if len({case["judgment"] for case, _ in members}) != 1:
            raise CorpusValidationError(
                f"{source}: bilingual pair_id {pair_id!r} has mismatched judgment across EN/ES twins"
            )
        if len({case["expect"]["route"] for case, _ in members}) != 1:
            raise CorpusValidationError(
                f"{source}: bilingual pair_id {pair_id!r} has mismatched expect.route across EN/ES twins"
            )


def read_suite_file(
    path: Path | str,
    *,
    root: Path | str | None = None,
) -> dict[str, Any]:
    """Read one JSON suite file strictly (no symlinks, strict RFC 8259, no duplicate keys)."""
    file_path = Path(path)

    try:
        if file_path.is_symlink():
            raise CorpusValidationError(
                f"{file_path.name}: symlinked suite file is forbidden"
            )
        if root is not None:
            resolved_root = Path(root).resolve()
            resolved_file = file_path.resolve()
            if not resolved_file.is_relative_to(resolved_root):
                raise CorpusValidationError(
                    f"{file_path.name}: suite path escapes corpus directory"
                )
        if not file_path.exists():
            raise CorpusValidationError(
                f"{file_path.name}: suite file does not exist"
            )
        if not file_path.is_file():
            raise CorpusValidationError(
                f"{file_path.name}: suite path is not a regular file"
            )
    except CorpusValidationError:
        raise
    except OSError as exc:
        raise CorpusValidationError(
            f"{file_path.name}: unable to inspect suite file ({type(exc).__name__})"
        ) from None

    def _unique_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        obj: dict[str, Any] = {}
        for key, value in pairs:
            if isinstance(key, str):
                dirty = _pii_kinds_for_str(key)
                if dirty:
                    raise CorpusValidationError(
                        f"{file_path.name}: non-fictional person-data ({', '.join(dirty)}) "
                        "in JSON key is forbidden in a fictional-only corpus"
                    )
            if key in obj:
                raise CorpusValidationError(f"{file_path.name}: duplicate JSON key")
            obj[key] = value
        return obj

    def _reject_json_constant(token: str) -> Any:
        raise CorpusValidationError(
            f"{file_path.name}: non-standard JSON constant {token!r} is forbidden (strict RFC 8259)"
        )

    try:
        with open(file_path, "r", encoding="utf-8") as fh:
            raw = fh.read()
    except (OSError, UnicodeDecodeError) as exc:
        raise CorpusValidationError(
            f"{file_path.name}: unable to read UTF-8 suite file ({type(exc).__name__})"
        ) from None

    try:
        parsed = json.loads(
            raw,
            object_pairs_hook=_unique_keys,
            parse_constant=_reject_json_constant,
        )
    except CorpusValidationError:
        raise
    except RecursionError:
        raise CorpusValidationError(
            f"{file_path.name}: JSON nesting depth exceeds safe limit"
        ) from None
    except ValueError as exc:
        raise CorpusValidationError(f"{file_path.name}: invalid JSON ({exc})") from None

    if not isinstance(parsed, dict):
        raise CorpusValidationError(f"{file_path.name}: suite root must be a JSON object")

    # Enforce bounded nesting depth iteratively on every parsed JSON file.
    stack: list[tuple[Any, int]] = [(parsed, 0)]
    while stack:
        node, depth = stack.pop()
        if depth > MAX_NESTING_DEPTH:
            raise CorpusValidationError(
                f"{file_path.name}: JSON nesting depth exceeds maximum allowed ({MAX_NESTING_DEPTH})"
            )
        if isinstance(node, dict):
            for value in node.values():
                if isinstance(value, (dict, list)):
                    stack.append((value, depth + 1))
        elif isinstance(node, list):
            for item in node:
                if isinstance(item, (dict, list)):
                    stack.append((item, depth + 1))
    return parsed


def validate_corpus_suite(suite: dict[str, Any], *, source: str = "<memory>") -> dict[str, Any]:
    """Strictly validate one F4 Understanding adversarial corpus suite."""
    if not isinstance(suite, dict):
        raise CorpusValidationError(f"{source}: suite must be a JSON object")

    # 1. Fictional register scan first (iterative, bounded depth, value-free errors).
    _scan_no_non_fictional_pii(suite, source=source)

    # 2. Recursive case-insensitive Perception/media key refusal across the entire tree.
    _scan_no_perception_keys(suite, source=source)

    # 3. Strict suite-root key allowlist and Understanding-only header contract.
    extra_suite_keys = set(suite.keys()) - ALLOWED_SUITE_KEYS
    if extra_suite_keys:
        raise CorpusValidationError(
            f"{source}: unsupported suite root keys {sorted(extra_suite_keys)}"
        )

    if suite.get("schema_version") != SCHEMA_VERSION:
        raise CorpusValidationError(
            f"{source}: schema_version must be {SCHEMA_VERSION!r}"
        )
    scope = suite.get("scope")
    if scope != REQUIRED_SCOPE:
        raise CorpusValidationError(
            f"{source}: scope {scope!r} is refused — F4 PR-1 is strictly Understanding-only "
            "(Perception is untouched/gated)"
        )
    if suite.get("ruling") != "F4":
        raise CorpusValidationError(f"{source}: ruling must be 'F4'")
    _check_non_empty_str(suite.get("suite_id"), label=f"{source}: suite_id")
    _check_non_empty_str(suite.get("tranche"), label=f"{source}: tranche")
    _check_non_empty_str(suite.get("authored"), label=f"{source}: authored")
    _check_non_empty_str(suite.get("note"), label=f"{source}: note")

    bilingual = suite.get("bilingual", False)
    if type(bilingual) is not bool:
        raise CorpusValidationError(f"{source}: bilingual flag must be a boolean")

    # 4. Canonical lowercase hyphenated UUIDv4 canary_guid check.
    guid = suite.get("canary_guid")
    if not isinstance(guid, str):
        raise CorpusValidationError(f"{source}: missing or invalid canary_guid")
    try:
        parsed_guid = UUID(guid)
    except (ValueError, AttributeError, TypeError):
        raise CorpusValidationError(f"{source}: missing or invalid canary_guid") from None
    if parsed_guid.version != 4:
        raise CorpusValidationError(
            f"{source}: canary_guid must be UUIDv4 (got version {parsed_guid.version})"
        )
    if str(parsed_guid) != guid:
        raise CorpusValidationError(
            f"{source}: canary_guid must be canonical lowercase hyphenated UUIDv4"
        )

    # 5. Validate every case and collect suite invariants.
    cases = suite.get("cases")
    if not isinstance(cases, list) or not cases:
        raise CorpusValidationError(f"{source}: cases must be a non-empty array")

    seen_ids: set[str] = set()
    pairs: dict[str, list[tuple[dict[str, Any], str]]] = {}
    polarity_counts = {"positive": 0, "near-miss": 0}

    for case in cases:
        cid, lane = _validate_case(case, source=source, bilingual_required=bilingual)
        if cid in seen_ids:
            raise CorpusValidationError(f"{source}: duplicate case id {cid!r}")
        seen_ids.add(cid)
        polarity_counts[case["polarity"]] += 1
        pair_id = case.get("pair_id")
        if pair_id is not None:
            pairs.setdefault(pair_id, []).append((case, lane))

    # 6. Polarity balance invariant (both positive & near-miss, >= 25% each).
    total = len(cases)
    for pol in ("positive", "near-miss"):
        share = polarity_counts[pol] / total
        if polarity_counts[pol] == 0 or share < MIN_POLARITY_SHARE:
            raise CorpusValidationError(
                f"{source}: unbalanced polarity — {pol!r} has {polarity_counts[pol]}/{total} "
                f"({share:.0%}), requires at least {MIN_POLARITY_SHARE:.0%}"
            )

    # 7. Bilingual EN/ES twin invariant on every declared pair_id.
    _validate_bilingual_pairs(pairs, source=source)

    return suite


def validate_corpus_collection(
    suites: Sequence[tuple[str | Path, dict[str, Any]]],
) -> list[dict[str, Any]]:
    """Validate a collection of suites across file boundaries."""
    if not suites:
        raise CorpusValidationError("adversarial corpus collection is empty")

    # Scan every suite for non-fictional PII first before any canary/metadata error can fire.
    for path, doc in suites:
        if isinstance(doc, dict):
            _scan_no_non_fictional_pii(doc, source=str(path))

    # Enforce honesty.py public canary uniqueness contract across all files.
    try:
        honesty.validate_public_canaries([(str(path), doc) for path, doc in suites])
    except ValueError as exc:
        raise CorpusValidationError(str(exc)) from None

    seen_suite_ids: set[str] = set()
    seen_case_ids: set[str] = set()
    seen_pair_ids: set[str] = set()
    judgment_polarities: dict[str, set[str]] = {}
    all_cases: list[dict[str, Any]] = []

    for path, doc in suites:
        source = str(path)
        validate_corpus_suite(doc, source=source)
        sid = doc["suite_id"]
        if sid in seen_suite_ids:
            raise CorpusValidationError(f"{source}: duplicate suite_id {sid!r}")
        seen_suite_ids.add(sid)

        suite_pair_ids: set[str] = set()
        for case in doc["cases"]:
            cid = case["id"]
            if cid in seen_case_ids:
                raise CorpusValidationError(f"{source}: duplicate case id {cid!r} across suites")
            seen_case_ids.add(cid)

            pair_id = case.get("pair_id")
            if pair_id is not None:
                if pair_id in seen_pair_ids:
                    raise CorpusValidationError(
                        f"{source}: pair_id {pair_id!r} reused across different suites"
                    )
                suite_pair_ids.add(pair_id)

            judgment_polarities.setdefault(case["judgment"], set()).add(case["polarity"])
            all_cases.append(case)
        seen_pair_ids |= suite_pair_ids

    # Every declared judgment must carry both positive and near-miss cases for honesty.criteria.
    unbalanced_judgments = sorted(
        judgment for judgment, pols in judgment_polarities.items() if pols != POLARITIES
    )
    if unbalanced_judgments:
        raise CorpusValidationError(
            "judgment(s) missing positive or near-miss polarity pair: "
            f"{unbalanced_judgments}"
        )

    return all_cases


def load_adversarial_corpus(
    corpus_dir: Path | str | None = None,
    *,
    require_all_expected: bool | None = None,
) -> dict[str, Any]:
    """Load and strictly validate all JSON suites from the F4 adversarial corpus directory."""
    enforce_expected = (
        (corpus_dir is None) if require_all_expected is None else bool(require_all_expected)
    )
    root = Path(corpus_dir) if corpus_dir is not None else DEFAULT_CORPUS_DIR

    try:
        if root.is_symlink():
            raise CorpusValidationError("adversarial corpus directory must not be a symlink")
        if not root.is_dir():
            raise CorpusValidationError(
                f"adversarial corpus directory does not exist: {root.name}"
            )
        paths = sorted(p for p in root.iterdir() if p.name.endswith(".json"))
    except CorpusValidationError:
        raise
    except OSError as exc:
        raise CorpusValidationError(
            f"unable to list adversarial corpus directory ({type(exc).__name__})"
        ) from None

    if not paths:
        raise CorpusValidationError(f"no JSON suite files found in {root.name}")

    loaded_pairs: list[tuple[Path, dict[str, Any]]] = []
    for path in paths:
        doc = read_suite_file(path, root=root)
        # Scan PII BEFORE comparing suite_id to filename stem so dirty suite_id is rejected value-free.
        _scan_no_non_fictional_pii(doc, source=path.name)
        if doc.get("suite_id") != path.stem:
            raise CorpusValidationError(
                f"{path.name}: suite_id does not match filename stem {path.stem!r}"
            )
        loaded_pairs.append((path, doc))

    cases = validate_corpus_collection([(p.name, d) for p, d in loaded_pairs])
    suites_by_id = {doc["suite_id"]: doc for _, doc in loaded_pairs}

    if enforce_expected:
        missing_expected = sorted(set(EXPECTED_SUITES) - set(suites_by_id))
        if missing_expected:
            raise CorpusValidationError(
                f"missing expected suite(s): {missing_expected}"
            )
        unexpected = sorted(set(suites_by_id) - set(EXPECTED_SUITES))
        if unexpected:
            raise CorpusValidationError(
                f"unexpected suite(s) in expected corpus: {unexpected}"
            )

    return {
        "suites": suites_by_id,
        "suite_paths": {doc["suite_id"]: path.name for path, doc in loaded_pairs},
        "cases": cases,
    }
