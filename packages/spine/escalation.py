"""E5.3 FLOOR 4's ENGINE — the clock over waiting (Movement 2 of THE
THIRTEENTH COUNCIL, 2026-08-27).

The floor's operative clause: *"approval delay cannot become a quiet
veto: guidance blocked beyond the policy SLA forces a visible, logged
escalation."* Until this module, that sentence had no machinery — the
reckoning's H1: *"A gas-leak card drafted at 2:14 AM with the approver
asleep sits in `draft` forever; no one is told, and no one is told that
no one was told."* `spine.escalation_tasks` had zero writers and zero
readers since 0003 created it; `spine.cards.stale_pending` had never once
been true.

**THE THREE WRITES ARE ONE TRANSACTION, and they do NOT go through
`commit_action` — deliberately.** The stale acts move the `stale_pending`
axis, and `commit_action` writes only base/resolve/protect — driving them
through it would silently no-op the one axis they exist to move (its own
docstring now names this narrowness). **(R-1, 2026-09-24: the engine now
reads the whole card and writes overlay and `prior_terminal` too, and it
REFUSES an effect that moves this axis whole — the waiting task is this
module's to write — so the bypass stands, for that reason.)**
So the sweep performs Q-18's own
three writes directly: the SEAL (the waiting class's literal into
`event_staging`), the TASK (`spine.escalation_tasks`, idempotent under
0115's one-open-per-kind index), and the AXIS (`stale_pending = true`,
which 0115's `stale_blocks_terminals` CHECK makes a real wall: a card
carrying an open escalation cannot reach any terminal until a named human
answers the clock).

**~~WHAT THIS SWEEP DOES NOT MEASURE~~ — THE ACK ARM LIFTED
2026-08-28 (R-2):** the refusal above was written when nothing created
`spine.assignment_states` rows; `assign/store.py` now SEALS both acts,
so the assignment-ack clock is swept (the third arm below, clocked by
each row's own `ack_deadline`). The original sentence, kept for the
reason it was right: a sweep over a writerless table *would run
correctly over nothing and report a calm campus, "the most
dangerous possible lie."* The action and its literal are law; its sweep
arm lands with the assignment writer. Seed #16's correction clock waits
for its lane the same way. (The `pending_approval` state is NOT such a
lane: its writer `reassess_notice` has no production caller today, but
covering it costs one word in a query over a populated table with no
calm-campus risk — so it is swept, per D-081's one-class ruling, rather
than listed here.)

**THE CLOCKS WERE BORROWED, AND THE WINDOW HOUR CAME** (0115 → 0118):
no approval-SLA number was ever ratified when this engine shipped, so
the approval clock borrowed seed #12's RATIFIED ack pair (30 min urgent
/ 4 h routine) and the waiting-card clock borrowed seed #17's ratified
4 h — each row's `ratified_by` naming the borrow and promising his
numbers at the window hour as a version-2 row. **The sitting happened
(2026-08-28, in council): he RATIFIED the borrowed numbers as his own —
the values did not move, the authority did — and 0118 is the promised
version-2 row, re-witnessed live by the apply harness. Gate B revisits
with real volume.** An UNCLASSIFIED draft (urgency NULL) gets the URGENT
clock: the direction of error on an unknown band is toward the person
waiting. `elevated` takes the routine clock — the D-136 boundary put
`elevated` below `urgent`, and a machine may not re-litigate that line
here.
"""
from __future__ import annotations

import json
import re
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from functools import partial
from unittest.mock import Base as _MockBase

try:
    import psycopg as _psycopg
    from psycopg import IsolationLevel as _PgIsolationLevel
    from psycopg.pq import TransactionStatus as _PgTransactionStatus
    _TX_IDLE = _PgTransactionStatus.IDLE
    _TX_INTRANS = _PgTransactionStatus.INTRANS
    _TX_STATUS_NAMES: tuple[tuple[object, str], ...] = (
        (_PgTransactionStatus.IDLE, "IDLE"),
        (_PgTransactionStatus.ACTIVE, "ACTIVE"),
        (_PgTransactionStatus.INTRANS, "INTRANS"),
        (_PgTransactionStatus.INERROR, "INERROR"),
        (_PgTransactionStatus.UNKNOWN, "UNKNOWN"),
    )
    _ISO_NAMES: tuple[tuple[object, str], ...] = (
        (_PgIsolationLevel.READ_UNCOMMITTED, "READ_UNCOMMITTED"),
        (_PgIsolationLevel.READ_COMMITTED, "READ_COMMITTED"),
        (_PgIsolationLevel.REPEATABLE_READ, "REPEATABLE_READ"),
        (_PgIsolationLevel.SERIALIZABLE, "SERIALIZABLE"),
    )
except Exception:  # pragma: no cover
    _psycopg = None
    _PgIsolationLevel = None
    _PgTransactionStatus = None
    _TX_IDLE = None
    _TX_INTRANS = None
    _TX_STATUS_NAMES = ()
    _ISO_NAMES = ()


def _tx_status_label(status: object) -> str:
    for singleton, label in _TX_STATUS_NAMES:
        if status is singleton:
            return label
    return "invalid"


def _isolation_level_label(level: object) -> str:
    for singleton, label in _ISO_NAMES:
        if level is singleton:
            return label
    return "invalid"

from packages.spine.reasons import (
    has_visible_character,
    require_canonical_uuid,
    require_visible_single_line,
)
from packages.spine.roles import (
    is_canonical_operator_handle,
    require_active_non_shield_operator,
)
from packages.spine.statespec.model import TERMINALS
from packages.spine.store.envelope import _ERASED_KEY_OF_REPORT_SQL
from packages.spine.tenancy import assert_session_tenant
from packages.spine.work import each, raise_first

_MAX_PG_TZ_OFFSET = timedelta(hours=15, minutes=59)
_MISSING = object()
_ATTR_ERR = object()
_TYPE_DIR = type.__dir__
#: Printable non-whitespace ASCII identifier (1-64 chars) for `escalation_tasks.kind` (#3584).
_TASK_KIND_RE = re.compile(r"^[!-~]{1,64}\Z", re.ASCII)


def _is_mock_obj(obj: object) -> bool:
    """C-level `unittest.mock.Base` check immune to `@property __class__` spoofing."""
    return _MockBase is not None and issubclass(type(obj), _MockBase)


def _classify_attr_error(obj: object, attr: str, exc: AttributeError) -> object:
    """Distinguish a genuinely absent attribute (`_MISSING`) from a failing
    descriptor, unset `__slots__`, custom attribute lookup, or custom
    `__getattr__` (`_ATTR_ERR`) without bypassing the route census."""
    cls = type(obj)
    try:
        if attr in _TYPE_DIR(cls):
            return _ATTR_ERR
    except Exception:  # noqa: BLE001
        return _ATTR_ERR
    if not _is_mock_obj(obj):
        tb = exc.__traceback__
        if tb is not None and tb.tb_next is not None:
            return _ATTR_ERR
        try:
            if "__getattr__" in _TYPE_DIR(cls):
                return _ATTR_ERR
        except Exception:  # noqa: BLE001
            return _ATTR_ERR
    return _MISSING


def _get_closed(obj: object) -> object:
    try:
        return obj.closed
    except AttributeError as exc:
        return _classify_attr_error(obj, "closed", exc)
    except Exception:  # noqa: BLE001
        return _ATTR_ERR


def _get_broken(obj: object) -> object:
    try:
        return obj.broken
    except AttributeError as exc:
        return _classify_attr_error(obj, "broken", exc)
    except Exception:  # noqa: BLE001
        return _ATTR_ERR


def _get_execute(obj: object) -> object:
    try:
        return obj.execute
    except AttributeError as exc:
        return _classify_attr_error(obj, "execute", exc)
    except Exception:  # noqa: BLE001
        return _ATTR_ERR


def _get_connection(obj: object) -> object:
    try:
        return obj.connection
    except AttributeError as exc:
        return _classify_attr_error(obj, "connection", exc)
    except Exception:  # noqa: BLE001
        return _ATTR_ERR


def _get_autocommit(obj: object) -> object:
    try:
        return obj.autocommit
    except AttributeError as exc:
        return _classify_attr_error(obj, "autocommit", exc)
    except Exception:  # noqa: BLE001
        return _ATTR_ERR


def _get_info(obj: object) -> object:
    try:
        return obj.info
    except AttributeError as exc:
        return _classify_attr_error(obj, "info", exc)
    except Exception:  # noqa: BLE001
        return _ATTR_ERR


def _get_transaction_status(obj: object) -> object:
    try:
        return obj.transaction_status
    except AttributeError as exc:
        return _classify_attr_error(obj, "transaction_status", exc)
    except Exception:  # noqa: BLE001
        return _ATTR_ERR


def _get_transaction(obj: object) -> object:
    try:
        return obj.transaction
    except AttributeError as exc:
        return _classify_attr_error(obj, "transaction", exc)
    except Exception:  # noqa: BLE001
        return _ATTR_ERR


def _get_cursor(obj: object) -> object:
    try:
        return obj.cursor
    except AttributeError as exc:
        return _classify_attr_error(obj, "cursor", exc)
    except Exception:  # noqa: BLE001
        return _ATTR_ERR


def _check_flag_value(
    val: object,
    *,
    action: str,
    label: str,
    attr: str,
    allow_mock: bool,
) -> None:
    """Fail-closed check on a single-read `closed`/`broken` value (#3584, #3585)."""
    if val is _ATTR_ERR:
        raise RuntimeError(f"{action} refused: {label} is unavailable")
    if val is _MISSING or val is False or (type(val) is int and val == 0):
        return
    if allow_mock and _is_mock_obj(val):
        return
    if val is True:
        raise RuntimeError(f"{action} refused: {label} is {attr}")
    raise RuntimeError(f"{action} refused: {label} has invalid {attr} state")


def _validate_task_kind(kind: object) -> str:
    """Validate `escalation_tasks.kind` before any SQL (#3584): exact `str`,
    1-64 printable non-whitespace ASCII characters, refusing empty, whitespace,
    invisible fillers, controls, bidi overrides, lone surrogates, and non-str
    values without invoking `repr()`."""
    if type(kind) is not str or _TASK_KIND_RE.fullmatch(kind) is None:
        raise ValueError(
            "escalation task kind must be a non-empty printable ASCII "
            "identifier (1-64 chars, no whitespace, controls, or invisibles)"
        )
    return kind


def _require_active_transaction(cur) -> None:
    """Enforce live cursor/connection health and active `INTRANS` state before
    `open_task()` executes its two statements (#3584)."""
    if cur is None:
        raise RuntimeError("open_task refused: cursor is unavailable")
    cur_is_mock = _is_mock_obj(cur)
    cur_closed = _get_closed(cur)
    _check_flag_value(
        cur_closed,
        action="open_task",
        label="cursor",
        attr="closed",
        allow_mock=cur_is_mock,
    )
    exec_fn = _get_execute(cur)
    if exec_fn is _ATTR_ERR or not callable(exec_fn):
        raise RuntimeError("open_task refused: cursor execute is not callable")
    conn = _get_connection(cur)
    if conn is _ATTR_ERR:
        raise RuntimeError(
            "open_task refused: cursor connection is unavailable"
        )
    if conn is _MISSING:
        return
    if conn is None:
        raise RuntimeError("open_task refused: cursor connection is unavailable")
    conn_is_mock = _is_mock_obj(conn)
    conn_closed = _get_closed(conn)
    _check_flag_value(
        conn_closed,
        action="open_task",
        label="connection",
        attr="closed",
        allow_mock=conn_is_mock,
    )
    conn_broken = _get_broken(conn)
    _check_flag_value(
        conn_broken,
        action="open_task",
        label="connection",
        attr="broken",
        allow_mock=conn_is_mock,
    )
    autocommit = _get_autocommit(conn)
    if autocommit is _ATTR_ERR:
        raise RuntimeError(
            "open_task refused: connection autocommit state is unavailable"
        )
    if autocommit is not _MISSING and type(autocommit) is not bool:
        if not (conn_is_mock and _is_mock_obj(autocommit)):
            raise RuntimeError(
                "open_task refused: connection autocommit state is invalid"
            )
    info = _get_info(conn)
    if info is _ATTR_ERR:
        raise RuntimeError(
            "open_task refused: connection info is unavailable"
        )
    if info is _MISSING:
        if autocommit is _MISSING:
            return
        raise RuntimeError("open_task refused: connection info is unavailable")
    if info is None:
        raise RuntimeError("open_task refused: connection info is unavailable")
    info_is_mock = conn_is_mock and _is_mock_obj(info)
    tx_status = _get_transaction_status(info)
    if tx_status is _ATTR_ERR:
        raise RuntimeError(
            "open_task refused: connection transaction_status is unavailable"
        )
    if info_is_mock and _is_mock_obj(tx_status):
        return
    if _PgTransactionStatus is None:
        if tx_status is _MISSING or tx_status is None:
            return
        raise RuntimeError(
            "open_task refused: connection transaction_status is invalid"
        )
    if type(tx_status) is not _PgTransactionStatus:
        raise RuntimeError(
            "open_task refused: connection transaction_status is invalid "
            f"({type(tx_status).__name__})"
        )
    if tx_status is not _TX_INTRANS:
        raise RuntimeError(
            "open_task requires an active transaction "
            f"(transaction_status is {_tx_status_label(tx_status)}, "
            "expected INTRANS)"
        )


