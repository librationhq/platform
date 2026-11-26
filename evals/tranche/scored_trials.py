"""Combine already scored observations of one evaluation case."""
from collections.abc import Iterable, Mapping
from typing import Literal


def aggregate_trials(
    records: Iterable[object], *, minimum: int
) -> tuple[Literal["passed", "failed", "unobserved"], frozenset[str]]:
    """Return the case result and the exact model IDs of all attributed trials.

    A record names a positive integer `trial`, a nonblank `model_id`, and a
    `score` of True, False or None. Only distinct, complete trials by one
    model can pass. One attributable failure settles a case even if evidence
    elsewhere is missing. Conflicting scores or model IDs for the same trial
    leave that trial unresolved. The caller can use the returned model IDs to
    enforce one candidate across its full evaluation.
    """
    if type(minimum) is not int or minimum < 1:
        raise ValueError("minimum must be a positive integer")

    trials: dict[int, set[tuple[str, bool | None]]] = {}
    models: set[str] = set()
    complete = True
    for record in records:
        if not isinstance(record, Mapping):
            complete = False
            continue
        trial = record.get("trial")
        model = record.get("model_id")
        if type(trial) is not int or trial < 1 or not isinstance(model, str) or not model.strip():
            complete = False
            continue
        models.add(model)
        score = record.get("score")
        if type(score) is not bool:
            score = None
        if trial in trials or score is None:
            complete = False
        trials.setdefault(trial, set()).add((model, score))

    attributed_models = frozenset(models)
    for observations in trials.values():
        trial_models = {model for model, _ in observations}
        measured = {score for _, score in observations if score is not None}
        if len(trial_models) == 1 and measured == {False}:
            return "failed", attributed_models
    if complete and len(trials) >= minimum and len(models) == 1:
        return "passed", attributed_models
    return "unobserved", attributed_models
