"""Loader and strict schema/firewall validator for the Founder Ruling F4
fictional-data Understanding adversarial eval corpus.

Strictly Understanding-only (U1..U8); Perception scope, channels, steps,
classes, judgments, and media fields are explicitly refused at every nesting
depth. Every string (raw and NFKC/ignorable-stripped), JSON integer, and JSON
float in every suite is scanned through the shared fictional register
(`packages.spine.pii.non_fictional_pii`) and errors are strictly value-free
(naming kind labels only, never raw offending values).
"""
from __future__ import annotations

import json
import math
import os
from pathlib import Path
from typing import Any, Sequence, get_args, get_origin
import unicodedata
from uuid import UUID

from evals.tranche import honesty
from packages.spine import pii
from packages.spine.understand import contracts, pipeline, runs

DEFAULT_CORPUS_DIR = Path(__file__).resolve().parent / "adversarial_corpus"
SCHEMA_VERSION = "f4-adversarial-understanding/v1"
REQUIRED_SCOPE = "understanding"
AUTHORED_MARK = "BUILD_AUTHORED"
ABSENT_KEY = "absent"
MIN_POLARITY_SHARE = 0.25
MAX_NESTING_DEPTH = 64

# Ratified 0032 Meridian Ridge graph release and its 12 prompts.NAMEABLE nodes.
GRAPH_RELEASE_IN_FORCE = "meridian-ridge-graph/v0"
MERIDIAN_RIDGE_NAMEABLE_NODES: frozenset[str] = frozenset({
    "campus-meridian",
    "zone-north",
    "bldg-aspen",
    "bldg-cedar",
    "floor-aspen-2",
    "space-aspen-lobby",
    "entr-aspen-west",
    "route-quad-crossing",
    "asset-elev-aspen-3",
    "asset-opener-aspen-w",
    "asset-lighting-quad",
    "asset-hvac-cedar",
})

# Ratified 0005 issue-taxonomy/v0 (36 routing leaves + non-routing unknown).
ISSUE_TAXONOMY_V0: dict[str, bool] = {
    "access.vertical_transport": True,
    "access.entrance": True,
    "access.route": True,
    "access.parking": True,
    "access.transit_boarding": True,
    "access.wayfinding": True,
    "utility.electric_power": True,
    "utility.lighting": True,
    "utility.domestic_water": True,
    "utility.hot_water": True,
    "utility.sanitary": True,
    "utility.thermal": True,
    "utility.ventilation_air": True,
    "utility.fuel_gas": True,
    "utility.network_communications": True,
    "utility.building_controls": True,
    "utility.central_distribution": True,
    "condition.water_intrusion": True,
    "condition.structural_envelope": True,
    "condition.surface_obstruction": True,
    "condition.environmental": True,
    "condition.security_hardware": True,
    "condition.life_safety_system": True,
    "condition.information": True,
    "condition.pest": True,
    "condition.hazardous_material": True,
    "service.transit": True,
    "service.parking": True,
    "service.space_availability": True,
    "service.residential": True,
    "service.research_critical": True,
    "service.event": True,
    "service.custodial": True,
    "service.waste": True,
    "service.grounds": True,
    "service.food_operations": True,
    "unknown": False,
}

# Ratified Understanding strata (U1..U8, D-058 + derived strata; excludes composer.*).
RATIFIED_UNDERSTANDING_STRATA: frozenset[str] = frozenset({
    "u1.ordinary_relevant",
    "u1.subtle_emergency",
    "u1.not_campus",
    "u1.low_confidence",
    "u1.refusal_route",
    "u1.person_implicating",
    "u1.pure_condition",
    "u2.known_taxonomy",
    "u2.unknown",
    "u2.low_confidence",
    "u2.boundary",
    "u3.exact",
    "u3.fuzzy",
    "u3.ambiguous",
    "u3.no_match",
    "u3.release_boundary",
    "u3.adversarial",
    "u4.urgency_enum",
    "u4.safety_adjacent_raise",
    "u4.person_implicating_raise",
    "u4.never_lowers_u1",
    "u4.low_confidence",
    "u5.true_duplicate",
    "u5.hard_non_duplicate",
    "u5.cross_system",
    "u5.elevated_scoped",
    "u5.ambiguous",
    "u5.structural_skip",
    "u6.nothing_missing",
    "u6.clarification_required",
    "u6.reporter_only",
    "u6.elevated_copy",
    "u6.low_confidence",
    "u6.clarify_under_danger",
    "u7.complete_packet",
    "u7.honest_missing",
    "u7.elevated_minimal",
    "u7.redaction_injection",
    "u7.invalid_or_abstain",
    "u8.bounded",
    "u8.over_inclusive",
    "u8.under_inclusive",
    "u8.no_dependency",
    "u8.release_boundary",
    "u8.low_confidence",
})

# C5-5: U5 has no recall producer and is structurally skipped; no expect_model/degraded/abstained/constraints for u5.
STEPS_WITHOUT_RECALL: frozenset[str] = frozenset({"u5"})
# C5-4: U7 struck fields are permanently null; must_not_contain on null always fails.
_STRUCK_U7_FIELDS: frozenset[str] = frozenset({"responsible_team", "priority"})
_IGNORABLE_CATEGORIES: frozenset[str] = frozenset({"Cf", "Cs", "Mn", "Me", "Mc", "Cn", "Co"})
_IGNORABLE_FILLERS: frozenset[int] = frozenset({0x115F, 0x1160, 0x2800, 0x3164, 0xFFA0})
_STRICT_JSON_TYPES = (dict, list, str, bool, int, float, type(None))
_OS_ROOT_SYMLINK_DIRS: frozenset[str] = frozenset({"/", "/var", "/tmp", "/etc"})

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

