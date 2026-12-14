"""Reconcile one recorded understanding pass against the pipeline's own branches."""
from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType
from typing import Literal, get_args
from uuid import UUID

from evals.tranche.receipt_capture import ReceiptEvidence, capture_receipt
from evals.tranche.refusal_attribution import abort_attribution, transport_attribution
from evals.tranche.whole_pass import interpret
from packages.spine.understand.client import ABORT_CAUSES
from packages.spine.understand.contracts import Abstained, CLAIM_TYPES

Route = Literal["continue", "triage_review"]
Path = Literal["ordinary", "u1_gated", "budget"]
_STEPS = frozenset(CLAIM_TYPES)
_CAUSES = frozenset(get_args(Abstained.model_fields["cause"].annotation))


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
    path, required_route, compatible, fields_missing = interpret(
        {step: evidence.claim for step, evidence in receipts.items()},
        {step: evidence.observed_fields for step, evidence in receipts.items()},
        run_steps, degraded_set, cause_set, route,
    )
    attribution = {
        abort_attribution(evidence.as_record()) if claim.cause in ABORT_CAUSES
        else transport_attribution(evidence.as_record())
        for evidence in receipts.values()
        if isinstance(claim := evidence.claim, Abstained)
        and (claim.cause in ABORT_CAUSES or claim.cause == "transport_error")
    }
    compatible = compatible and False not in attribution
    fields_missing = fields_missing or None in attribution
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
