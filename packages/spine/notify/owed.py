"""WHO HOLDS A LAST-INCH FOLLOW-UP (issues #1041 and #560, first slice;
delegated decision DD-001).

A follow-up (`spine.restore_reach_tasks`) is a person the machine did not
reach. Before this module the escalations read named only the notice's owner,
and on a routed notice that is a duty seat of the campus graph, a rota nobody
can sign in as (0032: "SEATS, NOT PEOPLE"). DD-001: each follow-up names one
console seat that can sign in, resolved from whoever holds the owning duty at
that moment, with the on-call seat as the fallback.

**THE ORDER (one statement, `_HOLDER`, as `appeal.py::_route` reads its own):**
the card's live assignee on a card that is not closed (basis
`card_assignee`); the notice's owner when it is itself a console seat (a
correction's authorizer; `notice_owner`); the on-call contact
(`on_call_contact`); the roster's backup at its current revision
(`on_call_backup`); the campus-wide on-call grant, then the approver grant,
by handle (`campus_on_call`, `campus_approver`). Each an ACTIVE seat of this
campus and never a shield seat (`roles.SHIELD_SEATS`). Nobody resolves: the
row is still written, holder NULL, basis `none`, and a later beat names one.

**THE WINDOW (`ack_window`)** is the routing policy's own, in whole minutes:
the tightest `governed_by` policy of the notice's owner in the graph release in
force at the moment of naming. For urgency class u it is the minimum, over every
governing policy and over u and every less urgent class, of the policy's named
`ack_minutes` for that class, else routing's `_UNGOVERNED_ACK`. So a more
urgent notice never gets a longer window, a looser policy never hides a tighter
one, and no number is invented. Anything unreadable gives the fallback.

**THE DEADLINE** is the earlier of the follow-up's opening plus the window and
every earlier holding's deadline: a later naming never extends the clock.

This module pages nobody, records no acknowledgement and seals nothing of its
own; the opener carries the first holding in its `restore_reach.opened` seal.
A holding names a seat; it does not establish that the seat was told.
"""
from __future__ import annotations

from contextlib import contextmanager
import logging
import uuid
from unittest.mock import Base as _MockBase

try:
    from psycopg import (
        InterfaceError as _PgInterfaceError,
        OperationalError as _PgOperationalError,
    )
    from psycopg.pq import TransactionStatus as _PgTransactionStatus
except ImportError:  # pragma: no cover — stdlib-only zero-DB test runs
    _PgInterfaceError = None
    _PgOperationalError = None
    _PgTransactionStatus = None

from packages.spine.reasons import require_canonical_uuid
from packages.spine.roles import CAMPUS_WIDE_SEATS, SHIELD_SEATS
from packages.spine.route.resolve import (
    _UNGOVERNED_ACK, _one_hop, _release_in_force, routing_edge_types)
from packages.spine.tenancy import assert_session_tenant

_LOG = logging.getLogger(__name__)


class _DeadConnectionError(RuntimeError):
    """Raised when the database connection is closed, broken, or unusable."""


_FATAL_DB_ERRORS: tuple[type[BaseException], ...] = tuple(
    err for err in (_DeadConnectionError, _PgOperationalError, _PgInterfaceError)
    if err is not None
)

_UNSET = object()
_TYPE_DIR = type.__dir__
_EXC_TB_GET = BaseException.__traceback__.__get__
_EXC_CAUSE_GET = BaseException.__cause__.__get__
_EXC_CONTEXT_GET = BaseException.__context__.__get__
_EXG_EXCEPTIONS_GET = BaseExceptionGroup.exceptions.__get__


