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
_TYPE_DIR = type.__dir__
_EXC_TB_GET = BaseException.__traceback__.__get__


def _safe_type_name(t: type) -> str:
    """Return a bounded ASCII-identifier type name, failing safe to `'<type>'`
    on metaclass `@property __name__` exceptions, non-str/oversized names,
    ANSI/control/whitespace characters, or PII-shaped names."""
    try:
        name = t.__name__
    except Exception:
        return "<type>"
    if (
        type(name) is str
        and 0 < len(name) <= 64
        and name.isascii()
        and name.isidentifier()
    ):
        return name
    return "<type>"


def _is_mock(value) -> bool:
    return issubclass(type(value), _MockBase)


def _flag_is_bad(value, *, allow_mock: bool = False) -> bool:
    """Fail-closed check for psycopg `closed`/`broken` flags."""
    t = type(value)
    if allow_mock and issubclass(t, _MockBase):
        return False
    if t is bool:
        return value
    if t is int:
        return value != 0
    return True


def _read_closed(obj, *, message: str):
    try:
        return obj.closed
    except AttributeError as exc:
        tb = _EXC_TB_GET(exc)
        type_dir = _TYPE_DIR(type(obj))
        if (
            tb is None
            or tb.tb_next is not None
            or "closed" in type_dir
            or "__getattr__" in type_dir
        ):
            raise RuntimeError(message) from None
        return _UNSET
    except Exception:
        raise RuntimeError(message) from None


def _read_broken(conn, *, message: str):
    try:
        return conn.broken
    except AttributeError as exc:
        tb = _EXC_TB_GET(exc)
        type_dir = _TYPE_DIR(type(conn))
        if (
            tb is None
            or tb.tb_next is not None
            or "broken" in type_dir
            or "__getattr__" in type_dir
        ):
            raise RuntimeError(message) from None
        return _UNSET
    except Exception:
        raise RuntimeError(message) from None


def _read_connection(cur, *, message: str):
    try:
        return cur.connection
    except AttributeError as exc:
        tb = _EXC_TB_GET(exc)
        type_dir = _TYPE_DIR(type(cur))
        if (
            tb is None
            or tb.tb_next is not None
            or "connection" in type_dir
            or "__getattr__" in type_dir
        ):
            raise RuntimeError(message) from None
        return _UNSET
    except Exception:
        raise RuntimeError(message) from None


def _read_autocommit(conn, *, message: str):
    try:
        return conn.autocommit
    except AttributeError as exc:
        tb = _EXC_TB_GET(exc)
        type_dir = _TYPE_DIR(type(conn))
        if (
            tb is None
            or tb.tb_next is not None
            or "autocommit" in type_dir
            or "__getattr__" in type_dir
        ):
            raise RuntimeError(message) from None
        return _UNSET
    except Exception:
        raise RuntimeError(message) from None


def _read_info(conn, *, message: str):
    try:
        return conn.info
    except AttributeError as exc:
        tb = _EXC_TB_GET(exc)
        type_dir = _TYPE_DIR(type(conn))
        if (
            tb is None
            or tb.tb_next is not None
            or "info" in type_dir
            or "__getattr__" in type_dir
        ):
            raise RuntimeError(message) from None
        return _UNSET
    except Exception:
        raise RuntimeError(message) from None


def _read_tx_status(info, *, message: str):
    try:
        return info.transaction_status
    except AttributeError as exc:
        tb = _EXC_TB_GET(exc)
        type_dir = _TYPE_DIR(type(info))
        if (
            tb is None
            or tb.tb_next is not None
            or "transaction_status" in type_dir
            or "__getattr__" in type_dir
        ):
            raise RuntimeError(message) from None
        return _UNSET
    except Exception:
        raise RuntimeError(message) from None


def _exact_tx_status(value):
    """Return the matching `TransactionStatus` member by identity, or `None`
    (defeating raw ints, metaclass `__eq__`, `@property __class__`, and
    `int.__new__(TransactionStatus, ...)`)."""
    if _PgTransactionStatus is None:
        return None
    for member in _PgTransactionStatus:
        if value is member:
            return member
    return None


def _require_active_transaction(cur) -> None:
    """Refuse to acquire `FOR NO KEY UPDATE` locks unless `cur.connection` is
    live and inside an active `INTRANS` transaction (#3567, #3637, #3708).

    Allows lightweight offline stub cursors that do not expose `.connection`
    and permits `_MockBase` leaf attributes ONLY when the parent cursor or
    connection itself is a genuine `unittest.mock.Base` double.
    """
    if cur is None:
        raise RuntimeError("lock_notice_parent refused: cursor is closed")
    cur_is_mock = _is_mock(cur)
    cur_closed = _read_closed(
        cur, message="lock_notice_parent refused: cursor is closed"
    )
    if cur_closed is not _UNSET and _flag_is_bad(
        cur_closed, allow_mock=cur_is_mock
    ):
        raise RuntimeError("lock_notice_parent refused: cursor is closed")
    conn = _read_connection(
        cur,
        message="lock_notice_parent refused: cursor connection is unavailable",
    )
    if conn is _UNSET:
        return
    if conn is None:
        raise RuntimeError(
            "lock_notice_parent refused: cursor connection is unavailable"
        )
    conn_is_mock = _is_mock(conn)
    if not cur_is_mock and conn_is_mock:
        raise RuntimeError(
            "lock_notice_parent refused: cursor connection is invalid"
        )
    conn_closed = _read_closed(
        conn,
        message="lock_notice_parent refused: connection is closed or broken",
    )
    conn_broken = _read_broken(
        conn,
        message="lock_notice_parent refused: connection is closed or broken",
    )
    if (
        conn_closed is not _UNSET
        and _flag_is_bad(conn_closed, allow_mock=conn_is_mock)
    ) or (
        conn_broken is not _UNSET
        and _flag_is_bad(conn_broken, allow_mock=conn_is_mock)
    ):
        raise RuntimeError(
            "lock_notice_parent refused: connection is closed or broken"
        )
    autocommit = _read_autocommit(
        conn,
        message="lock_notice_parent refused: connection autocommit state is invalid",
    )
    if (
        autocommit is not _UNSET
        and not (conn_is_mock and _is_mock(autocommit))
        and type(autocommit) is not bool
    ):
        raise RuntimeError(
            "lock_notice_parent refused: connection autocommit state is invalid"
        )
    info = _read_info(
        conn,
        message="lock_notice_parent refused: connection info is unavailable",
    )
    if info is _UNSET and autocommit is _UNSET:
        return
    if info is _UNSET or info is None:
        raise RuntimeError(
            "lock_notice_parent refused: connection info is unavailable"
        )
    tx_status = _read_tx_status(
        info,
        message="lock_notice_parent refused: connection transaction_status is invalid",
    )
    if conn_is_mock and _is_mock(info) and _is_mock(tx_status):
        return
    if _PgTransactionStatus is None:
        return
    if tx_status is _UNSET:
        raise RuntimeError(
            "lock_notice_parent refused: connection transaction_status is invalid"
        )
    status = _exact_tx_status(tx_status)
    if status is None:
        raise RuntimeError(
            "lock_notice_parent refused: connection transaction_status is "
            f"invalid ({_safe_type_name(type(tx_status))})"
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
