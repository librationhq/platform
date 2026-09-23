"""Keyed ratification bindings, not permission, confirmation or commit evidence.

The caller supplies the existing review key and actual locked/reconstructed
state. No key lookup, expiry, storage, SQL, authority or UI policy lives here.
The authenticated envelope is readable metadata, NOT encryption. Keep it out
of URLs/logs; proposal and private state are represented only by commitments.
"""
import base64
import binascii
from dataclasses import dataclass
import hashlib
import hmac
import json
import math
from uuid import UUID, uuid4


_DOMAINS = {name: f"libration/ratification/{name}/v1\0".encode("ascii")
            for name in ("proposal", "review", "record", "operation-envelope")}
_FORMAT = "ratification-operation/v1"
_ACTION = "operator_ratify"
# Four UUIDs, three 64-hex commitments and fixed metadata fit well below this
# even with JSON escaping of the existing operator handle (0092: ASCII 1..64).
# This generous wire/parser bound is not a new handle or review-state policy.
_MAX_ENVELOPE_CHARS = 4096
_LITERALS = ("claim.ratified", "claim.reratified")
_FIELDS = frozenset(("format", "operation_id", "tenant_id", "card_id", "action",
    "operator_id", "actor_ref", "literal", "proposal_commitment",
    "review_commitment", "record_commitment"))
_PAYLOAD_FIELDS = frozenset(("issue_class", "entities", "urgency",
                            "safety_adjacent", "ratification_reason"))


class BindingRefused(ValueError):
    """Internal flat refusal; not approved product copy or an effects claim."""


def _refuse():
    raise BindingRefused("Ratification binding refused.") from None


def _uuid(value):
    if type(value) is not UUID:
        _refuse()
    return str(value)


def _key(value):
    # Same existing nonempty-byte key rule; no new seating/strength policy.
    if type(value) is not bytes or not value:
        _refuse()
    return value


@dataclass(frozen=True, repr=False)
class Context:
    tenant_id: UUID
    card_id: UUID
    operator_id: UUID
    actor_ref: str

    def __post_init__(self):
        for value in (self.tenant_id, self.card_id, self.operator_id):
            _uuid(value)
        if type(self.actor_ref) is not str:
            _refuse()


@dataclass(frozen=True, repr=False)
class Proposal:
    issue_class: str
    entity_ref: str
    urgency: str
    safety_adjacent: bool
    reason: str

    def __post_init__(self):
        if (any(type(value) is not str for value in
                (self.issue_class, self.entity_ref, self.urgency, self.reason))
                or type(self.safety_adjacent) is not bool):
            _refuse()


@dataclass(frozen=True, repr=False)
class OperationBinding:
    operation_id: UUID
    tenant_id: UUID
    card_id: UUID
    operator_id: UUID
    actor_ref: str
    literal: str
    proposal_commitment: str
    review_commitment: str
    record_commitment: str


def _json(value):
    """Copy exact JSON types; no tuple/key/string coercion or Unicode folding."""
    if value is None or type(value) in (str, bool, int):
        return value
    if type(value) is float and math.isfinite(value):
        return value
    if type(value) is list:
        return [_json(item) for item in value]
    if type(value) is dict and all(type(key) is str for key in value):
        return {key: _json(item) for key, item in value.items()}
    _refuse()


def _canonical(value):
    try:
        return json.dumps(_json(value), sort_keys=True, separators=(",", ":"),
                          ensure_ascii=True, allow_nan=False).encode("ascii")
    except (ValueError, TypeError, RecursionError, OverflowError, UnicodeError):
        _refuse()


def _commit(kind, value, key):
    return hmac.new(_key(key), _DOMAINS[kind] + _canonical(value), hashlib.sha256).hexdigest()


def _proposal(proposal):
    if type(proposal) is not Proposal:
        _refuse()
    proposal.__post_init__()
    return dict(issue_class=proposal.issue_class, entity_ref=proposal.entity_ref,
                urgency=proposal.urgency, safety_adjacent=proposal.safety_adjacent,
                reason=proposal.reason)


def _scope(context, operation_id):
    if type(context) is not Context:
        _refuse()
    context.__post_init__()
    return dict(operation_id=_uuid(operation_id), tenant_id=_uuid(context.tenant_id),
                card_id=_uuid(context.card_id), action=_ACTION,
                operator_id=_uuid(context.operator_id))