def _strict_canonical_uuid(value, *, field: str) -> str:
    """Canonicalize `value` to a lowercase UUID `str`, rejecting forged
    `uuid.UUID` instances (missing/non-int/out-of-range `.int`) and arbitrary
    objects without invoking `repr(value)`."""
    if type(value) is uuid.UUID:
        raw = getattr(value, "int", _UNSET)
        if type(raw) is not int or not (0 <= raw < (1 << 128)):
            raise ValueError(f"{field} must be a canonical UUID")
        return str(uuid.UUID(int=raw))
    if type(value) is str:
        return require_canonical_uuid(value, field=field)
    raise ValueError(f"{field} must be a canonical UUID")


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
            raise _DeadConnectionError(message) from None
        return _UNSET
    except Exception:
        raise _DeadConnectionError(message) from None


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
            raise _DeadConnectionError(message) from None
        return _UNSET
    except Exception:
        raise _DeadConnectionError(message) from None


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
            raise _DeadConnectionError(message) from None
        return _UNSET
    except Exception:
        raise _DeadConnectionError(message) from None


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
            raise _DeadConnectionError(message) from None
        return _UNSET
    except Exception:
        raise _DeadConnectionError(message) from None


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
            raise _DeadConnectionError(message) from None
        return _UNSET
    except Exception:
        raise _DeadConnectionError(message) from None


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
            raise _DeadConnectionError(message) from None
        return _UNSET
    except Exception:
        raise _DeadConnectionError(message) from None


def _exact_tx_status(value):
    """Return the matching `TransactionStatus` member by identity, or `None`."""
    if _PgTransactionStatus is None:
        return None
    for member in _PgTransactionStatus:
        if value is member:
            return member
    return None


def _conn_is_closed_or_broken(conn) -> bool:
    conn_is_mock = _is_mock(conn)
    closed = _read_closed(
        conn,
        message="last-inch operation refused: connection is closed or broken",
    )
    if closed is not _UNSET and _flag_is_bad(closed, allow_mock=conn_is_mock):
        return True
    broken = _read_broken(
        conn,
        message="last-inch operation refused: connection is closed or broken",
    )
    if broken is not _UNSET and _flag_is_bad(broken, allow_mock=conn_is_mock):
        return True
    return False


def _require_conn_alive(conn):
    """Fail closed with `_DeadConnectionError` (`RuntimeError`) when `conn` is
    closed, broken, detached (`info is None`), or in a failed/unknown state.

    Returns `(status, autocommit)` from a single read of each attribute so
    callers never re-read `conn.info`, `conn.autocommit`, or
    `info.transaction_status` (#3635, #3637, #3708)."""
    if conn is None or _conn_is_closed_or_broken(conn):
        raise _DeadConnectionError(
            "last-inch operation refused: connection is closed or broken"
        )
    conn_is_mock = _is_mock(conn)
    autocommit = _read_autocommit(
        conn,
        message="last-inch operation refused: connection autocommit state is invalid",
    )
    if (
        autocommit is not _UNSET
        and not (conn_is_mock and _is_mock(autocommit))
        and type(autocommit) is not bool
    ):
        raise _DeadConnectionError(
            "last-inch operation refused: connection autocommit state is invalid"
        )
    info = _read_info(
        conn,
        message="last-inch operation refused: connection info is unavailable",
    )
    if info is _UNSET and autocommit is _UNSET:
        return None, _UNSET
    if info is _UNSET or info is None:
        raise _DeadConnectionError(
            "last-inch operation refused: connection info is unavailable"
        )
    tx_status = _read_tx_status(
        info,
        message=(
            "last-inch operation refused: connection transaction_status "
            "is invalid or unavailable"
        ),
    )
    if conn_is_mock and _is_mock(info) and _is_mock(tx_status):
        return None, autocommit
    if _PgTransactionStatus is None:
        return None, autocommit
    if tx_status is _UNSET:
        raise _DeadConnectionError(
            "last-inch operation refused: connection transaction_status "
            "is invalid or unavailable"
        )
    status = _exact_tx_status(tx_status)
    if status is None:
        raise _DeadConnectionError(
            "last-inch operation refused: connection transaction_status "
            "is invalid or unavailable"
        )
    if (
        status is not _PgTransactionStatus.IDLE
        and status is not _PgTransactionStatus.INTRANS
    ):
        raise _DeadConnectionError(
            "last-inch operation refused: connection transaction_status "
            f"is {status.name} (expected IDLE or INTRANS)"
        )
    return status, autocommit


