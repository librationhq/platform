# §5.0 step (4) — the flood damper. The step the slice-close adversarial
# pass found ABSENT from the code and from every docket, whose named
# consequence is SEC-5: unbounded `unverified` intake × per-tripwire
# handoff-with-human-confirmation is a **denial-of-service on the campus
# safety desk**.
#
# THREE LAWS SHAPE THIS DESIGN, and each one forecloses an easier option:
#
# 1. "no person-attached limit exists in v1 by structure, because any
#    such limit is a judgment and its machinery is not yet built" (§5.0,
#    §18's examples table). So the limiter keys on
#    **tenant × channel × tier × window** and NEVER on identity, IP, or
#    any per-person counter. The obvious rate-limiter — per-sender — is
#    the one the law forbids.
#
# 2. "overflow visibly queued and never dropped" + "no report is ever
#    silently lost — a dropped intake is a P1 incident by definition."
#    So the limiter is **admission control INTO the queue, never a
#    rejection**. Nothing here refuses, and nothing here raises on
#    volume. The fast path is protected; the report still lands.
#
# 3. "the overflow queue orders tripwire-lexicon and LEP/low-confidence-
#    language candidates first" (W5-P2) — because §5.1's LEP triage
#    floor is POST-intake, so without this an unverified LEP report
#    starves at the intake layer beneath the very floor built for it.
#
# NO NEW STATE: the window count is DERIVED from the store's own recent
# history (reports + still-queued overflow). A counter table would be a
# second source of truth that could disagree with the record.
#
# LIMIT ON "NO NEW STATE" — RULING 212 (2026-10-01, FD-1) & RULING 378
# (2026-11-12): the alternating guaranteed-share claim turn (`_OVERDUE_TURN`)
# IS process-local memory keyed by `(tenant_id, source_channel)`. Its limits
# are declared here rather than hidden:
#   · each process tracks its own turn independently (starting on the priority
#     turn on boot), so several processes draining one channel can align or
#     drift across restarts;
#   · when `_drain_locked` runs inside an outer transaction (`submit_report`
#     or an external `autocommit=False` caller), an outer rollback after the
#     claim exits can leave this process-local turn one step ahead until the
#     next claim;
#   · FD-1b (a migration storing the per-channel turn in PostgreSQL) is
#     required before the Phase 1 claim;
#   · Ruling 378 narrows Ruling 212: distress never yields — whenever a
#     `tripwire_lexicon` row is waiting on the channel, an overdue turn claims
#     the distress row instead and keeps the overdue turn armed for the next
#     claim once distress clears.
#
# SCOPE, DECLARED HONESTLY — the law has FIVE legs, and one of them is
# NOT closed here:
#
#   **SEC-5 REMAINS OPEN.** The law's rate-limit clause names two
#   targets: `unverified` intake AND **safety-desk handoff issuance**.
#   Only the first is damped here. The §5.8 handoff is unbuilt, so it
#   cannot be limited yet — but SEC-5's actual mechanism is
#   *per-tripwire handoff-with-human-confirmation*, and leg 5's priority
#   ordering CONCENTRATES that attack: a flood seeded with emergency
#   words drains first and becomes handoffs first. So this commit damps
#   the volume and re-points the residue; it does not close SEC-5.
#   Closing it is the §5.8 slice's obligation, recorded in the ledger.
#
# THE GROWTH CONDITION, NAMED (door R3): the backlog clears only while
# arrivals stay UNDER the cap. Above it the queue grows without bound
# and the surface's "it will be picked up" stops being true — that
# threshold is precisely what leg 4's Registry-seeded alarm exists to
# catch, and `overflow_age_seconds` is the reading it will use. Until
# the founder ratifies the number, the age is observable and the
# condition is written down; it is not pretended away.
#
# ponytail: `drain_overflow(limit=N)` is uncapped by the window on
# purpose — a future STANDING worker must impose its own rate, or it
# re-opens the desk-side flood this cap exists to damp. Docketed with
# the worker.
#
# The remaining out-of-scope legs (this lands legs 2a, 3 and 5):
# the content-keyed near-duplicate throttle (leg 1) needs a short-clock
# key store keyed BEFORE a report exists — `intake_meta.report_meta` is
# keyed by report_id and cannot serve it — so it needs **migration
# 0009** (0008 is the read-path indexes) and lands as its own
# door-sized commit inside G-13. The queue-age ALARM (leg 4) needs a
# founder-ratified Registry seed and a pager wire; the wire exists
# since 2026-08-28 (the page lane, `paging.py`) but this alarm is not
# among its ruled triggers, and the SEED is still his — parked as Q-6
# with ranked recommendations, and `overflow_age_seconds` here makes
# the age observable, which is the half that can be honest without his
# number. Both are recorded in the ledger, not silently deferred.
from contextlib import contextmanager
import contextvars
import hashlib
import json
import logging
import re
import threading
import unicodedata
from unittest.mock import Base as _MockBase
import uuid
from datetime import datetime

import psycopg

try:
    from psycopg.pq import TransactionStatus as _PgTransactionStatus
    _TX_IDLE = _PgTransactionStatus.IDLE
    _TX_ACTIVE = _PgTransactionStatus.ACTIVE
    _TX_INTRANS = _PgTransactionStatus.INTRANS
    _TX_INERROR = _PgTransactionStatus.INERROR
    _TX_UNKNOWN = _PgTransactionStatus.UNKNOWN
except Exception:  # pragma: no cover - defensive fallback
    _PgTransactionStatus = None
    _TX_IDLE = None
    _TX_ACTIVE = None
    _TX_INTRANS = None
    _TX_INERROR = None
    _TX_UNKNOWN = None

from packages.spine.intake.intake import (
    PRIORITY_ORDER,
    _STRICT_ISO_TS,
    _materialize_provenance,
    _normalize_aware_utc,
    _normalize_occurred_at,
    _require_canonical_uuid,
    _require_storable_text,
    engages,
    intake_report,
)
from packages.spine.intake.tripwire import _EXTRA_INVISIBLE as _TRIPWIRE_EXTRA_INVISIBLE
from packages.spine.reasons import (
    has_visible_character,
    require_visible_single_line,
)
from packages.spine.tenancy import TenancyContextError, assert_session_tenant

_UNSET = object()
_LOCKED_TX_CONN: contextvars.ContextVar[int | None] = contextvars.ContextVar(
    "_intake_damper_locked_tx_conn", default=None
)


class _DeadConnectionError(RuntimeError):
    """Raised by `_read_snapshot` when the database connection is closed,
    broken, `INERROR`, or `UNKNOWN` so `worker.run_forever()` can treat it as
    a reconnectable `WORLD` failure (#3717, #3718)."""


@contextmanager
def _locked_tx_scope(conn):
    """Mark `conn` as inside an advisory-locked `submit_report` / `drain_tick`
    transaction so internal `window_counts` / `drain_overflow` calls validate
    connection health without rejecting the caller's `READ COMMITTED` tx."""
    token = _LOCKED_TX_CONN.set(id(conn))
    try:
        yield
    finally:
        _LOCKED_TX_CONN.reset(token)


def _is_mock(value: object) -> bool:
    """True only for `unittest.mock.Base` doubles (immune to `@property __class__`)."""
    return issubclass(type(value), _MockBase)


def _read_closed(conn):
    try:
        return conn.closed
    except AttributeError as exc:
        if exc.obj is conn and exc.name == "closed":
            return _UNSET
        raise RuntimeError(
            "intake read refused: unreadable connection closed attribute"
        ) from None


def _read_broken(conn):
    try:
        return conn.broken
    except AttributeError as exc:
        if exc.obj is conn and exc.name == "broken":
            return _UNSET
        raise RuntimeError(
            "intake read refused: unreadable connection broken attribute"
        ) from None


def _read_autocommit(conn):
    try:
        return conn.autocommit
    except AttributeError as exc:
        if exc.obj is conn and exc.name == "autocommit":
            return _UNSET
        raise RuntimeError(
            "intake read refused: unreadable connection autocommit attribute"
        ) from None


def _read_info(conn):
    try:
        return conn.info
    except AttributeError as exc:
        if exc.obj is conn and exc.name == "info":
            return _UNSET
        raise RuntimeError(
            "intake read refused: unreadable connection info attribute"
        ) from None


def _read_tx_status(info):
    try:
        return info.transaction_status
    except AttributeError as exc:
        if exc.obj is info and exc.name == "transaction_status":
            return _UNSET
        raise RuntimeError(
            "intake read refused: unreadable connection transaction_status attribute"
        ) from None


def _read_cursor_method(conn):
    try:
        return conn.cursor
    except AttributeError as exc:
        if exc.obj is conn and exc.name == "cursor":
            return _UNSET
        raise RuntimeError(
            "intake read refused: unreadable connection cursor attribute"
        ) from None


def _read_transaction_method(conn):
    try:
        return conn.transaction
    except AttributeError as exc:
        if exc.obj is conn and exc.name == "transaction":
            return _UNSET
        raise RuntimeError(
            "intake read refused: unreadable connection transaction attribute"
        ) from None


def _safe_tx_status_label(status: object) -> str:
    """Identity-only diagnostic label (never calls `repr()` or `str()`)."""
    if _PgTransactionStatus is not None:
        if status is _TX_IDLE:
            return "IDLE"
        if status is _TX_ACTIVE:
            return "ACTIVE"
        if status is _TX_INTRANS:
            return "INTRANS"
        if status is _TX_INERROR:
            return "INERROR"
        if status is _TX_UNKNOWN:
            return "UNKNOWN"
    if status is _UNSET:
        return "<missing>"
    if status is None:
        return "None"
    return f"<{type(status).__name__}>"


def _check_read_conn_health(conn) -> tuple[str, object, bool]:
    """Single-read fail-closed connection-health preflight (#3717).

    Returns `(state, autocommit, is_conn_mock)` where `state` is one of:
      - `"idle"`: open healthy connection at exact `TransactionStatus.IDLE`
      - `"intrans"`: open healthy connection at exact `TransactionStatus.INTRANS`
      - `"minimal_stub"`: lightweight offline stub lacking both `.info` and `.autocommit`
      - `"mock"`: unconfigured `unittest.mock.Base` connection double
    """
    if conn is None:
        raise RuntimeError("intake read refused: database connection is required")
    is_conn_mock = _is_mock(conn)

    closed = _read_closed(conn)
    if closed is not _UNSET and not (is_conn_mock and _is_mock(closed)):
        if closed is not False:
            raise _DeadConnectionError("intake read refused: connection is closed")

    broken = _read_broken(conn)
    if broken is not _UNSET and not (is_conn_mock and _is_mock(broken)):
        if broken is not False:
            raise _DeadConnectionError("intake read refused: connection is broken")

    autocommit = _read_autocommit(conn)
    if autocommit is not _UNSET and not (is_conn_mock and _is_mock(autocommit)):
        if type(autocommit) is not bool:
            raise RuntimeError(
                "intake read refused: connection autocommit must be bool"
            )

    cursor_fn = _read_cursor_method(conn)
    if not callable(cursor_fn):
        raise RuntimeError(
            "intake read refused: connection must provide a callable cursor()"
        )

    info = _read_info(conn)
    if info is _UNSET:
        if autocommit is _UNSET:
            return "minimal_stub", _UNSET, is_conn_mock
        raise RuntimeError("intake read refused: connection info is unavailable")
    if info is None:
        raise RuntimeError("intake read refused: connection info is None")

    tx_status = _read_tx_status(info)
    if is_conn_mock and _is_mock(tx_status):
        return "mock", autocommit, is_conn_mock
    if _PgTransactionStatus is None:
        return "minimal_stub", autocommit, is_conn_mock
    if type(autocommit) is not bool:
        raise RuntimeError(
            "intake read refused: connection autocommit must be bool when info is present"
        )
    if type(tx_status) is _PgTransactionStatus:
        if tx_status is _TX_IDLE:
            tx_fn = _read_transaction_method(conn)
            if not callable(tx_fn):
                raise RuntimeError(
                    "intake read refused: IDLE connection must provide callable transaction()"
                )
            return "idle", autocommit, is_conn_mock
        if tx_status is _TX_INTRANS:
            return "intrans", autocommit, is_conn_mock
        if tx_status is _TX_INERROR or tx_status is _TX_UNKNOWN:
            raise _DeadConnectionError(
                "intake read refused: connection transaction_status is "
                f"{_safe_tx_status_label(tx_status)} (expected IDLE or INTRANS)"
            )
    raise RuntimeError(
        "intake read refused: connection transaction_status is "
        f"{_safe_tx_status_label(tx_status)} (expected IDLE or INTRANS)"
    )


def _verify_intrans_isolation(
    conn, *, is_conn_mock: bool, allow_read_committed: bool = False
) -> str:
    """Verify server-side `SHOW transaction_isolation` on an `INTRANS`
    connection, rejecting `MagicMock` cursors on non-mock connections, forged
    rows, non-exact-`str` values, `READ UNCOMMITTED`, and (by default)
    `READ COMMITTED` (#3717)."""
    with conn.cursor() as cur:
        if not is_conn_mock and _is_mock(cur):
            raise RuntimeError(
                "intake read refused: unexpected mock cursor on non-mock connection"
            )
        cur.execute("SHOW transaction_isolation")
        row = cur.fetchone()
    if (type(row) is not tuple and type(row) is not list) or len(row) < 1:
        raise RuntimeError(
            "intake read refused: unreadable SHOW transaction_isolation row"
        )
    iso = row[0]
    if type(iso) is not str:
        raise RuntimeError(
            "intake read refused: SHOW transaction_isolation returned non-str value"
        )
    if iso == "repeatable read" or iso == "serializable":
        return iso
    if allow_read_committed and iso == "read committed":
        return iso
    raise RuntimeError(
        "intake read refused: INTRANS transaction isolation is insufficient "
        "for snapshot read (expected REPEATABLE READ or SERIALIZABLE)"
    )


@contextmanager
def _read_snapshot(conn, *, require_snapshot_isolation: bool = True):
    """Run read-only damper/worker queries inside ONE consistent MVCC snapshot
    without leaking `INTRANS` (#3262, #3263, #3717).

    - Fails closed on `conn is None`, non-`False` `closed`/`broken` (including
      truthy/falsy traps and `@property AttributeError`), non-`bool`
      `autocommit`, partial connections, non-enum / forged `TransactionStatus`,
      `INERROR`/`ACTIVE`/`UNKNOWN`, and (when `require_snapshot_isolation=True`)
      `INTRANS` under `READ COMMITTED` / `READ UNCOMMITTED` / forged row /
      `MagicMock` cursor on a non-mock connection.
    - Live `IDLE` (BOTH `autocommit=False` AND `autocommit=True`): opens a
      `REPEATABLE READ, READ ONLY` transaction via `conn.transaction()`,
      returning `conn` cleanly to `IDLE` on both normal return and exceptions.
    - Live `INTRANS` under `REPEATABLE READ` / `SERIALIZABLE` (or caller-owned
      single-statement entry checks when `require_snapshot_isolation=False`):
      runs directly inside the caller's transaction.
    - Minimal offline stubs (lacking both `.info` and `.autocommit`) and
      unconfigured `unittest.mock` doubles: runs directly.
    """
    state, _autocommit, is_conn_mock = _check_read_conn_health(conn)
    if state == "minimal_stub" or state == "mock":
        yield
        return
    if state == "idle":
        with conn.transaction():
            with conn.cursor() as cur:
                if not is_conn_mock and _is_mock(cur):
                    raise RuntimeError(
                        "intake read refused: unexpected mock cursor on non-mock connection"
                    )
                cur.execute(
                    "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY"
                )
            yield
        return
    if require_snapshot_isolation:
        _verify_intrans_isolation(
            conn, is_conn_mock=is_conn_mock, allow_read_committed=False
        )
    yield

# Registry seeds — founder-ratifiable values, named here so his number
# replaces a constant rather than a design.
ADMISSION = {
    "unverified_per_window": 20,
    "window_seconds": 60,
}

# The law's claim order (W5-P2), DECLARED — never passed as a query
# parameter again. It appears in three places that must agree: here,
# inline in `_CLAIM_SQL` below, and in 0008's index expression. All
# three are pinned together by `test_claim_order_matches_the_law`,
# because the repo already learned this lesson one migration over —
# 0003's CHECK lists are pinned to the statespec enums with the comment
# "hand-verified once is free to drift silently; this is not."

# Registry seeds for the CONTENT-KEYED throttle (§5.0 step 4's first
# clause) — founder-ratifiable, named so his number replaces a constant
# rather than a design, exactly as ADMISSION is.
BURST = {
    # The 1st report IS the report; the 2nd is CORROBORATION; the 3rd
    # and beyond are a burst. Deliberately generous at the low end:
    # collapsing a second independent witness is the expensive mistake,
    # and queueing is cheap.
    "identical_tolerance": 2,
    # "expires with the burst" (§18) — every hit pushes this out, so the
    # key lives exactly as long as the burst continues and no longer.
    "window_seconds": 60,
}

# Ruling 212 (2026-10-01, FD-1): how long a queued report waits before it
# counts as overdue for the guaranteed-share alternating claim. Captured at
# import time from the admission window (60 s); founder-ratifiable like
# ADMISSION and BURST.
OVERDUE_SECONDS = ADMISSION["window_seconds"]

# Ruling 212 (FD-1): process-local alternation keyed on
# `(tenant_id, source_channel)`. False = priority order (`_CLAIM_SQL`);
# True = overdue turn (`_claim_overdue_row`, riding 0141's partial index and
# yielding to waiting distress under Ruling 378). Idle False entries are
# evicted so retired keys never accumulate. Replaced by FD-1b's stored
# per-channel turn before Phase 1.
_TURN_LOCK = threading.Lock()
_OVERDUE_TURN: dict[tuple[str, str], bool] = {}


def _turn_key(tenant_id: str, source_channel: str) -> tuple[str, str]:
    return (_require_canonical_uuid(tenant_id, field="tenant_id"),
            source_channel)


def _is_overdue_turn(tenant_id: str, source_channel: str) -> bool:
    key = _turn_key(tenant_id, source_channel)
    with _TURN_LOCK:
        return _OVERDUE_TURN.get(key, False)


def _set_overdue_turn(tenant_id: str, source_channel: str,
                      overdue: bool) -> None:
    key = _turn_key(tenant_id, source_channel)
    with _TURN_LOCK:
        if overdue:
            _OVERDUE_TURN[key] = True
        else:
            _OVERDUE_TURN.pop(key, None)


def _reset_claim_turns() -> None:
    """Clear process-local claim alternation state (test isolation)."""
    with _TURN_LOCK:
        _OVERDUE_TURN.clear()

#: Durable throttle log constants (founder ruling 165, 2026-09-30 — "every
#: throttling is logged"; issue #2368). Rides the registered card-free system
#: literal `degrade.entered` (0002; 0127 `card_scope`: `card_id IS NULL AND
#: payload ? 'scope'`), so every `submit_report()` damper throttle enters the
#: insert-only, hash-chained, FORCE-RLS proof log (`spine.event_staging` ->
#: `spine.events`) atomically with `spine.intake_overflow`, carries zero
#: reporter PII or content words, and survives `_FINISH_SQL` scrubbing (ruling
#: 160) and maintenance purge (ruling 172).
THROTTLE_EVENT_LITERAL = "degrade.entered"
THROTTLE_EVENT_SCOPE = "intake.damper"
THROTTLE_CAUSE_BURST = "burst_collapse"
THROTTLE_CAUSE_CAP = "channel_cap"
THROTTLE_CAUSES = frozenset({THROTTLE_CAUSE_BURST, THROTTLE_CAUSE_CAP})
_MAX_THROTTLE_LOG_LIMIT = 10000
_MAX_DEFERRAL_SECONDS = 86400 * 365

_SPACE = re.compile(r"\s+")


