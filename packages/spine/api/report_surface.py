"""Fictional rendering context, not identity, a receipt or discovery authority.

Use the existing session signer with a distinct domain; introduce no key or
account configuration. The operator cookie is bound only to retire context
when it changes. Member web intake remains unverified. A token reveals no
identifier/cookie bytes, grants no read, and is held only in component memory.
Current synthetic scope is re-read by the API before a scoped submission.
"""
import hashlib
import hmac
import json
import re

from packages.spine.api import session

HEADER = "X-Libration-Report-Scope"
_DOMAIN = b"libration.fictional-report-surface.v1\x00"


def token(tenant_id: str, operator_cookie: str | None) -> str:
    context = json.dumps([str(tenant_id), operator_cookie],
                         ensure_ascii=True, separators=(",", ":")).encode("ascii")
    return hmac.new(session._secret(), _DOMAIN + context, hashlib.sha256).hexdigest()


def matches(value: str, expected: str | None) -> bool:
    return (expected is not None and isinstance(value, str)
            and re.fullmatch(r"[0-9a-f]{64}", value) is not None
            and hmac.compare_digest(value, expected))


# Operator context is separate from the member rendering proof. It is never
# identity/role authority; require_operator still resolves the signed cookie.
_OPERATOR_DOMAIN = b"libration.fictional-operator-surface.v1\x00"
_IDENTITY_FIELDS = ("operator_id", "handle", "display_name", "tenant_id", "seat")


class ScopeUnavailable(Exception):
    """Internal flat admission refusal; no new outward sentence."""


from dataclasses import dataclass
from packages.spine.tenancy import assert_session_tenant


@dataclass(frozen=True)
class ScopeContext:
    proof: str | None
    cookie: str | None
    operator_id: str | None


def operator_token(identity: dict, operator_cookie: str | None) -> str:
    if (type(identity) is not dict or set(identity) != set(_IDENTITY_FIELDS)
            or any(type(identity[k]) is not str or not identity[k] for k in _IDENTITY_FIELDS)):
        raise ScopeUnavailable()
    context = json.dumps([identity["tenant_id"], operator_cookie,
                          [identity[k] for k in _IDENTITY_FIELDS]],
                         ensure_ascii=True, separators=(",", ":")).encode("ascii")
    return hmac.new(session._secret(), _OPERATOR_DOMAIN + context, hashlib.sha256).hexdigest()


def require_fictional(cur, tenant_id: str) -> None:
    """Caller owns the transaction; this tenant SHARE lock lasts through it."""
    assert_session_tenant(cur, tenant_id)
    cur.execute("SELECT synthetic FROM spine.tenants WHERE tenant_id=%s FOR SHARE", (tenant_id,))
    row = cur.fetchone()
    if row is None or row[0] is not True:
        raise ScopeUnavailable()


def current_operator_identity(cur, tenant_id: str, operator_id: str) -> dict:
    """Same directory/formatter as whoami, under operator+tenant SHARE locks."""
    assert_session_tenant(cur, tenant_id)
    cur.execute(session._SEAT_SELECT +
                "o.operator_id = %s AND t.synthetic FOR SHARE OF o, t",
                (tenant_id, operator_id))
    row = cur.fetchone()
    if row is None:
        raise ScopeUnavailable()
    return session._whoami(session._witnessed(row, tenant_id)).model_dump()


def issue_operator_scope(cur, identity: dict, operator_cookie: str | None) -> str:
    current = current_operator_identity(cur, identity["tenant_id"], identity["operator_id"])
    if current != identity:
        raise ScopeUnavailable()
    return operator_token(identity, operator_cookie)


def require_scope(cur, tenant_id: str, context: ScopeContext, *, allow_member=False) -> dict | None:
    if not isinstance(context, ScopeContext):
        raise ScopeUnavailable()
    if context.operator_id is not None:
        identity = current_operator_identity(cur, tenant_id, context.operator_id)
        expected = operator_token(identity, context.cookie)
    elif allow_member:
        require_fictional(cur, tenant_id)
        identity = None
        expected = token(tenant_id, context.cookie)
    else:
        raise ScopeUnavailable()
    if not matches(context.proof, expected):
        raise ScopeUnavailable()
    return identity