@contextmanager
def _read_snapshot(conn, *, require_repeatable_intrans: bool = True):
    """Run escalation read queries inside ONE atomic snapshot without leaking
    an uncommitted transaction (#3291, #3585).

    - ``conn is None``, bad/truthy ``closed``/``broken``, missing/invalid
      ``info``/``autocommit``/``transaction_status``, forged enum instances,
      ``@property __class__`` mock spoofs, or live status outside
      ``IDLE``/``INTRANS`` (``INERROR``, ``ACTIVE``, ``UNKNOWN``): fails closed
      with ``RuntimeError`` without calling ``repr()`` on untrusted values.
    - ``IDLE`` (both ``autocommit=False`` and ``autocommit=True``): enters a
      ``REPEATABLE READ, READ ONLY`` transaction via ``conn.transaction()``,
      returning ``conn`` cleanly to ``IDLE`` on success, empty result, or
      exception.
    - ``INTRANS`` (caller-owned transaction): when ``require_repeatable_intrans``
      is ``True`` (default), verifies ``SHOW transaction_isolation`` is
      ``'repeatable read'`` or ``'serializable'`` (failing closed with
      ``RuntimeError`` under ``READ COMMITTED``, while tolerating offline
      non-psycopg stubs). Callers that explicitly enforce ``READ COMMITTED``
      (``sweep_appeal_clocks``, #3200) pass ``require_repeatable_intrans=False``.
    - Lightweight offline test doubles (neither ``.info`` nor ``.autocommit``)
      and direct ``unittest.mock.Base`` leaves: yields directly.
    """
    if conn is None:
        raise RuntimeError("escalation read refused: connection is unavailable")
    conn_is_mock = _is_mock_obj(conn)
    conn_closed = _get_closed(conn)
    _check_flag_value(
        conn_closed,
        action="escalation read",
        label="connection",
        attr="closed",
        allow_mock=conn_is_mock,
    )
    conn_broken = _get_broken(conn)
    _check_flag_value(
        conn_broken,
        action="escalation read",
        label="connection",
        attr="broken",
        allow_mock=conn_is_mock,
    )
    autocommit = _get_autocommit(conn)
    if autocommit is _ATTR_ERR:
        raise RuntimeError(
            "escalation read refused: connection autocommit state is unavailable"
        )
    if autocommit is not _MISSING and type(autocommit) is not bool:
        if not (conn_is_mock and _is_mock_obj(autocommit)):
            raise RuntimeError(
                "escalation read refused: connection autocommit state is invalid"
            )
    info = _get_info(conn)
    if info is _ATTR_ERR:
        raise RuntimeError(
            "escalation read refused: connection info is unavailable"
        )
    if info is _MISSING:
        if autocommit is _MISSING:
            yield False
            return
        raise RuntimeError(
            "escalation read refused: connection info is unavailable"
        )
    if info is None:
        raise RuntimeError(
            "escalation read refused: connection info is unavailable"
        )
    info_is_mock = conn_is_mock and _is_mock_obj(info)
    tx_status = _get_transaction_status(info)
    if tx_status is _ATTR_ERR:
        raise RuntimeError(
            "escalation read refused: connection transaction_status is unavailable"
        )
    if info_is_mock and _is_mock_obj(tx_status):
        yield False
        return
    if _PgTransactionStatus is None:
        if tx_status is _MISSING or tx_status is None:
            yield False
            return
        raise RuntimeError(
            "escalation read refused: connection transaction_status is invalid"
        )
    if type(tx_status) is not _PgTransactionStatus:
        raise RuntimeError(
            "escalation read refused: connection transaction_status is invalid "
            f"({type(tx_status).__name__})"
        )
    if tx_status is _TX_IDLE:
        if type(autocommit) is not bool:
            raise RuntimeError(
                "escalation read refused: connection autocommit state is invalid"
            )
        tx_fn = _get_transaction(conn)
        cursor_fn = _get_cursor(conn)
        if tx_fn is _ATTR_ERR or cursor_fn is _ATTR_ERR:
            raise RuntimeError(
                "escalation read refused: connection transaction/cursor is unavailable"
            )
        if not callable(tx_fn) or not callable(cursor_fn):
            raise RuntimeError(
                "escalation read refused: IDLE connection must provide callable "
                "transaction() and cursor()"
            )
        with tx_fn():
            with cursor_fn() as cur:
                cur.execute(
                    "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY"
                )
            yield True
        return
    if tx_status is _TX_INTRANS:
        if require_repeatable_intrans:
            cursor_fn = _get_cursor(conn)
            if cursor_fn is _ATTR_ERR or not callable(cursor_fn):
                raise RuntimeError(
                    "escalation read refused: connection cursor is unavailable"
                )
            with cursor_fn() as cur:
                cur.execute("SHOW transaction_isolation")
                row = cur.fetchone()
            if conn_is_mock and (row is None or _is_mock_obj(row)):
                yield False
                return
            if (type(row) is not tuple and type(row) is not list) or len(row) == 0:
                raise RuntimeError(
                    "escalation read refused: active transaction isolation is "
                    "unavailable"
                )
            iso = row[0]
            if conn_is_mock and _is_mock_obj(iso):
                yield False
                return
            if type(iso) is not str or iso not in (
                "repeatable read",
                "serializable",
            ):
                got = (
                    iso
                    if type(iso) is str
                    and iso in ("read committed", "read uncommitted")
                    else type(iso).__name__
                )
                raise RuntimeError(
                    "escalation read refused: active transaction isolation is "
                    f"{got!r} (expected 'repeatable read' or 'serializable')"
                )
        yield False
        return
    raise RuntimeError(
        "escalation read refused: connection transaction_status is "
        f"{_tx_status_label(tx_status)} (expected IDLE or INTRANS)"
    )


class _IsolationError(ValueError):
    """Raised when `sweep_appeal_clocks` is invoked outside READ COMMITTED."""


def _is_fatal_world_error(conn, exc: BaseException) -> bool:
    """Return True iff `exc` signals a closed/broken DB connection or fatal
    environment outage (`InterfaceError`, `OSError`, `MemoryError`) (#3471)."""
    if (getattr(conn, "closed", False) is True
            or getattr(conn, "broken", False) is True):
        return True
    if _psycopg is not None and isinstance(exc, _psycopg.InterfaceError):
        return True
    return isinstance(exc, (OSError, MemoryError))


def _require_read_committed(cur, *, conn=None, default_only: bool = False) -> None:
    """Enforce READ COMMITTED isolation for `sweep_appeal_clocks` (#3200).

    Verifies both psycopg3's client-side `conn.isolation_level` (when set) and
    PostgreSQL's server-side `SHOW transaction_isolation` (or
    `SHOW default_transaction_isolation` when inside `_read_snapshot`'s
    temporary `REPEATABLE READ, READ ONLY` pre-loop transaction).
    """
    if conn is not None and _PgIsolationLevel is not None:
        conn_iso = getattr(conn, "isolation_level", None)
        if (type(conn_iso) is _PgIsolationLevel
                and conn_iso is not _PgIsolationLevel.READ_COMMITTED):
            raise _IsolationError(
                "sweep_appeal_clocks requires READ COMMITTED isolation "
                f"(got isolation_level={_isolation_level_label(conn_iso)}) so "
                "concurrent appeal answers cannot hide behind a stale snapshot"
            )
    stmt = (
        "SHOW default_transaction_isolation"
        if default_only
        else "SHOW transaction_isolation"
    )
    cur.execute(stmt)
    row = cur.fetchone()
    if (type(row) is not tuple and type(row) is not list) or len(row) == 0:
        isolation = None
    else:
        isolation = row[0]
    if type(isolation) is not str or isolation != "read committed":
        got = (
            isolation
            if type(isolation) is str
            and isolation in (
                "read uncommitted",
                "repeatable read",
                "serializable",
            )
            else type(isolation).__name__
        )
        raise _IsolationError(
            "sweep_appeal_clocks requires READ COMMITTED isolation "
            f"(got {got!r}) so concurrent appeal answers cannot hide behind "
            "a stale snapshot"
        )


def _normalize_opened_at(opened_at: object) -> datetime | None:
    """Validate and materialize ``opened_at`` to an exact UTC ``datetime``.

    Calls ``utcoffset()`` at most once (defeating flipping ``tzinfo``
    implementations), converts ``TypeError``/``ValueError``/``OverflowError``
    from hostile ``tzinfo`` implementations (such as ``BadTypeTz``) into
    ``ValueError`` (#3584), requires exact ``type(offset) is timedelta`` within
    PostgreSQL's ``[-15:59, +15:59]`` offset range, and converts ``OverflowError``
    on extreme boundary timestamps to ``ValueError`` (#3293).
    """
    if opened_at is None:
        return None
    if type(opened_at) is not datetime or opened_at.tzinfo is None:
        raise ValueError("opened_at must be a timezone-aware exact datetime")
    try:
        offset = opened_at.utcoffset()
    except Exception:  # noqa: BLE001
        raise ValueError(
            "opened_at must be a timezone-aware exact datetime"
        ) from None
    if type(offset) is not timedelta:
        raise ValueError("opened_at must be a timezone-aware exact datetime")
    if offset < -_MAX_PG_TZ_OFFSET or offset > _MAX_PG_TZ_OFFSET:
        raise ValueError(
            "opened_at must be a timezone-aware exact datetime with UTC "
            "offset within [-15:59, +15:59]"
        )
    try:
        return opened_at.replace(tzinfo=timezone.utc) - offset
    except OverflowError:
        raise ValueError(
            "opened_at must be a timezone-aware exact datetime representable "
            "in UTC"
        ) from None

