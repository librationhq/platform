"""Closed Holds admission/binding policy, private STATIC candidate, ALL UNRUN.

Unwired source slice. These helpers do not admit an installation or replace
current/captured-source, shield, DEK, domain, clock, owner or transaction checks.
The combined schema is a PROPOSAL; no migration/policy/interface number is seated.
The context adapter is an explicit dependency on the separate 5797 proposal.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import hashlib
import hmac
import json
import re
import uuid

FICTIONAL_CLASS = "fictional-j6/v1"
OPERATOR_CLASS = "holds-operator/v1"
CLASSES = (FICTIONAL_CLASS, OPERATOR_CLASS)
OPERATIONS = ("contact-attempt", "handoff-confirm", "audience-discharge",
              "notice-resolve", "stale-resolve")
# No admission-only schema2. One proposed class+reservation schema is indivisible.
COMBINED_BINDING_SCHEMA = 3
RESERVATION_PROTOCOL = "holds-reservation/v1"
_DOMAINS = {1: b"libration/holds-command-binding/v1\x00",
            COMBINED_BINDING_SCHEMA: b"libration/holds-command-binding/v3\x00"}


class AdmissionUnavailable(Exception):
    """Internal common refusal; carries no class, credential or hidden reason."""
    def __init__(self):
        super().__init__("Holds admission unavailable.")


def _uuid(value):
    if type(value) is not str:
        raise AdmissionUnavailable()
    try:
        result = str(uuid.UUID(value))
    except (ValueError, AttributeError):
        raise AdmissionUnavailable() from None
    if result != value:
        raise AdmissionUnavailable()
    return result


@dataclass(frozen=True, repr=False)
class VerifiedHoldsContext:
    """Request-local verifier result, never a caller/body selected grant.

    Only verify_holds_context constructs this in the intended integration. It
    retains the original genuine ScopeContext for fictional first performance.
    It is not a storage-owner capability and cannot declare an installation ready.
    """
    tenant_id: str
    operator_id: str
    admission_ceiling: str
    fictional_scope: object | None = field(default=None, repr=False)

    def __repr__(self):
        return "<VerifiedHoldsContext redacted>"


def select_transport_context(*, fictional_headers, operator_headers,
                             cookie, operator_id):
    """Select exactly one supplied credential. Caller still authenticates session.

    Pass getlist results as tuples, preserving supplied empty/duplicate headers;
    never collapse them into an optional value before this closed-union check.
    """
    if (type(fictional_headers) is not tuple or type(operator_headers) is not tuple
            or len(fictional_headers) + len(operator_headers) != 1):
        raise AdmissionUnavailable()
    values = fictional_headers or operator_headers
    proof = values[0]
    if (type(proof) is not str or re.fullmatch(r"[0-9a-f]{64}", proof) is None
            or type(cookie) is not str or not cookie):
        raise AdmissionUnavailable()
    _uuid(operator_id)
    if fictional_headers:
        from packages.spine.api.report_surface import ScopeContext
        return ScopeContext(proof=proof, cookie=cookie, operator_id=operator_id)
    # Proposed 5797 dependency; no copied verifier or substitute proof.
    from packages.spine.api.holds_surface import OperatorHoldsContext
    return OperatorHoldsContext(proof=proof, cookie=cookie, operator_id=operator_id)


def verify_holds_context(cur, *, tenant_id, operator_id, context):
    """Verify exact union member under caller transaction after signed auth.

    No invalid supplied credential can fall through to the other branch. The
    caller owns fence/locks/budget and keeps this observation request-local.
    """
    from packages.spine.api import report_surface, holds_surface
    _uuid(tenant_id)
    _uuid(operator_id)
    if (type(context) not in (report_surface.ScopeContext,
                              holds_surface.OperatorHoldsContext)
            or context.operator_id != operator_id
            or type(context.proof) is not str
            or re.fullmatch(r"[0-9a-f]{64}", context.proof) is None
            or type(context.cookie) is not str or not context.cookie):
        raise AdmissionUnavailable()
    try:
        if type(context) is report_surface.ScopeContext:
            identity = report_surface.require_scope(cur, tenant_id, context)
            ceiling = FICTIONAL_CLASS
            scope = context
        else:
            identity = holds_surface.require_holds_operator_scope(cur, tenant_id, context)
            ceiling = OPERATOR_CLASS
            scope = None
    except (report_surface.ScopeUnavailable, holds_surface.ScopeUnavailable):
        raise AdmissionUnavailable() from None
    if (type(identity) is not dict or identity.get("tenant_id") != tenant_id
            or identity.get("operator_id") != operator_id):
        raise AdmissionUnavailable()
    return VerifiedHoldsContext(tenant_id, operator_id, ceiling, scope)


def _verified(context):
    if (type(context) is not VerifiedHoldsContext
            or type(context.admission_ceiling) is not str
            or context.admission_ceiling not in CLASSES):
        raise AdmissionUnavailable()
    _uuid(context.tenant_id)
    _uuid(context.operator_id)
    from packages.spine.api.report_surface import ScopeContext
    if context.admission_ceiling == FICTIONAL_CLASS:
        scope = context.fictional_scope
        if (type(scope) is not ScopeContext or scope.operator_id != context.operator_id
                or type(scope.proof) is not str
                or re.fullmatch(r"[0-9a-f]{64}", scope.proof) is None
                or type(scope.cookie) is not str or not scope.cookie):
            raise AdmissionUnavailable()
    elif context.fictional_scope is not None:
        raise AdmissionUnavailable()


def reservation_class(context):
    """A reservation captures this ceiling; later credentials cannot widen it."""
    _verified(context)
    return context.admission_ceiling


def require_operation_ceiling(admission_class, operation, *, source_channels=(),
                              task_kind=None):
    """Check ONLY immutable class restrictions using freshly locked facts.

    The adapter must provide the complete captured/current source channel set
    and exact child/task association. Existing performers still enforce their
    domain/CAS/stage/task bundles. This function grants no receipt or source access.
    """
    if (type(admission_class) is not str or admission_class not in CLASSES
            or type(operation) is not str or operation not in OPERATIONS):
        raise AdmissionUnavailable()
    if (type(source_channels) is not tuple
            or any(type(channel) is not str or not channel for channel in source_channels)):
        raise AdmissionUnavailable()
    if admission_class == OPERATOR_CLASS:
        if operation == "contact-attempt" and (
                not source_channels or any(c != "member_sms" for c in source_channels)):
            raise AdmissionUnavailable()
        if operation == "stale-resolve" and (
                type(task_kind) is not str or not task_kind
                or task_kind == "handoff_unconfirmed"):
            raise AdmissionUnavailable()
    # Handoff deliberately gets no new SMS-only guard: its original performer
    # keeps contact_attempted -> handoff_confirmed CAS. Audience/notice remain
    # their exact original named-human/child/domain operations.


@dataclass(frozen=True, repr=False)
class PerformerContext:
    admission_class: str
    scope_context: object | None = field(repr=False)

    def __repr__(self):
        return "<PerformerContext redacted>"


def select_first_performer_context(context, *, stored_class, operation,
                                   source_channels=(), task_kind=None):
    """Call ONLY for a still-prepared command after binding and locked rechecks.

    Final replay/recover/cancel/ACK do not call this function. In particular,
    current first-performer restrictions must never hide a lawful final receipt.
    """
    _verified(context)
    require_operation_ceiling(stored_class, operation,
                              source_channels=source_channels, task_kind=task_kind)
    if stored_class == FICTIONAL_CLASS:
        if context.admission_ceiling != FICTIONAL_CLASS:
            raise AdmissionUnavailable()
        return PerformerContext(stored_class, context.fictional_scope)
    # Stronger fictional proof cannot reclassify operator preparation into J6.
    return PerformerContext(stored_class, None)


@dataclass(frozen=True)
class ReservationBinding:
    command_id: str
    issuance_generation: str
    protocol: str = RESERVATION_PROTOCOL

    def __post_init__(self):
        _uuid(self.command_id)
        _uuid(self.issuance_generation)
        if type(self.protocol) is not str or self.protocol != RESERVATION_PROTOCOL:
            raise AdmissionUnavailable()


def binding_bytes_for_schema(*, schema, admission_class, tenant, owner, card,
                             command, operation, sources, claims,
                             protocol_identity=None):
    """Closed combined binding; old schema1 delegates to the exact old encoder.

    No arbitrary extension bytes, interim schema2, incompatible class, unknown
    family or caller-defined protocol map is accepted. Claims validation reuses
    the selected incumbent Holds validator, including its reason/PII guards.
    """
    from packages.spine.triage import holds_commands as incumbent
    if (type(schema) is not int or type(admission_class) is not str
            or admission_class not in CLASSES):
        raise AdmissionUnavailable()
    if schema == 1:
        if admission_class != FICTIONAL_CLASS or protocol_identity is not None:
            raise AdmissionUnavailable()
        return incumbent.binding_bytes(tenant, owner, card, command, operation, sources, claims)
    if (schema != COMBINED_BINDING_SCHEMA
            or type(protocol_identity) is not ReservationBinding):
        raise AdmissionUnavailable()
    identities = [_uuid(v) for v in (tenant, owner, card, command)]
    if protocol_identity.command_id != command:
        raise AdmissionUnavailable()
    validated = incumbent.validate_request("prepare", {
        "card_id": card, "operation": operation, "claims": claims})
    if type(sources) not in (tuple, list):
        raise AdmissionUnavailable()
    captured = sorted(_uuid(v) for v in sources)
    if len(captured) > 256 or len(set(captured)) != len(captured):
        raise AdmissionUnavailable()
    payload = ["holds-command-binding-v3", admission_class,
               [RESERVATION_PROTOCOL, protocol_identity.command_id,
                protocol_identity.issuance_generation],
               *identities, operation, captured, validated["claims"]]
    return json.dumps(payload, sort_keys=True, ensure_ascii=False,
                      separators=(",", ":"), allow_nan=False).encode("utf-8")


def digest_binding_for_schema(lease, *, schema, payload):
    if type(schema) is not int or schema not in _DOMAINS or type(payload) is not bytes:
        raise AdmissionUnavailable()
    # The adapter must select payload/schema from immutable stored metadata and
    # retain the purpose-correct lease through the actual outer commit.
    return hmac.new(lease.bytes, _DOMAINS[schema] + payload, hashlib.sha256).digest()
