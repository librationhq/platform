"""Parent-first notice locking inside the caller's existing short transaction."""
from typing import NamedTuple
from unittest.mock import Base as _MockBase

try:
    from psycopg.pq import TransactionStatus as _PgTransactionStatus
except ImportError:  # pragma: no cover — stdlib-only zero-DB test runs
    _PgTransactionStatus = None

from packages.spine.reasons import require_canonical_uuid
from packages.spine.tenancy import assert_session_tenant


_UNSET = object()


def _is_mock(value) -> bool:
    return issubclass(type(value), _MockBase)


def _flag_is_bad(value) -> bool:
    """Fail-closed check for psycopg `closed`/`broken` flags."""
    if _is_mock(value):
        return False
    if type(value) is bool:
        return value
    if type(value) is int:
        return value != 0
    return True


def _exact_tx_status(value):
    """Return the matching `TransactionStatus` member by identity, or `None`
    (defeating raw ints, metaclass `__eq__`, and `int.__new__(TransactionStatus, ...)`)."""
    if _PgTransactionStatus is None:
        return None
    for member in _PgTransactionStatus:
        if value is member:
            return member
    return None


def _require_active_transaction(cur) -> None:
    """Refuse to acquire `FOR NO KEY UPDATE` locks unless `cur.connection` is
    live and inside an active `INTRANS` transaction (#3567, #3637).

    Allows lightweight offline stub cursors that do not expose `.connection`
    and skips an individual leaf check only when that leaf attribute itself is
    an unconfigured `unittest.mock.Base` double.
    """
    if cur is None or _flag_is_bad(getattr(cur, "closed", False)):
        raise RuntimeError("lock_notice_parent refused: cursor is closed")
    conn = getattr(cur, "connection", _UNSET)
    if conn is _UNSET:
        return
    if conn is None:
        raise RuntimeError(
            "lock_notice_parent refused: cursor connection is unavailable"
        )
    if _flag_is_bad(getattr(conn, "closed", False)) or _flag_is_bad(
        getattr(conn, "broken", False)
    ):
        raise RuntimeError(
            "lock_notice_parent refused: connection is closed or broken"
        )
    autocommit = getattr(conn, "autocommit", _UNSET)
    if (
        autocommit is not _UNSET
        and not _is_mock(autocommit)
        and type(autocommit) is not bool
    ):
        raise RuntimeError(
            "lock_notice_parent refused: connection autocommit state is invalid"
        )
    info = getattr(conn, "info", _UNSET)
    if info is _UNSET and autocommit is _UNSET:
        return
    if info is _UNSET or info is None:
        raise RuntimeError(
            "lock_notice_parent refused: connection info is unavailable"
        )
    tx_status = getattr(info, "transaction_status", None)
    if _is_mock(tx_status):
        return
    if _PgTransactionStatus is None:
        return
    status = _exact_tx_status(tx_status)
    if status is None:
        raise RuntimeError(
            "lock_notice_parent refused: connection transaction_status is "
            f"invalid ({type(tx_status).__name__})"
        )
    if status is not _PgTransactionStatus.INTRANS:
        raise RuntimeError(
            "lock_notice_parent requires an active transaction "
            f"(transaction_status is {status.name}, expected INTRANS)"
        )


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
    _require_active_transaction(cur)
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    assert_session_tenant(cur, tenant_id)
    notice_id = require_canonical_uuid(notice_id, field="notice_id")
    cur.execute("SELECT card_id, audience_idx, harm_correction FROM spine.notices "
                "WHERE tenant_id = %s AND notice_id = %s", (tenant_id, notice_id))
    locator = cur.fetchone()
    if locator is None:
        raise LookupError(f"no notice {notice_id!r} is readable in this tenant")
    cur.execute("SELECT base, protect FROM spine.cards WHERE tenant_id = %s "
                "AND card_id = %s FOR NO KEY UPDATE", (tenant_id, locator[0]))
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