def _trim_non_word_edges(text: str) -> str:
    """Linear O(N) two-pointer trim over Unicode `\\w` boundaries (#3264).

    Python `re.UNICODE` defines `\\w` as `c == '_' or c.isalnum()` across all
    1,114,112 code points; scanning inward from both ends is byte-identical
    to `re.sub(r'^\\W+|\\W+$', '', text)` without quadratic NFA backtracking
    on long runs of non-word characters (including 4x NFKC-expanding `U+2057`
    / `U+2A0C`).
    """
    n = len(text)
    lo = 0
    while lo < n and not (text[lo] == "_" or text[lo].isalnum()):
        lo += 1
    if lo == n:
        return ""
    hi = n
    while hi > lo and not (text[hi - 1] == "_" or text[hi - 1].isalnum()):
        hi -= 1
    return text[lo:hi]


# Issue #3178: non-lexical Unicode Default_Ignorable_Code_Point Mn fillers
# already stripped by `tripwire._is_invisible()` (via category Mn) that carry
# no reader-visible or lexical meaning and must also be ignored by
# `content_key()` so burst collapse cannot be evaded by inserting them, while
# keeping lexical Mn/Mc combining marks (Thai, Devanagari, Hebrew, Arabic)
# untouched.
_DAMPER_EXTRA_IGNORABLE = frozenset({
    "\U00016fe4",  # KHITAN SMALL SCRIPT FILLER
    "\U0001bc9d",  # DUPLOYAN THICK LETTER SELECTOR
})


def _ignorable(c: str) -> bool:
    """Carries no meaning a reader could see: format chars (Cf), Private Use
    Area code points (Co, #2962), enclosing marks (Me, #3178),
    default-ignorable/blank fillers (tripwire._EXTRA_INVISIBLE, #2962;
    _DAMPER_EXTRA_IGNORABLE, #3178), and the variation selectors. NEVER a
    lexical combining mark (Mn, Mc) — in Thai, Devanagari, Hebrew and Arabic
    those ARE the word."""
    o = ord(c)
    return (unicodedata.category(c) in ("Cf", "Co", "Me")
            or c in _TRIPWIRE_EXTRA_INVISIBLE
            or c in _DAMPER_EXTRA_IGNORABLE
            or 0xFE00 <= o <= 0xFE0F or 0xE0100 <= o <= 0xE01EF)

# How many queued submissions a single arrival may carry forward.
_DRAIN_BATCH = 3

# THE WORLD, not the row. PUBLIC: the standing worker must classify
# failures by the same rule the drain does, and one definition is the
# only way that stays true.
# A failure of this class says nothing about the
# submission, so the row stays queued and claimable and drains when the
# world recovers. psycopg's own definition of InterfaceError is "an
# error related to the database INTERFACE rather than the database
# itself"; OSError subsumes TimeoutError and ConnectionError.
# SystemExit and KeyboardInterrupt are BaseException and slip past
# `except Exception` by construction, which is the behaviour we want.
# Everything OUTSIDE this set — DataError, IntegrityError,
# ProgrammingError, ValueError, KeyError, TypeError — is row-shaped, and
# stays poison. Widening here must never narrow that.
WORLD = (psycopg.OperationalError, psycopg.InternalError,
          psycopg.InterfaceError, OSError, MemoryError)

# NOT THE ROW EITHER, AND NOT THE WORLD (founder ruling 160's reading,
# 2026-09-30: "a missing permission is never filed as poison"). A privilege
# the connected role lacks says nothing about the submission, so the row
# stays queued with its words. It is kept OUT of `WORLD` on purpose: the
# standing worker backs off quietly and retries a world failure, and a
# missing grant does not heal by waiting, so it ends the worker loudly
# (`worker.run_forever` lets every non-WORLD error through) ~~and reaches
# the arriving member's request as the error it is.~~ — 2026-11-22 (#510
# round two, F4): the arriving member's request is not where it surfaces.
# `submit_report` catches `MISSING_RIGHT`, and only it, around its
# opportunistic drain, logs one line, and her submission goes on to its
# own disposition. A missing right is about the role, so it must not cost
# her report either.
# The class is SQLSTATE 42501, and PostgreSQL raises it for two causes: a
# grant the role lacks, and a row-security policy that refuses a write
# ("new row violates row-level security policy"; #510 round three ran
# one). Both are about the role's access, never the row or her report,
# so both are held here; the arrival's log line names the SQLSTATE and
# does not claim which.
MISSING_RIGHT = (psycopg.errors.InsufficientPrivilege,)
NOT_THE_ROW = WORLD + MISSING_RIGHT

_MAX_EXC_WALK_DEPTH = 32
_MAX_EXC_WALK_NODES = 256
_TENANCY_FAULT_PREFIXES = (
    "this session's `app.tenant_id` is not a readable tenant id (",
    "this session has no tenant context (`app.tenant_id` unset).",
    "the session carries no tenant context (`app.tenant_id` unset)",
)


def _iter_exception_graph(exc: BaseException):
    """Walk `exc` across `__cause__`, `__context__`, and
    `BaseExceptionGroup.exceptions` using exact C-level type checks
    (`issubclass(type(e), ...)`) and `BaseException` descriptors (immune to
    `@property def __class__` and `@property def __cause__` spoofs), with an
    `id`-based cycle guard and bounded depth/node budget (#3718)."""
    seen: set[int] = set()
    stack: list[tuple[BaseException, int]] = [(exc, 0)]
    visited = 0
    while stack and visited < _MAX_EXC_WALK_NODES:
        cur, depth = stack.pop()
        t_cur = type(cur)
        if not issubclass(t_cur, BaseException):
            continue
        cid = id(cur)
        if cid in seen:
            continue
        seen.add(cid)
        visited += 1
        yield cur
        if depth >= _MAX_EXC_WALK_DEPTH:
            continue
        if issubclass(t_cur, BaseExceptionGroup):
            try:
                sub_excs = BaseExceptionGroup.exceptions.__get__(cur, t_cur)
            except Exception:
                sub_excs = ()
            if type(sub_excs) is tuple:
                for sub in reversed(sub_excs):
                    if issubclass(type(sub), BaseException):
                        stack.append((sub, depth + 1))
        try:
            ctx = BaseException.__context__.__get__(cur, t_cur)
        except Exception:
            ctx = None
        if ctx is not None and issubclass(type(ctx), BaseException):
            stack.append((ctx, depth + 1))
        try:
            cause = BaseException.__cause__.__get__(cur, t_cur)
        except Exception:
            cause = None
        if cause is not None and issubclass(type(cause), BaseException):
            stack.append((cause, depth + 1))


def _find_exact_exception(
    exc: BaseException, types: tuple
) -> BaseException | None:
    """Return the first exception in `exc`'s causal/context/group graph whose
    true C type satisfies `issubclass(type(e), types)`, else `None` (#3718)."""
    for node in _iter_exception_graph(exc):
        if issubclass(type(node), types):
            return node
    return None


def _is_genuine_tenancy_fault(exc: BaseException) -> bool:
    """True when `exc` (or any node in its graph) is an exact `ValueError` or
    `TenancyContextError` raised by `packages.spine.tenancy.assert_session_tenant`
    / `session_tenant` for an unset, unreadable, or mismatched session
    `app.tenant_id` (#3718, #619)."""
    for node in _iter_exception_graph(exc):
        node_type = type(node)
        if node_type is not ValueError and node_type is not TenancyContextError:
            continue
        try:
            args = BaseException.args.__get__(node, node_type)
        except Exception:
            continue
        if type(args) is not tuple or not args:
            continue
        msg = args[0]
        if type(msg) is not str:
            continue
        if msg.startswith(_TENANCY_FAULT_PREFIXES):
            return True
        if (
            msg.startswith("the session's tenant is ")
            and "where row-level security binds" in msg
        ):
            return True
    return False


def _conn_is_dead(conn) -> bool:
    """True iff `conn` is a non-mock connection reporting exact `closed is True`,
    `broken is True`, or `transaction_status` in `(`INERROR`, `UNKNOWN`)`
    (#3718). Never raises."""
    if conn is None or _is_mock(conn):
        return False
    try:
        if _read_closed(conn) is True:
            return True
    except Exception:
        return True
    try:
        if _read_broken(conn) is True:
            return True
    except Exception:
        return True
    if _PgTransactionStatus is not None:
        try:
            info = _read_info(conn)
            if info is not _UNSET and info is not None:
                st = _read_tx_status(info)
                if st is _TX_INERROR or st is _TX_UNKNOWN:
                    return True
        except Exception:
            return True
    return False


def _is_not_the_row(exc: BaseException, *, conn=None) -> bool:
    """True when `exc` represents a `WORLD` outage, `MISSING_RIGHT` (Ruling 160),
    dead/broken connection, or genuine session tenancy fault — never a poisoned
    queue row (#3718)."""
    if _find_exact_exception(exc, NOT_THE_ROW) is not None:
        return True
    if _find_exact_exception(exc, (_DeadConnectionError,)) is not None:
        return True
    if _is_genuine_tenancy_fault(exc):
        return True
    return _conn_is_dead(conn)


def _find_reconnectable_world_error(
    exc: BaseException, *, conn=None
) -> BaseException | None:
    """Return the reconnectable `WORLD` / dead-connection error for
    `worker.run_forever()`, or `None` if the failure must end the worker loudly
    (#3718)."""
    world_node = _find_exact_exception(exc, WORLD)
    if world_node is not None:
        return world_node
    dead_node = _find_exact_exception(exc, (_DeadConnectionError,))
    if dead_node is not None:
        return dead_node
    if _conn_is_dead(conn):
        return exc
    return None

_log = logging.getLogger(__name__)

# WHAT "ACTIVE" MEANS FOR A QUEUE ROW — ONE DEFINITION FOR EVERY READER
# (founder ruling 160, 2026-09-30: "every reader of the queue must agree on
# what 'active' means"). The runtime role cannot delete (0116), so a row
# that has left the queue STAYS in the table, marked `drained_at` and with
# the person's words removed (`_FINISH_SQL`). A row is active, i.e.
# waiting, while `drained_at IS NULL`: the claim, the backlog pressure
# count, the unchanneled sweep, the oldest-waiting age and the standing
# worker's channel reads all carry this predicate, and 0020/0023's
# `console.intake_backlog` has filtered on the same column since it was
# written. `drained_at` means "left the queue": landed as a report or an
# appeal, or carried to the dead letter.
ACTIVE = "drained_at IS NULL"

# A model-free floor heuristic — NOT language identification. §5.1's LEP
# handling is post-intake and model-fed; this only decides QUEUE ORDER.
# BOTH its error directions are named honestly, because the earlier
# comment claimed only one (door F7):
#   · terse English ("Broken window third floor east wing") trips the
#     ratio and is drained EARLY — harmless to that reporter, but it
#     dilutes the lane, so the ratio stays deliberately low;
#   · a SHORT unaccented non-English report ("La puerta no cierra")
#     falls under the word floor and is drained as `normal` — a real
#     miss, in the starvation class this leg exists to prevent. The
#     floor is 6 words because below that a stopword ratio is noise,
#     not signal. Closing that gap needs the content-key store (leg 1)
#     or the model (§5.1), and it is docketed, not pretended away.
# Issue #2470: four disjoint closed-class word sets for model-free W5-P2
# queue ordering (never language identification; §5.1 runs post-intake).
#
# 1. `_EN_STRONG`: unambiguous English function words, contractions
#    (normalized via `_TYPOGRAPHIC`), and strictly English-only 2-letter
#    function words (`it`, `if`, `up`).
_EN_STRONG = frozenset({
    "it", "if", "up",
    "the", "and", "there", "for", "with", "this", "that",
    "from", "about", "out", "can", "please", "help", "she", "they",
    "you", "were", "been", "near", "under", "over", "into",
    "have", "had", "does", "did", "but", "all", "any", "some",
    "our", "your", "their", "his", "her", "its", "him", "them",
    "who", "what", "when", "where", "which", "why", "how",
    "because", "could", "would", "should", "just", "now", "here",
    "very", "after", "before", "between", "through", "around",
    "down", "off", "only", "other", "being", "cannot",
    "something", "someone", "somebody", "somewhere", "everyone",
    "everything", "nothing", "anyone", "anything", "anywhere", "nobody",
    "behind", "outside", "inside", "along", "across", "above", "below",
    "toward", "towards", "without", "within", "against", "during",
    "until", "since", "while", "although", "though", "whether",
    "again", "then", "than", "these", "those", "such", "much",
    "more", "many", "few", "both", "each", "every", "another",
    "either", "neither", "own", "too", "really", "always", "never",
    "already", "almost", "enough", "ever", "often", "away", "back", "else",
    "can't", "don't", "won't", "isn't", "aren't", "wasn't", "weren't",
    "doesn't", "didn't", "haven't", "hasn't", "couldn't", "wouldn't",
    "shouldn't", "i'm", "i'll", "i've", "i'd", "we're", "we've", "we'll",
    "we'd", "they're", "they've", "they'll", "you're", "you've", "you'll",
    "it's", "that's", "there's", "what's", "let's", "he's", "she's",
    "who's", "where's",
    "dont", "cant", "wont", "isnt", "arent", "wasnt", "werent", "doesnt",
    "didnt", "havent", "hasnt", "couldnt", "wouldnt", "shouldnt",
})

# 2. `_EN_WEAK` + `_LANG_HOMOGRAPHS`: English function words that also occur
#    as high-frequency words in other Latin-script languages. A matched subset
#    contained in any single language's `_LANG_HOMOGRAPHS` entry is never
#    credited as English on its own without `_EN_STRONG` corroboration.
_EN_WEAK = frozenset({
    "a", "an", "am", "at", "be", "by", "he", "i", "in", "is",
    "my", "of", "on", "to", "we",
    "not", "has", "was", "will", "are", "same", "most", "even",
})

_LANG_HOMOGRAPHS = (
    frozenset({"a", "an", "on"}),                                          # FR
    frozenset({"a", "i", "in"}),                                           # IT
    frozenset({"a", "he", "has"}),                                         # ES
    frozenset({"a"}),                                                      # PT
    frozenset({"am", "an", "in", "was", "will", "not"}),                   # DE
    frozenset({"a", "by", "i", "most", "my", "on", "same", "to", "was"}),  # PL
    frozenset({"even", "in", "is", "of", "was", "we"}),                    # NL
    frozenset({"a", "am", "an", "are", "in"}),                             # RO
    frozenset({"at"}),                                                     # TL
    frozenset({"at", "by", "i"}),                                          # NO/DA
)
# Hungarian homographs `{a, be, is}`: vetoed whenever `"be"` is present
# (covering `{a, be}`, `{be, is}`, and `{a, be, is}`) without vetoing
# ordinary English `{a, is}`.
_HU_HOMOGRAPHS = frozenset({"a", "be", "is"})

# 3. `_NON_EN_STRONG`: strictly 3+ char unambiguous closed-class non-English
#    function words (Spanish, French, Italian, Portuguese, German, Polish,
#    Dutch, Romanian), audited disjoint from `_EN_STRONG`, `_EN_WEAK`,
#    `_NON_EN_SHORT`, and ordinary English words.
_NON_EN_STRONG = frozenset({
    # Spanish (unaccented)
    "que", "por", "pero", "esta", "este", "esto", "estos", "estas",
    "muy", "una", "unos", "unas", "donde", "cuando", "porque", "quien",
    "quienes", "nadie", "algo", "todos", "toda", "todas",
    "puedo", "puede", "pueden", "podemos", "tiene", "tienen", "tengo",
    "estoy", "estan", "estamos", "viene", "vienen", "venir", "hacer",
    "aqui", "alli", "ahora", "hoy", "ayer", "desde", "hasta", "entre",
    "sobre", "tambien", "ayuda",
    # French (unaccented)
    "dans", "avec", "mais", "qui", "quoi", "sont", "nous", "vous",
    "elles", "tous", "toute", "toutes", "rien", "personne",
    "peux", "peut", "pouvons", "pouvez", "peuvent", "besoin", "faire",
    "etre", "avoir", "chez", "depuis", "alors", "aussi", "ici", "tres",
    "trop", "aucun", "aucune", "notre", "votre", "leur", "leurs",
    "cette", "c'est", "n'est", "j'ai", "qu'il", "s'il",
    # Italian (unaccented)
    "che", "gli", "degli", "delle", "della", "dello", "nella", "nello",
    "nelle", "negli", "sulla", "dalla", "alla", "allo", "alle", "agli",
    "quando", "perche", "nessuno", "niente", "nulla", "tutto", "tutti",
    "posso", "puo", "possiamo", "possono", "sono", "siamo", "siete",
    "abbiamo", "hanno", "stato", "stata", "questo", "questa", "questi",
    "queste", "quello", "quella", "anche", "ancora", "molto", "poco",
    "oggi", "bene", "senza", "sopra", "sotto", "dopo", "mio", "miei",
    "tuo", "tua", "nostro", "nostra", "vostro", "loro",
    # Portuguese (unaccented)
    "nao", "umas", "pelo", "pela", "pelos", "pelas", "onde", "ninguem",
    "tudo", "tenho", "temos", "estou", "estao", "fazer", "agora", "hoje",
    "ontem", "muito", "menos", "tambem", "meu", "minha", "meus", "minhas",
    "seu", "sua", "seus", "suas", "nosso", "nossa", "isso", "isto",
    "esse", "essa", "consigo", "consegue", "preciso", "precisa", "ajuda",
    # German (unaccented)
    "der", "das", "und", "ist", "sind", "nicht", "ein", "eine", "einem",
    "einen", "einer", "eines", "dem", "auf", "bei", "vom", "zum",
    "zur", "fuer", "unter", "nach", "seit", "ohne", "durch", "gegen",
    "aber", "oder", "weil", "dass", "wenn", "wann", "wie", "wer", "ich",
    "wir", "ihr", "sie", "uns", "euch", "mein", "meine", "dein", "sein",
    "seine", "unser", "unsere", "kann", "kannst", "konnen", "muss",
    "mussen", "darf", "soll", "wird", "werden", "habe", "haben", "hatte",
    "gibt", "geben", "hier", "dort", "jetzt", "heute", "gestern", "immer",
    "noch", "schon", "sehr", "mehr", "keine", "kein", "keinen", "alles",
    "nichts", "niemand", "etwas", "bitte", "hilfe",
    # Polish (unaccented)
    "jest", "nie", "czy", "dla", "bez", "przed", "przez", "przy",
    "oraz", "albo", "lub", "kto", "kogo", "czego", "gdzie", "kiedy",
    "dlaczego", "ktory", "ktora", "ktore", "tego", "tym", "tych",
    "taki", "taka", "takie", "moj", "moja", "moje", "moim", "nasz",
    "nasza", "nasze", "wasz", "mnie", "jemu", "niego", "moge", "moze",
    "mozemy", "moga", "masz", "mamy", "macie", "maja", "byl", "byla",
    "bylo", "byli", "bedzie", "bede", "tutaj", "teraz", "dzis", "dzisiaj",
    "wczoraj", "bardzo", "juz", "jeszcze", "tylko", "zawsze", "nigdy",
    "nikt", "wszystko", "prosze", "pomoc", "tez", "byc",
    # Dutch (unaccented)
    "het", "een", "niet", "voor", "maar", "ook", "zijn", "heeft", "hebben",
    "deze", "naar", "waar", "wanneer", "waarom", "geen", "iemand", "daar",
    "vandaag", "gisteren", "altijd", "nooit", "mijn", "jouw", "onze",
    "jullie", "kunnen", "moet", "moeten", "zou", "zouden", "wordt", "worden",
    # Romanian (unaccented)
    "lui", "pentru", "este", "sunt", "fost", "cand", "unde", "daca",
    "nici", "nimeni", "nimic", "acum", "astazi", "ieri", "aici", "acolo",
    "foarte", "mult", "fara", "peste", "dupa", "catre", "despre",
    "acest", "aceasta", "aceste", "nostru", "noastra", "vostru",
    "poate", "putem", "puteti", "avea", "trebuie", "ajutor",
    # Tagalog (unaccented)
    "ang", "mga", "hindi", "dito", "doon", "wala", "kasi",
    # Norwegian / Danish (unaccented)
    "ikke", "eller", "skal", "hvordan", "ingen",
    # Hungarian (unaccented)
    "nem", "hogy", "egy", "vagy", "mert", "csak", "nincs", "tudok",
})

