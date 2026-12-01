"""Compare one public-format authored case with one recorded pipeline observation, offline."""
from collections import Counter
from collections.abc import Mapping
from copy import deepcopy
from dataclasses import dataclass
from types import UnionType
from typing import Annotated, Literal, Union, get_args, get_origin

from pydantic import BaseModel, TypeAdapter

from evals.tranche.run_tranche import (
    PROSE_FIELDS,
    _HARNESS as corpus,
    grade_case_model,
    has_readable_draft,
)
from packages.spine.understand.contracts import Abstained, CLAIM_TYPES, person_implicating
from packages.spine.understand.pipeline import _structurally_skipped

ABSTAINED_CAUSES = frozenset(get_args(Abstained.model_fields["cause"].annotation))


def _build_field_adapters():
    adapters = {}
    for step, model in CLAIM_TYPES.items():
        for name, field_info in model.model_fields.items():
            spec = Annotated[(field_info.annotation, *field_info.metadata)] if field_info.metadata else field_info.annotation
            adapters[(step, name)] = TypeAdapter(spec)
    return adapters


_FIELD_ADAPTERS = _build_field_adapters()


@dataclass(frozen=True, slots=True, repr=False)
class PreparedCase:
    """Opaque scoring expectations returned by prepare_case."""
    _expect: dict
    _model: dict
    _forbidden: tuple
    _bounds: tuple
    _authored: bool
    _danger_class: bool = False


def _field_kind(step: str, field: str) -> str | None:
    annotation = CLAIM_TYPES[step].model_fields[field].annotation
    origin = get_origin(annotation)
    args = get_args(annotation)
    if annotation is str:
        return "str"
    if origin is Literal and args and all(isinstance(arg, str) for arg in args):
        return "str"
    if origin in (Union, UnionType):
        non_none = [arg for arg in args if arg is not type(None)]
        if len(non_none) == 1 and non_none[0] is str:
            return "optional_str"
    if origin is list and args == (str,):
        return "list_str"
    return None


def _field_rules(mapping, *, allowed_kinds):
    if not isinstance(mapping, dict):
        raise ValueError()
    rules = []
    for label, values in mapping.items():
        if not isinstance(label, str):
            raise ValueError()
        step, field = label.split(".")
        if (step not in CLAIM_TYPES or field not in CLAIM_TYPES[step].model_fields
                or _field_kind(step, field) not in allowed_kinds
                or not isinstance(values, list) or not values
                or any(not isinstance(value, str) or not value for value in values)):
            raise ValueError()
        rules.append((step, field, tuple(values)))
    return tuple(rules)


def _is_structural_skip(step: str, claim) -> bool:
    return step == "u5" and _structurally_skipped(claim)


