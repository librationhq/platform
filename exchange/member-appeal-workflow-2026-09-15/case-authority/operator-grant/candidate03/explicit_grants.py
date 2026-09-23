"""Explicit appeal grant evidence, not complete case authorization.

The writer is trusted storage: it records issuer/basis references but does not
authenticate their authority. Admission verifies the actual operator cookie and
the latest explicit grant. It reads no protected appeal content and establishes
no scope, shield, ancestry, destination eligibility or producer authorization.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
import re
from typing import Literal
from uuid import UUID

from packages.spine.api.session import operator_for_action
from packages.spine.tenancy import assert_tenant_transaction


AppealAction = Literal["read", "route_answer", "answer", "route_correction"]
_ACTIONS = frozenset(("read", "route_answer", "answer", "route_correction"))
_REFERENCE = re.compile(r"[!-~]{1,200}")


class GrantUnavailable(ValueError):
    """No current explicit grant evidence; reveals no case or grant details."""

    def __init__(self):
        super().__init__("Explicit appeal grant evidence is unavailable.")


class GrantConflict(ValueError):
    """The permission head changed; storage or currently granted reader retries."""


@dataclass(frozen=True, slots=True)
class GrantRevision:
    tenant_id: UUID
    operator_id: UUID
    appeal_id: UUID
    action: AppealAction
    revision: int
    decision: Literal["allow", "deny"]
    valid_from: datetime | None
    valid_until: datetime | None
    issuer_ref: str
    basis_ref: str
    recorded_at: datetime


@dataclass(frozen=True, slots=True)
class ExplicitGrantEvidence:
    tenant_id: UUID
    operator_id: UUID
    appeal_id: UUID
    action: AppealAction
    permission_revision: int
    grant_revision: int
    valid_from: datetime
    valid_until: datetime | None
    issuer_ref: str
    basis_ref: str
    recorded_at: datetime
    security_status: Literal["not_evaluated"] = field(default="not_evaluated", init=False)
    producer_authorized: Literal[False] = field(default=False, init=False)


def _uuid(value):
    if not isinstance(value, (str, UUID)):
        raise ValueError("A UUID reference is required.")
    return str(UUID(str(value)))


def _action(value):
    if not isinstance(value, str) or value not in _ACTIONS:
        raise ValueError("Unknown explicit appeal grant action.")
    return value


def _revision(value):
    if type(value) is not int or not 0 <= value <= 2**63 - 1:
        raise ValueError("Use a non-negative bigint permission revision.")
    return value


def _reference(value):
    if not isinstance(value, str) or _REFERENCE.fullmatch(value) is None:
        raise ValueError("Use a bounded opaque provenance reference.")
    return value


def _time(value):
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("Use an aware validity time.")
    return value.astimezone(timezone.utc)


def _owned(conn, tenant_id):
    with conn.cursor() as cur:
        assert_tenant_transaction(cur, tenant_id)


def append_explicit_appeal_grant(
    conn, *, tenant_id, operator_id, appeal_id, action, decision,
    valid_from, valid_until, issuer_ref, basis_ref, expected_permission_revision,
) -> GrantRevision:
    """Append one trusted storage revision, never appoint or authenticate an issuer.

    Caller must supply both validity arguments. Allow requires an aware start;
    explicit None for its end means no expiry declared. Deny takes None/None and
    is current until superseded. A future allow supersedes its predecessor now,
    but cannot admit until its start; an expired allow never revives older rows.

    This operation owns no commit. Its savepoint rolls back a head created by a
    failed append as well as the append itself. Callers composing other writes
    must abort their entire unit on failure. Use one revision per statement.
    """
    tenant_id, operator_id, appeal_id = map(_uuid, (tenant_id, operator_id, appeal_id))
    action = _action(action)
    expected = _revision(expected_permission_revision)
    issuer_ref, basis_ref = map(_reference, (issuer_ref, basis_ref))
    if decision == "allow":
        valid_from = _time(valid_from)
        valid_until = _time(valid_until) if valid_until is not None else None
        if valid_until is not None and valid_until <= valid_from:
            raise ValueError("Grant expiry must follow its start.")
    elif decision == "deny":
        if valid_from is not None or valid_until is not None:
            raise ValueError("A denial carries no allow validity interval.")
    else:
        raise ValueError("An explicit grant decision is allow or deny.")
    _owned(conn, tenant_id)
    with conn.transaction(), conn.cursor() as cur:
        assert_tenant_transaction(cur, tenant_id)
        # Match the schema trigger and identity admission: operator before head.
        # KEY SHARE stabilizes its key, not its active status; storage itself
        # never represents a current identity or permission admission.
        cur.execute("SELECT operator_id FROM spine.operators "
                    "WHERE tenant_id=%s AND operator_id=%s FOR KEY SHARE", (tenant_id, operator_id))
        if cur.fetchone() is None:
            raise GrantUnavailable()
        cur.execute("INSERT INTO spine.appeal_permission_heads(tenant_id,revision) "
                    "VALUES(%s,0) ON CONFLICT(tenant_id) DO NOTHING", (tenant_id,))
        cur.execute("SELECT revision FROM spine.appeal_permission_heads "
                    "WHERE tenant_id=%s FOR UPDATE", (tenant_id,))
        head = cur.fetchone()[0]
        if head != expected:
            raise GrantConflict("Permission configuration changed; read its current revision.")
        if head == 2**63 - 1:
            raise GrantConflict("Permission revision capacity is exhausted.")
        cur.execute("INSERT INTO spine.appeal_grant_revisions "
                    "(tenant_id,revision,operator_id,appeal_id,action,decision,valid_from,valid_until,issuer_ref,basis_ref) "
                    "VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) RETURNING recorded_at",
                    (tenant_id, head + 1, operator_id, appeal_id, action, decision,
                     valid_from, valid_until, issuer_ref, basis_ref))
        recorded_at = cur.fetchone()[0]
    return GrantRevision(UUID(tenant_id), UUID(operator_id), UUID(appeal_id), action,
                         head + 1, decision, valid_from, valid_until, issuer_ref, basis_ref, recorded_at)


def admit_explicit_appeal_grant(
    conn, *, tenant_id, session, appeal_id, action, expected_permission_revision=None,
) -> ExplicitGrantEvidence:
    """Return explicit grant evidence only, within the caller's owned transaction.

    The exact operator row and stable permission head remain SHARE-locked.
    Earlier revocation wins refusal; a later participating writer must wait.
    Reads never advance the head. Identity and grant validity are checked again
    after waits; time is not locked. Recheck after substantial subsequent work.

    This result does not authorize a protected read or an appeal mutation.
    It is not a portable capability. A containing-savepoint rollback discards
    the fences and invalidates admission; successful release retains them.
    Multi-seat producer composition still needs a common ordered lock protocol.
    """
    tenant_id, appeal_id = map(_uuid, (tenant_id, appeal_id))
    action = _action(action)
    expected = (_revision(expected_permission_revision)
                if expected_permission_revision is not None else None)
    _owned(conn, tenant_id)
    operator = operator_for_action(conn, tenant_id=tenant_id, session=session)
    operator_id = _uuid(operator.operator_id)
    with conn.cursor() as cur:
        cur.execute("SELECT revision FROM spine.appeal_permission_heads "
                    "WHERE tenant_id=%s FOR SHARE", (tenant_id,))
        row = cur.fetchone()
        if row is None:
            # Even an absent-head lookup can wait on a relation lock.
            # Preserve credential-error precedence after that wait.
            operator_for_action(conn, tenant_id=tenant_id, session=session)
            raise GrantUnavailable()
        head = row[0]
    with conn.cursor() as cur:
        cur.execute("SELECT revision,decision,valid_from,valid_until,issuer_ref,basis_ref,recorded_at, "
                    "(valid_from<=clock_timestamp() AND "
                    "(valid_until IS NULL OR clock_timestamp()<valid_until)) "
                    "FROM spine.appeal_grant_revisions "
                    "WHERE tenant_id=%s AND operator_id=%s AND appeal_id=%s AND action=%s "
                    "ORDER BY revision DESC LIMIT 1", (tenant_id, operator_id, appeal_id, action))
        grant = cur.fetchone()
    # The history read can also wait (for example, on a relation lock).
    # Check the actual credential after it, even when no grant will admit.
    current = operator_for_action(conn, tenant_id=tenant_id, session=session)
    if _uuid(current.operator_id) != operator_id:
        raise GrantUnavailable()
    if grant is None or grant[1] != "allow" or grant[7] is not True:
        raise GrantUnavailable()
    # A stale configuration detail is disclosed only after current explicit
    # permission has been established; it still discloses no protected content.
    if expected is not None and head != expected:
        raise GrantConflict("Permission configuration changed; read its current revision.")
    return ExplicitGrantEvidence(UUID(tenant_id), UUID(operator_id), UUID(appeal_id), action,
                                 head, grant[0], grant[2], grant[3], grant[4], grant[5], grant[6])