# 4. `_NON_EN_SHORT`: strictly 2-char closed-class non-English function words.
#    Never triggers LEP on a single hit alone (preserving English phrases like
#    `en route`, `de facto`, `La Mesa`); vetoes single-language `_EN_WEAK`
#    rescue and corroborates `_NON_EN_STRONG` or a second short particle when
#    no `_EN_STRONG` word is present.
_NON_EN_SHORT = frozenset({
    "de", "la", "le", "du", "au", "un", "el", "en", "al", "il", "lo",
    "di", "da", "si", "se", "su", "na", "za", "od", "po", "ze", "sa",
    "ma", "zu", "er", "es", "op", "te", "cu", "pe", "nu", "ca", "im",
})

# Explicit Latin-letter range (0x0041..0x024F, excluding U+00D7/U+00F7 math
# symbols) so word tokenization after `_script_evidence` drops punctuation,
# brackets, underscores, emoji, and pure-digit padding without reading
# CPython's `\w` Unicode table. Alphanumeric runs stay intact so hex tags or
# room identifiers like `304B` never fragment into spurious letter tokens.
_LEP_LETTER_CLASS = "A-Za-z\u00c0-\u00d6\u00d8-\u00f6\u00f8-\u024f"
_LEP_WORD_RE = re.compile(
    rf"[{_LEP_LETTER_CLASS}0-9]+(?:'[{_LEP_LETTER_CLASS}0-9]+)*"
)
_LEP_HAS_LETTER_RE = re.compile(rf"[{_LEP_LETTER_CLASS}]")


# Door F7: an iOS smart apostrophe, an em dash or an emoji is NOT
# language evidence, and flooding the LEP lane with ordinary
# mobile-typed English dilutes the very floor W5-P2 built. Normalise
# those away first — but NEVER fold accents (tripwire._fold does, which
# is why it cannot be reused here): the accent IS the signal.
_TYPOGRAPHIC = str.maketrans({
    "\u2019": "'", "\u2018": "'", "\u201c": '"', "\u201d": '"',
    "\u2014": "-", "\u2013": "-", "\u2026": "...",
})


# **THIS FUNCTION'S ANSWER DEPENDS ON WHICH UNICODE TABLE THE
# INTERPRETER SHIPS** (⟢ 2026-08-30, the unicode-pin door's closing
# finding). `unicodedata.category` reads the table shipped with CPython.
# The measurements compared Python 3.12 (Unicode 15.0.0) and Python 3.14
# (Unicode 16.0.0). The required product checks now use 3.14, like the image.
#
# **THIS IS NOT A PRODUCTION INCIDENT FOR THIS FUNCTION, AND SAYING SO
# ACCURATELY MATTERS MORE THAN MAKING IT SOUND URGENT.** `Dockerfile`'s
# runtime stage — the last `FROM`, the one carrying the `uvicorn` CMD —
# is `FROM python:3.14-slim`, so on THIS leg the SHIPPING interpreter
# is on 16.0.0 and already has the behaviour door F7 intended.
#
# **THAT SENTENCE IS TRUE OF `_script_evidence` AND WAS ONCE READ AS A
# REASSURANCE ABOUT THE WHOLE INTAKE PATH** (⟢ same night, the
# unicode-table door's B1). It is not one. `tripwire._PATTERN`'s `\b`
# leg — the first branch of `priority_of` below, and the emergency
# lane — runs the OTHER WAY: there PRODUCTION is the interpreter that
# misses for the 5,026 code points measured there. Read the sweep
# lower in this block before taking any sentence here as a statement
# about the lane rather than about this function.
#
# The divergence below broke the former Python 3.12 support declaration.
# In #450 the founder set the package minimum to Python 3.14. The function
# still reads the interpreter's table.
#
# Driven on both, over all 1,114,112 code points, through this function:
#
#     _script_evidence(c) is TRUE for  1,106,017 code points at 15.0.0
#                                      1,105,273 code points at 16.0.0
#     difference: 744, ALL in one direction (TRUE at 15.0.0, FALSE at
#     16.0.0). Their category at 16.0.0: So 742 · Sm 2. Their category
#     at 15.0.0: Cn 744 — every one UNASSIGNED. First few: U+2427-2429
#     (SYMBOL FOR DELETE …), U+2FFC-2FFE (IDEOGRAPHIC DESCRIPTION …).
#
# An unassigned code point cannot be recognised as a symbol, so it is
# not stripped, so `ord(c) > 0x24F` reads it as script evidence. That
# runs through `_looks_lep_or_low_confidence` into `priority_of`:
# **`priority_of("… " + c)` returns `normal` on 16.0.0 and
# `lep_low_confidence` on 15.0.0 for all 744 of them.** A member's
# report lands in a different lane depending on which Python ran the
# intake, and nothing in this tree reds. `test_damper`'s
# `test_the_LANE_A_REPORT_LANDS_IN_MOVES_WITH_THE_UNICODE_TABLE` is the
# witness; it derives the comparison from `unicodedata.ucd_3_2_0`, the
# frozen second table every CPython carries, so it runs identically on
# both interpreters instead of being green on one and unrun on the other.
#
# **THE DIRECTION CONVICTS IT AGAINST DOOR F7's OWN INTENT** stated
# above: an emoji "is NOT language evidence, and flooding the LEP lane
# with ordinary mobile-typed English dilutes the very floor W5-P2
# built." On CI's older table those 744 symbols do exactly that
# dilution. **16.0.0's behaviour is the intended one; CI runs the other.**
#
# **THE RULING, AND WHY NOTHING WAS CHANGED HERE.** The obvious cure —
# strip `Cn` alongside `S`, on the ground that an unassigned code point
# is not language evidence either — was driven on both tables and it is
# REFUSED, on two counts:
#
#   1. It moves **819,533** verdicts on 16.0.0, the blessed table. That
#      is a policy change about what an unassigned code point MEANS to
#      the LEP floor, and that ruling is the founder's.
#   2. **It makes the defect worse at the very thing it targets.**
#      Cross-table divergence, measured bare-character over the whole
#      plane: current `strip S` **744** · `strip S + Cn` **5,068** ·
#      `strip nothing` **0** (but that moves 8,487 verdicts on 16.0.0
#      and undoes door F7 outright) · `allowlist letters+marks` **4,936**
#      — where "letters+marks" is stated exactly, because it was once
#      only a label: KEEP `c` iff `c.isalpha() or combining(c)`, drop
#      everything else, then the same `combining or ord > 0x24F` test.
#      That definition gives TRUE for 141,760 at 16.0.0 and 136,824 at
#      15.0.0; **141,760 − 136,824 = 4,936.**
#      The reason is that 4,924 code points became LETTERS across the
#      same bump and were `Cn` on the older table too; stripping `Cn`
#      silences those as well, and there are 6.6x more of them.
#
# **AND NO MEMORYLESS CURE WAS FOUND THAT CONVERGES THE OLDER TABLE
# ONTO THE NEWER ONE — which is a smaller claim than "none exists", and
# the smaller one is the one that was driven.** At 15.0.0 the 744 are
# property-indistinguishable from the overwhelming majority of
# unassigned code points, so any rule that catches them catches all
# `Cn`; only a hardcoded list of 744 could do
# better, and that is memory whose staleness is silent — the exact
# species struck out of `corpus_harness.py` the same night. The class is
# closed by ONE table running everywhere, not by a predicate here.
#
# **THIS PARAGRAPH ONCE SAID "DRIVEN, NOT ARGUED" AND THE ENUMERATION
# IT DESCRIBED HAD NOT BEEN RUN** (⟢ same night, the unicode-table
# door's M1). It claimed the 744 *"collapse into exactly ONE
# property-class … shared with the other 824,601 unassigned code
# points."* Run — a 42-slot vector over all 825,345 `Cn` at 15.0.0:
# category, combining, bidirectional, east_asian_width, mirrored,
# decomposition, name-exists, numeric/digit/decimal, the nine
# `str.is*`, `isidentifier`, `isascii`, `swapcase`, whether each of
# lower/upper/casefold/NFC/NFD/NFKC/NFKD is identity, the four
# `is_normalized` forms, and the nine `ucd_3_2_0` predicates:
#
#     distinct property-classes among ALL 825,345 `Cn`: **TWO**
#        764,241  first U+0378   |   61,104  first U+FA6E
#     what separates them: **east_asian_width** ('N' vs 'W') — and its
#        `ucd_3_2_0` twin. A predicate THIS FILE'S OWN LIST NAMES.
#     the 744: all 744 in the U+0378 class, 0 in the other.
#     **THE CLASS MINUS THE 744 = 763,497**, not 824,601. That figure
#        was `825,345 − 744`, i.e. ALL other `Cn` — which is not the
#        same thing as THE CLASS.
#
# **THE CONCLUSION SURVIVES AND THE SENTENCE DID NOT.** `east_asian_width`
# isolates nothing here — it splits `Cn` into two blocks, and the 744
# sit inside the larger one with 763,497 companions — so no memoryless
# rule separates them and the refusal above is untouched. But an
# enumeration is only a proof once it is run, and this one was written
# as though it had been. It is an exhaustive negative, printed unhedged,
# in the paragraph carrying this file's central refusal, and offered as
# the part a reader would not re-derive. The round that wrote it had
# retracted one exhaustive negative in another file the same night.
#
# **AND RUNNING IT COST A SECOND SENTENCE, IN A THIRD FILE.**
# `test_damper`'s witness said the 4,924 newly-lettered code points
# "are indistinguishable from the 744 there by any property
# `unicodedata` or `str` exposes." At 15.0.0 the 744 are `eaw 'N'`
# 744 / `'W'` 0, and the 4,924 are `'N'` 4,302 / **`'W'` 622** — so the
# same predicate separates 622 of them. **The cost argument survives on
# the 4,302 that it does not separate**, still 5.8x the 744 and still
# silenced by any `Cn` strip. Corrected in that file, with the drive.
#
# **THE REST OF THE INTAKE PATH — AND THE FIRST SWEEP THAT PRODUCED
# THIS LIST WAS THE WRONG SHAPE** (⟢ same night, the unicode-table
# door's B1). It read *"SWEPT RATHER THAN ASSUMED — TWO CLEAN, TWO
# NOT"*, over a list of five. **It asked which FUNCTIONS call
# `unicodedata`. The question it needed was which EXPRESSIONS read the
# table** — and `\b` is not a `unicodedata` call, so no sweep shaped
# like a grep for the module's name could reach it. It missed a leg in
# the emergency lane, in a file it had open in the same minute, whose
# divergence is the very number it printed two functions below.
#
# **RE-SWEPT BY PREDICATE.** AST walk over every `str`/`bytes` literal
# under `packages/spine/` outside `tests/`, matching the regex classes
# that read this table (`\b \B \w \W \s \S \d \D`) — **10 literals in 4
# files**. In a `bytes` pattern each is ASCII-only and table-independent;
# in a `str` pattern each is not:
#
#     pii.py x4 (`rb"…"`)                    bytes  — table-INDEPENDENT
#     proof/tsa.py `r"\s*[0-9a-fA-F]{4} - "`  str   — MEASURED, clean
#     damper.py `_SPACE = r"\s+"`             str   — MEASURED, clean
#     damper.py `_PUNCT_EDGE = r"^\W+|\W+$"`  str   — DIVERGES, 5,004
#     tripwire.py `_PATTERN`'s `\b` x3        str   — DIVERGES, 5,026
#
#   `\s` is **29 code points on BOTH tables, sha-identical over the
#   sorted set** — so the two `\s` legs are clean by measurement, not by
#   assumption. `\w` is 142,940 at 16.0.0 against 137,936 at 15.0.0:
#   **the 5,004.** `\d` is 760 against 680: the 80 newly-`Nd` inside it.
#
# **THE LIST, CORRECTED — EIGHT LEGS: THREE CLEAN, FOUR NOT, ONE
# CONTINGENT.** The old header said *"TWO CLEAN, TWO NOT"* over a list
# of five and the arithmetic never closed. Six bullets follow and two of
# them carry two legs each; every leg is counted into exactly one of the
# three words, so 3 + 4 + 1 = 8 and this header closes.
#
#   · `_ignorable` is table-INVARIANT across these two: **426** code
#     points on both. Clean. (The 426 is the WHOLE function, not the
#     `category(c) == "Cf"` leg the old parenthetical named — `Cf` is
#     170 on both tables, and the other 256 are the variation selectors
#     at U+FE00-FE0F and U+E0100-E01EF. One third of a definition was
#     standing in for all of it.)
#   · `_SPACE` and `proof/tsa.py`'s hexdump matcher read `\s`.
#     **Clean, measured: 29 on both.**
#   · **`tripwire_hit` HAS IT TWICE, AND ITS STAKES ARE THE HIGHEST HERE
#     — it is the FIRST branch of `priority_of` below.**
#     (a) `tripwire._fold` diverges for 95 code points; decorating a
#     keyword from the INSIDE, **372 of 384 (term, mark) pairs evade at
#     15.0.0 and 0 of 384 at 16.0.0** — and that 372 is a FLOOR of the
#     probe sentence, 378 under another carrier.
#     (b) **`_PATTERN`'s `\b`, WHICH THIS LIST ONCE MISSED, AND WHICH
#     RUNS THE OTHER WAY: 330 of 384 evade at 16.0.0 — the interpreter
#     that SHIPS — and 0 of 384 at 15.0.0**, all 330 landing in
#     `lep_low_confidence`. Whole plane, 5,026. Both disclosed at
#     `tripwire.py`, above `_fold` and above `_PATTERN` respectively.
#     2026-09-28 scope correction: these are prior-matcher measurements.
#     v1.6 implements September 2 ruling 14 for EXACT's leading boundary
#     only; see the dated correction above `_PATTERN`. No counts remeasured.
#   · `combining()` itself moved for 12 code points, all at U+0897 or
#     above, every one masked by the `ord(c) > 0x24F` test beside it —
#     so that masking is contingent, not structural.
#   · **`content_key` BELOW HAS THE SAME DEFECT AND ITS OUTPUT IS
#     PERSISTED.** See the note on that function: **5,030** code points
#     produce a different digest on the two tables — of which 5,004 are
#     that same `\w` class, the identical set, reached through `\W`.
#   · **`reasons.has_visible_character` has it too, with the widest
#     blast radius here**: it reads `str.isprintable()`, False for
#     unassigned and True for an assigned symbol — TRUE for 154,809
#     code points at 16.0.0 against 148,997 at 15.0.0, a **5,812**-code-
#     point divergence, all in one direction. It gates `_validate` here
#     and the rest of the tree: `has_visible_character(` appears **63**
#     times outside its own `def`, **58** of them outside `tests/`,
#     including `api/oidc`'s subject check
#     (`if not isinstance(subject, str) or not has_visible_character(subject)`).
#     The earlier note said *"~60 call sites"*, which was a true
#     approximation of a countable thing. Named, measured, NOT cured
#     here: different file, separable ruling.
#
# **WHAT THIS SWEEP STILL DOES NOT COVER**, said rather than implied:
# it is a sweep of REGEX word classes. `locale`, `str.format`,
# `encode('idna')`, collation and every other library that reads the
# same table without naming it are outside it. The predicate list is
# the right shape; this instance of it is not yet exhaustive.
#
# **APPENDED 2026-09-30 (ruling 127, EM-2; door 4738's A6) — NOT COUNTED
# INTO THE EIGHT ABOVE, WHICH ARE THIS SWEEP'S.** `priority_of`'s first
# branch is now `intake.engages`, and on a text that also reads
# `tripwire.reserved_word_hit`, which runs after `tripwire._fold` and adds
# three table-reading expressions of its own: (1) `[^\W_]`, the `\w`
# table; (2) `str.isdecimal` with `unicodedata.decimal`, which reads
# another script's digits as their values; (3) `str.casefold`. Driven over
# the whole plane on both tables (door 4738 on the prototype; maker 4759
# on the built function, the same counts): `c + "SOS"` is held on 15.0.0
# only for 5,026 code points and `"SOS" + c` for 5,030, with none held on
# 16.0.0 only; "911" written in 8 decimal-digit scripts is held on 16.0.0
# only (named by their digit zero: U+10D40, 116D0, 116DA, 11BF0, 16130,
# 16D70, 1CCF0, 1E5F1). The command: for
# every code point c, `reserved_word_hit(c + "SOS")` and
# `reserved_word_hit("SOS" + c)`, and 9-1-1 in every decimal-digit
# script, under python3.12 and python3.14, then the two sets compared.
# The Unicode tripwire defect remains open in #451.
# **APPENDED 2026-10-01 (door 4784's A4):** not exhaustive, and the
# direction splits. A third probe (each code point standing in for one
# character of a reserved word) holds 27 code points on 16.0.0 only and
# none on 15.0.0 only — the 11 OUTLINED LATIN CAPITALs the words spell
# with and the digits 1 and 9 of the same 8 scripts, listed at the
# matching note in `tripwire.py`. Beside the word 15.0.0 holds more;
# for these 16.0.0 does.
# **APPENDED 2026-10-31:** with label v1.15 the rule also holds a text of
# HELP alone; its three probes re-driven with "HELP" (three outlined
# capitals more, held on 16.0.0 only) are at the same note in `tripwire.py`.
def _script_evidence(text: str) -> bool:
    if type(text) is not str:
        raise ValueError("content_text must be an exact str")
    t = text.translate(_TYPOGRAPHIC)
    t = "".join(c for c in t
                if not unicodedata.category(c).startswith("S"))
    return any(unicodedata.combining(c) or ord(c) > 0x24F
               for c in unicodedata.normalize("NFD", t))


def _looks_lep_or_low_confidence(text: str) -> bool:
    if type(text) is not str:
        raise ValueError("content_text must be an exact str")
    if _script_evidence(text):
        return True  # non-Latin-1 script or genuinely accented text
    normalized = text.translate(_TYPOGRAPHIC).lower()
    all_tokens = _LEP_WORD_RE.findall(normalized)
    words = [w for w in all_tokens if _LEP_HAS_LETTER_RE.search(w)]
    if not words:
        return False
    unique_tokens = set(all_tokens)
    unique_words = set(words)
    en_strong = len(unique_words & _EN_STRONG)
    weak_matched = unique_words & _EN_WEAK
    non_en_strong = len(unique_words & _NON_EN_STRONG)
    non_en_short = len(unique_words & _NON_EN_SHORT)
    if non_en_strong >= 2 and non_en_strong > en_strong:
        return True
    if (
        non_en_strong >= 1
        and (non_en_strong + non_en_short) >= 2
        and en_strong == 0
    ):
        return True
    # Strict alphabetic + single-digit-cap floor: require at least 5 distinct
    # alphabetic words and at most +1 credit for numeric room/floor tokens so
    # multi-digit spam ("x 1 2 3 4 5", "Aspen Hall 1 2 3 4") stays `normal`
    # while 5-word + 1-number campus LEP reports still reach the ratio check.
    digit_bonus = min(1, len(unique_tokens) - len(unique_words))
    if len(unique_words) < 5 or (len(unique_words) + digit_bonus) < 6:
        return False
    if non_en_strong >= 1 and non_en_strong >= en_strong:
        return True
    if (non_en_strong + non_en_short) >= 2 and en_strong == 0:
        return True
    en_hits = en_strong
    if non_en_strong == 0 and weak_matched:
        cross_lang_weak = (
            len(weak_matched) >= 2
            and not any(weak_matched <= lang for lang in _LANG_HOMOGRAPHS)
            and not (weak_matched <= _HU_HOMOGRAPHS and "be" in weak_matched)
        )
        if (non_en_short == 0 and (en_strong >= 1 or cross_lang_weak)) or (
            non_en_short == 1 and en_strong >= 1 and cross_lang_weak
        ):
            en_hits += len(weak_matched)
    return (en_hits / len(unique_words)) < 0.15