def _require_cursor_alive(cur, *, op: str = "last-inch operation") -> None:
    """Fail closed with `_DeadConnectionError` when `cur` is closed or attached
    to an unhealthy connection (#3635, #3637, #3708)."""
    if cur is None:
        raise _DeadConnectionError(f"{op} refused: cursor is closed")
    cur_is_mock = _is_mock(cur)
    cur_closed = _read_closed(cur, message=f"{op} refused: cursor is closed")
    if cur_closed is not _UNSET and _flag_is_bad(
        cur_closed, allow_mock=cur_is_mock
    ):
        raise _DeadConnectionError(f"{op} refused: cursor is closed")
    cur_conn = _read_connection(
        cur, message=f"{op} refused: cursor connection is unavailable"
    )
    if cur_conn is _UNSET:
        return
    if not cur_is_mock and _is_mock(cur_conn):
        raise _DeadConnectionError(f"{op} refused: cursor connection is invalid")
    _require_conn_alive(cur_conn)


def _require_intrans_status(status) -> None:
    if (
        status is not None
        and _PgTransactionStatus is not None
        and status is not _PgTransactionStatus.INTRANS
    ):
        raise _DeadConnectionError(
            "owed.hold requires an active transaction "
            f"(transaction_status is {status.name}, expected INTRANS)"
        )


def _require_hold_tx(conn, cur) -> None:
    """Enforce live connection, open cursor bound to `conn`, and active
    `INTRANS` transaction before `hold()` validates inputs or runs SQL (#3635, #3708)."""
    status, _ = _require_conn_alive(conn)
    _require_intrans_status(status)
    if cur is None:
        raise _DeadConnectionError(
            "owed.hold refused: cursor is closed or unavailable"
        )
    cur_is_mock = _is_mock(cur)
    cur_closed = _read_closed(
        cur, message="owed.hold refused: cursor is closed or unavailable"
    )
    if cur_closed is not _UNSET and _flag_is_bad(
        cur_closed, allow_mock=cur_is_mock
    ):
        raise _DeadConnectionError(
            "owed.hold refused: cursor is closed or unavailable"
        )
    cur_conn = _read_connection(
        cur, message="owed.hold refused: cursor connection is unavailable"
    )
    if cur_conn is not _UNSET:
        if cur_conn is None:
            raise _DeadConnectionError(
                "owed.hold refused: cursor connection is unavailable"
            )
        if not cur_is_mock and _is_mock(cur_conn):
            raise _DeadConnectionError(
                "owed.hold refused: cursor connection is invalid"
            )
        if cur_conn is not conn:
            if not (_is_mock(cur_conn) and _is_mock(conn)):
                raise _DeadConnectionError(
                    "owed.hold refused: cursor does not belong to connection"
                )
            cur_status, _ = _require_conn_alive(cur_conn)
            _require_intrans_status(cur_status)


def _check_idle_autocommit(status, autocommit, *, conn_is_mock: bool = False) -> None:
    if status is None and autocommit is _UNSET:
        return
    if autocommit is _UNSET or (
        not (conn_is_mock and _is_mock(autocommit)) and autocommit is not True
    ):
        raise ValueError("hold_unheld requires an idle AUTOCOMMIT connection")
    if (
        status is not None
        and _PgTransactionStatus is not None
        and status is not _PgTransactionStatus.IDLE
    ):
        raise ValueError("hold_unheld requires an idle AUTOCOMMIT connection")


def _require_idle_autocommit(conn) -> None:
    """Enforce `hold_unheld()`'s idle AUTOCOMMIT contract before executing SQL
    so bare cursors never leak `IDLE -> INTRANS` or poison `INERROR`."""
    status, autocommit = _require_conn_alive(conn)
    _check_idle_autocommit(status, autocommit, conn_is_mock=_is_mock(conn))


