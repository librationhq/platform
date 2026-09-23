"""Prospective transaction-entry fence, not identity or case authorization.

Choose the mode before identity, source, parent, or configuration row locks.
The actual caller-owned READ COMMITTED transaction bounds every acquired lock;
this helper supplies neither an outer deadline nor protection from arbitrary
trusted SQL tampering. It returns no cached permission or lock capability.
"""
from __future__ import annotations

from uuid import UUID

import psycopg

from packages.spine.tenancy import assert_tenant_transaction


class SourceFenceModeError(ValueError):
    """A shared source writer must restart its unit to enter admission mode."""


class SourceFenceUnavailable(ValueError):
    """The tenant has no explicitly bootstrapped fence row."""


class SourceFenceStateError(ValueError):
    """The SQL mode scope is malformed, stale, or differs from the owner."""


_ERRORS = {
    "PFS01": (SourceFenceModeError, "Source-write mode cannot become security admission; restart the owned unit."),
    "PFS02": (SourceFenceUnavailable, "The tenant source fence is unavailable."),
    "PFS03": (SourceFenceStateError, "The source fence context does not match its owned transaction."),
}


def _enter(conn, *, tenant_id, admission):
    if not isinstance(tenant_id, (str, UUID)):
        raise ValueError("Use a tenant UUID.")
    tenant = str(UUID(str(tenant_id)))
    with conn.cursor() as cur:
        assert_tenant_transaction(cur, tenant)
    statement = ("SELECT spine.enter_case_security_admission(%s::uuid)" if admission else
                 "SELECT spine.enter_case_source_write(%s::uuid)")
    try:
        # A refused entry does not poison or roll back the caller's outer unit.
        # Successful RELEASE preserves both the row lock and SET LOCAL marker;
        # rollback of a containing savepoint reverts both together.
        with conn.transaction(), conn.cursor() as cur:
            assert_tenant_transaction(cur, tenant)
            cur.execute(statement, (tenant,))
    except psycopg.Error as exc:
        error = _ERRORS.get(exc.sqlstate)
        if error is None:
            raise
        cls, message = error
        raise cls(message) from None


def enter_source_write(conn, *, tenant_id) -> None:
    """Acquire actual KEY SHARE before a pure source mutation's row locks.

    Parallel source writers remain compatible. Repeated shared entry reacquires
    the actual lock. An already exclusive unit may call writer hooks; its mode
    remains admission and its stronger lock is retained. No source-row snapshot
    coherence between concurrent writers is promised by this shared mode.
    """
    _enter(conn, tenant_id=tenant_id, admission=False)


def enter_security_admission(conn, *, tenant_id) -> None:
    """Acquire actual UPDATE before source-dependent reads and downstream locks.

    Reentrant admission always issues the real SELECT FOR UPDATE. A scoped
    shared marker refuses before any upgrade attempt; it is bookkeeping, never
    accepted as proof that a lock is held. No read increments or writes a head.
    Rollback invalidates admission; a later entry must acquire it anew.
    """
    _enter(conn, tenant_id=tenant_id, admission=True)
