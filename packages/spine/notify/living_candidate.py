"""Ephemeral, fictional engineering acquisition of a living audience candidate.

There is deliberately no product caller. Production purpose/access-audit custody
is unresolved; absence of wiring is not an authorization mechanism. The owner
must supply an exclusively owned connection. Nothing here seals an assessment,
writes an event, reconstructs history, or decides B2/B5. The result describes
one repeatable-read observation, with no currentness claim after completion.

2026-10-01 (RA-1), a dated line; the words above are kept: the first
sentence is no longer true. Its one product caller is
`notify/living_audience.py`, the living-audience comparison in the worker's
last-inch organ, which reads a candidate on a FICTIONAL campus only (the
enclosure, `spine.tenants.synthetic`) until §10's access logging is ON — the
hand's reading of the plan's F-1 (door 4651's C1 fallback), reversible by the
founder's word. The purpose/access-audit custody for a real campus stays
unresolved, and the enclosure is what holds that line, not an absence of
wiring.
"""
from collections.abc import Mapping, Sequence
from dataclasses import fields
from datetime import datetime, timedelta, timezone
from types import MappingProxyType
from uuid import UUID, uuid4

from psycopg import Error as DatabaseError
from psycopg.pq import TransactionStatus

from packages.spine.criteria.expand import Expansion, Reached, expand
from packages.spine.criteria.people import (
    Audience, Person, Recipient, assert_active_card, dedupe, dedupe_recipients, resolve_people,
    union_declared_dependencies,
)
from packages.spine.reasons import has_visible_character
from packages.spine.tenancy import assert_session_tenant


class CandidateUnavailable(ValueError):
    """Fixed code and schema field only; source exception chains are discarded."""

    def __init__(self, code, field=None):
        self.code, self.field = code, field
        super().__init__(code if field is None else code + ": " + field)


class _Refusal(Exception):
    def __init__(self, code, field=None):
        self.code, self.field = code, field


class _Opaque:
    __slots__ = ()

    def __repr__(self):
        return "<confidential living candidate>"

    __str__ = __repr__

    def __setattr__(self, name, value):
        raise TypeError("confidential candidate is immutable")

    def __delattr__(self, name):
        raise TypeError("confidential candidate is immutable")

    def __reduce_ex__(self, protocol):
        raise TypeError("confidential candidate cannot be serialized")


class _CandidateMap(_Opaque, Mapping):
    __slots__ = ("_items",)

    def __init__(self, values):
        object.__setattr__(self, "_items", MappingProxyType(
            {key: _freeze(value) for key, value in values.items()}))

    def __getitem__(self, key):
        if type(key) is not str or key not in self._items:
            raise KeyError("candidate field unavailable")
        return self._items[key]

    def __iter__(self):
        return iter(self._items)

    def __len__(self):
        return len(self._items)


class _CandidateSequence(_Opaque, Sequence):
    __slots__ = ("_items",)

    def __init__(self, values):
        object.__setattr__(self, "_items", tuple(_freeze(v) for v in values))

    def __getitem__(self, index):
        if type(index) is slice:
            if any(v is not None and type(v) is not int
                   for v in (index.start, index.stop, index.step)):
                raise TypeError("candidate index unavailable")
            return _CandidateSequence(self._items[index])
        if type(index) is not int:
            raise TypeError("candidate index unavailable")
        return self._items[index]

    def __len__(self):
        return len(self._items)


def _freeze(value):
    if type(value) is dict:
        return _CandidateMap(value)
    if type(value) in (list, tuple):
        return _CandidateSequence(value)
    if type(value) in (str, int, bool, datetime, type(None)):
        return value
    if type(value) in (_CandidateMap, _CandidateSequence):
        return value  # slices retain already frozen nested values
    raise _Refusal("computation-unavailable")


def _uuid(value):
    if type(value) is not str:
        raise ValueError("identifier unavailable")
    return str(UUID(value))


def _clock(value):
    if (type(value) is not datetime or value.tzinfo is None
            or value.utcoffset() is None):
        raise ValueError("clock unavailable")
    return value.astimezone(timezone.utc)