def priority_of(content_text: str, *,
                source_channel: str | None = None) -> str:
    """The lane a body belongs in, under TODAY's lexicon.

    PUBLIC since C4-3, and for `headroom`'s own reason: the quarantine
    read (`console/quarantine_read.py`) must show an operator which lane a
    DESTROYED report was in, and a second copy of this rule on the console
    would be a second answer to "is this an emergency" — the one question
    on that surface that decides whether a human acts.

    `source_channel` (ruling 127, EM-2): the first branch is the HOLD,
    `intake.engages`, and a reserved word sent by text engages only when
    the channel says it is a text. Keyword-only, so a positional mix-up is
    a `TypeError`; defaulting to `None` (the web's answer) keeps the
    one-argument callers' meaning. A caller that FORGETS it never loses the
    hold — `intake_report` computes that with its own channel — but it
    costs three things: the queue lane (a queued text waits behind LEP and
    older `normal` rows), the landed lane (restored only by
    `intake_report`'s floor on the hold, witnessed by `test_sms_inbound`
    W5), and the quarantine's displayed lane (witnessed by W4b).
    """
    if type(content_text) is not str:
        raise ValueError("content_text must be an exact str")
    if source_channel is not None and type(source_channel) is not str:
        raise ValueError("source_channel must be an exact str or None")
    if engages(content_text, source_channel):
        return "tripwire_lexicon"
    if _looks_lep_or_low_confidence(content_text):
        return "lep_low_confidence"
    return "normal"


ALLOWED_CHANNELS = {
    "member_web", "operator_console", "coordinator_relay", "campus_email",
    "outage_page", "perception_self_report",
    # Card 2 (the founder's channel pivot, 2026-08-05): SMS is a
    # REPORTING channel by his ruling — 0078 widened the schema CHECK by
    # exactly this word.
    "member_sms",
}
_ALLOWED_TIERS = {
    "authenticated_member", "operator", "coordinator_relay",
    "email_domain_verified", "unverified",
}


def _validate_and_normalize(*, source_channel: str, verification_tier: str,
                            content_text, provenance,
                            occurred_at=None) -> tuple[dict, datetime | None]:
    if type(source_channel) is not str or source_channel not in ALLOWED_CHANNELS:
        raise ValueError("unknown source_channel")
    if type(verification_tier) is not str or verification_tier not in _ALLOWED_TIERS:
        raise ValueError("unknown verification_tier")
    # Refused BY DESIGN rather than by accident: without this, a null
    # body reached an AttributeError deep inside the priority
    # computation, after the lock and after the drain. Exact `str` only
    # (#3262) so `BenignLowerStr` subclasses cannot spoof validation.
    if type(content_text) is not str \
            or not has_visible_character(content_text):
        raise ValueError("content_text must be a non-empty string")
    _require_storable_text(content_text, field="content_text")
    # Door R4-B: entry validated 3 of the 5 fields it persists, so a bad
    # provenance was accepted and the reporter was told "queued — it
    # will be picked up" when it silently never would be. Refuse it
    # while the reporter is still there to be told. Materialize exact
    # JSON types (#3262) so `BenignDict` subclasses cannot spoof legs.
    clean_provenance = _materialize_provenance(provenance)
    # Door R5-B: R4-B named provenance AND occurred_at; I moved only
    # one, so a bad timestamp still enqueued and the reporter was told
    # "queued" for something that would only ever dead-letter.
    normalized_occurred_at = _normalize_occurred_at(occurred_at)
    return clean_provenance, normalized_occurred_at


def _validate(*, source_channel: str, verification_tier: str,
              content_text, provenance, occurred_at=None) -> None:
    _validate_and_normalize(
        source_channel=source_channel,
        verification_tier=verification_tier,
        content_text=content_text,
        provenance=provenance,
        occurred_at=occurred_at,
    )


# THE ~~TWO~~ THREE HOT STATEMENTS, as constants — because a plan test that
# explains a COPY of the query proves nothing about the query. These are
# the statements the damper issues on the arrival path, and
# `test_admission_count_is_indexed_at_flood_scale` /
# `test_drain_claim_is_indexed_at_flood_scale` /
# `test_appeal_count_is_indexed_at_flood_scale` EXPLAIN these exact
# strings. Change one and the plan test moves with it by construction.
# (The third, `_APPEAL_COUNT_SQL`, joined with the appeal — ruling 252;
# door 5064's A9 — and is served by 0132's `appeals_by_clock`.)
_ADMISSION_COUNT_SQL = (
    "SELECT count(*) FROM spine.reports "
    "WHERE tenant_id = %s AND source_channel = %s "
    "AND verification_tier = 'unverified' "
    "AND received_at > now() - make_interval(secs => %s)")

# The claim reads the queue in the LAW's order — tripwire-lexicon, then
# LEP/low-confidence, then normal (W5-P2). That order is not the text
# collation's, so it is carried by `array_position`.
#
# THE LIST IS WRITTEN HERE, INLINE, AND NOT BOUND AS A PARAMETER — and
# that is the whole design, not a formatting choice. It is a constant of
# the LAW, never caller input, so nothing is gained by binding it and
# one large thing is lost: no index can serve an ORDER BY on a function
# of a bound parameter, and the plan stayed a full scan plus a sort of
# the tenant's entire queue, per row claimed, on the arrival path. Bound
# it and 0010's `intake_overflow_claim_by_channel` silently stops
# being used.
#
# The alternative — moving the order into an ENUM so the ORDER BY could
# be two plain columns — was written and REFUSED at the door, on the
# ground that matters more than the plan: with the order in the TYPE, an
# old schema under new code sorts alphabetically, which puts the
# EMERGENCY LAST, silently, while every call returns success. With the
# order in the STATEMENT, a schema skew can only make this claim SLOW.
# Never trade a loud failure for a quiet one to buy a prettier query.
#
# AND IT IS SCOPED TO ONE CHANNEL (0010). The cap is
# `tenant × channel × tier × window`; a claim scoped only to `tenant`
# forced every caller to decide a PER-CHANNEL budget for rows it could
# not aim, which admits exactly two moves and both are defects — guess
# high and the cap multiplies, guess low and a channel at its cap
# freezes every other channel's queue. Nine cures oscillated between
# those horns before the axis was fixed here instead.
_CLAIM_SQL = (
    "SELECT overflow_id, payload, priority, enqueued_at "
    "FROM spine.intake_overflow "
    "WHERE tenant_id = %s AND source_channel = %s AND " + ACTIVE + " "
    "AND (not_before IS NULL OR not_before <= now()) "
    "ORDER BY array_position("
    "ARRAY['tripwire_lexicon','lep_low_confidence','normal']::text[], "
    "priority), enqueued_at LIMIT 1 FOR UPDATE SKIP LOCKED")

# Ruling 212 (2026-10-01, FD-1) + Ruling 378 (2026-11-12): O(log N) overdue-
# turn claim probes riding 0141's existing partial expression index
# `intake_overflow_waiting_claim_by_channel` (zero migration, zero Sort, zero
# Seq Scan over done or fresh rows):
#   · `_CLAIM_DISTRESS_SQL` (Ruling 378, "distress never yields"): seeks
#     directly to lane rank 1 (`tripwire_lexicon`) and locks the oldest ready
#     waiting row with `FOR UPDATE SKIP LOCKED`.
#   · `_CLAIM_OVERDUE_LANE_SQL` (Ruling 212): seeks directly to lane rank 2
#     (`lep_low_confidence`) and lane rank 3 (`normal`) with
#     `enqueued_at <= now() - make_interval(secs => %s)` inside the index
#     condition, using `FOR UPDATE SKIP LOCKED` inside a rolled-back savepoint
#     so rows already locked by concurrent drainers are skipped in PostgreSQL
#     and the losing lane's lock is never retained.
#   · `_CLAIM_BY_ID_SQL`: locks the winning `(enqueued_at, overflow_id)` row
#     by primary key with `FOR UPDATE SKIP LOCKED` (re-checking `ACTIVE` and
#     `not_before`).
# Inline ARRAY literal matches 0010/0141's index expression exactly.
_LAW_ARRAY_EXPR = (
    "array_position("
    "ARRAY['tripwire_lexicon','lep_low_confidence','normal']::text[], "
    "priority)"
)

_CLAIM_DISTRESS_SQL = (
    "SELECT overflow_id, payload, priority, enqueued_at "
    "FROM spine.intake_overflow "
    "WHERE tenant_id = %s AND source_channel = %s AND " + ACTIVE + " "
    "AND (not_before IS NULL OR not_before <= now()) "
    "AND " + _LAW_ARRAY_EXPR + " = 1 "
    "ORDER BY " + _LAW_ARRAY_EXPR + ", enqueued_at "
    "LIMIT 1 FOR UPDATE SKIP LOCKED")

_CLAIM_OVERDUE_LANE_SQL = (
    "SELECT overflow_id, enqueued_at "
    "FROM spine.intake_overflow "
    "WHERE tenant_id = %s AND source_channel = %s AND " + ACTIVE + " "
    "AND (not_before IS NULL OR not_before <= now()) "
    "AND " + _LAW_ARRAY_EXPR + " = %s "
    "AND enqueued_at <= now() - make_interval(secs => %s) "
    "ORDER BY " + _LAW_ARRAY_EXPR + ", enqueued_at "
    "LIMIT 1 FOR UPDATE SKIP LOCKED")

_CLAIM_BY_ID_SQL = (
    "SELECT overflow_id, payload, priority, enqueued_at "
    "FROM spine.intake_overflow "
    "WHERE tenant_id = %s AND source_channel = %s AND " + ACTIVE + " "
    "AND (not_before IS NULL OR not_before <= now()) "
    "AND overflow_id = %s "
    "LIMIT 1 FOR UPDATE SKIP LOCKED")

_MAX_OVERDUE_CLAIM_RETRIES = 5


class _CandidateProbeRollback(Exception):
    """Internal control flow to release a probe's FOR UPDATE lock."""


def _claim_overdue_row(conn, *, tenant_id: str, source_channel: str,
                       overdue_seconds: int):
    """Claim one row on an overdue turn using 0141-indexed probes."""
    for _ in range(_MAX_OVERDUE_CLAIM_RETRIES):
        # Ruling 378: distress never yields.
        with conn.cursor() as cur:
            cur.execute(_CLAIM_DISTRESS_SQL, (tenant_id, source_channel))
            row = cur.fetchone()
        if row is not None:
            return row

        # Ruling 212: oldest ready & overdue row across LEP (2) and normal (3).
        # Probe each lane inside a savepoint rolled back immediately so the
        # losing lane's lock is never held while SKIP LOCKED skips rows held
        # by concurrent drainers inside PostgreSQL.
        candidates = []
        for lane_rank in (2, 3):
            cand = None
            try:
                with conn.transaction():
                    with conn.cursor() as cur:
                        cur.execute(
                            _CLAIM_OVERDUE_LANE_SQL,
                            (tenant_id, source_channel, lane_rank,
                             overdue_seconds),
                        )
                        cand = cur.fetchone()
                    raise _CandidateProbeRollback()
            except _CandidateProbeRollback:
                pass
            if cand is not None:
                candidates.append(cand)
        if not candidates:
            return None

        candidates.sort(key=lambda r: (r[1], str(r[0])))
        for cand_id, _cand_at in candidates:
            with conn.cursor() as cur:
                cur.execute(
                    _CLAIM_BY_ID_SQL,
                    (tenant_id, source_channel, cand_id),
                )
                row = cur.fetchone()
            if row is not None:
                return row
    return None


# The backlog read, BOUNDED (door P2-1). The first version of this
# counted the tenant's whole queue and the migration excused it as an
# unfixable O(queue) ceiling — "a counter table would be a second source
# of truth". That was a false dichotomy: the damper never needs the
# COUNT, only the predicate `landed + queued >= cap`, so counting past
# `cap` buys nothing. Capping the count at `cap` is DECISION-IDENTICAL,
# provably: if queued >= cap then landed + cap >= cap holds for every
# landed >= 0, exactly as landed + queued >= cap does; and if
# queued < cap the two are the same number. `queued` is used in that
# comparison and nowhere else — `headroom` reads only `landed`.
#
# It mattered because `window_counts` ran TWICE per submission (it still
# does when a row waited, see `submit_report`), so
# unbounded it made the defence's own work Θ(arrivals × queue) — growing
# quadratically in the flood, which is the disqualifying property this
# whole slice exists to remove.
_BACKLOG_COUNT_SQL = (
    "SELECT count(*) FROM ("
    "SELECT 1 FROM spine.intake_overflow WHERE tenant_id = %s AND "
    + ACTIVE + " LIMIT %s) q")

# What waits BEFORE an arriving emergency: the emergencies on her channel,
# and nothing else (`has_room`). It reads the first `cap` waiting rows in the
# law's order and counts the emergencies among them, so it is bounded for the
# reason above. A filter on the lane is not: `array_position` is not
# leakproof, so under row security the lane is no index condition, and
# `spine_app` read all 20,000 waiting rows to find that none was one.
# It counts a row the claim would skip too (another drainer's lock,
# `not_before`): that emergency waits all the same.
_DISTRESS_WAITING_COUNT_SQL = (
    "SELECT count(*) FILTER (WHERE priority = 'tripwire_lexicon') FROM ("
    "SELECT priority FROM spine.intake_overflow "
    "WHERE tenant_id = %s AND source_channel = %s AND " + ACTIVE + " "
    "ORDER BY " + _LAW_ARRAY_EXPR + ", enqueued_at LIMIT %s) q")

# THE MARK AND THE SCRUB, ONE STATEMENT (founder ruling 160, 2026-09-30:
# "a drained row is marked terminal and the person's words are removed from
# it in the same transaction as its transfer"). Every way a row leaves the
# queue runs it inside the transaction that carries the row away: the
# drain's landing, the drain's dead letter, the unchanneled sweep's dead
# letter. Nothing is deleted; the runtime role cannot (0116).
#
# WHAT A DONE ROW KEEPS, and why none of it is her words or her contact:
# `overflow_id` and `tenant_id` (identity and the RLS key); `priority`
# (the lane the law sorted it in, which ruling 172 keeps until removal);
# `enqueued_at` and
# `not_before` (the queue's own clocks); `drained_at` (the mark); and the
# payload cut to the one key `source_channel` is GENERATED from, so the
# column keeps naming the door it came through — only when that is a
# lawful channel word (the column is NULL otherwise, and then the payload
# is `{}`, because an unlawful channel string is whatever was written).
# WHAT IS REMOVED: everything else in the payload — her words
# (`content_text`), her contact (`reporter_ref`), her own "when"
# (`occurred_at`), `provenance`, `verification_tier`, and an appeal's
# `where`/`when`/`report_id`, and a web row's `queued_report_id`.
# ONE KEPT IDENTIFIER IS NOW ALSO HERS (#485): a web row reserved at
# queueing has `overflow_id` equal to her report's id. That is an id and
# not her words or her contact, and it is what lets her one reference lead
# from the queue to her report.
#
# The `AND drained_at IS NULL` guard makes the mark happen ONCE: a row
# another transaction finished first matches nothing, and the caller
# treats that as "not mine to finish".
_FINISH_SQL = (
    "UPDATE spine.intake_overflow SET drained_at = now(), "
    "payload = CASE WHEN source_channel IS NULL THEN '{}'::jsonb "
    "ELSE jsonb_build_object('source_channel', source_channel) END "
    "WHERE tenant_id = %s AND overflow_id = %s AND " + ACTIVE + " "
    "RETURNING overflow_id")


def _finish_queued_row(cur, *, tenant_id: str, overflow_id) -> bool:
    """Mark one queue row done and remove the person's words from it, in
    the caller's transaction. True when this call finished it; False when
    it was already done (or is not this tenant's to see)."""
    cur.execute(_FINISH_SQL, (tenant_id, overflow_id))
    return cur.fetchone() is not None

# THE APPEAL IS A REPORT-CLASS WRITE ON THE WEB DOOR (ruling 252; door 5050's
# B1): an appeal writes permanent rows, so every appeal landed in the window
# is load against `member_web`'s cap exactly as a landed report is.
# ~~Anchored appeals are not counted: each needs a receipt token, and only an
# admitted report mints one.~~ — doors 5063 and 5064, B1: one receipt bounded
# nothing once its words tripped the wire, so anchored appeals count too, and
# an anchored alarm is gated by this cap (`appeal.submit_appeal`).
_APPEAL_COUNT_SQL = (
    "SELECT count(*) FROM spine.appeals WHERE tenant_id = %s "
    "AND created_at > now() - make_interval(secs => %s)")


_ADVISORY_LOCK_HELD_SQL = (
    "SELECT EXISTS ("
    "SELECT 1 FROM pg_locks "
    "WHERE pid = pg_backend_pid() "
    "AND locktype = 'advisory' "
    "AND objsubid = 1 "
    "AND granted "
    "AND ((classid::bigint << 32) | (objid::bigint & x'ffffffff'::bigint)) "
    "    = hashtext(%s)::bigint)"
)

_WINDOW_COUNTS_SINGLE_SQL = (
    "SELECT (" + _ADMISSION_COUNT_SQL + "), (" + _BACKLOG_COUNT_SQL + ")"
)

_WINDOW_COUNTS_WEB_SINGLE_SQL = (
    "SELECT (" + _ADMISSION_COUNT_SQL + ") + (" + _APPEAL_COUNT_SQL + "), "
    "(" + _BACKLOG_COUNT_SQL + ")"
)


def _distress_window_counts(cur, *, tenant_id: str, source_channel: str,
                            secs: int, cap: int) -> tuple[int, int]:
    """What has landed, and the emergencies that wait on this channel, from
    ONE statement: the two are added up, and under `READ COMMITTED` a row
    that lands between two statements is counted twice or not at all."""
    landed_sql = "(" + _ADMISSION_COUNT_SQL + ")"
    params = (tenant_id, source_channel, secs)
    if source_channel == "member_web":
        landed_sql += " + (" + _APPEAL_COUNT_SQL + ")"
        params += (tenant_id, secs)
    cur.execute(
        "SELECT " + landed_sql + ", (" + _DISTRESS_WAITING_COUNT_SQL + ")",
        (*params, tenant_id, source_channel, cap))
    return cur.fetchone()


def _run_window_counts_queries(
    conn, *, tenant_id: str, source_channel: str, secs: int, cap: int,
    is_conn_mock: bool, distress_only: bool,
) -> tuple[int, int]:
    with conn.cursor() as cur:
        if not is_conn_mock and _is_mock(cur):
            raise RuntimeError(
                "intake read refused: unexpected mock cursor on non-mock connection"
            )
        assert_session_tenant(cur, tenant_id)
        _require_storable_text(source_channel, field="source_channel")
        if distress_only:
            return _distress_window_counts(
                cur, tenant_id=tenant_id, source_channel=source_channel,
                secs=secs, cap=cap)
        cur.execute(_ADMISSION_COUNT_SQL, (tenant_id, source_channel, secs))
        landed = cur.fetchone()[0]
        if source_channel == "member_web":
            cur.execute(_APPEAL_COUNT_SQL, (tenant_id, secs))
            landed += cur.fetchone()[0]
        # NO age filter (door F1): an old backlog is still load. With
        # a window filter here, an unbounded queue stopped registering
        # after 60s and the door reopened at full rate while the queue
        # grew forever.
        cur.execute(_BACKLOG_COUNT_SQL, (tenant_id, cap))
        queued = cur.fetchone()[0]
    return landed, queued


