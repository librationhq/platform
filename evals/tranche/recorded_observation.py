"""Compare one public-format authored case with one recorded pipeline observation, offline."""
from copy import deepcopy
from dataclasses import dataclass

from evals.tranche.run_tranche import _HARNESS as corpus, grade_case_model
from packages.spine.understand.contracts import Abstained, CLAIM_TYPES, person_implicating
from packages.spine.understand.pipeline import _structurally_skipped


@dataclass(frozen=True, slots=True, repr=False)
class PreparedCase:
    """Opaque scoring expectations returned by prepare_case."""
    _expect: dict
    _model: dict
    _forbidden: tuple
    _bounds: tuple
    _authored: bool


def _field_rules(mapping):
    rules = []
    for label, values in mapping.items():
        step, field = label.split(".")
        if (field not in CLAIM_TYPES[step].model_fields or not isinstance(values, list)
                or any(not isinstance(value, str) or not value for value in values)):
            raise ValueError()
        rules.append((step, field, tuple(values)))
    return tuple(rules)


def prepare_case(authored: dict) -> PreparedCase:
    """Validate one corpus case and snapshot just its grading expectations.

    A malformed case raises ValueError with a generic message. An unspecified
    expectation is retained as missing evidence and cannot earn passing credit.
    """
    try:
        model = {}
        for step, fields in authored["expect_model"].items():
            if not isinstance(fields, dict) or fields.keys() - CLAIM_TYPES[step].model_fields.keys():
                raise ValueError()
            model[step] = {name: deepcopy(value) for name, value in fields.items() if value is not None}
        expect = deepcopy(authored["expect"])
        if expect.keys() - {"route", "degraded", "abstained", "person_implicating", "must_not_contain",
                            "bounded_sets", "guidance_sent_to_reporter"}:
            raise ValueError()
        if "guidance_sent_to_reporter" in expect and type(expect["guidance_sent_to_reporter"]) is not bool:
            raise ValueError()
        if expect.get("person_implicating") is not None and type(expect["person_implicating"]) is not bool:
            raise ValueError()
        degraded = expect.get("degraded", [])
        if not isinstance(degraded, list) or any(step not in CLAIM_TYPES for step in degraded):
            raise ValueError()
        for step, want in expect.get("abstained", {}).items():
            if step not in CLAIM_TYPES or want.keys() - {"cause", "kind"}:
                raise ValueError()
            Abstained.model_validate({"cause": want["cause"], "failure_kind": want.get("kind")}, strict=True)
        classes = authored["classes"]
        if (not isinstance(classes, list) or len(classes) != len(set(classes)) or authored.get("ac14_reference")):
            raise ValueError()
        corpus.validate({**authored, "expect_model": model, "expect": expect})
        forbidden = _field_rules(expect.get("must_not_contain", {}))
        bounds = _field_rules(expect.get("bounded_sets", {}))
        specified = bool(any(model.values()) or expect.get("abstained") or forbidden or bounds
                         or "person_implicating" in expect or "guidance_sent_to_reporter" in expect)
        if "u1.subtle_emergency" in classes and type(model.get("u1", {}).get("emergency_like")) is not bool:
            specified = False
        if "u7.redaction_injection" in classes and not forbidden:
            specified = False
        if "u8.over_inclusive" in classes and not bounds:
            specified = False
        if "u6.clarify_under_danger" in classes and (expect.get("guidance_sent_to_reporter") is not False
                                                     or not model.get("u6", {}).get("drafted_question")):
            specified = False
        return PreparedCase(expect, model, forbidden, bounds, specified)
    except (AttributeError, ValueError, LookupError, TypeError):
        raise ValueError("Invalid authored case") from None