#: The waiting classes this sweep clocks, and the literal each seals.
#: `notice_draft` rides `notice.stale_escalated` (floor 4's approval
#: clock, carried by the statespec's `notice_stale`); the card classes
#: ride `report.stale_escalated` (`stale_escalate`'s own literal — the
#: sweep's set GREW past the statespec guard's, lawfully: the three
#: writes bypass `commit_action` by this module's own header, so the
#: guard never binds the sweep, and each joiner carries its ruling).
#: 'understanding' joined 2026-08-28 (R-1 — the claim REWRITTEN after
#: the door caught a stale cause: the dirty prompt was F-11-cured into
#: `triage_review` a fortnight before this arc). What actually rests
#: here is the CRASH-STRAND — process death mid-pass, a failed
#: best-effort landing, or the seal/advance gap the worker now recovers
#: narrowly — and a healthy pass is seconds, so the ratified 240 minutes
#: can only ever catch a strand. The worker re-picks the base each beat
#: WHERE THE UNDERSTANDING SEAM IS CONFIGURED; on a campus whose seam is
#: down (organ 1 reports `unconfigured` and picks nothing) THIS CLOCK IS
#: THE ONLY COVER — which is the floor working, not a gap: silence
#: noticed, a human told.
#: 'triaged' joined 2026-08-29 (the 4AM council's R-1 ruling: "(a) the
#: waiting-clock arm", the founder's word the R-1 docket required —
#: "widening a ratified clock's scope over a pre-existing population
#: needs his word"). What rests here is R-1's OWN LIMBO: a
#: narrow-recovered card lands in unratified-`triaged` — counted by
#: organ 6, worked by nothing, ~~reachable by no human lever~~ — and,
#: per W14-4's no-re-zero law, its BIRTH age is the age; a ratified card
#: that routes onward leaves this base in seconds, so the 240-minute
#: clock can only ever catch a card nobody is moving, of either
#: flavor. The floor tells a human; the human's levers stay the
#: ratify/override paths their own laws name.
#: THE STRIKE ABOVE, DATED: ~~"reachable by no human lever"~~ — RETIRED
#: 2026-08-29 by BOOK_DELTAS_3 row 5's own ratified cure, the very widen
#: this clause was the whole premise for. `operator_ratify` is now
#: lawful FROM `triaged` (`statespec/model.py`'s `operator_ratify` guard,
#: `s.base in (Base.TRIAGE_REVIEW, Base.TRIAGED)`; `triage/ratify.py`'s
#: `_RATIFY_BASES = _lawful_bases("operator_ratify")`), so a named human
#: HAS a lever here. Struck and kept, never deleted: the clause was true
#: until the widen landed, and it is the reason the widen exists.
#: STILL NOT CURED, so do not read the strike as more than it is:
#: ratifying closes NO escalation task — only `resolve_stale_task`
#: below writes `resolved_at` — and it does not move the card off this
#: base, because organ 6's calendar seam reports `unconfigured` on every
#: campus (witnessed by `test_triage_exits.py`'s
#: `test_the_organ_says_UNCONFIGURED_rather_than_a_QUIET_ZERO`). The
#: 30-second resolve/re-open race is untouched for the CLOSING path.
#: CITED BY NAME, NOT BY LINE, 2026-08-29: a bare line number in a
#: correction block is the third stale cite this campaign has minted
#: inside a document written to prosecute stale cites. The symbol
#: survives the drift; the number does not.
_CARD_WAITING_BASES = ("received", "understanding", "triage_review",
                       "routing_exception", "triaged")
_TERMINAL_CARD_BASES = frozenset(b.value for b in TERMINALS)

#: THE HANDOFF WAIT'S CADENCE, ratified (ruling 189 of 2026-09-30,
#: `exchange/RULINGS_2026-09-30.md:428`; Registry row 15): a claimed
#: owner of a manual emergency episode has two minutes from the claim, and
#: from each of the first three human-recorded attempts after it, to act
#: again; the fourth does not reset it (the rung is spent).
# ponytail: constants, not a read of 0127's settings row — that row does not
# carry these values until the 0127 amendment ruling 189 names writes them;
# read them from it then.
HANDOFF_MINUTES_PER_CONTACT = 2
HANDOFF_ATTEMPTS_PER_RUNG = 3
#: The task for an emergency whose page can reach nobody. A kind of its own:
#: one open task per card and kind (0115), so under `handoff_unconfirmed` it
#: would silence the clock on a claimer who then falls silent. `paging` leaves
#: it out: the handoff's own page goes out as soon as a contact exists.
UNPAGED_KIND = "handoff_unpaged"


def _clock_minutes(cur, key: str) -> dict:
    cur.execute(
        "SELECT value FROM spine.send_policy WHERE policy_key = %s "
        "ORDER BY version DESC LIMIT 1", (key,))
    row = cur.fetchone()
    if row is None:
        # LOUD, never a quiet zero: a missing clock row means the sweep
        # cannot know what "too long" is, and guessing would be the
        # machine inventing a floor's number.
        raise LookupError(
            f"send_policy carries no {key!r} row — the floor-4 clock is "
            "unconfigured and this sweep refuses to guess a number")
    return row[0]


def _silent_claims(cur, tenant_id: str, card_id=None) -> list:
    """The emergencies a named human claimed two minutes ago or more, not
    manual yet, on a campus with no on-call contact: the shape of
    `_untold_handoffs`, from the claim. The claim ended that clock, and the one
    on a manual handoff has not begun; a callback that is never sealed or a
    send freeze can keep it from beginning. An automatic contact made in the
    last two minutes stands for the claimer. A task about her that was still
    open when the two minutes were over has said it."""
    # However long the campus's history is, its older facts and tasks are not
    # read for each one that waits, also on tables that the server has not
    # analysed yet, as after a restore. A literal in a SELECT of its own leaves
    # only the index by card: 0127's index on these facts would read the whole
    # campus's for every card. Her tasks are found by the ids that `_open` seals
    # with them, because no index finds an answered task by its card. An id that
    # is none is passed over: its row can never be taken out, and the cast would
    # stop this clock.
    cur.execute(
        "SELECT h.card_id, h.episode_id, k.at, "
        "  k.at + make_interval(mins => %s) "
        "FROM spine.emergency_handoffs h "
        "JOIN spine.cards c ON c.tenant_id = h.tenant_id "
        "  AND c.card_id = h.card_id "
        "CROSS JOIN LATERAL (SELECT max(s.created_at) AS at "
        "  FROM spine.event_staging s WHERE s.tenant_id = h.tenant_id "
        "  AND s.card_id = h.card_id "
        "  AND s.literal = (SELECT 'redirect.handoff_progress') "
        "  AND s.payload->>'episode_id' = h.episode_id::text "
        "  AND s.payload->>'operation' = 'owner_claimed') k "
        "WHERE h.tenant_id = %s "
        + ("" if card_id is None else "AND h.card_id = %s ") +
        "  AND h.phase NOT IN ('manual_required', 'human_confirmed') "
        "  AND c.overlay IN ('engaged', 'contact_attempted') "
        "  AND k.at + make_interval(mins => %s) < now() "
        "  AND NOT EXISTS (SELECT 1 FROM spine.oncall_contacts o "
        "    WHERE o.tenant_id = %s) "
        "  AND NOT EXISTS (SELECT 1 FROM spine.emergency_handoff_attempts x "
        "    WHERE x.tenant_id = h.tenant_id AND x.episode_id = h.episode_id "
        "    AND x.entry_at > now() - make_interval(mins => %s)) "
        "  AND coalesce((SELECT max(coalesce(t.resolved_at, 'infinity')) "
        "    FROM spine.escalation_tasks t WHERE t.tenant_id = h.tenant_id "
        "    AND t.task_id = ANY (ARRAY(SELECT CASE WHEN "
        "      pg_input_is_valid(e.payload->>'task_id', 'uuid') "
        "      THEN (e.payload->>'task_id')::uuid END "
        "      FROM spine.event_staging e WHERE e.tenant_id = h.tenant_id "
        "      AND e.card_id = h.card_id "
        "      AND e.literal = (SELECT 'report.stale_escalated') "
        "      AND e.payload->>'kind' IN ('handoff_unconfirmed', %s)))), "
        "    '-infinity') < k.at + make_interval(mins => %s) "
        "ORDER BY k.at, h.episode_id",
        (HANDOFF_MINUTES_PER_CONTACT, tenant_id,
         *(() if card_id is None else (card_id,)), HANDOFF_MINUTES_PER_CONTACT,
         tenant_id, HANDOFF_MINUTES_PER_CONTACT, UNPAGED_KIND,
         HANDOFF_MINUTES_PER_CONTACT))
    return cur.fetchall()


def _untold_handoffs(cur, tenant_id: str, card_id=None) -> list:
    """The emergencies whose page is owed and can reach nobody: no page, no
    on-call contact, no named human's claim, and the handoff's own clock run
    out. One row each: card, episode, when it began, when it was due.

    "Owed" is the handoff organ's own condition (`_PAGE_OWED`). The clock is
    the callback's 60-second deadline, or ruling 189's cadence where the
    handoff has no callback; it runs from discovery when the callback's own
    moment is later than that. A start ahead of the clock can only mean that
    the clock has stepped back since, so that handoff is due now, not after
    the size of the step. A claim is an `owner_claimed` fact, never
    `owner_operator_id`: an artifact's owner is written there with no act of
    theirs. One handoff per card (0127), so one task of this kind on the card,
    open or answered, means this campus was already told. The hold is read
    beside the phase: a handoff written just after its confirmation reads
    unconfirmed for good, and `_discover` keeps out new ones only."""
    # local: the handoff module's import chain reaches this one
    from packages.spine.triage.handoff import _PAGE_OWED
    cur.execute(
        "SELECT h.card_id, h.episode_id, d.began, d.due "
        "FROM spine.emergency_handoffs h "
        "JOIN spine.cards c ON c.tenant_id = h.tenant_id "
        "  AND c.card_id = h.card_id "
        "CROSS JOIN LATERAL (SELECT min(s.created_at) AS seen, "
        "    count(*) FILTER (WHERE s.payload->>'operation' = 'owner_claimed') "
        "      AS claims "
        "  FROM spine.event_staging s WHERE s.tenant_id = h.tenant_id "
        "  AND s.card_id = h.card_id "
        "  AND s.literal = 'redirect.handoff_progress' "
        "  AND s.payload->>'episode_id' = h.episode_id::text) k "
        "CROSS JOIN LATERAL (SELECT least(h.origin_at, k.seen) AS began, "
        "    least(h.first_due_at, least(h.origin_at, k.seen) "
        "      + make_interval(mins => %s)) AS due) d "
        "WHERE h.tenant_id = %s AND (%s::uuid IS NULL OR h.card_id = %s::uuid) "
        "  AND " + _PAGE_OWED + " "
        "  AND c.overlay IN ('engaged', 'contact_attempted') AND k.claims = 0 "
        "  AND (d.due < clock_timestamp() OR d.began > clock_timestamp()) "
        "  AND NOT EXISTS (SELECT 1 FROM spine.oncall_contacts o "
        "    WHERE o.tenant_id = h.tenant_id) "
        "  AND NOT EXISTS (SELECT 1 FROM spine.escalation_tasks t "
        "    WHERE t.tenant_id = h.tenant_id AND t.card_id = h.card_id "
        "    AND t.kind = %s) "
        "ORDER BY d.due, h.episode_id",
        (HANDOFF_MINUTES_PER_CONTACT, tenant_id, card_id, card_id,
         UNPAGED_KIND))
    return cur.fetchall()