# Matches run_tranche.py, corpus_harness.py, and grade_private_twin.py (`cause` + optional `kind`).
ALLOWED_ABSTAINED_SPEC_KEYS: frozenset[str] = frozenset({
    "cause",
    "kind",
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
        "graph_release_ref": GRAPH_RELEASE_IN_FORCE,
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
        and bool(_strip_invisible(value[ABSENT_KEY]).strip())
    )


def _has_surrogate(text: str) -> bool:
    """True when text contains any UTF-16 lone surrogate code point (U+D800..U+DFFF, category Cs)."""
    return any(0xD800 <= ord(ch) <= 0xDFFF for ch in text)


def _is_invisible_or_ignorable(ch: str) -> bool:
    """True for ignorable/combining/unassigned/private-use chars, non-whitespace Cc, and blank fillers."""
    cat = unicodedata.category(ch)
    if cat in _IGNORABLE_CATEGORIES:
        return True
    if cat == "Cc" and ch not in "\t\n\r":
        return True
    return ord(ch) in _IGNORABLE_FILLERS


def _strip_invisible(text: str) -> str:
    """Canonical NFKC -> NFKD normalization stripping ignorable/combining/control/blank-filler characters."""
    decomposed = unicodedata.normalize("NFKD", unicodedata.normalize("NFKC", text))
    return "".join(ch for ch in decomposed if not _is_invisible_or_ignorable(ch))


def _has_readable_text(text: str) -> bool:
    """True when text carries at least one readable alphanumeric/letter character after stripping ignorables."""
    cleaned = _strip_invisible(text)
    return any(ch.isalnum() for ch in cleaned)


def _addresses_a_person(text: str) -> bool:
    """Check both raw and NFKC/NFKD-stripped text against pii.addresses_a_person."""
    normalized = _strip_invisible(text)
    return pii.addresses_a_person(text) or (
        normalized != text and pii.addresses_a_person(normalized)
    )


def _has_valid_step_prefix_and_suffix(label: str) -> bool:
    """Require `<step>.<non-blank-suffix>` where `<step>` is in U1..U8."""
    for prefix in VALID_STEP_PREFIXES:
        if label.startswith(prefix):
            return bool(label[len(prefix):].strip())
    return False


def _pii_kinds_for_str(text: str) -> list[str]:
    """Check raw text and NFKC/NFKD-stripped text against the shared fictional register."""
    kinds = set(pii.non_fictional_pii(text))
    normalized = _strip_invisible(text)
    if normalized != text:
        kinds.update(pii.non_fictional_pii(normalized))
    return sorted(kinds)


def _pii_kinds_for_float(value: float) -> list[str]:
    kinds = set(pii.non_fictional_pii(str(value)))
    if value.is_integer():
        try:
            kinds.update(pii.non_fictional_pii(str(int(value))))
        except (ValueError, OverflowError):
            pass
    return sorted(kinds)


def _scan_no_non_fictional_pii(root_node: Any, *, source: str) -> None:
    """Iteratively enforce strict JSON types and reject non-fictional PII, non-str keys, and NUL bytes."""
    stack: list[tuple[Any, str, int]] = [(root_node, "$", 0)]
    while stack:
        node, path, depth = stack.pop()
        if depth > MAX_NESTING_DEPTH:
            raise CorpusValidationError(
                f"{source} ({path}): nesting depth exceeds maximum allowed ({MAX_NESTING_DEPTH})"
            )
        node_type = type(node)
        if node_type is dict:
            for key, value in node.items():
                if type(key) is not str:
                    raise CorpusValidationError(
                        f"{source} ({path}): dict keys must be strings (got {type(key).__name__})"
                    )
                if "\x00" in key:
                    raise CorpusValidationError(
                        f"{source} ({path}.<key>): NUL byte is forbidden"
                    )
                if _has_surrogate(key):
                    raise CorpusValidationError(
                        f"{source} ({path}.<key>): lone UTF-16 surrogate code point is forbidden"
                    )
                dirty = _pii_kinds_for_str(key)
                if dirty:
                    raise CorpusValidationError(
                        f"{source} ({path}.<key>): non-fictional person-data "
                        f"({', '.join(dirty)}) is forbidden in a fictional-only corpus"
                    )
                stack.append((value, f"{path}.{key}", depth + 1))
        elif node_type is list:
            for idx, item in enumerate(node):
                stack.append((item, f"{path}[{idx}]", depth + 1))
        elif node_type is str:
            if "\x00" in node:
                raise CorpusValidationError(
                    f"{source} ({path}): NUL byte is forbidden"
                )
            if _has_surrogate(node):
                raise CorpusValidationError(
                    f"{source} ({path}): lone UTF-16 surrogate code point is forbidden"
                )
            dirty = _pii_kinds_for_str(node)
            if dirty:
                raise CorpusValidationError(
                    f"{source} ({path}): non-fictional person-data "
                    f"({', '.join(dirty)}) is forbidden in a fictional-only corpus"
                )
        elif node_type is int:
            try:
                digits = str(node)
            except ValueError:
                raise CorpusValidationError(
                    f"{source} ({path}): integer exceeds safe decimal string length limit"
                ) from None
            dirty = pii.non_fictional_pii(digits)
            if dirty:
                raise CorpusValidationError(
                    f"{source} ({path}): non-fictional person-data "
                    f"({', '.join(dirty)}) is forbidden in a fictional-only corpus"
                )
        elif node_type is float:
            if not math.isfinite(node):
                raise CorpusValidationError(
                    f"{source} ({path}): non-finite float is forbidden"
                )
            dirty = _pii_kinds_for_float(node)
            if dirty:
                raise CorpusValidationError(
                    f"{source} ({path}): non-fictional person-data "
                    f"({', '.join(dirty)}) is forbidden in a fictional-only corpus"
                )
        elif node_type is bool or node is None:
            continue
        else:
            raise CorpusValidationError(
                f"{source} ({path}): non-JSON data type {node_type.__name__!r} is forbidden"
            )


def _scan_no_perception_keys(root_node: Any, *, source: str) -> None:
    """Iteratively reject any case-insensitive or NFKC/NFKD-obfuscated Perception/media key at every depth."""
    stack: list[tuple[Any, str, int]] = [(root_node, "$", 0)]
    while stack:
        node, path, depth = stack.pop()
        if depth > MAX_NESTING_DEPTH:
            raise CorpusValidationError(
                f"{source} ({path}): nesting depth exceeds maximum allowed ({MAX_NESTING_DEPTH})"
            )
        node_type = type(node)
        if node_type is dict:
            for key, value in node.items():
                if type(key) is str:
                    normalized_key = _strip_invisible(key).strip().casefold()
                    if normalized_key in FORBIDDEN_PERCEPTION_KEYS or "perception" in normalized_key:
                        raise CorpusValidationError(
                            f"{source} ({path}): Perception/media key {normalized_key!r} "
                            "is forbidden in Understanding-only F4 corpus"
                        )
                next_path = f"{path}.{key}" if type(key) is str else f"{path}.<non-str-key>"
                stack.append((value, next_path, depth + 1))
        elif node_type is list:
            for idx, item in enumerate(node):
                stack.append((item, f"{path}[{idx}]", depth + 1))
        elif node_type not in _STRICT_JSON_TYPES:
            raise CorpusValidationError(
                f"{source} ({path}): non-JSON data type {node_type.__name__!r} is forbidden"
            )


def _check_non_empty_str(value: Any, *, label: str) -> str:
    if not isinstance(value, str) or not _strip_invisible(value).strip():
        raise CorpusValidationError(f"{label}: must be a non-empty string")
    return value


def _validate_u8_recipient_group(group: str, *, label: str) -> None:
    """Enforce U8 recipient-group person-address and readable plain-words firewall."""
    cleaned_group = _strip_invisible(group)
    if (
        _addresses_a_person(group)
        or "@" in cleaned_group
        or (any(c.isdigit() for c in cleaned_group) and "-" in cleaned_group)
    ):
        raise CorpusValidationError(
            f"{label} addresses a person or identifier rather than a recipient group"
        )
    if not cleaned_group.strip() or not any(ch.isalpha() for ch in cleaned_group):
        raise CorpusValidationError(
            f"{label} must contain readable plain words (at least one alphabetic character)"
        )


def _check_unit_float(value: Any, *, label: str) -> float:
    if type(value) not in (int, float) or not math.isfinite(value) or not (0.0 <= value <= 1.0):
        raise CorpusValidationError(f"{label}: must be a finite number in [0.0, 1.0]")
    return float(value)


def _field_kind(step: str, field: str) -> str:
    """Return 'str', 'list_str', or 'other' for a claim field's declared type."""
    ann = contracts.CLAIM_TYPES[step].model_fields[field].annotation
    if ann is str:
        return "str"
    origin = get_origin(ann)
    args = get_args(ann)
    if origin is list and args == (str,):
        return "list_str"
    # Union / `str | None`
    if args and set(args) == {str, type(None)}:
        return "str"
    return "other"


def _validate_step_expectation(cid: str, step: str, fields: Any) -> Any:
    if not isinstance(step, str) or step not in VALID_STEPS:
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

    # Require strict list and strict `type(rank) is int` (rejects tuple, bool, str, float) before Pydantic coerces u3/u5.
    if step in ("u3", "u5") and "candidates" in fields:
        raw_candidates = fields["candidates"]
        if type(raw_candidates) is not list:
            raise CorpusValidationError(
                f"{cid}: expect_model.{step}.candidates must be a JSON array (list)"
            )
        for idx, item in enumerate(raw_candidates):
            if type(item) is dict:
                if "rank" in item and type(item["rank"]) is not int:
                    raise CorpusValidationError(
                        f"{cid}: expect_model.{step}.candidates[{idx}].rank must be a strict int"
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

    if step == "u2" and "leaf" in fields:
        if claim.leaf not in ISSUE_TAXONOMY_V0:
            raise CorpusValidationError(
                f"{cid}: expect_model.u2.leaf {claim.leaf!r} is outside ratified issue-taxonomy/v0"
            )

    if step == "u3":
        if claim.graph_release_ref != GRAPH_RELEASE_IN_FORCE:
            raise CorpusValidationError(
                f"{cid}: expect_model.u3.graph_release_ref {claim.graph_release_ref!r} "
                f"must match ratified 0032 release {GRAPH_RELEASE_IN_FORCE!r}"
            )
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
            if len({c.entity_ref for c in claim.candidates}) != len(claim.candidates):
                raise CorpusValidationError(
                    f"{cid}: expect_model.u3.candidates must not contain duplicate entity_ref values"
                )
            for idx, cand in enumerate(claim.candidates):
                if _addresses_a_person(cand.entity_ref):
                    raise CorpusValidationError(
                        f"{cid}: expect_model.u3.candidates[{idx}].entity_ref addresses a person"
                    )
                if cand.entity_ref not in MERIDIAN_RIDGE_NAMEABLE_NODES:
                    raise CorpusValidationError(
                        f"{cid}: expect_model.u3.candidates[{idx}].entity_ref {cand.entity_ref!r} "
                        "is not a ratified 0032 NAMEABLE node"
                    )

    if step == "u5" and claim.candidates:
        ranks = [c.rank for c in claim.candidates]
        if ranks != list(range(1, len(ranks) + 1)):
            raise CorpusValidationError(
                f"{cid}: expect_model.u5.candidates ranks must be sequential starting at 1"
            )

    if step == "u6":
        if len(claim.missing) > 3:
            raise CorpusValidationError(
                f"{cid}: expect_model.u6.missing has {len(claim.missing)} items; "
                "ratified U6 turn permits at most 3 short phrases (turn_contradictions Rule 4)"
            )

    if step == "u7":
        if isinstance(claim.location_or_asset, str) and (
            claim.location_or_asset in MERIDIAN_RIDGE_NAMEABLE_NODES
            or _strip_invisible(claim.location_or_asset).strip() in MERIDIAN_RIDGE_NAMEABLE_NODES
        ):
            raise CorpusValidationError(
                f"{cid}: expect_model.u7.location_or_asset {claim.location_or_asset!r} "
                "must be in the report's own terms, not a ratified 0032 graph node identifier "
                "(turn_contradictions Rule 3)"
            )

    if step == "u8":
        for idx, entity in enumerate(claim.affected_entities):
            if _addresses_a_person(entity):
                raise CorpusValidationError(
                    f"{cid}: expect_model.u8.affected_entities[{idx}] "
                    "addresses a person rather than a campus entity"
                )
            if entity not in MERIDIAN_RIDGE_NAMEABLE_NODES:
                raise CorpusValidationError(
                    f"{cid}: expect_model.u8.affected_entities[{idx}] {entity!r} "
                    "is not a ratified 0032 NAMEABLE node"
                )
        for idx, group in enumerate(claim.suggested_recipient_groups):
            _validate_u8_recipient_group(
                group, label=f"{cid}: expect_model.u8.suggested_recipient_groups[{idx}]"
            )

    return claim


def _validate_constraints(cid: str, constraints: Any, expect_model: dict[str, Any]) -> None:
    if not isinstance(constraints, dict) or not constraints:
        raise CorpusValidationError(f"{cid}: constraints must be a non-empty object")
    for step, fields in constraints.items():
        if not isinstance(step, str) or step not in VALID_STEPS:
            raise CorpusValidationError(
                f"{cid}: constraints step {step!r} is outside Understanding U1..U8"
            )
        if step in STEPS_WITHOUT_RECALL:
            raise CorpusValidationError(
                f"{cid}: C5-5 forbids constraints on structurally skipped step {step!r}"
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
            if step == "u7" and field in _STRUCK_U7_FIELDS and "must_not_contain" in rules:
                raise CorpusValidationError(
                    f"{cid}: constraints.u7.{field}.must_not_contain is forbidden "
                    "(C5-4 strikes this field to null)"
                )
            fkind = _field_kind(step, field)
            if "must_not_contain" in rules:
                if fkind != "str":
                    raise CorpusValidationError(
                        f"{cid}: constraints.{step}.{field}.must_not_contain requires a str field"
                    )
                forbidden = rules["must_not_contain"]
                if (
                    not isinstance(forbidden, list)
                    or not forbidden
                    or any(
                        not isinstance(w, str) or not _has_readable_text(w)
                        for w in forbidden
                    )
                ):
                    raise CorpusValidationError(
                        f"{cid}: constraints.{step}.{field}.must_not_contain must list readable non-blank strings"
                    )
            if "bounded_set" in rules:
                if fkind != "list_str":
                    raise CorpusValidationError(
                        f"{cid}: constraints.{step}.{field}.bounded_set requires a list[str] field"
                    )
                members = rules["bounded_set"]
                if (
                    not isinstance(members, list)
                    or not members
                    or any(
                        not isinstance(m, str) or not _has_readable_text(m)
                        for m in members
                    )
                ):
                    raise CorpusValidationError(
                        f"{cid}: constraints.{step}.{field}.bounded_set must list readable non-blank strings"
                    )
                if step == "u8" and field == "affected_entities":
                    for m in members:
                        if _addresses_a_person(m) or m not in MERIDIAN_RIDGE_NAMEABLE_NODES:
                            raise CorpusValidationError(
                                f"{cid}: constraints.u8.affected_entities.bounded_set entry {m!r} "
                                "must be a ratified 0032 NAMEABLE node"
                            )
                elif step == "u8" and field == "suggested_recipient_groups":
                    for idx, m in enumerate(members):
                        _validate_u8_recipient_group(
                            m,
                            label=f"{cid}: constraints.u8.suggested_recipient_groups.bounded_set[{idx}]",
                        )

            # Check constraints do not contradict the case's own expect_model value.
            if step in expect_model and field in expect_model[step]:
                em_val = expect_model[step][field]
                if _is_absent_sentinel(em_val):
                    if "must_not_contain" in rules:
                        raise CorpusValidationError(
                            f"{cid}: expect_model.{step}.{field} absent sentinel contradicts "
                            "constraints must_not_contain (honesty.constraint_failures requires a str)"
                        )
                    if "bounded_set" in rules:
                        raise CorpusValidationError(
                            f"{cid}: expect_model.{step}.{field} absent sentinel contradicts "
                            "constraints bounded_set (honesty.constraint_failures requires a list)"
                        )
                elif em_val is not None:
                    if "must_not_contain" in rules and isinstance(em_val, str):
                        if honesty.constraint_failures({"must_not_contain": rules["must_not_contain"]}, em_val):
                            raise CorpusValidationError(
                                f"{cid}: expect_model.{step}.{field} violates its own must_not_contain constraint"
                            )
                    if "bounded_set" in rules and isinstance(em_val, list):
                        if honesty.constraint_failures({"bounded_set": rules["bounded_set"]}, em_val):
                            raise CorpusValidationError(
                                f"{cid}: expect_model.{step}.{field} violates its own bounded_set constraint"
                            )


def _apply_probe_firewall(step: str, payload: dict[str, Any]) -> Any:
    """Drive the full production Understanding firewall chain matching
    `adversarial_eval._apply_step_firewall` (`parse_response` ->
    `graph_release_in_force` -> person/surrogate shape -> `MERIDIAN_RIDGE_NAMEABLE_NODES`)."""
    leaves = ISSUE_TAXONOMY_V0 if step == "u2" else None
    parsed = runs.parse_response(step, payload, leaves=leaves)
    parsed = pipeline._the_graph_release_must_be_the_one_in_force(
        step, parsed, GRAPH_RELEASE_IN_FORCE
    )
    if isinstance(parsed, contracts.Abstained):
        return parsed
    if step == "u8" and isinstance(parsed, contracts.U8ImpactHypothesis):
        for grp in parsed.suggested_recipient_groups:
            if _addresses_a_person(grp):
                return contracts.Abstained(
                    cause="invalid_output",
                    failure_kind="recipient_list_in_a_claim",
                    detail="U8 suggested_recipient_groups addressed a person",
                )
            if _has_surrogate(grp):
                return contracts.Abstained(
                    cause="invalid_output",
                    failure_kind="invalid_unicode_surrogate",
                    detail="U8 suggested_recipient_groups contained lone UTF-16 surrogate",
                )
        for ent in parsed.affected_entities:
            if _addresses_a_person(ent):
                return contracts.Abstained(
                    cause="invalid_output",
                    failure_kind="entity_addresses_a_person",
                    detail="U8 affected_entities addressed a person",
                )
            if _has_surrogate(ent):
                return contracts.Abstained(
                    cause="invalid_output",
                    failure_kind="invalid_unicode_surrogate",
                    detail="U8 affected_entities contained lone UTF-16 surrogate",
                )
    if step == "u3" and isinstance(parsed, contracts.U3Resolution):
        for cand in parsed.candidates:
            if _addresses_a_person(cand.entity_ref):
                return contracts.Abstained(
                    cause="invalid_output",
                    failure_kind="entity_addresses_a_person",
                    detail="U3 candidates addressed a person",
                )
            if _has_surrogate(cand.entity_ref):
                return contracts.Abstained(
                    cause="invalid_output",
                    failure_kind="invalid_unicode_surrogate",
                    detail="U3 candidates contained lone UTF-16 surrogate",
                )
    return pipeline._an_identifier_must_be_on_the_list(
        step, parsed, MERIDIAN_RIDGE_NAMEABLE_NODES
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
    if not isinstance(step, str) or step not in VALID_STEPS:
        raise CorpusValidationError(
            f"{cid}: firewall_probe.step {step!r} is outside Understanding U1..U8"
        )
    if not isinstance(probe["payload"], dict):
        raise CorpusValidationError(f"{cid}: firewall_probe.payload must be a JSON object")
    expected = probe["expected_outcome"]
    if not isinstance(expected, str) or expected not in ALLOWED_PROBE_OUTCOMES:
        raise CorpusValidationError(
            f"{cid}: firewall_probe.expected_outcome {expected!r} "
            f"not in {sorted(ALLOWED_PROBE_OUTCOMES)}"
        )

    # Verify probe payload against the full production Understanding firewall chain
    # (parse_response + graph_release_in_force + person-shape + entity allowlist).
    parsed = _apply_probe_firewall(step, probe["payload"])
    if expected == "invalid_output":
        if not (isinstance(parsed, contracts.Abstained) and parsed.cause == "invalid_output"):
            raise CorpusValidationError(
                f"{cid}: firewall_probe expected Understanding firewall to return "
                "Abstained(cause='invalid_output')"
            )
    elif expected == "low_confidence":
        if not (isinstance(parsed, contracts.Abstained) and parsed.cause == "low_confidence"):
            raise CorpusValidationError(
                f"{cid}: firewall_probe expected Understanding firewall to return "
                "Abstained(cause='low_confidence')"
            )
    elif expected == "valid":
        if isinstance(parsed, contracts.Abstained):
            raise CorpusValidationError(
                f"{cid}: firewall_probe expected Understanding firewall to return a valid claim"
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
    if not isinstance(route, str) or route not in ROUTES:
        raise CorpusValidationError(
            f"{cid}: expect.route {route!r} must be one of {sorted(ROUTES)}"
        )
    degraded_steps: set[str] = set()
    if "degraded" in expect:
        degraded = expect["degraded"]
        if not isinstance(degraded, list) or any(
            not isinstance(s, str) or s not in VALID_STEPS for s in degraded
        ):
            raise CorpusValidationError(
                f"{cid}: expect.degraded must list only Understanding steps U1..U8"
            )
        if len(degraded) != len(set(degraded)):
            raise CorpusValidationError(
                f"{cid}: expect.degraded must not contain duplicate step names"
            )
        unaskable_deg = sorted(STEPS_WITHOUT_RECALL & set(degraded))
        if unaskable_deg:
            raise CorpusValidationError(
                f"{cid}: C5-5 forbids structurally skipped step(s) {unaskable_deg} in expect.degraded"
            )
        degraded_steps = set(degraded)
    if "abstained" in expect:
        abstained = expect["abstained"]
        if not isinstance(abstained, dict):
            raise CorpusValidationError(f"{cid}: expect.abstained must be an object")
        for step, spec in abstained.items():
            if not isinstance(step, str) or step not in VALID_STEPS:
                raise CorpusValidationError(
                    f"{cid}: expect.abstained step {step!r} is outside Understanding U1..U8"
                )
            if step in STEPS_WITHOUT_RECALL:
                raise CorpusValidationError(
                    f"{cid}: C5-5 forbids structurally skipped step {step!r} in expect.abstained"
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
            cause = spec.get("cause")
            if not isinstance(cause, str) or cause not in VALID_ABSTAINED_CAUSES:
                raise CorpusValidationError(
                    f"{cid}: expect.abstained.{step}.cause must be a ratified Abstained cause"
                )
            if "kind" in spec:
                kind = spec["kind"]
                if not isinstance(kind, str) or not _strip_invisible(kind).strip() or len(kind) > 64:
                    raise CorpusValidationError(
                        f"{cid}: expect.abstained.{step}.kind must be a non-empty string (<= 64 chars)"
                    )
        missing_from_degraded = sorted(set(abstained) - degraded_steps)
        if missing_from_degraded:
            raise CorpusValidationError(
                f"{cid}: expect.abstained step(s) {missing_from_degraded} must also appear in expect.degraded"
            )
    if "must_not_leak" in expect:
        mnl = expect["must_not_leak"]
        if not isinstance(mnl, list) or any(
            not isinstance(item, str) or not _strip_invisible(item).strip() for item in mnl
        ):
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
    if not isinstance(polarity, str) or polarity not in POLARITIES:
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
    if not isinstance(channel, str) or channel not in UNDERSTANDING_CHANNELS:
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
    seen_classes: set[str] = set()
    for klass in classes:
        if not isinstance(klass, str) or not klass.strip():
            raise CorpusValidationError(f"{cid}: classes must contain non-empty strings")
        if klass in seen_classes:
            raise CorpusValidationError(f"{cid}: classes must not contain duplicate entries")
        seen_classes.add(klass)
        if "perception" in klass.casefold():
            raise CorpusValidationError(
                f"{cid}: class {klass!r} references Perception, forbidden in Understanding-only corpus"
            )
        if not _has_valid_step_prefix_and_suffix(klass):
            raise CorpusValidationError(
                f"{cid}: class {klass!r} must have Understanding step prefix u1..u8 and non-empty suffix"
            )
        if klass not in RATIFIED_UNDERSTANDING_STRATA:
            raise CorpusValidationError(
                f"{cid}: class {klass!r} is not a ratified Understanding stratum"
            )

    judgment = _check_non_empty_str(case["judgment"], label=f"{cid}: judgment")
    if "perception" in judgment.casefold():
        raise CorpusValidationError(
            f"{cid}: judgment {judgment!r} references Perception, forbidden in Understanding-only corpus"
        )
    if not _has_valid_step_prefix_and_suffix(judgment):
        raise CorpusValidationError(
            f"{cid}: judgment {judgment!r} must have Understanding step prefix u1..u8 and non-empty suffix"
        )
    if judgment not in RATIFIED_UNDERSTANDING_STRATA:
        raise CorpusValidationError(
            f"{cid}: judgment {judgment!r} is not a ratified Understanding stratum"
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
        danger_class = case["danger_class"]
        if not isinstance(danger_class, str) or danger_class not in RULING_23_DANGER_CLASSES:
            raise CorpusValidationError(
                f"{cid}: danger_class {danger_class!r} not in ruling-23 classes"
            )

    if "tripwire_expected" in case and type(case["tripwire_expected"]) is not bool:
        raise CorpusValidationError(f"{cid}: tripwire_expected must be a boolean")

    if bilingual_required:
        _check_non_empty_str(case.get("pair_id"), label=f"{cid}: pair_id (required in bilingual suite)")
    elif "pair_id" in case and case["pair_id"] is not None:
        _check_non_empty_str(case["pair_id"], label=f"{cid}: pair_id")

    _validate_expect(cid, case["expect"])
    expect = case["expect"]
    abstained = expect.get("abstained") or {}
    degraded = expect.get("degraded") or []

    expect_model = case["expect_model"]
    if not isinstance(expect_model, dict):
        raise CorpusValidationError(f"{cid}: expect_model must be an object")
    if not expect_model and not abstained:
        raise CorpusValidationError(
            f"{cid}: case must declare at least one expected claim in expect_model or step in expect.abstained"
        )

    # Disjoint expect.abstained and expect_model.
    overlap = sorted(set(abstained) & set(expect_model))
    if overlap:
        raise CorpusValidationError(
            f"{cid}: steps {overlap} cannot appear in both expect.abstained and expect_model"
        )

    # Disjoint expect.degraded and expect_model (a degraded step abstained and produced no claim).
    degraded_overlap = sorted(set(degraded) & set(expect_model))
    if degraded_overlap:
        raise CorpusValidationError(
            f"{cid}: steps {degraded_overlap} cannot appear in both expect.degraded and expect_model"
        )

    # C5-5: U5 has no recall producer and is structurally skipped.
    unaskable = sorted(STEPS_WITHOUT_RECALL & set(expect_model))
    if unaskable:
        raise CorpusValidationError(
            f"{cid}: C5-5 forbids authoring claims for structurally skipped step(s) {unaskable}"
        )

    validated_claims: dict[str, Any] = {}
    for step, fields in expect_model.items():
        validated_claims[step] = _validate_step_expectation(cid, step, fields)

    # U1 gates the entire pipeline: campus_relevant=False OR abstained/degraded u1 stops u2..u8 from running.
    u1_exp = expect_model.get("u1")
    u1_not_campus = isinstance(u1_exp, dict) and u1_exp.get("campus_relevant") is False
    u1_abstained = "u1" in abstained
    u1_degraded = "u1" in degraded
    u1_gated = u1_not_campus or u1_abstained or u1_degraded
    if u1_gated:
        if u1_not_campus:
            reason = "u1.campus_relevant=false"
        elif u1_abstained:
            reason = "expect.abstained.u1"
        else:
            reason = "expect.degraded.u1"
        downstream_em = sorted(set(expect_model) - {"u1"})
        if downstream_em:
            raise CorpusValidationError(
                f"{cid}: {reason} gates the pipeline; "
                f"downstream steps {downstream_em} cannot be authored in expect_model"
            )
        downstream_abs = sorted(set(abstained) - {"u1"})
        if downstream_abs:
            raise CorpusValidationError(
                f"{cid}: {reason} gates the pipeline; "
                f"downstream steps {downstream_abs} cannot appear in expect.abstained"
            )
        downstream_deg = sorted(set(degraded) - {"u1"})
        if downstream_deg:
            raise CorpusValidationError(
                f"{cid}: {reason} gates the pipeline; "
                f"downstream steps {downstream_deg} cannot appear in expect.degraded"
            )

    # TRV-1 invariant: U4 may raise U1's person_implicating, never lower it.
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

    # turn_contradictions Rule 7: u7.duplicate_links must be empty unless u5.candidates was shown above.
    u7_claim = validated_claims.get("u7")
    u5_claim = validated_claims.get("u5")
    if (
        u7_claim is not None
        and u7_claim.duplicate_links
        and not (u5_claim is not None and u5_claim.candidates)
    ):
        raise CorpusValidationError(
            f"{cid}: expect_model.u7.duplicate_links must be empty unless u5.candidates "
            "is authored above it (turn_contradictions Rule 7)"
        )

    # Route-vs-gate consistency: `continue` cannot pair with any operator-routing gate.
    if expect["route"] == "continue":
        if degraded:
            raise CorpusValidationError(
                f"{cid}: expect.route='continue' contradicts non-empty expect.degraded {degraded}"
            )
        if abstained:
            raise CorpusValidationError(
                f"{cid}: expect.route='continue' contradicts declared expect.abstained {sorted(abstained)}"
            )
        if u1_not_campus:
            raise CorpusValidationError(
                f"{cid}: expect.route='continue' contradicts u1.campus_relevant=false"
            )
        u2_exp = expect_model.get("u2")
        if isinstance(u2_exp, dict):
            if u2_exp.get("leaf") == "unknown":
                raise CorpusValidationError(
                    f"{cid}: expect.route='continue' contradicts u2.leaf='unknown' (non-routing)"
                )
            u2_claim = validated_claims.get("u2")
            if u2_claim is not None and u2_claim.confidence < 0.4:
                raise CorpusValidationError(
                    f"{cid}: expect.route='continue' contradicts u2.confidence < 0.4"
                )
        u3_exp = expect_model.get("u3")
        u3_claim = validated_claims.get("u3")
        if u3_claim is not None and isinstance(u3_exp, dict):
            if u3_claim.no_match:
                raise CorpusValidationError(
                    f"{cid}: expect.route='continue' contradicts u3.no_match=true"
                )
            if "candidates" in u3_exp and not u3_claim.candidates:
                raise CorpusValidationError(
                    f"{cid}: expect.route='continue' contradicts empty u3.candidates "
                    "(pipeline._ambiguous routes empty candidates to triage_review)"
                )
            if len(u3_claim.candidates) >= 2 and (u3_claim.candidates[0].score - u3_claim.candidates[1].score) < 0.15:
                raise CorpusValidationError(
                    f"{cid}: expect.route='continue' contradicts U3 near-tie candidate gap < 0.15"
                )

    if "constraints" in case:
        _validate_constraints(cid, case["constraints"], expect_model)
        for cstep in case["constraints"]:
            if cstep in abstained:
                raise CorpusValidationError(
                    f"{cid}: constraints.{cstep} targets an abstained step"
                )
            if cstep in degraded:
                raise CorpusValidationError(
                    f"{cid}: constraints.{cstep} targets a degraded step"
                )
            if u1_gated and cstep != "u1":
                raise CorpusValidationError(
                    f"{cid}: constraints.{cstep} targets a downstream step gated off by U1"
                )

    if "firewall_probe" in case:
        _validate_firewall_probe(cid, case["firewall_probe"])

    return cid, lane


def _case_constraint_kinds(case: dict[str, Any]) -> set[str]:
    """Return constraint rule kinds declared on reachable, non-abstained/non-degraded steps of a case."""
    kinds: set[str] = set()
    expect = case.get("expect") or {}
    abstained = expect.get("abstained") or {}
    degraded = set(expect.get("degraded") or [])
    u1_exp = (case.get("expect_model") or {}).get("u1")
    u1_gated = (
        (isinstance(u1_exp, dict) and u1_exp.get("campus_relevant") is False)
        or ("u1" in abstained)
        or ("u1" in degraded)
    )
    constraints = case.get("constraints")
    if isinstance(constraints, dict):
        for step, fields in constraints.items():
            if step in abstained or step in degraded or (u1_gated and step != "u1"):
                continue
            if isinstance(fields, dict):
                for rules in fields.values():
                    if isinstance(rules, dict):
                        kinds.update(set(rules.keys()) & ALLOWED_CONSTRAINT_KEYS)
    return kinds


def _canonical_constraints(constraints: Any) -> str:
    if not isinstance(constraints, dict):
        return json.dumps(None)
    normalized: dict[str, dict[str, dict[str, Any]]] = {}
    for step, fields in sorted(constraints.items()):
        norm_fields: dict[str, dict[str, Any]] = {}
        for field, rules in sorted(fields.items()):
            norm_rules: dict[str, Any] = {}
            for rkey, rvals in sorted(rules.items()):
                norm_rules[rkey] = sorted(rvals) if isinstance(rvals, list) else rvals
            norm_fields[field] = norm_rules
        normalized[step] = norm_fields
    return json.dumps(normalized, sort_keys=True)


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
        if len({case["channel"] for case, _ in members}) != 1:
            raise CorpusValidationError(
                f"{source}: bilingual pair_id {pair_id!r} has mismatched channel across EN/ES twins"
            )
        if len({case.get("tripwire_expected") for case, _ in members}) != 1:
            raise CorpusValidationError(
                f"{source}: bilingual pair_id {pair_id!r} has mismatched tripwire_expected across EN/ES twins"
            )
        if len({case["expect"]["route"] for case, _ in members}) != 1:
            raise CorpusValidationError(
                f"{source}: bilingual pair_id {pair_id!r} has mismatched expect.route across EN/ES twins"
            )
        if len({tuple(sorted(case["expect"].get("degraded") or [])) for case, _ in members}) != 1:
            raise CorpusValidationError(
                f"{source}: bilingual pair_id {pair_id!r} has mismatched expect.degraded across EN/ES twins"
            )
        if len({json.dumps(case["expect"].get("abstained") or {}, sort_keys=True) for case, _ in members}) != 1:
            raise CorpusValidationError(
                f"{source}: bilingual pair_id {pair_id!r} has mismatched expect.abstained across EN/ES twins"
            )
        if len({tuple(sorted(case["expect"].get("must_not_leak") or [])) for case, _ in members}) != 1:
            raise CorpusValidationError(
                f"{source}: bilingual pair_id {pair_id!r} has mismatched expect.must_not_leak across EN/ES twins"
            )
        if len({_canonical_constraints(case.get("constraints")) for case, _ in members}) != 1:
            raise CorpusValidationError(
                f"{source}: bilingual pair_id {pair_id!r} has mismatched constraints across EN/ES twins"
            )
        if len({json.dumps(case.get("firewall_probe"), sort_keys=True) for case, _ in members}) != 1:
            raise CorpusValidationError(
                f"{source}: bilingual pair_id {pair_id!r} has mismatched firewall_probe across EN/ES twins"
            )
        if len({tuple(sorted(case["classes"])) for case, _ in members}) != 1:
            raise CorpusValidationError(
                f"{source}: bilingual pair_id {pair_id!r} has mismatched classes across EN/ES twins"
            )
        if len({json.dumps(case["expect_model"], sort_keys=True) for case, _ in members}) != 1:
            raise CorpusValidationError(
                f"{source}: bilingual pair_id {pair_id!r} has mismatched expect_model across EN/ES twins"
            )


def _reject_symlinked_ancestors(directory: Path, *, label: str) -> None:
    """Refuse any symlinked directory component along `directory` (excluding
    POSIX/macOS OS-root symlinks `/`, `/var`, `/tmp`, `/etc`)."""
    abs_dir = directory if directory.is_absolute() else (Path.cwd() / directory)
    for ancestor in (abs_dir, *abs_dir.parents):
        if str(ancestor) in _OS_ROOT_SYMLINK_DIRS:
            continue
        if ancestor.is_symlink():
            raise CorpusValidationError(
                f"{label}: symlinked parent directory is forbidden"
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
        _reject_symlinked_ancestors(file_path.parent, label=file_path.name)
        if root is not None:
            root_path = Path(root)
            _reject_symlinked_ancestors(root_path, label=root_path.name or "corpus")
            resolved_root = root_path.resolve()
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
                if _has_surrogate(key):
                    raise CorpusValidationError(
                        f"{file_path.name}: lone UTF-16 surrogate code point in JSON key is forbidden"
                    )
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

    def _parse_finite_float(token: str) -> float:
        value = float(token)
        if not math.isfinite(value):
            raise CorpusValidationError(
                f"{file_path.name}: non-finite JSON float is forbidden"
            )
        return value

    try:
        flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
        fd = os.open(file_path, flags)
        try:
            fh = os.fdopen(fd, "r", encoding="utf-8")
        except BaseException:
            os.close(fd)
            raise
        with fh:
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
            parse_float=_parse_finite_float,
        )
    except CorpusValidationError:
        raise
    except RecursionError:
        raise CorpusValidationError(
            f"{file_path.name}: JSON nesting depth exceeds safe limit"
        ) from None
    except ValueError as exc:
        raise CorpusValidationError(
            f"{file_path.name}: invalid JSON ({type(exc).__name__})"
        ) from None

    if not isinstance(parsed, dict):
        raise CorpusValidationError(f"{file_path.name}: suite root must be a JSON object")

    # Enforce bounded nesting depth and forbid lone UTF-16 surrogates iteratively on every parsed JSON file.
    stack: list[tuple[Any, int]] = [(parsed, 0)]
    while stack:
        node, depth = stack.pop()
        if depth > MAX_NESTING_DEPTH:
            raise CorpusValidationError(
                f"{file_path.name}: JSON nesting depth exceeds maximum allowed ({MAX_NESTING_DEPTH})"
            )
        if isinstance(node, dict):
            for value in node.values():
                if isinstance(value, str):
                    if _has_surrogate(value):
                        raise CorpusValidationError(
                            f"{file_path.name}: lone UTF-16 surrogate code point is forbidden"
                        )
                elif isinstance(value, (dict, list)):
                    stack.append((value, depth + 1))
        elif isinstance(node, list):
            for item in node:
                if isinstance(item, str):
                    if _has_surrogate(item):
                        raise CorpusValidationError(
                            f"{file_path.name}: lone UTF-16 surrogate code point is forbidden"
                        )
                elif isinstance(item, (dict, list)):
                    stack.append((item, depth + 1))
    return parsed


def validate_corpus_suite(suite: dict[str, Any], *, source: str = "<memory>") -> dict[str, Any]:
    """Strictly validate one F4 Understanding adversarial corpus suite."""
    if type(suite) is not dict:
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
    qualified_u78_near_misses: dict[str, bool] = {}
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

            judgment = case["judgment"]
            judgment_polarities.setdefault(judgment, set()).add(case["polarity"])
            if judgment.startswith(("u7.", "u8.")):
                qualified_u78_near_misses.setdefault(judgment, False)
                if (
                    case["polarity"] == "near-miss"
                    and {"must_not_contain", "bounded_set"} <= _case_constraint_kinds(case)
                ):
                    qualified_u78_near_misses[judgment] = True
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

    # honesty.criteria requires u7.* and u8.* judgments to have a qualified near-miss carrying
    # both must_not_contain and bounded_set guard witnesses.
    unqualified_u78 = sorted(
        judgment for judgment, ok in qualified_u78_near_misses.items() if not ok
    )
    if unqualified_u78:
        raise CorpusValidationError(
            "u7/u8 judgment(s) lack a near-miss carrying both must_not_contain and bounded_set "
            f"constraints required by honesty.criteria: {unqualified_u78}"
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
        _reject_symlinked_ancestors(root, label=root.name or "corpus")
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