def window_counts(conn, *, tenant_id: str, source_channel: str,
                  distress_only: bool = False) -> tuple[int, int]:
    """(landed_in_window, queued_backlog_bounded_at_cap).

    `distress_only` (#2060): the second number is the emergencies that wait
    on this channel, not the campus's backlog, and both numbers come from
    one statement (`has_room`).

    Returned SEPARATELY, and that separation is load-bearing (door
    R2-1): the backlog is pressure for the ADMISSION decision, but it
    must never gate the DRAIN, or a queue at or past the cap can never
    empty and one flood bricks member intake forever.

    The backlog reading SATURATES at `cap` — see `_BACKLOG_COUNT_SQL`.
    It is a pressure signal, not a census. Said exactly (door F5): after
    the saturation NOTHING here reads the queue's true SIZE, and
    `overflow_age_seconds` does not either — it reads the queue's AGE,
    which is the quantity leg 4's alarm watches. That is defensible
    (every row is visibly in the table; nothing is lost) but it is not
    the same quantity, and the two must not be spoken of as one.
    """
    tenant_id = _require_canonical_uuid(tenant_id, field="tenant_id")
    if type(distress_only) is not bool:
        raise ValueError("distress_only must be a bool")
    secs = ADMISSION["window_seconds"]
    cap = ADMISSION["unverified_per_window"]
    state, _autocommit, is_conn_mock = _check_read_conn_health(conn)
    if state == "minimal_stub" or state == "mock":
        return _run_window_counts_queries(
            conn,
            tenant_id=tenant_id,
            source_channel=source_channel,
            secs=secs,
            cap=cap,
            is_conn_mock=is_conn_mock,
            distress_only=distress_only,
        )
    if state == "idle":
        with conn.transaction():
            with conn.cursor() as cur:
                if not is_conn_mock and _is_mock(cur):
                    raise RuntimeError(
                        "intake read refused: unexpected mock cursor on non-mock connection"
                    )
                cur.execute(
                    "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY"
                )
            return _run_window_counts_queries(
                conn,
                tenant_id=tenant_id,
                source_channel=source_channel,
                secs=secs,
                cap=cap,
                is_conn_mock=is_conn_mock,
                distress_only=distress_only,
            )
    # Live INTRANS: allow advisory-locked internal damper/worker callers,
    # REPEATABLE READ / SERIALIZABLE callers, or advisory-locked READ COMMITTED
    # callers (e.g. `appeal.submit_appeal()`) using ONE atomic SELECT snapshot;
    # refuse unlocked READ COMMITTED / READ UNCOMMITTED / forged isolation rows.
    if _LOCKED_TX_CONN.get() == id(conn):
        return _run_window_counts_queries(
            conn,
            tenant_id=tenant_id,
            source_channel=source_channel,
            secs=secs,
            cap=cap,
            is_conn_mock=is_conn_mock,
            distress_only=distress_only,
        )
    iso = _verify_intrans_isolation(
        conn, is_conn_mock=is_conn_mock, allow_read_committed=True
    )
    if iso != "read committed":
        return _run_window_counts_queries(
            conn,
            tenant_id=tenant_id,
            source_channel=source_channel,
            secs=secs,
            cap=cap,
            is_conn_mock=is_conn_mock,
            distress_only=distress_only,
        )
    with conn.cursor() as cur:
        if not is_conn_mock and _is_mock(cur):
            raise RuntimeError(
                "intake read refused: unexpected mock cursor on non-mock connection"
            )
        assert_session_tenant(cur, tenant_id)
        _require_storable_text(source_channel, field="source_channel")
        cur.execute(_ADVISORY_LOCK_HELD_SQL, (f"{tenant_id}:{source_channel}",))
        lock_row = cur.fetchone()
        if (
            (type(lock_row) is not tuple and type(lock_row) is not list)
            or len(lock_row) < 1
            or lock_row[0] is not True
        ):
            raise RuntimeError(
                "intake read refused: INTRANS transaction isolation is insufficient "
                "for snapshot read (expected REPEATABLE READ or SERIALIZABLE)"
            )
        if distress_only:
            return _distress_window_counts(
                cur, tenant_id=tenant_id, source_channel=source_channel,
                secs=secs, cap=cap)
        if source_channel == "member_web":
            cur.execute(
                _WINDOW_COUNTS_WEB_SINGLE_SQL,
                (tenant_id, source_channel, secs, tenant_id, secs, tenant_id, cap),
            )
        else:
            cur.execute(
                _WINDOW_COUNTS_SINGLE_SQL,
                (tenant_id, source_channel, secs, tenant_id, cap),
            )
        landed, queued = cur.fetchone()
    return landed, queued


def content_key(text: str) -> bytes:
    """A stable digest of the NORMALISED report body.

    Not a person-key and not a re-identifier: derived from the words
    alone, living behind the sequestration wall on a short clock. See
    0011's header for why it carries no salt.

    HOW NEAR IS "NEAR": not very, and the law knows it. This collapses
    THE SAME REPORT arriving repeatedly — not two people describing one
    event in their own words. That is not a gap being smuggled past;
    §5.0 step 4 names the evasion and its answer in one breath —
    "varied-content reports evade the content-keyed throttle" — which is
    precisely why the structural rate limit exists alongside it. This
    clause is the cheap first line; the cap is the backstop.
    """
    # **THIS DIGEST MOVES WITH THE UNICODE TABLE, AND UNLIKE THE LANE
    # ABOVE IT IS WRITTEN TO THE DATABASE** (⟢ 2026-08-30, the
    # unicode-pin door's closing finding, swept here; OPEN, not cured —
    # the support ruling is in the block above `_script_evidence`). Driven on
    # both measured tables, appending each of the 1,114,112 code points to
    # one body: **5,030 produce a different key at 15.0.0 (Python 3.12)
    # than at 16.0.0 (Python 3.14)**, and
    # the divergence runs through TWO channels, not one:
    #   · `_PUNCT_EDGE`'s `\W` class, which is `str`'s word-character
    #     table: **5,004** code points change class between the two. An
    #     unassigned trailing code point is stripped as punctuation;
    #     the same code point, once assigned, is kept. The 5,004 are
    #     **4,924 that became LETTERS plus 80 that became DIGITS
    #     (`Nd`)** — `\w` is alphanumerics, so both halves move it.
    #   · **NFKC alone, for 26 code points — NOT "casefold, for 26
    #     newly-CASED letters"** (⟢ same night, the unicode-table door's
    #     m1: the count was right, the noun was wrong, in a round about
    #     letterhood). They are U+1CCD6-U+1CCEF, OUTLINED LATIN CAPITAL
    #     LETTER A..Z, **category `So` at 16.0.0 — symbols, not letters
    #     — and `Cn` at 15.0.0. NONE of them is cased on either table**
    #     (`casefold(c) != c` holds for 0 of 26 at both). The channel is
    #     NFKC on its own: `NFKC(U+1CCD6)` is `'A'` at 16.0.0 and the
    #     unchanged code point at 15.0.0, so `.casefold()` downstream
    #     meets an ASCII capital on one table and a symbol on the other.
    #
    # **THAT 5,004 IS THE SAME SET `tripwire._PATTERN`'s `\b` READS, AND
    # THIS NOTE HELD IT FIRST** (⟢ the same door's B1). `\b` is the edge
    # of `\w`; `\W` is its complement; one class, one flip set. Driven
    # both ways, the sorted flip sets are byte-identical — sha256
    # `3f940e4e…` for the `\w` class and for `\bgas\b` alike, and that
    # 5,004 is a strict subset of this function's 5,030, the remainder
    # being exactly the 26 above. **The measurement that convicted the
    # emergency lane was printed here, against this function, and not
    # carried one file over.** It is carried now, in both directions.
    #
    # **The consequence is not a wrong answer, it is a MISSED MATCH that
    # persists**: a key written by one interpreter and looked up by
    # another never collides, so the burst throttle silently stops
    # counting a repeat across a Python upgrade. Nothing reds on it.
    # **THE EXPOSURE IS OBSERVED, NOT REASONED, AND IT IS BOUNDED BY A
    # CLOCK.** The digest is the primary key the burst count collides
    # on: `0011_content_keys.sql` declares
    # `PRIMARY KEY (tenant_id, source_channel, content_key)` and
    # `record_content_key` below counts through `ON CONFLICT` on exactly
    # that key. **The one bound this note used to leave unstated is the
    # CLOCK**: `record_content_key` writes
    # `expires_at = now() + make_interval(secs => BURST["window_seconds"])`
    # and `window_seconds` is **60**, pushed out again on every hit. So a
    # mixed-interpreter deployment loses burst collapse only for as long
    # as the burst itself lives — at most 60 seconds of silence per key,
    # not indefinitely. That narrows the blast radius without touching
    # the mechanism, and it is a bound the earlier note reasoned toward
    # and never stated.
    #
    # CASEFOLD FIRST. `"İ".casefold()` is `i` + U+0307, a COMBINING
    # mark — so a strip that ran before casefold left casefold's own
    # output untouched and `İstanbul` never matched `istanbul`.
    if type(text) is not str:
        raise ValueError("content_text must be an exact str")
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        raise ValueError(
            "content_text must be valid UTF-8 (no lone surrogates)"
        ) from None
    t = unicodedata.normalize("NFKC", text).casefold()
    # DROP ONLY WHAT CARRIES NO MEANING. The first version dropped every
    # `Mn` (nonspacing mark), and a door showed what that costs: NFKC
    # composes Latin accents, so English and Spanish were unharmed and
    # the damage fell ENTIRELY on scripts where marks are LEXICAL.
    # Thai มีเสือในอาคาร ("there is a TIGER in the building") and
    # มีเสื้อในอาคาร ("there is a SHIRT in the building") collapsed to one
    # key. So did ประตูไม่ล็อค and ประตูไมล็อค — the NEGATION. So did
    # Devanagari कर्म/करम, Hebrew niqqud and Arabic harakat.
    #
    # Three mechanisms aimed at one population at once: the tripwire
    # lexicon is EN+ES only, so a non-English emergency is not carved
    # out of the throttle; the mark-strip made false collapse likely for
    # exactly those bodies; and a collapsed row is `lep_low_confidence`,
    # the lane W5-P2 built so that "an unverified LEP report could
    # starve at the intake layer" would not happen. Format characters
    # and variation selectors carry no meaning; marks do.
    t = "".join(c for c in t if not _ignorable(c))
    # Whitespace REMOVED, not collapsed: a zero-width space between
    # words leaves no space at all once dropped, so `the<ZWSP>gate` must
    # normalise the same as `the gate`.
    t = "".join(t.split())
    stripped = _trim_non_word_edges(t)
    # …and when normalising leaves NOTHING, the body is its own key: an
    # all-symbol body (`!!!`, `🔥🔥🔥`) or an all-invisible one otherwise
    # hashed the empty string and every such report shared one key.
    return hashlib.sha256((stripped or t or text).encode("utf-8")).digest()


def record_content_key(conn, *, tenant_id: str, source_channel: str,
                       key: bytes) -> int:
    """Count this content within its burst; return how many times seen.

    **THE CALLER MUST HOLD the arrival path's advisory lock for this
    tenant × channel.** Not a style note: a door built the schedule that
    proves it. Without the lock, transaction B's expiry DELETE cannot
    see transaction A's uncommitted row, so B's `ON CONFLICT` lands on a
    row already expired at B's `now()` and returns 2 where 1 is correct
    — an expired burst still counting. This function is public and
    `worker.py` is the obvious next caller, so the requirement is stated
    here rather than left in the caller's shape.

    The CASE restores that safety belt. I deleted it once, having
    reasoned that the DELETE above removes every expired row so the
    conflict can only hit a live one. That reasoning was right about the
    LOCKED path and wrong in general — a DELETE only removes what its
    own snapshot can see. Recording the correction rather than the
    conclusion: the branch is reachable, and "I sabotaged it and nothing
    failed" proved only that the suite runs serially.

    THE EXPIRY DELETE IS SCOPED TO THIS ROW, and that is a retreat made
    on purpose. Tenant-wide it took row locks across EVERY channel and
    held them for the rest of `submit_report`'s transaction — measured
    blocking an `outage_page` arrival 1.71s behind a `member_web` one —
    which is the exact cross-channel coupling 0010 and the worker exist
    to abolish. A PK seek cannot do that. What the retreat costs is
    honest and named in `sweep_expired_keys`: the write path can only
    ever enforce the clock for the key it touches.
    """
    tenant_id = _require_canonical_uuid(tenant_id, field="tenant_id")
    secs = BURST["window_seconds"]
    with conn.transaction():
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            _require_storable_text(source_channel, field="source_channel")
            if type(key) is not bytes:
                raise ValueError("key must be exact bytes")
            cur.execute(
                "INSERT INTO intake_meta.content_keys "
                "(tenant_id, source_channel, content_key, expires_at) "
                "VALUES (%s, %s, %s, now() + make_interval(secs => %s)) "
                "ON CONFLICT (tenant_id, source_channel, content_key) "
                "DO UPDATE SET seen_count = CASE "
                "  WHEN content_keys.expires_at < now() THEN 1 "
                "  ELSE content_keys.seen_count + 1 END, "
                "expires_at = now() + make_interval(secs => %s) "
                "RETURNING seen_count",
                (tenant_id, source_channel, key, secs, secs))
            return cur.fetchone()[0]


def headroom(conn, *, tenant_id: str, source_channel: str) -> int:
    """How many more `unverified` reports this window admits.

    ONE definition, because there were briefly two: the standing worker
    recomputed `cap - landed` for itself, so a change to the admission
    rule would have moved the arrival path and left the worker damping
    to the old law. The law's arithmetic lives here and both callers ask.
    """
    tenant_id = _require_canonical_uuid(tenant_id, field="tenant_id")
    landed, _queued = window_counts(conn, tenant_id=tenant_id,
                                    source_channel=source_channel)
    return ADMISSION["unverified_per_window"] - landed


def has_room(conn, *, tenant_id: str, source_channel: str,
             priority: str, counted: tuple[int, int] | None = None) -> bool:
    """Whether an `unverified` arrival of this lane may land now.

    ONE definition, for `headroom`'s reason. Everything that LANDED in the
    window counts for every lane, so an emergency has no place of its own
    and nothing lands past the cap (ruling 379 did not choose a separate
    limit for distress).

    What WAITS counts against an emergency only where the queue's own order
    puts it first (#2060; ruling 378: "Distress never yields"): the
    emergencies that wait on its channel. A waiting report that is none
    keeps no free place from it, whichever channel it waits on. Every other
    lane is held back by the campus's whole backlog, as `window_counts`
    reads it (#1202 and #1614 are open on that reading). The price is paid by
    every waiting report that is no emergency, the low-confidence-language
    lane's too: a rush of emergency-worded reports takes the free places as
    it arrives, no longer only at the next drain.

    **THE CALLER MUST HOLD the channel's arrival lock**: the answer is worth
    nothing once another arrival or drain can land beside it. Under
    `REPEATABLE READ` the lock must be older than the snapshot, or what
    landed in between is not counted.

    `counted` is `window_counts`'s answer to this lane's question (an
    emergency's with `distress_only`), for a caller that asked it under this
    same lock and has claimed no row since. Without it the window is counted
    here.
    """
    tenant_id = _require_canonical_uuid(tenant_id, field="tenant_id")
    if type(priority) is not str or priority not in PRIORITY_ORDER:
        raise ValueError("unknown priority")
    if counted is None:
        counted = window_counts(
            conn, tenant_id=tenant_id, source_channel=source_channel,
            distress_only=priority == "tripwire_lexicon")
    elif (type(counted) is not tuple or len(counted) != 2
            or any(type(n) is not int or n < 0 for n in counted)):
        raise ValueError("counted must be two whole numbers, none negative")
    landed, waiting = counted
    return landed + waiting < ADMISSION["unverified_per_window"]


def _canonical_tenant_id(tenant_id: object) -> str:
    """Validate and canonicalize exact initialized `uuid.UUID` or exact ASCII
    UUID `str` (including `urn:uuid:` for external `appeal.py` callers) to
    lowercase hyphenated RFC-4122 text, failing closed with a fixed field-only
    `ValueError` on uninitialized/forged UUIDs, subclasses, NUL/control/
    surrogate/non-UUID strings, `HostileRepr`, and huge ints (#3263, #3716)."""
    t = type(tenant_id)
    if t is uuid.UUID:
        return _require_canonical_uuid(tenant_id, field="tenant_id")
    if t is not str:
        raise ValueError("tenant_id must be a valid UUID")
    if (
        not tenant_id
        or not tenant_id.isascii()
        or any(ord(c) <= 0x20 or ord(c) == 0x7F for c in tenant_id)
    ):
        raise ValueError("tenant_id must be a valid UUID")
    try:
        return str(uuid.UUID(tenant_id))
    except ValueError:
        raise ValueError("tenant_id must be a valid UUID") from None


def _iso_timestamp(value, *, field: str) -> str:
    return _normalize_aware_utc(
        value, field=f"throttle.{field}", allow_str=True
    ).isoformat()


def _build_throttle_payload(*, cause: str, channel: str, priority_lane: str,
                            deferred: bool, deferral_seconds: int,
                            window_seconds: int, overflow_id,
                            throttled_at=None, not_before=None) -> dict:
    """Build the strictly non-PII throttle event payload (Ruling 165, #2368).

    Carries only structural damper metadata (`scope`, `window`, `cause`,
    `channel`, `priority_lane`, `deferred`, `deferral_seconds`, `overflow_id`,
    `not_before`, `throttled_at`) and system actor — never `reporter_ref`,
    `content_text`, or `content_key`.
    """
    if type(cause) is not str or cause not in THROTTLE_CAUSES:
        raise ValueError("unknown throttle cause")
    if type(channel) is not str or channel not in ALLOWED_CHANNELS:
        raise ValueError("unknown source_channel")
    if type(priority_lane) is not str or priority_lane not in PRIORITY_ORDER:
        raise ValueError("unknown priority_lane")
    if type(deferred) is not bool:
        raise ValueError("deferred must be a bool")
    if (type(deferral_seconds) is not int
            or deferral_seconds < 0
            or deferral_seconds > _MAX_DEFERRAL_SECONDS):
        raise ValueError(
            f"deferral_seconds must be an int in 0..{_MAX_DEFERRAL_SECONDS}"
        )
    if deferred and (deferral_seconds <= 0 or not_before is None):
        raise ValueError(
            "deferral_seconds must be strictly positive and not_before must be set when deferred is True"
        )
    if not deferred and (deferral_seconds != 0 or not_before is not None):
        raise ValueError(
            "deferral_seconds must be 0 and not_before must be None when deferred is False"
        )
    if (type(window_seconds) is not int
            or window_seconds <= 0
            or window_seconds > _MAX_DEFERRAL_SECONDS):
        raise ValueError(
            f"window_seconds must be an int in 1..{_MAX_DEFERRAL_SECONDS}"
        )
    canonical_oid = _require_canonical_uuid(overflow_id, field="overflow_id")
    return {
        "scope": THROTTLE_EVENT_SCOPE,
        "window": window_seconds,
        "cause": cause,
        "channel": channel,
        "priority_lane": priority_lane,
        "deferred": deferred,
        "deferral_seconds": deferral_seconds,
        "overflow_id": canonical_oid,
        "not_before": (_iso_timestamp(not_before, field="not_before")
                       if not_before is not None else None),
        "throttled_at": (_iso_timestamp(throttled_at, field="throttled_at")
                         if throttled_at is not None else None),
        "_actor": {"type": "system_job", "ref": THROTTLE_EVENT_SCOPE},
    }


def read_throttle_log(conn, *, tenant_id: str, limit: int = 100) -> list[dict]:
    """Read durable damper throttle log entries for `tenant_id` (Ruling 165, #2368).

    Reads both sealed (`spine.events`) and awaiting-fold (`spine.event_staging`
    where `NOT folded` and not quarantined) card-free `degrade.entered` records
    whose `scope` is `intake.damper`, newest first with deterministic tie-breaks
    and zero reporter PII. Fails closed if the session's `app.tenant_id` does
    not match `tenant_id`.
    """
    tenant_id = _require_canonical_uuid(tenant_id, field="tenant_id")
    with _read_snapshot(conn):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            if (type(limit) is not int
                    or limit < 1 or limit > _MAX_THROTTLE_LOG_LIMIT):
                raise ValueError(
                    f"limit must be an integer in 1..{_MAX_THROTTLE_LOG_LIMIT}"
                )
            cur.execute(
                "SELECT e.event_id::text AS id, e.seq, NULL::bigint AS staging_seq, "
                "true AS sealed, e.recorded_at, e.payload "
                "FROM spine.events e "
                "WHERE e.tenant_id = %s AND e.card_id IS NULL "
                "AND e.literal = %s AND e.payload->>'scope' = %s "
                "AND e.payload->>'mode' IS DISTINCT FROM 'serious_event' "
                "UNION ALL "
                "SELECT s.staging_id::text AS id, NULL::bigint AS seq, "
                "s.staging_seq, false AS sealed, s.created_at AS recorded_at, "
                "s.payload "
                "FROM spine.event_staging s "
                "WHERE s.tenant_id = %s AND NOT s.folded AND s.card_id IS NULL "
                "AND s.literal = %s AND s.payload->>'scope' = %s "
                "AND s.payload->>'mode' IS DISTINCT FROM 'serious_event' "
                "AND NOT EXISTS ("
                "SELECT 1 FROM spine.staging_quarantine q "
                "WHERE q.tenant_id = s.tenant_id "
                "AND q.staging_row->>'staging_id' = s.staging_id::text"
                ") "
                "ORDER BY recorded_at DESC, seq DESC NULLS FIRST, "
                "staging_seq DESC NULLS LAST, id DESC "
                "LIMIT %s",
                (tenant_id, THROTTLE_EVENT_LITERAL, THROTTLE_EVENT_SCOPE,
                 tenant_id, THROTTLE_EVENT_LITERAL, THROTTLE_EVENT_SCOPE,
                 limit),
            )
            rows = cur.fetchall()
    out = []
    for record_id, seq, _staging_seq, sealed, recorded_at, payload in rows:
        body = payload if isinstance(payload, dict) else json.loads(payload)
        out.append({
            "id": record_id,
            "seq": seq,
            "sealed": bool(sealed),
            "recorded_at": (recorded_at.isoformat()
                            if hasattr(recorded_at, "isoformat")
                            else recorded_at),
            "scope": body.get("scope"),
            "window": body.get("window"),
            "cause": body.get("cause"),
            "channel": body.get("channel"),
            "priority_lane": body.get("priority_lane"),
            "deferred": body.get("deferred"),
            "deferral_seconds": body.get("deferral_seconds"),
            "overflow_id": body.get("overflow_id"),
            "not_before": body.get("not_before"),
            "throttled_at": body.get("throttled_at"),
        })
    return out