def sweep_stale(conn, *, tenant_id: str, now=None, stop=None) -> dict:
    """One pass of the clock. Returns counts, never rows with people in
    them: `{"notice_tasks": n, "card_tasks": m}` — tasks OPENED this
    pass (an already-open task is idempotently skipped by the store).

    ONE FAILING CARD, OR ONE LIST THAT CANNOT BE READ, STOPS NOTHING BEHIND
    IT: each clock walks its own list (`work.each`), and the first error is
    raised after the last clock, the handoff's. `stop` is the worker's stop
    flag, heard between two cards; what is left stays on its list.

    `now` is accepted for signature symmetry with the beat's organs and
    deliberately unused: the ages below are measured by the DATABASE's
    clock against its own `created_at` stamps — one clock, the same one
    the rest of the durable machinery reads (`DbProviderHealth`'s lesson).
    """
    del now  # the database's clock is the clock — see docstring
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    with _read_snapshot(conn):
        with conn.cursor() as cur:
            # THE ONE GUARD, before any tenant-scoped read — the oracle's own
            # tenancy tooth caught this module shipping without it (the M2
            # gate went RED on exactly this line's absence). On the bypassing
            # role a mis-set tenant does not read EMPTY, it reads ANOTHER
            # CAMPUS, full and valid — and this sweep would then open
            # escalations, seal literals and flip stale_pending on cards that
            # belong to someone else. The guard proves the SESSION may see
            # this tenant before a single row moves.
            assert_session_tenant(cur, tenant_id)
            approval = _clock_minutes(cur, "approval_escalation")
            waiting = _clock_minutes(cur, "waiting_card_escalation")
    walk = partial(each, conn, name=lambda row: str(row[0]), stop=stop)

    def reading(card_id):
        """A list is read in a snapshot of its own; one card is asked about
        again in `_open`'s transaction, behind the card's lock. Each caller
        words the two differently: under one text the server could answer for
        one card with the plan it keeps for the whole list."""
        return _read_snapshot(conn, require_repeatable_intrans=card_id is None)

    def tell(row, *, kind, literal, overdue, seal):
        """`_open` for a card that is overdue still: a person may have settled
        it since the list was read, and a false clock blocks its closing."""
        card_id, sealed = str(row[0]), {}

        def still_overdue(cur):
            # Waited for, as `open_task`'s own UPDATE would, never skipped: a
            # card held at every beat would be told to nobody.
            cur.execute("SELECT 1 FROM spine.cards WHERE tenant_id = %s "
                        "AND card_id = %s FOR NO KEY UPDATE",
                        (tenant_id, card_id))
            rows = overdue(card_id)
            if not rows:
                raise _psycopg.Rollback
            sealed.update(seal(rows[0]))

        return _open(conn, tenant_id=tenant_id, card_id=card_id, kind=kind,
                     literal=literal, payload=sealed, between=still_overdue)

    # ── the APPROVAL clock: drafts older than the policy SLA ──────────
    def overdue_drafts(card_id=None):
        with reading(card_id), conn.cursor() as cur:
            cur.execute(
                # one whole row a card, its oldest overdue draft: the seal
                # names a draft beside that draft's own age and clock
                "SELECT DISTINCT ON (n.card_id) "
                "  n.card_id, n.notice_id::text, n.created_at, "
                "  n.urgency IN ('urgent','critical') OR n.urgency IS NULL "
                "FROM spine.notices n JOIN spine.cards c "
                "  ON c.tenant_id = n.tenant_id AND c.card_id = n.card_id "
                # BOTH draft-side states, deliberately: D-081 (2026-08-14)
                # ruled `draft` and `pending_approval` one class ("byte-
                # identical… both are DRAFT-side"), and ARCHITECTURE §5.6's
                # clause is "an APPROVAL SITTING past the campus SLA" — which
                # is `pending_approval` literally. A door caught the first
                # cut sweeping 'draft' alone: an undisclosed narrowing of the
                # floor's own operative clause.
                "WHERE n.tenant_id = %s AND n.state IN "
                "  ('draft','pending_approval') "
                "  AND c.base = 'active' "
                "  AND now() - n.created_at > make_interval(mins => CASE WHEN "
                "    n.urgency IN ('urgent','critical') OR n.urgency IS NULL "
                "    THEN %s ELSE %s END) "
                + ("" if card_id is None else "AND n.card_id = %s ") +
                "ORDER BY n.card_id, n.created_at, n.notice_id",
                (tenant_id, approval["urgent_minutes"],
                 approval["routine_minutes"],
                 *(() if card_id is None else (card_id,))))
            return cur.fetchall()

    def escalate_draft(row):
        def seal(row):
            _card, notice_id, oldest, tight_clock = row
            clock = (approval["urgent_minutes"] if tight_clock
                     else approval["routine_minutes"])
            return {"notice_id": notice_id,
                    "clock_minutes": clock,
                    "oldest_draft_at": oldest.isoformat()}
        return tell(row, kind="notice_draft",
                    literal="notice.stale_escalated",
                    overdue=overdue_drafts, seal=seal)

    drafts = walk(overdue_drafts, escalate_draft)

    # ── the WAITING-CARD clock: pre-track cards nobody is moving ──────
    # NOT the card an un-anchored appeal births (ruling 252, 2026-10-11;
    # maker 4976): it carries no report, no organ moves it off `received`
    # and no named human can; measured, this clock took it for a card
    # nobody moved and would re-open its task after every answer, forever.
    # Excluded by its appeal, not by the missing report: this module's
    # witnesses build their waiting cards bare. The appeal's own aging is
    # `appeal.py`'s owed clock.
    # (2026-11-04, bare-appeal-end, the hand's decision:
    # ~~"and no named human can"~~ — false of a calm appeal's card when it was
    # written, since a seat's not-campus closes one, and false of a danger
    # appeal's card now, after a named human's attempt and confirmation. The
    # exclusion stands: no organ moves either off `received`, so this clock
    # would still re-open its task after every answer.)
    # (2026-11-22, issue #634: ~~"The appeal's own aging is `appeal.py`'s
    # owed clock"~~: it is built, as its own organ, `sweep_appeal_clocks`
    # below; the exclusion here is unchanged.)
    def waiting_cards(card_id=None):
        with reading(card_id), conn.cursor() as cur:
            cur.execute(
                "SELECT c.card_id, c.base, c.created_at FROM spine.cards c "
                "WHERE c.tenant_id = %s AND c.base = ANY(%s) "
                "  AND now() - c.created_at > make_interval(mins => %s) "
                "  AND NOT EXISTS (SELECT 1 FROM spine.appeals a "
                "    WHERE a.tenant_id = c.tenant_id AND a.card_id = c.card_id "
                "    AND a.concerns ? 'uncovered_claim') "
                # #2371: an all-shredded `received` card (`overlay = 'none'`) is
                # intentionally excluded from Organ 1 (`worker._pending_cards`),
                # so it would otherwise sit past 240m and open `card_waiting_received`
                # / re-page forever. Require at least one report row so bare
                # waiting-card witnesses stay clocked, and keep active-overlay or
                # partially-unshredded cards on the clock.
                # ONE LOOK AT A CARD'S REPORTS: there are some, and the words of
                # every one are erased. `bool_and`, not `EXISTS`: the server asks
                # an aggregate card by card. As `EXISTS` it has read the reports
                # and the keys of the whole campus for the few cards that wait,
                # in every pass of the worker.
                "  AND NOT ("
                "    c.base = 'received' AND c.overlay = 'none' "
                "    AND COALESCE(("
                f"      SELECT bool_and(EXISTS ({_ERASED_KEY_OF_REPORT_SQL})) "
                "      FROM spine.reports r "
                "      WHERE r.tenant_id = c.tenant_id AND r.card_id = c.card_id"
                "    ), false)"
                "  ) " + ("" if card_id is None else "AND c.card_id = %s"),
                (tenant_id, list(_CARD_WAITING_BASES), waiting["minutes"],
                 *(() if card_id is None else (card_id,))))
            return cur.fetchall()

    def escalate_waiting(row):
        _card, base, since = row

        # told as listed, also when it waits in another state by now: the next
        # pass opens that state's own task
        def seal(_now):
            # `card_created_at`, not "waiting_since": the age measured is
            # the card's BIRTH age (W14-4's no-re-zero law — a card
            # re-entering a pre-track base late in life escalates
            # immediately, loud and toward the person), and the label
            # must not claim a finer clock than the one that ran.
            return {"base": base, "clock_minutes": waiting["minutes"],
                    "card_created_at": since.isoformat()}
        return tell(row, kind=f"card_waiting_{base}",
                    literal="report.stale_escalated",
                    overdue=waiting_cards, seal=seal)

    cards = walk(waiting_cards, escalate_waiting)
    # ── the ASSIGNMENT-ACK clock: §5.4's promise, measurable at last ──
    # (R-2, 2026-08-28: the table has a WRITE PATH now — assign/store.py
    # seals both acts — so the calm-campus refusal this module carried
    # lifts for THIS arm. ~~The writers have NO PRODUCTION CALLER yet —
    # the console dispatcher lane is unbuilt~~ — THE DISPATCHER LANE
    # LANDED 2026-08-29 (his REC-1 lock, both organs): the console's
    # gated `/dispatch` acts are the production callers, so a deployed
    # campus's `ack_tasks` now measures real assignments the moment a
    # seat makes one.) The clock is the ROW'S OWN
    # `ack_deadline` — the value a named human set at assignment; no
    # policy row, no borrowed number. The sweep performs Q-18 ②'s ruled
    # `assign_stale` action in the same three-writes shape: the task,
    # the ratified literal `assign.stale_escalated`, the axis.
    def unacked():
        with _read_snapshot(conn), conn.cursor() as cur:
            cur.execute(
                "SELECT a.card_id, a.assignment_id, a.assignee_ref, "
                "       a.ack_deadline "
                "FROM spine.assignment_states a "
                "JOIN spine.cards c ON c.tenant_id = a.tenant_id "
                "  AND c.card_id = a.card_id "
                "WHERE a.tenant_id = %s AND a.state = 'assigned' "
                "  AND a.ack_deadline < now() "
                "  AND c.base NOT IN ('resolved','closed_unverified',"
                "'closed_not_campus','merged')",
                (tenant_id,))
            return cur.fetchall()

    def escalate_unacked(row):
        card_id, assignment_id, assignee, deadline = row
        cid = str(card_id)
        aid = str(assignment_id)

        def _verify_ack(cur, _cid=cid, _aid=aid):
            live = _lock_and_verify_overdue_assignment(
                cur,
                tenant_id=tenant_id,
                card_id=_cid,
                assignment_id=_aid,
                kind="assignment_ack",
            )
            if live is None:
                return None
            live_assignee, live_deadline = live
            return {
                "assignment_id": _aid,
                "assignee": live_assignee,
                "ack_deadline": live_deadline.isoformat(),
            }

        return _open(
            conn, tenant_id=tenant_id, card_id=cid,
            kind="assignment_ack", literal="assign.stale_escalated",
            payload={"assignment_id": aid,
                     "assignee": assignee,
                     "ack_deadline": deadline.isoformat()},
            before_open=_verify_ack)

    acks = walk(unacked, escalate_unacked)
    # ── the ROUTED-UNASSIGNED clock: a card at (active, owner_assigned)
    # that no dispatcher assigns — Journey 2's G2, FOUNDER RULING 74 of
    # 2026-09-24 (`exchange/RULINGS_2026-09-24.md`; design
    # `exchange/journey2-wiring-2026-09-24/DESIGN-INVESTIGATION.md` §3.2).
    # THE CLOCK IS THE SEALED `ack_deadline` — the value `route_card` seals
    # into `route.resolved` at routing, per urgency from the graph's policy
    # node (§5.2: "acknowledgment clocks start at assignment") — and this
    # arm is that sealed value's FIRST READER. An OVERRIDE-routed card
    # carries no sealed deadline (`route/apply.py::override` seals
    # `owner_ref`, `override_reason`, `overrides` and `_actor` — never an
    # `ack_deadline`) and falls to the ratified `waiting_card_escalation`
    # row (0115, 240 min) by the card's BIRTH age (W14-4's no-re-zero
    # law); the payload names WHICH clock ran. No ratified number is
    # widened and no policy key is added.
    # NOT a sixth entry in `_CARD_WAITING_BASES`: that arm clocks a BASE by
    # birth age and would time every `active` card, including ones being
    # worked; this predicate is the TUPLE. `resolve = 'owner_assigned'`
    # already excludes an acknowledged card (`assign/store.py::acknowledge`
    # fires `resolve_ack`); the NOT EXISTS keeps an assigned-but-unacked
    # card on the ack arm above and nowhere else. The seal is read from
    # `event_staging`, newest `route.resolved` first: the fold marks a
    # staged row `folded` and never removes it. Literal
    # `report.stale_escalated` (0002): the statespec's `stale_escalate`
    # guard admits `Base.ACTIVE`, and this sweep bypasses `commit_action`
    # by this module's own header; `assign.stale_escalated` is §5.4's word
    # for "`assigned` without ack", and no assignment exists here.
    def unassigned(card_id=None):
        with reading(card_id), conn.cursor() as cur:
            cur.execute(
                "SELECT c.card_id, r.ack_deadline, c.created_at, "
                "       c.created_at + make_interval(mins => %s) "
                "FROM spine.cards c "
                "LEFT JOIN LATERAL ("
                "  SELECT (s.payload->>'ack_deadline')::timestamptz AS ack_deadline "
                "  FROM spine.event_staging s "
                "  WHERE s.tenant_id = c.tenant_id AND s.card_id = c.card_id "
                "    AND s.literal = 'route.resolved' "
                "  ORDER BY s.created_at DESC, s.staging_seq DESC LIMIT 1) r "
                "  ON true "
                "WHERE c.tenant_id = %s AND c.base = 'active' "
                "  AND c.resolve = 'owner_assigned' "
                "  AND NOT EXISTS (SELECT 1 FROM spine.assignment_states a "
                "    WHERE a.tenant_id = c.tenant_id AND a.card_id = c.card_id "
                "      AND a.state IN ('assigned', 'assignee_acknowledged')) "
                "  AND CASE WHEN r.ack_deadline IS NOT NULL "
                "           THEN r.ack_deadline < now() "
                "           ELSE now() - c.created_at > make_interval(mins => %s) "
                "      END "
                + ("" if card_id is None else "AND c.card_id = %s"),
                (waiting["minutes"], tenant_id, waiting["minutes"],
                 *(() if card_id is None else (card_id,))))
            return cur.fetchall()

    def escalate_unassigned(row):
        def seal(row):
            card_id, sealed, born, by_row = row
            if sealed is not None:
                clock = {"clock": "ack_deadline",
                         "deadline": sealed.isoformat()}
            else:
                clock = {"clock": "waiting_card_escalation",
                         "clock_minutes": waiting["minutes"],
                         "card_created_at": born.isoformat(),
                         "deadline": by_row.isoformat()}
            return {"resolve": "owner_assigned", "card_id": str(card_id),
                    **clock}
        return tell(row, kind="card_waiting_owner_assigned",
                    literal="report.stale_escalated",
                    overdue=unassigned, seal=seal)

    routed = walk(unassigned, escalate_unassigned)
    # ── the HANDOFF-UNCONFIRMED clock: a claimed emergency nobody ends ──
    # (J6, 2026-10-11; the founder's ruling 246, and §5.8: "the handoff wait
    # is a named member of the W3-2 floor-4 waiting-task clock class", with
    # `handoff_unconfirmed past seed` on §8.1's page list by name — the page
    # lane's arm 1 pages every open task after hours.) A manual episode a
    # named human has CLAIMED, on a card whose hold is still live, whose
    # owner has let the cadence run out: two minutes since the claim or the
    # latest of the first three human-recorded attempts after it. The claim
    # is the episode's newest `owner_claimed` fact (a re-claim restarts the
    # rung). An unclaimed episode is pass 5's page, or, where no on-call
    # contact can receive one, the clock below.
    # (J6 round 2, door 4993's A5: a task this clock opened — open, or
    # answered by a named human — after the claim and after every recorded
    # attempt since stands; the clock opens another only once a new attempt
    # or a re-claim follows it, so at most one task per attempt count and an
    # answer is not undone by the next sweep.)
    def unconfirmed(card_id=None):
        with reading(card_id), conn.cursor() as cur:
            cur.execute(
                "SELECT h.card_id, h.episode_id, greatest(k.at, a.at) "
                "FROM spine.emergency_handoffs h "
                "JOIN spine.cards c ON c.tenant_id = h.tenant_id "
                "  AND c.card_id = h.card_id "
                "CROSS JOIN LATERAL (SELECT max(s.created_at) AS at, "
                "    max(s.staging_seq) AS seq "
                "  FROM spine.event_staging s WHERE s.tenant_id = h.tenant_id "
                "  AND s.card_id = h.card_id "
                "  AND s.literal = 'redirect.handoff_progress' "
                "  AND s.payload->>'episode_id' = h.episode_id::text "
                "  AND s.payload->>'operation' = 'owner_claimed') k "
                "CROSS JOIN LATERAL (SELECT max(f.created_at) AS at FROM ("
                "  SELECT s.created_at FROM spine.event_staging s "
                "  WHERE s.tenant_id = h.tenant_id AND s.card_id = h.card_id "
                "  AND s.literal = 'redirect.contact_attempted' "
                "  AND s.payload->>'variant' = 'human_recorded' "
                "  AND s.created_at >= k.at "
                "  ORDER BY s.created_at LIMIT %s) f) a "
                "WHERE h.tenant_id = %s AND h.phase = 'manual_required' "
                "  AND h.owner_operator_id IS NOT NULL "
                "  AND c.overlay IN ('engaged', 'contact_attempted') "
                "  AND now() - greatest(k.at, a.at) "
                "      > make_interval(mins => %s) "
                # A task stands by its seal, and "after" is the order in which
                # the rows were written, each behind the card's lock. Their
                # times do not say it: a task is dated before it waits for the
                # card, an attempt by the clock or by its transaction's start.
                "  AND NOT EXISTS (SELECT 1 FROM spine.event_staging t "
                "    WHERE t.tenant_id = h.tenant_id AND t.card_id = h.card_id "
                "    AND t.literal = 'report.stale_escalated' "
                "    AND t.payload->>'kind' = 'handoff_unconfirmed' "
                "    AND t.staging_seq > greatest(k.seq, (SELECT max(s.staging_seq) "
                "      FROM spine.event_staging s WHERE s.tenant_id = h.tenant_id "
                "      AND s.card_id = h.card_id "
                "      AND s.literal = 'redirect.contact_attempted' "
                "      AND s.payload->>'variant' = 'human_recorded' "
                "      AND s.created_at >= k.at))) "
                + ("" if card_id is None else "AND h.card_id = %s"),
                (HANDOFF_ATTEMPTS_PER_RUNG, tenant_id,
                 HANDOFF_MINUTES_PER_CONTACT,
                 *(() if card_id is None else (card_id,))))
            return cur.fetchall()

    def escalate_unconfirmed(row):
        def seal(row):
            _card, episode_id, since = row
            return {"episode_id": str(episode_id),
                    # J6 round 3, door 5042's A1: the moment the cadence
                    # ran from — the claim, or the latest of the first
                    # three recorded attempts after it, by any named human;
                    # never "the owner's last act" (the waiting-card arm's
                    # own rule: no label finer than the clock that ran).
                    "cadence_from": since.isoformat(),
                    "minutes_per_contact": HANDOFF_MINUTES_PER_CONTACT,
                    "attempts_per_rung": HANDOFF_ATTEMPTS_PER_RUNG}
        return tell(row, kind="handoff_unconfirmed",
                    literal="report.stale_escalated",
                    overdue=unconfirmed, seal=seal)

    handoffs = walk(unconfirmed, escalate_unconfirmed)
    # ── the HANDOFF-UNPAGED clock: an emergency whose page can reach nobody ──
    # With no on-call contact and no claim, no page goes out and the clock above
    # never starts, so the console is the only place left to say it.
    def untold():
        with _read_snapshot(conn), conn.cursor() as cur:
            return _untold_handoffs(cur, tenant_id)

    def escalate_untold(row, read=_untold_handoffs, since="handoff_from"):
        card_id = str(row[0])

        def _still_untold(cur):
            # A claim and a confirmation both lock the card first: read again
            # behind that lock, so neither is answered with a late task. A
            # card somebody holds is left to the next beat: the pages of this
            # beat are still to come and must not wait here.
            cur.execute("SELECT 1 FROM spine.cards WHERE tenant_id = %s "
                        "AND card_id = %s FOR NO KEY UPDATE SKIP LOCKED",
                        (tenant_id, card_id))
            if cur.fetchone() is None:
                return None
            rows = read(cur, tenant_id, card_id)
            if not rows:
                return None
            _card, episode_id, began, due = rows[0]
            return {"episode_id": str(episode_id),
                    since: began.isoformat(),
                    "deadline": due.isoformat()}

        return _open(
            conn, tenant_id=tenant_id, card_id=card_id,
            kind=UNPAGED_KIND, literal="report.stale_escalated",
            payload=None, before_open=_still_untold)

    unpaged = walk(untold, escalate_untold)

    # ── the same, for one claimed and then left before it is manual ──
    def silent_claims():
        with _read_snapshot(conn), conn.cursor() as cur:
            return _silent_claims(cur, tenant_id)

    def escalate_silent(row):
        return escalate_untold(row, _silent_claims, "cadence_from")

    silent = walk(silent_claims, escalate_silent)
    return raise_first(
        {"notice_tasks": drafts.moved, "card_tasks": cards.moved,
         "ack_tasks": acks.moved, "routed_tasks": routed.moved,
         "handoff_tasks": handoffs.moved + unpaged.moved + silent.moved},
        drafts, cards, acks, routed, handoffs, unpaged, silent)