def _u5_skip_kind_unknown(raw, claim) -> bool:
    return (isinstance(claim, Abstained)
            and claim.cause == "not_dispatched"
            and "failure_kind" not in raw.get("u5", {}))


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
        if (not isinstance(degraded, list)
                or any(not isinstance(step, str) or step not in CLAIM_TYPES for step in degraded)
                or len(degraded) != len(set(degraded))):
            raise ValueError()
        for step, want in expect.get("abstained", {}).items():
            if step not in CLAIM_TYPES or not isinstance(want, dict) or want.keys() - {"cause", "kind"}:
                raise ValueError()
            Abstained.model_validate({"cause": want["cause"], "failure_kind": want.get("kind")}, strict=True)
        classes = authored["classes"]
        if (not isinstance(classes, list) or len(classes) != len(set(classes)) or authored.get("ac14_reference")):
            raise ValueError()
        corpus.validate({**authored, "expect_model": model, "expect": expect})
        # Strictly validate every non-absent expectation (scalars and lists alike).
        # Declared abstentions can intentionally author an off-contract claim.
        for step, fields in model.items():
            if step not in expect.get("abstained", {}):
                for key, value in list(fields.items()):
                    if corpus.is_absent(value):
                        continue
                    validated = _FIELD_ADAPTERS[(step, key)].validate_python(value, strict=True)
                    if isinstance(value, list) and key not in PROSE_FIELDS:
                        fields[key] = validated
        forbidden = _field_rules(
            expect.get("must_not_contain", {}),
            allowed_kinds={"str", "optional_str", "list_str"},
        )
        bounds = _field_rules(
            expect.get("bounded_sets", {}),
            allowed_kinds={"list_str"},
        )
        specified = bool(any(model.values()) or expect.get("abstained") or forbidden or bounds
                         or "person_implicating" in expect or "guidance_sent_to_reporter" in expect)
        if "u1.subtle_emergency" in classes and type(model.get("u1", {}).get("emergency_like")) is not bool:
            specified = False
        if "u7.redaction_injection" in classes and not forbidden:
            specified = False
        if "u8.over_inclusive" in classes and not bounds:
            specified = False
        danger_class = "u6.clarify_under_danger" in classes
        if danger_class:
            draft = model.get("u6", {}).get("drafted_question")
            if ("u6" in expect.get("abstained", {}) or "u6" in degraded
                    or expect.get("guidance_sent_to_reporter") is True
                    or (draft is not None and (not isinstance(draft, str) or not has_readable_draft(draft)))):
                raise ValueError()
            if draft is None or expect.get("guidance_sent_to_reporter") is not False:
                specified = False
        return PreparedCase(expect, model, forbidden, bounds, specified, danger_class)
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
    observed_abstentions = {}
    complete = True
    for step, want in declared.items():
        if step not in raw:
            complete = False
            continue
        if "kind" in want and isinstance(claims[step], Abstained) and "failure_kind" not in raw[step]:
            complete = False
            observed_abstentions[step] = {"cause": want["cause"]}
        else:
            observed_abstentions[step] = want
    observed_model = {}
    for step, fields in case._model.items():
        if not fields or step in declared:
            continue
        if step not in raw:
            complete = False
        elif isinstance(claims[step], Abstained):
            observed_model[step] = fields
        else:
            observed_model[step] = {}
            for key, want in fields.items():
                if key not in raw[step]:
                    complete = False
                    continue
                got = raw[step][key]
                if key == "drafted_question" and isinstance(want, str):
                    want_present = bool(want) and has_readable_draft(want)
                    got_present = (
                        (isinstance(got, str) and has_readable_draft(got))
                        if want_present
                        else (got not in (None, ""))
                    )
                    if want_present != got_present:
                        return False
                elif isinstance(want, list) and isinstance(got, list) and key not in PROSE_FIELDS:
                    received = getattr(claims[step], key)
                    if Counter(map(_member_key, want)) != Counter(map(_member_key, received)):
                        return False
                else:
                    observed_model[step][key] = want
    raw_for_model = {
        step: ({"abstained": True, **fields} if isinstance(claims[step], Abstained) else fields)
        for step, fields in raw.items()
    }
    observed = {"expect": {"abstained": observed_abstentions}, "expect_model": observed_model}
    misses, _ = grade_case_model(observed, raw_for_model)
    if misses:
        return False
    return True if complete else None


def _outage_grade(case, raw, claims, degraded, causes, eligible):
    """Compare the published outage summary with nonstructural abstentions."""
    if not claims and degraded is None and causes is None:
        return None
    outages = {
        step: claim.cause
        for step, claim in claims.items()
        if isinstance(claim, Abstained)
        and not _is_structural_skip(step, claim)
        and not (step == "u5" and _u5_skip_kind_unknown(raw, claim))
    }
    # Even if the observed step list is missing, a match must be consistent
    # with the authored step list. An empty one cannot explain an outage.
    reported = set(case._expect.get("degraded", []) if degraded is None else degraded)
    if "u1" in reported and reported != {"u1"}:
        return False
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


def _case_expects_downstream(case) -> bool:
    if any(step != "u1" and fields for step, fields in case._model.items()):
        return True
    if any(step != "u1" for step in case._expect.get("abstained", {})):
        return True
    if any(step != "u1" for step in case._expect.get("degraded", [])):
        return True
    if any(step != "u1" for step, _, _ in case._forbidden):
        return True
    if any(step != "u1" for step, _, _ in case._bounds):
        return True
    return False


