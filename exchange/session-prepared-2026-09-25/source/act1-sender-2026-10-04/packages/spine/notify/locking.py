"""Parent-first notice locking inside the caller's existing short transaction."""
from typing import NamedTuple

from packages.spine.tenancy import assert_session_tenant_native


class LockedNotice(NamedTuple):
    card_id: str
    audience_idx: int
    harm_correction: bool
    state: str
    approval_id: object
    base: str
    protect: str


def lock_notice_parent(cur, *, tenant_id: str, notice_id: str) -> LockedNotice:
    """Locate, lock the readable parent, then lock and validate its child.

    The caller owns the transaction and retains both locks through its CAS
    and seals. The unlocked locator authorizes nothing. A moved identity
    refuses instead of retrying a human act against another parent.
    """
    return _lock_notice_parent(cur, tenant_id=tenant_id, notice_id=notice_id, mint=False)


def lock_notice_mint_parent(cur, *, tenant_id: str, notice_id: str) -> LockedNotice:
    """Sender-only cohort cutoff: exclude new FK-backed snapshot commits.

    Requires the actual immediate/enabled composite card FK. Its native RI
    closure remains a qualification obligation; old callers retain their lock.
    """
    return _lock_notice_parent(cur, tenant_id=tenant_id, notice_id=notice_id, mint=True)


def _lock_notice_parent(cur, *, tenant_id, notice_id, mint):
    assert_session_tenant_native(cur, tenant_id)
    cur.execute("SELECT card_id, audience_idx, harm_correction FROM spine.notices "
                "WHERE tenant_id = %s AND notice_id = %s", (tenant_id, notice_id))
    locator = cur.fetchone()
    if locator is None:
        raise LookupError(f"no notice {notice_id!r} is readable in this tenant")
    cur.execute("SELECT base, protect FROM spine.cards WHERE tenant_id = %s "
                "AND card_id = %s " + ("FOR UPDATE" if mint else "FOR NO KEY UPDATE"),
                (tenant_id, locator[0]))
    parent = cur.fetchone()
    if parent is None:
        raise LookupError(f"no parent for notice {notice_id!r} is readable in this tenant")
    cur.execute("SELECT card_id, audience_idx, harm_correction, state, approval_id "
                "FROM spine.notices WHERE tenant_id = %s AND notice_id = %s "
                "FOR NO KEY UPDATE", (tenant_id, notice_id))
    child = cur.fetchone()
    if child is None:
        raise LookupError(f"no notice {notice_id!r} is readable in this tenant")
    if child[:3] != locator:
        raise ValueError(f"notice {notice_id!r} changed identity while acquiring its parent")
    return LockedNotice(str(child[0]), *child[1:], *parent)