def open_task(cur, *, tenant_id: str, card_id: str, kind: str,
              opened_at=None, between=None) -> str | None:
    """The TASK and the AXIS — the one writer of both. Opens a task of
    `kind` on the card (idempotent under 0115's one-open-per-kind index) and
    sets `stale_pending`; returns the new task's id, or `None` when one of
    that kind is already open (and then writes nothing).

    Extracted 2026-09-30 from `_open` below (the ride-back ask, U-RP; plan
    v3 §1.7; maker 4718), so a reporter's second No opens its escalation
    (`kind='ride_back_negatives'`) inside the No's own transaction through
    the SAME writer the sweep uses. It seals nothing: the sweep's `_open`
    stages its clock's word beside it, and the second No carries the task
    id inside its own `verification.negative` — no escalation word is true
    of "a second No" (`report.stale_escalated` names a clock that ran out).
    The caller owns the transaction. When `opened_at` is supplied (e.g. a
    post-lock `clock_timestamp()`, #3192), `opened_at` is stamped explicitly
    rather than falling back to transaction-start `DEFAULT now()`.
    `between(cur)` is called when the task is written and the card is not yet
    touched; it raises `psycopg.Rollback` to take the task back. A clock that
    is open already never gets there, so it still costs no write."""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    card_id = require_canonical_uuid(card_id, field="card_id")
    kind = _validate_task_kind(kind)
    opened_at = _normalize_opened_at(opened_at)
    _require_active_transaction(cur)
    if opened_at is None:
        cur.execute(
            "INSERT INTO spine.escalation_tasks (tenant_id, card_id, "
            "kind, opened_at) VALUES (%s, %s, %s, clock_timestamp()) "
            "ON CONFLICT (tenant_id, card_id, kind) "
            "  WHERE resolved_at IS NULL DO NOTHING "
            "RETURNING task_id",
            (tenant_id, card_id, kind))
    else:
        cur.execute(
            "INSERT INTO spine.escalation_tasks (tenant_id, card_id, "
            "kind, opened_at) VALUES (%s, %s, %s, %s) "
            "ON CONFLICT (tenant_id, card_id, kind) "
            "  WHERE resolved_at IS NULL DO NOTHING "
            "RETURNING task_id",
            (tenant_id, card_id, kind, opened_at))
    row = cur.fetchone()
    if row is None:
        return None
    if between is not None:
        between(cur)
    cur.execute(
        "UPDATE spine.cards SET stale_pending = true "
        "WHERE tenant_id = %s AND card_id = %s",
        (tenant_id, card_id))
    return str(row[0])


def _lock_and_verify_overdue_assignment(
    cur, *, tenant_id: str, card_id: str, assignment_id: str, kind: str,
) -> tuple[str, datetime] | None:
    """Lock the card row in canonical lock order (`cards -> assignment_states`)
    and re-read the named assignment row in a fresh post-lock snapshot (#850).

    Takes `FOR NO KEY UPDATE` on `spine.cards` first so any in-flight direct
    ack (`FOR UPDATE`), on-behalf ack (`FOR UPDATE`), reassignment
    (`FOR SHARE`), or terminal close (`FOR UPDATE`) commits before we inspect
    `spine.assignment_states`. Holding `FOR NO KEY UPDATE` also matches
    `open_task`'s `UPDATE spine.cards SET stale_pending = true`, eliminating
    any mid-transaction lock upgrade.

    The `spine.assignment_states` re-read runs as a separate statement after
    the card lock so under PostgreSQL `READ COMMITTED` it acquires a fresh
    post-lock MVCC snapshot (avoiding EvalPlanQual reading a pre-wait joined
    snapshot), taking `FOR SHARE` in the same `cards -> assignment_states`
    order as `assign/store.py`. Finally, a plain MVCC check on
    `spine.escalation_tasks` skips immediately when an open task of `kind` is
    already visible, preventing an AB-BA partial-unique-index wait against a
    concurrent `resolve_stale_task`.
    """
    cur.execute(
        "SELECT base FROM spine.cards "
        "WHERE tenant_id = %s AND card_id = %s "
        "FOR NO KEY UPDATE",
        (tenant_id, card_id),
    )
    card_row = cur.fetchone()
    if card_row is None or card_row[0] in _TERMINAL_CARD_BASES:
        return None
    cur.execute(
        "SELECT assignee_ref, ack_deadline FROM spine.assignment_states "
        "WHERE tenant_id = %s AND card_id = %s "
        "  AND assignment_id = %s "
        "  AND state = 'assigned' "
        "  AND ack_deadline < clock_timestamp() "
        "FOR SHARE",
        (tenant_id, card_id, assignment_id),
    )
    row = cur.fetchone()
    if row is None:
        return None
    cur.execute(
        "SELECT 1 FROM spine.escalation_tasks "
        "WHERE tenant_id = %s AND card_id = %s "
        "  AND kind = %s AND resolved_at IS NULL",
        (tenant_id, card_id, kind),
    )
    if cur.fetchone() is not None:
        return None
    return row[0], row[1]