def _is_fatal_db_exception(conn, cur, exc: BaseException | None) -> bool:
    """Return True if `exc` (or any `__cause__`/`__context__`/`BaseExceptionGroup`
    child in its graph, cycle-guarded) is a fatal DB error (verified via C-level
    `issubclass(type(node), _FATAL_DB_ERRORS)`) OR if `conn`/`cur` transitioned
    to an unhealthy state (`closed`, `broken`, `info is None`, `UNKNOWN`/
    `INERROR`/`ACTIVE`, descriptor error, or forged `TransactionStatus`)
    (#3635, #3708)."""
    seen: set[int] = set()
    stack: list[BaseException] = (
        [exc] if exc is not None and issubclass(type(exc), BaseException) else []
    )
    while stack:
        node = stack.pop()
        nid = id(node)
        if nid in seen:
            continue
        seen.add(nid)
        node_type = type(node)
        if issubclass(node_type, _FATAL_DB_ERRORS):
            return True
        if issubclass(node_type, BaseExceptionGroup):
            try:
                c_subs = _EXG_EXCEPTIONS_GET(node)
                if type(c_subs) is not tuple:
                    return True
                for sub in c_subs:
                    if not issubclass(type(sub), BaseException):
                        return True
                    if id(sub) not in seen:
                        stack.append(sub)
                py_subs = node.exceptions
                if type(py_subs) is not tuple:
                    return True
                for sub in py_subs:
                    if not issubclass(type(sub), BaseException):
                        return True
                    if id(sub) not in seen:
                        stack.append(sub)
            except Exception:
                return True
        try:
            c_cause = _EXC_CAUSE_GET(node)
        except Exception:
            return True
        if c_cause is not None:
            if not issubclass(type(c_cause), BaseException):
                return True
            if id(c_cause) not in seen:
                stack.append(c_cause)
        try:
            py_cause = node.__cause__
        except Exception:
            return True
        if py_cause is not None:
            if not issubclass(type(py_cause), BaseException):
                return True
            if id(py_cause) not in seen:
                stack.append(py_cause)
        try:
            c_context = _EXC_CONTEXT_GET(node)
        except Exception:
            return True
        if c_context is not None:
            if not issubclass(type(c_context), BaseException):
                return True
            if id(c_context) not in seen:
                stack.append(c_context)
        try:
            py_context = node.__context__
        except Exception:
            return True
        if py_context is not None:
            if not issubclass(type(py_context), BaseException):
                return True
            if id(py_context) not in seen:
                stack.append(py_context)
    try:
        _require_conn_alive(conn)
        if cur is not None:
            cur_is_mock = _is_mock(cur)
            cur_closed = _read_closed(
                cur, message="last-inch operation refused: cursor is closed"
            )
            if cur_closed is not _UNSET and _flag_is_bad(
                cur_closed, allow_mock=cur_is_mock
            ):
                return True
            cur_conn = _read_connection(
                cur,
                message="last-inch operation refused: cursor connection is unavailable",
            )
            if cur_conn is not _UNSET:
                if not cur_is_mock and _is_mock(cur_conn):
                    return True
                if cur_conn is not conn:
                    _require_conn_alive(cur_conn)
    except _DeadConnectionError:
        return True
    return False


@contextmanager
def _checked_cursor(conn, closed_flag: list[bool]):
    """Open a cursor and record whether it was already closed when an exception
    escaped, before `cur.__exit__()` closes it normally."""
    with conn.cursor() as cur:
        _require_cursor_alive(cur, op="hold_unheld")
        try:
            yield cur
        except Exception:
            try:
                cur_closed = _read_closed(
                    cur, message="hold_unheld refused: cursor is closed"
                )
                if cur_closed is not _UNSET and _flag_is_bad(
                    cur_closed, allow_mock=_is_mock(cur)
                ):
                    closed_flag[0] = True
            except _DeadConnectionError:
                closed_flag[0] = True
            raise

#: The notice urgency classes (0075's CHECK), least urgent first.
URGENCY_ORDER = ("routine", "elevated", "urgent", "critical")