def _payload(payload, literal):
    if type(literal) is not str or literal not in _LITERALS or type(payload) is not dict:
        _refuse()
    required = _PAYLOAD_FIELDS | ({"supersedes_seq"} if literal == "claim.reratified" else set())
    if set(payload) != required:
        _refuse()
    if (type(payload["issue_class"]) is not str or type(payload["urgency"]) is not str
            or type(payload["ratification_reason"]) is not str
            or type(payload["safety_adjacent"]) is not bool
            or type(payload["entities"]) is not list or len(payload["entities"]) != 1
            or type(payload["entities"][0]) is not str):
        _refuse()
    if "supersedes_seq" in payload:
        value = payload["supersedes_seq"]
        if value is not None and (type(value) is not int or value <= 0):
            _refuse()
    return _json(payload)


def _expected(proposal, literal, payload):
    values = _proposal(proposal)
    body = _payload(payload, literal)
    expected = dict(issue_class=values["issue_class"], entities=[values["entity_ref"]],
        urgency=values["urgency"], safety_adjacent=values["safety_adjacent"],
        ratification_reason=values["reason"])
    if {key: body[key] for key in _PAYLOAD_FIELDS} != expected:
        _refuse()
    return body


def _record(*, staging_id, tenant_id, card_id, literal, actor_type, actor_ref, payload):
    if type(actor_type) is not str or actor_type != "human" or type(actor_ref) is not str:
        _refuse()
    return dict(staging_id=_uuid(staging_id), tenant_id=_uuid(tenant_id),
        card_id=_uuid(card_id), literal=literal, actor=dict(type=actor_type, ref=actor_ref),
        payload=_payload(payload, literal))


def _state(value):
    # These sections are integration inputs, not an authority/version producer.
    # Empty/fabricated/stale content is NOT qualified by having these keys.
    if type(value) is not dict or set(value) != {"card", "sources", "authority", "predecessor"}:
        _refuse()
    try:
        return _json(value)
    except RecursionError:
        _refuse()


def _terms(context, operation_id, proposal, review_state, literal, payload, key):
    scope = _scope(context, operation_id)
    proposal_commitment = _commit("proposal", dict(**scope, proposal=_proposal(proposal)), key)
    record_commitment = _commit("record", _record(staging_id=operation_id,
        tenant_id=context.tenant_id, card_id=context.card_id, literal=literal,
        actor_type="human", actor_ref=context.actor_ref,
        payload=_expected(proposal, literal, payload)), key)
    review_commitment = _commit("review", dict(**scope, actor_ref=context.actor_ref,
        literal=literal, proposal_commitment=proposal_commitment,
        record_commitment=record_commitment, state=_state(review_state)), key)
    return dict(format=_FORMAT, **scope, actor_ref=context.actor_ref, literal=literal,
        proposal_commitment=proposal_commitment, review_commitment=review_commitment,
        record_commitment=record_commitment)


def _b64(raw):
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def prepare_review(*, context, proposal, review_state, expected_literal, expected_payload, review_key):
    """Issue one new intent, after real authorization/review reconstruction.

    A retry must retain this returned envelope, not call this function again.
    Business validators, current scoped authority and locks remain mandatory.
    """
    operation_id = uuid4()
    scope = _scope(context, operation_id)
    if type(expected_literal) is not str or expected_literal not in _LITERALS:
        _refuse()
    if len(context.actor_ref) > _MAX_ENVELOPE_CHARS:
        _refuse()
    preview = dict(format=_FORMAT, **scope, actor_ref=context.actor_ref, literal=expected_literal,
        proposal_commitment="0"*64, review_commitment="0"*64, record_commitment="0"*64)
    if len(_b64(_canonical(preview))) + 65 > _MAX_ENVELOPE_CHARS:
        _refuse()
    body = _terms(context, operation_id, proposal, review_state, expected_literal,
                  expected_payload, review_key)
    envelope = _b64(_canonical(body)) + "." + _commit("operation-envelope", body, review_key)
    if len(envelope) > _MAX_ENVELOPE_CHARS:
        _refuse()
    return envelope