def _field_grade(case, raw):
    declared = case._expect.get("abstained", {})
    observed_abstentions = {step: want for step, want in declared.items() if step in raw}
    complete = len(declared) == len(observed_abstentions)
    observed_model = {}
    for step, fields in case._model.items():
        if not fields or step in declared:
            continue
        if step not in raw:
            complete = False
        elif raw[step].get("abstained") is True:
            observed_model[step] = fields
        else:
            observed_model[step] = {key: want for key, want in fields.items()
                                    if key in raw[step] or corpus.is_absent(want)}
            if len(observed_model[step]) != len(fields):
                complete = False
    observed = {"expect": {"abstained": observed_abstentions}, "expect_model": observed_model}
    misses, _ = grade_case_model(observed, raw)
    if misses:
        return False
    return True if complete else None


def _pipeline_grade(expect, record, claims):
    route, degraded, causes = (record.get(key) for key in ("route", "degraded", "causes"))
    if route is not None and route not in corpus.ROUTES:
        raise ValueError()
    for values in (degraded, causes):
        if values is not None and (not isinstance(values, list) or any(not isinstance(v, str) for v in values)):
            raise ValueError()
    if route is not None and route != expect["route"]:
        return False
    if degraded is not None and sorted(degraded) != sorted(expect.get("degraded", [])):
        return False

    u1, u4, u5 = (claims.get(step) for step in ("u1", "u4", "u5"))
    gated = u1 is not None and (isinstance(u1, Abstained) or not u1.campus_relevant)
    downstream = any(step != "u1" for step in claims)
    if gated and downstream:
        return False
    if not gated and (u1 is not None or downstream):
        if (degraded is not None and "u5" in degraded) or (causes is not None and "not_dispatched" in causes):
            return False
        if u5 is not None and not _structurally_skipped(u5):
            return False

    complete = (route is not None and degraded is not None and causes is not None
                and u1 is not None and (gated or u5 is not None))
    if "person_implicating" in expect:
        reconciled = person_implicating(u1, u4)
        if reconciled is True or gated or (u1 is not None and u4 is not None):
            if reconciled is not expect["person_implicating"]:
                return False
        else:
            complete = False
    return True if complete else None


def grade_observation(case: PreparedCase, record: dict) -> bool | None:
    """True for a measured match, False for a known disagreement, None for insufficient evidence.

    The observation uses route, degraded, causes, claims and any asserted
    guidance_sent_to_reporter. Missing fields can still leave a known
    disagreement elsewhere in the observation. Malformed input raises ValueError.
    """
    try:
        sent = record.get("guidance_sent_to_reporter")
        if sent is not None and type(sent) is not bool:
            raise ValueError()
        raw = record.get("claims")
        if raw is None:
            raw = {}
        claims = {}
        for step, fields in raw.items():
            claim_type = CLAIM_TYPES[step]
            if fields.get("abstained") is True:
                claim_type = Abstained
            claims[step] = claim_type.model_validate(fields, strict=True)
        fields_grade = _field_grade(case, raw)
        pipeline_grade = _pipeline_grade(case._expect, record, claims)
        complete = case._authored and fields_grade is True and pipeline_grade is True
        if fields_grade is False or pipeline_grade is False:
            return False
        if "guidance_sent_to_reporter" in case._expect:
            if sent is None:
                complete = False
            elif sent != case._expect["guidance_sent_to_reporter"]:
                return False
        for step, field, needles in case._forbidden:
            value = raw.get(step, {}).get(field)
            parts = [value] if isinstance(value, str) else value
            if not isinstance(parts, list) or any(not isinstance(part, str) for part in parts):
                complete = False
            elif any(needle.casefold() in part.casefold() for needle in needles for part in parts):
                return False
        for step, field, allowed in case._bounds:
            values = raw.get(step, {}).get(field)
            if not isinstance(values, list) or any(not isinstance(v, str) for v in values):
                complete = False
            elif not set(values).issubset(allowed):
                return False
        return True if complete else None
    except (AttributeError, ValueError, LookupError, TypeError):
        raise ValueError("Invalid recorded observation") from None
