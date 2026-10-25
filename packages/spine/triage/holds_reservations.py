"""Finite Holds reservation codec/predicates, STATIC private proposal, ALL UNRUN.

Unintegrated pure functions: no row creation, consume, close, DB/custody access,
transaction, randomness, performer or installation admission occurs here. A valid
MAC authenticates control identity; it NEVER authorizes creation or proves a
future fence. An adapter still owes atomic live-R consume+C insertion, complete
K/P/R readiness, locks, leases, control entitlement and authorized result dispatch.
"""
from __future__ import annotations

import base64
import binascii
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import hashlib
import hmac
import json
import re
import uuid

PURPOSE = "holds-reservation-token/v1"
PROTOCOL = "holds-reservation/v1"
DOMAIN = b"libration/holds-reservation/v1\x00"
GENERATION_SECONDS = 604800  # proposed reuse of existing TC-RECOVER; not seating
TOKEN_BYTES = 50
TOKEN_CHARACTERS = 67
OPERATIONS = ("contact-attempt", "handoff-confirm", "audience-discharge",
              "notice-resolve", "stale-resolve")
_CLASSES = ("fictional-j6/v1", "holds-operator/v1")
_FINAL = ("prepared", "committed", "refused", "cancelled", "expired", "indeterminate")


class ReservationUnavailable(Exception):
    """Uniform internal refusal; no token/key/state/history cause escapes."""
    def __init__(self):
        super().__init__("Reservation unavailable.")


def _uuid(value):
    if type(value) is not str:
        raise ReservationUnavailable()
    try:
        parsed = uuid.UUID(value)
    except (ValueError, AttributeError):
        raise ReservationUnavailable() from None
    if str(parsed) != value:
        raise ReservationUnavailable()
    return parsed


def _digest(value):
    if type(value) is not str or re.fullmatch(r"[0-9a-f]{64}", value) is None:
        raise ReservationUnavailable()
    return value


def _instant(value):
    if type(value) is not datetime or value.tzinfo is None:
        raise ReservationUnavailable()
    try:
        if value.utcoffset() is None:
            raise ReservationUnavailable()
        return value.astimezone(timezone.utc)
    except OverflowError:
        raise ReservationUnavailable() from None


def _key_id(value):
    if type(value) is not str or not value:
        raise ReservationUnavailable()
    return value


@dataclass(frozen=True)
class IssuanceGeneration:
    """Exact independent generation tuple, supplied by future owned K/P/R join.

    This value is metadata, not evidence that any store durably contains it.
    Retired tuples can verify finite close tokens, never create new work.
    """
    generation_id: str
    installation_identity_digest: str
    store_identity_digest: str
    profile_generation: int
    profile_policy_digest: str
    profile_anchor_digest: str
    token_key_id: str
    activated_at: datetime
    hard_not_after: datetime
    predecessor_digest: str
    transition_id: str
    purpose: str = PURPOSE

    def __post_init__(self):
        _uuid(self.generation_id)
        _uuid(self.transition_id)
        for value in (self.installation_identity_digest, self.store_identity_digest,
                      self.profile_policy_digest, self.profile_anchor_digest,
                      self.predecessor_digest):
            _digest(value)
        _key_id(self.token_key_id)
        if (type(self.profile_generation) is not int or self.profile_generation < 1
                or type(self.purpose) is not str or self.purpose != PURPOSE):
            raise ReservationUnavailable()
        activated = _instant(self.activated_at)
        horizon = _instant(self.hard_not_after)
        try:
            expected = activated + timedelta(seconds=GENERATION_SECONDS)
        except OverflowError:
            raise ReservationUnavailable() from None
        if horizon != expected:
            raise ReservationUnavailable()


def _window(generation, now):
    if type(generation) is not IssuanceGeneration:
        raise ReservationUnavailable()
    observed = _instant(now)
    if not _instant(generation.activated_at) <= observed < _instant(generation.hard_not_after):
        raise ReservationUnavailable()
    return observed