def _inputs(values):
    result = {}
    for field, value in values.items():
        try:
            if field in ("tenant_id", "card_id", "notice_id"):
                result[field] = _uuid(value)
            elif field == "seeds":
                if type(value) not in (list, tuple):
                    raise ValueError()
                if not value:
                    raise _Refusal("empty-seeds")
                result[field] = tuple(value)
                if any(type(v) is not str or not has_visible_character(v)
                       for v in result[field]):
                    raise ValueError()
            elif field in ("window_start", "window_end", "evaluation_at"):
                result[field] = _clock(value)
            elif field == "depth_bound":
                if type(value) is not int or value < 0:
                    raise ValueError()
                result[field] = value
            elif field == "freshness_threshold":
                if type(value) is not timedelta or value <= timedelta(0):
                    raise ValueError()
                result[field] = value
        except _Refusal:
            raise
        except Exception:
            raise _Refusal("invalid-input", field)
    if result["window_end"] <= result["window_start"]:
        raise _Refusal("invalid-input", "window_end")
    return result


def _context(cur, args):
    tenant, card, notice = (args[k] for k in ("tenant_id", "card_id", "notice_id"))
    # This actual table read establishes the context view; every later query
    # shares its owned transaction. Approval artifacts are card-scoped, so the
    # notice's ordinary audience slot is checked through its actual table.
    cur.execute(
        "SELECT n.audience_idx, n.approval_id, a.artifact, c.base "
        "FROM spine.notices n "
        "JOIN spine.cards c ON c.tenant_id=n.tenant_id AND c.card_id=n.card_id "
        "JOIN spine.audiences u ON u.tenant_id=n.tenant_id AND u.card_id=n.card_id "
        "AND u.audience_idx=n.audience_idx "
        "JOIN spine.approvals a ON a.tenant_id=n.tenant_id "
        "AND a.approval_id=n.approval_id AND a.card_id=n.card_id "
        "WHERE n.tenant_id=%s AND n.card_id=%s AND n.notice_id=%s "
        "AND n.state='notice_active' AND n.harm_correction=false",
        (tenant, card, notice))
    row = cur.fetchone()
    if row is None:
        raise _Refusal("context-unavailable")
    slot, approval, artifact, base = row
    if type(slot) is not int or slot < 0 or type(artifact) is not dict:
        raise _Refusal("context-unavailable")
    snapshot = _uuid(artifact.get("snapshot_id"))
    assert_active_card(cur, tenant, card)
    cur.execute(
        "SELECT s.criteria_version, s.graph_release_ref, g.ontology_release "
        "FROM spine.impact_snapshots s "
        "JOIN spine.graph_releases g ON g.tenant_id=s.tenant_id "
        "AND g.release_id=s.graph_release_ref "
        "WHERE s.tenant_id=%s AND s.card_id=%s AND s.snapshot_id=%s "
        "AND s.harm_correction=false "
        "AND EXISTS (SELECT 1 FROM spine.ontology_types o "
        "WHERE o.release_id=g.ontology_release)", (tenant, card, snapshot))
    pinned = cur.fetchone()
    if pinned is None or any(type(v) is not str or not v for v in (*pinned, base)):
        raise _Refusal("context-unavailable")
    criteria, graph, ontology = pinned
    return ({"tenant_id": tenant, "card_id": card, "notice_id": notice,
             "approval_id": str(UUID(str(approval))), "signed_snapshot_id": snapshot,
             "audience_idx": slot, "card_base": base,
             "notice_state": "notice_active", "lineage": "ordinary"},
            {"criteria_label": criteria, "graph_release_ref": graph,
             "ontology_release_ref": ontology})


def _require(condition):
    if not condition:
        raise _Refusal("computation-unavailable")


def _record(value, cls, names):
    expected = set(names.split())
    _require(type(value) is cls and {f.name for f in fields(value)} == expected
             and set(vars(value)) == expected)


def _strings(values):
    _require(type(values) is tuple and all(type(v) is str for v in values))
    return values


def _tuples(values, length):
    _require(type(values) is tuple)
    for row in values:
        _strings(row)
        _require(len(row) == length)
    return values