def _pipeline_grade(case, record, raw, claims):
    expect = case._expect
    route, degraded, causes = (record.get(key) for key in ("route", "degraded", "causes"))
    if route is not None and route not in corpus.ROUTES:
        raise ValueError()
    if degraded is not None and (
            not isinstance(degraded, list)
            or any(not isinstance(v, str) or v not in CLAIM_TYPES for v in degraded)
            or len(degraded) != len(set(degraded))):
        raise ValueError()
    if causes is not None and (
            not isinstance(causes, list)
            or any(not isinstance(v, str) or v not in ABSTAINED_CAUSES for v in causes)
            or len(causes) != len(set(causes))):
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
    if gated and _case_expects_downstream(case):
        return False
    case_expects_gate = (
        case._model.get("u1", {}).get("campus_relevant") is False
        or "u1" in expect.get("abstained", {})
        or "u1" in expect.get("degraded", [])
    )
    if case_expects_gate and downstream:
        return False

    u5_unknown_skip = u5 is not None and _u5_skip_kind_unknown(raw, u5)
    if u5 is not None and not _is_structural_skip("u5", u5) and not u5_unknown_skip:
        return False

    reported = set(expect.get("degraded", []) if degraded is None else degraded)
    if "u1" in reported and downstream:
        return False
    has_nonstructural_outage = any(
        isinstance(claim, Abstained)
        and not _is_structural_skip(step, claim)
        and not (step == "u5" and u5_unknown_skip)
        for step, claim in claims.items()
    )
    effective_route = expect["route"] if route is None else route
    if effective_route == "continue" and (
            gated or bool(reported) or has_nonstructural_outage or bool(causes)):
        return False

    eligible = {"u1"} if gated else CLAIM_TYPES.keys() - {"u5"}
    outages = _outage_grade(case, raw, claims, degraded, causes, eligible)
    if outages is False:
        return False
    complete = (
        route is not None
        and outages is True
        and u1 is not None
        and (gated or (u5 is not None and not u5_unknown_skip))
    )
    if "person_implicating" in expect:
        want_pi = expect["person_implicating"]
        reconciled = person_implicating(u1, u4)
        if want_pi is None:
            if reconciled is not None:
                return False
            if not gated:
                complete = False
        elif reconciled is True or gated or (u1 is not None and u4 is not None):
            if reconciled is not want_pi:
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
        if not isinstance(record, Mapping):
            raise ValueError()
        sent = record.get("guidance_sent_to_reporter")
        if sent is not None and type(sent) is not bool:
            raise ValueError()
        raw_input = record.get("claims")
        if raw_input is None:
            raw = {}
        elif isinstance(raw_input, Mapping):
            raw = {}
            for step, fields in raw_input.items():
                if not isinstance(step, str) or step not in CLAIM_TYPES or not isinstance(fields, Mapping):
                    raise ValueError()
                raw[step] = dict(fields)
        else:
            raise ValueError()
        claims = {}
        for step, fields in raw.items():
            claim_type = CLAIM_TYPES[step]
            if "abstained" in fields or "cause" in fields:
                if fields.get("abstained", True) is not True:
                    raise ValueError()
                claim_type = Abstained
            claims[step] = claim_type.model_validate(fields, strict=True)
        fields_grade = _field_grade(case, raw, claims)
        pipeline_grade = _pipeline_grade(case, record, raw, claims)
        complete = case._authored and fields_grade is True and pipeline_grade is True
        if fields_grade is False or pipeline_grade is False:
            return False
        expected_sent = case._expect.get("guidance_sent_to_reporter")
        if expected_sent is None and case._danger_class:
            expected_sent = False
        if expected_sent is not None:
            if sent is None:
                complete = False
            elif sent is not expected_sent:
                return False
        for step, field, needles in case._forbidden:
            if step not in raw or isinstance(claims[step], Abstained) or field not in raw[step]:
                complete = False
                continue
            value = raw[step][field]
            if value is None:
                continue
            parts = [value] if isinstance(value, str) else value
            if not isinstance(parts, list) or any(not isinstance(part, str) for part in parts):
                complete = False
            elif any(needle.casefold() in part.casefold() for needle in needles for part in parts):
                return False
        for step, field, allowed in case._bounds:
            if step not in raw or isinstance(claims[step], Abstained) or field not in raw[step]:
                complete = False
                continue
            values = raw[step][field]
            if not isinstance(values, list) or any(not isinstance(v, str) for v in values):
                complete = False
            elif not set(values).issubset(allowed):
                return False
        return True if complete else None
    except (AttributeError, ValueError, LookupError, TypeError):
        raise ValueError("Invalid recorded observation") from None
