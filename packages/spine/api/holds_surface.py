"""Session-bound Holds operator context; no read, role or action authority.

The caller still authenticates with session.require_operator. This companion
proof attests that exact signed cookie and the current five-field directory
identity, without asserting fictional rendering, tenant.synthetic or custody.
No route consumes this credential in the isolated context-source change.
"""
from dataclasses import dataclass
import hashlib
import hmac
import json
import re
import uuid

from packages.spine.api import session
from packages.spine.tenancy import assert_session_tenant

HEADER = "X-Libration-Holds-Context"
_DOMAIN = b"libration.holds-operator-context.v1\x00"
_IDENTITY_FIELDS = ("operator_id", "handle", "display_name", "tenant_id", "seat")


class ScopeUnavailable(Exception):
    """Internal context refusal; no new HTTP response or disclosed cause."""


@dataclass(frozen=True, repr=False)
class OperatorHoldsContext:
    proof: str | None
    cookie: str | None
    operator_id: str | None


def _canonical_uuid(value) -> str:
    try:
        if type(value) is not str or str(uuid.UUID(value)) != value:
            raise ScopeUnavailable()
    except (ValueError, AttributeError, TypeError):
        raise ScopeUnavailable() from None
    return value


def _identity(value: dict) -> dict:
    if (type(value) is not dict or set(value) != set(_IDENTITY_FIELDS)
            or any(type(value[k]) is not str or not value[k] for k in _IDENTITY_FIELDS)):
        raise ScopeUnavailable()
    try:
        for field in _IDENTITY_FIELDS:
            session.storable_text(value[field])
    except ValueError:
        raise ScopeUnavailable() from None
    _canonical_uuid(value["tenant_id"])
    _canonical_uuid(value["operator_id"])
    return {field: value[field] for field in _IDENTITY_FIELDS}


def _signed_cookie(cookie, tenant_id: str, operator_id: str) -> str:
    # Supplementary cookie binding, never a substitute for require_operator.
    if type(cookie) is not str or not cookie:
        raise ScopeUnavailable()
    try:
        payload = session._verify_token(cookie)
    except Exception:
        raise ScopeUnavailable() from None
    if (payload is None or payload.get("tid") != tenant_id
            or payload.get("op") != operator_id):
        raise ScopeUnavailable()
    return cookie


def _token(identity: dict, cookie: str) -> str:
    payload = json.dumps(
        ["holds-operator-context/v1", identity["tenant_id"], cookie,
         [identity[field] for field in _IDENTITY_FIELDS]],
        ensure_ascii=True, separators=(",", ":"), allow_nan=False).encode("ascii")
    return hmac.new(session._secret(), _DOMAIN + payload, hashlib.sha256).hexdigest()


def current_operator_identity(cur, tenant_id: str, operator_id: str) -> dict:
    """Same active directory/formatter; caller retains tenant/operator locks."""
    _canonical_uuid(tenant_id)
    _canonical_uuid(operator_id)
    assert_session_tenant(cur, tenant_id)
    cur.execute(session._SEAT_SELECT + "o.operator_id = %s FOR SHARE OF o, t",
                (tenant_id, operator_id))
    row = cur.fetchone()
    if row is None:
        raise ScopeUnavailable()
    return _identity(session._whoami(session._witnessed(row, tenant_id)).model_dump())


def issue_holds_operator_scope(cur, *, body_identity: dict,
                               operator_cookie: str | None) -> str:
    """Issue only for the exact five-field body whoami will actually return."""
    identity = _identity(body_identity)
    cookie = _signed_cookie(operator_cookie, identity["tenant_id"], identity["operator_id"])
    current = current_operator_identity(cur, identity["tenant_id"], identity["operator_id"])
    if current != identity:
        raise ScopeUnavailable()
    return _token(identity, cookie)


def require_holds_operator_scope(cur, tenant_id: str,
                                 context: OperatorHoldsContext) -> dict:
    """Recheck current context inside the authenticated caller's transaction."""
    if (type(context) is not OperatorHoldsContext or type(context.proof) is not str
            or re.fullmatch(r"[0-9a-f]{64}", context.proof) is None):
        raise ScopeUnavailable()
    _canonical_uuid(tenant_id)
    owner = _canonical_uuid(context.operator_id)
    cookie = _signed_cookie(context.cookie, tenant_id, owner)
    identity = current_operator_identity(cur, tenant_id, owner)
    if not hmac.compare_digest(context.proof, _token(identity, cookie)):
        raise ScopeUnavailable()
    return identity