def _thresholds(value, depth):
    t_value = type(value)
    if t_value is MappingProxyType:
        try:
            raw = value.copy()
        except Exception:
            raise _Refusal("computation-unavailable") from None
        _require(type(raw) is dict)
    elif t_value is dict:
        raw = value
    else:
        raise _Refusal("computation-unavailable")
    _require(all(type(k) is str for k in raw)
             and set(raw) == {"depth_bound", "doubt_expansion"})
    depth_val = raw["depth_bound"]
    _require(type(depth_val) is int and depth_val == depth)
    margin_obj = raw["doubt_expansion"]
    t_margin = type(margin_obj)
    if t_margin is MappingProxyType:
        try:
            margin = margin_obj.copy()
        except Exception:
            raise _Refusal("computation-unavailable") from None
        _require(type(margin) is dict)
    elif t_margin is dict:
        margin = margin_obj
    else:
        raise _Refusal("computation-unavailable")
    _require(all(type(k) is str for k in margin)
             and set(margin) == {"doubt", "relations"}
             and margin["doubt"] is False and margin["relations"] is None)


_BASELINE_KEYS = ("approval_id", "signed_snapshot_id", "signed", "members", "withdrawn")
_EXPANSION_FIELDS = (
    "reached truncated_at_depth unfollowed rules_applied rules_considered "
    "unknown_seeds included_without_named_relation release_id ontology_release thresholds")
_AUDIENCE_FIELDS = (
    "recipients coverage_gap stale_sources freshness_threshold_seconds "
    "entities_without_people possible_ref_case_mismatch possible_member_ref_case_mismatch "
    "people entities_whose_declarations_were_all_revoked "
    "entities_whose_people_were_all_excluded truncated_at_depth unfollowed unknown_seeds "
    "included_without_named_relation tenant_id card_id release_id ontology_release "
    "rules_applied thresholds")
_REASON_FIELDS = (
    "member_ref entity_ref entity_path relation source as_of stale high_need "
    "declared under_doubt membership_ref")
_PERSON_FLAGS = ("high_need", "under_doubt", "stale", "declared", "corroborated_by_one_reason")
_WARNING_STRINGS = (
    "stale_sources", "entities_without_people", "possible_ref_case_mismatch",
    "possible_member_ref_case_mismatch", "entities_whose_declarations_were_all_revoked",
    "entities_whose_people_were_all_excluded", "unfollowed", "unknown_seeds",
    "included_without_named_relation")


def _expansion(value, signed, depth):
    _record(value, Expansion, _EXPANSION_FIELDS)
    _thresholds(value.thresholds, depth)
    _require(value.release_id == signed["graph_release_ref"]
             and value.ontology_release == signed["ontology_release_ref"])
    _require(type(value.truncated_at_depth) is bool and type(value.reached) is tuple)
    _tuples(value.rules_applied, 2)
    _tuples(value.rules_considered, 2)
    for field in ("unfollowed", "unknown_seeds", "included_without_named_relation"):
        _strings(getattr(value, field))
    nodes = set()
    for step in value.reached:
        _record(step, Reached, "node depth path under_doubt")
        _require(type(step.node) is str and step.node not in nodes
                 and type(step.depth) is int and 0 <= step.depth <= depth
                 and type(step.under_doubt) is bool)
        _tuples(step.path, 3)
        _require(len(step.path) == step.depth)
        nodes.add(step.node)
    if not value.reached:
        raise _Refusal("no-reached-entity")


def _audience(value, args, expansion):
    _record(value, Audience, _AUDIENCE_FIELDS)
    _thresholds(value.thresholds, args["depth_bound"])
    _require((value.tenant_id, value.card_id, value.release_id, value.ontology_release) ==
             (args["tenant_id"], args["card_id"], expansion.release_id, expansion.ontology_release))
    _require(value.rules_applied == expansion.rules_applied)
    _tuples(value.rules_applied, 2)
    _require(type(value.freshness_threshold_seconds) is int
             and type(value.recipients) is tuple and type(value.coverage_gap) is tuple
             and type(value.truncated_at_depth) is bool)
    for field in _WARNING_STRINGS:
        _strings(getattr(value, field))
    for field in ("truncated_at_depth", "unfollowed", "unknown_seeds", "included_without_named_relation"):
        _require(getattr(value, field) == getattr(expansion, field))
    for gap in value.coverage_gap:
        _require(type(gap) is tuple and len(gap) == 2 and type(gap[0]) is str)
        if gap[1] is not None:
            _clock(gap[1])
    for reason in value.recipients:
        _reason(reason, expansion)