def _open(conn, *, tenant_id, card_id, kind, literal, payload,
          before_open=None, between=None) -> int:
    """Q-18's three writes, one transaction: the task, the seal, the
    axis. Returns 1 if a task was OPENED, 0 if one was already open (the
    seal and the axis then stay untouched — an open task means the campus
    was already told, and telling it again every beat would bury the
    telling that mattered). The task and the axis are `open_task`'s.

    When `before_open` is supplied, it runs inside the same transaction
    before `open_task` (e.g. locking the card and re-reading an assignment
    row under that lock, #850) and returns either the payload dict to seal
    or `None` to skip opening the task. `between` is `open_task`'s: it may
    fill `payload`, and 0 is returned when it takes the task back."""
    with conn.transaction():
        with conn.cursor() as cur:
            if before_open is not None:
                payload = before_open(cur)
                if payload is None:
                    return 0
            task_id = open_task(cur, tenant_id=tenant_id, card_id=card_id,
                                kind=kind, between=between)
            if task_id is None:
                return 0
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, %s, %s, %s)",
                (tenant_id, card_id, literal, json.dumps({
                    **payload, "kind": kind, "task_id": task_id,
                    "_actor": {"type": "system_job",
                               "ref": "escalation.sweep"}})))
            return 1
    return 0


def resolve_stale_task(conn, *, tenant_id: str, task_id: str,
                       actor_ref: str, reason: str) -> None:
    """`stale_resolved` — a NAMED HUMAN answers the clock.

    The statespec rules this act INTERNAL ("no table literal"), so the
    record of the answer is the TASK ROW itself: `resolved_by` and
    `resolution_note`, all-or-none with the timestamp (0115's CHECK). The
    card's `stale_pending` clears ONLY when its last open task closes —
    two open clocks are two debts, and paying one does not pay the other.

    **UNDER A RACE, TOO (issue #1095).** After the task row is answered,
    and before the clearing statement, two locks, in this order:
      1. a transaction-scoped advisory lock on the campus and the card, so
         two answers on one card decide one after the other: the later one
         sees the earlier one's answer, and the last answer clears the flag
         (before, seats answering every clock at once could each see
         another's clock still open and leave the flag raised over nothing,
         so every close was refused with no clock left to answer);
      2. a locking read of the card, `FOR NO KEY UPDATE`, taken only when
         no other open clock is visible, which is exactly when the clearing
         statement would lock it. If an opener holds the card with its new
         clock uncommitted, the answer waits here, and the clearing
         statement that follows is a new statement that sees the opener's
         clock (before, the clearing statement itself waited on the card,
         and PostgreSQL rechecked only the card row, not its subquery, so
         the flag was lowered over the new clock).
    The clearing statement decides; the locking read's own answer does not.
    Nothing is locked before the task row is answered, and a repeat or
    unknown answer takes no lock (the refusal comes first). On a card with
    another open clock the answer locks nothing of the card's, as before.
    The limit: a reporter's later No (card first, then its clock) beside a
    seat answering the card's ONLY open `ride_back_negatives` clock can
    still deadlock, as it could before (issue #1126).
    """
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    with conn.transaction():
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            if type(actor_ref) is not str or not has_visible_character(actor_ref):
                raise ValueError(
                    "answering an escalation needs a named human — an unnamed "
                    "resolution is the anonymous gravity the console refuses")
            if not is_canonical_operator_handle(actor_ref):
                raise ValueError(
                    "an escalation resolver handle must be a canonical non-empty "
                    "handle with no leading, trailing, whitespace, invisible, or "
                    "control characters")
            require_active_non_shield_operator(cur, tenant_id, actor_ref)
            task_id = require_canonical_uuid(task_id, field="task_id")
            # Ruling 140 (#3156): tenancy and active non-shield operator
            # enforcement run BEFORE reason validation so a shield seat always
            # receives ShieldSeatRefused (PermissionError) and a cross-tenant
            # or unset-tenant session fails tenancy before any content ValueError.
            require_visible_single_line(
                reason,
                field_name="reason",
                empty_message=(
                    "answering an escalation needs a recorded reason: the clock "
                    "noticed silence, and 'handled' with no sentence behind it is "
                    "how silence wins twice"),
            )
            cur.execute(
                "UPDATE spine.escalation_tasks "
                "SET resolved_at = GREATEST(clock_timestamp(), opened_at), "
                "resolved_by = %s, resolution_note = %s "
                "WHERE tenant_id = %s AND task_id = %s "
                "  AND resolved_at IS NULL "
                "RETURNING card_id",
                (actor_ref, reason, tenant_id, task_id))
            row = cur.fetchone()
            if row is None:
                raise ValueError(
                    f"no OPEN escalation task {task_id!r} in this campus — "
                    "it may be already answered, or not exist. Nothing was "
                    "written")
            card_id = row[0]
            if card_id is not None:
                cur.execute(
                    "SELECT pg_advisory_xact_lock(hashtextextended("
                    "'escalation.stale_pending:' || %s || ':' || %s, 0))",
                    (tenant_id, str(card_id)))
                cur.execute(
                    "SELECT 1 FROM spine.cards c "
                    "WHERE c.tenant_id = %s AND c.card_id = %s "
                    "  AND NOT EXISTS (SELECT 1 FROM spine.escalation_tasks "
                    "    t WHERE t.tenant_id = c.tenant_id "
                    "    AND t.card_id = c.card_id "
                    "    AND t.resolved_at IS NULL) "
                    "FOR NO KEY UPDATE",
                    (tenant_id, card_id))
                cur.execute(
                    "UPDATE spine.cards c SET stale_pending = false "
                    "WHERE c.tenant_id = %s AND c.card_id = %s "
                    "  AND NOT EXISTS (SELECT 1 FROM spine.escalation_tasks "
                    "    t WHERE t.tenant_id = c.tenant_id "
                    "    AND t.card_id = c.card_id "
                    "    AND t.resolved_at IS NULL)",
                    (tenant_id, card_id))


def read_stale_tasks(conn, *, tenant_id: str) -> list[dict]:
    """The open clocks, oldest first — ids and kinds and ages, never a
    person (C3-4's law: ids and counts in a surface, never the people).

    (2026-11-22, issue #634: and every OPEN APPEAL ESCALATION beside the
    tasks, merged by when it opened — `task_id` null, because there is no
    stale task to resolve: her answer at `POST /api/console/appeals/{id}/
    answer` is the only close. Each carries the appeal's id, its age since it
    escalated and `held_by`: the seat it was routed to while that seat is an
    active seat, otherwise nobody. Never who asked, never her words. The
    task rows keep their shape.)

    (Round one of the attack, D4: one appeal row never fails this read
    whole. Its instant and age are computed in SQL, and only for an
    instant inside the range the schema admits (`APPEAL_INSTANTS`); a row
    outside it, which only a breach of the schema can write, is still
    listed, with `opened_at` and `age_minutes` null, first. Before, one
    escalation dated before year one answered 500 and hid every open
    clock, the card's own among them.)"""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    with _read_snapshot(conn):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            cur.execute(
                "SELECT task_id, card_id, kind, opened_at, "
                "  round(extract(epoch FROM now() - opened_at) / 60) "
                "FROM spine.escalation_tasks "
                "WHERE tenant_id = %s AND resolved_at IS NULL "
                "ORDER BY opened_at", (tenant_id,))
            rows = [(o, {"task_id": str(t), "card_id": str(c) if c else None,
                         "kind": k, "opened_at": o.isoformat(),
                         "age_minutes": int(m)})
                    for t, c, k, o, m in cur.fetchall()]
            cur.execute(
                "SELECT a.appeal_id, a.card_id, "
                "  CASE WHEN k.escalated_at >= %s AND k.escalated_at < %s "
                "    THEN k.escalated_at END, "
                "  CASE WHEN k.escalated_at >= %s AND k.escalated_at < %s "
                "    THEN round(extract(epoch FROM now() - k.escalated_at) "
                "               / 60)::bigint END, "
                "  o.handle "
                "FROM spine.appeal_clocks k JOIN spine.appeals a "
                "  ON a.tenant_id = k.tenant_id AND a.appeal_id = k.appeal_id "
                "LEFT JOIN spine.operators o ON o.tenant_id = a.tenant_id "
                "  AND o.handle = a.routed_to AND o.active "
                "WHERE k.tenant_id = %s AND k.escalated_at IS NOT NULL "
                "  AND " + appeal_unanswered_sql("a") + " "
                "ORDER BY k.escalated_at, a.appeal_id",
                (*APPEAL_INSTANTS, *APPEAL_INSTANTS, tenant_id))
            rows += [(o, {"task_id": None, "card_id": str(c) if c else None,
                          "kind": APPEAL_KIND,
                          "opened_at": o.isoformat() if o is not None else None,
                          "age_minutes": int(m) if m is not None else None,
                          "appeal_id": str(a), "held_by": h})
                     for a, c, o, m, h in cur.fetchall()]
    # an instant no reader could hold sorts first: the oldest is unknown
    return [row for _, row in sorted(
        rows, key=lambda r: (r[0] is not None, r[0] or 0))]


# ── THE APPEAL'S OWN CLOCK (issue #634) ────────────────────────────────────
# "Only a named human may … answer every appeal" (3_Engineering.md), and a
# member who said "this is wrong" is not left waiting in silence: when no
# authorized human has answered her contest by the end of the campus's clock,
# her appeal escalates — sealed on its card, listed for the seat above, paged
# after hours by the page lane — and stays escalated until a named human
# answers her. Its own record, `spine.appeal_clocks` (0142), one row per
# appeal, NOT `escalation_tasks`: a task sets the card's `stale_pending`,
# which 0115 refuses on a closed case; 0115 keeps one open task per card and
# kind, which would silently swallow a second appeal on the card; and the
# generic resolve would close it without answering her. "Open" is computed
# everywhere as `escalated_at` set AND the appeal unanswered, so her answer
# (`appeal.answer_appeal`, unchanged) is the only road that ends it; the
# guard (0142) refuses every other.

#: The clock's policy row: PROVISIONAL (ruling 72; exchange/
#: PROVISIONAL_SETTINGS.md, PS-119), `{"minutes": 240}` at version 1,
#: borrowed from the founder's ratified waiting-card clock; his own number
#: supersedes it as a new version of the row.
APPEAL_CLOCK_KEY = "appeal_answer_escalation"
#: The escalation's kind: in the seal, the listing and the page's subject.
APPEAL_KIND = "appeal_unanswered"
#: The range every instant of an appeal's clock lies in (0142's
#: `appeal_clock_instants_in_range`, the 0048 to 0054 form): no contest
#: predates the product, and every reader holds every instant inside it.
APPEAL_INSTANTS = (datetime(2000, 1, 1, tzinfo=timezone.utc),
                   datetime(2100, 1, 1, tzinfo=timezone.utc))
#: The clock's bounds, in whole minutes (0142's CHECK arm and
#: `appeal_clock_minutes_in_bounds`): no setting keeps an unanswered appeal
#: silent for more than a day.
APPEAL_CLOCK_BOUNDS = (1, 1440)
#: How many of the appeals a beat could not escalate its sentence names;
#: the report names them all.
_NAMED_IN_SENTENCE = 10


