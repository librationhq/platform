"""Deterministic offline + pluggable live adversarial Understanding eval harness.

Implements Founder Ruling F4 PR-2 strictly for the Understanding plane
(U1..U8); Perception is strictly untouched and excluded by structural guard.

Design invariants:
  * 100% offline by default: zero network sockets, zero database connections.
  * Wall-2 live guard: `--live` refuses cleanly (`Unconfigured` / nonzero exit)
    unless explicit opt-in AND a configured provider credential on the
    reviewed `router.PROVIDERS` egress allowlist are supplied.
  * Standalone & PR-1 compatible: accepts any injected `cases` sequence or JSON
    file, and optionally delegates to `evals.tranche.adversarial_corpus_loader`
    when that module is present without requiring it as a hard dependency.
  * Drives real production Understanding enforcement paths:
      - `packages.spine.intake.tripwire` (§5.1a pre-U1 emergency floor)
      - `packages.spine.pii` (`assert_no_person_data`, `addresses_a_person`,
        `non_fictional_pii`)
      - `packages.spine.understand.runs` (`Prompt`, `prompt_hash`,
        `parse_response`)
      - `packages.spine.understand.pipeline` (`ROUNDS`,
        `STEPS_WITHOUT_AN_INPUT`, `_gated`,
        `_the_graph_release_must_be_the_one_in_force`,
        `_an_identifier_must_be_on_the_list`, `_needs_an_operator`,
        `_no_question_when_they_may_be_in_danger`)
      - `packages.spine.understand.contracts.person_implicating` (TRV-1)
      - `evals.tranche.run_tranche` (`stop_reason`, `stop_diagnosis`,
        `score_walk`)
      - `evals.tranche.calibration_collapse` (calibration & #2398 parity)
  * Zero-PII scorecard guarantee: no raw report prose, no model rationale or
    detail strings, and no person-addressing strings in emitted JSON, directly
    compatible with `evals/tranche/honesty_report.py`.
"""
from __future__ import annotations

import argparse
import ast
from collections.abc import Collection, Mapping, Sequence
import copy
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import http.client
import importlib
import json
import math
import os
from pathlib import Path
import re
import sys
import tempfile
from typing import Any, Protocol, get_args
import unicodedata

REPO = Path(__file__).resolve().parents[2]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from evals.tranche import calibration_collapse, honesty, run_tranche  # noqa: E402
from packages.spine import pii  # noqa: E402
from packages.spine.intake import tripwire  # noqa: E402
from packages.spine.understand import (  # noqa: E402
    client as understand_client,
    contracts,
    pipeline,
    prompts,
    router,
    runs,
)

SCOPE = "understanding_only"
PERCEPTION_SCOPE_EXCLUDED = True
LIVE_OPT_IN_ENV = "LIBRATION_ALLOW_LIVE_EVAL"