def _reason(reason, expansion):
    _record(reason, Recipient, _REASON_FIELDS)
    _require(all(type(getattr(reason, k)) is str
                 for k in ("member_ref", "entity_ref", "relation", "source")))
    _require(has_visible_character(reason.member_ref))
    for flag in ("stale", "high_need", "declared", "under_doubt"):
        _require(type(getattr(reason, flag)) is bool)
    _tuples(reason.entity_path, 3)
    _require(any(r.node == reason.entity_ref and r.path == reason.entity_path
                 and r.under_doubt == reason.under_doubt for r in expansion.reached))
    return {"origin_kind": "declaration" if reason.declared else "membership",
            "origin_ref": _uuid(reason.membership_ref), "entity_ref": reason.entity_ref,
            "relation": reason.relation, "source": reason.source,
            "as_of": _clock(reason.as_of), "entity_path": reason.entity_path,
            **{k: getattr(reason, k) for k in ("stale", "high_need", "declared", "under_doubt")}}


def _unchanged_fields(before, after, allowed):
    # These are the primitive's declared transformations, not a second engine.
    # Unknown fields have already been refused by the closed record validator.
    for field in fields(before):
        if field.name not in allowed:
            _require(getattr(after, field.name) == getattr(before, field.name))


def _union_conserves(before, after):
    """Declaration union adds reasons; it cannot erase prior observations."""
    _unchanged_fields(before, after, {
        "recipients", "people", "possible_ref_case_mismatch",
        "entities_whose_declarations_were_all_revoked"})
    _require(before.people is None and after.people is None)
    _require(all(not r.declared for r in before.recipients))
    boundary = len(before.recipients)
    _require(after.recipients[:boundary] == before.recipients)
    _require(all(r.declared for r in after.recipients[boundary:]))
    # The declaration-side skew can add warnings; existing ones must survive.
    _require(set(before.possible_ref_case_mismatch) <= set(after.possible_ref_case_mismatch))


def _dedupe_conserves(before, after):
    """Check summaries using the existing pure aggregator, without new rules.

    This detects contradictory returns at the orchestration boundary. It does
    not independently prove the aggregator or defend against privileged code
    replacing both the computation and its validator.
    """
    _unchanged_fields(before, after, {"people", "possible_member_ref_case_mismatch"})
    _require(type(after.people) is tuple)
    _require(after.people == dedupe_recipients(before.recipients))
    # Match the existing warning's meaning without folding any actual identity.
    groups = {}
    for person in after.people:
        groups.setdefault(person.member_ref.lower(), set()).add(person.member_ref)
    expected = tuple(sorted(ref for refs in groups.values() if len(refs) > 1 for ref in refs))
    _require(after.possible_member_ref_case_mismatch == expected)


def _baseline(value, context):
    """The approved baseline a trusted reader returned, checked exactly
    (the RA-1 cure's interface addendum): five keys, canonical identifiers
    equal to the context, sorted unique visible references, members within
    signed and withdrawn exactly signed less members."""
    _require(type(value) is dict and set(value) == set(_BASELINE_KEYS))
    for key in ("approval_id", "signed_snapshot_id"):
        _require(type(value[key]) is str and _uuid(value[key]) == value[key] == context[key])
    for key in ("signed", "members", "withdrawn"):
        refs = value[key]
        _require(type(refs) is tuple
                 and all(type(r) is str and has_visible_character(r) for r in refs)
                 and list(refs) == sorted(set(refs)))
    signed, members = set(value["signed"]), set(value["members"])
    _require(members <= signed and set(value["withdrawn"]) == signed - members)
    return {key: value[key] for key in _BASELINE_KEYS}