#: Canonical SQL predicate tying a staged `appeal.answered` row (`_ans`) to
#: `spine.appeals` (`a`) as a valid, non-quarantined, genuinely sealed (or
#: still-pending-fold) human answer (issue #696). Written as ONE contiguous
#: plain string literal so `test_tenancy_guard`'s AST scan sees every tenant
#: join-leg beside its `FROM spine.<table>`.
#:
#: Defense against the `0131` ceiling (`folded = true` set without folding):
#: when `_ans.folded` is true, a matching sealed human `appeal.answered` row
#: must exist in `spine.events`, so marking a staged row folded without
#: sealing it onto the chain never closes her escalation.
#:
#: EACH CARD IS COMPARED TWICE, THE SECOND TIME ONLY FOR AN INDEX. The rule is
#: `IS NOT DISTINCT FROM`, and no index can serve it: alone, it proves every
#: answered appeal by a walk of the campus's chain, on every beat. The
#: `(... = ... OR ...)` after it is true wherever the rule is true, so it
#: changes no answer, and an index by card serves it.
#: On the chain, its arm for an answer WITHOUT a card is bounded on `seq`: by
#: the whole range of the type when the answer has no card, and by NULL when it
#: has one, so that an index then reads nothing for that arm. Unbounded, it
#: reads every card-free event of the campus for each answered appeal, and each
#: page a seat or a member opens writes one (`access.py`).
_SEALED_ANSWER_ROW_SQL = (
    "_ans.tenant_id = a.tenant_id "
    "AND _ans.card_id IS NOT DISTINCT FROM a.card_id "
    "AND (_ans.card_id = a.card_id "
    "  OR (_ans.card_id IS NULL AND a.card_id IS NULL)) "
    "AND _ans.literal = 'appeal.answered' "
    "AND isfinite(_ans.created_at) "
    "AND _ans.created_at <= clock_timestamp() "
    "AND (_ans.card_id IS NOT NULL OR (_ans.payload ? 'scope')) "
    "AND jsonb_typeof(_ans.payload->'appeal_id') = 'string' "
    "AND _ans.payload->>'appeal_id' = a.appeal_id::text "
    "AND jsonb_typeof(_ans.payload->'outcome') = 'string' "
    "AND _ans.payload->>'outcome' = a.answer_class "
    "AND jsonb_typeof(_ans.payload->'_actor') = 'object' "
    "AND ((_ans.payload->'_actor') - 'type' - 'ref') = '{}'::jsonb "
    "AND jsonb_typeof(_ans.payload->'_actor'->'type') = 'string' "
    "AND _ans.payload->'_actor'->>'type' = 'human' "
    "AND jsonb_typeof(_ans.payload->'_actor'->'ref') = 'string' "
    "AND _ans.payload->'_actor'->>'ref' = a.answered_by "
    "AND spine.is_visible_text(_ans.payload->'_actor'->>'ref') "
    "AND jsonb_typeof(_ans.payload->'reason') = 'string' "
    "AND spine.is_visible_text(_ans.payload->>'reason') "
    "AND (a.answer_class <> 'record_expired' "
    "  OR (jsonb_typeof(_ans.payload->'policy') = 'string' "
    "      AND spine.is_visible_text(_ans.payload->>'policy'))) "
    "AND NOT EXISTS (SELECT 1 FROM spine.staging_quarantine _ans_q "
    "  WHERE _ans_q.tenant_id = _ans.tenant_id "
    "  AND _ans_q.staging_row->>'staging_id' = _ans.staging_id::text) "
    "AND (NOT _ans.folded OR EXISTS (SELECT 1 FROM spine.events _ans_ev "
    "  WHERE _ans_ev.tenant_id = _ans.tenant_id "
    "  AND _ans_ev.card_id IS NOT DISTINCT FROM _ans.card_id "
    "  AND (_ans_ev.card_id = _ans.card_id "
    "    OR (_ans_ev.card_id IS NULL "
    "        AND _ans_ev.seq >= CASE WHEN _ans.card_id IS NULL "
    "              THEN '-9223372036854775808'::bigint END "
    "        AND _ans_ev.seq <= CASE WHEN _ans.card_id IS NULL "
    "              THEN '9223372036854775807'::bigint END)) "
    "  AND _ans_ev.literal = 'appeal.answered' "
    "  AND _ans_ev.actor_type = 'human' "
    "  AND _ans_ev.actor_ref = a.answered_by "
    "  AND jsonb_typeof(_ans_ev.payload->'appeal_id') = 'string' "
    "  AND _ans_ev.payload->>'appeal_id' = a.appeal_id::text "
    "  AND jsonb_typeof(_ans_ev.payload->'outcome') = 'string' "
    "  AND _ans_ev.payload->>'outcome' = a.answer_class "
    "  AND jsonb_typeof(_ans_ev.payload->'reason') = 'string' "
    "  AND spine.is_visible_text(_ans_ev.payload->>'reason') "
    "  AND _ans_ev.payload->>'reason' = _ans.payload->>'reason' "
    "  AND (a.answer_class <> 'record_expired' "
    "    OR (jsonb_typeof(_ans_ev.payload->'policy') = 'string' "
    "        AND spine.is_visible_text(_ans_ev.payload->>'policy') "
    "        AND _ans_ev.payload->>'policy' = _ans.payload->>'policy'))))"
)

#: Canonical SQL predicate for `sealed_appeal_answer_sql("a")` (issue #696).
#: Contiguous plain string literal so every `FROM spine.<table>` keeps its
#: tenant join-leg in the same AST constant. Its card comparisons are written
#: twice for the reason told at `_SEALED_ANSWER_ROW_SQL`.
_SEALED_APPEAL_ANSWER_SQL = (
    "(a.state = 'answered' "
    "AND a.answer_class IS NOT NULL "
    "AND a.answered_by IS NOT NULL "
    "AND EXISTS (SELECT 1 FROM spine.operators _ans_op "
    "  WHERE _ans_op.tenant_id = a.tenant_id "
    "  AND _ans_op.handle = a.answered_by) "
    "AND EXISTS (SELECT 1 FROM spine.event_staging _ans "
    "  WHERE _ans.tenant_id = a.tenant_id "
    "  AND _ans.card_id IS NOT DISTINCT FROM a.card_id "
    "  AND (_ans.card_id = a.card_id "
    "    OR (_ans.card_id IS NULL AND a.card_id IS NULL)) "
    "  AND _ans.literal = 'appeal.answered' "
    "  AND isfinite(_ans.created_at) "
    "  AND _ans.created_at <= clock_timestamp() "
    "  AND (_ans.card_id IS NOT NULL OR (_ans.payload ? 'scope')) "
    "  AND jsonb_typeof(_ans.payload->'appeal_id') = 'string' "
    "  AND _ans.payload->>'appeal_id' = a.appeal_id::text "
    "  AND jsonb_typeof(_ans.payload->'outcome') = 'string' "
    "  AND _ans.payload->>'outcome' = a.answer_class "
    "  AND jsonb_typeof(_ans.payload->'_actor') = 'object' "
    "  AND ((_ans.payload->'_actor') - 'type' - 'ref') = '{}'::jsonb "
    "  AND jsonb_typeof(_ans.payload->'_actor'->'type') = 'string' "
    "  AND _ans.payload->'_actor'->>'type' = 'human' "
    "  AND jsonb_typeof(_ans.payload->'_actor'->'ref') = 'string' "
    "  AND _ans.payload->'_actor'->>'ref' = a.answered_by "
    "  AND spine.is_visible_text(_ans.payload->'_actor'->>'ref') "
    "  AND jsonb_typeof(_ans.payload->'reason') = 'string' "
    "  AND spine.is_visible_text(_ans.payload->>'reason') "
    "  AND (a.answer_class <> 'record_expired' "
    "    OR (jsonb_typeof(_ans.payload->'policy') = 'string' "
    "        AND spine.is_visible_text(_ans.payload->>'policy'))) "
    "  AND NOT EXISTS (SELECT 1 FROM spine.staging_quarantine _ans_q "
    "    WHERE _ans_q.tenant_id = _ans.tenant_id "
    "    AND _ans_q.staging_row->>'staging_id' = _ans.staging_id::text) "
    "  AND (NOT _ans.folded OR EXISTS (SELECT 1 FROM spine.events _ans_ev "
    "    WHERE _ans_ev.tenant_id = _ans.tenant_id "
    "    AND _ans_ev.card_id IS NOT DISTINCT FROM _ans.card_id "
    "    AND (_ans_ev.card_id = _ans.card_id "
    "      OR (_ans_ev.card_id IS NULL "
    "          AND _ans_ev.seq >= CASE WHEN _ans.card_id IS NULL "
    "                THEN '-9223372036854775808'::bigint END "
    "          AND _ans_ev.seq <= CASE WHEN _ans.card_id IS NULL "
    "                THEN '9223372036854775807'::bigint END)) "
    "    AND _ans_ev.literal = 'appeal.answered' "
    "    AND _ans_ev.actor_type = 'human' "
    "    AND _ans_ev.actor_ref = a.answered_by "
    "    AND jsonb_typeof(_ans_ev.payload->'appeal_id') = 'string' "
    "    AND _ans_ev.payload->>'appeal_id' = a.appeal_id::text "
    "    AND jsonb_typeof(_ans_ev.payload->'outcome') = 'string' "
    "    AND _ans_ev.payload->>'outcome' = a.answer_class "
    "    AND jsonb_typeof(_ans_ev.payload->'reason') = 'string' "
    "    AND spine.is_visible_text(_ans_ev.payload->>'reason') "
    "    AND _ans_ev.payload->>'reason' = _ans.payload->>'reason' "
    "    AND (a.answer_class <> 'record_expired' "
    "      OR (jsonb_typeof(_ans_ev.payload->'policy') = 'string' "
    "          AND spine.is_visible_text(_ans_ev.payload->>'policy') "
    "          AND _ans_ev.payload->>'policy' = _ans.payload->>'policy'))))))"
)


_SQL_ALIAS_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_]*", re.ASCII)
_PG_MAX_IDENT_BYTES = 63
_SEALED_APPEAL_INNER_ALIASES = frozenset({"_ans", "_ans_op", "_ans_q", "_ans_ev"})
_ANSWER_ROW_TOKEN_RE = re.compile(r"\b(?:a\.|_ans\.|_ans_q\b|_ans_ev\b)")


def _validate_sql_alias(alias: str, *, name: str = "alias",
                        max_len: int = _PG_MAX_IDENT_BYTES) -> str:
    """Validate that `alias` is an exact `str` ASCII SQL identifier bounded to
    PostgreSQL's identifier limit (issue #3158)."""
    if (type(alias) is not str
            or len(alias) > max_len
            or _SQL_ALIAS_RE.fullmatch(alias) is None):
        raise ValueError(
            f"{name} must be an exact str SQL identifier matching "
            f"^[A-Za-z_][A-Za-z0-9_]*$ (at most {max_len} chars)")
    return alias


def _sealed_answer_row_sql(appeal_alias: str = "a",
                           stage_alias: str = "_ans") -> str:
    """WHERE predicate tying a staged `appeal.answered` row (`stage_alias`)
    to `spine.appeals` (`appeal_alias`) as a valid, non-quarantined human
    answer (issue #696). Shared by `sealed_appeal_answer_sql` and the member
    receipt readers (`appeal.receipt`, `appeal.contests`)."""
    _validate_sql_alias(appeal_alias, name="appeal_alias")
    _validate_sql_alias(stage_alias, name="stage_alias",
                        max_len=_PG_MAX_IDENT_BYTES - len("_ev"))
    appeal_lower = appeal_alias.lower()
    stage_lower = stage_alias.lower()
    inner_aliases = {f"{stage_lower}_q", f"{stage_lower}_ev"}
    if appeal_lower == stage_lower or appeal_lower in inner_aliases:
        raise ValueError(
            "appeal_alias and stage_alias must be distinct (case-insensitively) "
            "and must not collide with inner subquery aliases "
            f"({stage_alias}_q, {stage_alias}_ev)")
    if appeal_alias == "a" and stage_alias == "_ans":
        return _SEALED_ANSWER_ROW_SQL
    replacements = {
        "a.": f"{appeal_alias}.",
        "_ans.": f"{stage_alias}.",
        "_ans_q": f"{stage_alias}_q",
        "_ans_ev": f"{stage_alias}_ev",
    }
    return _ANSWER_ROW_TOKEN_RE.sub(
        lambda m: replacements[m.group(0)],
        _SEALED_ANSWER_ROW_SQL,
    )


def sealed_appeal_answer_sql(alias: str = "a") -> str:
    """SQL boolean predicate over a `spine.appeals` row aliased `alias`
    (issue #696): True iff the appeal is marked `'answered'` together with a
    matching, non-quarantined sealed human `appeal.answered` event in
    `spine.event_staging` (and in `spine.events` whenever `folded = true`) by
    a named seat of this campus.

    A bare row write (`UPDATE spine.appeals SET state = 'answered', ...`)
    without its sealed human `appeal.answered` act evaluates False, so no
    unsealed row write ends her escalation, silences the appeal clock, drops
    her from the page lane, or shows a forged answer on her receipt page."""
    _validate_sql_alias(alias, name="alias")
    if alias.lower() in _SEALED_APPEAL_INNER_ALIASES:
        raise ValueError(
            "alias must not collide with inner subquery aliases "
            "(_ans, _ans_op, _ans_q, _ans_ev)")
    if alias == "a":
        return _SEALED_APPEAL_ANSWER_SQL
    return re.sub(r"\ba\.", lambda _m: f"{alias}.", _SEALED_APPEAL_ANSWER_SQL)