def submit_report(conn, *, tenant_id: str, source_channel: str,
                  reporter_ref, verification_tier: str,
                  content_text: str, provenance: dict,
                  occurred_at=None, report_id=None) -> dict:
    """The damped intake door. Returns a disposition — NEVER a refusal.

    `admitted`  → the report landed on the sealed path immediately.
    `overflowed`→ the report is VISIBLY QUEUED with its priority and
                  will land when drained. It is not lost, and the
                  reporter is owed an honest "received, not yet
                  processed" — which the surface must say.

    THE QUEUED WEB REPORT'S ID (#485): a fresh `member_web` filing that
    queues reserves its report's id here, so its `overflow_id` IS the id
    the drain (or a re-admission) later files the report under; the
    payload carries it as `queued_report_id`. `report_id` is a
    re-admission's: the id the row reserved when it was first queued. It is
    filed under that id when admitted, and when queued again it rides the
    new row's payload, whose `overflow_id` the database picks (the finished
    first row already holds the id). Nothing else reserves an id.
    """
    # Canonicalize tenant_id BEFORE touching the connection (#3263, #3716).
    tenant_id = _require_canonical_uuid(tenant_id, field="tenant_id")
    cap = ADMISSION["unverified_per_window"]
    with conn.transaction():
        # Prove session tenancy FIRST inside the transaction (#3263) before
        # secondary input validation or acquiring the per-channel lock so
        # `autocommit=False, IDLE` never leaks dirty `INTRANS` on refusal.
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)

        # Validate and materialize ONCE before anything is enqueued (door
        # R2-2 + #3262): guarantees untrusted `tzinfo.utcoffset()` is never
        # re-evaluated and `provenance` is materialized once as plain JSON.
        provenance, occurred_at = _validate_and_normalize(
            source_channel=source_channel,
            verification_tier=verification_tier,
            content_text=content_text,
            provenance=provenance,
            occurred_at=occurred_at,
        )
        reporter_ref = _require_storable_text(
            reporter_ref, field="reporter_ref", allow_none=True
        )
        if report_id is not None:
            report_id = _require_canonical_uuid(report_id, field="report_id")

        # Precompute tripwire/LEP classification and content_key() BEFORE
        # acquiring the campus-wide per-channel advisory lock (#3264).
        engaged = engages(content_text, source_channel)
        priority = (
            "tripwire_lexicon"
            if engaged
            else (
                "lep_low_confidence"
                if _looks_lep_or_low_confidence(content_text)
                else "normal"
            )
        )
        precomputed_key = (
            content_key(content_text)
            if (verification_tier == "unverified" and not engaged)
            else None
        )

        # ONE DECISION, ONE LOCK (door F6): acquire the transaction-scoped
        # advisory lock AFTER pre-lock text normalization/hashing.
        with conn.cursor() as cur:
            cur.execute("SELECT pg_advisory_xact_lock(hashtext(%s))",
                        (f"{tenant_id}:{source_channel}",))

        # OPPORTUNISTIC DRAIN (door F1): the surface promises a queued
        # report "will be picked up", and until this, nothing picked it
        # up — a queue with no drainer is a dropped intake wearing a
        # receipt. There is no standing worker yet (the procrastinate
        # runner is a declared dependency, not a running process —
        # docketed), so the door carries a little of the queue forward
        # whenever the flood leaves headroom. The queue therefore flows
        # as soon as the surge eases, and the backlog itself keeps the
        # door damped until it does.
        # BUT NOT IN FRONT OF AN EMERGENCY (#2060). The queue's own order
        # holds at the door too: beside an arriving emergency the drain
        # carries only the emergencies that waited before it. Up to three
        # ordinary rows used to take the last free places here, and she was
        # queued behind them. They stay queued for the standing worker and
        # the next arrival that is no emergency. A verified arrival is
        # never queued, so beside it the drain is the usual one.
        distress_only = engaged and verification_tier == "unverified"
        with _locked_tx_scope(conn):
            landed, queued = window_counts(conn, tenant_id=tenant_id,
                                           source_channel=source_channel,
                                           distress_only=distress_only)
            # Gated on LANDED only (door R2-1) — the backlog must not block
            # the drain that empties it.
            headroom = cap - landed
            if headroom > 0:
                # A poisoned queue row must never take down the ARRIVING
                # member's report (door R2-2): fold.py quarantines poison and
                # keeps going; so does this.
                # …nor a right the ROLE lacks (#510 round two, F4; ruling 160's
                # reading: "a missing permission is never filed as poison").
                # The drain raises it (`NOT_THE_ROW`) only after the row's own
                # savepoint has rolled back, so her transaction is whole and
                # the waiting row keeps its words: her submission goes on to
                # the disposition the rule below gives when the drain lands
                # nothing (as when another drainer holds every row). Not
                # swallowed: the standing worker's tick raises the same
                # refusal and ends loudly (`worker.run_forever`), and this one
                # line names its class and the channel, never a person's data.
                # A WORLD failure is not caught here: it is the connection's.
                try:
                    _drain_locked(conn, tenant_id=tenant_id,
                                  source_channel=source_channel,
                                  limit=min(_DRAIN_BATCH, headroom),
                                  distress_only=distress_only)
                # The line says only what the class tells (#510 round three,
                # measured): SQLSTATE 42501 is a grant the role lacks AND a
                # row-security policy refusing a write, so it names the code
                # and never calls it a missing right. Exact-type recursive
                # classification (#3718) catches wrapped `InsufficientPrivilege`
                # (e.g. via `assert_session_tenant()`) while rejecting spoofs
                # and any concurrent `WORLD` / dead-connection error.
                except Exception as exc:
                    mr = _find_exact_exception(exc, MISSING_RIGHT)
                    if (
                        mr is None
                        or _find_exact_exception(exc, WORLD) is not None
                        or _find_exact_exception(exc, (_DeadConnectionError,)) is not None
                        or _conn_is_dead(conn)
                    ):
                        raise
                    _log.warning(
                        "intake: the opportunistic drain on %s was refused by "
                        "an access rule (%s, SQLSTATE %s insufficient_privilege"
                        "); this arrival goes on and the queue waits for the "
                        "standing worker",
                        source_channel, type(mr).__name__, getattr(mr, "sqlstate", None))

            # A verified arrival is never queued, so nobody asks for it.
            # COUNTED AGAIN WHENEVER A ROW WAITED, whatever the drain says it
            # did: a row it set aside as poison, or could not take, is not in
            # its answer. Where `queued` is 0 the drain took nothing: `queued`
            # counts every row it could take, and those it would skip. Then
            # the first count stands: it is this lane's own (`distress_only`
            # and `priority` both follow `engaged`), and this channel's lock
            # keeps every other arrival and drain of it out. A calm contest
            # of a report (`appeal.py`) and other channels take other locks:
            # what they commit from here on is seen by the next arrival.
            room = verification_tier != "unverified" or has_room(
                conn, tenant_id=tenant_id, source_channel=source_channel,
                priority=priority,
                counted=None if queued else (landed, queued))

        # §5.0 step 4's FIRST clause: a burst of near-duplicates is
        # COLLAPSED. It cannot mean DISCARDED — the same step says
        # "overflow visibly queued and never dropped… no report is ever
        # silently lost; a dropped intake is a P1 incident by
        # definition" — so a near-duplicate past the tolerance is moved
        # OFF THE FAST PATH AND INTO THE QUEUE: visibly queued, drained
        # in the law's order, never lost. That protects the fast path,
        # and therefore the safety desk, from a same-content burst.
        #
        # The OTHER half of "collapsed" — many reports becoming ONE desk
        # item carrying a corroboration count — needs §5.2's card merge,
        # which is unbuilt. This lands the admission half and says so.
        #
        # **THE SAFETY CARVE-OUT, and the most important line in this
        # leg: a tripwire-lexicon hit is NEVER content-throttled.** Two
        # people reporting "there is a fire in the west stairwell"
        # inside one minute is CORROBORATION OF AN EMERGENCY, and
        # queueing the second because it resembles the first would be
        # exactly backwards on the gravest path this system has.
        #
        # That carve-out is safe, and here is WHY rather than an
        # assurance that it is: the structural cap still binds every one
        # of those reports. The carve-out removes only the `burst` term
        # below; `has_room` still counts every landed report, so a flood of
        # identical emergency-worded junk still lands at most `cap` per
        # window and the desk's load is unchanged. What it buys is that
        # the SECOND genuine witness to a fire is not treated as noise.
        # What it costs is nothing the cap was not already paying for.
        # …and NOT once the cap has already decided (door P3-10): under
        # the varied-content flood the law says evades this throttle,
        # the only measurable output was hundreds of digests of members'
        # words written into the sequestered store for content that will
        # never repeat. Write nothing the decision cannot use.
        # 2026-09-30 (ruling 127, EM-2): the carve-out is the HOLD's, so a
        # texted reserved word — a third "SOS" inside a minute is
        # corroboration too — is never content-throttled either.
        burst = 0
        if (verification_tier == "unverified" and room
                and not engaged):
            burst = record_content_key(
                conn, tenant_id=tenant_id, source_channel=source_channel,
                key=precomputed_key)
        is_burst = burst > BURST["identical_tolerance"]
        damped = (verification_tier == "unverified"
                  and (not room or is_burst))
        if not damped:
            out = intake_report(
                conn, tenant_id=tenant_id, source_channel=source_channel,
                reporter_ref=reporter_ref,
                verification_tier=verification_tier,
                content_text=content_text, provenance=provenance,
                occurred_at=occurred_at, intake_priority=priority,
                report_id=report_id)
            return {"disposition": "admitted", **out}

        # Ruling 165 ("every throttling is logged"; issue #2368): classify the
        # exact structural throttle cause (`burst_collapse` vs `channel_cap`)
        # before enqueuing so burst-collapsed `lep_low_confidence` submissions
        # (carved out of deferral so LEP never starves) stay distinct from
        # cap-overflow rows, and stage a durable card-free `degrade.entered`
        # throttle log event in the same transaction.
        throttle_cause = (THROTTLE_CAUSE_BURST if is_burst
                          else THROTTLE_CAUSE_CAP)
        window_seconds = (BURST["window_seconds"] if is_burst
                          else ADMISSION["window_seconds"])
        # A row the BURST collapsed is not claimable until that burst
        # expires (0012); a row the CAP queued is claimable at once.
        # Without this the throttle shed exactly one report ever,
        # because the next arrival's opportunistic drain re-landed it.
        # …and NEVER for a lane the law protects. Deferral pushes a row
        # behind every claimable one, so deferring an
        # `lep_low_confidence` row reinstates exactly the starvation
        # W5-P2 exists to prevent — measured: an LEP row queued FIRST
        # lost to five later `normal` rows. A tripwire row is already
        # carved out of the burst count entirely; this carves out the
        # other protected lane from the DEFERRAL.
        deferred = is_burst and priority == "normal"
        deferral_seconds = BURST["window_seconds"] if deferred else 0

        payload = {
            "source_channel": source_channel, "reporter_ref": reporter_ref,
            "verification_tier": verification_tier,
            "content_text": content_text, "provenance": provenance,
            "occurred_at": occurred_at.isoformat() if hasattr(
                occurred_at, "isoformat") else occurred_at,
        }
        # #485: the id her report will be filed under, fixed now (see the
        # docstring). Only a fresh web filing reserves one and keys its row
        # by it; a re-admission carries the id it already holds.
        key = (uuid.uuid4() if report_id is None
               and source_channel == "member_web" else None)
        if report_id is not None or key is not None:
            payload["queued_report_id"] = str(report_id or key)
        with conn.cursor() as cur:
            cur.execute(
                # `source_channel` is GENERATED from the payload (0010)
                # and must NOT be written here: ONE source of truth, so
                # the sweep and the drain can never disagree about what
                # channel a row belongs to.
                "INSERT INTO spine.intake_overflow "
                "(overflow_id, tenant_id, payload, priority, not_before) "
                "VALUES (COALESCE(%s::uuid, gen_random_uuid()), %s, %s, %s, "
                "CASE WHEN %s THEN now() + make_interval(secs => %s) END) "
                "RETURNING overflow_id, enqueued_at, not_before",
                (key, tenant_id, json.dumps(payload, allow_nan=False), priority, deferred,
                 BURST["window_seconds"]))
            overflow_id, enqueued_at, not_before = cur.fetchone()
            throttle_event = _build_throttle_payload(
                cause=throttle_cause,
                channel=source_channel,
                priority_lane=priority,
                deferred=deferred,
                deferral_seconds=deferral_seconds,
                window_seconds=window_seconds,
                overflow_id=overflow_id,
                throttled_at=enqueued_at,
                not_before=not_before,
            )
            cur.execute(
                "INSERT INTO spine.event_staging "
                "(tenant_id, card_id, literal, payload) "
                "VALUES (%s, NULL, %s, %s)",
                (tenant_id, THROTTLE_EVENT_LITERAL,
                 json.dumps(throttle_event, allow_nan=False)))
    # For a fresh web filing, `overflow_id` is the reserved report id.
    return {"disposition": "overflowed", "overflow_id": str(overflow_id)}


def _open_queued_appeal(conn, tenant_id: str, payload: dict,
                        queued_at) -> dict:
    """A queued ~~un-anchored~~ appeal — door 5064's A4: un-anchored, or an
    anchored alarm ~~opened by its receipt token's hash, which the door
    proved before it queued~~ (round 5b, 2026-10-12: by the report id the
    door read from her receipt before it queued, the receipt itself never
    queued) (`appeal.submit_appeal`) — opened at the
    drain by the appeal organ (imported here, late: `appeal.py` imports
    this module). A failed open keeps the same contest in quarantine.
    The staff recovery path uses the same opener for an anchored alarm."""
    from packages.spine import appeal
    said = payload["appeal"]
    return appeal.open_appeal(
        conn, tenant_id=tenant_id, by=payload["reporter_ref"],
        words=payload["content_text"], where=said.get("where"),
        when=said.get("when"), report_id=said.get("report_id"),
        # the moment it was RECEIVED survives the queue, as the report
        # branch's `arrived_at` keeps it (door F5; door 5064's A8)
        provenance={**payload.get("provenance", {}),
                    "time": payload.get("provenance", {}).get("time")
                    or queued_at.isoformat()})


def drain_overflow(conn, *, tenant_id: str, source_channel: str,
                   limit: int = 20) -> list[dict]:
    """Drain ONE CHANNEL in the law's own order — atomically, row by row.

    `source_channel` is REQUIRED (0010): the cap is per channel, so a
    claim that could not be aimed at one forced every caller to guess a
    budget, and both possible guesses were defects.

    EACH row is CLAIMED and LANDED and FINISHED inside ONE transaction
    (door F3): `FOR UPDATE SKIP LOCKED` so two drainers can never take
    the same row, and the landing + the finish commit together so no
    crash schedule can land a report twice. A duplicate in the
    INSERT-only chain can never be removed, so it must never be written.

    ~~The row is DELETED rather than stamped (door F4): once the typed
    Report and its sealed event exist, THEY are the record — leaving the
    payload behind would keep the reporter's words and contact in a
    table no crypto-shred touches.~~ — founder ruling 160 (2026-09-30):
    the runtime role cannot delete (0116), so the row is MARKED
    (`drained_at`) and its words are REMOVED, in the landing's own
    transaction (`_FINISH_SQL` names what is scrubbed and what is kept).
    Door F4's point survives whole: once the Report exists it is the
    record, and the queue keeps none of her words or contact. A done row
    is not active (`ACTIVE`), and old done rows are removed by a
    maintenance role, never the runtime (ruling 172, #516).
    """
    tenant_id = _require_canonical_uuid(tenant_id, field="tenant_id")
    with _read_snapshot(conn, require_snapshot_isolation=False):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
    _require_storable_text(source_channel, field="source_channel")
    if type(limit) is not int or limit < 0:
        raise ValueError("limit must be a non-negative integer")
    return _drain_locked(conn, tenant_id=tenant_id,
                         source_channel=source_channel, limit=limit)