def _result(args, context, signed, expansion, audience, baseline=None):
    _require(type(audience.people) is tuple)
    people, identities = [], []
    for person in audience.people:
        _record(person, Person, "member_ref reasons " + " ".join(_PERSON_FLAGS))
        _require(type(person.member_ref) is str and has_visible_character(person.member_ref)
                 and all(type(getattr(person, k)) is bool for k in _PERSON_FLAGS)
                 and type(person.reasons) is tuple and bool(person.reasons))
        expected = tuple(r for r in audience.recipients if r.member_ref == person.member_ref)
        _require(person.reasons == expected)
        identities.append(person.member_ref)
        people.append({"member_ref": person.member_ref,
                       **{k: getattr(person, k) for k in _PERSON_FLAGS},
                       "reasons": [_reason(r, expansion) for r in person.reasons]})
    _require(identities == sorted({r.member_ref for r in audience.recipients}))
    duration = args["freshness_threshold"]
    consumed = {k: args[k] for k in ("seeds", "window_start", "window_end", "evaluation_at", "depth_bound")}
    consumed["freshness_microseconds"] = (
        (duration.days * 86400 + duration.seconds) * 1000000 + duration.microseconds)
    warnings = {k: getattr(audience, k) for k in _WARNING_STRINGS}
    warnings.update(truncated_at_depth=audience.truncated_at_depth,
                    coverage_gap=tuple((k, None if t is None else _clock(t))
                                       for k, t in audience.coverage_gap))
    result = {
        "spec_version": "living-candidate-observation-v1", "context": context,
        "signed_context": signed, "consumed_inputs": consumed,
        "execution": {"pipeline_version": "living-candidate-certain-v1",
                      "primitives": ("expand", "resolve_people", "union_declared_dependencies", "dedupe"),
                      "graph_release_ref": expansion.release_id,
                      "ontology_release_ref": expansion.ontology_release,
                      "doubt": False, "doubt_relations": None,
                      "rules_applied": expansion.rules_applied,
                      "rules_considered": expansion.rules_considered,
                      "engine_reported_freshness_seconds": audience.freshness_threshold_seconds},
        "capture": {"receipt_id": str(uuid4()), "visibility": "repeatable-read-observation",
                    "completion": "acknowledged", "current_at_return": "unknown"},
        "reached": [{"node": r.node, "depth": r.depth, "path": r.path,
                     "under_doubt": r.under_doubt} for r in expansion.reached],
        "people": people, "observed_count": len(people), "warnings": warnings,
        "limits": {"candidate_scope": "partial-certain-edge-observation",
                   "source_generation": "unknown", "source_batch_completeness": "unknown",
                   "input_ratification_continuity": "unknown",
                   "signed_to_executed_criteria_continuity": "unknown",
                   "live_purpose_audit_custody": "unresolved",
                   "B": "unprovided", "P": "unsupported_history", "H": "unsupported_history",
                   "E": "unprovided", "W": "unprovided", "b2": "unevaluated", "b5": "unevaluated"}}
    if baseline is not None:
        # The B label claims only the withdrawal-filtered approved membership
        # read in this same snapshot, not policy or fresh-at-commit authority.
        result["spec_version"] = "living-candidate-observation-v2"
        result["limits"]["B"] = "provided-approved-members-same-snapshot"
        result["approved_baseline"] = baseline
    return _freeze(result)


def _defaults(conn):
    return conn.autocommit, conn.isolation_level, conn.read_only, conn.deferrable


def _close_owned(conn):
    try:
        conn.close()
    except BaseException:
        pass  # local quarantine attempt is not evidence of the server's end


def _cleanup(conn, completing, defaults):
    if completing:
        _close_owned(conn)
        return "completion-uncertain"
    try:
        status = conn.info.transaction_status
        if conn.closed or status in (TransactionStatus.UNKNOWN, TransactionStatus.ACTIVE):
            raise ValueError()
        if status in (TransactionStatus.INTRANS, TransactionStatus.INERROR):
            conn.execute("ROLLBACK")
        if conn.info.transaction_status != TransactionStatus.IDLE or _defaults(conn) != defaults:
            raise ValueError()
        return None
    except BaseException:
        _close_owned(conn)
        return "connection-unusable"