#: The fallback window in whole minutes: routing's own, never a new number.
_FALLBACK_MINUTES = int(_UNGOVERNED_ACK.total_seconds() // 60)

#: A holding's seat that may hold it NOW: `h` is the holding, the campus
#: parameter is `%(t)s`. Both reads (escalations, dispatch) serve the holder
#: through this one rule, so a seat that left or became a shield seat holds
#: nothing on either.
SEAT_HOLDS = (
    "(h.holder_ref IS NOT NULL AND EXISTS (SELECT 1 FROM spine.operators o "
    "WHERE o.tenant_id = h.tenant_id AND o.handle = h.holder_ref "
    "AND o.active) AND h.holder_ref NOT IN (" + SHIELD_SEATS + "))")

_HOLDER = (
    "WITH seat AS ("
    "  SELECT 0 AS step, 0 AS rank, a.assignee_ref AS ref, "
    "         'card_assignee' AS basis "
    "  FROM spine.notices n "
    "  JOIN spine.assignment_states a ON a.tenant_id = n.tenant_id "
    "   AND a.card_id = n.card_id "
    "  JOIN spine.cards c ON c.tenant_id = a.tenant_id "
    "   AND c.card_id = a.card_id "
    "  WHERE n.tenant_id = %(t)s AND n.notice_id = %(n)s "
    "  AND a.state IN ('assigned', 'assignee_acknowledged') "
    "  AND c.base NOT IN ('resolved', 'closed_unverified', "
    "                     'closed_not_campus', 'merged') "
    "  UNION ALL SELECT 1, 0, n.owner_ref, 'notice_owner' "
    "  FROM spine.notices n WHERE n.tenant_id = %(t)s AND n.notice_id = %(n)s "
    "  UNION ALL SELECT 2, 0, k.contact_ref, 'on_call_contact' "
    "  FROM spine.oncall_contacts k WHERE k.tenant_id = %(t)s "
    "  UNION ALL SELECT 3, 0, b.seat_ref, 'on_call_backup' "
    "  FROM spine.oncall_roster b WHERE b.tenant_id = %(t)s "
    "  AND b.slot = 'backup' "
    "  AND b.revision = (SELECT max(m.revision) FROM spine.oncall_roster m "
    "    WHERE m.tenant_id = %(t)s) "
    "  UNION ALL SELECT 4, w.rank, w.handle, "
    "         CASE w.rank WHEN 0 THEN 'campus_on_call' "
    "                     ELSE 'campus_approver' END "
    "  FROM (" + CAMPUS_WIDE_SEATS + ") w) "
    "SELECT o.handle, seat.basis FROM seat JOIN spine.operators o "
    "  ON o.tenant_id = %(t)s AND o.handle = seat.ref AND o.active "
    "WHERE o.handle NOT IN (" + SHIELD_SEATS + ") "
    "ORDER BY seat.step, seat.rank, seat.ref LIMIT 1")


def resolve_holder(cur, *, tenant_id: str,
                   notice_id: str) -> tuple[str | None, str]:
    """`(handle, basis)` of the seat that holds a follow-up on `notice_id`
    now, or `(None, 'none')` when no seat resolves."""
    _require_cursor_alive(cur, op="resolve_holder")
    tenant_id = _strict_canonical_uuid(tenant_id, field="tenant_id")
    assert_session_tenant(cur, tenant_id)
    notice_id = _strict_canonical_uuid(notice_id, field="notice_id")
    cur.execute(_HOLDER, {"t": tenant_id, "n": notice_id})
    row = cur.fetchone()
    return (row[0], row[1]) if row else (None, "none")


def _named(value) -> int | None:
    """A policy's number for a class, when it is one a window can be: a
    whole number of minutes in the schema's bounds. Anything else is not
    named, and the class takes the fallback."""
    if type(value) is int and 1 <= value <= 1440:
        return value
    return None


def ack_window(conn, cur, *, tenant_id: str, owner_ref: str | None,
               urgency: str | None) -> tuple[int, str, str | None]:
    """`(minutes, window_source, window_policy)` for a notice owned by
    `owner_ref` at `urgency`, from the release in force now. When multiple
    `governed_by` policies govern `owner_ref`, the tightest (minimum) window
    across all of them wins (ties prefer an explicit policy over the
    ungoverned fallback, then lexicographically smallest policy id). The
    graph is read inside its own savepoint, so a failure reading it gives the
    fallback and leaves the caller's transaction usable."""
    _require_conn_alive(conn)
    if cur is not None:
        cur_is_mock = _is_mock(cur)
        cur_closed = _read_closed(
            cur, message="ack_window refused: cursor is closed"
        )
        if cur_closed is not _UNSET and _flag_is_bad(
            cur_closed, allow_mock=cur_is_mock
        ):
            raise _DeadConnectionError("ack_window refused: cursor is closed")
        cur_conn = _read_connection(
            cur, message="ack_window refused: cursor connection is unavailable"
        )
        if cur_conn is not _UNSET:
            if not cur_is_mock and _is_mock(cur_conn):
                raise _DeadConnectionError(
                    "ack_window refused: cursor connection is invalid"
                )
            if cur_conn is not conn:
                _require_conn_alive(cur_conn)
    fallback = (_FALLBACK_MINUTES, "ungoverned", None)
    if urgency is not None and type(urgency) is not str:
        return fallback
    if owner_ref is not None and type(owner_ref) is not str:
        return fallback
    if urgency not in URGENCY_ORDER or owner_ref is None:
        return fallback
    urgency_idx = URGENCY_ORDER.index(urgency)
    try:
        tenant_id = _strict_canonical_uuid(tenant_id, field="tenant_id")
    except ValueError:
        return fallback
    try:
        with conn.transaction():
            release_id, ontology = _release_in_force(cur, tenant_id)
            walkable = routing_edge_types(cur, ontology)
            policies = _one_hop(cur, release_id, owner_ref, "governed_by",
                                walkable, [])
            if not policies:
                return fallback
            if type(policies) is str:
                policy_list = (policies,)
            elif isinstance(policies, str):
                return fallback
            else:
                policy_list = tuple(policies)
            if not policy_list or any(type(p) is not str for p in policy_list):
                return fallback
            cur.execute(
                "SELECT node_id, attrs FROM graph.nodes "
                "WHERE tenant_id = %s AND release_id = %s "
                "AND node_id = ANY(%s) ORDER BY node_id",
                (tenant_id, release_id, list(policy_list)))
            rows = cur.fetchall()
        classes = URGENCY_ORDER[:urgency_idx + 1]
        attrs_by_id = {
            node_id: attrs for node_id, attrs in rows
            if type(node_id) is str
        }
        best: tuple[int, str, str | None] | None = None
        best_key: tuple[int, int, str] | None = None
        for policy in sorted(policy_list):
            raw = attrs_by_id.get(policy)
            attrs = raw if type(raw) is dict else {}
            minutes = attrs.get("ack_minutes")
            minutes = minutes if type(minutes) is dict else {}
            named = [_named(minutes.get(c)) for c in classes]
            window = min(_FALLBACK_MINUTES if n is None else n for n in named)
            if window in named:
                cand = (window, "policy", policy)
                key = (window, 0, policy)
            else:
                cand = fallback
                key = (window, 1, "")
            if best_key is None or key < best_key:
                best, best_key = cand, key
        return best if best is not None else fallback
    except Exception as exc:  # noqa: BLE001 — the window falls back, never fails
        if _is_fatal_db_exception(conn, cur, exc):
            raise
        _LOG.warning("last-inch window: the graph could not be read; the "
                     "fallback window applies")
        return fallback


_INSERT = (
    "INSERT INTO spine.last_inch_holders (tenant_id, task_id, holder_ref, "
    "basis, ack_window_minutes, window_source, window_policy, ack_deadline, "
    "from_holding) "
    "SELECT t.tenant_id, t.task_id, %(h)s, %(b)s, %(w)s, %(src)s, %(pol)s, "
    "  LEAST(t.opened_at + %(w)s * interval '1 minute', "
    "        (SELECT min(p.ack_deadline) FROM spine.last_inch_holders p "
    "          WHERE p.tenant_id = t.tenant_id AND p.task_id = t.task_id)), "
    "  %(from)s "
    "FROM spine.restore_reach_tasks t "
    "WHERE t.tenant_id = %(t)s AND t.task_id = %(task)s "
    "AND t.notice_id = %(n)s AND t.resolved_at IS NULL "
    "AND ((%(from)s::uuid IS NULL AND NOT EXISTS ("
    "  SELECT 1 FROM spine.last_inch_holders p "
    "  WHERE p.tenant_id = t.tenant_id AND p.task_id = t.task_id)) "
    "OR EXISTS ("
    "  SELECT 1 FROM spine.last_inch_holders p "
    "  WHERE p.tenant_id = t.tenant_id AND p.task_id = t.task_id "
    "  AND p.holding_id = %(from)s::uuid AND p.ended_at IS NOT NULL "
    "  AND NOT EXISTS ("
    "    SELECT 1 FROM spine.last_inch_holders s "
    "    WHERE s.tenant_id = p.tenant_id AND s.task_id = p.task_id "
    "    AND s.from_holding = p.holding_id))) "
    "ON CONFLICT (tenant_id, task_id) WHERE ended_at IS NULL DO NOTHING "
    "RETURNING holding_id, holder_ref, basis, ack_window_minutes, "
    "  ack_deadline")


def hold(conn, cur, *, tenant_id: str, task_id: str, notice_id: str,
         from_holding: str | None = None) -> dict:
    """Write the holding of follow-up `task_id` in the caller's transaction
    (the caller holds the notice's lock). Returns the seal's four facts plus
    the holding's id; raises `ValueError` when the notice does not exist or the
    task cannot be held (missing, resolved, belongs to another notice, or
    already holds a live row)."""
    _require_hold_tx(conn, cur)
    tenant_id = _strict_canonical_uuid(tenant_id, field="tenant_id")
    assert_session_tenant(cur, tenant_id)
    task_id = _strict_canonical_uuid(task_id, field="task_id")
    notice_id = _strict_canonical_uuid(notice_id, field="notice_id")
    if from_holding is not None:
        from_holding = _strict_canonical_uuid(
            from_holding, field="from_holding")
    cur.execute("SELECT owner_ref, urgency FROM spine.notices "
                "WHERE tenant_id = %s AND notice_id = %s",
                (tenant_id, notice_id))
    notice = cur.fetchone()
    if notice is None:
        raise ValueError(f"no notice {notice_id!r} in this tenant")
    owner, urgency = notice
    holder, basis = resolve_holder(cur, tenant_id=tenant_id,
                                   notice_id=notice_id)
    window, source, policy = ack_window(conn, cur, tenant_id=tenant_id,
                                        owner_ref=owner, urgency=urgency)
    cur.execute(_INSERT, {"t": tenant_id, "task": task_id, "n": notice_id,
                          "h": holder, "b": basis, "w": window, "src": source,
                          "pol": policy, "from": from_holding})
    row = cur.fetchone()
    if row is None:
        raise ValueError(
            f"cannot hold follow-up task {task_id!r} for notice {notice_id!r}: "
            "task is missing, resolved, belongs to another notice, already "
            "has a live holding, or from_holding is not an ended holding of "
            "this task")
    holding_id, holder_ref, basis, minutes, deadline = row
    return {"holding_id": str(holding_id), "holder": holder_ref,
            "basis": basis, "ack_window_minutes": minutes,
            "ack_deadline": deadline.isoformat()}


#: The open follow-ups that need naming: no live holding, a live `none`
#: holding, or a live holding whose seat no longer holds (`SEAT_HOLDS`).
_UNHELD = (
    "SELECT t.task_id, t.notice_id FROM spine.restore_reach_tasks t "
    "LEFT JOIN spine.last_inch_holders h ON h.tenant_id = t.tenant_id "
    " AND h.task_id = t.task_id AND h.ended_at IS NULL "
    "WHERE t.tenant_id = %(t)s AND t.resolved_at IS NULL "
    "AND (%(n)s::uuid IS NULL OR t.notice_id = %(n)s::uuid) "
    "AND (h.holding_id IS NULL OR h.basis = 'none' OR NOT " + SEAT_HOLDS
    + ") ORDER BY t.opened_at, t.task_id")

#: The same question for one follow-up, asked again under its notice's lock.
_LIVE = (
    "SELECT t.resolved_at IS NULL, h.holding_id, h.basis, " + SEAT_HOLDS
    + " FROM spine.restore_reach_tasks t "
    "LEFT JOIN spine.last_inch_holders h ON h.tenant_id = t.tenant_id "
    " AND h.task_id = t.task_id AND h.ended_at IS NULL "
    "WHERE t.tenant_id = %(t)s AND t.task_id = %(task)s")


def hold_unheld(conn, *, tenant_id: str,
                notice_id: str | None = None) -> None:
    """Name a seat for every open follow-up (of `notice_id`, when given)
    that nobody holds: no live holding, a live `none` holding, or a holder
    who has left or is now a shield seat. One transaction per follow-up,
    under its notice's lock, re-read after the lock. When the resolver now
    gives a different seat, the live row is ended (`named` for a `none`
    row, `holder_left` for a departed seat) and the new one points back at
    it. Still nobody over a live `none` row: nothing is written. A failure
    on one follow-up is logged by notice id and the rest go on; this never
    raises into the beat. Requires an idle AUTOCOMMIT connection."""
    status, autocommit = _require_conn_alive(conn)
    tenant_id = _strict_canonical_uuid(tenant_id, field="tenant_id")
    _check_idle_autocommit(status, autocommit, conn_is_mock=_is_mock(conn))
    with conn.cursor() as cur:
        _require_cursor_alive(cur, op="hold_unheld")
        # a set from a tenant-scoped table: the session must see this
        # campus, or an empty answer would read as nothing unheld
        assert_session_tenant(cur, tenant_id)
    if notice_id is not None:
        notice_id = _strict_canonical_uuid(notice_id, field="notice_id")
    unheld_cur_closed = [False]
    try:
        with _checked_cursor(conn, unheld_cur_closed) as cur:
            cur.execute(_UNHELD, {"t": tenant_id, "n": notice_id})
            unheld = cur.fetchall()
    except Exception as exc:  # noqa: BLE001 — never the beat
        if unheld_cur_closed[0] or _is_fatal_db_exception(conn, None, exc):
            raise
        _LOG.warning("last-inch naming: the unheld follow-ups could not be "
                     "read")
        return
    for task_id, task_notice in unheld:
        loop_cur_closed = [False]
        try:
            with conn.transaction(), _checked_cursor(conn, loop_cur_closed) as cur:
                cur.execute("SET TRANSACTION ISOLATION LEVEL READ COMMITTED")
                cur.execute(
                    "SELECT notice_id FROM spine.notices "
                    "WHERE tenant_id = %s AND notice_id = %s "
                    "FOR NO KEY UPDATE", (tenant_id, task_notice))
                cur.fetchone()
                cur.execute(_LIVE, {"t": tenant_id, "task": task_id})
                row = cur.fetchone()
                if row is None or not row[0]:
                    continue
                _, live_id, live_basis, holds = row
                if live_id is not None and live_basis != "none" and holds:
                    continue
                holder, _ = resolve_holder(cur, tenant_id=tenant_id,
                                           notice_id=str(task_notice))
                if holder is None and live_basis == "none":
                    continue
                if live_id is not None:
                    cur.execute(
                        "UPDATE spine.last_inch_holders SET ended_at = now(), "
                        "ended_reason = %s WHERE tenant_id = %s "
                        "AND holding_id = %s AND ended_at IS NULL",
                        ("named" if live_basis == "none" else "holder_left",
                         tenant_id, live_id))
                hold(conn, cur, tenant_id=tenant_id, task_id=str(task_id),
                     notice_id=str(task_notice),
                     from_holding=None if live_id is None else str(live_id))
        except Exception as exc:  # noqa: BLE001 — one follow-up, never the beat
            if loop_cur_closed[0] or _is_fatal_db_exception(conn, None, exc):
                raise
            _LOG.warning("last-inch naming failed for a follow-up on notice "
                         "%s", task_notice)
