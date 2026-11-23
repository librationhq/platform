"""Reconcile one recorded understanding pass against the pipeline's own branches."""
from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType
from typing import Literal, get_args
from uuid import UUID

from evals.tranche.receipt_capture import ReceiptEvidence, capture_receipt
from packages.spine.understand.contracts import Abstained, CLAIM_TYPES, U2Classification, U3Resolution
from packages.spine.understand.pipeline import (
    NO_INPUT_DETAIL, STEPS_WITHOUT_AN_INPUT, _gated, _needs_an_operator, _structurally_skipped,
)

Route = Literal["continue", "triage_review"]
Path = Literal["ordinary", "u1_gated", "budget"]
_STEPS = frozenset(CLAIM_TYPES)
_CAUSES = frozenset(get_args(Abstained.model_fields["cause"].annotation))
_BUDGET_CAUSE = "spend_ceiling"
_ABSTENTION_METADATA = {"detail", "failure_kind"}
# The runner seals these before any provider is asked: its own skip or
# failed launch, and the open breaker that admits no attempt.
_UNATTEMPTED = frozenset({"not_dispatched", "breaker_open"})


@dataclass(frozen=True, slots=True, repr=False)
class ReconciledObservation:
    """Typed receipts and the published summary, with any entailed route separate."""

    status: bool | None
    route: Route | None
    required_route: Route | None
    path: Path | None
    degraded: tuple[str, ...] | None
    causes: tuple[str, ...] | None
    claims: Mapping[str, ReceiptEvidence]


def _summary(values, allowed):
    if values is None:
        return None
    if not isinstance(values, list) or any(not isinstance(value, str) or value not in allowed
                                          for value in values):
        raise ValueError()
    return tuple(values)


def _receipts(raw):
    if raw is None:
        return {}
    if not isinstance(raw, Mapping) or raw.keys() - _STEPS:
        raise ValueError()
    return {step: capture_receipt(step, receipt) for step, receipt in raw.items() if receipt is not None}



def _run_steps(raw):
    if raw is None:
        return set()
    if not isinstance(raw, Mapping) or raw.keys() - _STEPS:
        raise ValueError()
    steps = set()
    for step, run_id in raw.items():
        if run_id is not None:
            if not isinstance(run_id, (UUID, str)) or not run_id:
                raise ValueError()
            steps.add(step)
    return steps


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


