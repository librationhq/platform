"""The whole-pass reading of one recorded understanding pass, shared by its graders.

Taken from the pass evaluator (#804, `pipeline_observation.py`) with one
change to its input: typed claims plus the fields each record establishes,
so a grader that reads recorded JSON uses it without the receipt capture.
It tells the pre-dispatch budget stop, which seals all eight steps, from the
U1 gate, and a launch outage from the structural U5 skip.
"""
from packages.spine.understand.contracts import Abstained, CLAIM_TYPES, U2Classification, U3Resolution
from packages.spine.understand.pipeline import (
    NO_INPUT_DETAIL, STEPS_WITHOUT_AN_INPUT, _gated, _needs_an_operator, _structurally_skipped,
)

_STEPS = frozenset(CLAIM_TYPES)
_BUDGET_CAUSE = "spend_ceiling"
_ABSTENTION_METADATA = {"detail", "failure_kind"}
# The runner seals these before any provider is asked: its own skip or
# failed launch, and the open breaker that admits no attempt.
_UNATTEMPTED = frozenset({"not_dispatched", "breaker_open"})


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


def interpret(claims, observed, run_steps, degraded, causes, route):
    """Read one recorded pass against the pipeline's own branches.

    `claims` maps steps to typed claims and `observed` maps the same steps to
    the fields their records establish. `run_steps` holds the steps with a
    known run ID; `degraded` and `causes` are sets and `route` a string, each
    None when unpublished. Returns the path ("ordinary", "u1_gated", "budget"
    or None), the route the record requires (or None), whether the record is
    compatible with the pipeline, and whether a field the reading uses is
    missing.
    """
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
        metadata_missing = any(_ABSTENTION_METADATA - fields for fields in observed.values())
        return "budget", "triage_review", compatible, metadata_missing

    unattempted = {step: claim for step, claim in claims.items()
                   if isinstance(claim, Abstained) and claim.cause in _UNATTEMPTED}
    unknown_skips = {
        step for step in STEPS_WITHOUT_AN_INPUT.intersection(unattempted)
        if unattempted[step].cause == "not_dispatched"
        and "failure_kind" not in observed[step]
    }
    metadata_missing = any(_ABSTENTION_METADATA - observed[step]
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
        u3_fields = observed["u3"]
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
                and ("detail" not in observed[step]
                     or claim.detail == (NO_INPUT_DETAIL if step in STEPS_WITHOUT_AN_INPUT else None))
                for step, claim in unattempted.items())
        and _compatible_outages(claims, outages, degraded, causes, eligible)
    )
    required_route = "triage_review" if needs_triage else None
    return path, required_route, compatible, metadata_missing or u3_fields_missing