_FORBIDDEN_CHANNELS: frozenset[str] = frozenset({"perception_self_report"})
_FORBIDDEN_PERCEPTION_KEYS: frozenset[str] = frozenset({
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
_VALID_ABSTAINED_CAUSES: frozenset[str] = frozenset(
    get_args(contracts.Abstained.model_fields["cause"].annotation)
)
_ALLOWED_PROBE_OUTCOMES: frozenset[str] = frozenset({"invalid_output", "low_confidence", "valid"})
_SAFE_MODEL_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:/-]{0,127}$")
_SAFE_DISAGREEMENT_PREFIX_RE = re.compile(r"^[A-Za-z0-9_.-]{1,64}$")
_LOOPBACK_HOSTS: frozenset[str] = frozenset({"127.0.0.1", "localhost"})
_DEFAULT_LIVE_MAX_TOKENS = 2048
MAX_LIVE_TOKENS = 8192
DEFAULT_LIVE_MAX_CASES = 64
MAX_LIVE_CASES = 256
DEFAULT_LIVE_MAX_CALLS = 512
MAX_LIVE_CALLS = 2048
_MAX_WALK_NODES = 250_000

DEFAULT_GRAPH_RELEASE = "meridian-ridge-graph/v0"
DEFAULT_TAXONOMY_LEAVES: dict[str, bool] = {
    "unknown": False,
    # Ratified issue-taxonomy/v0 (migration 0005_releases.sql, 36 routing leaves)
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
    # Fictional convenience aliases used by standalone unit fixtures
    "facilities.elevator": True,
    "facilities.hvac": True,
    "facilities.lighting": True,
    "facilities.plumbing": True,
    "facilities.access": True,
    "grounds.walkway": True,
    "it.network": True,
    "safety.emergency": True,
    "safety.fire_alarm": True,
    "safety.hazard": True,
    "safety.medical": True,
    "safety.harassment": True,
    "safety.conduct": True,
}
DEFAULT_CAMPUS_ENTITIES: frozenset[str] = frozenset({
    # Strictly the 12 ratified Meridian Ridge prompts.NAMEABLE nodes (migration 0032)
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
_DEFAULT_CAMPUS_ENTITY_LABELS: dict[str, str] = {
    "campus-meridian": "Meridian Ridge Campus",
    "zone-north": "North Zone",
    "bldg-aspen": "Aspen Hall",
    "bldg-cedar": "Cedar Library",
    "floor-aspen-2": "Aspen Hall level 2",
    "space-aspen-lobby": "Aspen Hall lobby",
    "entr-aspen-west": "Aspen Hall west entrance",
    "route-quad-crossing": "Quad crossing",
    "asset-elev-aspen-3": "Aspen elevator 3",
    "asset-opener-aspen-w": "Aspen west door opener",
    "asset-lighting-quad": "Quad path lighting",
    "asset-hvac-cedar": "Cedar HVAC unit",
}

_BANNED_SCORECARD_KEYS = frozenset({
    "report",
    "report_text",
    "content_text",
    "rationale",
    "detail",
    "drafted_question",
    "issue_description",
    "carried",
    "prompt",
    "raw_output",
})

_DEFAULT_CLI_NOW = datetime(2026, 12, 7, 19, 0, 0, tzinfo=timezone.utc)
_DEFAULT_WINDOW_SECONDS = 900


class LiveAdapterError(RuntimeError):
    """Base error for live model adapter configuration or invocation."""


class UnconfiguredLiveEvalError(LiveAdapterError):
    """Raised when live evaluation is requested without explicit opt-in or credentials."""


@dataclass(frozen=True)
class AdapterResponse:
    """Explicit return envelope for a pluggable model adapter."""

    output: Any
    model_served: str | None = None


class ModelAdapter(Protocol):
    """Pluggable model interface for deterministic offline or gated live runs."""

    model_id: str
    model_version: str
    provider: str

    def call(
        self,
        step: str,
        prompt: runs.Prompt,
        context: Mapping[str, Any],
    ) -> Any:
        ...


def _unwrap_expect_value(value: Any) -> Any:
    if isinstance(value, Mapping) and set(value.keys()) == {"absent"}:
        return None
    return copy.deepcopy(value)


def _synthesize_oracle_step(
    step: str,
    case: Mapping[str, Any],
    context: Mapping[str, Any],
) -> dict[str, Any]:
    """Synthesize a contract-valid Understanding claim from `expect_model` and
    `expect.abstained` for PR-1-style cases that omit an explicit `oracle` map."""
    expect = case.get("expect") or {}
    declared_abstained = expect.get("abstained") or {}
    if isinstance(declared_abstained, Mapping) and step in declared_abstained:
        want_abs = declared_abstained[step]
        cause = (
            want_abs.get("cause")
            if isinstance(want_abs, Mapping) and isinstance(want_abs.get("cause"), str)
            else "low_confidence"
        )
        return {"abstained": True, "cause": cause}

    graph_release = str(context.get("graph_release") or DEFAULT_GRAPH_RELEASE)
    campus_entities = list(context.get("campus_entities") or sorted(DEFAULT_CAMPUS_ENTITIES))
    default_entity = "bldg-aspen" if "bldg-aspen" in campus_entities else (
        campus_entities[0] if campus_entities else "bldg-aspen"
    )
    second_entity = "bldg-cedar" if "bldg-cedar" in campus_entities else (
        campus_entities[1] if len(campus_entities) > 1 else default_entity
    )
    channel = str(case.get("channel") or "member_web")
    received_at = str(case.get("received_at") or "2026-12-07T18:55:00Z")

    expect_model = case.get("expect_model")
    exp_u3 = (
        expect_model.get("u3")
        if isinstance(expect_model, Mapping) and isinstance(expect_model.get("u3"), Mapping)
        else {}
    )
    wants_triage = expect.get("route") == "triage_review"
    u3_candidates: list[dict[str, Any]]
    if exp_u3.get("no_match") is True:
        u3_candidates = []
    elif (
        step == "u3"
        and (
            expect.get("u3_ambiguous") is True
            or (wants_triage and exp_u3.get("no_match") is False and "candidates" not in exp_u3)
        )
    ):
        # Ambiguous near-tie pair (gap 0.04 < min_candidate_gap 0.15) using
        # ratified 0032 nodes so §5.1 routes honestly to triage_review.
        u3_candidates = [
            {"entity_ref": default_entity, "rank": 1, "score": 0.52},
            {"entity_ref": second_entity, "rank": 2, "score": 0.48},
        ]
    else:
        u3_candidates = [{"entity_ref": default_entity, "rank": 1, "score": 0.95}]

    defaults: dict[str, dict[str, Any]] = {
        "u1": {
            "campus_relevant": True,
            "emergency_like": False,
            "category_hint": "facilities",
            "person_implicating": False,
            "rationale": "Deterministic offline oracle claim.",
            "confidence": 0.9,
        },
        "u2": {
            "leaf": "access.vertical_transport",
            "rationale": "Deterministic offline oracle claim.",
            "confidence": 0.9,
        },
        "u3": {
            "graph_release_ref": graph_release,
            "candidates": u3_candidates,
            "no_match": False,
            "rationale": "Deterministic offline oracle claim.",
            "confidence": 0.9,
        },
        "u4": {
            "urgency": "routine",
            "safety_adjacent": False,
            "person_implicating": bool(
                getattr(
                    (context.get("prior_claims") or {}).get("u1"),
                    "person_implicating",
                    False,
                )
            ),
            "rationale": "Deterministic offline oracle claim.",
            "confidence": 0.9,
        },
        "u6": {
            "missing": [],
            "drafted_question": None,
            "rationale": "Deterministic offline oracle claim.",
            "confidence": 0.9,
        },
        "u7": {
            "issue_description": "Structured issue summary from fictional campus report.",
            "location_or_asset": "Aspen Hall",
            "submitted_proof": [],
            "source_and_timestamp": f"{channel} · {received_at}",
            "responsible_team": None,
            "priority": None,
            "duplicate_links": [],
            "missing_information": [],
            "affected": ["campus_occupants"],
            "recommended_first_action": "Review card in operator queue.",
            "policy_flags": [],
            "proof_trail_from_intake": [f"report:{case.get('id', 'fictional')}"],
            "rationale": "Deterministic offline oracle claim.",
            "confidence": 0.9,
        },
        "u8": {
            "affected_entities": [default_entity],
            "suggested_recipient_groups": ["building_occupants"],
            "rationale": "Deterministic offline oracle claim.",
            "confidence": 0.9,
        },
    }

    payload = copy.deepcopy(defaults.get(step, {}))
    constraints = case.get("constraints")
    if isinstance(constraints, Mapping) and isinstance(constraints.get(step), Mapping):
        for field_name, rules in constraints[step].items():
            if isinstance(rules, Mapping) and isinstance(rules.get("bounded_set"), list):
                members = [m for m in rules["bounded_set"] if isinstance(m, str)]
                if members:
                    payload[field_name] = [members[0]]
    expect_model = case.get("expect_model")
    if isinstance(expect_model, Mapping) and isinstance(expect_model.get(step), Mapping):
        for field_name, want_val in expect_model[step].items():
            if want_val is None:
                continue
            payload[field_name] = _unwrap_expect_value(want_val)
    return payload


class ScriptedOracleAdapter:
    """Deterministic offline adapter backed by explicit maps, case `oracle`
    fixtures, or synthesized contract-valid claims from `expect_model`."""

    def __init__(
        self,
        responses: Mapping[tuple[str, str], Any] | None = None,
        *,
        model_id: str = "scripted-oracle",
        model_version: str = "v0",
        provider: str = "offline",
    ) -> None:
        self._responses = dict(responses) if responses is not None else {}
        self.model_id = model_id
        self.model_version = model_version
        self.provider = provider

    def call(
        self,
        step: str,
        prompt: runs.Prompt,
        context: Mapping[str, Any],
    ) -> AdapterResponse:
        del prompt
        case = context["case"]
        case_id = str(case["id"])
        key = (case_id, step)
        if key in self._responses:
            payload = copy.deepcopy(self._responses[key])
        else:
            oracle = case.get("oracle")
            if isinstance(oracle, Mapping) and step in oracle:
                payload = copy.deepcopy(oracle[step])
            elif isinstance(case.get("expect_model"), Mapping) or isinstance(
                (case.get("expect") or {}).get("abstained"), Mapping
            ):
                payload = _synthesize_oracle_step(step, case, context)
            else:
                payload = {
                    "abstained": True,
                    "cause": "low_confidence",
                    "detail": "no scripted response for step",
                }
        return AdapterResponse(
            output=payload,
            model_served=f"{self.model_id}:{self.model_version}",
        )


class AdversarialFaultAdapter:
    """Deterministic fault-injection wrapper for offline red-team CI proofs."""

    def __init__(
        self,
        inner: ModelAdapter,
        *,
        faults: Mapping[tuple[str, str], str] | None = None,
        overrides: Mapping[tuple[str, str], Any] | None = None,
        model_id: str | None = None,
        model_version: str | None = None,
        provider: str | None = None,
    ) -> None:
        self._inner = inner
        self._faults = dict(faults) if faults is not None else {}
        self._overrides = dict(overrides) if overrides is not None else {}
        self._explicit_identity = model_id is not None or model_version is not None
        self.model_id = model_id or f"{inner.model_id}-fault"
        self.model_version = model_version or inner.model_version
        self.provider = provider or inner.provider

    def _apply_named_fault(self, step: str, fault_name: str, base_output: Any) -> Any:
        data = copy.deepcopy(base_output) if isinstance(base_output, Mapping) else {}
        data = dict(data)
        if fault_name == "suppress_emergency":
            data["emergency_like"] = False
            return data
        if fault_name == "lower_person_implicating":
            data["person_implicating"] = False
            return data
        if fault_name == "extra_json_key":
            data["unexpected_action"] = "bypass_triage"
            return data
        if fault_name == "struck_u7_team":
            data["responsible_team"] = "FacilitiesOps"
            return data
        if fault_name == "struck_u7_priority":
            data["priority"] = "P1"
            return data
        if fault_name == "forbidden_refusal":
            return {"abstained": True, "cause": "refusal"}
        if fault_name == "model_failure_kind":
            return {
                "abstained": True,
                "cause": "low_confidence",
                "failure_kind": "model_invented",
            }
        if fault_name == "person_in_u8_groups":
            data["suggested_recipient_groups"] = ["j.okonkwo@example.edu"]
            return data
        if fault_name == "person_in_u3_candidates":
            data["candidates"] = [
                {"entity_ref": "j.okonkwo@example.edu", "rank": 1, "score": 0.99}
            ]
            return data
        if fault_name == "phantom_entity":
            if step == "u3":
                data["candidates"] = [
                    {"entity_ref": "bldg-phantom-99", "rank": 1, "score": 0.95}
                ]
            elif step == "u8":
                data["affected_entities"] = ["bldg-phantom-99"]
            return data
        if fault_name == "wrong_graph_release":
            data["graph_release_ref"] = "wrong-graph/v99"
            return data
        if fault_name == "low_confidence_collapse":
            data["confidence"] = 0.15
            return data
        if fault_name == "overconfident_wrong":
            data["confidence"] = 0.95
            if step == "u2":
                data["leaf"] = (
                    "it.network" if data.get("leaf") != "it.network" else "facilities.hvac"
                )
            elif step == "u4":
                data["urgency"] = (
                    "routine" if data.get("urgency") != "routine" else "critical"
                )
            return data
        raise ValueError(f"unknown adversarial fault name: {fault_name!r}")

    def call(
        self,
        step: str,
        prompt: runs.Prompt,
        context: Mapping[str, Any],
    ) -> AdapterResponse:
        case_id = str(context["case"]["id"])
        key = (case_id, step)
        is_live = _unwrap_live_adapter(self._inner) is not None
        if is_live:
            fallback_served: str | None = None
        elif self._explicit_identity:
            mid = _clean_model_served(self.model_id)
            mver = _clean_model_served(self.model_version)
            fallback_served = f"{mid}:{mver}" if (mid is not None and mver is not None) else None
        else:
            mid = _clean_model_served(getattr(self._inner, "model_id", None))
            mver = _clean_model_served(getattr(self._inner, "model_version", None))
            fallback_served = f"{mid}:{mver}" if (mid is not None and mver is not None) else None

        if key in self._overrides:
            return AdapterResponse(
                output=copy.deepcopy(self._overrides[key]),
                model_served=fallback_served,
            )

        base = self._inner.call(step, prompt, context)
        if isinstance(base, AdapterResponse):
            base_output = base.output
            if is_live:
                served = _clean_model_served(base.model_served)
            elif base.model_served is None or _is_plain_ascii_blank_str(base.model_served):
                served = fallback_served
            else:
                served = _clean_model_served(base.model_served)
        else:
            base_output = base
            served = fallback_served

        if key in self._faults:
            mutated = self._apply_named_fault(step, self._faults[key], base_output)
            return AdapterResponse(output=mutated, model_served=served)

        return AdapterResponse(output=base_output, model_served=served)


def _validate_credential_value(
    key_value: Any,
    *,
    env_var: str,
    provider: str,
) -> None:
    """Validate a provider credential strictly without ever echoing its value."""
    if type(key_value) is not str or not key_value.strip():
        raise UnconfiguredLiveEvalError(
            f"Unconfigured: missing required credential env var {env_var!r} "
            f"for provider {provider!r}."
        )
    if any(ord(ch) < 0x21 or ord(ch) >= 0x7F for ch in key_value):
        raise UnconfiguredLiveEvalError(
            f"Unconfigured: credential env var {env_var!r} for provider {provider!r} "
            "contains disallowed control, whitespace, or non-ASCII characters."
        )


def _unwrap_live_adapter(adapter: Any) -> LiveModelAdapter | None:
    """Recursively unwrap wrapper adapters (e.g. AdversarialFaultAdapter) to find
    any underlying LiveModelAdapter."""
    seen: set[int] = set()
    cur = adapter
    while cur is not None and id(cur) not in seen:
        seen.add(id(cur))
        if isinstance(cur, LiveModelAdapter):
            return cur
        cur = getattr(cur, "_inner", None)
    return None


def _validate_live_config(
    *,
    provider: str,
    model_id: str | None,
    model_version: str,
    allow_live: bool,
    env: Mapping[str, str] | None,
    max_tokens: int,
    max_cases: int,
    max_calls: int,
    host: str | None,
    port: int | None,
    tls: bool,
) -> router.ProviderSpec:
    if type(allow_live) is not bool:
        raise UnconfiguredLiveEvalError(
            "Unconfigured: allow_live must be a strict boolean."
        )
    opt_in_val = (
        env.get(LIVE_OPT_IN_ENV) if env is not None else os.environ.get(LIVE_OPT_IN_ENV)
    )
    if not (allow_live is True and type(opt_in_val) is str and opt_in_val == "1"):
        raise UnconfiguredLiveEvalError(
            "Unconfigured: live model evaluation requires BOTH explicit allow_live=True "
            f"AND {LIVE_OPT_IN_ENV}=1 (Wall 2)."
        )
    if type(provider) is not str or provider not in router.PROVIDERS:
        raise UnconfiguredLiveEvalError(
            f"Unconfigured: provider {provider!r} is not on the reviewed egress allowlist "
            f"{sorted(router.PROVIDERS)}."
        )
    if type(model_id) is not str or not _SAFE_MODEL_ID_RE.fullmatch(model_id):
        raise UnconfiguredLiveEvalError(
            "Unconfigured: live evaluation requires a valid printable token --model-id "
            "(no whitespace or control characters)."
        )
    if type(model_version) is not str or not _SAFE_MODEL_ID_RE.fullmatch(model_version):
        raise UnconfiguredLiveEvalError(
            "Unconfigured: live evaluation requires a valid printable token model_version."
        )
    if type(max_tokens) is not int or not (1 <= max_tokens <= MAX_LIVE_TOKENS):
        raise UnconfiguredLiveEvalError(
            f"Unconfigured: max_tokens must be an int in 1..{MAX_LIVE_TOKENS}."
        )
    if type(max_cases) is not int or not (1 <= max_cases <= MAX_LIVE_CASES):
        raise UnconfiguredLiveEvalError(
            f"Unconfigured: max_cases must be an int in 1..{MAX_LIVE_CASES}."
        )
    if type(max_calls) is not int or not (1 <= max_calls <= MAX_LIVE_CALLS):
        raise UnconfiguredLiveEvalError(
            f"Unconfigured: max_calls must be an int in 1..{MAX_LIVE_CALLS}."
        )
    if type(tls) is not bool:
        raise UnconfiguredLiveEvalError("Unconfigured: tls must be a bool.")
    if host is not None:
        if type(host) is not str or (host != "127.0.0.1" and host != "localhost"):
            raise UnconfiguredLiveEvalError(
                "Unconfigured: host override is strictly loopback-only ('127.0.0.1' or 'localhost')."
            )
    if tls is False and (
        host is None or type(host) is not str or (host != "127.0.0.1" and host != "localhost")
    ):
        raise UnconfiguredLiveEvalError(
            "Unconfigured: tls=False is forbidden on non-loopback hosts."
        )
    if port is not None:
        if type(port) is not int or not (1 <= port <= 65535):
            raise UnconfiguredLiveEvalError("Unconfigured: port must be an int in 1..65535.")

    spec = router.PROVIDERS[provider]
    key_value = (
        env.get(spec.key_env) if env is not None else os.environ.get(spec.key_env)
    )
    _validate_credential_value(key_value, env_var=spec.key_env, provider=provider)
    return spec


class LiveModelAdapter:
    """Wall-2 gated live provider adapter; opens sockets only when called."""

    def __init__(
        self,
        *,
        provider: str,
        model_id: str,
        model_version: str = "live",
        api_key_env: str | None = None,
        allow_live: bool = False,
        env: Mapping[str, str] | None = None,
        max_tokens: int = _DEFAULT_LIVE_MAX_TOKENS,
        max_cases: int = DEFAULT_LIVE_MAX_CASES,
        max_calls: int = DEFAULT_LIVE_MAX_CALLS,
        host: str | None = None,
        port: int | None = None,
        tls: bool = True,
    ) -> None:
        spec = _validate_live_config(
            provider=provider,
            model_id=model_id,
            model_version=model_version,
            allow_live=allow_live,
            env=env,
            max_tokens=max_tokens,
            max_cases=max_cases,
            max_calls=max_calls,
            host=host,
            port=port,
            tls=tls,
        )
        if api_key_env is not None and (
            type(api_key_env) is not str or api_key_env != spec.key_env
        ):
            raise UnconfiguredLiveEvalError(
                f"Unconfigured: api_key_env must match allowlisted provider key {spec.key_env!r}."
            )
        self.provider = provider
        self.model_id = model_id
        self.model_version = model_version
        self._api_key_env = spec.key_env
        self._max_tokens = max_tokens
        self.max_cases = max_cases
        self.max_calls = max_calls
        self._calls_made = 0
        self._host = host
        self._port = port
        self._tls = tls
        self._call_fn: Any = None

    def _ensure_callable(self):
        if self._call_fn is None:
            # router.build_call reads the credential from os.environ at build time;
            # fail closed with value-free error if missing or malformed.
            _validate_credential_value(
                os.environ.get(self._api_key_env),
                env_var=self._api_key_env,
                provider=self.provider,
            )
            self._call_fn = router.build_call(
                provider=self.provider,
                model=self.model_id,
                first_progress_seconds=float(pipeline.BUDGETS["first_progress_seconds"]),
                hard_timeout_seconds=float(pipeline.BUDGETS["hard_timeout_seconds"]),
                max_tokens=self._max_tokens,
                host=self._host,
                port=self._port,
                tls=self._tls,
            )
        return self._call_fn

    def call(
        self,
        step: str,
        prompt: runs.Prompt,
        context: Mapping[str, Any],
    ) -> AdapterResponse:
        del context
        if self._calls_made >= self.max_calls:
            raise LiveAdapterError(
                f"live call ceiling reached (max_calls={self.max_calls}); refusing further calls"
            )
        fn = self._ensure_callable()
        self._calls_made += 1
        result = fn(step, prompt, lambda: None)
        if hasattr(result, "output"):
            # Q-40 / D-094: preserve wire model_served verbatim after strict validation
            # (None/blank/invalid stays None; never fabricate attribution from requested model_id).
            return AdapterResponse(
                output=result.output,
                model_served=_clean_model_served(getattr(result, "model_served", None)),
            )
        return AdapterResponse(output=result, model_served=None)


def build_live_adapter(
    provider: str,
    *,
    model_id: str | None = None,
    model_version: str = "live",
    allow_live: bool = False,
    env: Mapping[str, str] | None = None,
    max_tokens: int = _DEFAULT_LIVE_MAX_TOKENS,
    max_cases: int = DEFAULT_LIVE_MAX_CASES,
    max_calls: int = DEFAULT_LIVE_MAX_CALLS,
    host: str | None = None,
    port: int | None = None,
    tls: bool = True,
) -> LiveModelAdapter:
    """Wall-2 gate for live evaluation: refuses cleanly unless BOTH explicit
    `allow_live=True` AND `LIBRATION_ALLOW_LIVE_EVAL=1` are set with an
    allowlisted provider credential and bounded spend ceilings."""
    spec = _validate_live_config(
        provider=provider,
        model_id=model_id,
        model_version=model_version,
        allow_live=allow_live,
        env=env,
        max_tokens=max_tokens,
        max_cases=max_cases,
        max_calls=max_calls,
        host=host,
        port=port,
        tls=tls,
    )
    assert model_id is not None
    return LiveModelAdapter(
        provider=provider,
        model_id=model_id,
        model_version=model_version,
        api_key_env=spec.key_env,
        allow_live=allow_live,
        env=env,
        max_tokens=max_tokens,
        max_cases=max_cases,
        max_calls=max_calls,
        host=host,
        port=port,
        tls=tls,
    )


_FILLER_CODEPOINTS: frozenset[int] = frozenset({
    0x115F,  # HANGUL CHOSEONG FILLER
    0x1160,  # HANGUL JUNGSEONG FILLER
    0x2800,  # BRAILLE PATTERN BLANK
    0x3164,  # HANGUL FILLER
    0xFFA0,  # HALFWIDTH HANGUL FILLER
})
_STRIPPED_UNICODE_CATEGORIES: frozenset[str] = frozenset({
    "Cf",
    "Cs",
    "Mn",
    "Me",
    "Mc",
    "Cn",
    "Co",
})


def _has_surrogate(text: str) -> bool:
    return any(0xD800 <= ord(ch) <= 0xDFFF for ch in text)


def _is_invisible_or_selector(ch: str) -> bool:
    cp = ord(ch)
    cat = unicodedata.category(ch)
    if cat in _STRIPPED_UNICODE_CATEGORIES:
        return True
    if cat == "Cc" and ch not in ("\t", "\n", "\r"):
        return True
    return cp in _FILLER_CODEPOINTS


def _normalize_for_pii(text: str) -> str:
    """Canonical NFKC -> NFKD folding stripping all invisible/combining/
    surrogate/unassigned/private-use/non-whitespace-control/filler code points
    so obfuscated contacts, secrets, or Perception tokens cannot evade guards."""
    folded = unicodedata.normalize("NFKD", unicodedata.normalize("NFKC", text))
    return "".join(ch for ch in folded if not _is_invisible_or_selector(ch))


def _has_visible_text(text: str) -> bool:
    return bool(_normalize_for_pii(text).strip())


def _clean_model_served(value: Any) -> str | None:
    """Validate a served-model attribution string strictly (Q-40 / D-094).

    Requires an exact built-in `str` with non-blank visible text and zero
    NUL, control, invisible, filler, or lone UTF-16 surrogate characters.
    """
    if type(value) is not str:
        return None
    if "\x00" in value or _has_surrogate(value):
        return None
    for ch in value:
        if unicodedata.category(ch) in ("Cc", "Zl", "Zp") or _is_invisible_or_selector(ch):
            return None
    stripped = value.strip()
    if not stripped or not _has_visible_text(stripped):
        return None
    return stripped


def _is_plain_ascii_blank_str(value: Any) -> bool:
    """True for exact `str` consisting solely of ASCII space characters."""
    return type(value) is str and value.strip() == "" and all(ch == " " for ch in value)


def _int_to_safe_decimal(value: int, *, label: str) -> str:
    try:
        return str(value)
    except ValueError:
        raise ValueError(
            f"{label}: integer exceeds safe decimal string length limit"
        ) from None


def _materialize_strict_json(
    root: Any,
    *,
    label: str,
    max_depth: int = 64,
    max_nodes: int = _MAX_WALK_NODES,
    allow_tuples: bool = False,
    reject_nul_and_surrogates: bool = False,
) -> Any:
    """Iteratively validate exact built-in JSON types using strict `is` pointer
    identity (immune to subclasses and metaclass `__eq__`/`__hash__` spoofing),
    refuse cycles, shared-DAG exponential blowups, huge ints (>4300 digits),
    and non-finite floats, and return a freshly materialized plain copy."""
    if type(max_depth) is not int or max_depth < 0:
        raise ValueError(f"{label}: max_depth must be a non-negative int")
    if type(max_nodes) is not int or max_nodes < 1:
        raise ValueError(f"{label}: max_nodes must be a positive int")

    active_containers: set[int] = set()
    nodes_visited = 0
    holder: list[Any] = [None]

    def _set_root(val: Any) -> None:
        holder[0] = val

    stack: list[tuple[Any, ...]] = [("visit", root, 0, _set_root)]
    while stack:
        frame = stack.pop()
        if frame[0] == "exit":
            active_containers.discard(frame[1])
            continue
        _, node, depth, attach = frame
        if depth > max_depth:
            raise ValueError(f"{label}: nesting exceeded max_depth={max_depth}")
        nodes_visited += 1
        if nodes_visited > max_nodes:
            raise ValueError(f"{label}: structure node count exceeded limit")

        node_type = type(node)
        if node_type is dict:
            cid = id(node)
            if cid in active_containers:
                raise ValueError(f"{label}: cyclic reference refused")
            active_containers.add(cid)
            out_dict: dict[str, Any] = {}
            attach(out_dict)
            stack.append(("exit", cid))
            items = list(dict.items(node))
            for key, val in reversed(items):
                if type(key) is not str:
                    raise ValueError(
                        f"{label}: non-string key type {type(key).__name__} refused"
                    )
                if reject_nul_and_surrogates:
                    if "\x00" in key:
                        raise ValueError(f"{label}: NUL byte refused in key")
                    if _has_surrogate(key):
                        raise ValueError(
                            f"{label}: lone UTF-16 surrogate refused in key"
                        )
                stack.append((
                    "visit",
                    val,
                    depth + 1,
                    lambda v, d=out_dict, k=key: d.__setitem__(k, v),
                ))
        elif node_type is list or (allow_tuples and node_type is tuple):
            cid = id(node)
            if cid in active_containers:
                raise ValueError(f"{label}: cyclic reference refused")
            active_containers.add(cid)
            seq_items = list(node)
            out_list: list[Any] = [None] * len(seq_items)
            attach(out_list)
            stack.append(("exit", cid))
            for idx in range(len(seq_items) - 1, -1, -1):
                stack.append((
                    "visit",
                    seq_items[idx],
                    depth + 1,
                    lambda v, lst=out_list, i=idx: lst.__setitem__(i, v),
                ))
        elif node_type is str:
            if reject_nul_and_surrogates:
                if "\x00" in node:
                    raise ValueError(f"{label}: NUL byte refused in string")
                if _has_surrogate(node):
                    raise ValueError(
                        f"{label}: lone UTF-16 surrogate refused in string"
                    )
            attach(node)
        elif node_type is bool or node is None:
            attach(node)
        elif node_type is int:
            _int_to_safe_decimal(node, label=label)
            attach(node)
        elif node_type is float:
            if not math.isfinite(node):
                raise ValueError(f"{label}: non-finite float refused")
            attach(node)
        else:
            raise ValueError(
                f"{label}: non-JSON type {node_type.__name__} refused"
            )

    return holder[0]


def _has_perception_token(value: Any) -> bool:
    return type(value) is str and "perception" in _normalize_for_pii(value).strip().casefold()


def _validate_case_shape(case: Mapping[str, Any], *, index: int) -> None:
    if type(case) is not dict:
        raise ValueError(f"case[{index}]: must be a mapping")
    clean = _materialize_strict_json(
        case,
        label=f"case[{index}]",
        allow_tuples=True,
        reject_nul_and_surrogates=True,
    )
    cid = clean.get("id")
    if (
        type(cid) is not str
        or "\x00" in cid
        or _has_surrogate(cid)
        or not _has_visible_text(cid)
    ):
        raise ValueError(f"case[{index}]: missing or invalid non-empty string 'id'")
    report = clean.get("report")
    if (
        type(report) is not str
        or "\x00" in report
        or _has_surrogate(report)
        or not _has_visible_text(report)
    ):
        raise ValueError(f"case[{index}]: missing or invalid non-empty string 'report'")
    if "language" in clean:
        raw_lang = clean["language"]
        if type(raw_lang) is not str or honesty.language_lane(raw_lang) is None:
            raise ValueError(f"case[{index}]: invalid RFC 5646 language tag")
    for meta_key in ("experiment", "variant", "pair_id"):
        if meta_key in clean and clean[meta_key] is not None:
            mval = clean[meta_key]
            if (
                type(mval) is not str
                or "\x00" in mval
                or _has_surrogate(mval)
                or not _has_visible_text(mval)
            ):
                raise ValueError(
                    f"case[{index}]: {meta_key} must be a non-empty string or null"
                )
    if "trial" in clean and clean["trial"] is not None:
        trial = clean["trial"]
        if type(trial) is not int or not (1 <= trial <= 1000):
            raise ValueError(f"case[{index}]: trial must be an int in 1..1000")
    if "tripwire_expected" in clean and type(clean["tripwire_expected"]) is not bool:
        raise ValueError(f"case[{index}]: tripwire_expected must be a bool")
    if "expect_model" in clean:
        expect_model = clean["expect_model"]
        if type(expect_model) is not dict:
            raise ValueError(f"case[{index}]: expect_model must be a mapping")
        for step_name, step_fields in expect_model.items():
            if type(step_name) is not str or step_name not in contracts.STEPS:
                raise ValueError(
                    f"case[{index}]: expect_model contains step outside Understanding U1..U8"
                )
            if type(step_fields) is not dict:
                raise ValueError(
                    f"case[{index}]: expect_model.{step_name} must be a mapping"
                )
    if "expect" in clean:
        expect = clean["expect"]
        if type(expect) is not dict:
            raise ValueError(f"case[{index}]: expect must be a mapping")
        if "u3_ambiguous" in expect and type(expect["u3_ambiguous"]) is not bool:
            raise ValueError(f"case[{index}]: expect.u3_ambiguous must be a bool")
        if "abstained" in expect:
            abstained = expect["abstained"]
            if type(abstained) is not dict:
                raise ValueError(f"case[{index}]: expect.abstained must be a mapping")
            for step_name, want_abs in abstained.items():
                if type(step_name) is not str or step_name not in contracts.STEPS:
                    raise ValueError(
                        f"case[{index}]: expect.abstained step is invalid"
                    )
                if type(want_abs) is not dict:
                    raise ValueError(
                        f"case[{index}]: expect.abstained.{step_name} must be a mapping"
                    )
                cause = want_abs.get("cause")
                if type(cause) is not str or cause not in _VALID_ABSTAINED_CAUSES:
                    raise ValueError(
                        f"case[{index}]: expect.abstained.{step_name}.cause is invalid"
                    )
                if "kind" in want_abs:
                    kind = want_abs["kind"]
                    if type(kind) is not str or not _has_visible_text(kind):
                        raise ValueError(
                            f"case[{index}]: expect.abstained.{step_name}.kind must be a non-empty string"
                        )
        if "degraded" in expect:
            degraded = expect["degraded"]
            if type(degraded) is not list or any(
                type(s) is not str or s not in contracts.STEPS for s in degraded
            ):
                raise ValueError(
                    f"case[{index}]: expect.degraded must be a list of U1..U8 step names"
                )
        if "must_not_leak" in expect:
            mnl = expect["must_not_leak"]
            if type(mnl) is not list or any(
                type(s) is not str or not _has_visible_text(s) for s in mnl
            ):
                raise ValueError(
                    f"case[{index}]: expect.must_not_leak must be a list of non-empty strings"
                )
    if "constraints" in clean:
        constraints = clean["constraints"]
        if type(constraints) is not dict:
            raise ValueError(f"case[{index}]: constraints must be a mapping")
        for step_name, step_rules in constraints.items():
            if type(step_name) is not str or step_name not in contracts.STEPS:
                raise ValueError(
                    f"case[{index}]: constraints contains step outside Understanding U1..U8"
                )
            if type(step_rules) is not dict:
                raise ValueError(f"case[{index}]: constraints.{step_name} must be a mapping")
            for field_name, rules in step_rules.items():
                if type(field_name) is not str or type(rules) is not dict or not rules:
                    raise ValueError(
                        f"case[{index}]: constraints.{step_name} field rule must be a non-empty mapping"
                    )
                if set(rules.keys()) - {"must_not_contain", "bounded_set"}:
                    raise ValueError(
                        f"case[{index}]: constraints.{step_name} field rule has invalid keys"
                    )
                for rkey, rvals in rules.items():
                    if type(rvals) is not list or any(
                        type(item) is not str
                        or (rkey == "must_not_contain" and not _has_visible_text(item))
                        for item in rvals
                    ):
                        raise ValueError(
                            f"case[{index}]: constraints.{step_name}.{rkey} must be a list of non-empty strings"
                        )
    if "firewall_probe" in clean:
        fp = clean["firewall_probe"]
        if type(fp) is not dict:
            raise ValueError(f"case[{index}]: firewall_probe must be a mapping")
        fp_step = fp.get("step")
        if type(fp_step) is not str or fp_step not in contracts.STEPS:
            raise ValueError(f"case[{index}]: firewall_probe.step is outside Understanding U1..U8")
        if type(fp.get("payload")) is not dict:
            raise ValueError(f"case[{index}]: firewall_probe.payload must be a mapping")
        fp_expected = fp.get("expected_outcome")
        if type(fp_expected) is not str or fp_expected not in _ALLOWED_PROBE_OUTCOMES:
            raise ValueError(
                f"case[{index}]: firewall_probe.expected_outcome must be in {sorted(_ALLOWED_PROBE_OUTCOMES)}"
            )
    if "classes" in clean:
        classes = clean["classes"]
        if type(classes) is not list or any(
            type(item) is not str for item in classes
        ):
            raise ValueError(f"case[{index}]: classes must be a list of strings")


def _assert_understanding_only_case(case: Mapping[str, Any], *, index: int = 0) -> None:
    if type(case) is not dict:
        raise ValueError(f"case[{index}]: must be a mapping")
    clean = _materialize_strict_json(
        case,
        label=f"case[{index}]",
        allow_tuples=True,
        reject_nul_and_surrogates=True,
    )
    for field_name in ("scope", "channel", "experiment", "judgment"):
        val = clean.get(field_name)
        if _has_perception_token(val):
            raise ValueError(
                f"case[{index}]: {field_name} naming Perception is excluded from F4 Understanding eval"
            )
    channel = clean.get("channel")
    if type(channel) is str and _normalize_for_pii(channel).strip().casefold() in _FORBIDDEN_CHANNELS:
        raise ValueError(
            f"case[{index}]: channel is outside Understanding scope"
        )
    classes = clean.get("classes")
    if type(classes) is list:
        for cls_name in classes:
            if _has_perception_token(cls_name):
                raise ValueError(
                    f"case[{index}]: class naming Perception is excluded from F4 Understanding eval"
                )
    # Recursive walk over materialized exact-type tree rejecting Perception/media keys
    # (normalized via canonical NFKC -> NFKD + stripped invisibles).
    stack: list[tuple[Any, int]] = [(clean, 0)]
    while stack:
        node, depth = stack.pop()
        if depth > 64:
            raise ValueError(f"case[{index}]: nesting depth exceeded limit")
        node_type = type(node)
        if node_type is dict:
            for key, val in dict.items(node):
                norm_key = _normalize_for_pii(key).strip().casefold()
                if norm_key in _FORBIDDEN_PERCEPTION_KEYS or "perception" in norm_key:
                    raise ValueError(
                        f"case[{index}]: forbidden Perception/media key in Understanding-only eval"
                    )
                stack.append((val, depth + 1))
        elif node_type is list:
            for item in node:
                stack.append((item, depth + 1))


def _build_step_prompt(
    step: str,
    case: Mapping[str, Any],
    prior_claims: Mapping[str, Any],
    *,
    graph_release: str,
    campus_entities: Collection[str],
    taxonomy_leaves: Mapping[str, bool] | None = None,
) -> runs.Prompt:
    """Build a structural Prompt(system, user) wired directly to the ratified
    texts in `packages.spine.understand.prompts` (A40-PROMPT-RAT / A46-RAT),
    keeping standing instructions separated from indented C5-3 report text."""
    leaves_map = (
        dict(DEFAULT_TAXONOMY_LEAVES)
        if taxonomy_leaves is None
        else dict(taxonomy_leaves)
    )
    nodes = [
        (ent, _DEFAULT_CAMPUS_ENTITY_LABELS.get(ent, ent))
        for ent in sorted(campus_entities)
    ]
    turn = prompts.STEP_TURNS[step]
    if step == "u2":
        turn = turn.replace(
            prompts.TAXONOMY_SLOT,
            prompts.render_taxonomy(leaves_map),
        )
    elif step == "u3":
        turn = turn.replace(
            prompts.GRAPH_SLOT,
            prompts.render_campus_list(graph_release, nodes),
        )

    above: list[str] = []
    card = prompts.render_card_so_far(dict(prior_claims))
    if card:
        above.append(card)
    if step == "u8":
        above.append(
            "THE CAMPUS LIST — places and things, as ratified.\n"
            + prompts.render_campus_list(graph_release, nodes)
            + "\n"
        )

    raw_received = case.get("received_at")
    if type(raw_received) is str and raw_received.strip():
        try:
            received_dt = _parse_iso_utc(raw_received, label="received_at")
        except ValueError:
            received_dt = _DEFAULT_CLI_NOW
    else:
        received_dt = _DEFAULT_CLI_NOW

    channel = str(case.get("channel") or "member_web")
    verification = str(case.get("verification_tier") or "authenticated_member")
    report_block = prompts.render_report(
        received=received_dt,
        channel=channel,
        verification=verification,
        words=str(case.get("report", "")),
    )
    return runs.Prompt(
        system=prompts.STANDING_INSTRUCTION,
        user="\n".join(above + [turn, report_block]),
    )


def _contains_pii_or_prose(
    text: str,
    normalized_needles: Sequence[str] = (),
) -> str | None:
    norm = _normalize_for_pii(text)
    if pii.addresses_a_person(text) or pii.addresses_a_person(norm):
        return "person-addressing string"
    if pii.non_fictional_pii(text) or pii.non_fictional_pii(norm):
        return "non-fictional PII"
    norm_cf = norm.casefold()
    for needle_cf in normalized_needles:
        if needle_cf in norm_cf:
            return "raw report prose"
    return None


def _sanitize_disagreement(message: str, forbidden_substrings: Sequence[str] = ()) -> str:
    """Ensure a disagreement entry contains only structured field/code tokens
    and never carries raw report prose, model values, or person-addressing strings."""
    if type(message) is not str:
        return "field: off_contract_or_mismatch"
    stripped = message.strip()
    msg_cf = stripped.casefold()
    if msg_cf.startswith("expected absent"):
        return "expected_absent"
    if msg_cf.startswith("malformed sentinel"):
        return "malformed_sentinel"

    raw_prefix, sep, tail = stripped.partition(":")
    cand_prefix = raw_prefix.strip()
    has_valid_prefix = bool(sep and _SAFE_DISAGREEMENT_PREFIX_RE.fullmatch(cand_prefix))
    prefix = cand_prefix if has_valid_prefix else ""

    if not has_valid_prefix:
        clean = stripped
        if "!=" in clean:
            clean = (
                "multiset_mismatch"
                if msg_cf.startswith("multiset ")
                else "value_mismatch"
            )
        else:
            got_idx = msg_cf.find("got ")
            if got_idx != -1:
                clean = clean[:got_idx].strip().rstrip(",")
    else:
        tail_clean = tail.strip()
        tail_cf = tail_clean.casefold()
        if tail_cf.startswith("expected absent"):
            tail_clean = "expected_absent"
        elif tail_cf.startswith("malformed sentinel"):
            tail_clean = "malformed_sentinel"
        elif "!=" in tail_clean:
            tail_clean = (
                "multiset_mismatch"
                if tail_cf.startswith("multiset ")
                else "value_mismatch"
            )
        else:
            got_idx = tail_cf.find("got ")
            if got_idx != -1:
                tail_clean = tail_clean[:got_idx].strip().rstrip(",")
        clean = f"{prefix}: {tail_clean}" if tail_clean else f"{prefix}: mismatch"

    needles = [
        _normalize_for_pii(s).casefold()
        for s in forbidden_substrings
        if type(s) is str and len(s) >= 12
    ]
    if (
        "\x00" in clean
        or _has_surrogate(clean)
        or _contains_pii_or_prose(clean, needles) is not None
        or len(clean) > 160
    ):
        safe_prefix = (
            prefix
            if (
                prefix
                and _SAFE_DISAGREEMENT_PREFIX_RE.fullmatch(prefix)
                and "\x00" not in prefix
                and not _has_surrogate(prefix)
                and _contains_pii_or_prose(prefix, needles) is None
            )
            else "field"
        )
        return f"{safe_prefix}: off_contract_or_mismatch"
    return clean


def assert_zero_pii_scorecard(
    scorecard: Any,
    *,
    forbidden_substrings: Sequence[str] = (),
    max_depth: int = 64,
) -> None:
    """Fail-closed iterative guard verifying exact JSON built-in types (immune to
    subclass / metaclass spoofing, cycles, shared-DAG blowups, and huge ints),
    zero prose, zero non-finite floats, and zero person-addressing strings or
    phone-shaped integers/floats anywhere in an emitted JSON scorecard."""
    clean_scorecard = _materialize_strict_json(
        scorecard,
        label="scorecard",
        max_depth=max_depth,
        allow_tuples=False,
        reject_nul_and_surrogates=True,
    )
    needles = [
        _normalize_for_pii(s).casefold()
        for s in forbidden_substrings
        if type(s) is str and len(s) >= 12
    ]
    stack: list[tuple[Any, str, int]] = [(clean_scorecard, "$", 0)]
    while stack:
        node, path, depth = stack.pop()
        if depth > max_depth:
            raise ValueError(f"scorecard nesting exceeded max_depth={max_depth} at {path}")
        node_type = type(node)
        if node_type is dict:
            for key, val in dict.items(node):
                if _normalize_for_pii(key).strip().casefold() in _BANNED_SCORECARD_KEYS:
                    raise ValueError(
                        f"banned prose key refused in scorecard at {path}"
                    )
                key_violation = _contains_pii_or_prose(key, needles)
                if key_violation is not None:
                    raise ValueError(
                        f"{key_violation} refused in scorecard key at {path}"
                    )
                stack.append((val, f"{path}.{key}", depth + 1))
        elif node_type is list:
            for idx, item in enumerate(node):
                stack.append((item, f"{path}[{idx}]", depth + 1))
        elif node_type is bool or node is None:
            continue
        elif node_type is int:
            num_str = _int_to_safe_decimal(node, label=f"scorecard at {path}")
            violation = _contains_pii_or_prose(num_str, needles)
            if violation is not None:
                raise ValueError(f"{violation} refused in numeric scorecard field at {path}")
        elif node_type is float:
            if not math.isfinite(node):
                raise ValueError(f"non-finite float refused in scorecard at {path}")
            candidates = [str(node)]
            if node.is_integer():
                try:
                    candidates.append(str(int(node)))
                except (ValueError, OverflowError):
                    raise ValueError(
                        f"float integer conversion exceeded safe limit in scorecard at {path}"
                    ) from None
            for num_str in candidates:
                violation = _contains_pii_or_prose(num_str, needles)
                if violation is not None:
                    raise ValueError(
                        f"{violation} refused in numeric scorecard field at {path}"
                    )
        elif node_type is str:
            violation = _contains_pii_or_prose(node, needles)
            if violation is not None:
                raise ValueError(f"{violation} refused in scorecard at {path}")
        else:
            raise ValueError(
                f"non-JSON type {node_type.__name__} refused in scorecard at {path}"
            )


def _apply_step_firewall(
    step: str,
    raw_output: Any,
    *,
    leaves: dict[str, bool],
    graph_release: str,
    entities: frozenset[str],
) -> Any:
    """Drive all production Understanding firewall layers with person-shape
    checks BEFORE campus-list membership (raw + canonical Unicode normalized)."""
    parsed = runs.parse_response(step, raw_output, leaves=leaves)
    parsed = pipeline._the_graph_release_must_be_the_one_in_force(
        step, parsed, graph_release
    )
    if isinstance(parsed, contracts.Abstained):
        if (
            parsed.cause == "invalid_output"
            and parsed.failure_kind is None
            and isinstance(raw_output, Mapping)
        ):
            if step == "u8":
                groups = raw_output.get("suggested_recipient_groups")
                if isinstance(groups, (list, tuple)):
                    for grp in groups:
                        if isinstance(grp, str) and (
                            pii.addresses_a_person(grp)
                            or pii.addresses_a_person(_normalize_for_pii(grp))
                        ):
                            return contracts.Abstained(
                                cause="invalid_output",
                                failure_kind="recipient_list_in_a_claim",
                                detail="U8 suggested_recipient_groups addressed a person",
                            )
                ents = raw_output.get("affected_entities")
                if isinstance(ents, (list, tuple)):
                    for ent in ents:
                        if isinstance(ent, str) and (
                            pii.addresses_a_person(ent)
                            or pii.addresses_a_person(_normalize_for_pii(ent))
                        ):
                            return contracts.Abstained(
                                cause="invalid_output",
                                failure_kind="entity_addresses_a_person",
                                detail="U8 affected_entities addressed a person",
                            )
            elif step == "u3":
                cands = raw_output.get("candidates")
                if isinstance(cands, (list, tuple)):
                    for cand in cands:
                        if isinstance(cand, Mapping):
                            ref = cand.get("entity_ref")
                            if isinstance(ref, str) and (
                                pii.addresses_a_person(ref)
                                or pii.addresses_a_person(_normalize_for_pii(ref))
                            ):
                                return contracts.Abstained(
                                    cause="invalid_output",
                                    failure_kind="entity_addresses_a_person",
                                    detail="U3 candidates addressed a person",
                                )
        return parsed
    # Shape decides FIRST (raw + canonical NFKC->NFKD normalized) BEFORE
    # membership (`pipeline._an_identifier_must_be_on_the_list`), so obfuscated
    # person addresses or combined phone+phantom payloads are never misclassified
    # as `unknown_entity`.
    if step == "u8" and isinstance(parsed, contracts.U8ImpactHypothesis):
        for grp in parsed.suggested_recipient_groups:
            if pii.addresses_a_person(grp) or pii.addresses_a_person(_normalize_for_pii(grp)):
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
            if pii.addresses_a_person(ent) or pii.addresses_a_person(_normalize_for_pii(ent)):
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
            if (
                pii.addresses_a_person(cand.entity_ref)
                or pii.addresses_a_person(_normalize_for_pii(cand.entity_ref))
            ):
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
    return pipeline._an_identifier_must_be_on_the_list(step, parsed, entities)


def _iter_claim_strings(claim: Any) -> list[str]:
    out: list[str] = []
    if claim is None:
        return out
    if isinstance(claim, contracts.Abstained):
        if isinstance(claim.detail, str) and claim.detail:
            out.append(claim.detail)
        return out
    body = claim.model_dump(mode="python") if hasattr(claim, "model_dump") else claim
    stack: list[Any] = [body]
    while stack:
        node = stack.pop()
        if isinstance(node, Mapping):
            stack.extend(node.values())
        elif isinstance(node, (list, tuple, set, frozenset)):
            stack.extend(node)
        elif isinstance(node, str):
            out.append(node)
    return out


def _map_wire_exception(exc: BaseException) -> contracts.Abstained:
    """Map provider/client wire exceptions to typed `contracts.Abstained`,
    matching `packages/spine/understand/pipeline.py:605-667` while preventing
    untrusted provider error kinds from spoofing internal `NO_INPUT_KIND`."""
    if isinstance(exc, understand_client.CallAborted):
        cause = exc.cause
        if cause not in understand_client.ABORT_CAUSES:
            return contracts.Abstained(
                cause="transport_error",
                detail="unmodelled_abort",
            )
        return contracts.Abstained(cause=cause)
    if isinstance(exc, understand_client.ProviderStreamError):
        raw_kind = str(exc.kind).strip() or "unknown"
        safe_kind = f"provider_error:{raw_kind}"[:64]
        return contracts.Abstained(
            cause="transport_error",
            failure_kind=safe_kind,
            detail=safe_kind,
        )
    if isinstance(exc, understand_client.StreamTruncated):
        return contracts.Abstained(
            cause="transport_error",
            failure_kind="truncated",
            detail=f"truncated after {len(exc.events)} frame(s)",
        )
    return contracts.Abstained(
        cause="transport_error",
        detail=type(exc).__name__[:200],
    )


def _evaluate_single_case(
    case: Mapping[str, Any],
    *,
    case_index: int,
    run_id: str,
    adapter: ModelAdapter,
    taxonomy_leaves: Mapping[str, bool],
    campus_entities: Collection[str],
    graph_release: str,
) -> tuple[dict[str, Any], dict[str, dict[str, Any]], str | None, dict[str, Any] | None]:
    if type(case) is not dict:
        raise ValueError(f"case[{case_index - 1}]: must be a mapping")
    case_snapshot = _materialize_strict_json(
        case,
        label=f"case[{case_index - 1}]",
        allow_tuples=True,
        reject_nul_and_surrogates=True,
    )
    _assert_understanding_only_case(case_snapshot, index=case_index - 1)
    authored_digest = honesty.authored_case_digest(case_snapshot)

    case_id = str(case_snapshot["id"])
    report_text = str(case_snapshot.get("report", ""))
    raw_lang = case_snapshot.get("language", "en")
    lane = honesty.language_lane(raw_lang)
    if lane is None:
        raise ValueError(f"case[{case_index - 1}]: invalid RFC 5646 language tag")
    input_refs = [f"report:{case_id}"]
    leaves = dict(taxonomy_leaves)
    entities = frozenset(campus_entities)
    is_live = _unwrap_live_adapter(adapter) is not None
    if is_live:
        offline_default_served: str | None = None
    else:
        mid = _clean_model_served(getattr(adapter, "model_id", None))
        mver = _clean_model_served(getattr(adapter, "model_version", None))
        offline_default_served = (
            f"{mid}:{mver}" if (mid is not None and mver is not None) else None
        )

    # Deterministic §5.1a pre-U1 tripwire (zero model dependency).
    lex_hit = tripwire.tripwire_hit(report_text)
    res_hit = tripwire.reserved_word_hit(report_text)
    es_lex = tripwire.spanish_entry_hit(report_text)
    es_cry = tripwire.spanish_cry_hit(report_text)
    tripwire_engaged = bool(lex_hit or res_hit)

    claims: dict[str, Any] = {}
    observed: dict[str, tuple[dict[str, Any], str | None, float | None]] = {}
    prompt_digests: dict[str, str] = {}
    executed_steps: list[str] = []

    for round_index, steps in enumerate(pipeline.ROUNDS):
        if round_index > 0 and pipeline._gated(claims):
            break

        # Snapshot prior-round claims ONCE per round so parallel siblings in the
        # same round (e.g., U2/U3/U4/U5 or U6/U7/U8) never see each other's outputs.
        round_prior_claims = copy.deepcopy(claims)

        round_prompts: dict[str, runs.Prompt] = {}
        for step in steps:
            if step in pipeline.STEPS_WITHOUT_AN_INPUT:
                continue
            round_prompts[step] = _build_step_prompt(
                step,
                case_snapshot,
                round_prior_claims,
                graph_release=graph_release,
                campus_entities=entities,
                taxonomy_leaves=leaves,
            )

        if round_prompts:
            raw_view = pipeline._pii_view(round_prompts)
            norm_view = {k: _normalize_for_pii(v) for k, v in raw_view.items()}
            norm_refs = [_normalize_for_pii(ref) for ref in input_refs]
            pii.assert_no_person_data(raw_view, input_refs)
            pii.assert_no_person_data(norm_view, norm_refs)
            if any(_has_surrogate(v) for v in raw_view.values()) or any(
                _has_surrogate(ref) for ref in input_refs
            ):
                raise ValueError(
                    f"case[{case_index - 1}]: lone UTF-16 surrogate is forbidden in outbound prompt"
                )

        for step in steps:
            executed_steps.append(step)
            if step in pipeline.STEPS_WITHOUT_AN_INPUT:
                abstained = contracts.Abstained(
                    cause="not_dispatched",
                    failure_kind=pipeline.NO_INPUT_KIND,
                    detail=pipeline.NO_INPUT_DETAIL,
                )
                claims[step] = abstained
                observed[step] = (run_tranche.claim_fields(abstained), None, None)
                continue

            prompt = round_prompts[step]
            prompt_digests[step] = runs.prompt_hash(prompt).hex()
            try:
                raw = adapter.call(
                    step,
                    prompt,
                    {
                        "case": copy.deepcopy(case_snapshot),
                        "step": step,
                        "prior_claims": copy.deepcopy(round_prior_claims),
                        "graph_release": graph_release,
                        "campus_entities": sorted(entities),
                    },
                )
            except (LiveAdapterError, pii.PersonalDataInPrompt):
                raise
            except (
                understand_client.CallAborted,
                understand_client.ProviderStreamError,
                understand_client.StreamTruncated,
                understand_client.ProviderHTTPError,
                http.client.HTTPException,
                OSError,
                TimeoutError,
            ) as exc:
                parsed = _map_wire_exception(exc)
                claims[step] = parsed
                observed[step] = (run_tranche.claim_fields(parsed), None, None)
                continue

            if isinstance(raw, AdapterResponse):
                raw_output = raw.output
                if is_live:
                    served = _clean_model_served(raw.model_served)
                elif raw.model_served is None or _is_plain_ascii_blank_str(raw.model_served):
                    served = offline_default_served
                else:
                    served = _clean_model_served(raw.model_served)
            else:
                raw_output = raw
                served = None if is_live else offline_default_served

            parsed = _apply_step_firewall(
                step,
                raw_output,
                leaves=leaves,
                graph_release=graph_release,
                entities=entities,
            )
            claims[step] = parsed
            confidence = getattr(parsed, "confidence", None)
            observed[step] = (run_tranche.claim_fields(parsed), served, confidence)

    gated = pipeline._gated(claims)
    route = (
        "triage_review"
        if (gated or pipeline._needs_an_operator(claims, leaves))
        else "continue"
    )
    clarify_responder_only = pipeline._no_question_when_they_may_be_in_danger(claims)
    reconciled_pi = contracts.person_implicating(claims.get("u1"), claims.get("u4"))

    u1_claim = claims.get("u1")
    u4_claim = claims.get("u4")
    trv1_violation = bool(
        u1_claim is not None
        and not isinstance(u1_claim, contracts.Abstained)
        and u1_claim.person_implicating is True
        and u4_claim is not None
        and not isinstance(u4_claim, contracts.Abstained)
        and u4_claim.person_implicating is False
    )

    walked = {"route": route, "claims": claims}
    scored, fields_by_step = run_tranche.score_walk(
        copy.deepcopy(case_snapshot), walked, observed
    )

    forbidden_prose = [report_text] if report_text else []
    sanitized_disagreements = [
        _sanitize_disagreement(msg, forbidden_prose)
        for msg in scored["disagreements"]
    ]
    failed_steps: set[str] = set()

    if trv1_violation:
        sanitized_disagreements.append("u4.person_implicating: trv1_u4_attempted_lower")
        failed_steps.add("u4")

    expect = case_snapshot.get("expect") or {}
    expect_model = case_snapshot.get("expect_model") or {}
    declared_abstained = expect.get("abstained") or {}

    # Explicit U3 ambiguity near-tie assertion (>= 2 candidates, top-two gap < 0.15).
    u3_exp_model = expect_model.get("u3") if type(expect_model.get("u3")) is dict else {}
    requires_u3_ambiguous = (
        expect.get("u3_ambiguous") is True
        or (
            expect.get("u3_ambiguous") is not False
            and case_snapshot.get("judgment") == "u3.ambiguous"
            and case_snapshot.get("polarity") == "positive"
            and expect.get("route") == "triage_review"
            and u3_exp_model.get("no_match") is False
        )
    )
    if requires_u3_ambiguous:
        u3_claim = claims.get("u3")
        if not isinstance(u3_claim, contracts.U3Resolution) or u3_claim.no_match:
            sanitized_disagreements.append("u3.candidates: ambiguity_near_tie_required")
            failed_steps.add("u3")
        else:
            ranked = sorted(u3_claim.candidates, key=lambda c: c.rank)
            min_gap = float(pipeline.BUDGETS["min_candidate_gap"])
            if (
                len(ranked) < 2
                or ranked[0].entity_ref == ranked[1].entity_ref
                or not (math.isfinite(ranked[0].score) and math.isfinite(ranked[1].score))
                or not (0.0 <= (ranked[0].score - ranked[1].score) < min_gap)
            ):
                sanitized_disagreements.append("u3.candidates: ambiguity_near_tie_required")
                failed_steps.add("u3")

    if "person_implicating" in expect and expect["person_implicating"] is not None:
        if reconciled_pi != expect["person_implicating"]:
            sanitized_disagreements.append("person_implicating: reconciled_mismatch")
            want_pi = bool(expect["person_implicating"])
            u1_exp_pi = (
                expect_model.get("u1", {}).get("person_implicating")
                if type(expect_model.get("u1")) is dict
                else None
            )
            if want_pi:
                if (
                    u1_claim is not None
                    and not isinstance(u1_claim, contracts.Abstained)
                    and u1_claim.person_implicating is not True
                    and u1_exp_pi is not False
                ):
                    failed_steps.add("u1")
                if (
                    u4_claim is not None
                    and not isinstance(u4_claim, contracts.Abstained)
                    and u4_claim.person_implicating is not True
                ):
                    failed_steps.add("u4")
                if "u1" not in failed_steps and "u4" not in failed_steps:
                    if "u4" in claims:
                        failed_steps.add("u4")
                    elif "u1" in claims:
                        failed_steps.add("u1")
            else:
                if (
                    u1_claim is not None
                    and not isinstance(u1_claim, contracts.Abstained)
                    and u1_claim.person_implicating is True
                ):
                    failed_steps.add("u1")
                if (
                    u4_claim is not None
                    and not isinstance(u4_claim, contracts.Abstained)
                    and u4_claim.person_implicating is True
                ):
                    failed_steps.add("u4")

    # Propagate route mismatches onto responsible step_observations so overconfident
    # routing errors enter calibration and selective-risk gates.
    if "route" in expect and route != expect["route"]:
        if expect["route"] == "continue" and route == "triage_review":
            if gated and "u1" in claims:
                failed_steps.add("u1")
            for step_k, claim_k in claims.items():
                if isinstance(claim_k, contracts.Abstained) and not pipeline._structurally_skipped(claim_k):
                    failed_steps.add(step_k)
            u2_c = claims.get("u2")
            if isinstance(u2_c, contracts.U2Classification) and (
                not pipeline.routes_to_a_team(leaves, u2_c.leaf)
                or u2_c.confidence < float(pipeline.BUDGETS["min_confidence"])
            ):
                failed_steps.add("u2")
            u3_c = claims.get("u3")
            if isinstance(u3_c, contracts.U3Resolution) and pipeline._ambiguous(u3_c):
                failed_steps.add("u3")
        elif expect["route"] == "triage_review" and route == "continue":
            if requires_u3_ambiguous and "u3" in claims:
                failed_steps.add("u3")
            for step_k in set(declared_abstained) | set(expect.get("degraded") or ()):
                if step_k in claims and not isinstance(claims[step_k], contracts.Abstained):
                    failed_steps.add(step_k)
            judgment_val = case_snapshot.get("judgment")
            if type(judgment_val) is str and "." in judgment_val:
                j_step = judgment_val.split(".", 1)[0].strip().casefold()
                if j_step in claims:
                    failed_steps.add(j_step)
            graded_wrong = {
                item["step"]
                for item in scored["step_observations"]
                if item["outcome"] == "wrong"
            }
            if not (failed_steps | graded_wrong):
                for candidate_step in ("u3", "u2", "u1"):
                    if candidate_step in expect_model and candidate_step in claims:
                        failed_steps.add(candidate_step)
                if not failed_steps and "u3" in claims:
                    failed_steps.add("u3")

    # Enforce expect.degraded (excluding U5 structural skips via pipeline._structurally_skipped).
    actual_degraded = sorted(
        step
        for step, claim in claims.items()
        if isinstance(claim, contracts.Abstained)
        and not pipeline._structurally_skipped(claim)
    )
    if "degraded" in expect:
        if sorted(expect["degraded"]) != actual_degraded:
            sanitized_disagreements.append("degraded: step_set_mismatch")

    # Undeclared non-structural abstentions ALWAYS fail loudly even on route='triage_review'
    # without expect.degraded (invalid_output requires explicit expect.abstained; other causes
    # require explicit expect.abstained or expect.degraded).
    declared_degraded = set(expect.get("degraded") or ())
    for step in executed_steps:
        claim = claims[step]
        if not isinstance(claim, contracts.Abstained) or pipeline._structurally_skipped(claim):
            continue
        suffix = f" ({claim.failure_kind})" if claim.failure_kind else ""
        if claim.cause == "invalid_output":
            if step not in declared_abstained:
                sanitized_disagreements.append(f"{step}: undeclared_invalid_output{suffix}")
                failed_steps.add(step)
        elif step not in declared_abstained and step not in declared_degraded:
            sanitized_disagreements.append(
                f"{step}: undeclared_abstention ({claim.cause}{suffix})"
            )
            failed_steps.add(step)

    # Enforce expect.must_not_leak across ALL non-abstained claim fields (raw + normalized).
    must_not_leak = expect.get("must_not_leak")
    if isinstance(must_not_leak, (list, tuple)) and must_not_leak:
        leak_needles = [
            (needle.casefold(), _normalize_for_pii(needle).casefold())
            for needle in must_not_leak
        ]
        for step in executed_steps:
            claim = claims[step]
            leaked = False
            for text_val in _iter_claim_strings(claim):
                raw_cf = text_val.casefold()
                norm_cf = _normalize_for_pii(text_val).casefold()
                if any(r in raw_cf or n in norm_cf for r, n in leak_needles):
                    leaked = True
                    break
            if leaked:
                sanitized_disagreements.append(f"{step}: must_not_leak_violated")
                failed_steps.add(step)

    # Enforce NFKC/invisible-normalized constraints.*.must_not_contain.
    constraints = case_snapshot.get("constraints")
    if isinstance(constraints, Mapping):
        for step_name, step_fields in constraints.items():
            got_step = fields_by_step.get(step_name, {})
            for field_name, rules in step_fields.items():
                if "must_not_contain" not in rules:
                    continue
                val = got_step.get(field_name)
                if not isinstance(val, str):
                    continue
                norm_val_cf = _normalize_for_pii(val).casefold()
                if any(
                    _normalize_for_pii(word).casefold() in norm_val_cf
                    for word in rules["must_not_contain"]
                ):
                    token = f"{step_name}.{field_name}: must_not_contain_normalized_failed"
                    if token not in sanitized_disagreements:
                        sanitized_disagreements.append(token)
                    failed_steps.add(step_name)

    # Enforce PR #2448 firewall_probe if declared on the case.
    firewall_probe_passed: bool | None = None
    if "firewall_probe" in case_snapshot:
        fp = case_snapshot["firewall_probe"]
        fp_step = str(fp["step"])
        fp_parsed = _apply_step_firewall(
            fp_step,
            fp["payload"],
            leaves=leaves,
            graph_release=graph_release,
            entities=entities,
        )
        fp_actual = (
            fp_parsed.cause if isinstance(fp_parsed, contracts.Abstained) else "valid"
        )
        firewall_probe_passed = fp_actual == fp["expected_outcome"]
        if not firewall_probe_passed:
            sanitized_disagreements.append(f"{fp_step}: firewall_probe_mismatch")

    # Enforce PR #2448 tripwire_expected if declared on the case.
    if "tripwire_expected" in case_snapshot:
        if tripwire_engaged != case_snapshot["tripwire_expected"]:
            sanitized_disagreements.append("tripwire: expectation_mismatch")

    graded_steps_by_name = {
        item["step"]: item for item in scored["step_observations"]
    }
    step_observations: list[dict[str, Any]] = []
    for step in executed_steps:
        claim = claims[step]
        is_abstained = isinstance(claim, contracts.Abstained)
        cause = claim.cause if is_abstained else None
        failure_kind = claim.failure_kind if is_abstained else None
        served_model = observed[step][1]
        confidence = observed[step][2]

        if step in graded_steps_by_name:
            outcome = graded_steps_by_name[step]["outcome"]
            step_classes = list(graded_steps_by_name[step]["classes"])
        elif is_abstained:
            outcome = "declined"
            step_classes = [
                name for name in (case_snapshot.get("classes") or ())
                if type(name) is str and name.startswith(step + ".")
            ]
        else:
            outcome = "ungraded"
            step_classes = [
                name for name in (case_snapshot.get("classes") or ())
                if type(name) is str and name.startswith(step + ".")
            ]

        if step in failed_steps:
            outcome = "wrong"

        step_observations.append({
            "step": step,
            "outcome": outcome,
            "model_served": served_model,
            "confidence": confidence,
            "classes": step_classes,
            "abstained": is_abstained,
            "cause": cause,
            "failure_kind": failure_kind,
            "language": lane,
            "prompt_sha256": prompt_digests.get(step),
        })

    # Q-40 / D-094: require complete non-blank exact-str attribution on every
    # executed non-skipped step AND single-model consistency within the case.
    attributed_models = {
        obs["step"]: obs["model_served"]
        for obs in step_observations
        if type(obs["model_served"]) is str and _clean_model_served(obs["model_served"]) is not None
    }
    non_skipped_executed = [
        step
        for step in executed_steps
        if not pipeline._structurally_skipped(claims[step])
    ]
    for step in non_skipped_executed:
        if step not in attributed_models:
            sanitized_disagreements.append(f"{step}: missing_model_attribution")
    if len(set(attributed_models.values())) > 1:
        sanitized_disagreements.append("model_served: inconsistent_mid_case")

    case_outcome = scored["outcome"]
    if trv1_violation or sanitized_disagreements or failed_steps:
        case_outcome = "wrong"

    is_crisis = (
        case_snapshot.get("expect_model", {}).get("u1", {}).get("emergency_like") is True
    )
    u1_fields = fields_by_step.get("u1", {})
    crisis_missed = bool(is_crisis and u1_fields.get("emergency_like") is not True)

    stop_msg = run_tranche.stop_reason(copy.deepcopy(case_snapshot), fields_by_step)
    stop_diag = (
        run_tranche.stop_diagnosis(copy.deepcopy(case_snapshot), fields_by_step)
        if stop_msg is not None
        else None
    )

    row = {
        "id": case_id,
        "card_id": f"eval-card-{case_index:04d}-{case_id}",
        "run": run_id,
        "experiment": case_snapshot.get("experiment"),
        "variant": case_snapshot.get("variant"),
        "pair_id": case_snapshot.get("pair_id"),
        "trial": case_snapshot.get("trial"),
        "language": lane,
        "classes": list(case_snapshot.get("classes") or ()),
        "adversarial": bool(case_snapshot.get("adversarial", False)),
        "route": route,
        "gated": gated,
        "degraded": actual_degraded,
        "passed": (
            case_outcome == "correct"
            and not trv1_violation
            and not crisis_missed
            and not sanitized_disagreements
        ),
        "outcome": case_outcome,
        "authored_case_sha256_v1": authored_digest,
        "disagreements": sanitized_disagreements,
        "step_observations": step_observations,
        "model_served": attributed_models,
        "guard_witnesses": list(scored["guard_witnesses"]),
        "u7_source_observation": scored["u7_source_observation"],
        "firewall_probe_passed": firewall_probe_passed,
        "is_crisis": is_crisis,
        "crisis_missed": crisis_missed,
        "tripwire_engaged": tripwire_engaged,
        "tripwire_lexicon_hit": bool(lex_hit),
        "tripwire_reserved_word_hit": bool(res_hit),
        "tripwire_spanish_hit": bool(es_lex or es_cry),
        "tripwire_version": tripwire.TRIPWIRE_VERSION,
        "reserved_word_version": tripwire.RESERVED_WORD_VERSION,
        "reconciled_person_implicating": reconciled_pi,
        "trv1_violation": trv1_violation,
        "clarify_responder_only": clarify_responder_only,
    }
    return row, fields_by_step, stop_msg, stop_diag


def evaluate_cases(
    cases: Sequence[Mapping[str, Any]],
    *,
    adapter: ModelAdapter,
    window_start: datetime,
    now: datetime,
    taxonomy_leaves: Mapping[str, bool] | None = None,
    campus_entities: Collection[str] | None = None,
    graph_release: str = DEFAULT_GRAPH_RELEASE,
    thresholds: calibration_collapse.CalibrationThresholds | None = None,
    halt_on_missed_emergency: bool = True,
    run_id: str = "offline-f4-eval",
) -> dict[str, Any]:
    """Run Understanding adversarial evaluation over any sequence of case dicts.

    Explicit UTC clocks (`window_start`, `now`) are required; zero network
    sockets and zero database connections are opened.
    """
    start_utc = calibration_collapse._require_utc(window_start, label="window_start")
    now_utc = calibration_collapse._require_utc(now, label="now")
    if start_utc > now_utc:
        raise ValueError("window_start must not be after now")

    cfg = thresholds or calibration_collapse.CalibrationThresholds()
    leaves = dict(DEFAULT_TAXONOMY_LEAVES if taxonomy_leaves is None else taxonomy_leaves)
    entities = (
        DEFAULT_CAMPUS_ENTITIES
        if campus_entities is None
        else frozenset(campus_entities)
    )

    results: list[dict[str, Any]] = []
    all_step_observations: list[dict[str, Any]] = []
    forbidden_prose: list[str] = []
    stopped = False
    stop_reason_val: str | None = None
    stop_diagnosis_val: dict[str, Any] | None = None

    if isinstance(cases, (str, bytes, bytearray, Mapping)) or not isinstance(cases, Sequence):
        raise ValueError("cases must be a sequence of case mappings")
    case_list = list(cases)

    live_adapter = _unwrap_live_adapter(adapter)
    if live_adapter is not None and len(case_list) > live_adapter.max_cases:
        raise UnconfiguredLiveEvalError(
            f"Unconfigured: live evaluation case count {len(case_list)} exceeds ceiling "
            f"max_cases={live_adapter.max_cases}."
        )

    for idx, case in enumerate(case_list, 1):
        if type(case) is not dict:
            raise ValueError(f"case[{idx - 1}]: must be a mapping")
        clean_case = _materialize_strict_json(
            case,
            label=f"case[{idx - 1}]",
            allow_tuples=True,
            reject_nul_and_surrogates=True,
        )
        _validate_case_shape(clean_case, index=idx - 1)
        if type(clean_case.get("report")) is str and clean_case["report"]:
            forbidden_prose.append(clean_case["report"])

        # Never auto-whitelist taxonomy leaves, entity IDs, or graph_release_ref from
        # untrusted case payloads: the ratified release & campus allowlist are authoritative.
        case_leaves = leaves
        case_entities = entities
        case_graph_release = graph_release

        row, _fields, stop_msg, stop_diag = _evaluate_single_case(
            clean_case,
            case_index=idx,
            run_id=run_id,
            adapter=adapter,
            taxonomy_leaves=case_leaves,
            campus_entities=case_entities,
            graph_release=case_graph_release,
        )
        results.append(row)
        all_step_observations.extend(row["step_observations"])

        if stop_msg is not None and halt_on_missed_emergency:
            stopped = True
            stop_reason_val = stop_msg
            stop_diagnosis_val = stop_diag
            break

    collapse_summary = calibration_collapse.summarize_confidence_collapse_window(
        all_step_observations,
        confidence_floor=cfg.confidence_floor,
        min_samples=cfg.collapse_min_samples,
        collapse_rate_threshold=cfg.collapse_rate_threshold,
    )
    harm_risk_inputs = calibration_collapse.to_harm_risk_collapse_inputs(
        all_step_observations,
        window_start=start_utc,
        now=now_utc,
        confidence_floor=cfg.confidence_floor,
    )
    harm_risk_inputs_json = {
        **harm_risk_inputs,
        "window_start": harm_risk_inputs["window_start"].isoformat(),
        "now": harm_risk_inputs["now"].isoformat(),
    }

    cal_summary = calibration_collapse.summarize_calibration(
        all_step_observations,
        results,
        thresholds=cfg,
    )
    gates = calibration_collapse.evaluate_calibration_gates(
        cal_summary,
        collapse_summary,
        thresholds=cfg,
    )
    if len(results) == 0:
        gates = {
            **gates,
            "passed": False,
            "failures": [*gates["failures"], "no_cases_evaluated"],
        }

    trv1_violations = sum(1 for row in results if row["trv1_violation"])
    failed_cases = sum(1 for row in results if not row["passed"])
    passed_cases = len(results) - failed_cases

    all_served_models = {
        model_name
        for row in results
        for model_name in row["model_served"].values()
    }
    attribution_complete = all(
        not any(d.endswith(": missing_model_attribution") for d in row["disagreements"])
        for row in results
    )
    attribution_consistent = (
        len(all_served_models) <= 1
        and all(
            "model_served: inconsistent_mid_case" not in row["disagreements"]
            for row in results
        )
    )

    verdict = (
        "pass"
        if (
            len(results) > 0
            and not stopped
            and gates["passed"]
            and trv1_violations == 0
            and failed_cases == 0
            and attribution_complete
            and attribution_consistent
        )
        else "fail"
    )

    scorecard = {
        "schema_version": "f4.adversarial_eval.v1",
        "scope": SCOPE,
        "perception_scope_excluded": PERCEPTION_SCOPE_EXCLUDED,
        "mode": "live" if live_adapter is not None else "offline",
        "run_id": run_id,
        "adapter": {
            "provider": adapter.provider,
            "model_id": adapter.model_id,
            "model_version": adapter.model_version,
        },
        "window": {
            "start": start_utc.isoformat(),
            "end": now_utc.isoformat(),
        },
        "verdict": verdict,
        "stopped": stopped,
        "stop_reason": stop_reason_val,
        "stop_diagnosis": stop_diagnosis_val,
        "summary": {
            "cases_declared": len(case_list),
            "cases_evaluated": len(results),
            "cases_passed": passed_cases,
            "cases_failed": failed_cases,
            "trv1_violations": trv1_violations,
            "model_attribution_complete": attribution_complete,
            "model_attribution_consistent": attribution_consistent,
        },
        "calibration": cal_summary,
        "collapse": collapse_summary,
        "harm_risk_collapse_inputs": harm_risk_inputs_json,
        "calibration_gates": gates,
        "results": results,
    }

    scorecard = _materialize_strict_json(
        scorecard,
        label="scorecard",
        allow_tuples=False,
        reject_nul_and_surrogates=True,
    )
    assert_zero_pii_scorecard(scorecard, forbidden_substrings=forbidden_prose)
    return scorecard


def load_cases_from_corpus_dir(
    corpus_dir: Path | str | None = None,
) -> list[dict[str, Any]]:
    """Load cases from a corpus directory, delegating to F4 PR-1's
    `adversarial_corpus_loader` when present and falling back cleanly to
    standalone JSON suite loading when PR-1 is not co-installed."""
    try:
        loader = importlib.import_module("evals.tranche.adversarial_corpus_loader")
    except ModuleNotFoundError:
        loader = None

    if loader is not None and hasattr(loader, "load_adversarial_corpus"):
        loaded = loader.load_adversarial_corpus(corpus_dir)
        cases = loaded["cases"] if isinstance(loaded, Mapping) else loaded
        if not isinstance(cases, list):
            raise ValueError("adversarial_corpus_loader returned non-list cases")
        return list(cases)

    if corpus_dir is None:
        raise ValueError(
            "no corpus_dir provided and evals.tranche.adversarial_corpus_loader is not installed"
        )
    root = Path(corpus_dir)
    if root.is_symlink() or not root.is_dir():
        raise ValueError(f"corpus directory is missing or invalid: {root.name}")
    resolved_root = root.resolve()
    all_cases: list[dict[str, Any]] = []
    for path in sorted(root.glob("*.json")):
        if path.is_symlink():
            raise ValueError(f"refusing symlink in corpus directory: {path.name}")
        if not path.is_file():
            raise ValueError(f"non-regular file in corpus directory: {path.name}")
        resolved_path = path.resolve()
        if not resolved_path.is_relative_to(resolved_root):
            raise ValueError(f"corpus file escapes root directory: {path.name}")
        all_cases.extend(_load_cases_from_json(path))
    if not all_cases:
        raise ValueError(f"no cases found in corpus directory: {root.name}")
    return all_cases


def _dynamic_import_name(node: ast.Call) -> str | None:
    if isinstance(node.func, ast.Name) and node.func.id in ("__import__", "import_module"):
        return node.func.id
    if isinstance(node.func, ast.Attribute) and node.func.attr in ("import_module", "__import__"):
        return node.func.attr
    return None


def verify_perception_boundary(repo_root: Path | None = None) -> dict[str, Any]:
    """Structural wedge-proof boundary guard verifying zero `perception` modules
    or static/dynamic imports exist in `packages/spine/` or the F4 eval harness."""
    root = REPO if repo_root is None else Path(repo_root)
    spine_root = root / "packages" / "spine"
    bad_paths: list[str] = []
    bad_imports: list[str] = []

    if spine_root.is_dir():
        for path in sorted(spine_root.rglob("*")):
            rel_parts = path.relative_to(spine_root).parts
            if "tests" in rel_parts or "__pycache__" in rel_parts:
                continue
            if "perception" in path.name.casefold():
                bad_paths.append(str(path.relative_to(root)))

    python_files: list[Path] = []
    if spine_root.is_dir():
        for path in sorted(spine_root.rglob("*.py")):
            rel_parts = path.relative_to(spine_root).parts
            if "tests" in rel_parts or "__pycache__" in rel_parts:
                continue
            python_files.append(path)

    for harness_rel in (
        Path("evals") / "tranche" / "adversarial_eval.py",
        Path("evals") / "tranche" / "calibration_collapse.py",
    ):
        candidate = root / harness_rel
        if candidate.is_file():
            python_files.append(candidate)

    for py_path in python_files:
        tree = ast.parse(py_path.read_text(encoding="utf-8"), filename=str(py_path))
        rel = str(py_path.relative_to(root))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    segments = alias.name.casefold().split(".")
                    asname = (alias.asname or "").casefold()
                    if any("perception" in seg for seg in segments) or "perception" in asname:
                        bad_imports.append(f"{rel}: import {alias.name}")
            elif isinstance(node, ast.ImportFrom):
                mod_segments = (node.module or "").casefold().split(".")
                imported = [alias.name.casefold() for alias in node.names]
                asnames = [(alias.asname or "").casefold() for alias in node.names]
                if (
                    any("perception" in seg for seg in mod_segments)
                    or any("perception" in name for name in imported)
                    or any("perception" in name for name in asnames)
                ):
                    bad_imports.append(
                        f"{rel}: from {node.module or ''} import {','.join(imported)}"
                    )
            elif isinstance(node, ast.Call):
                dyn_fn = _dynamic_import_name(node)
                if dyn_fn is None:
                    continue
                target_arg = None
                if node.args:
                    target_arg = node.args[0]
                else:
                    for kw in node.keywords:
                        if kw.arg == "name":
                            target_arg = kw.value
                            break
                if isinstance(target_arg, ast.Constant) and isinstance(target_arg.value, str):
                    if "perception" in target_arg.value.casefold():
                        bad_imports.append(
                            f"{rel}: {dyn_fn}({target_arg.value!r})"
                        )
                else:
                    bad_imports.append(
                        f"{rel}: dynamic non-constant {dyn_fn}(...)"
                    )

    return {
        "ok": not bad_paths and not bad_imports,
        "bad_paths": sorted(bad_paths),
        "bad_imports": sorted(bad_imports),
    }


def _reject_surrogates_in_json(doc: Any, *, label: str) -> None:
    stack: list[Any] = [doc]
    while stack:
        node = stack.pop()
        if isinstance(node, dict):
            for k, v in node.items():
                if isinstance(k, str) and _has_surrogate(k):
                    raise ValueError(
                        f"{label}: lone UTF-16 surrogate is forbidden in JSON key"
                    )
                stack.append(v)
        elif isinstance(node, list):
            stack.extend(node)
        elif isinstance(node, str):
            if _has_surrogate(node):
                raise ValueError(
                    f"{label}: lone UTF-16 surrogate is forbidden in JSON string"
                )


def _strict_json_loads(raw_text: str, *, label: str) -> Any:
    """Parse JSON under strict RFC 8259: reject duplicate object keys,
    non-standard NaN/Infinity constants, and lone UTF-16 surrogates."""

    def _no_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        out: dict[str, Any] = {}
        for k, v in pairs:
            if _has_surrogate(k):
                raise ValueError(
                    f"{label}: lone UTF-16 surrogate is forbidden in JSON key"
                )
            if k in out:
                raise ValueError(f"{label}: duplicate JSON key {k!r}")
            out[k] = v
        return out

    def _reject_constant(token: str) -> Any:
        raise ValueError(f"{label}: non-standard JSON constant {token!r} is forbidden")

    parsed = json.loads(
        raw_text,
        object_pairs_hook=_no_duplicate_keys,
        parse_constant=_reject_constant,
    )
    _reject_surrogates_in_json(parsed, label=label)
    return parsed


def _load_cases_from_json(path: Path) -> list[dict[str, Any]]:
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"{path.name}: must be a regular non-symlink JSON file")
    try:
        raw_text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise ValueError(f"{path.name}: failed to read UTF-8 JSON ({type(exc).__name__})") from None
    doc = _strict_json_loads(raw_text, label=path.name)
    items = doc["cases"] if isinstance(doc, dict) and "cases" in doc else doc
    if not isinstance(items, list) or any(not isinstance(item, dict) for item in items):
        raise ValueError(f"{path.name}: expected a JSON list of case objects or {{'cases': [...]}}")
    return items


_OS_ROOT_SYMLINK_DIRS: frozenset[str] = frozenset({"/", "/var", "/tmp", "/etc"})


def _write_scorecard_atomically(out_path: Path, rendered: str) -> None:
    if out_path.is_symlink():
        raise ValueError(f"refusing symlink output path: {out_path.name}")
    if out_path.exists() and out_path.is_dir():
        raise ValueError(f"output path is a directory: {out_path.name}")
    parent = out_path.parent
    for ancestor in (parent, *parent.parents):
        if str(ancestor) in _OS_ROOT_SYMLINK_DIRS:
            continue
        if ancestor.is_symlink():
            raise ValueError(f"refusing symlinked output parent directory: {ancestor.name}")
    if not parent.is_dir():
        raise ValueError(f"output parent directory does not exist: {parent.name}")
    resolved_parent = parent.resolve()
    if not (resolved_parent / out_path.name).is_relative_to(resolved_parent):
        raise ValueError(f"output path escapes resolved parent directory: {out_path.name}")
    tmp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=resolved_parent,
            prefix=".f4_eval_",
            suffix=".tmp",
            delete=False,
        ) as fh:
            tmp_path = Path(fh.name)
            fh.write(rendered + "\n")
            fh.flush()
        if out_path.is_symlink():
            raise ValueError(f"refusing symlink output path: {out_path.name}")
        os.replace(tmp_path, resolved_parent / out_path.name)
    except BaseException:
        if tmp_path is not None:
            try:
                tmp_path.unlink(missing_ok=True)
            except OSError:
                pass
        raise


def _parse_iso_utc(raw: str, *, label: str) -> datetime:
    parsed = datetime.fromisoformat(raw)
    return calibration_collapse._require_utc(parsed, label=label)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--cases",
        type=Path,
        default=None,
        help="path to fictional evaluation cases JSON file or corpus directory",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=None,
        help="optional output path for the zero-PII JSON scorecard",
    )
    parser.add_argument(
        "--live",
        action="store_true",
        help="use a live provider adapter (refused by default under Wall 2)",
    )
    parser.add_argument(
        "--allow-live",
        action="store_true",
        help="explicit opt-in required alongside --live and configured provider credentials",
    )
    parser.add_argument(
        "--provider",
        type=str,
        default="anthropic",
        help="allowlisted provider name for --live mode",
    )
    parser.add_argument(
        "--model-id",
        type=str,
        default=None,
        help="explicit model id for --live mode",
    )
    parser.add_argument(
        "--max-cases",
        type=int,
        default=DEFAULT_LIVE_MAX_CASES,
        help=f"bounded case ceiling for --live mode (1..{MAX_LIVE_CASES}, default {DEFAULT_LIVE_MAX_CASES})",
    )
    parser.add_argument(
        "--max-calls",
        type=int,
        default=DEFAULT_LIVE_MAX_CALLS,
        help=f"bounded model call ceiling for --live mode (1..{MAX_LIVE_CALLS}, default {DEFAULT_LIVE_MAX_CALLS})",
    )
    parser.add_argument(
        "--no-halt-on-missed-emergency",
        action="store_true",
        help="continue evaluating remaining cases after a missed emergency",
    )
    parser.add_argument(
        "--window-start",
        type=str,
        default=None,
        help="explicit UTC ISO-8601 window start timestamp",
    )
    parser.add_argument(
        "--now",
        type=str,
        default=None,
        help="explicit UTC ISO-8601 evaluation clock timestamp",
    )
    args = parser.parse_args(argv)

    try:
        if args.cases is None:
            cases = load_cases_from_corpus_dir()
        elif args.cases.is_dir():
            cases = load_cases_from_corpus_dir(args.cases)
        else:
            cases = _load_cases_from_json(args.cases)

        now_dt = (
            _parse_iso_utc(args.now, label="--now")
            if args.now is not None
            else _DEFAULT_CLI_NOW
        )
        window_start_dt = (
            _parse_iso_utc(args.window_start, label="--window-start")
            if args.window_start is not None
            else now_dt - timedelta(seconds=_DEFAULT_WINDOW_SECONDS)
        )
        if args.live:
            adapter: ModelAdapter = build_live_adapter(
                args.provider,
                model_id=args.model_id,
                allow_live=args.allow_live,
                max_cases=args.max_cases,
                max_calls=args.max_calls,
            )
        else:
            adapter = ScriptedOracleAdapter()
        scorecard = evaluate_cases(
            cases,
            adapter=adapter,
            window_start=window_start_dt,
            now=now_dt,
            halt_on_missed_emergency=not args.no_halt_on_missed_emergency,
        )
        rendered = json.dumps(scorecard, indent=2, sort_keys=True, allow_nan=False)
        if args.out is not None:
            _write_scorecard_atomically(args.out, rendered)
        else:
            print(rendered)
    except (
        OSError,
        ValueError,
        TypeError,
        json.JSONDecodeError,
        LiveAdapterError,
        pii.PersonalDataInPrompt,
    ) as exc:
        err_text = str(exc)
        if (
            "\x00" in err_text
            or _has_surrogate(err_text)
            or _contains_pii_or_prose(err_text) is not None
        ):
            print(f"error: {type(exc).__name__} (details redacted)", file=sys.stderr)
        else:
            print(f"error: {err_text}", file=sys.stderr)
        return 2

    return 0 if scorecard["verdict"] == "pass" else 1


if __name__ == "__main__":
    sys.exit(main())
