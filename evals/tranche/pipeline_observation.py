"""Reconcile one recorded understanding pass against the pipeline's own branches."""
from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType
from typing import Literal, get_args

from pydantic import BaseModel

from packages.spine.understand.contracts import Abstained, CLAIM_TYPES, U2Classification
from packages.spine.understand.pipeline import (
    STEPS_WITHOUT_AN_INPUT, _gated, _needs_an_operator, _structurally_skipped,
)

Route = Literal["continue", "triage_review"]
Path = Literal["ordinary", "u1_gated", "budget"]
_STEPS = frozenset(CLAIM_TYPES)
_CAUSES = frozenset(get_args(Abstained.model_fields["cause"].annotation))
_BUDGET_CAUSE = "spend_ceiling"


@dataclass(frozen=True, slots=True, repr=False)
class ReconciledObservation:
    """Typed receipts and the published summary, with any entailed route separate."""

    status: bool | None
    route: Route | None
    required_route: Route | None
    path: Path | None
    degraded: tuple[str, ...] | None
    causes: tuple[str, ...] | None
    claims: Mapping[str, BaseModel]


def _summary(values, allowed):
    if values is None:
        return None
    if not isinstance(values, list) or any(not isinstance(value, str) or value not in allowed
                                          for value in values):
        raise ValueError()
    return tuple(values)


def _claims(raw):
    if raw is None:
        return {}
    if not isinstance(raw, Mapping):
        raise ValueError()
    claims = {}
    for step, receipt in raw.items():
        model = CLAIM_TYPES[step]
        if isinstance(receipt, Abstained) or (
            isinstance(receipt, Mapping) and receipt.get("abstained") is True
        ):
            model = Abstained
        claims[step] = model.model_validate(receipt, strict=True)
    return claims


def _compatible_outages(claims, outages, degraded, causes, eligible):
    if degraded is not None:
        if not degraded <= eligible or degraded & claims.keys() != outages.keys():
            return False
    if causes is None:
        return True
    known_causes = set(outages.values())
    if not known_causes <= causes:
        return False
    # Each missing outage receipt can account for at most one additional cause.
    candidates = (eligible if degraded is None else degraded) - claims.keys()
    return len(causes - known_causes) <= len(candidates) and (
        degraded is None or not degraded or bool(causes)
    )


def _interpret(claims, degraded, causes, route):
    outages = {step: claim.cause for step, claim in claims.items()
               if isinstance(claim, Abstained) and not _structurally_skipped(claim)}
    if (_BUDGET_CAUSE in (causes or ()) or _BUDGET_CAUSE in outages.values()
            or STEPS_WITHOUT_AN_INPUT.intersection(degraded or ())):
        compatible = (
            (degraded is None or degraded == _STEPS)
            and (causes is None or causes == {_BUDGET_CAUSE})
            and all(isinstance(claim, Abstained) and claim.cause == _BUDGET_CAUSE
                    and claim.failure_kind is None for claim in claims.values())
        )
        return "budget", "triage_review", compatible

    gated = ("u1" in (degraded or ()) or ("u1" in claims and _gated(claims)))
    downstream = (claims.keys() | (degraded or frozenset())) - {"u1"}
    ordinary = (("u1" in claims and not _gated(claims)) or bool(downstream)
                or route == "continue" or len(causes or ()) > 1)
    path = "u1_gated" if gated else "ordinary" if ordinary else None

    # The packet lacks the taxonomy release. See whether the actual route
    # predicate would require triage even with a routable U2 leaf.
    u2 = claims.get("u2")
    routable = {u2.leaf: True} if isinstance(u2, U2Classification) else {}
    needs_triage = gated or degraded or causes or _needs_an_operator(claims, routable)

    eligible = _STEPS - STEPS_WITHOUT_AN_INPUT
    if gated:
        eligible = {"u1"}
    elif ordinary:
        eligible -= {"u1"}
    compatible = (
        not (gated and ordinary)
        and all(_structurally_skipped(claim) == (step in STEPS_WITHOUT_AN_INPUT)
                for step, claim in claims.items())
        and _compatible_outages(claims, outages, degraded, causes, eligible)
    )
    return path, "triage_review" if needs_triage else None, compatible


def reconcile_observation(record: Mapping) -> ReconciledObservation:
    """Read a pipeline packet or its JSON form, with no I/O.

    Status is True when the summary and applicable receipts are present
    and compatible, False when the evidence contradicts the pipeline,
    and None when required evidence is missing. An omitted field or null
    is unobserved. Only the relationships derivable from the packet are
    checked. Malformed fields or receipts raise a generic ValueError.
    """
    if not isinstance(record, Mapping):
        raise ValueError("Invalid pipeline observation")
    try:
        route = record.get("route")
        if route is not None and route not in get_args(Route):
            raise ValueError()
        claims = _claims(record.get("claims"))
        degraded = _summary(record.get("degraded"), _STEPS)
        causes = _summary(record.get("causes"), _CAUSES)
    except (KeyError, ValueError, TypeError):
        raise ValueError("Invalid pipeline observation") from None

    degraded_set = frozenset(degraded) if degraded is not None else None
    cause_set = frozenset(causes) if causes is not None else None
    path, required_route, compatible = _interpret(claims, degraded_set, cause_set, route)
    expected_steps = {"u1"} if path == "u1_gated" else _STEPS
    if (not compatible or (route is not None and required_route is not None and route != required_route)
            or (degraded is not None and len(degraded) != len(degraded_set))
            or (causes is not None and len(causes) != len(cause_set))):
        status = False
    elif (route is not None and degraded is not None and causes is not None
          and claims.keys() == expected_steps):
        status = True
    else:
        status = None
    return ReconciledObservation(status, route, required_route, path, degraded, causes,
                                 MappingProxyType(claims))
