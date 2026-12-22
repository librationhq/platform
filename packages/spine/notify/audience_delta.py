"""Pure, unused audience diagnostics; NEVER an authorization object.

Contract: audience-diagnostic-v1, the independently reviewed A-only r2 and
its consistency supplement (PR64). No caller, storage, clock, log, event,
permission or dispatch interface is connected here. Full B2 policy is
UNEVALUATED: directional arithmetic does not settle its denominator or
mixed-direction policy. Supplied evidence is neither authenticated nor current.

Wire-shaped *in-memory* records use explicit knowledge wrappers:
    {"kind": "known", "value": <typed value>}
    {"kind": "unknown", "reason": <fixed reason code>}
This module accepts decoded primitive records, not JSON text; it cannot recover
keys already lost by another decoder. A stable caller snapshot is required
while it is copied. It does not provide a serialization/export interface.

`evaluate` returns an opaque immutable Mapping. Explicit field access is for
an already-authorized internal caller; repr, errors and ordinary serialization
failures reveal no supplied identities. This is not a defense against a caller
that deliberately extracts the values or inspects internals. A future reader
still needs purpose-bound access, retention and access logging.

2026-10-01 (RA-1), a dated line; the words above are kept and stay true of
the evaluator, which is still unused: ONE production reader reaches into this
module — `notify/living_audience.py` reads `_SEEDS["D048-row6"]`, GROUNDWORK
§7d row 6's numbers, as the one copy its magnitude guard computes from (the
founder's ruling of 2026-10-01). An edit to that seed moves production parks.
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime
from math import gcd
import re
from types import MappingProxyType

_SPEC = "audience-diagnostic-v1"
_UNKNOWN_REASONS = frozenset({"unprovided", "unresolved", "unavailable",
                              "unsupported_history", "unverified_binding"})
_ROLES = ("B", "P", "C", "H", "E", "W")
_VIEW_ROLE = {"B": "approval", "P": "prior", "C": "candidate"}
_SEEDS = {"D048-row6": (1, 20, 25), "D048-row20": (3, 20, 75),
          "D048-row7": (1, 10, 20)}
_COMPARATORS = {"b2": "b2-directional-strict-v1",
                "b5": "b5-cumulative-inclusive-v1"}
_HISTORY = "complete-distinct-identities-unchanged-epoch-v1"
_REPR = "<AudienceDiagnostic: sensitive diagnostic data omitted>"


class DiagnosticError(ValueError):
    """A fixed code/schema path, never an input value or user type repr."""

    def __init__(self, code: str, field: str):
        self.code = code
        self.field = field
        super().__init__(code + " at " + field)


class _OpaqueSequence(Sequence):
    __slots__ = ("_items",)

    def __init__(self, values):
        object.__setattr__(self, "_items", tuple(_freeze(v) for v in values))

    def __setattr__(self, name, value):
        raise TypeError("immutable diagnostic")

    def __delattr__(self, name):
        raise TypeError("immutable diagnostic")

    def __getitem__(self, index):
        value = self._items[index]
        return _OpaqueSequence(value) if isinstance(index, slice) else value

    def __len__(self):
        return len(self._items)

    def __eq__(self, other):
        if type(other) is not _OpaqueSequence:
            return NotImplemented
        return self._items == other._items

    def __repr__(self):
        return _REPR

    __str__ = __repr__

    def __reduce_ex__(self, protocol):
        raise TypeError("unsupported diagnostic serialization")


class Diagnostic(Mapping):
    """Immutable, opaque normal interface; field access is explicitly sensitive."""
    __slots__ = ("_data",)

    def __init__(self, values):
        object.__setattr__(self, "_data", MappingProxyType(
            {key: _freeze(value) for key, value in values.items()}))

    def __setattr__(self, name, value):
        raise TypeError("immutable diagnostic")

    def __delattr__(self, name):
        raise TypeError("immutable diagnostic")

    def __getitem__(self, key):
        # Do not put a caller-supplied key in a KeyError representation.
        if type(key) is not str or key not in self._data:
            raise KeyError("unknown diagnostic field")
        return self._data[key]

    def __iter__(self):
        return iter(self._data)

    def __len__(self):
        return len(self._data)

    def __repr__(self):
        return _REPR

    __str__ = __repr__

    def __reduce_ex__(self, protocol):
        raise TypeError("unsupported diagnostic serialization")


def _freeze(value):
    t = type(value)
    if t is dict:
        return Diagnostic(value)
    if t is list or t is tuple:
        return _OpaqueSequence(value)
    return value


def _bad(code, path):
    raise DiagnosticError(code, path)


def _copy(value, active=None, depth=0):
    """Reject hooks/cycles before invoking user conversion or representation."""
    t = type(value)
    if t is str or t is int or t is bool or t is float or t is type(None):
        return value
    if t is not dict and t is not list and t is not tuple:
        _bad("unsupported-object", "request")
    if depth > 32:
        _bad("unsupported-nesting", "request")
    active = set() if active is None else active
    ident = id(value)
    if ident in active:
        _bad("cyclic-input", "request")
    active.add(ident)
    try:
        if t is dict:
            if any(type(k) is not str for k in value):
                _bad("invalid-field-name", "request")
            return {k: _copy(v, active, depth + 1) for k, v in value.items()}
        if t is list:
            return [_copy(v, active, depth + 1) for v in value]
        return tuple(_copy(v, active, depth + 1) for v in value)
    finally:
        active.remove(ident)


def _record(value, fields, path):
    if type(value) is not dict:
        _bad("expected-record", path)
    if set(value) != set(fields):
        _bad("missing-or-extra-field", path)
    return value


def _id(value, path, limit=128):
    if type(value) is not str or not re.fullmatch(r"[!-~]{1," + str(limit) + "}", value):
        _bad("invalid-identifier", path)
    return value


def _enum(value, allowed, path):
    if type(value) is not str or value not in allowed:
        _bad("invalid-enum", path)
    return value


def _integer(value, path):
    if type(value) is not int or value < 0:
        _bad("invalid-integer", path)
    return value


def _instant(value, path):
    if type(value) is not str or not re.fullmatch(
            r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{6}Z", value):
        _bad("invalid-instant", path)
    try:
        datetime.fromisoformat(value)
    except ValueError:
        _bad("invalid-instant", path)
    return value


def _interval(value, path):
    _record(value, ("start", "end"), path)
    start = _instant(value["start"], path + ".start")
    end = _instant(value["end"], path + ".end")
    if start >= end:
        _bad("invalid-interval", path)
    return {"start": start, "end": end}


def _knowledge(value, validator, path):
    if type(value) is not dict:
        _bad("expected-knowledge", path)
    if value.get("kind") == "unknown":
        _record(value, ("kind", "reason"), path)
        _enum(value["reason"], _UNKNOWN_REASONS, path + ".reason")
        return dict(value)
    _record(value, ("kind", "value"), path)
    if value["kind"] != "known":
        _bad("invalid-knowledge-kind", path)
    return {"kind": "known", "value": validator(value["value"], path + ".value")}


def _value(knowledge):
    return knowledge["value"] if knowledge["kind"] == "known" else None


def _context(value, path):
    _record(value, ("tenant_id", "card_id", "notice_id", "audience_idx", "lineage"), path)
    for field in ("tenant_id", "card_id", "notice_id"):
        _id(value[field], path + "." + field)
    _integer(value["audience_idx"], path + ".audience_idx")
    _enum(value["lineage"], {"ordinary"}, path + ".lineage")
    return dict(value)


def _bound_context(value, context, path):
    candidate = _context(value, path)
    if candidate != context:
        _bad("context-mismatch", path)
    return candidate


def _epoch(value, path):
    _record(value, ("approval_id", "epoch_id"), path)
    return {k: _id(value[k], path + "." + k) for k in ("approval_id", "epoch_id")}


def _window(value, path):
    _record(value, ("window_id", "generation", "start", "end"), path)
    out = _interval({k: value[k] for k in ("start", "end")}, path)
    out.update({k: _id(value[k], path + "." + k) for k in ("window_id", "generation")})
    return out


def _basis(value, path):
    _record(value, ("kind", "basis_ref"), path)
    return {"kind": _enum(value["kind"], {"ratified", "provisional", "unverified"}, path + ".kind"),
            "basis_ref": _id(value["basis_ref"], path + ".basis_ref")}


def _parameters(value, path):
    _record(value, ("comparator_version", "ratio", "absolute_limit", "parameter_generation", "basis"), path)
    ratio = _record(value["ratio"], ("numerator", "denominator"), path + ".ratio")
    p = _integer(ratio["numerator"], path + ".ratio.numerator")
    q = _integer(ratio["denominator"], path + ".ratio.denominator")
    if q == 0 or p > q:
        _bad("invalid-ratio", path + ".ratio")
    divisor = gcd(p, q)
    p, q = p // divisor, q // divisor
    limit = _integer(value["absolute_limit"], path + ".absolute_limit")
    basis = _basis(value["basis"], path + ".basis")
    ref = basis["basis_ref"]
    if ref in _SEEDS and (p, q, limit) != _SEEDS[ref]:
        _bad("conflicting-known-basis", path + ".basis")
    return {"comparator_version": _id(value["comparator_version"], path + ".comparator_version"),
            "ratio": {"numerator": p, "denominator": q}, "absolute_limit": limit,
            "parameter_generation": _id(value["parameter_generation"], path + ".parameter_generation"),
            "basis": basis,
            "basis_for_evaluator": "unverified" if basis["kind"] == "ratified" and ref not in _SEEDS else basis["kind"]}


def _validate(request):
    top = ("spec_version", "context", "approval_epoch", "views", "sets", "reason_links",
           "reason_coverage", "history", "quality", "b2", "b5", "calendar")
    _record(request, top, "request")
    _id(request["spec_version"], "spec_version")
    if request["spec_version"] != _SPEC:
        _bad("unsupported-spec", "spec_version")
    context = _context(request["context"], "context")
    root_epoch = _knowledge(request["approval_epoch"], _epoch, "approval_epoch")
    views = {}
    _record(request["views"], ("approval", "prior", "candidate"), "views")
    semantic = ("graph_ref", "ontology_ref", "criteria_ref", "content_ref", "source_generation")
    view_fields = ("view_id", "generation", "context", "observed_at", "window", "approval_epoch") + semantic
    for role in ("approval", "prior", "candidate"):
        path = "views." + role
        raw = _record(request["views"][role], view_fields, path)
        views[role] = {
            "view_id": _id(raw["view_id"], path + ".view_id"),
            "generation": _id(raw["generation"], path + ".generation"),
            "context": _bound_context(raw["context"], context, path + ".context"),
            "observed_at": _instant(raw["observed_at"], path + ".observed_at"),
            "window": _knowledge(raw["window"], _window, path + ".window"),
            "approval_epoch": _knowledge(raw["approval_epoch"], _epoch, path + ".approval_epoch"),
        }
        for field in semantic:
            views[role][field] = _knowledge(raw[field], _id, path + "." + field)
    epochs = [_value(root_epoch)] + [_value(v["approval_epoch"]) for v in views.values()]
    epoch_registry = {}
    windows = {}
    view_registry = {}
    for role, view in views.items():
        key = (view["view_id"], view["generation"])
        if key in view_registry and view_registry[key] != view:
            _bad("conflicting-view", "views")
        view_registry[key] = view
        window = _value(view["window"])
        if window is not None:
            key = (window["window_id"], window["generation"])
            pair = (window["start"], window["end"])
            if key in windows and windows[key] != pair:
                _bad("conflicting-window", "views.window")
            windows[key] = pair
    seen_epoch = _value(root_epoch)
    for epoch in epochs:
        if epoch is None:
            continue
        key = epoch["approval_id"]
        if key in epoch_registry and epoch_registry[key] != epoch["epoch_id"]:
            _bad("conflicting-epoch", "approval_epoch")
        epoch_registry[key] = epoch["epoch_id"]
        if seen_epoch is None:
            seen_epoch = epoch
        elif epoch != seen_epoch:
            _bad("epoch-mismatch", "approval_epoch")
    sets = {}
    _record(request["sets"], _ROLES, "sets")
    for role in _ROLES:
        path = "sets." + role
        raw = request["sets"][role]
        if type(raw) is not dict:
            _bad("expected-record", path)
        completeness = _enum(raw.get("completeness"), {"complete", "partial", "unknown"}, path + ".completeness")
        fields = ("completeness", "context", "reason") if completeness == "unknown" else ("completeness", "context", "generation", "members")
        _record(raw, fields, path)
        item = {"completeness": completeness, "context": _bound_context(raw["context"], context, path + ".context")}
        if completeness == "unknown":
            item["reason"] = _enum(raw["reason"], _UNKNOWN_REASONS, path + ".reason")
        else:
            item["generation"] = _id(raw["generation"], path + ".generation")
            if type(raw["members"]) is not list:
                _bad("expected-collection", path + ".members")
            item["members"] = tuple(sorted({_id(v, path + ".members", 64) for v in raw["members"]}))
            if role in _VIEW_ROLE and item["generation"] != views[_VIEW_ROLE[role]]["generation"]:
                _bad("stale-set-attachment", path + ".generation")
        sets[role] = item
    for role in ("B", "P", "E", "W"):
        if sets[role]["completeness"] == sets["H"]["completeness"] == "complete":
            if not set(sets[role]["members"]) <= set(sets["H"]["members"]):
                _bad(role + "-not-subset-H", "sets." + role)
    coverage = _record(request["reason_coverage"], ("B", "P", "C"), "reason_coverage")
    for role in _VIEW_ROLE:
        _enum(coverage[role], {"declared-complete", "declared-partial", "unknown"}, "reason_coverage." + role)
        if coverage[role] == "declared-complete" and sets[role]["completeness"] != "complete":
            _bad("contradictory-reason-coverage", "reason_coverage." + role)
    if type(request["reason_links"]) is not list:
        _bad("expected-collection", "reason_links")
    reasons = {role: {} for role in _VIEW_ROLE}
    reason_registry = {}
    for raw in request["reason_links"]:
        path = "reason_links"
        fields = ("role", "view_id", "generation", "context", "member_ref", "kind", "reason_ref", "source_ref", "origin_generation")
        _record(raw, fields, path)
        role = _enum(raw["role"], set(_VIEW_ROLE), path + ".role")
        view = views[_VIEW_ROLE[role]]
        _bound_context(raw["context"], context, path + ".context")
        for field in ("view_id", "generation", "reason_ref", "source_ref", "origin_generation"):
            _id(raw[field], path + "." + field)
        if raw["view_id"] != view["view_id"] or raw["generation"] != view["generation"]:
            _bad("reason-view-mismatch", path)
        member = _id(raw["member_ref"], path + ".member_ref", 64)
        kind = _enum(raw["kind"], {"membership", "declaration"}, path + ".kind")
        if member not in sets[role].get("members", ()):
            _bad("reason-member-mismatch", path)
        key = (kind, raw["reason_ref"])
        association = (member, raw["source_ref"], raw["origin_generation"])
        if key in reason_registry and reason_registry[key] != association:
            _bad("conflicting-reason-binding", path)
        reason_registry[key] = association
        # Attachment coordinates were validated above, and are not provenance.
        semantic_reason = (member, kind, raw["reason_ref"], raw["source_ref"], raw["origin_generation"])
        reasons[role].setdefault(member, set()).add(semantic_reason)
    for role in _VIEW_ROLE:
        if coverage[role] == "declared-complete" and set(reasons[role]) != set(sets[role]["members"]):
            _bad("incomplete-declared-reasons", "reason_coverage." + role)
    def history_validator(value, path):
        fields = ("mode", "completeness", "approval_epoch", "h_generation", "prior_generation", "history_basis_ref")
        _record(value, fields, path)
        out = {"mode": _id(value["mode"], path + ".mode"),
               "completeness": _enum(value["completeness"], {"complete", "partial", "unknown"}, path + ".completeness"),
               "approval_epoch": _knowledge(value["approval_epoch"], _epoch, path + ".approval_epoch")}
        for field in ("h_generation", "prior_generation", "history_basis_ref"):
            out[field] = _knowledge(value[field], _id, path + "." + field)
        epoch = _value(out["approval_epoch"])
        if epoch is not None:
            if epoch["approval_id"] in epoch_registry and epoch_registry[epoch["approval_id"]] != epoch["epoch_id"]:
                _bad("conflicting-epoch", path + ".approval_epoch")
            if seen_epoch is not None and epoch != seen_epoch:
                _bad("epoch-mismatch", path + ".approval_epoch")
        hgen = _value(out["h_generation"])
        if hgen is not None and "generation" in sets["H"] and hgen != sets["H"]["generation"]:
            _bad("history-generation-mismatch", path + ".h_generation")
        pgen = _value(out["prior_generation"])
        if pgen is not None and pgen != views["prior"]["generation"]:
            _bad("history-prior-mismatch", path + ".prior_generation")
        return out
    history = _knowledge(request["history"], history_validator, "history")
    quality = {}
    _record(request["quality"], ("freshness", "provenance", "sync"), "quality")
    judgments = {"freshness": {"acceptable", "stale", "unknown"},
                 "provenance": {"complete", "incomplete", "unknown"},
                 "sync": {"healthy", "degraded", "unknown"}}
    for field in judgments:
        def quality_validator(value, path):
            _record(value, ("judgment", "judgment_ref", "assessor_basis_ref", "assessed_at", "view_id", "generation"), path)
            out = {"judgment": _enum(value["judgment"], judgments[field], path + ".judgment"),
                   "assessed_at": _instant(value["assessed_at"], path + ".assessed_at")}
            for key in ("judgment_ref", "assessor_basis_ref", "view_id", "generation"):
                out[key] = _id(value[key], path + "." + key)
            if out["view_id"] != views["candidate"]["view_id"] or out["generation"] != views["candidate"]["generation"]:
                _bad("quality-view-mismatch", path)
            return out
        quality[field] = _knowledge(request["quality"][field], quality_validator, "quality." + field)
    parameters = {role: _knowledge(request[role], _parameters, role) for role in ("b2", "b5")}
    def calendar_validator(value, path):
        fields = ("calendar_ref", "calendar_generation", "basis", "completeness", "coverage", "evaluation_instant", "view_id", "generation", "applicability_version", "windows")
        _record(value, fields, path)
        out = {key: _id(value[key], path + "." + key) for key in ("calendar_ref", "calendar_generation", "view_id", "generation", "applicability_version")}
        out.update(basis=_basis(value["basis"], path + ".basis"),
                   completeness=_enum(value["completeness"], {"complete", "partial", "unknown"}, path + ".completeness"),
                   coverage=_interval(value["coverage"], path + ".coverage"),
                   evaluation_instant=_instant(value["evaluation_instant"], path + ".evaluation_instant"))
        candidate = views["candidate"]
        if out["view_id"] != candidate["view_id"] or out["generation"] != candidate["generation"] or out["evaluation_instant"] != candidate["observed_at"]:
            _bad("calendar-view-mismatch", path)
        if type(value["windows"]) is not list:
            _bad("expected-collection", path + ".windows")
        windows_by_id = {}
        for raw in value["windows"]:
            wp = path + ".windows"
            _record(raw, ("window_ref", "generation", "start", "end", "parameters"), wp)
            item = _interval({k: raw[k] for k in ("start", "end")}, wp)
            item.update({key: _id(raw[key], wp + "." + key) for key in ("window_ref", "generation")})
            item["parameters"] = _parameters(raw["parameters"], wp + ".parameters")
            if item["start"] < out["coverage"]["start"] or item["end"] > out["coverage"]["end"]:
                _bad("window-outside-coverage", wp)
            key = (item["window_ref"], item["generation"])
            if key in windows_by_id and windows_by_id[key] != item:
                _bad("conflicting-calendar-window", wp)
            windows_by_id[key] = item
        out["windows"] = [windows_by_id[key] for key in sorted(windows_by_id)]
        return out
    calendar = _knowledge(request["calendar"], calendar_validator, "calendar")
    return {"context": context, "approval_epoch": root_epoch, "views": views, "sets": sets,
            "reason_coverage": dict(coverage), "reasons": reasons, "history": history,
            "quality": quality, "calendar": calendar, **parameters}


def _known(value):
    return {"status": "known", "value": value}


def _ne(*reasons):
    return {"status": "not_evaluated", "reasons": tuple(sorted(set(reasons)))}


def _or(left, right):
    if any(x["status"] == "known" and x["value"] is True for x in (left, right)):
        return _known(True)
    if all(x["status"] == "known" and x["value"] is False for x in (left, right)):
        return _known(False)
    return _ne("unknown-or-component")


def _seed(ref, guard):
    p, q, absolute = _SEEDS[ref]
    return {"comparator_version": _COMPARATORS[guard],
            "ratio": {"numerator": p, "denominator": q},
            "absolute_limit": absolute, "parameter_generation": "registry-D048",
            "basis": {"kind": "ratified", "basis_ref": ref},
            "basis_for_evaluator": "ratified"}


def _direction(d, n, parameters):
    p, q = parameters["ratio"]["numerator"], parameters["ratio"]["denominator"]
    percentage = _ne("zero-denominator") if n == 0 else _known(d * q > n * p)
    absolute = _known(d > parameters["absolute_limit"])
    return {"delta_count": d, "baseline_count": n, "percentage_exceeds": percentage,
            "absolute_exceeds": absolute, "or_exceeds": _or(percentage, absolute)}


def _b2(parameters, added, removed, n):
    if parameters is None:
        return _ne("unknown-b2-parameters")
    if parameters["comparator_version"] != _COMPARATORS["b2"]:
        return _ne("unsupported-b2-comparator")
    if added is None:
        return _ne("incomplete-delta")
    return _known({"addition": _direction(len(added), n, parameters),
                   "removal": _direction(len(removed), n, parameters),
                   "parameters": parameters, "scope": "directional-arithmetic-only"})


def _calendar_selection(calendar):
    if calendar is None:
        return _ne("unknown-calendar")
    if calendar["applicability_version"] != "calendar-applicability-v1":
        return _ne("unsupported-calendar-applicability")
    if calendar["completeness"] != "complete":
        return _ne("incomplete-calendar")
    if calendar["basis"]["kind"] != "ratified":
        return _ne("unratified-calendar-applicability")
    instant = calendar["evaluation_instant"]
    if not calendar["coverage"]["start"] <= instant < calendar["coverage"]["end"]:
        return _ne("uncovered-calendar-instant")
    for window in calendar["windows"]:
        params = window["parameters"]
        if params["comparator_version"] != _COMPARATORS["b2"] or params["basis"] != {"kind": "ratified", "basis_ref": "D048-row20"}:
            return _ne("unsupported-calendar-window-rule")
    containing = [w for w in calendar["windows"] if w["start"] <= instant < w["end"]]
    if len(containing) > 1:
        return _ne("ambiguous-calendar-window")
    ref = "D048-row20" if containing else "D048-row6"
    return _known({"seed_ref": ref, "calendar_ref": calendar["calendar_ref"],
                   "calendar_generation": calendar["calendar_generation"],
                   "qualification": "caller-declared-applicability-not-authenticated"})


def _history_binding(data):
    history = _value(data["history"])
    if history is None:
        return _ne("unknown-history")
    if history["mode"] != _HISTORY:
        return _ne("unsupported-history")
    if history["completeness"] != "complete":
        return _ne("incomplete-history")
    root = _value(data["approval_epoch"])
    epochs = [_value(v["approval_epoch"]) for v in data["views"].values()]
    epochs.append(_value(history["approval_epoch"]))
    if root is None or any(e is None for e in epochs):
        return _ne("unknown-history-epoch-binding")
    if any(e != root for e in epochs):
        return _ne("history-epoch-not-bound")
    for field in ("h_generation", "prior_generation", "history_basis_ref"):
        if _value(history[field]) is None:
            return _ne("unknown-history-generation-or-basis")
    h_generation = data["sets"]["H"].get("generation")
    if h_generation is None:
        return _ne("unknown-accounting-generation")
    if data["sets"]["H"]["completeness"] != "complete":
        return _ne("incomplete-accounting-history")
    return _known({"mode": _HISTORY, "approval_epoch": root,
                   "h_generation": h_generation,
                   "prior_generation": _value(history["prior_generation"]),
                   "history_basis_ref": _value(history["history_basis_ref"]),
                   "qualification": "declared-complete-history-not-authenticated"})


def _compare(left, right):
    lvalue, rvalue = _value(left), _value(right)
    if lvalue is None or rvalue is None:
        return _ne("unknown-comparison-operand")
    return _known(lvalue == rvalue)


def _reasons_in(value):
    result = set()
    t = type(value)
    if t is dict:
        if value.get("status") == "not_evaluated":
            result.update(value["reasons"])
        for child in value.values():
            result.update(_reasons_in(child))
    elif t is tuple or t is list:
        for child in value:
            result.update(_reasons_in(child))
    return result


def _calculate(data):
    sets, views = data["sets"], data["views"]
    complete = {role: item["completeness"] == "complete" for role, item in sets.items()}
    supplied = {role: set(item["members"]) if "members" in item else None for role, item in sets.items()}
    cardinalities = {}
    set_binding = {}
    for role, item in sets.items():
        if complete[role]:
            cardinalities[role] = _known(len(supplied[role]))
        elif item["completeness"] == "partial":
            cardinalities[role] = {"status": "partial", "supplied_count": len(supplied[role])}
        else:
            cardinalities[role] = _ne("unknown-set")
        binding = {key: value for key, value in item.items() if key != "members"}
        if role in _VIEW_ROLE:
            view = views[_VIEW_ROLE[role]]
            binding.update(view_id=view["view_id"], view_generation=view["generation"])
        set_binding[role] = binding
    added = removed = None
    n = None
    if complete["P"] and complete["C"]:
        added = supplied["C"] - supplied["P"]
        removed = supplied["P"] - supplied["C"]
        n = len(supplied["P"])
        delta = _known({"additions": tuple(sorted(added)),
                        "proposed_removals": tuple(sorted(removed)),
                        "retained": tuple(sorted(supplied["P"] & supplied["C"])),
                        "gross": len(added) + len(removed), "net": len(added) - len(removed),
                        "scope": "declared-complete-proposal-only"})
    elif supplied["P"] is not None and supplied["C"] is not None:
        delta = {"status": "partial", "scope": "supplied-collection-difference-only",
                 "supplied_additions": tuple(sorted(supplied["C"] - supplied["P"])),
                 "supplied_omissions": tuple(sorted(supplied["P"] - supplied["C"]))}
    else:
        delta = _ne("unknown-delta-input")
    provenance = _ne("unknown-provenance-universe")
    if supplied["P"] is not None and supplied["C"] is not None:
        changes = {}
        for member in sorted(supplied["P"] & supplied["C"]):
            if data["reason_coverage"]["P"] == data["reason_coverage"]["C"] == "declared-complete":
                left = data["reasons"]["P"][member]
                right = data["reasons"]["C"][member]
                changes[member] = _known("equal" if left == right else "different")
            else:
                changes[member] = _ne("incomplete-provenance-coverage")
        provenance = {"status": "known" if complete["P"] and complete["C"] else "partial",
                      "scope": "supplied-common-members", "members": changes}
    comparisons = {}
    for field, name in (("graph_ref", "graph_same"), ("ontology_ref", "ontology_same"),
                        ("criteria_ref", "criteria_same"), ("content_ref", "content_same"),
                        ("window", "window_same"), ("approval_epoch", "approval_epoch_same")):
        comparisons[name] = _compare(views["approval"][field], views["candidate"][field])
    selection = _calendar_selection(_value(data["calendar"]))
    seeds = {ref: _b2(_seed(ref, "b2"), added, removed, n) for ref in ("D048-row6", "D048-row20")}
    applicable = _ne("unknown-b2-applicability")
    if selection["status"] == "known":
        applicable = seeds[selection["value"]["seed_ref"]]
    history = _history_binding(data)
    b5 = _ne("incomplete-envelope-input")
    params = _value(data["b5"])
    if params is None:
        b5 = _ne("unknown-b5-parameters")
    elif params["comparator_version"] != _COMPARATORS["b5"]:
        b5 = _ne("unsupported-b5-comparator")
    elif not all(complete[r] for r in ("B", "P", "C", "H")):
        b5 = _ne("incomplete-envelope-input")
    elif history["status"] != "known":
        b5 = _ne("unknown-envelope-history")
    else:
        cumulative = supplied["H"] | added
        baseline = len(supplied["B"])
        growth = len(cumulative) - baseline
        p, q = params["ratio"]["numerator"], params["ratio"]["denominator"]
        percentage = _ne("zero-denominator") if baseline == 0 else _known(growth * q <= baseline * p)
        absolute = _known(growth <= params["absolute_limit"])
        b5 = _known({"cumulative_count": len(cumulative), "growth": growth,
                     "baseline_count": baseline, "percentage_within": percentage,
                     "absolute_within": absolute, "or_within": _or(percentage, absolute),
                     "parameters": params, "history": history,
                     "qualification": "envelope-arithmetic-only-not-contact-permission"})
    contacts = {}
    for role, field in (("E", "endpoint_suppressed_additions"), ("W", "withdrawn_additions")):
        contacts[field] = _known(tuple(sorted(added & supplied[role]))) if added is not None and complete[role] else _ne("incomplete-contact-qualifier")
    policy_reasons = ["operational-denominator-not-settled", "mixed-direction-policy-not-settled"]
    if n == 0:
        policy_reasons.append("zero-baseline-policy-not-settled")
    result = {
        "binding": {"spec_version": _SPEC, "context": data["context"],
                    "views": views, "approval_epoch": data["approval_epoch"],
                    "sets": set_binding, "history": data["history"],
                    "guard_parameters": {"b2": data["b2"], "b5": data["b5"]},
                    "calendar": data["calendar"],
                    "qualification": "declared-inputs-unverified-currentness"},
        "cardinalities": cardinalities, "delta": delta,
        "provenance_changes": provenance, "version_comparisons": comparisons,
        "quality_declarations": {"judgments": data["quality"], "qualification": "caller-declared-not-independently-verified"},
        "calendar_selection": selection, "b2_seed_diagnostics": seeds,
        "b2_supplied_diagnostics": _b2(_value(data["b2"]), added, removed, n),
        "b2_applicable_directional": applicable, "b2_full_policy": _ne(*policy_reasons),
        "history_binding": history, "b5_diagnostic": b5, "contact_qualifiers": contacts,
    }
    limitations = _reasons_in(result)
    limitations.update(("not_authorization", "not_durable_evidence", "not_currentness_proof"))
    for role, item in sets.items():
        if item["completeness"] != "complete":
            limitations.add("set-" + role + "-" + item["completeness"])
    for field, good in (("freshness", "acceptable"), ("provenance", "complete"), ("sync", "healthy")):
        quality = _value(data["quality"][field])
        if quality is None or quality["judgment"] == "unknown":
            limitations.add("quality-" + field + "-unknown")
        elif quality["judgment"] != good:
            limitations.add("quality-" + field + "-adverse")
    for guard in ("b2", "b5"):
        params = _value(data[guard])
        if params is not None and params["basis_for_evaluator"] != "ratified":
            limitations.add(guard + "-" + params["basis_for_evaluator"] + "-basis")
    result["limitations"] = tuple(sorted(limitations))
    return Diagnostic(result)


def evaluate(request: dict) -> Diagnostic:
    """Evaluate a stable, primitive, explicitly declared in-memory input view.

    No returned field establishes authority, live consistency, a complete B2
    policy, application of a removal, or eligibility to contact a member.
    Validation failures contain only fixed codes and schema paths.
    """
    try:
        owned = _copy(request)
    except RuntimeError:
        # A concurrently mutated caller collection violates the input contract.
        raise DiagnosticError("unstable-input-snapshot", "request") from None
    return _calculate(_validate(owned))