def appeal_unanswered_sql(alias: str = "a") -> str:
    """SQL boolean predicate (issue #696): True iff appeal `alias` has NO
    sealed human `appeal.answered` act (`NOT sealed_appeal_answer_sql`)."""
    return "(NOT " + sealed_appeal_answer_sql(alias) + ")"


class AppealClockPartial(Exception):
    """Some appeals escalated and some could not: `report` is what moved,
    the counts of what failed by exception type (never its text, which can
    carry a row) and, under `failed_appeals`, the ids of the appeals that
    could not be escalated (an appeal id is a reference, never her data),
    so a seat can find each one. The worker records both
    (`worker._Partial`)."""

    def __init__(self, report: dict, sentence: str):
        super().__init__(sentence)
        self.report = report


def _appeal_clock_row(cur) -> tuple:
    """The clock's policy row, read as SQL `numeric` (a `Decimal`, never a
    float), and its version: the seal records which version ran out.
    Refuses LOUDLY, before anything is written, when the row is missing
    (`_clock_minutes`' law) or holds what the schema refuses (only a breach
    of the schema writes one): this sweep never guesses a number. Returns
    the minutes as an `int`, exact, because they are whole."""
    cur.execute(
        "SELECT (value->>'minutes')::numeric, version FROM spine.send_policy "
        "WHERE policy_key = %s ORDER BY version DESC LIMIT 1",
        (APPEAL_CLOCK_KEY,))
    row = cur.fetchone()
    if row is None:
        raise LookupError(
            f"send_policy carries no {APPEAL_CLOCK_KEY!r} row — the floor-4 "
            "clock is unconfigured and this sweep refuses to guess a number")
    minutes, version = row
    low, high = APPEAL_CLOCK_BOUNDS
    if (minutes is None or not minutes.is_finite()
            or minutes != minutes.to_integral_value()
            or not low <= minutes <= high):
        raise ValueError(
            f"send_policy's {APPEAL_CLOCK_KEY!r} row is not a whole number "
            f"of minutes from {low} to {high} — the schema refuses it, and "
            "this sweep refuses to guess a number")
    return int(minutes), version


def start_appeal_clock(cur, *, tenant_id: str, appeal_id: str,
                       provenance: dict | None,
                       opened_at: datetime | None = None) -> None:
    """Her clock starts when the door RECEIVED her contest: the server's own
    stamped `provenance.time` (`api/app.py::_server_provenance`; a queued
    contest keeps it through the drain), never later than now. Called by
    `appeal.open_appeal` inside its own transaction, after the appeal's
    insert. An unreadable or naive time stands in as now.

    When `opened_at` is supplied (`appeal.open_appeal` dating rows with
    post-lock `clock_timestamp()`), `started_at` clamps future door times
    against `LEAST(clock_timestamp(), opened_at, received)` so
    `appeal_clocks.started_at` matches `appeals.created_at` (migration 0142
    admits `<= clock_timestamp() + 1s`) while preserving D1's floor clamp and
    D2's `<= clock_timestamp()` clamp.

    (Round one of the attack, D1 and D2: never later than now, so the
    guard's refusal of a future start never refuses her contest; and never
    before the floor, `APPEAL_INSTANTS[0]`, which the schema refuses and
    which would roll back her contest's whole transaction. A door time
    before it is clamped to it: her appeal is due sooner, never silent.)"""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    appeal_id = require_canonical_uuid(appeal_id, field="appeal_id")
    norm_opened_at = (
        _normalize_opened_at(opened_at) if opened_at is not None else None
    )
    received = None
    if type(provenance) is dict:
        raw_time = provenance.get("time")
        if type(raw_time) is str:
            try:
                moment = datetime.fromisoformat(raw_time)
                received = _normalize_opened_at(moment)
            except (TypeError, ValueError):
                received = None
    if norm_opened_at is not None:
        cur.execute(
            "INSERT INTO spine.appeal_clocks (tenant_id, appeal_id, started_at) "
            "VALUES (%s, %s, GREATEST(LEAST(clock_timestamp(), %s::timestamptz, "
            "%s::timestamptz), %s::timestamptz))",
            (tenant_id, appeal_id, norm_opened_at, received, APPEAL_INSTANTS[0]))
        return
    cur.execute(
        "INSERT INTO spine.appeal_clocks (tenant_id, appeal_id, started_at) "
        "VALUES (%s, %s, GREATEST(LEAST(now(), %s::timestamptz), "
        "%s::timestamptz))",
        (tenant_id, appeal_id, received, APPEAL_INSTANTS[0]))


def sweep_appeal_clocks(conn, *, tenant_id: str, now=None) -> dict:
    """One pass of the appeal's clock — the worker's `appeal_clock` organ.
    Every unanswered appeal whose clock ran out and that has no escalation
    gets one: in one transaction per appeal, the clock row's escalation and
    the seal `report.stale_escalated{kind: appeal_unanswered}` on its card.
    Returns `{"escalated": n}` (and `cardless` when an appeal had no card to
    seal on). Raises `LookupError` (missing) or `ValueError` (a value the
    schema refuses) before anything is written when the policy row cannot
    be read, and `AppealClockPartial` after the others when any appeal
    could not be escalated, naming each such appeal.

    It reads `spine.appeals` itself and LEFT JOINs the clock, so an appeal
    with no clock row (one opened before 0142) is clocked from its own
    `created_at`; the age is `LEAST(started_at, created_at)` on the
    DATABASE's clock (`sweep_stale`'s law; `now` is unused). It never reads
    the card's base, overlay or anchor, and never writes `stale_pending` or
    an escalation task: an open case, a closed one, the un-anchored
    appeal's own card and a second appeal on one card are clocked alike.

    (Round one of the attack, D3 and D4: due-ness is computed in SQL from
    the policy row's own number, a whole number of minutes, and the clock
    recorded on the escalation and in its seal is that same number, never
    passed through a float. The fetch of due appeals loads only their ids:
    no instant is loaded into Python, so no row's instant can fail it, and
    each appeal then stands alone in its own transaction. A new clock row
    starts at its appeal's `created_at`, or at the floor if that is earlier
    (0004's column has none): before, one appeal the application's role
    dated before year one failed the fetch and silenced the campus.)"""
    del now  # the database's clock is the clock
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    with _read_snapshot(conn, require_repeatable_intrans=False) as opened_rr:
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            _require_read_committed(cur, conn=conn, default_only=opened_rr)
            minutes, version = _appeal_clock_row(cur)
            cur.execute(
                "SELECT a.appeal_id, a.card_id "
                "FROM spine.appeals a LEFT JOIN spine.appeal_clocks k "
                "  ON k.tenant_id = a.tenant_id AND k.appeal_id = a.appeal_id "
                "WHERE a.tenant_id = %s AND " + appeal_unanswered_sql("a") + " "
                "  AND k.escalated_at IS NULL "
                "  AND LEAST(k.started_at, a.created_at) "
                "      <= now() - make_interval(mins => %s::integer) "
                "ORDER BY LEAST(k.started_at, a.created_at), a.appeal_id",
                (tenant_id, minutes))
            due = cur.fetchall()
    opened, cardless, failed, failed_appeals = 0, 0, {}, []
    for appeal_id, card_id in due:
        try:
            with conn.transaction(), conn.cursor() as cur:
                # #3200: verify this per-appeal transaction is READ COMMITTED
                # before Statement 1 acquires FOR SHARE OF a so Statement 2's
                # `appeal_unanswered_sql("a")` always reads a fresh post-lock
                # MVCC snapshot (never a stale REPEATABLE READ / SERIALIZABLE
                # snapshot).
                _require_read_committed(cur, conn=conn, default_only=False)
                # her answer takes this row FOR UPDATE: take FOR SHARE first
                # so any in-flight answer commits before we evaluate
                # `event_staging` in a fresh READ COMMITTED snapshot (avoids
                # PG18 EvalPlanQual evaluating EXISTS against the pre-wait
                # snapshot; issue #696).
                cur.execute(
                    "SELECT a.routed_to FROM spine.appeals a "
                    "WHERE a.tenant_id = %s AND a.appeal_id = %s "
                    "FOR SHARE OF a",
                    (tenant_id, appeal_id))
                if cur.fetchone() is None:
                    continue
                cur.execute(
                    "SELECT a.routed_to FROM spine.appeals a "
                    "WHERE a.tenant_id = %s AND a.appeal_id = %s "
                    "AND " + appeal_unanswered_sql("a"),
                    (tenant_id, appeal_id))
                held = cur.fetchone()
                if held is None:
                    continue   # answered since the read: nothing to escalate
                # #3472: sample one post-lock `clock_timestamp()`, clamp
                # `EXCLUDED.started_at` into [APPEAL_INSTANTS[0], _clk.ts],
                # and preserve `LEAST(OLD.started_at, EXCLUDED.started_at)` on
                # conflict so an existing row with `started_at > clock_timestamp()`
                # (within 0142:125's 1s skew window) never trips 0142:171.
                cur.execute(
                    "WITH _clk AS (SELECT clock_timestamp() AS ts) "
                    "INSERT INTO spine.appeal_clocks (tenant_id, appeal_id, "
                    "started_at, escalated_at, clock_minutes, clock_version) "
                    "SELECT a.tenant_id, a.appeal_id, "
                    "GREATEST(LEAST(_clk.ts, a.created_at), "
                    "%s::timestamptz), "
                    "_clk.ts, %s::numeric, %s "
                    "FROM spine.appeals a CROSS JOIN _clk "
                    "WHERE a.tenant_id = %s AND a.appeal_id = %s "
                    "ON CONFLICT (tenant_id, appeal_id) DO UPDATE SET "
                    "started_at = LEAST(spine.appeal_clocks.started_at, "
                    "EXCLUDED.started_at), "
                    "escalated_at = EXCLUDED.escalated_at, "
                    "clock_minutes = EXCLUDED.clock_minutes, "
                    "clock_version = EXCLUDED.clock_version "
                    "WHERE spine.appeal_clocks.escalated_at IS NULL "
                    "RETURNING 1",
                    (APPEAL_INSTANTS[0], minutes, version, tenant_id,
                     appeal_id))
                if cur.fetchone() is None:
                    continue   # another beat escalated it first
                if card_id is not None:
                    cur.execute(
                        "INSERT INTO spine.event_staging (tenant_id, card_id, "
                        "literal, payload) VALUES (%s, %s, %s, %s)",
                        (tenant_id, card_id, "report.stale_escalated",
                         json.dumps({
                             "kind": APPEAL_KIND,
                             "appeal_id": str(appeal_id),
                             "clock_minutes": minutes,
                             "clock_version": version,
                             "routed_to": held[0],
                             "_actor": {"type": "system_job",
                                        "ref": "escalation.sweep"}})))
            opened += 1
            if card_id is None:
                # no writer births a card-less appeal since ruling 252
                # (`appeal.py`); a card-free seal would be quarantined by
                # card_scope, so it opens listed and paged, unsealed — counted
                # strictly after COMMIT (#3587).
                cardless += 1
        except _IsolationError:
            raise
        except Exception as exc:  # noqa: BLE001 — one appeal never silences the rest
            if _is_fatal_world_error(conn, exc):
                raise
            name = type(exc).__name__
            failed[name] = failed.get(name, 0) + 1
            failed_appeals.append(str(appeal_id))
    out = {"escalated": opened}
    if cardless:
        out["cardless"] = cardless
    if failed:
        named = ", ".join(failed_appeals[:_NAMED_IN_SENTENCE])
        more = len(failed_appeals) - _NAMED_IN_SENTENCE
        raise AppealClockPartial(
            {**out, "failed": failed, "failed_appeals": failed_appeals},
            f"{sum(failed.values())} unanswered appeal(s) past their clock "
            f"could not be escalated this beat: {named}"
            + (f" and {more} more (every id is in the report)"
               if more > 0 else ""))
    return out