def _drain_locked(conn, *, tenant_id: str, source_channel: str,
                  limit: int, distress_only: bool = False) -> list[dict]:
    """`distress_only` (#2060): stop at the first row in the law's order
    that is no emergency, and leave it queued and unlocked. A claim moves
    ruling 212's turn as any emergency's claim does; finding none leaves it."""
    drained = []
    for _ in range(limit):
        claimed: dict = {}
        overdue_turn = _is_overdue_turn(tenant_id, source_channel)
        used_overdue_sql = False
        try:
            with conn.transaction():
                if overdue_turn and not distress_only:
                    row = _claim_overdue_row(
                        conn, tenant_id=tenant_id,
                        source_channel=source_channel,
                        overdue_seconds=OVERDUE_SECONDS)
                    if row is not None:
                        used_overdue_sql = True
                    else:
                        with conn.cursor() as cur:
                            cur.execute(_CLAIM_SQL,
                                        (tenant_id, source_channel))
                            row = cur.fetchone()
                else:
                    with conn.cursor() as cur:
                        cur.execute(_CLAIM_SQL,
                                    (tenant_id, source_channel))
                        row = cur.fetchone()
                if (distress_only and row is not None
                        and row[2] != "tripwire_lexicon"):
                    # No emergency this drain could take waits. The claim
                    # is rolled back: a released savepoint would hand the
                    # row's lock to the caller's transaction, and another
                    # drainer would pass over the row until that ends.
                    raise _CandidateProbeRollback()
                if row is None:
                    claimed["empty"] = True
                else:
                    overflow_id, payload, priority, queued_at = row
                    claimed["id"] = overflow_id
                    claimed["payload"] = payload
                    claimed["priority"] = priority
                    copies = {}
                    if _ALARM_RECOVERY in payload:
                        # A malformed private link must never fall through
                        # to an ordinary report or an unanchored appeal.
                        said = payload.get("appeal")
                        if (priority != "tripwire_lexicon"
                                or source_channel != "member_web"
                                or type(said) is not dict
                                or not said.get("report_id")):
                            raise ValueError("invalid recovered challenge")
                        with conn.cursor() as cur:
                            copies, _ = _signed_alarm_copies(cur, tenant_id, payload)
                    if "appeal" in payload:
                        # ruling 252 (door 5050's B1): an un-anchored appeal
                        # queued past the web cap opens when it drains.
                        out = _open_queued_appeal(conn, tenant_id, payload,
                                                  queued_at)
                        # A collapse may point to an older emergency. Only
                        # the new DD-009 report transfers the copy (174).
                        if copies and not out["collapsed"] and out.get("emergency"):
                            # Cut, queue finish and admission must all roll
                            # back together, with no new poison transaction.
                            claimed["transferring"] = True
                            with conn.cursor() as cur:
                                _scrub_alarm_copies(cur, tenant_id, copies)
                    else:
                        out = intake_report(
                            conn, tenant_id=tenant_id,
                            source_channel=payload["source_channel"],
                            reporter_ref=payload.get("reporter_ref"),
                            verification_tier=payload["verification_tier"],
                            content_text=payload["content_text"],
                            provenance=payload["provenance"],
                            # door F5: the reporter's own "when" survives.
                            occurred_at=payload.get("occurred_at"),
                            # …and so does the moment WE first received it:
                            # the queue row's own enqueued_at, sealed into
                            # provenance.time. ~~The row is deleted moments
                            # later (door F4), so this is the last chance to
                            # keep it anywhere at all.~~ — ruling 160
                            # (2026-09-30): the done row keeps its
                            # `enqueued_at`, but only until maintenance
                            # removes it (ruling 172), so the report's own
                            # sealed time is still the lasting home.
                            arrived_at=queued_at,
                            # The row's own tier — but NOT for the reason
                            # this comment first gave. It said "after a
                            # shred it would judge empty text", and at the
                            # DRAIN that is false: there is no card and no
                            # envelope yet, so no shred can have happened,
                            # and the member's words are right here in
                            # `payload["content_text"]`. A rule that is
                            # right for a READ was imported into a WRITE
                            # whose input is present.
                            #
                            # It stays because the queue's own judgment is
                            # what the law's claim order already used, and
                            # `intake_report` now FLOORS it upward against a
                            # fresh tripwire check — which is what actually
                            # protects a report the lexicon learned about
                            # while it sat in the queue. (2026-10-01, door
                            # 4784's A8: against a fresh check of the HOLD
                            # since EM-2 — the tripwire, or on a text a
                            # reserved word, ruling 127; W5 witnesses it.)
                            intake_priority=priority,
                            # #485: the id the row reserved when it was
                            # queued; a row queued before then has none.
                            report_id=payload.get("queued_report_id"))
                    with conn.cursor() as cur:
                        # census W1 — MARKED AND SCRUBBED, never deleted
                        # (ruling 160), in the same transaction as the
                        # landing above. The claim holds this row's lock,
                        # so it is still active here; if it is not, the
                        # landing must not commit.
                        if not _finish_queued_row(cur, tenant_id=tenant_id,
                                                  overflow_id=overflow_id):
                            raise RuntimeError(
                                f"queue row {overflow_id} was finished by "
                                "another transaction while this one held "
                                "its claim")
                    drained.append({"priority": priority,
                                    "overflow_id": str(overflow_id),
                                    **out})
        except _CandidateProbeRollback:
            # The driver only logs a rollback that fails. The `/ask` page
            # answers the driver's own error with the outage page and the
            # emergency words, so a connection that died here is told as that.
            if _conn_is_dead(conn):
                raise psycopg.OperationalError(
                    "the connection was lost while a claim was rolled back"
                ) from None
            break
        except Exception as exc:  # the row is poison, not the queue
            # TWO axes, and they narrow in OPPOSITE directions (doors
            # R3-A and R4-A). Over data SHAPES the catch must be WIDE:
            # any payload the store rejects is poison. Over failure
            # CLASS it must be NARROW: an OperationalError/InternalError
            # is the WORLD failing, not the row — a lock wait (what
            # ALTER TABLE, CREATE INDEX and VACUUM FULL all take), a
            # deadlock, a serialisation failure, a shutdown. Filing one
            # of those as "undrainable" DELETES a good member's report
            # and asserts something about the data the code has no
            # basis for. Leave it queued and claimable; it will drain
            # when the world recovers.
            # A third class joins WORLD here (ruling 160's reading): a
            # privilege the role lacks is about the role, never the row,
            # so it is raised as what it is and nothing is dead-lettered.
            if ("id" not in claimed or claimed.get("transferring")
                    or _is_not_the_row(exc, conn=conn)):
                raise
            # FRESH transaction: the row's own has already rolled back,
            # so the dead-letter write cannot ride it.
            with conn.transaction():
                with conn.cursor() as cur:
                    # census W2 — the mark and the scrub FIRST, and the
                    # dead letter only when this transaction is the one
                    # that finished the row: the row's own transaction
                    # released its claim when it rolled back, so another
                    # drainer may have landed or dead-lettered it since.
                    if _finish_queued_row(cur, tenant_id=tenant_id,
                                          overflow_id=claimed["id"]):
                        cur.execute(
                            "INSERT INTO spine.staging_quarantine "
                            "(tenant_id, staging_row, reason) "
                            "VALUES (%s, %s, %s)",
                            (tenant_id, json.dumps(
                                {"source": INTAKE_SOURCE,
                                 "overflow_id": str(claimed["id"]),
                                 "payload": claimed["payload"]}),
                             f"undrainable intake_overflow row: "
                             f"{type(exc).__name__}"))
            continue
        if claimed.get("empty"):
            break
        # Advance the process-local turn ONLY after the claim transaction
        # exits cleanly (never on empty queue, rolled-back WORLD /
        # MISSING_RIGHT / tenancy errors, or quarantined poison rows).
        if not overdue_turn:
            _set_overdue_turn(tenant_id, source_channel, True)
        elif used_overdue_sql and claimed["priority"] != "tripwire_lexicon":
            _set_overdue_turn(tenant_id, source_channel, False)
        else:
            # Ruling 378 (distress never yields) or no overdue row waiting:
            # keep the overdue turn armed so the skipped overdue turn is
            # honored immediately once distress clears or a row ages out.
            _set_overdue_turn(tenant_id, source_channel, True)
    return drained


def sweep_expired_keys(conn, *, tenant_id: str) -> int:
    """Delete every expired content key for this tenant. Returns count.

    THE CLOCK IS ONLY AS REAL AS WHATEVER CALLS THIS. 0011 claimed the
    short clock was "a REAL DELETION and not a column nobody enforces",
    and a door measured that claim false: the only DELETE lived inside
    `record_content_key`, which is called only for `unverified`
    ~~non-tripwire arrivals~~ arrivals that place no hold — neither the
    tripwire nor, on a text, a reserved word (2026-10-01, door 4784's A8;
    ruling 127). So the sweep stopped for a tenant that went
    quiet, a tenant whose traffic was verified-tier, and — worst — a
    tenant whose traffic was all emergency-worded, which is a campus IN
    AN EMERGENCY, when digests matter most. 300 expired digests of
    members' words, still stored. The carve-out had silently disabled
    the clock, and nobody had named the coupling.
    """
    tenant_id = _require_canonical_uuid(tenant_id, field="tenant_id")
    with conn.transaction():
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            cur.execute(
                "DELETE FROM intake_meta.content_keys "
                "WHERE tenant_id = %s AND expires_at < now()", (tenant_id,))
            return cur.rowcount


def sweep_unchanneled(conn, *, tenant_id: str, limit: int = 20) -> int:
    """Dead-letter queue rows that name no usable channel. Returns count.

    Such a row can never land — `intake_report` refuses an unknown
    channel — so it consumes no desk capacity and must never be charged
    against any channel's headroom.

    **THAT PREMISE USED TO SAY "TRUE BY CONSTRUCTION" AND IT WAS FALSE
    FOR TWO MIGRATIONS.** It read: *"true by construction only because
    the column is GENERATED from the payload (0010)"* — and being
    GENERATED only guarantees the column cannot disagree with the
    payload about a channel the EXPRESSION KNOWS. `0078` ratified
    `member_sms` on `spine.reports` and left 0010's `CASE` at its
    original six words, so a lawful `member_sms` submission past the cap
    was queued with a NULL column and destroyed by THIS function on the
    next tick — the identical harm the paragraph below memorialises,
    reopened on the founder's own SMS pivot and measured at tip on
    2026-08-14. `0100` widens the expression; `test_damper`'s totality
    witness referees all four homes of that vocabulary so the third
    recurrence fails a test instead of a person. The honest premise is
    therefore: this predicate is safe only while every ratified channel
    is in the expression, and something now checks that.

    When the column was merely COPIED, a lawful `member_web` payload
    with a NULL column reached this function and was deleted as poison,
    under a recorded reason that was a lie about it — ten real member
    reports, measured, in the ordinary deploy window. Never let this
    predicate read a column some other writer is responsible for
    filling. Before this it was invisible to a
    channel-scoped claim and sat forever with its age climbing; the
    first attempt at a cure instead widened the worker's lock and
    headroom set to ALL SIX channels for one such row, which let a
    single full channel freeze the whole tenant's queue. A row that
    cannot land does not belong in the rate path at all — it belongs in
    the dead-letter, which is where this puts it.
    """
    tenant_id = _require_canonical_uuid(tenant_id, field="tenant_id")
    with _read_snapshot(conn, require_snapshot_isolation=False):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
    if type(limit) is not int or limit < 0:
        raise ValueError("limit must be a non-negative integer")
    swept = 0
    for _ in range(limit):
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute(
                    # ACTIVE: a done row's scrubbed payload is `{}`, so its
                    # column is NULL too, and without this it would be
                    # swept again on every tick (ruling 160).
                    "SELECT overflow_id, payload FROM spine.intake_overflow "
                    "WHERE tenant_id = %s AND source_channel IS NULL AND "
                    + ACTIVE + " "
                    "ORDER BY enqueued_at LIMIT 1 FOR UPDATE SKIP LOCKED",
                    (tenant_id,))
                row = cur.fetchone()
                if row is None:
                    return swept
                overflow_id, payload = row
                cur.execute(
                    "INSERT INTO spine.staging_quarantine "
                    "(tenant_id, staging_row, reason) VALUES (%s, %s, %s)",
                    (tenant_id, json.dumps(
                        {"source": INTAKE_SOURCE,
                         "overflow_id": str(overflow_id),
                         "payload": payload}),
                     "queue row names no usable source_channel"))
                # census W3 — marked and scrubbed in the dead letter's own
                # transaction, never deleted (ruling 160). The row is
                # claimed above, so it is still active here.
                if not _finish_queued_row(cur, tenant_id=tenant_id,
                                          overflow_id=overflow_id):
                    raise RuntimeError(
                        f"queue row {overflow_id} was finished by another "
                        "transaction while this one held its claim")
        swept += 1
    return swept


#: The marker the two writers above put on a REPORT-shaped quarantine row.
#: `store/fold.py`'s rows carry no `source` key: they are an unfoldable
#: STAGED EVENT, not a report, and nothing may push one through intake.
#:
#: **PUBLIC, AND THE TWO WRITERS NOW SPELL IT RATHER THAN RETYPING IT (the
#: re-door's quarantine F-7, 2026-08-21).** The literal stood in FOUR places —
#: both writers, this constant, and a second constant over in
#: `console/quarantine_read.py` — with nothing holding them equal, on the one
#: string that decides whether a destroyed report can be put back. One home;
#: the reader imports it, on `priority_of`'s own precedent.
INTAKE_SOURCE = "spine.intake_overflow"
_ALARM_RECOVERY = "_appeal_recovery"


def _signed_alarm_copies(
    cur, tenant_id: str, payload: dict,
) -> tuple[dict[str, str], list[tuple[datetime, datetime]]]:
    """Lock each exact signed source of this return, newest first.

    A second failed open can itself be set aside. The dead letter then
    retains the previous link. Follow only explicit primary keys. Never
    rediscover a previous copy by content, report id or time. The finished
    queue rows may since have been purged under ruling 172.
    """
    refused = "the queued challenge has no valid signed source"
    copies = {}
    history = []
    metadata = {k: v for k, v in payload.items()
                if k not in (_ALARM_RECOVERY, "content_text", "_w6_3_shield")}
    while _ALARM_RECOVERY in payload:
        link = payload[_ALARM_RECOVERY]
        if type(link) is not dict or link.keys() != {"quarantine_id", "overflow_id"}:
            raise ValueError(refused)
        qid = _require_canonical_uuid(link["quarantine_id"], field="quarantine_id")
        oid = _require_canonical_uuid(link["overflow_id"], field="overflow_id")
        if qid in copies or qid != link["quarantine_id"] or oid != link["overflow_id"]:
            raise ValueError(refused)
        cur.execute(
            "SELECT staging_row - 'payload', "
            "(staging_row->'payload') - 'content_text', created_at, reconciled_at "
            "FROM spine.staging_quarantine "
            "WHERE tenant_id = %s AND quarantine_id = %s "
            "AND reconciled_at IS NOT NULL AND reconciled_by IS NOT NULL "
            "AND reconciled_reason IS NOT NULL "
            "AND jsonb_typeof(staging_row->'payload'->'content_text') = 'string' "
            "FOR UPDATE", (tenant_id, qid))
        row = cur.fetchone()
        if row is None or row[0] != {"source": INTAKE_SOURCE, "overflow_id": oid}:
            raise ValueError(refused)
        payload = row[1]
        if {k: v for k, v in payload.items() if k != _ALARM_RECOVERY} != metadata:
            raise ValueError(refused)
        copies[qid] = oid
        history.append((row[2], row[3]))
    return copies, history


def _scrub_alarm_copies(cur, tenant_id: str, copies: dict[str, str]) -> None:
    """Only after a new DD-009 report, inside the transaction holding the locks."""
    for qid, oid in copies.items():
        kept = {"source": INTAKE_SOURCE, "overflow_id": oid,
                "payload": {"source_channel": "member_web"}}
        cur.execute(
            "UPDATE spine.staging_quarantine SET staging_row = %s "
            "WHERE tenant_id = %s AND quarantine_id = %s "
            "AND reconciled_at IS NOT NULL AND staging_row->>'overflow_id' = %s "
            "RETURNING staging_row", (json.dumps(kept), tenant_id, qid, oid))
        if cur.fetchone() != (kept,):
            raise RuntimeError("the signed challenge copy was not scrubbed")


def _purged_alarm_throttles(cur, tenant_id: str, missing: list[str]) -> dict[str, datetime]:
    """Read one exact cap per missing row, across a single fold snapshot.

    0131 keeps the stage. A folded stage must have exactly one agreeing
    seal. An unfolded stage must have none. A quarantined event, a duplicate
    or a malformed candidate invalidates the claim. Never read the newest
    page of the log to decide which event belongs to a challenge.
    """
    # Only the structural clocks leave SQL. Bound each source at one more
    # than the total number of possible matches, before checking validity.
    cur.execute("""
        WITH staged AS (
            SELECT staging_id, payload, created_at, folded
            FROM spine.event_staging
            WHERE tenant_id = %(tenant)s AND card_id IS NULL AND literal = %(literal)s
              AND payload->>'overflow_id' = ANY(%(ids)s)
            LIMIT %(bound)s
        ), sealed AS (
            SELECT payload, actor_type, actor_ref
            FROM spine.events
            WHERE tenant_id = %(tenant)s AND card_id IS NULL AND literal = %(literal)s
              AND payload->>'overflow_id' = ANY(%(ids)s)
            LIMIT %(bound)s
        )
        SELECT s.payload->>'overflow_id',
               CASE WHEN isfinite(s.created_at) AND s.created_at <= now()
                    THEN s.created_at END, s.payload->'window',
               s.payload->'throttled_at',
               (s.payload - 'window' - 'overflow_id' - 'throttled_at')::text
                   = %(shape)s::jsonb::text
               AND s.folded = (e.payload IS NOT NULL)
               AND (e.payload IS NULL OR
                    (e.actor_type = 'system_job' AND e.actor_ref = %(scope)s
                     AND e.payload::text = (s.payload - '_actor')::text))
               AND NOT EXISTS (
                   SELECT 1 FROM spine.staging_quarantine q
                   WHERE q.tenant_id = %(tenant)s
                     AND (q.staging_row->>'staging_id' IN
                          (SELECT staging_id::text FROM staged)
                          OR (q.staging_row->>'literal' = %(literal)s AND
                              q.staging_row->'payload'->>'overflow_id' = ANY(%(ids)s))))
        FROM staged s FULL JOIN sealed e
          ON s.payload->>'overflow_id' = e.payload->>'overflow_id'
        LIMIT %(bound)s
    """, {"tenant": tenant_id, "ids": missing, "bound": len(missing) + 1,
          "literal": THROTTLE_EVENT_LITERAL, "scope": THROTTLE_EVENT_SCOPE,
          "shape": json.dumps({
              "scope": THROTTLE_EVENT_SCOPE, "cause": THROTTLE_CAUSE_CAP,
              "channel": "member_web", "priority_lane": "tripwire_lexicon",
              "deferred": False, "deferral_seconds": 0, "not_before": None,
              "_actor": {"type": "system_job", "ref": THROTTLE_EVENT_SCOPE}})})
    clocks = {}
    for oid, created, window, stamp, valid in cur.fetchall():
        if (valid is not True or oid in clocks or type(window) is not int
                or not 0 < window <= _MAX_DEFERRAL_SECONDS
                or stamp != _iso_timestamp(created, field="throttled_at")):
            raise ValueError("invalid alarm throttle")
        clocks[oid] = created
    if clocks.keys() != set(missing):
        raise ValueError("missing alarm throttle")
    return clocks


def _alarm_enqueue(cur, tenant_id: str, ids: list[str], quarantined_at: datetime,
                   history: list[tuple[datetime, datetime]]) -> datetime:
    """Newest to oldest. Every replacement inherits the first queue clock.

    Its own throttle instead dates the human reversal that created it.
    Check these before taking the web lock. A retained but inconsistent
    queue row is never a reason to fall back to the throttle log.
    """
    if len(set(ids)) != len(ids):
        raise ValueError("repeated alarm identity")
    cur.execute(
        "SELECT overflow_id::text, enqueued_at, drained_at IS NOT NULL "
        "AND source_channel = 'member_web' AND priority = 'tripwire_lexicon' "
        "AND not_before IS NULL AND payload = jsonb_build_object('source_channel', source_channel) "
        "FROM spine.intake_overflow WHERE tenant_id = %s AND overflow_id = ANY(%s::uuid[])",
        (tenant_id, ids))
    waits = {}
    for oid, at, valid in cur.fetchall():
        if valid is not True:
            raise ValueError("invalid finished alarm")
        waits[oid] = at
    missing = [oid for oid in ids if oid not in waits]
    if missing:
        clocks = _purged_alarm_throttles(cur, tenant_id, missing)
        for oid, (previous_at, reversal) in zip(ids[:-1], history, strict=True):
            if oid in clocks and not (clocks[oid] == reversal <= quarantined_at):
                raise ValueError("wrong alarm reversal")
            quarantined_at = previous_at
        if ids[-1] in clocks:
            if clocks[ids[-1]] > quarantined_at:
                raise ValueError("alarm predates its own enqueue")
            waits[ids[-1]] = clocks[ids[-1]]
    if len(set(waits.values())) != 1:
        raise ValueError("inconsistent alarm clocks")
    return waits[ids[-1]]