@dataclass(frozen=True)
class ReservationIdentity:
    tenant_id: str
    owner_operator_id: str
    card_id: str
    command_id: str
    operation: str
    issuance_generation: str

    def __post_init__(self):
        for value in (self.tenant_id, self.owner_operator_id, self.card_id,
                      self.command_id, self.issuance_generation):
            _uuid(value)
        if type(self.operation) is not str or self.operation not in OPERATIONS:
            raise ReservationUnavailable()


def _mac_context(generation, identity, prefix):
    if (type(generation) is not IssuanceGeneration
            or type(identity) is not ReservationIdentity
            or identity.issuance_generation != generation.generation_id):
        raise ReservationUnavailable()
    payload = [identity.tenant_id, identity.owner_operator_id, identity.card_id,
               identity.command_id, generation.installation_identity_digest,
               generation.profile_policy_digest]
    return DOMAIN + prefix + json.dumps(payload, ensure_ascii=True,
                                       separators=(",", ":"), allow_nan=False).encode("ascii")


def _material(key):
    if type(key) is not bytes or len(key) != 32:
        raise ReservationUnavailable()
    return key


def issue_token(*, generation, identity, key, now):
    """Encode only; caller must mint/store fresh UUID and commit before replying.

    Caller must verify exact current G/readiness and purpose-key lease, keeping
    the existing exclusive tenant control fence and leases through outer commit.
    """
    _window(generation, now)
    if type(identity) is not ReservationIdentity:
        raise ReservationUnavailable()
    prefix = bytes((1,)) + _uuid(generation.generation_id).bytes + bytes((OPERATIONS.index(identity.operation) + 1,))
    tag = hmac.new(_material(key), _mac_context(generation, identity, prefix), hashlib.sha256).digest()
    return base64.urlsafe_b64encode(prefix + tag).rstrip(b"=").decode("ascii")