def _interpret(receipts, run_steps, degraded, causes, route):
    claims = {step: evidence.claim for step, evidence in receipts.items()}
    if (_BUDGET_CAUSE in (causes or ())
            or any(isinstance(claim, Abstained) and claim.cause == _BUDGET_CAUSE
                   for claim in claims.values())
            or STEPS_WITHOUT_AN_INPUT.intersection(degraded or ())):
        compatible = (
            (degraded is None or degraded == _STEPS)
            and (causes is None or causes == {_BUDGET_CAUSE})
            and all(isinstance(claim, Abstained) and claim.cause == _BUDGET_CAUSE
                    and claim.failure_kind is None and claim.detail is None
                    for claim in claims.values())
        )
        metadata_missing = any(_ABSTENTION_METADATA - evidence.observed_fields
                               for evidence in receipts.values())
        return "budget", "triage_review", compatible, metadata_missing

    unattempted = {step: claim for step, claim in claims.items()
                   if isinstance(claim, Abstained) and claim.cause in _UNATTEMPTED}
    unknown_skips = {
        step for step in STEPS_WITHOUT_AN_INPUT.intersection(unattempted)
        if unattempted[step].cause == "not_dispatched"
        and "failure_kind" not in receipts[step].observed_fields
    }
    metadata_missing = any(_ABSTENTION_METADATA - receipts[step].observed_fields
                           for step in unattempted)
    classified = {step: claim for step, claim in claims.items() if step not in unknown_skips}
    outages = {step: claim.cause for step, claim in classified.items()
               if isinstance(claim, Abstained) and not _structurally_skipped(claim)}

    u1_gated = "u1" in claims and _gated(claims)
    gated = u1_gated or "u1" in (degraded or ())
    downstream = (claims.keys() | run_steps | (degraded or frozenset())) - {"u1"}
    can_gate = not (downstream or ("u1" in claims and not u1_gated)
                    or route == "continue" or len(causes or ()) > 1)
    # A downstream seal is compatible with both ordinary and budget passes.
    # With no budget marker above, a published summary or receipt excludes budget.
    can_budget = not (claims or degraded is not None or causes is not None or route == "continue")
    ordinary = not can_gate and not can_budget
    path = "u1_gated" if gated else "ordinary" if ordinary else None

    # The packet lacks the taxonomy release. See whether the actual route
    # predicate would require triage even with a routable U2 leaf.
    u2 = classified.get("u2")
    routable = {u2.leaf: True} if isinstance(u2, U2Classification) else {}
    operator_claims = classified
    u3 = claims.get("u3")
    u3_fields_missing = False
    if isinstance(u3, U3Resolution):
        u3_fields = receipts["u3"].observed_fields
        has_candidates = "candidates" in u3_fields
        u3_fields_missing = not has_candidates or "no_match" not in u3_fields
        if not has_candidates and not u3.no_match:
            operator_claims = {step: claim for step, claim in classified.items() if step != "u3"}
    needs_triage = gated or degraded or causes or _needs_an_operator(operator_claims, routable)

    eligible = _STEPS - STEPS_WITHOUT_AN_INPUT
    if gated:
        eligible = {"u1"}
    elif ordinary:
        eligible -= {"u1"}
    compatible = (
        (not gated or can_gate)
        and all(_structurally_skipped(claim) == (step in STEPS_WITHOUT_AN_INPUT)
                for step, claim in classified.items())
        # No step sealed before the provider was asked can carry provider metadata.
        # A breaker stop on U5 already fails the structural-skip check above.
        and all((step in STEPS_WITHOUT_AN_INPUT or claim.failure_kind is None)
                and ("detail" not in receipts[step].observed_fields
                     or claim.detail == (NO_INPUT_DETAIL if step in STEPS_WITHOUT_AN_INPUT else None))
                for step, claim in unattempted.items())
        and _compatible_outages(claims, outages, degraded, causes, eligible)
    )
    required_route = "triage_review" if needs_triage else None
    return path, required_route, compatible, metadata_missing or u3_fields_missing


def reconcile_observation(record: Mapping) -> ReconciledObservation:
    """Read a pipeline packet or its JSON form, with no I/O.

    Status is True when the summary and applicable receipts are present
    and compatible, False when the evidence contradicts the pipeline,
    and None when required evidence is missing. Omitted and null summaries
    or receipts are unobserved. Known run IDs also constrain where the
    pipeline stopped. Returned receipts can be supplied as claims on a
    subsequent read. A claim returned by run_pipeline, or a copy of one,
    counts the fields it records as evaluated; any other typed claim, such
    as a receipt's typed view or a model validated from a record, establishes
    only the fields set on it. Malformed fields or receipts raise a generic
    ValueError.
    """
    if not isinstance(record, Mapping):
        raise ValueError("Invalid pipeline observation")
    try:
        route = record.get("route")
        if route is not None and route not in get_args(Route):
            raise ValueError()
        receipts = _receipts(record.get("claims"))
        run_steps = _run_steps(record.get("runs"))
        degraded = _summary(record.get("degraded"), _STEPS)
        causes = _summary(record.get("causes"), _CAUSES)
    except (KeyError, ValueError, TypeError):
        raise ValueError("Invalid pipeline observation") from None

    degraded_set = frozenset(degraded) if degraded is not None else None
    cause_set = frozenset(causes) if causes is not None else None
    path, required_route, compatible, fields_missing = _interpret(
        receipts, run_steps, degraded_set, cause_set, route
    )
    expected_steps = {"u1"} if path == "u1_gated" else _STEPS
    if (not compatible or (route is not None and required_route is not None and route != required_route)
            or (degraded is not None and len(degraded) != len(degraded_set))
            or (causes is not None and len(causes) != len(cause_set))):
        status = False
    elif (route is not None and degraded is not None and causes is not None
          and receipts.keys() == expected_steps and not fields_missing):
        status = True
    else:
        status = None
    return ReconciledObservation(status, route, required_route, path, degraded, causes,
                                 MappingProxyType(receipts))