def acquire_candidate(conn, *, tenant_id, card_id, notice_id, seeds,
                      window_start, window_end, evaluation_at, depth_bound,
                      freshness_threshold, approved_baseline_reader=None):
    """Read once on an exclusively owned live idle autocommit connection.

    `approved_baseline_reader`, when given, is called once as
    `reader(cur, context=<frozen context>)` inside this transaction
    (repeatable-read, read-only), after the context and before expansion, so
    the approved baseline and the candidate share one snapshot (RA1-F1). Any
    exception or invalid return becomes `approved-baseline-unavailable`.

    Explicit scalar access to the returned object is sensitive. Its redacted
    representation is not protection against introspection or deliberate export.
    """
    failure = None
    try:
        args = _inputs(dict(tenant_id=tenant_id, card_id=card_id, notice_id=notice_id,
                            seeds=seeds, window_start=window_start, window_end=window_end,
                            evaluation_at=evaluation_at, depth_bound=depth_bound,
                            freshness_threshold=freshness_threshold))
    except _Refusal as exc:
        failure = (exc.code, exc.field)
    # Raising outside the exception handler removes both cause and context.
    if failure is None and approved_baseline_reader is not None \
            and not callable(approved_baseline_reader):
        failure = ("invalid-input", "approved_baseline_reader")
    if failure is not None:
        raise CandidateUnavailable(*failure)
    try:
        if conn.closed or conn.info.transaction_status == TransactionStatus.UNKNOWN:
            failure = ("connection-unusable", None)
        elif not conn.autocommit or conn.info.transaction_status != TransactionStatus.IDLE:
            failure = ("connection-precondition", None)
        else:
            defaults = _defaults(conn)
    except Exception:
        failure = ("connection-unusable", None)
    if failure is not None:
        raise CandidateUnavailable(*failure)

    phase, completing, cancelled = "setup", False, False
    candidate = None
    try:
        conn.execute("BEGIN")
        conn.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
        with conn.cursor() as cur:
            phase = "tenant"
            assert_session_tenant(cur, args["tenant_id"])
            phase = "context"
            context, signed = _context(cur, args)
            baseline = None
            if approved_baseline_reader is not None:
                phase = "baseline"
                try:
                    baseline = _baseline(
                        approved_baseline_reader(cur, context=_freeze(context)), context)
                except Exception:
                    # The reader's code, text and values never travel.
                    raise _Refusal("approved-baseline-unavailable") from None
            phase = "computation"
            expansion = expand(cur, tenant_id=args["tenant_id"],
                               release_id=signed["graph_release_ref"],
                               ontology_release=signed["ontology_release_ref"],
                               seeds=args["seeds"], max_depth=args["depth_bound"],
                               doubt=False, doubt_relations=None)
            _expansion(expansion, signed, args["depth_bound"])
            audience = resolve_people(cur, tenant_id=args["tenant_id"], card_id=args["card_id"],
                                      expansion=expansion, window_start=args["window_start"],
                                      window_end=args["window_end"], now=args["evaluation_at"],
                                      freshness_threshold=args["freshness_threshold"])
            _audience(audience, args, expansion)
            membership_audience = audience
            audience = union_declared_dependencies(
                cur, tenant_id=args["tenant_id"], card_id=args["card_id"], expansion=expansion,
                audience=audience, ontology_release=signed["ontology_release_ref"])
            _audience(audience, args, expansion)
            _union_conserves(membership_audience, audience)
            reason_audience = audience
            audience = dedupe(audience)
            _audience(audience, args, expansion)
            _dedupe_conserves(reason_audience, audience)
            candidate = _result(args, context, signed, expansion, audience, baseline)
        completing = True
        conn.execute("COMMIT")
        if conn.info.transaction_status != TransactionStatus.IDLE or _defaults(conn) != defaults:
            raise _Refusal("completion-uncertain")
    except BaseException as exc:
        candidate = None
        cancelled = not isinstance(exc, Exception)
        if isinstance(exc, _Refusal):
            failure = (exc.code, exc.field)
        elif isinstance(exc, DatabaseError):
            failure = ("acquisition-failed", None)
        else:
            failure = ({"tenant": "tenant-context-unavailable", "context": "context-unavailable",
                        "computation": "computation-unavailable"}.get(phase, "acquisition-failed"), None)
    if failure is not None:
        cleanup = _cleanup(conn, completing, defaults)
        if cleanup is not None:
            failure = (cleanup, None)
        if cancelled:
            raise KeyboardInterrupt("candidate acquisition cancelled")
        raise CandidateUnavailable(*failure)
    return candidate
