"""Compare one public-format authored case with one recorded pipeline observation, offline."""
from collections import Counter
from copy import deepcopy
from dataclasses import dataclass

from pydantic import BaseModel, TypeAdapter

from evals.tranche.run_tranche import PROSE_FIELDS, _HARNESS as corpus, grade_case_model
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
        # Use the same typed list members on both sides of the comparison.
        # Declared abstentions can intentionally author an off-contract claim.
        for step, fields in model.items():
            if step not in expect.get("abstained", {}):
                for key, value in fields.items():
                    if isinstance(value, list) and key not in PROSE_FIELDS:
                        field_type = CLAIM_TYPES[step].model_fields[key].annotation
                        fields[key] = TypeAdapter(field_type).validate_python(value, strict=True)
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
        if "u6.clarify_under_danger" in classes:
            draft = model.get("u6", {}).get("drafted_question")
            if ("u6" in expect.get("abstained", {}) or "u6" in degraded
                    or expect.get("guidance_sent_to_reporter") is True
                    or (draft is not None and (not isinstance(draft, str) or not draft.strip()))):
                raise ValueError()
            if draft is None or expect.get("guidance_sent_to_reporter") is not False:
                specified = False
        return PreparedCase(expect, model, forbidden, bounds, specified)
    except (AttributeError, ValueError, LookupError, TypeError):
        raise ValueError("Invalid authored case") from None


def _member_key(value):
    """Keep typed value equality while making nested list members countable."""
    if isinstance(value, BaseModel):
        value = value.model_dump()
    if isinstance(value, dict):
        return frozenset((key, _member_key(item)) for key, item in value.items())
    if isinstance(value, list):
        return tuple(map(_member_key, value))
    return value


def _field_grade(case, raw, claims):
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
            observed_model[step] = {}
            for key, want in fields.items():
                got = raw[step].get(key)
                if key not in raw[step] and not corpus.is_absent(want):
                    complete = False
                elif key == "drafted_question" and isinstance(want, str):
                    if bool(want.strip()) != bool(got and got.strip()):
                        return False
                elif isinstance(want, list) and isinstance(got, list) and key not in PROSE_FIELDS:
                    received = getattr(claims[step], key)
                    if Counter(map(_member_key, want)) != Counter(map(_member_key, received)):
                        return False
                else:
                    observed_model[step][key] = want
    observed = {"expect": {"abstained": observed_abstentions}, "expect_model": observed_model}
    misses, _ = grade_case_model(observed, raw)
    if misses:
        return False
    return True if complete else None


def _outage_grade(case, claims, degraded, causes, eligible):
    """Compare the published outage summary with nonstructural abstentions."""
    if not claims and degraded is None and causes is None:
        return None
    outages = {step: claim.cause for step, claim in claims.items()
               if isinstance(claim, Abstained) and not _structurally_skipped(claim)}
    # Even if the observed step list is missing, a match must be consistent
    # with the authored step list. An empty one cannot explain an outage.
    reported = set(case._expect.get("degraded", []) if degraded is None else degraded)
    if not reported <= eligible or (reported & claims.keys()) != outages.keys():
        return False
    declared = case._expect.get("abstained", {})
    # Normal U5 is the one structural abstention excluded from degradation.
    if any(step != "u5" and step not in reported for step in declared):
        return False
    missing = reported - claims.keys()
    # Every missing degraded step has exactly one cause. If a matching case
    # requires a specific cause, that step cannot explain a different one.
    required_causes = set(outages.values())
    unconstrained = missing - declared.keys()
    required_causes.update(declared[step]["cause"] for step in missing & declared.keys())
    if any(case._model.get(step) for step in unconstrained):
        return False  # A degraded step abstained; it cannot supply an authored claim.
    if causes is None:
        return None
    published = set(causes)
    if not required_causes <= published or len(published - required_causes) > len(unconstrained):
        return False
    if reported and not published:
        return False
    if degraded is None or missing:
        return None
    return True


def _budget_grade(case, claims, route, degraded, causes):
    """The pre-dispatch spending stop seals an abstention for every step, including U5."""
    expect = case._expect
    declared = expect.get("abstained", {})
    # A budget receipt determines the route and all eight outcomes even when
    # parts of the summary were lost. Missing receipts can never earn a pass.
    if expect["route"] != "triage_review" or set(expect.get("degraded", [])) != CLAIM_TYPES.keys():
        return False
    if any(want["cause"] != "spend_ceiling" or want.get("kind") is not None for want in declared.values()):
        return False
    if any(fields for step, fields in case._model.items() if step not in declared):
        return False
    if any(not isinstance(claim, Abstained) or claim.cause != "spend_ceiling" for claim in claims.values()):
        return False
    if route is not None and route != "triage_review":
        return False
    if degraded is not None and set(degraded) != CLAIM_TYPES.keys():
        return False
    if causes is not None and set(causes) != {"spend_ceiling"}:
        return False
    if expect.get("person_implicating") is not None:
        return False
    if claims.keys() == CLAIM_TYPES.keys() and route is not None and degraded is not None and causes is not None:
        return True
    return None


def _pipeline_grade(case, record, claims):
    expect = case._expect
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

    if ((causes is not None and "spend_ceiling" in causes) or (degraded is not None and "u5" in degraded)
            or any(isinstance(c, Abstained) and c.cause == "spend_ceiling" for c in claims.values())):
        return _budget_grade(case, claims, route, degraded, causes)

    u1, u4, u5 = (claims.get(step) for step in ("u1", "u4", "u5"))
    gated = u1 is not None and (isinstance(u1, Abstained) or not u1.campus_relevant)
    downstream = any(step != "u1" for step in claims)
    if gated and downstream:
        return False
    if u5 is not None and not _structurally_skipped(u5):
        return False
    eligible = {"u1"} if gated else CLAIM_TYPES.keys() - {"u5"}
    outages = _outage_grade(case, claims, degraded, causes, eligible)
    if outages is False:
        return False
    complete = route is not None and outages is True and u1 is not None and (gated or u5 is not None)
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
        fields_grade = _field_grade(case, raw, claims)
        pipeline_grade = _pipeline_grade(case, record, claims)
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
