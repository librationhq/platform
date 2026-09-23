"""Coordinate the supported assessment writer with notice approval.

The lock is transaction scoped and keyed by tenant, card and lineage. It
does not claim to exclude privileged SQL that bypasses the Python writer.
Take it before notice row locks; do not upgrade a parent card's FK locks.
"""
from contextlib import contextmanager
from appeal_security_fence import enter_security_admission
from uuid import UUID

from packages.spine.tenancy import assert_session_tenant


class NoticeNotFound(LookupError):
    """The requested notice is absent from this tenant's readable rows."""


def lock_lineage(cur, *, tenant_id, card_id, harm_correction):
    key = (f"approval-lineage:v1:{UUID(str(tenant_id))}:"
           f"{UUID(str(card_id))}:{int(bool(harm_correction))}")
    cur.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))", (key,))


@contextmanager
def locked_notice(conn, *, tenant_id, notice_id):
    """Yield stable notice terms inside the caller's approval transaction.

An outer transaction keeps these locks until its commit. A concurrently
changed card/lineage refuses rather than continuing under the wrong key.
Missing/cross-tenant notices have the same LookupError.
"""
    # Prospective owned-transaction entry; precedes this writer's reads/locks.
    enter_security_admission(conn, tenant_id=tenant_id)
    with conn.transaction(), conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute("SELECT card_id, harm_correction FROM spine.notices "
                    "WHERE tenant_id=%s AND notice_id=%s",
                    (tenant_id, notice_id))
        initial = cur.fetchone()
        if initial is None:
            raise NoticeNotFound(notice_id)
        lock_lineage(cur, tenant_id=tenant_id, card_id=initial[0],
                     harm_correction=initial[1])
        cur.execute(
            "SELECT card_id, harm_correction, audience_idx, state, owner_ref, "
            "urgency, expiry, correction_event_id, safety_adjacent "
            "FROM spine.notices WHERE tenant_id=%s AND notice_id=%s FOR UPDATE",
            (tenant_id, notice_id))
        row = cur.fetchone()
        if row is None:
            raise NoticeNotFound(notice_id)
        if row[:2] != initial:
            raise ValueError("The notice changed while its review was opening. "
                             "Review it again before approving.")
        yield {
            "tenant_id": str(UUID(str(tenant_id))),
            "notice_id": str(UUID(str(notice_id))),
            "card_id": str(row[0]), "harm_correction": row[1],
            "audience_idx": row[2], "state": row[3], "owner_ref": row[4],
            "urgency": row[5],
            "expiry": row[6].isoformat() if row[6] is not None else None,
            "correction_event_id": str(row[7]) if row[7] is not None else None,
            "safety_adjacent": row[8],
        }