def _decode(token):
    if (type(token) is not str or len(token) != TOKEN_CHARACTERS
            or re.fullmatch(r"[A-Za-z0-9_-]{67}", token) is None):
        raise ReservationUnavailable()
    try:
        raw = base64.b64decode(token + "=", altchars=b"-_", validate=True)
    except (ValueError, binascii.Error):
        raise ReservationUnavailable() from None
    if (len(raw) != TOKEN_BYTES or raw[0] != 1
            or not 1 <= raw[17] <= len(OPERATIONS)
            or base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii") != token):
        raise ReservationUnavailable()
    return raw


def authenticate_token(*, token, generation, tenant_id, owner_operator_id,
                       card_id, command_id, key, now, expected_operation=None):
    """Authenticate finite issued identity, even if R is absent/retired.

    This does not check current control entitlement, current-generation creation
    eligibility, row existence or actual command history. Those facts cannot be
    inferred from a successful MAC. Retired G is allowed only inside its ORIGINAL
    fixed window; actual known-command recovery uses its own independent clocks.
    """
    _window(generation, now)
    raw = _decode(token)
    operation = OPERATIONS[raw[17] - 1]
    if (str(uuid.UUID(bytes=raw[1:17])) != generation.generation_id
            or (expected_operation is not None and expected_operation != operation)):
        raise ReservationUnavailable()
    identity = ReservationIdentity(tenant_id, owner_operator_id, card_id,
                                   command_id, operation, generation.generation_id)
    expected = hmac.new(_material(key), _mac_context(generation, identity, raw[:18]), hashlib.sha256).digest()
    if not hmac.compare_digest(raw[18:], expected):
        raise ReservationUnavailable()
    return identity


@dataclass(frozen=True)
class ReservationRow:
    """Validated row projection, not post-lock authority to insert a command."""
    identity: ReservationIdentity
    admission_class: str
    issuing_profile_policy_digest: str
    issued_at: datetime
    expires_at: datetime
    token_key_id: str
    control_clock_id: str
    creation_state: str

    def __post_init__(self):
        if (type(self.identity) is not ReservationIdentity
                or type(self.admission_class) is not str or self.admission_class not in _CLASSES
                or type(self.creation_state) is not str or self.creation_state not in ("active", "consumed", "retired")):
            raise ReservationUnavailable()
        _digest(self.issuing_profile_policy_digest)
        _instant(self.issued_at)
        _instant(self.expires_at)
        _uuid(self.control_clock_id)
        _key_id(self.token_key_id)


def require_creation_candidate(*, authenticated, row, current_generation, now,
                               expected_admission_class):
    """Reject invalid snapshots; NO creation is authorized by this pure check.

    The future adapter must re-read exact associations after sorted existing
    clocks and suffix locks, bind the immutable row class (never a wider later
    credential class), conditionally consume live R and create same-ID C in
    ONE outer transaction, then recheck readiness/lease at commit. Missing or
    inactive R is NEVER recreated. A copied projection is insufficient authority.
    """
    observed = _window(current_generation, now)
    if (type(authenticated) is not ReservationIdentity or type(row) is not ReservationRow
            or authenticated != row.identity
            or authenticated.issuance_generation != current_generation.generation_id
            or row.creation_state != "active"
            or expected_admission_class not in _CLASSES
            or row.admission_class != expected_admission_class
            or row.issuing_profile_policy_digest != current_generation.profile_policy_digest
            or row.token_key_id != current_generation.token_key_id):
        raise ReservationUnavailable()
    issued = _instant(row.issued_at)
    if not _instant(current_generation.activated_at) <= issued <= observed:
        raise ReservationUnavailable()
    horizon = _instant(current_generation.hard_not_after)
    # Bound the duration before adding: a valid late issue near datetime.max
    # must still expire at the fixed generation horizon without overflowing.
    expected_expiry = issued + min(timedelta(seconds=GENERATION_SECONDS),
                                   horizon - issued)
    if (_instant(row.expires_at) != expected_expiry
            or not observed < _instant(row.expires_at)):
        raise ReservationUnavailable()


@dataclass(frozen=True)
class TokenKeyObligations:
    """Complete counts must come from the owned inventories, including held rows."""
    physical_reservation_references: int
    control_references: int
    unresolved_transition_references: int
    outstanding_leases: int

    def __post_init__(self):
        for count in (self.physical_reservation_references, self.control_references,
                      self.unresolved_transition_references, self.outstanding_leases):
            if type(count) is not int or count < 0:
                raise ReservationUnavailable()


def require_token_key_retirement(*, key_id, independent_generations,
                                 current_generation_id, obligations, now):
    """Necessary retirement checks; caller owes completeness/custody proof.

    No PG-only issued-expiry maximum, visible-row-only count or binding-key count
    substitutes for ALL independent horizons, physical/control/transition/leases.
    """
    _key_id(key_id)
    _uuid(current_generation_id)
    observed = _instant(now)
    if type(obligations) is not TokenKeyObligations or type(independent_generations) is not tuple:
        raise ReservationUnavailable()
    seen = set()
    matching = []
    for generation in independent_generations:
        if type(generation) is not IssuanceGeneration or generation.generation_id in seen:
            raise ReservationUnavailable()
        seen.add(generation.generation_id)
        if generation.token_key_id == key_id:
            matching.append(generation)
    if current_generation_id not in seen:
        raise ReservationUnavailable()
    current = next(g for g in independent_generations if g.generation_id == current_generation_id)
    if any((g.installation_identity_digest, g.store_identity_digest) !=
           (current.installation_identity_digest, current.store_identity_digest)
           for g in independent_generations):
        raise ReservationUnavailable()
    if not matching:
        # Missing independent proof is unavailable, never a vacuous retirement.
        raise ReservationUnavailable()
    if any(g.generation_id == current_generation_id or observed < _instant(g.hard_not_after)
           for g in matching):
        raise ReservationUnavailable()
    if any((obligations.physical_reservation_references, obligations.control_references,
            obligations.unresolved_transition_references, obligations.outstanding_leases)):
        raise ReservationUnavailable()


def response_kind(value):
    """Closed wire discriminator only; does not establish response truth/authority.

    A future control-only branch must be identical for absent/purged/hidden actual
    work (5800). Actual mutations losing final disclosure must roll back BEFORE
    falling back. This helper performs neither lookup nor cancellation nor audit.
    """
    if type(value) is not dict:
        raise ReservationUnavailable()
    base = {"command_id", "card_id", "operation"}
    if not base <= value.keys():
        raise ReservationUnavailable()
    _uuid(value["command_id"])
    _uuid(value["card_id"])
    if type(value["operation"]) is not str or value["operation"] not in OPERATIONS:
        raise ReservationUnavailable()
    if value.keys() == base | {"reservation_token"}:
        _decode(value["reservation_token"])
        return "reservation"
    if value.keys() == base | {"creation_fenced"} and value["creation_fenced"] is True:
        return "creation-fence"
    if (value.keys() == base | {"outcome"} and type(value["outcome"]) is str
            and value["outcome"] in _FINAL):
        return "actual-receipt"
    raise ReservationUnavailable()


RESERVED_ROUTES = ("reserve", "prepare-reserved", "close-reserved")


def validate_reserved_request(route, body):
    """Closed successor bodies; reuse incumbent UUID/claims/reason validation.

    Input errors retain the incumbent InvalidInput type (future transport maps
    to its existing422). This only parses a token's public encoding; successful
    parsing is not MAC authentication, control admission or creation authority.
    """
    from packages.spine.triage import holds_commands as incumbent
    tc = incumbent.tc
    required = {
        "reserve": {"card_id", "operation"},
        "prepare-reserved": {"card_id", "operation", "claims", "command_id", "reservation_token"},
        "close-reserved": {"card_id", "command_id", "reservation_token"},
    }
    if type(route) is not str or route not in RESERVED_ROUTES or type(body) is not dict:
        raise tc.InvalidInput()
    optional = {"new_after_recovery_limit"} if route == "prepare-reserved" else set()
    if not required[route] <= body.keys() or body.keys() - (required[route] | optional):
        raise tc.InvalidInput()
    if route == "prepare-reserved":
        request = {k: body[k] for k in ("card_id", "operation", "claims")}
        if "new_after_recovery_limit" in body:
            request["new_after_recovery_limit"] = body["new_after_recovery_limit"]
        result = incumbent.validate_request("prepare", request)
        result["command_id"] = tc.canonical_uuid(body["command_id"])
    else:
        result = {"card_id": tc.canonical_uuid(body["card_id"])}
        if route == "reserve":
            if type(body["operation"]) is not str or body["operation"] not in OPERATIONS:
                raise tc.InvalidInput()
            result["operation"] = body["operation"]
        else:
            result["command_id"] = tc.canonical_uuid(body["command_id"])
    if "reservation_token" in body:
        try:
            _decode(body["reservation_token"])
        except ReservationUnavailable:
            raise tc.InvalidInput() from None
        result["reservation_token"] = body["reservation_token"]
    return result


def parse_reserved_request(route, raw):
    """Existing bounded UTF8/duplicate-key/finite JSON input rules, new bodies."""
    from packages.spine.triage import holds_commands as incumbent
    tc = incumbent.tc
    if type(raw) is not bytes or len(raw) > tc.SETTINGS["TC-BODY"][1]:
        raise tc.InvalidInput()
    try:
        body = json.loads(raw.decode("utf-8"), object_pairs_hook=tc._pairs,
                          parse_constant=tc._invalid_constant)
    except (ValueError, UnicodeError, RecursionError):
        raise tc.InvalidInput() from None
    return validate_reserved_request(route, body)