def _pairs(pairs):
    value = {}
    for key, item in pairs:
        if key in value:
            _refuse()
        value[key] = item
    return value


def _decode(envelope, key):
    _key(key)
    if (type(envelope) is not str or len(envelope) > _MAX_ENVELOPE_CHARS
            or envelope.count(".") != 1):
        _refuse()
    encoded, tag = envelope.split(".")
    if not encoded or len(tag) != 64 or any(c not in "0123456789abcdef" for c in tag):
        _refuse()
    try:
        raw = base64.b64decode(encoded + "=" * (-len(encoded) % 4), altchars=b"-_", validate=True)
        if _b64(raw) != encoded:
            _refuse()
        body = json.loads(raw, object_pairs_hook=_pairs, parse_constant=lambda _: _refuse())
        if (type(body) is not dict or set(body) != _FIELDS or _canonical(body) != raw
                or not hmac.compare_digest(_commit("operation-envelope", body, key), tag)):
            _refuse()
        if body["format"] != _FORMAT or body["action"] != _ACTION:
            _refuse()
        for field in ("operation_id", "tenant_id", "card_id", "operator_id"):
            if type(body[field]) is not str or str(UUID(body[field])) != body[field]:
                _refuse()
        if type(body["actor_ref"]) is not str or body["literal"] not in _LITERALS:
            _refuse()
        for field in ("proposal_commitment", "review_commitment", "record_commitment"):
            value = body[field]
            if type(value) is not str or len(value) != 64 or any(c not in "0123456789abcdef" for c in value):
                _refuse()
        return body
    except (ValueError, TypeError, RecursionError, OverflowError, UnicodeError, binascii.Error):
        _refuse()


def authenticate_operation(envelope, *, context, proposal, review_key):
    """Authenticate original issuance/request correspondence, never authority.

    Current tenant/card/stable operator must match. A changed current handle
    does not rewrite the original recorded actor or itself prohibit a receipt.
    Fresh-write validation below additionally requires that actor unchanged.
    """
    body = _decode(envelope, review_key)
    operation = UUID(body["operation_id"])
    scope = _scope(context, operation)
    if any(body[field] != value for field, value in scope.items()):
        _refuse()
    expected = _commit("proposal", dict(**scope, proposal=_proposal(proposal)), review_key)
    if not hmac.compare_digest(expected, body["proposal_commitment"]):
        _refuse()
    return OperationBinding(operation, context.tenant_id, context.card_id, context.operator_id,
        body["actor_ref"], body["literal"], body["proposal_commitment"],
        body["review_commitment"], body["record_commitment"])


def verify_current_review(envelope, *, context, proposal, review_state,
                          expected_literal, expected_payload, review_key):
    """Fresh-write precondition; caller must own all current authority/state."""
    binding = authenticate_operation(envelope, context=context, proposal=proposal, review_key=review_key)
    current = _terms(context, binding.operation_id, proposal, review_state,
                     expected_literal, expected_payload, review_key)
    if (binding.actor_ref != context.actor_ref or binding.literal != expected_literal
            or not hmac.compare_digest(binding.review_commitment, current["review_commitment"])
            or not hmac.compare_digest(binding.record_commitment, current["record_commitment"])):
        _refuse()
    return binding


def verify_record(envelope, *, context, proposal, staging_id, tenant_id, card_id,
                  literal, actor_type, actor_ref, payload, review_key):
    """Match the exact original source, never same-content replacement history.

    Payload is the COMPLETE event-body shape. Raw/quarantine adapters separate
    their validated `_actor`; sealed records supply their actual actor columns.
    No historical-state reconstruction or current new-act eligibility occurs.
    """
    binding = authenticate_operation(envelope, context=context, proposal=proposal, review_key=review_key)
    actual = _record(staging_id=staging_id, tenant_id=tenant_id, card_id=card_id,
        literal=literal, actor_type=actor_type, actor_ref=actor_ref, payload=payload)
    if (staging_id != binding.operation_id or tenant_id != binding.tenant_id
            or card_id != binding.card_id or literal != binding.literal
            or actor_ref != binding.actor_ref
            or not hmac.compare_digest(_commit("record", actual, review_key), binding.record_commitment)):
        _refuse()
    return binding