def _restore_quarantined_alarm(conn, *, tenant_id: str, quarantine_id: str,
                               staging_row: dict, quarantined_at: datetime) -> dict:
    """Only the urgent, receipt-anchored web entry already held by the CAS."""
    from packages.spine import appeal

    refused = f"quarantined row {quarantine_id!r} is not a queued report"
    channel = "member_web"
    # Accept exactly the envelope written by the drain and the payload
    # written by the web door for an anchored alarm. In particular, never
    # turn a missing anchor, a reservation or an opaque field into authority.
    if (type(staging_row) is not dict
            or staging_row.keys() != {"source", "overflow_id", "payload"}
            or staging_row["source"] != INTAKE_SOURCE
            or type(staging_row["payload"]) is not dict):
        raise ValueError(refused)
    payload = dict(staging_row["payload"])
    payload.pop(_ALARM_RECOVERY, None)  # validated separately below on a retry
    said = payload.get("appeal")
    provenance = payload.get("provenance")
    if (payload.keys() != {"source_channel", "reporter_ref",
                           "verification_tier", "content_text",
                           "provenance", "occurred_at", "appeal"}
            or payload["source_channel"] != channel
            or payload["verification_tier"] != "unverified"
            or payload["reporter_ref"] is not None
            or payload["occurred_at"] is not None
            or type(said) is not dict
            or said.keys() != {"report_id", "where", "when"}
            or said["where"] is not None or said["when"] is not None
            or type(provenance) is not dict
            or provenance.keys() != {"source", "chain", "time"}
            or provenance["source"] != channel or provenance["chain"] != "direct"
            or type(provenance["time"]) is not str):
        raise ValueError(refused)

    words = payload["content_text"]
    try:
        locator = _require_canonical_uuid(
            staging_row["overflow_id"], field="overflow_id")
        report_id = _require_canonical_uuid(said["report_id"], field="report_id")
        _validate(source_channel=payload["source_channel"],
                  verification_tier=payload["verification_tier"],
                  content_text=words, provenance=provenance)
        appeal._validate_storable_text(words, field="words")
        # Never substitute the time of a second enqueue for the original.
        _normalize_aware_utc(provenance["time"], field="provenance.time",
                             allow_str=True)
    except ValueError:
        raise ValueError(refused) from None
    if (locator != staging_row["overflow_id"] or report_id != said["report_id"]
            or not appeal.tripwire_hit(words)
            or priority_of(words, source_channel=channel) != "tripwire_lexicon"):
        raise ValueError(refused)

    with conn.cursor() as cur:
        copies, history = _signed_alarm_copies(cur, tenant_id, staging_row["payload"])
        try:
            enqueued_at = _alarm_enqueue(
                cur, tenant_id, [locator, *copies.values()], quarantined_at, history)
        except ValueError:
            raise ValueError(refused) from None
    try:
        result = appeal._submit_capped_appeal(
            conn, tenant_id=tenant_id, by=None, words=words,
            provenance=provenance, where=None, when=None, report_id=report_id,
            recovery=(quarantine_id, locator, enqueued_at))
    except appeal.NotYours:
        raise ValueError(refused) from None
    if result["disposition"] == "queued":
        return {"disposition": "overflowed", "overflow_id": result["overflow_id"]}

    # 0102 pairs this reversal with the report and card born in this act.
    # A collapse can return a PREVIOUS emergency. Engaging the original
    # card can also succeed without minting a report. Roll either back,
    # leaving the quarantine row open for a decision on the reversal.
    emergency = result.get("emergency")
    if result["collapsed"] or not emergency:
        raise ValueError(refused)
    with conn.cursor() as cur:
        _scrub_alarm_copies(cur, tenant_id, {quarantine_id: locator, **copies})
    return {"disposition": "admitted", "card_id": emergency["card_id"],
            "report_id": emergency["report_id"]}


def _readmit_origin_time(conn, tenant_id: str, locator: object, quarantined_at: datetime) -> datetime:
    """Use the finished queue row while retention still preserves its original clock."""
    try:
        overflow_id = _require_canonical_uuid(locator, field="overflow_id")
    except ValueError:
        return quarantined_at

    with conn.cursor() as cur:
        cur.execute(
            "SELECT enqueued_at FROM spine.intake_overflow "
            "WHERE tenant_id = %s AND overflow_id = %s AND drained_at IS NOT NULL",
            (tenant_id, overflow_id))
        row = cur.fetchone()
    return row[0] if row else quarantined_at


def readmit_quarantined(conn, *, tenant_id: str, quarantine_id: str,
                        operator_ref: str, reason: str) -> dict:
    """**A NAMED HUMAN PUTS A DESTROYED REPORT BACK** (founder ruling C4-3,
    the fourth council 2026-08-14: *"the quarantine gets a read surface +
    human re-admit — behind require_operator; re-entry respects the cap +
    the received_at law; the person UNTOUCHED"*).

    Everything above this line is the machine destroying things it could not
    process, which is the right behaviour and stays. This is the only act in
    this module a HUMAN performs, and it exists because `0100` measured what
    that behaviour costs when the machine is WRONG: a member's emergency SMS
    was dead-lettered under *"queue row names no usable source_channel"*, a
    reason false about it, and nothing in the repo could see it happen.

    An appeal marker always excludes report intake. A retained urgent
    receipt challenge returns through the web appeal writer. Admission
    requires a new linked emergency report for the reversal. A full
    window restores the original wait on a new queue row instead.

    Report payloads go back through `submit_report` with the usual checks.

      * **THE CAP DECIDES AGAIN.** A re-admitted report is `admitted` only if
        the window has room; otherwise it comes back `overflowed` and waits
        its turn in the law's own order. It gets the place any arrival of
        its lane gets (`has_room`), so it does not jump the queue and it
        does not get a private lane. The caller is told WHICH, because "put
        back in the queue" and "landed on the desk" are two different facts
        and a surface that conflated them would be the presumed-vs-confirmed
        falsehood wearing a recovery.
      * **`received_at` IS NOT BACKDATED, and it is not backdated by DOING
        NOTHING — which is the only way this law can be kept.** The column is
        `NOT NULL DEFAULT now()` (0004:79) and `intake_report` deliberately
        never writes it: *"that column is what §5.0 step 4's rate limiter
        counts to measure DESK LOAD. Backdating it removed drained reports
        from the window, which reopened the door at full rate."* So a
        re-admitted report's `received_at` means exactly what it means for
        every other report — **the moment work reached the desk** — and this
        act has no parameter that could say otherwise.
      * **THE LEXICON DECIDES AGAIN.** `submit_report` recomputes the lane
        with `priority_of` and `intake_report` then FLOORS IT UPWARD against
        a fresh ~~tripwire check~~ check of the hold — the tripwire, or on
        a text a reserved word (2026-10-01, door 4784's A8; ruling 127).
        A report the lexicon did not understand when it was queued comes
        back in the emergency lane if it understands it now — which is the
        direction that matters, since the lexicon only grows.
      * **AND THE VALIDATION DECIDES AGAIN**, which is why a payload that
        cannot land NEVER gets marked reconciled: `_validate` raises, the
        whole transaction rolls back, and the row stays open and visible.
        The one thing worse than a destroyed report is a destroyed report
        marked handled.

    For reports, a supplied provenance time survives. When it is absent,
    the quarantine envelope's overflow ID identifies the original queue row.
    A finished row in this tenant supplies its enqueue time. Both database
    timestamps record transaction starts, so overlapping writers can put the
    quarantine timestamp first. An unusable locator or a removed row leaves
    the quarantine creation time as the available receipt.

    **AND SINCE C5-7 THE REVERSAL IS IN THE SEALED CHAIN, NOT ONLY ON THE
    ROW** (the fifth council, 2026-08-14: *"a named human's reversal of the
    machine's destruction belongs in the sealed chain, not only on the
    row"*). Until this ruling the chain showed exactly one event for a
    re-admission — `report.received`, whose actor is the REPORTER — so a
    record the machine had destroyed and a human had overruled was
    indistinguishable from an ordinary arrival, and the operator's judgment
    lived only on `reconciled_by`, a column on a mutable table that no
    verifier reads. 0102 mints `quarantine.readmitted` and this act stages
    it in the SAME transaction as the CAS and the re-entry, card-scoped
    against the card the re-entry mints, actor = the witnessed human.

    **IT SEALS WHEN THE RE-ENTRY LANDS, AND THE LIMIT IS DECLARED RATHER
    THAN HIDDEN.** An `overflowed` re-entry mints no card, `quarantine` is
    not one of 0002's four card-free namespaces, and a card-free seal would
    be refused at the fold and quarantined — the re-admission's own record
    destroyed by the machinery it records. That branch keeps the row's
    account (0101) and nothing more; 0102's header carries the two rulings
    that could close it, neither of which this act invents.

    **THE PERSON IS UNTOUCHED.** Nothing here writes to them, tells them, or
    reads them for any purpose but the lane. What a person is told about a
    report that was destroyed and then restored — after the surface already
    told them it was received — is the T1 question the founder reserved, and
    this act does not answer it in either direction. **The seal is held to
    the same line:** it carries the operator's handle, their reason, the
    machine's reason and the ids — never the reporter's contact and never
    their words (§5.7's envelope law: person-data by ref only).

    **AND THE QUARANTINE COPY IS CUT WHEN THE REPORT EXISTS** (ruling 174,
    #517): on `admitted`, the same transaction that makes her report cuts
    `staging_row` to `source`, `overflow_id` and the payload's
    `source_channel`, so her words and contact live only in the report. On
    `overflowed` no report exists yet and the copy stays whole. A recovered
    challenge cuts it when the drain makes its emergency report. Ordinary
    report recovery at the drain remains a later slice.

    **THE CAS IS `reconciled_at IS NULL`** — 0002's own column, unwritten by
    anything until this act, and the same predicate `console/
    quarantine_read.py`'s `_OPEN` stands on. A second re-admission therefore
    moves NOTHING and lands NOTHING: `ValueError` naming who reopened it and
    when, so the second operator learns a colleague already did it instead of
    minting a DUPLICATE report from one person's one report (the
    `record_approval` re-sign lesson, with a person's words at stake). A row
    this tenant cannot see — absent, cross-campus, RLS-hidden — is
    `LookupError`, a DIFFERENT fact, so the acting route can answer its flat
    404 and never leak "exists but already handled" for an id this seat has
    no business knowing about.

    **ONLY INTAKE ROWS.** `store/fold.py` quarantines an UNFOLDABLE
    STAGED EVENT — `{staging_id, card_id, literal, payload}`, no `source`
    key — which is not a report and never was. Pushing one through intake
    would FABRICATE a report out of an event, so it is refused with a
    `ValueError` that says which shape it found. Those rows are still on the
    read (they are equally invisible today and equally a human's problem);
    re-staging one is a different act nobody has ruled.

    **AUTOCOMMIT IS REQUIRED, AND IT IS REFUSED RATHER THAN ASSUMED**
    (`resolve_restore_reach_task`'s own posture, ARC-β door P2-1). On an
    autocommit connection `conn.transaction()` opens a REAL transaction, so
    the CAS and the landing commit together or not at all. Inside a
    caller-owned transaction they collapse to savepoints under someone
    else's commit, and the row could be marked reconciled by a transaction
    that never lands the report.

    Returns: `quarantine_id`, `disposition` (`admitted` or `overflowed` —
    for the report or linked emergency), `readmitted_by`,
    `readmitted_at`, plus whichever of `card_id`/`report_id`/`overflow_id`
    the disposition earned.
    """
    tenant_id = _require_canonical_uuid(tenant_id, field="tenant_id")
    if not conn.autocommit:
        raise ValueError(
            "readmit_quarantined requires an AUTOCOMMIT connection: inside a "
            "caller-owned transaction the CAS and the re-entry collapse to "
            "savepoints under somebody else's commit, and a rollback there "
            "would leave a quarantine row marked reconciled by a report that "
            "never landed")
    with conn.transaction():
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            quarantine_id = _require_canonical_uuid(
                quarantine_id, field="quarantine_id"
            )
            require_visible_single_line(
                operator_ref,
                field="operator_ref",
                empty_message=(
                    "a destroyed report is put back by a NAMED human — a payload that "
                    "re-enters intake on nobody's authority is the machine quietly "
                    "undoing its own destruction with no one accountable for the "
                    "judgment"
                ),
            )
            require_visible_single_line(
                reason,
                field="reason",
                empty_message=(
                    "re-admitting carries its reason: why the recorded reason was "
                    "wrong about this payload, or why the defect behind it is cured. "
                    "A report put back with no account is a judgment nobody can "
                    "review"
                ),
            )
            # THE CAS. The three columns move TOGETHER — 0101's
            # `staging_quarantine_reconciled_together` refuses any other
            # shape, so this statement is the only spelling the schema
            # admits.
            cur.execute(
                "UPDATE spine.staging_quarantine SET reconciled_at = now(), "
                "reconciled_by = %s, reconciled_reason = %s "
                "WHERE tenant_id = %s AND quarantine_id = %s "
                "  AND reconciled_at IS NULL "
                # `reason` rides the SAME RETURNING as the CAS (C5-7): the
                # machine's own recorded sentence goes into the seal, and
                # reading it in a second statement would let the row it
                # describes and the row the seal quotes drift apart.
                "RETURNING staging_row, created_at, reconciled_at, reason",
                (operator_ref.strip(), reason.strip(), tenant_id,
                 quarantine_id))
            row = cur.fetchone()
            if row is None:
                cur.execute(
                    "SELECT reconciled_at, reconciled_by FROM "
                    "spine.staging_quarantine "
                    "WHERE tenant_id = %s AND quarantine_id = %s",
                    (tenant_id, quarantine_id))
                got = cur.fetchone()
                if got is None:
                    raise LookupError(
                        f"no quarantined row {quarantine_id!r} is readable in "
                        "this tenant")
                reconciled_by_label = (
                    repr(got[1]) if type(got[1]) is str else "<unknown>"
                )
                raise ValueError(
                    f"quarantined row {quarantine_id!r} was already "
                    f"re-admitted at {got[0].isoformat()} by {reconciled_by_label} — a "
                    "second re-admission would mint a DUPLICATE report from "
                    "one person's one report, which is the harm this queue "
                    "exists to end, doubled")
            (staging_row, quarantined_at, reconciled_at,
             destroyed_reason) = row
        row_ = staging_row if isinstance(staging_row, dict) else {}
        if row_.get("source") != INTAKE_SOURCE:
            # Refused INSIDE the transaction, so the CAS above rolls back and
            # the row stays open. A fold-shaped row is not a report; naming
            # the shape without echoing untrusted `staging_row['source']`
            # prevents PII / HostileRepr reflection (#3716).
            raise ValueError(
                f"quarantined row {quarantine_id!r} is not a queued report "
                f"(its staging_row source is not {INTAKE_SOURCE!r}) — it is an "
                "unfoldable staged EVENT, and pushing it through intake would "
                "fabricate a report out of something that never was one")
        payload = row_.get("payload")
        if not isinstance(payload, dict):
            raise ValueError(
                f"quarantined row {quarantine_id!r} carries no payload object "
                "to re-admit — the envelope is a shape this repo did not "
                "write, and guessing a report out of it is exactly the "
                "invention this act refuses")
        if "appeal" in payload or _ALARM_RECOVERY in payload:
            out = _restore_quarantined_alarm(
                conn, tenant_id=tenant_id, quarantine_id=quarantine_id,
                staging_row=row_, quarantined_at=quarantined_at)
        else:
            # Carry the original receipt when available. Keep the envelope's
            # provenance unchanged if the re-entry rolls back.
            provenance = payload.get("provenance")
            if isinstance(provenance, dict):
                provenance = dict(provenance)
                if provenance.get("time") is None:
                    origin = _readmit_origin_time(conn, tenant_id, row_.get("overflow_id"), quarantined_at)
                    provenance["time"] = origin.isoformat()
            # #485: the report id the row reserved when it was queued, so the
            # re-admitted report is the one her reference names. A value that
            # is not an id is refused like the shapes above, and the row stays
            # open.
            reserved = payload.get("queued_report_id")
            if reserved is not None:
                try:
                    reserved = _require_canonical_uuid(
                        reserved, field="queued_report_id"
                    )
                except ValueError:
                    raise ValueError(
                        f"quarantined row {quarantine_id!r} names a reserved "
                        "report id that is not an id, so it cannot be filed "
                        "under the id it was given") from None
            out = submit_report(
                conn, tenant_id=tenant_id,
                source_channel=payload.get("source_channel"),
                reporter_ref=payload.get("reporter_ref"),
                verification_tier=payload.get("verification_tier"),
                content_text=payload.get("content_text"),
                provenance=provenance,
                occurred_at=payload.get("occurred_at"), report_id=reserved)
        # ── RULING 174 · THE COPY IS CUT ONCE THE REPORT EXISTS (#517) ───
        # Ruling 160's principle one table over: the row is kept and
        # marked, and her words and contact leave it in the transaction
        # that made her report, so they live only in the report's own
        # home. What stays is an allowlist: `source` and `overflow_id`
        # (the readers' join) and the payload's `source_channel`.
        # It runs before the seal, so a failing seal is seen to undo it.
        # An `overflowed` re-entry made no report, so its copy is the only
        # recoverable one and stays whole until admission. Challenges use
        # _scrub_alarm_copies at immediate admission or at the later drain.
        if out.get("disposition") == "admitted" and "appeal" not in payload:
            with conn.cursor() as cur:
                cur.execute(
                    "UPDATE spine.staging_quarantine SET staging_row = "
                    "jsonb_build_object("
                    "'source', staging_row->'source', "
                    "'overflow_id', staging_row->'overflow_id', "
                    "'payload', jsonb_build_object('source_channel', "
                    "staging_row->'payload'->'source_channel')) "
                    "WHERE tenant_id = %s AND quarantine_id = %s",
                    (tenant_id, quarantine_id))
        # ── C5-7 · THE REVERSAL ENTERS THE CHAIN ─────────────────────────
        # Staged INSIDE the same transaction as the CAS and the re-entry, so
        # the row's reconciliation, the report's arrival and the record of
        # WHO overruled the machine land together or not at all (§5.7's
        # atomicity law; `resolve_restore_reach_task`'s own shape).
        #
        # THE CARD IS THE ONE THE RE-ENTRY MINTED, read from the act's own
        # answer rather than looked up: `quarantine` is not one of 0002's
        # four system-scoped namespaces, so `card_scope` requires a card,
        # and this is the same card `report.received` sealed against one
        # frame ago. The reversal and the arrival stand on one chain.
        #
        # **AND IT SEALS ONLY WHEN THE RE-ENTRY LANDED — declared, not
        # discovered.** `submit_report` answers `overflowed` when the cap has
        # no room (C4-3's law: a re-admitted report does not jump the queue),
        # and that branch mints NO CARD — the card is born later, in whichever
        # drain lands the row. Sealing card-free would be refused by
        # `card_scope` at the fold and QUARANTINED: a dead-letter row about a
        # dead-letter row, the re-admission's own record destroyed by the
        # machinery it was recording. So that branch stays on the row (0101)
        # exactly as before, and 0102's header flags the two rulings that
        # could close it. Nothing here invents either.
        card_id = out.get("card_id")
        if card_id:
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.event_staging (tenant_id, card_id, "
                    "literal, payload) "
                    "VALUES (%s,%s,'quarantine.readmitted',%s)",
                    (tenant_id, card_id, json.dumps({
                        "quarantine_id": str(quarantine_id),
                        "quarantined_at": quarantined_at.isoformat(),
                        # THE MACHINE'S OWN RECORDED SENTENCE, carried
                        # through unchanged (0095's move): the chain holds
                        # what the machine CLAIMED beside the human's
                        # overruling of it, and the P1's whole shape was a
                        # reason FALSE about the payload it filed.
                        "reason": destroyed_reason,
                        "readmitted_by": operator_ref.strip(),
                        "readmitted_reason": reason.strip(),
                        "report_id": out.get("report_id"),
                        # A HUMAN, and the handle the session witnessed —
                        # never `system_job`, and never the REPORTER, who is
                        # `report.received`'s actor one row over. That
                        # difference is the whole point of the word.
                        "_actor": {"type": "human",
                                   "ref": operator_ref.strip()},
                    }, allow_nan=False)))
    return {"quarantine_id": str(quarantine_id),
            "readmitted_by": operator_ref.strip(),
            "readmitted_at": reconciled_at.isoformat(), **out}


def overflow_age_seconds(conn, *, tenant_id: str):
    """Age of the OLDEST still-queued submission, or None if empty.

    W14-2: the quiet-veto clock regime starts at card birth, so the
    pre-card queue needs its own age floor. The ALARM threshold is a
    founder-ratified Registry value and the page would ride the pager
    wire that exists since 2026-08-28 (the page lane — whose quarantine
    arm reads spine.staging_quarantine directly; this alarm is not among
    its ruled triggers); making the age observable is the half that can
    be honest without his number.
    """
    tenant_id = _require_canonical_uuid(tenant_id, field="tenant_id")
    with _read_snapshot(conn):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            cur.execute(
                "SELECT EXTRACT(EPOCH FROM now() - min(enqueued_at)) "
                "FROM spine.intake_overflow "
                # a done row is not waiting (ruling 160; `ACTIVE`)
                "WHERE tenant_id = %s AND " + ACTIVE, (tenant_id,))
            val = cur.fetchone()[0]
    return float(val) if val is not None else None
