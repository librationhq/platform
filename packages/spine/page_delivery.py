"""PAGE DELIVERY (PG-1, PG-2) — page the primary, backup, then require a manual path.

`paging.py` records a page: a row, a `page.sent` seal and an ack clock,
on the seam, and sends nothing. This module is the delivering half. On
every worker beat, an unacknowledged page row of a FICTIONAL campus
that has a current on-call roster (`spine.oncall_roster`, set through
`PUT /api/console/oncall/roster`) is delivered to the roster's primary
seat before escalation over the SMS seam (`notify/sms.py`'s shape: a `wire` attribute and
`send(*, endpoint, body, client_ref)`), and every attempt is sealed as
`page.delivery_attempted`. A campus that is not fictional, or has no
roster, or has no SMS seam, gets nothing and is told why in the beat.
While a send freeze stands nothing is delivered either
(THE SEND FREEZE, below).

THE HONESTY CEILING (ruling 302): an `accepted` outcome means the wire
took the message, not that anyone was told. Every wire in this
repository is a fake (A9), and the seal carries the adapter's declared
`wire` name (ruling 71), so a fake never seals a provider's name.

THE CRASH CONTRACT (intent, act, fenced result, unknown):
  1. `beat` refuses unless the connection is autocommit and idle: inside
     a caller's transaction, a commit before the send would be a
     savepoint, not durable.
  2. INTENT: one INSERT writes the attempt as `submitting` with a fresh
     lease, in its own transaction, before any send, once that transaction
     has locked the page row and read both freeze switches open. Escalation,
     expiry and manual recording take that same page lock first, then any
     phase-row lock, so an intent and a phase change have one admission
     order. Its WHERE carries
     `acked_at IS NULL`, and ON CONFLICT on the one-try unique means only
     the inserter sends: two workers beating at once send once.
  3. ACT: after that commit, the request is written on the wire that was
     opened, writing nothing, BEFORE the intent (`_attempt`; #502 slice 2),
     with the attempt's `client_ref`. A wire that could not be opened (the
     provider unreachable) writes no intent at all: the page stays owed.
  4. RESULT: one fenced UPDATE (state `submitting` and the same lease
     token) moves the attempt to `accepted` (a returned ref), `refused`
     (`SendRefused`) or `unknown` (`SendAmbiguous`), and stages the seal
     in the same transaction, only if a row moved.
  5. DECLARED UNKNOWN: at the start of each pass, a `submitting` attempt
     whose lease ran out on the database clock becomes `unknown` by the
     same kind of fenced UPDATE, sealed. A late result for it then moves
     no row and seals nothing. Any exception out of `send` other than
     the two above (a crash, a bug) leaves the attempt `submitting`, and
     this step recovers it on a later pass. The organ names such an
     exception by its type only, never its text (a carrier's text can
     carry the endpoint).
  6. ONE RE-SEND: a page whose try 1 is `unknown` gets try 2, with try
     1's attempt id as its `client_ref`, the same roster revision and
     slot. A try 2 outcome of `unknown` is final; `refused` is never
     re-sent. The bound is the schema's (`try_no IN (1, 2)`). A freeze
     holds a try 2 as it holds a first try.
  7. At most one send per page and person per pass: a page whose try 1
     went `unknown` in this pass gets its try 2 on a later pass.

ONE FINDING PER ROUND (#946; the founder's answer R4 A of 2 December 2026,
"A: Bound per round", with the addition he kept). A `Judgment` is made once
per worker beat (`worker.beat`, inside the page organ) and handed to each of
the beat's calls of `beat`; a direct call of `beat` or `deliver_due` makes
its own. Every try of the three loops goes through `_attempt`, which asks it
before the wire is opened. A try trips it when its WIRE TIME (the time inside
`opened`, plus the time inside the open send's `send()`, on the judgment's
clock; never the database work between or after them) reaches `WIRE_BOUND`
and it got neither a yes nor a no: "not attempted" at the open; ambiguous at
the send, whatever its reason; a refusal that is not a definite refusal for
one recipient (`provider.SendRefused.for_one_recipient`, read from what
`opened` or `send()` raised); or an open closed unwritten (answered, frozen,
another worker's try). A returned ref, and a definite refusal for one
recipient, never trip, however slow; nor does a try faster than the bound.
Once tripped, or once the stop it was handed says so before an open, no page
opens for the rest of the beat: each gets no row and is counted
`not_attempted`, and stays owed for the next beat. Escalation and expiry run
first, as before, and a try whose open returned is never cut (DD-020). A
provider that answers slowly is never bounded here, and any other exception
from the wire is still the organ's error.
This is at-least-once on purpose: a duplicate page costs a second buzz, a
missed page costs a person. The duplicate is disclosed by `try_no: 2`.

WHAT IS DELIVERED: an unanswered page without a try 1 and without an
escalation row goes to the primary of the current roster, any
`subject_kind`, any age. An escalated backup phase uses the revision bound
at escalation. WINDOW-BLIND: the hour was decided when the page row was written
(paging.py's arms, 0127's handoff pass), so delivery never re-asks it.

WHO MAY BE TEXTED is asked of every text, first or second, to the person on
call or the backup, when the lists are read and again at the intent, under the
page's lock (#502, 26 November 2026):
  a. nobody answered the page, and it may still be tried (`_OWED_SQL`). A page
     whose time ran out before anybody was tried, and an emergency's page once
     its time ran out, only while what it is about still stands (`_stands_sql`;
     where that cannot be seen, a bound backup's text leaves as it always did).
     A page `waiting_alarm` wrote without its card, only while its notice waits.
     Every other page as before, whatever has come of its matter. The backup is
     bound by the same question;
  b. one telephone takes at most one text about a page before its time runs
     out and at most one after it (`_free_sql`). So who was silent on call is
     rung again if they are the backup by now, or answer the same telephone:
     nobody has answered, and a second ring is the safe side. A bound backup who
     is on call by now under another number is texted on both: the bound one may
     be the wrong one that was corrected since. A try without an answer keeps
     its one second try, at the number the first one went to. About an EMERGENCY
     no FIRST text goes to a number that the roster of now has replaced
     (`_replaced_sql`): it may be a stranger's. And no text about any page,
     first or second, goes to a number that the roster of now gives only to
     people who may not be told of it (`_rings_sql`): a telephone that belongs
     to the post is theirs since the change of duty. That rule names nobody else
     instead; the page's clock and the manual path run on, and the text leaves
     once that number is given to somebody who may be told, however late, but to
     anybody else than the person it was meant for only while the matter stands.
     The second text to the person on call keeps its own end (`_AGAIN_SQL`);
  c. a page has one first try to the person on call, whoever that is, and one
     to the backup (0134). A LATE page (`_LATE_SQL`) was held until its time ran
     out, so that no person on call was tried: by a freeze, by a wire that could
     not be opened, or by somebody holding the card of a page that
     `waiting_alarm` wrote without it (`CardHeld`: no text while the card is
     held). It goes to whoever is on call now, beside the bound backup, and also
     when that backup may not be told. Once somebody on call was tried, a change
     of duty brings no new text.
     About an emergency nobody was texted about yet the roster of now decides:
     the bound backup counts only if it still names them at that number and they
     may be told (`_NOBODY_BOUND_SQL`).
The phase and the manual path stay as they are. With no backup bound
(`_NOBODY_BOUND_SQL`), a late page gets its one first try only while it is seen
to stand, by the rule of every first try; else it stays listed. What a late page
raises is raised at the end of the pass, so it stops no other page.

THE LATE ROUND comes after all other tries, in the last of a beat's two passes:
a text that hangs ends the beat's page tries, so in its natural place one of
these would hold back the first text of a new emergency. Its order: first the
emergencies, the oldest first, those to the backup bound after a silence
(re-send included; the manual path is already asked for) and the late pages;
then the late pages of other kinds; then every try (re-send, backup, first) of
a page of `waiting_alarm`, which ring most when the provider hangs. Of the
late pages, `LATE_TEXTS` texts in all, a bound backup's not counted. Before the
places come the numbers that work (`_next_turn`): one whose last text got no
answer or was refused goes behind every text to the others for
`FAILED_NUMBER_WAITS`, whatever each is about, and of two such in one place the
one that failed first goes first: so a number that hangs, or is refused slowly,
costs the others one beat in that time, and two that hang take turns. An
emergency keeps its place in front while nobody was told of it, and gives it up
for `EMERGENCY_WAITS` alone once somebody was. One that nobody was told of and
that has a single text left goes by age although its number was refused: it has
nobody else to wait for. Each of these costs the others one beat if the refusal
comes again, slowly and with no reason given. A number that gave no answer still
waits, for it would cost that each time. Inside each place then
one text for each page nobody was told of, by age, the person on call
before the backup; then the person on call of the pages somebody was told of;
then the backups. Somebody was told once the service took a text about the page,
answered or not: so a page its person on call was silent about waits with its
backup behind those nobody has heard of. It is one round
for all: it opens no text after `LATE_ROUND_SECONDS`, and it ends at a
wire that cannot be opened and at a freeze, which the next one would meet too.
The rest is counted and stays owed. After a beat that did not end it begins at
the end of the first pass, for the alarm's pages alone: a worker that dies in
every beat never reaches the last pass. The report's `late_seconds` is the time
it took in both, which `worker.run_forever` takes out of its pause, and
`late_first_pass` is what of it passed before the dispatch; an error raised at
the end of the pass brings the report along, unless it ends the worker's beat.

THE SEND FREEZE: a page is a send, so either switch stops it. `_attempt`,
the one function that calls the wire, reads `notify/freeze.py`'s
`send_frozen` before it writes the intent, in the intent's transaction: no
platform row reads frozen, no campus row reads open. Under a freeze it
writes no attempt row, calls no wire and counts the page. The pass reads
the switches once more at its head, so a hold is named even with nothing
due: the pass's result gains `frozen` (`platform`, or `campus`; `platform`
when both) and `held`, a count. A freeze leaves the page row, its
`page.sent` seal, its ack clock and its stale seal as they were, and it
stops no record: a result still settles and a lapsed lease is still
declared (steps 4 and 5). The read is per page: a switch thrown once a page
has passed its read does not recall that one send, and the next page holds
(`notify/send.py`'s `_move` states the same boundary for the current
person). A lift sends nothing itself; the next pass is the delivery
opportunity for held pages, with an unanswered page still checked at the
intent. The backup deadline uses the reversible DRAFT below. Two questions
are not decided here: whether a page should ride a freeze once a real wire
exists, and who is woken while sends are stopped, and over what channel.

PG-2 reads the stale seal, binds the newest roster's backup revision,
and records a backup or manual-required phase. Backup tries use the same
freeze-aware one-try arbiter. A witnessed operator may record the campus
manual path once. The record is a human claim, never proof of contact.
Without an SMS seam, deadlines and phases still advance with honest counts.
The DRAFT keeps the original backup deadline and manual obligation, while a
still-owed bound backup first try or eligible unknown retry survives manual
phase until page ACK. A manual claim is not ACK. This is not a founder policy
choice or READY decision. An unanswered emergency-handoff page asks for both
in one moment: the backup is bound and the manual path is already required.
The short page lock ends when the intent commits. A send admitted before a
phase change can physically finish after it; the same boundary already
applies to an acknowledgement between intent and wire.

WHAT THIS DOES NOT DO: page by subject; show delivery on the dispatch list
(the dispatch read is another owner's); acknowledge by text or by link;
page an assignee directly; wake anyone while a freeze
stands (not decided here, above).

ponytail: the first beat after a roster is set, no freeze standing, delivers
every older unanswered page at once (a burst); cap per pass if a campus ever
needs it.
ponytail: the first pass after a lift may burst with held pages, including
bound backups still owed after their manual deadline under this DRAFT; of the
other texts about late pages `LATE_TEXTS` go in a beat.
ponytail: a page answered between the intent and the send is still sent;
the seal stays true (an attempt was made). Re-read `acked_at` before the
send if the second buzz ever matters.
ponytail: nothing here re-sends a refusal.
ponytail (#502): the wire is opened before the freeze is read, so under a
freeze each owed page costs one connection closed with nothing written.
"""
from __future__ import annotations

import collections
import contextlib
import contextvars
import functools
import json
import math
import re
import time
import uuid
from datetime import timedelta
from unittest.mock import Base as _MockBase

import psycopg
from psycopg import IsolationLevel as _PgIsolationLevel
from psycopg.pq import TransactionStatus as _PgTransactionStatus

from packages.spine import waiting_alarm
from packages.spine.appeal import _NON_CONTESTED_ACTS
from packages.spine.escalation import APPEAL_KIND, sealed_appeal_answer_sql
from packages.spine.notify.freeze import send_frozen
from packages.spine.notify.provider import (SendAmbiguous, SendNotAttempted,
                                            SendRefused, opened)
from packages.spine.notify.twilio_shape import DEADLINE_FLOOR, SMS_TOTAL_SECONDS
from packages.spine.paging import (
    MANUAL_REQUIRED_CONTACT,
    _appeal_implicated_sql,
    _appeal_seat_eligible_sql,
    _cards_implicate_seat_sql,
    _emergency_card_uuid_sql,
    _non_appeal_seat_eligible_sql,
    _page_implicates_seat_cur,
)
from packages.spine.pii import addresses_a_person
from packages.spine.reasons import (
    has_visible_character,
    require_canonical_uuid,
    require_visible_single_line,
)
from packages.spine.record_requests import (
    UNANSWERED_KIND as RECORD_KIND,
    live_counted_page_counts,
)
from packages.spine.statespec.model import TERMINALS
from packages.spine.tenancy import assert_session_tenant
from packages.spine.work import _about_the_world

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


_MISSING = object()
_ATTR_ERR = object()
_TYPE_DIR = type.__dir__
_SEAT_REF_RE = re.compile(r"^[!-~]{1,64}\Z", re.ASCII)
_SEAT_REF_MAX_DIGITS = 4
_ESCALATE_OUT_KEYS = ("escalated", "manual")
_EXPIRE_OUT_KEYS = ("manual",)
_DELIVER_OUT_KEYS = ("sent", "accepted", "refused", "unknown", "manual")
_OPTIONAL_INT_OUT_KEYS = ("held", "not_attempted")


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


def _get_connection(obj: object) -> object:
    try:
        return obj.connection
    except AttributeError as exc:
        return _classify_attr_error(obj, "connection", exc)
    except Exception:  # noqa: BLE001
        return _ATTR_ERR


def _get_isolation_level(obj: object) -> object:
    try:
        return obj.isolation_level
    except AttributeError as exc:
        return _classify_attr_error(obj, "isolation_level", exc)
    except Exception:  # noqa: BLE001
        return _ATTR_ERR


def _isolation_level_label(level: object) -> str:
    for singleton, label in _ISO_NAMES:
        if level is singleton:
            return label
    return "invalid"


def _check_conn_isolation_level(conn, *, action: str) -> object:
    """Validate `conn.isolation_level` if present (exact `IsolationLevel`
    identity, immune to `@property AttributeError`/stealth descriptors/hostile
    `repr()`). Returns the validated `IsolationLevel` (or `None`/`_MISSING`)."""
    if conn is None:
        return None
    conn_is_mock = _is_mock_obj(conn)
    conn_iso = _get_isolation_level(conn)
    if conn_iso is _ATTR_ERR:
        raise RuntimeError(
            f"{action} refused: connection isolation_level is unavailable"
        )
    if conn_iso is _MISSING or conn_iso is None:
        return conn_iso
    if conn_is_mock and _is_mock_obj(conn_iso):
        return None
    if type(conn_iso) is not _PgIsolationLevel:
        raise RuntimeError(
            f"{action} refused: connection isolation_level is invalid "
            f"({type(conn_iso).__name__})"
        )
    if conn_iso is not _PgIsolationLevel.READ_COMMITTED:
        raise RuntimeError(
            f"{action} requires READ COMMITTED isolation "
            f"(got isolation_level={_isolation_level_label(conn_iso)}) so "
            "concurrent operator deactivation and shield promotion cannot "
            "hide behind a stale snapshot"
        )
    return conn_iso


def _require_read_committed(
    cur,
    *,
    conn=None,
    default_only: bool = False,
    action: str = "page delivery",
) -> None:
    """Enforce READ COMMITTED isolation before page-delivery seat-eligibility
    locking and writes (#3583): verifies client-side `conn.isolation_level`
    (when set) and server-side `SHOW transaction_isolation` (or
    `SHOW default_transaction_isolation` when inspecting an IDLE connection or
    inside `_read_snapshot`'s temporary `REPEATABLE READ, READ ONLY` wrapper)."""
    if conn is None and cur is not None:
        cur_conn = _get_connection(cur)
        if cur_conn is _ATTR_ERR:
            raise RuntimeError(
                f"{action} refused: cursor connection is unavailable"
            )
        if cur_conn is not _MISSING:
            conn = cur_conn
    conn_iso = _check_conn_isolation_level(conn, action=action)
    if default_only and conn_iso is _PgIsolationLevel.READ_COMMITTED:
        return
    is_mock = (
        (conn is not None and _is_mock_obj(conn))
        or (conn is None and cur is not None and _is_mock_obj(cur))
    )
    stmt = (
        "SHOW default_transaction_isolation"
        if default_only
        else "SHOW transaction_isolation"
    )
    cur.execute(stmt)
    row = cur.fetchone()
    if is_mock and (row is None or _is_mock_obj(row)):
        return
    if (type(row) is not tuple and type(row) is not list) or len(row) == 0:
        raise RuntimeError(
            f"{action} refused: active transaction isolation is unavailable"
        )
    isolation = row[0]
    if is_mock and _is_mock_obj(isolation):
        return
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
        raise RuntimeError(
            f"{action} requires READ COMMITTED isolation "
            f"(got {got!r}) so concurrent operator deactivation and shield "
            "promotion cannot hide behind a stale snapshot"
        )


def _check_flag_value(
    val: object,
    *,
    action: str,
    label: str,
    attr: str,
    allow_mock: bool,
) -> None:
    """Fail-closed check on a single-read `closed`/`broken` value (#3585)."""
    if val is _ATTR_ERR:
        raise RuntimeError(f"{action} refused: {label} is unavailable")
    if val is _MISSING or val is False or (type(val) is int and val == 0):
        return
    if allow_mock and _is_mock_obj(val):
        return
    if val is True:
        raise RuntimeError(f"{action} refused: {label} is {attr}")
    raise RuntimeError(f"{action} refused: {label} has invalid {attr} state")


def _tx_status_label(status: object) -> str:
    for singleton, label in _TX_STATUS_NAMES:
        if status is singleton:
            return label
    return "invalid"


@contextlib.contextmanager
def _read_snapshot(conn, *, require_repeatable_intrans: bool = True):
    """Run pre-loop selection queries inside ONE atomic snapshot without
    leaking an uncommitted ``INTRANS`` that would downgrade subsequent
    per-page ``conn.transaction()`` calls into uncommitted savepoints
    (#3291, #3585).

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
      non-psycopg stubs). Single-SELECT write sweeps (``escalate_due``,
      ``expire_backups``) whose inner locked transitions require
      ``READ COMMITTED`` pass ``require_repeatable_intrans=False``.
    - Lightweight offline test doubles (neither ``.info`` nor ``.autocommit``)
      and direct ``unittest.mock.Base`` leaves: yields directly.
    """
    if conn is None:
        raise RuntimeError("page delivery read refused: connection is unavailable")
    conn_is_mock = _is_mock_obj(conn)
    conn_closed = _get_closed(conn)
    _check_flag_value(
        conn_closed,
        action="page delivery read",
        label="connection",
        attr="closed",
        allow_mock=conn_is_mock,
    )
    conn_broken = _get_broken(conn)
    _check_flag_value(
        conn_broken,
        action="page delivery read",
        label="connection",
        attr="broken",
        allow_mock=conn_is_mock,
    )
    autocommit = _get_autocommit(conn)
    if autocommit is _ATTR_ERR:
        raise RuntimeError(
            "page delivery read refused: connection autocommit state is unavailable"
        )
    if autocommit is not _MISSING and type(autocommit) is not bool:
        if not (conn_is_mock and _is_mock_obj(autocommit)):
            raise RuntimeError(
                "page delivery read refused: connection autocommit state is invalid"
            )
    info = _get_info(conn)
    if info is _ATTR_ERR:
        raise RuntimeError(
            "page delivery read refused: connection info is unavailable"
        )
    if info is _MISSING:
        if autocommit is _MISSING:
            yield False
            return
        raise RuntimeError(
            "page delivery read refused: connection info is unavailable"
        )
    if info is None:
        raise RuntimeError(
            "page delivery read refused: connection info is unavailable"
        )
    info_is_mock = conn_is_mock and _is_mock_obj(info)
    tx_status = _get_transaction_status(info)
    if tx_status is _ATTR_ERR:
        raise RuntimeError(
            "page delivery read refused: connection transaction_status is unavailable"
        )
    if info_is_mock and _is_mock_obj(tx_status):
        yield False
        return
    if type(tx_status) is not _PgTransactionStatus:
        raise RuntimeError(
            "page delivery read refused: connection transaction_status is invalid "
            f"({type(tx_status).__name__})"
        )
    if tx_status is _TX_IDLE:
        if type(autocommit) is not bool:
            raise RuntimeError(
                "page delivery read refused: connection autocommit state is invalid"
            )
        tx_fn = _get_transaction(conn)
        cursor_fn = _get_cursor(conn)
        if tx_fn is _ATTR_ERR or cursor_fn is _ATTR_ERR:
            raise RuntimeError(
                "page delivery read refused: connection transaction/cursor is unavailable"
            )
        if not callable(tx_fn) or not callable(cursor_fn):
            raise RuntimeError(
                "page delivery read refused: IDLE connection must provide callable "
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
                    "page delivery read refused: connection cursor is unavailable"
                )
            with cursor_fn() as cur:
                cur.execute("SHOW transaction_isolation")
                row = cur.fetchone()
            if conn_is_mock and (row is None or _is_mock_obj(row)):
                yield False
                return
            if (type(row) is not tuple and type(row) is not list) or len(row) == 0:
                raise RuntimeError(
                    "page delivery read refused: active transaction isolation is "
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
                    "page delivery read refused: active transaction isolation is "
                    f"{got!r} (expected 'repeatable read' or 'serializable')"
                )
        yield False
        return
    raise RuntimeError(
        "page delivery read refused: connection transaction_status is "
        f"{_tx_status_label(tx_status)} (expected IDLE or INTRANS)"
    )


def _is_fatal_world_error(conn, exc: BaseException) -> bool:
    """Return True iff `exc` signals a closed/broken DB connection or fatal
    environment outage (`InterfaceError`, `OSError`, `MemoryError`) (#3471)."""
    if (getattr(conn, "closed", False) is True
            or getattr(conn, "broken", False) is True):
        return True
    return isinstance(exc, (psycopg.InterfaceError, OSError, MemoryError))


def _to_finite_nonneg_float(value) -> float | None:
    """Convert an exact `int`/`float` to a finite non-negative `float`,
    returning `None` on non-exact types (immune to metaclass `__eq__`),
    `OverflowError` (huge exact `int` like `10**400`), non-finite values, or
    negative values (#3471)."""
    t = type(value)
    if t is not int and t is not float:
        return None
    try:
        f = float(value)
    except OverflowError:
        return None
    if not math.isfinite(f) or f < 0.0:
        return None
    return f


def _phase_elapsed(began, ended) -> float:
    """Elapsed seconds for one wire phase, returning `math.nan` (fail-closed)
    on non-exact-number/non-finite/overflowing clock samples or backward clock
    jumps so a negative delta in one phase can never cancel a slow delta in
    another and huge ints never raise `OverflowError` before `_settle()`
    (#3471)."""
    tb = type(began)
    te = type(ended)
    if (tb is not int and tb is not float) or (te is not int and te is not float):
        return math.nan
    try:
        fb = float(began)
        fe = float(ended)
    except OverflowError:
        return math.nan
    if not math.isfinite(fb) or not math.isfinite(fe):
        return math.nan
    delta = fe - fb
    if not math.isfinite(delta) or delta < 0.0:
        return math.nan
    return delta


def _judge_phases(judgment, *deltas, answered: bool) -> None:
    """Validate each wire phase's delta independently before summing and
    reporting to `#946` `Judgment` (#3471)."""
    total = 0.0
    for delta in deltas:
        f = _to_finite_nonneg_float(delta)
        if f is None:
            judgment.judge(math.nan, answered=answered)
            return
        total += f
        if not math.isfinite(total):
            judgment.judge(math.nan, answered=answered)
            return
    judgment.judge(total, answered=answered)

#: PROVISIONAL (ruling 72; exchange/PROVISIONAL_SETTINGS.md, PS-117): the
#: span after which a send with no recorded answer is declared unknown.
#: Borrowed from the send organ's claim lease (notify/send.py:565).
LEASE = timedelta(seconds=60)
#: PROVISIONAL (ruling 72; PS-117): one re-send on unknown. The schema
#: holds the same bound (`try_no IN (1, 2)`), so this is never a third.
TRIES = 2
#: A bound of this module, not a ruled number: how many texts about late pages
#: one beat's late round sends, so that lifting a long freeze does not send
#: hundreds of texts to one telephone at once. Counted: every text about a late
#: page with no backup bound, and the person on call's beside a bound backup.
#: Not counted, as before: a bound backup's own texts, and the alarm's pages.
LATE_TEXTS = 5

# DRAFT (A6): operator words, unseated.
PAGE_BODY = ("Libration page: an urgent item is waiting for you. Sign in to "
             "the console and open the dispatch list to acknowledge it "
             "(ref {page_id}). No details are sent by text.")

# DRAFT (A6): operator words, unseated.
BACKUP_BODY = ("Libration page: you are the named backup, and an urgent "
               "item has gone unanswered. Sign in to the console and open "
               "the dispatch list to acknowledge it (ref {page_id}). No "
               "details are sent by text.")

# DRAFT (A6, #1522 / R12 A): operator words, unseated — shown marked DRAFT on
# fictional campuses until the founder seats them.
RECORD_REQUEST_COUNTED_BODY = (
    "Libration page (DRAFT): {count_phrase} waiting for an answer. Sign in to "
    "the console and open the dispatch list to acknowledge this page "
    "(ref {page_id}). No details are sent by text.")

# DRAFT (A6, #1522 / R12 A): operator words, unseated — shown marked DRAFT on
# fictional campuses until the founder seats them.
RECORD_REQUEST_COUNTED_BACKUP_BODY = (
    "Libration page (DRAFT): you are the named backup, and {count_phrase} "
    "gone unanswered. Sign in to the console and open the dispatch list to "
    "acknowledge this page (ref {page_id}). No details are sent by text.")


def _page_body(*, slot: str, page_id, subject_kind: str | None = None,
               item_count: int | None = None) -> str:
    """Format the SMS body for a page attempt (zero PII: counts and page_id
    ref only, never a requester or question text)."""
    if subject_kind == RECORD_KIND and item_count is not None:
        if slot == "backup":
            phrase = (f"{item_count} question has" if item_count == 1
                      else f"{item_count} questions have")
            return RECORD_REQUEST_COUNTED_BACKUP_BODY.format(
                count_phrase=phrase, page_id=page_id)
        phrase = (f"{item_count} question is" if item_count == 1
                  else f"{item_count} questions are")
        return RECORD_REQUEST_COUNTED_BODY.format(
            count_phrase=phrase, page_id=page_id)
    return (BACKUP_BODY if slot == "backup" else PAGE_BODY).format(
        page_id=page_id)

#: PROVISIONAL (ruling 72; PS-118): the backup's ack clock, a send-policy
#: row read loudly as `paging._ack_minutes` reads the primary's.
BACKUP_ACK = "oncall_backup_ack"

#: ONE FINDING PER ROUND (#946, R4 A): "a page try that spends at least a
#: quarter second inside the provider and gets neither a yes nor a no". The
#: adapter's own deadline floor, so no deadline an adapter can be built with
#: ends a try's wait before it.
WIRE_BOUND = DEADLINE_FLOOR

#: PROVISIONAL (ruling 72; PS-121): the late round (above) opens no further text
#: once it has taken this long: the time one text may hold a beat, the wire's own
#: limit for one call. The rest stay owed for the next beat.
LATE_ROUND_SECONDS = SMS_TOTAL_SECONDS


#: PROVISIONAL (PS-121): a number whose last text got no answer or was refused goes
#: behind the others in THE LATE ROUND for this long. A number that hangs costs the
#: others one beat in each such time; one that is good again waits no longer.
FAILED_NUMBER_WAITS = timedelta(minutes=5)

#: PROVISIONAL (PS-121): with an emergency that somebody was told of it goes behind
#: texts about other pages for this long only: in the next beat, and in the one after
#: only when texts are slow.
EMERGENCY_WAITS = timedelta(minutes=1)


class Judgment:
    """One beat's finding that the provider is down (#946; the module's ONE
    FINDING PER ROUND). `clock` is monotonic seconds (the process's by
    default; `worker.beat` hands in its send budget's clock); `stop` is the
    worker's stop flag, or None. `last_pass` is False while the beat has a
    pass of page delivery still to come; `after_break` is True when the beat
    before it did not end, or there was none; `late_seconds` is the time its
    late round has taken. Kept by nothing past the beat."""

    __slots__ = ("_clock", "_stop", "found", "last_pass", "after_break",
                 "late_seconds")

    def __init__(self, *, clock=time.monotonic, stop=None):
        if not callable(clock):
            raise TypeError(
                f"clock must be callable, got {type(clock).__name__}"
            )
        if stop is not None and not callable(stop):
            raise TypeError(
                f"stop must be None or callable, got {type(stop).__name__}"
            )
        self._clock, self._stop = clock, stop
        self.found = False
        self.last_pass = True
        self.after_break = False
        self.late_seconds = 0.0

    def closed(self) -> bool:
        """Asked before each page opens the wire: a finding, or a stop."""
        return self.found or (self._stop is not None and bool(self._stop()))

    def now(self) -> float:
        return self._clock()

    def judge(self, wire_seconds: float, answered: bool) -> None:
        """One try's wire time, and whether it got a yes or a no (#3582)."""
        if answered is True:
            return
        t = type(wire_seconds)
        if t is int:
            if wire_seconds < 0 or wire_seconds >= WIRE_BOUND:
                self.found = True
            return
        if t is float:
            if (not math.isfinite(wire_seconds)
                    or wire_seconds < 0.0
                    or wire_seconds >= WIRE_BOUND):
                self.found = True
            return
        self.found = True


def _validate_judgment(judgment) -> Judgment:
    """Validate `judgment` up front before any DB write/transaction (#3582)."""
    if judgment is None:
        return Judgment()
    if type(judgment) is not Judgment:
        raise TypeError(
            "judgment must be None or a Judgment, got "
            f"{type(judgment).__name__}"
        )
    clock = getattr(judgment, "_clock", _MISSING)
    stop = getattr(judgment, "_stop", _MISSING)
    found = getattr(judgment, "found", _MISSING)
    if (not callable(clock)
            or (stop is not None and not callable(stop))
            or type(found) is not bool
            or not callable(getattr(judgment, "closed", None))
            or not callable(getattr(judgment, "now", None))
            or not callable(getattr(judgment, "judge", None))):
        raise TypeError("judgment is not an initialized Judgment instance")
    return judgment


def _validate_out(
    out,
    *,
    int_keys: tuple[str, ...],
    require_failed: bool = False,
) -> dict:
    """Validate caller-supplied `out` counter dict before any DB work (#3582)."""
    if out is None:
        return _counts()
    if type(out) is not dict:
        raise TypeError(
            f"out must be None or an exact dict, got {type(out).__name__}"
        )
    for key in int_keys:
        if key not in out:
            raise ValueError(f"out dict missing required counter key {key!r}")
        if type(out[key]) is not int:
            raise TypeError(
                f"out[{key!r}] must be an exact int, got "
                f"{type(out[key]).__name__}"
            )
    for key in _OPTIONAL_INT_OUT_KEYS:
        if key in out and type(out[key]) is not int:
            raise TypeError(
                f"out[{key!r}] must be an exact int, got "
                f"{type(out[key]).__name__}"
            )
    if require_failed or "failed" in out:
        if "failed" not in out:
            raise ValueError("out dict missing required key 'failed'")
        failed = out["failed"]
        if type(failed) is not dict:
            raise TypeError(
                "out['failed'] must be an exact dict, got "
                f"{type(failed).__name__}"
            )
        for fk, fv in failed.items():
            if type(fk) is not str or type(fv) is not int:
                raise TypeError(
                    "out['failed'] entries must map exact str to exact int"
                )
    return out


def _validate_reached_ref(reached_ref: object) -> str:
    """Enforce the roster seat-ref and PII screen (#3586, matching
    `api/oncall_roster.py`) on `reached_ref` strictly before any DB write:
    exact `str`, 1-64 printable non-whitespace ASCII (`^[!-~]{1,64}\\Z`),
    at most 4 ASCII digits, and not addressing a person
    (`pii.addresses_a_person`). Never echoes rejected values."""
    require_visible_single_line(reached_ref, field="reached_ref")
    if _SEAT_REF_RE.fullmatch(reached_ref) is None:
        raise ValueError(
            "reached_ref must be a seat ref of 1-64 printable non-whitespace "
            "ASCII characters"
        )
    if (sum("0" <= ch <= "9" for ch in reached_ref) > _SEAT_REF_MAX_DIGITS
            or addresses_a_person(reached_ref)):
        raise ValueError(
            "reached_ref must name a seat, not an address, a telephone number "
            "or a dialling URI, and may hold at most four digits"
        )
    return reached_ref


def _a_no(exc) -> bool:
    """A refusal that is a "no" (R4 A's addition): declared by the adapter
    that classified it as a definite refusal for one recipient."""
    return exc.for_one_recipient is True


class ManualFallbackRefused(ValueError):
    """The page is not waiting for a manual-path record."""


class ManualFallbackImplicatedRefused(ManualFallbackRefused):
    """The caller is W6-3 implicated on an elevated card for this page."""


class _AppealCardSetChanged(Exception):
    """Internal sentinel when an appeal's linked card set changed before lock."""


_W63_LOCKED_CONTEXT: contextvars.ContextVar[
    tuple[int, str, str] | None
] = contextvars.ContextVar("_W63_LOCKED_CONTEXT", default=None)


@contextlib.contextmanager
def _w63_context_locked(conn, *, tenant_id: str, page_id: str):
    """Bind `(id(conn), tenant_id, page_id)` while the caller's active
    transaction already holds the canonical global acyclic W6-3 lock chain
    (`operators -> operator_roles -> cards -> reports -> appeals`) so
    `record_manual_fallback` skips re-requesting earlier locks in the chain
    (preventing reverse lock-order deadlock `40P01`) while still running
    defense-in-depth W6-3 implication enforcement."""
    token = _W63_LOCKED_CONTEXT.set((id(conn), tenant_id, page_id))
    try:
        yield
    finally:
        _W63_LOCKED_CONTEXT.reset(token)

_ACTOR = {"type": "system_job", "ref": "page_delivery.beat"}
_WIRE_NAME_RE = re.compile(r"[a-z][a-z0-9_]{0,31}", re.ASCII)


def _wire_name(wire) -> str:
    """Validate `wire.wire` as an exact `str` matching 0134's
    `^[a-z][a-z0-9_]{0,31}$` CHECK before any database write or wire
    connection is opened."""
    name = getattr(wire, "wire", None)
    if type(name) is not str or _WIRE_NAME_RE.fullmatch(name) is None:
        raise ValueError(
            "wire.wire must match ^[a-z][a-z0-9_]{0,31}$ (ASCII), "
            f"got {name!r}")
    return name


def _valid_provider_ref(provider_ref) -> bool:
    """True iff `provider_ref` is an exact `str` that PostgreSQL UTF-8 `text`
    accepts (no NUL bytes, no lone UTF-16 surrogates) and carries at least one
    visible character."""
    if type(provider_ref) is not str or "\x00" in provider_ref:
        return False
    try:
        provider_ref.encode("utf-8")
    except UnicodeEncodeError:
        return False
    return has_visible_character(provider_ref)


def _connection(conn) -> None:
    if conn is None:
        raise RuntimeError(
            "page delivery needs an idle autocommit connection: inside a "
            "caller's transaction the intent would not be durable before "
            "the send")
    closed = _get_closed(conn)
    broken = _get_broken(conn)
    autocommit = _get_autocommit(conn)
    info = _get_info(conn)
    status = (
        _get_transaction_status(info)
        if info is not None and info is not _MISSING and info is not _ATTR_ERR
        else _MISSING
    )
    if (closed is not False
            or (broken is not False and broken is not _MISSING)
            or autocommit is not True
            or type(status) is not _PgTransactionStatus
            or status is not _TX_IDLE):
        raise RuntimeError(
            "page delivery needs an idle autocommit connection: inside a "
            "caller's transaction the intent would not be durable before "
            "the send")


def _roster(conn, tenant_id: str):
    """The current roster's primary: (revision, seat_ref, endpoint)."""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT r.revision, r.seat_ref, r.endpoint "
            "FROM spine.oncall_roster r WHERE r.tenant_id = %s "
            "  AND r.slot = 'primary' ORDER BY r.revision DESC LIMIT 1",
            (tenant_id,))
        return cur.fetchone()


def _roster_backup(conn, tenant_id: str, revision: int):
    """The backup row of `revision`: (seat_ref, endpoint) or None."""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT r.seat_ref, r.endpoint "
            "FROM spine.oncall_roster r WHERE r.tenant_id = %s "
            "  AND r.revision = %s AND r.slot = 'backup'",
            (tenant_id, revision))
        return cur.fetchone()


def beat(conn, *, tenant_id: str, wire, now=None, judgment=None) -> dict:
    """The organ: the gates, in order, then one delivery pass. Returns
    counts and names only, never a ref or an endpoint. `judgment` is the
    beat's one `Judgment` (#946), handed on to the pass; None makes one.

    ponytail: `now` is accepted; PG-1 reads only
    the database clock."""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    _connection(conn)
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
    wire_name = _wire_name(wire) if wire is not None else None
    judgment = _validate_judgment(judgment)
    with conn.cursor() as cur:
        _require_read_committed(cur, conn=conn, default_only=True, action="beat")
        cur.execute("SELECT synthetic FROM spine.tenants "
                    "WHERE tenant_id = %s", (tenant_id,))
        row = cur.fetchone()
    if row is None or row[0] is not True:
        return {"enclosure": "not_fictional"}
    if _roster(conn, tenant_id) is None:
        return {"unconfigured": "oncall_roster"}
    out = _counts()
    moved_now: set = set()
    escalate_due(conn, tenant_id=tenant_id, out=out, moved_now=moved_now)
    expire_backups(conn, tenant_id=tenant_id, out=out)
    if wire is None:
        gate = {"unconfigured": "adapter (the SMS seam)"}
        moved = {k: out[k] for k in ("escalated", "manual", "failed")}
        return {**gate, **moved} if any(moved.values()) else gate
    return _deliver_due(conn, tenant_id=tenant_id, wire=wire,
                        wire_name=wire_name, out=out, judgment=judgment,
                        moved_now=moved_now)


#: The counts that tell events (each attempt, each escalation, each error), which two passes of one beat add up.
_EVENTS = ("sent", "accepted", "refused", "unknown", "escalated", "manual", "not_attempted")
#: The words a pass that delivered nothing answers with alone (`beat`'s gates).
_GATES = frozenset({"unconfigured", "enclosure"})


def merge_passes(first: dict, second: dict) -> dict:
    """One beat's two passes of `beat` as one report (#502 slice 2: pages before the dispatch organ, and again
    after the page lane). Events add up: the four outcome counts, `escalated`, `manual`, `not_attempted` and each
    `failed` type. What a pass reads as standing (a gate's word, `frozen`, `held`, a count of pages held) is the
    later pass's, since every page held in the first is still owed in the second; a first pass that answered with
    a gate alone gives way to the second. The shape is `beat`'s own, so a beat reads as it did with one pass."""
    if set(first) <= _GATES:
        return dict(second)
    out = dict(first)
    for key, value in second.items():
        if key == "failed":
            failed = dict(out.get("failed", {}))
            for name, n in value.items():
                failed[name] = failed.get(name, 0) + n
            out["failed"] = failed
        elif key in _EVENTS:
            out[key] = out.get(key, 0) + value
        else:
            out[key] = value
    return out


def _counts() -> dict:
    """The beat's one fixed shape: counts only, never a ref."""
    return {"sent": 0, "accepted": 0, "refused": 0, "unknown": 0,
            "escalated": 0, "manual": 0, "failed": {}}


def _failed(out, exc) -> None:
    # By type, never the text: a database error's text can carry a row.
    name = type(exc).__name__
    out["failed"][name] = out["failed"].get(name, 0) + 1


def _lock_page(cur, tenant_id, page_id):
    """The page-first, per-page admission lock; released before any wire call."""
    cur.execute(
        "SELECT acked_at, stale_sealed_at FROM spine.pages "
        "WHERE tenant_id = %s AND page_id = %s FOR UPDATE",
        (tenant_id, page_id))
    return cur.fetchone()


def _lock_page_w63_context(cur, tenant_id, page_id, *,
                           slot_filter=None) -> str | bool:
    """Acquire canonical global acyclic locks strictly BEFORE `_lock_page`:
    `operators (ORDER BY operator_id ASC FOR SHARE) -> operator_roles (SHARE)
    -> cards (sorted FOR SHARE) -> reports (sorted FOR SHARE) ->
    appeals (FOR SHARE)`.

    Returns the page's own `subject_kind`, or `False` when `page_id` does not
    exist for `tenant_id`. Raises `_AppealCardSetChanged` when an appeal's
    linked card set grows before the `appeals FOR SHARE` lock is acquired so
    the transaction rolls back and re-locks cleanly in global order.

    A page `waiting_alarm` wrote without its card: a text (`slot_filter`) takes
    the card's locks too, or raises `waiting_alarm.CardHeld`. An escalation does
    not: it sends nothing, whom it binds is asked again before every text, list
    and answer, and a card held for good must not keep the page from the manual
    path."""
    cur.execute(
        "SELECT p.subject_kind, p.subject_id, p.card_id, ap.card_id, "
        + _emergency_card_uuid_sql("ap") + " "
        "FROM spine.pages p "
        "LEFT JOIN spine.appeals ap "
        "  ON ap.tenant_id = p.tenant_id "
        "  AND p.subject_kind = %s "
        "  AND ap.appeal_id = p.subject_id "
        "WHERE p.tenant_id = %s AND p.page_id = %s",
        (APPEAL_KIND, tenant_id, page_id),
    )
    meta = cur.fetchone()
    if meta is None:
        return False
    if _is_mock_obj(cur) and _is_mock_obj(meta):
        if slot_filter is not None:
            revision, slot = slot_filter
            cur.execute(
                "SELECT o.operator_id FROM spine.operators o "
                "WHERE o.tenant_id = %(t)s "
                "  AND o.handle IN (SELECT r.seat_ref FROM spine.oncall_roster r "
                "    WHERE r.tenant_id = %(t)s AND r.revision = %(revision)s "
                "      AND r.slot = %(slot)s) "
                "ORDER BY o.operator_id ASC FOR SHARE",
                {"t": tenant_id, "revision": revision, "slot": slot},
            )
        else:
            cur.execute(
                "SELECT o.operator_id FROM spine.operators o "
                "WHERE o.tenant_id = %s "
                "ORDER BY o.operator_id ASC FOR SHARE",
                (tenant_id,),
            )
        cur.execute("LOCK TABLE spine.operator_roles IN SHARE MODE")
        return True
    (meta_kind, meta_subject_id, page_card_id,
     appeal_card_id, emergency_card_id) = meta
    card_ids = sorted({
        str(cid) for cid in (
            (page_card_id, appeal_card_id, emergency_card_id)
            if meta_kind == APPEAL_KIND
            else (page_card_id,)
        )
        if cid is not None
    })
    unnamed = None if slot_filter is None else waiting_alarm.unnamed_card(
        cur, tenant_id=tenant_id, page_id=page_id, kind=meta_kind,
        card_id=page_card_id)
    if (slot_filter is not None and meta_kind != APPEAL_KIND and not card_ids
            and unnamed is None):
        revision, slot = slot_filter
        cur.execute(
            "SELECT o.operator_id FROM spine.operators o "
            "WHERE o.tenant_id = %(t)s "
            "  AND o.handle IN (SELECT r.seat_ref FROM spine.oncall_roster r "
            "    WHERE r.tenant_id = %(t)s AND r.revision = %(revision)s "
            "      AND r.slot = %(slot)s) "
            "ORDER BY o.operator_id ASC FOR SHARE",
            {"t": tenant_id, "revision": revision, "slot": slot},
        )
    else:
        cur.execute(
            "SELECT o.operator_id FROM spine.operators o "
            "WHERE o.tenant_id = %s "
            "ORDER BY o.operator_id ASC FOR SHARE",
            (tenant_id,),
        )
    cur.execute("LOCK TABLE spine.operator_roles IN SHARE MODE")
    if unnamed is not None:
        waiting_alarm.hold_card(cur, tenant_id=tenant_id, card_id=unnamed)
    if card_ids:
        cur.execute(
            "SELECT 1 FROM spine.cards "
            "WHERE tenant_id = %s AND card_id = ANY(%s::uuid[]) "
            "ORDER BY card_id FOR SHARE",
            (tenant_id, card_ids),
        )
        cur.execute(
            "SELECT 1 FROM spine.reports "
            "WHERE tenant_id = %s AND card_id = ANY(%s::uuid[]) "
            "ORDER BY card_id, report_id FOR SHARE",
            (tenant_id, card_ids),
        )
    if meta_kind == APPEAL_KIND:
        cur.execute(
            "SELECT ap.card_id, " + _emergency_card_uuid_sql("ap") + " "
            "FROM spine.appeals ap "
            "WHERE ap.tenant_id = %s AND ap.appeal_id = %s FOR SHARE",
            (tenant_id, meta_subject_id),
        )
        locked_ap = cur.fetchone()
        if locked_ap is not None:
            locked_card_ids = {
                str(cid) for cid in (
                    page_card_id, locked_ap[0], locked_ap[1]
                )
                if cid is not None
            }
            if locked_card_ids - set(card_ids):
                raise _AppealCardSetChanged()
    return meta_kind


def _promote_implicated_backups(conn, *, tenant_id: str, out: dict,
                                touched: set | None = None) -> None:
    """Promote unacknowledged `phase = 'backup'` rows whose bound backup seat
    is W6-3 implicated on an elevated card immediately to `manual_required`
    under canonical global locks (without touching non-W6-3 deactivated or
    shield backup rows)."""
    with _read_snapshot(conn, require_repeatable_intrans=False):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            cur.execute(
                "SELECT d.page_id, p.subject_kind, p.item_count "
                "FROM spine.page_deliveries d "
                "JOIN spine.pages p ON p.tenant_id = d.tenant_id "
                "  AND p.page_id = d.page_id "
                "JOIN spine.oncall_roster r ON r.tenant_id = d.tenant_id "
                "  AND r.revision = d.roster_revision "
                "  AND r.slot = d.backup_slot "
                "WHERE d.tenant_id = %(t)s AND p.tenant_id = %(t)s "
                "  AND r.tenant_id = %(t)s "
                "  AND d.phase = 'backup' "
                "  AND p.acked_at IS NULL "
                "  AND CASE WHEN p.subject_kind = %(appeal_kind)s THEN ("
                + _appeal_implicated_sql("r.seat_ref", "p.subject_id",
                                         card_id_expr="p.card_id")
                + ") ELSE ("
                + _cards_implicate_seat_sql("r.seat_ref",
                                            waiting_alarm.PAGE_CARD)
                + ") END "
                "ORDER BY d.escalated_at, d.page_id",
                {"t": tenant_id, "appeal_kind": APPEAL_KIND},
            )
            due = cur.fetchall()
        counted_due = {
            str(pid): ic
            for pid, kind, ic in due
            if kind == RECORD_KIND and ic is not None
        }
        live_due = (
            live_counted_page_counts(
                conn, tenant_id=tenant_id, page_fallbacks=counted_due)
            if counted_due else {}
        )
    for page_id, subject_kind, item_count in due:
        if touched is not None and page_id in touched:
            continue
        if (subject_kind == RECORD_KIND and item_count is not None
                and live_due.get(str(page_id).lower(), item_count) == 0):
            continue
        moved = False
        for _attempt in range(3):
            try:
                with conn.transaction(), conn.cursor() as cur:
                    assert_session_tenant(cur, tenant_id)
                    _require_read_committed(
                        cur, conn=conn, default_only=False,
                        action="promote_implicated_backup",
                    )
                    if not _lock_page_w63_context(cur, tenant_id, page_id):
                        moved = False
                        break
                    page = _lock_page(cur, tenant_id, page_id)
                    if page is None or page[0] is not None:
                        moved = False
                        break
                    if subject_kind == RECORD_KIND and item_count is not None:
                        pid = require_canonical_uuid(page_id, field="page_id")
                        if live_counted_page_counts(
                            conn, tenant_id=tenant_id,
                            page_fallbacks={pid: item_count},
                        ).get(pid, item_count) == 0:
                            moved = False
                            break
                    cur.execute(
                        "UPDATE spine.page_deliveries d "
                        "SET phase = 'manual_required', "
                        "    manual_required_at = GREATEST("
                        "        LEAST(clock_timestamp(), "
                        "              COALESCE(d.backup_deadline, clock_timestamp())), "
                        "        d.escalated_at) "
                        "FROM spine.pages p "
                        "JOIN spine.oncall_roster r "
                        "  ON r.tenant_id = p.tenant_id "
                        "WHERE d.tenant_id = %(t)s AND d.page_id = %(page_id)s "
                        "  AND d.phase = 'backup' "
                        "  AND p.tenant_id = %(t)s AND p.page_id = d.page_id "
                        "  AND p.acked_at IS NULL "
                        "  AND r.tenant_id = %(t)s "
                        "  AND r.revision = d.roster_revision "
                        "  AND r.slot = d.backup_slot "
                        "  AND CASE WHEN p.subject_kind = %(appeal_kind)s THEN ("
                        + _appeal_implicated_sql("r.seat_ref", "p.subject_id",
                                                 card_id_expr="p.card_id")
                        + ") ELSE ("
                        + _cards_implicate_seat_sql("r.seat_ref",
                                                    waiting_alarm.PAGE_CARD)
                        + ") END "
                        "RETURNING d.page_id",
                        {"t": tenant_id, "page_id": page_id,
                         "appeal_kind": APPEAL_KIND},
                    )
                    moved = cur.fetchone() is not None
                break
            except _AppealCardSetChanged:
                moved = False
                continue
            except psycopg.Error as exc:
                if _is_fatal_world_error(conn, exc):
                    raise
                out.setdefault("failed", {})
                _failed(out, exc)
                moved = False
                break
        if moved:
            out["manual"] += 1
            if touched is not None:
                touched.add(page_id)


def _backup_clock(cur):
    cur.execute(
        "SELECT value, version FROM spine.send_policy WHERE policy_key = "
        "%s ORDER BY version DESC LIMIT 1", (BACKUP_ACK,))
    row = cur.fetchone()
    if row is None:
        # LOUD, never a quiet default: the migration seeds this row.
        raise LookupError(
            "send_policy carries no 'oncall_backup_ack' row: the backup's "
            "clock is unconfigured and this step refuses to guess")
    return row[0]["minutes"], row[1]


def escalate_due(conn, *, tenant_id: str, out=None, moved_now=None) -> dict:
    """Every unanswered page with a stale seal and no escalation row moves
    to `backup` or `manual_required`, each page in its own transaction.
    The seal's `cascade` decides whether; the newest roster decides who.
    An emergency-handoff page with a backup is bound to them and moves to
    `manual_required` at once; it is counted once, as `manual`."""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    out = _validate_out(out, int_keys=_ESCALATE_OUT_KEYS, require_failed=True)
    with _read_snapshot(conn, require_repeatable_intrans=False) as opened_rr:
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            _require_read_committed(
                cur, conn=conn, default_only=opened_rr, action="escalate_due"
            )
            cur.execute(
                "SELECT p.page_id, p.subject_kind, p.item_count "
                "FROM spine.pages p "
                "WHERE p.tenant_id = %s AND p.acked_at IS NULL "
                "  AND p.stale_sealed_at IS NOT NULL "
                "  AND NOT EXISTS (SELECT 1 FROM spine.page_deliveries d "
                "    WHERE d.tenant_id = %s AND d.page_id = p.page_id) "
                "ORDER BY p.stale_sealed_at, p.page_id", (tenant_id, tenant_id))
            due = cur.fetchall()
        counted_due = {
            str(pid): ic
            for pid, kind, ic in due
            if kind == RECORD_KIND and ic is not None
        }
        live_due = (
            live_counted_page_counts(
                conn, tenant_id=tenant_id, page_fallbacks=counted_due)
            if counted_due else {}
        )
    for page_id, subject_kind, item_count in due:
        if (subject_kind == RECORD_KIND and item_count is not None
                and live_due.get(str(page_id).lower(), item_count) == 0):
            continue
        moved = None
        for _attempt in range(3):
            try:
                with conn.transaction(), conn.cursor() as cur:
                    moved = _escalate_one(
                        cur, tenant_id, page_id, conn=conn,
                        subject_kind=subject_kind, item_count=item_count)
                break
            except _AppealCardSetChanged:
                moved = None
                continue
            except psycopg.Error as exc:
                if _is_fatal_world_error(conn, exc):
                    raise
                _failed(out, exc)
                moved = None
                break
        if moved == "stale_seal_not_single":
            out["failed"][moved] = out["failed"].get(moved, 0) + 1
        elif moved is not None:
            out[moved] += 1
            if moved_now is not None:
                moved_now.add(page_id)
    _promote_implicated_backups(conn, tenant_id=tenant_id, out=out)
    return out


def _escalate_one(cur, tenant_id, page_id, *, conn=None,
                  subject_kind=None, item_count=None):
    """One page's escalation row. `s.at` is its moment, one value for all its
    stamps, taken when it is written: a try's row and this one are both written
    under the page's lock, so whichever was first carries the earlier stamp
    (`_LATE_SQL`). `now()` is when the TRANSACTION began, before that lock."""
    assert_session_tenant(cur, tenant_id)
    _require_read_committed(
        cur, conn=conn, default_only=False, action="escalate_one"
    )
    # #3583 / #2230: acquire canonical global acyclic locks strictly BEFORE
    # _lock_page() (operators -> operator_roles -> cards -> reports ->
    # appeals -> pages).
    kind = _lock_page_w63_context(cur, tenant_id, page_id)
    if not kind:
        return None
    page = _lock_page(cur, tenant_id, page_id)
    if page is None or page[0] is not None or page[1] is None:
        return None
    if (subject_kind == RECORD_KIND and item_count is not None
            and conn is not None):
        pid = require_canonical_uuid(page_id, field="page_id")
        if live_counted_page_counts(
            conn, tenant_id=tenant_id,
            page_fallbacks={pid: item_count},
        ).get(pid, item_count) == 0:
            return None
    cur.execute(
        "SELECT s.payload->>'cascade' FROM spine.event_staging s "
        "WHERE s.tenant_id = %s AND s.literal = 'page.stale_escalated' "
        "  AND s.payload->>'page_id' = %s", (tenant_id, str(page_id)))
    seals = cur.fetchall()
    if len(seals) != 1:
        # Unreachable by construction: both writers (paging.py's sweep and
        # triage/handoff.py's pass) set the stale stamp and stage this seal
        # in one transaction, guarded on an unset stamp; staged rows are
        # kept (0131); and for emergency-handoff pages the schema refuses
        # a stamp without exactly one seal (0127). If reached, no row is
        # written and no cascade guessed: every beat counts it, and the
        # dispatch list still shows the page stale.
        return "stale_seal_not_single"
    cascade = seals[0][0]
    backup = None
    if cascade == "backup":
        # Issues #730, #2230 & #3468: resolve the newest roster's backup
        # revision, prior backup-attempt exclusion, appeal `contact_ref`
        # exclusion, and seat eligibility in ONE atomic SQL statement so a
        # concurrent `PUT /roster` cannot tear `max(m.revision)` across two
        # READ COMMITTED queries and bind an appeal page to `p.contact_ref`.
        # Nobody is bound to a page that may not be tried any more: the caller
        # holds the card, which `confirm_handoff` updates first, so a named
        # human's confirmation has committed and is read here, or it waits.
        cur.execute(
            "SELECT r.revision, r.endpoint "
            "FROM spine.pages p "
            "JOIN spine.oncall_roster r "
            "  ON r.tenant_id = p.tenant_id AND r.slot = 'backup' "
            "  AND r.revision = (SELECT max(m.revision) "
            "    FROM spine.oncall_roster m WHERE m.tenant_id = %(t)s) "
            "WHERE p.tenant_id = %(t)s AND p.page_id = %(page_id)s "
            "  AND p.contact_ref <> %(manual_contact)s "
            "  AND " + _OWED_SQL + " "
            "  AND NOT EXISTS (SELECT 1 FROM spine.page_delivery_attempts a "
            "    WHERE a.tenant_id = %(t)s AND a.page_id = p.page_id "
            "      AND a.slot = 'backup') "
            "  AND NOT (p.subject_kind = %(appeal_kind)s "
            "    AND p.contact_ref = r.seat_ref) "
            "  AND NOT (p.subject_kind <> %(appeal_kind)s "
            "    AND p.contact_ref = r.seat_ref "
            "    AND EXISTS (SELECT 1 FROM spine.reports e_el "
            "      WHERE e_el.tenant_id = %(t)s "
            "        AND e_el.card_id = " + waiting_alarm.PAGE_CARD + " "
            "        AND e_el.shield_level = 'elevated')) "
            "  AND CASE WHEN p.subject_kind = %(appeal_kind)s THEN ("
            + _appeal_seat_eligible_sql("r.seat_ref", "p.subject_id",
                                        card_id_expr="p.card_id")
            + ") ELSE ("
            + _non_appeal_seat_eligible_sql("r.seat_ref",
                                            card_id_expr=waiting_alarm.PAGE_CARD)
            + ") END",
            {"t": tenant_id, "page_id": page_id, "appeal_kind": APPEAL_KIND,
             "non_contested": _NON_CONTESTED_ACTS,
             "manual_contact": MANUAL_REQUIRED_CONTACT})
        row = cur.fetchone()
        if (row is not None
                and type(row[1]) is str
                and has_visible_character(row[1])):
            backup = row
    if backup is not None:
        minutes, version = _backup_clock(cur)
        if kind == "emergency_handoff":
            # Nobody waits out the backup's clock in an emergency: the text
            # may never leave (no SMS seam, a freeze, a refused number).
            cur.execute(
                "INSERT INTO spine.page_deliveries (tenant_id, page_id, "
                "sealed_cascade, roster_revision, backup_slot, phase, "
                "escalated_at, manual_required_at, backup_deadline, "
                "ack_minutes, ack_policy_version) "
                "SELECT p.tenant_id, p.page_id, %s, %s, 'backup', "
                "       'manual_required', s.at, s.at, "
                "       s.at + %s::numeric * interval '1 minute', "
                "       %s::numeric, %s "
                "FROM spine.pages p "
                "CROSS JOIN (SELECT clock_timestamp() AS at) s "
                "WHERE p.tenant_id = %s "
                "  AND p.page_id = %s AND p.acked_at IS NULL "
                "ON CONFLICT (tenant_id, page_id) DO NOTHING "
                "RETURNING page_id",
                (cascade, backup[0], minutes, minutes, version, tenant_id,
                 page_id))
            return "manual" if cur.fetchone() is not None else None
        cur.execute(
            "INSERT INTO spine.page_deliveries (tenant_id, page_id, "
            "sealed_cascade, roster_revision, backup_slot, phase, "
            "escalated_at, backup_deadline, ack_minutes, ack_policy_version) "
            "SELECT p.tenant_id, p.page_id, %s, %s, 'backup', 'backup', "
            "       s.at, s.at + %s::numeric * interval '1 minute', "
            "       %s::numeric, %s "
            "FROM spine.pages p CROSS JOIN (SELECT clock_timestamp() AS at) s "
            "WHERE p.tenant_id = %s AND p.page_id = %s "
            "  AND p.acked_at IS NULL "
            "ON CONFLICT (tenant_id, page_id) DO NOTHING RETURNING page_id",
            (cascade, backup[0], minutes, minutes, version, tenant_id,
             page_id))
        return "escalated" if cur.fetchone() is not None else None
    cur.execute(
        "INSERT INTO spine.page_deliveries (tenant_id, page_id, "
        "sealed_cascade, phase, escalated_at, manual_required_at) "
        "SELECT p.tenant_id, p.page_id, %s, 'manual_required', s.at, s.at "
        "FROM spine.pages p CROSS JOIN (SELECT clock_timestamp() AS at) s "
        "WHERE p.tenant_id = %s AND p.page_id = %s "
        "  AND p.acked_at IS NULL "
        "ON CONFLICT (tenant_id, page_id) DO NOTHING RETURNING page_id",
        (cascade, tenant_id, page_id))
    return "manual" if cur.fetchone() is not None else None


def _manual_unroutable_appeal(
    conn, *, tenant_id: str, page_id,
    subject_kind=None, item_count=None,
) -> bool:
    """Issue #730: an unanswered-appeal page whose campus has no eligible
    roster seat (primary and any backup are contested, shield seats, or
    inactive) suppresses SMS delivery and transitions directly to
    `manual_required` under the same page-first lock as escalation and
    delivery intent."""
    with conn.transaction(), conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        page = _lock_page(cur, tenant_id, page_id)
        if page is None or page[0] is not None:
            return False
        if subject_kind == RECORD_KIND and item_count is not None:
            pid = require_canonical_uuid(page_id, field="page_id")
            if live_counted_page_counts(
                conn, tenant_id=tenant_id,
                page_fallbacks={pid: item_count},
            ).get(pid, item_count) == 0:
                return False
        cur.execute(
            "INSERT INTO spine.page_deliveries (tenant_id, page_id, "
            "sealed_cascade, phase, escalated_at, manual_required_at) "
            "SELECT p.tenant_id, p.page_id, 'none_configured', "
            "       'manual_required', now(), now() "
            "FROM spine.pages p WHERE p.tenant_id = %s AND p.page_id = %s "
            "  AND p.acked_at IS NULL "
            "  AND NOT EXISTS (SELECT 1 FROM spine.page_delivery_attempts a "
            "    WHERE a.tenant_id = %s AND a.page_id = p.page_id "
            "      AND a.try_no = 1) "
            "ON CONFLICT (tenant_id, page_id) DO NOTHING RETURNING page_id",
            (tenant_id, page_id, tenant_id))
        return cur.fetchone() is not None


def expire_backups(conn, *, tenant_id: str, out=None) -> dict:
    """A backup whose deadline passed unanswered moves to
    `manual_required`, stamped at the stored deadline, each page in its
    own transaction."""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    out = _validate_out(out, int_keys=_EXPIRE_OUT_KEYS, require_failed=True)
    with _read_snapshot(conn, require_repeatable_intrans=False):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            cur.execute(
                "SELECT d.page_id, p.subject_kind, p.item_count "
                "FROM spine.page_deliveries d "
                "JOIN spine.pages p ON p.tenant_id = d.tenant_id "
                "  AND p.page_id = d.page_id "
                "WHERE d.tenant_id = %s AND p.tenant_id = %s "
                "  AND d.phase = 'backup' "
                "  AND d.backup_deadline <= clock_timestamp() "
                "  AND p.acked_at IS NULL "
                "ORDER BY d.backup_deadline, d.page_id", (tenant_id, tenant_id))
            due = cur.fetchall()
        counted_due = {
            str(pid): ic
            for pid, kind, ic in due
            if kind == RECORD_KIND and ic is not None
        }
        live_due = (
            live_counted_page_counts(
                conn, tenant_id=tenant_id, page_fallbacks=counted_due)
            if counted_due else {}
        )
    for page_id, subject_kind, item_count in due:
        if (subject_kind == RECORD_KIND and item_count is not None
                and live_due.get(str(page_id).lower(), item_count) == 0):
            continue
        try:
            with conn.transaction(), conn.cursor() as cur:
                assert_session_tenant(cur, tenant_id)
                if _lock_page(cur, tenant_id, page_id) is None:
                    continue
                if subject_kind == RECORD_KIND and item_count is not None:
                    pid = require_canonical_uuid(page_id, field="page_id")
                    if live_counted_page_counts(
                        conn, tenant_id=tenant_id,
                        page_fallbacks={pid: item_count},
                    ).get(pid, item_count) == 0:
                        continue
                cur.execute(
                    "UPDATE spine.page_deliveries d "
                    "SET phase = 'manual_required', "
                    "manual_required_at = d.backup_deadline "
                    "FROM spine.pages p "
                    "WHERE d.tenant_id = %s AND d.page_id = %s "
                    "  AND d.phase = 'backup' "
                    "  AND d.backup_deadline <= clock_timestamp() "
                    "  AND p.tenant_id = %s AND p.page_id = d.page_id "
                    "  AND p.acked_at IS NULL RETURNING d.page_id",
                    (tenant_id, page_id, tenant_id))
                moved = cur.fetchone() is not None
        except psycopg.Error as exc:
            if _is_fatal_world_error(conn, exc):
                raise
            _failed(out, exc)
            continue
        if moved:
            out["manual"] += 1
    return out


def record_manual_fallback(conn, *, tenant_id: str, page_id: str,
                           actor_ref: str, outcome: str,
                           reached_ref: str | None = None) -> None:
    """`page.manual_fallback_recorded`: a witnessed seat records the outcome
    of the campus's own manual path, once, for a page in
    `manual_required` or past its stored backup deadline that nobody
    acknowledged. A HUMAN act: the actor is
    the caller's witnessed handle, never a body field.

    Every refusal writes nothing. It raises:
    - `ValueError` when `tenant_id` is not a canonical UUID, before touching
      the database;
    - the tenancy guard's `ValueError` when this session's tenant is
      unreadable, unset, or not `tenant_id`, before secondary input checks;
    - `ValueError` (never `ManualFallbackRefused`) when `actor_ref` (or
      `reached_ref`, when provided) is not an exact `str`, has no visible
      character, or carries C0/C1/DEL control characters, Unicode
      line/paragraph separators, 0109 bidi controls, or lone UTF-16
      surrogates, or when `page_id` is not a valid UUID;
    - `ManualFallbackRefused` (a `ValueError`) when the page has no
      escalation row, is not yet manual-due, is answered, or already
      has a record. The one-record key decides the last, at the INSERT,
      so a record that committed while this call waited on the page's row
      lock is refused here too, never let out as a key error;
    - the database's own error, unchanged, for an argument psycopg can
      send but the schema refuses: an outcome outside the three, or a
      `reached_ref` out of shape or given with another outcome (or missing
      with `reached`). The route's model and path type refuse each of these
      first;
    - psycopg's or Python's own error for an `outcome` that is text psycopg
      cannot send, raised in the client at the record's INSERT:
      `psycopg.DataError` for text with a NUL character, and
      `UnicodeEncodeError` for text that is not valid Unicode, such as a lone
      surrogate (`UnicodeEncodeError` is a `ValueError` but never
      `ManualFallbackRefused`);
    - `waiting_alarm.CardHeld` while somebody holds the card of a page that
      `waiting_alarm` wrote without it;
    - psycopg's own error when the connection or the server fails (a lost
      connection, a cancelled statement), as for any database call;
    - Python's or psycopg's own error for any other argument not of its
      annotated type that psycopg cannot send, raised at the statement that
      carries it."""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    info = _get_info(conn)
    tx_status = (
        _get_transaction_status(info)
        if info is not None and info is not _MISSING and info is not _ATTR_ERR
        else _MISSING
    )
    was_idle = tx_status is _TX_IDLE
    max_attempts = 3 if was_idle else 1
    for _attempt in range(max_attempts):
        try:
            with conn.transaction(), conn.cursor() as cur:
                assert_session_tenant(cur, tenant_id)
                require_visible_single_line(
                    actor_ref,
                    empty_message=(
                        "recording the manual path needs a named human: an unnamed "
                        "record is the anonymous gravity the console refuses"),
                    field="actor_ref",
                )
                if reached_ref is not None:
                    reached_ref = _validate_reached_ref(reached_ref)
                page_id = require_canonical_uuid(page_id, field="page_id")
                _require_read_committed(
                    cur, conn=conn, default_only=False,
                    action="record_manual_fallback",
                )
                already_locked = (
                    not was_idle
                    and _W63_LOCKED_CONTEXT.get()
                    == (id(conn), tenant_id, page_id)
                )
                if already_locked:
                    if _page_implicates_seat_cur(
                        cur, tenant_id=tenant_id, page_id=page_id,
                        seat=actor_ref,
                    ):
                        raise ManualFallbackImplicatedRefused(
                            "this page is not waiting for a manual-path record")
                else:
                    cur.execute(
                        "SELECT p.subject_kind, p.subject_id, p.card_id, ap.card_id, "
                        + _emergency_card_uuid_sql("ap") + " "
                        "FROM spine.pages p "
                        "LEFT JOIN spine.appeals ap "
                        "  ON ap.tenant_id = p.tenant_id "
                        "  AND p.subject_kind = %s "
                        "  AND ap.appeal_id = p.subject_id "
                        "WHERE p.tenant_id = %s AND p.page_id = %s",
                        (APPEAL_KIND, tenant_id, page_id),
                    )
                    meta = cur.fetchone()
                    if meta is None:
                        raise ManualFallbackRefused(
                            "this page is not waiting for a manual-path record")
                    (meta_kind, meta_subject_id, page_card_id,
                     appeal_card_id, emergency_card_id) = meta
                    card_ids = sorted({
                        str(cid) for cid in (
                            (page_card_id, appeal_card_id, emergency_card_id)
                            if meta_kind == APPEAL_KIND
                            else (page_card_id,)
                        )
                        if cid is not None
                    })
                    unnamed = waiting_alarm.unnamed_card(
                        cur, tenant_id=tenant_id, page_id=page_id,
                        kind=meta_kind, card_id=page_card_id)
                    if (meta_kind == APPEAL_KIND or card_ids
                            or unnamed is not None):
                        cur.execute(
                            "SELECT o.operator_id FROM spine.operators o "
                            "WHERE o.tenant_id = %s "
                            "ORDER BY o.operator_id ASC FOR SHARE",
                            (tenant_id,),
                        )
                        cur.execute("LOCK TABLE spine.operator_roles IN SHARE MODE")
                        if unnamed is not None:
                            waiting_alarm.hold_card(
                                cur, tenant_id=tenant_id, card_id=unnamed)
                        if card_ids:
                            cur.execute(
                                "SELECT 1 FROM spine.cards "
                                "WHERE tenant_id = %s AND card_id = ANY(%s::uuid[]) "
                                "ORDER BY card_id FOR SHARE",
                                (tenant_id, card_ids),
                            )
                            cur.execute(
                                "SELECT 1 FROM spine.reports "
                                "WHERE tenant_id = %s AND card_id = ANY(%s::uuid[]) "
                                "ORDER BY card_id, report_id FOR SHARE",
                                (tenant_id, card_ids),
                            )
                        if meta_kind == APPEAL_KIND:
                            cur.execute(
                                "SELECT ap.card_id, "
                                + _emergency_card_uuid_sql("ap") + " "
                                "FROM spine.appeals ap "
                                "WHERE ap.tenant_id = %s AND ap.appeal_id = %s "
                                "FOR SHARE",
                                (tenant_id, meta_subject_id),
                            )
                            locked_ap = cur.fetchone()
                            if locked_ap is not None:
                                locked_card_ids = {
                                    str(cid) for cid in (
                                        page_card_id, locked_ap[0], locked_ap[1]
                                    )
                                    if cid is not None
                                }
                                if locked_card_ids - set(card_ids):
                                    raise _AppealCardSetChanged()
                        if _page_implicates_seat_cur(
                            cur, tenant_id=tenant_id, page_id=page_id,
                            seat=actor_ref,
                        ):
                            raise ManualFallbackImplicatedRefused(
                                "this page is not waiting for a manual-path record")
                if _lock_page(cur, tenant_id, page_id) is None:
                    raise ManualFallbackRefused(
                        "this page is not waiting for a manual-path record")
                cur.execute(
                    "SELECT d.phase, p.acked_at IS NULL, p.card_id, "
                    "       d.backup_deadline <= clock_timestamp(), "
                    "       p.subject_kind, p.item_count "
                    "FROM spine.page_deliveries d "
                    "JOIN spine.pages p ON p.tenant_id = d.tenant_id "
                    "  AND p.page_id = d.page_id "
                    "WHERE d.tenant_id = %s AND p.tenant_id = %s AND d.page_id = %s "
                    "FOR UPDATE OF d, p", (tenant_id, tenant_id, page_id))
                row = cur.fetchone()
                overdue_backup = bool(row is not None and row[0] == "backup" and row[3])
                if (row is None or not row[1] or
                        (row[0] != "manual_required" and not overdue_backup)):
                    raise ManualFallbackRefused(
                        "this page is not waiting for a manual-path record")
                subject_kind, item_count = row[4], row[5]
                if (subject_kind == RECORD_KIND and item_count is not None
                        and live_counted_page_counts(
                            conn, tenant_id=tenant_id,
                            page_fallbacks={page_id: item_count},
                        ).get(page_id, item_count) == 0):
                    raise ManualFallbackRefused(
                        "this page is not waiting for a manual-path record")
                if overdue_backup:
                    # DRAFT fixed clock: the human act may arrive before a worker
                    # beat. Under the page-first lock, advance the owed phase in
                    # this transaction and preserve its original deadline.
                    cur.execute(
                        "UPDATE spine.page_deliveries SET phase = 'manual_required', "
                        "manual_required_at = backup_deadline "
                        "WHERE tenant_id = %s AND page_id = %s "
                        "  AND phase = 'backup' "
                        "  AND backup_deadline <= clock_timestamp() "
                        "RETURNING page_id", (tenant_id, page_id))
                    if cur.fetchone() is None:
                        raise ManualFallbackRefused(
                            "this page is not waiting for a manual-path record")
                card_id = row[2]
                # The key, not a read, decides "already recorded".
                cur.execute(
                    "INSERT INTO spine.page_manual_fallbacks (tenant_id, page_id, "
                    "actor_ref, outcome, reached_ref) VALUES (%s, %s, %s, %s, %s) "
                    "ON CONFLICT ON CONSTRAINT page_manual_fallback_once DO NOTHING "
                    "RETURNING action_id, page_id",
                    (tenant_id, page_id, actor_ref, outcome, reached_ref))
                inserted = cur.fetchone()
                if inserted is None:
                    raise ManualFallbackRefused(
                        "this page is not waiting for a manual-path record")
                _action_id, canonical_page_id = inserted
                payload = {"page_id": str(canonical_page_id), "outcome": outcome}
                if reached_ref is not None:
                    payload["reached_ref"] = reached_ref
                payload["_actor"] = {"type": "human", "ref": actor_ref}
                if card_id is None:
                    # card_scope's card-free arm: a fold-quarantine page.
                    payload["scope"] = "system"
                cur.execute(
                    "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
                    "payload) VALUES (%s, %s, %s, %s)",
                    (tenant_id, card_id, "page.manual_fallback_recorded",
                     json.dumps(payload)))
            return
        except _AppealCardSetChanged:
            if _attempt + 1 >= max_attempts:
                raise RuntimeError(
                    "appeal card set changed concurrently; retry"
                ) from None
            continue


#: A LATE page `p`: it got its escalation row before anything was sent about it.
#: `OFFSET 0`: asked by the page's key, never by one reading of either table
#: (`paging._cards_implicate_seat_sql` says why). The times are compared outside
#: it: inside, PostgreSQL may take `page_delivery_attempts_by_time`, and read all
#: that the campus tried before this page's time ran out.
_LATE_SQL = (
    "EXISTS (SELECT 1 FROM spine.page_deliveries l "
    "  WHERE l.tenant_id = %(t)s AND l.page_id = p.page_id "
    "  AND NOT EXISTS (SELECT 1 FROM (SELECT l1.created_at "
    "    FROM spine.page_delivery_attempts l1 WHERE l1.tenant_id = %(t)s "
    "      AND l1.page_id = p.page_id OFFSET 0) l0 "
    "    WHERE l0.created_at < l.escalated_at) OFFSET 0)")


def _stands_sql(unseen: str = "FALSE") -> str:
    """Does what page `p` is about still stand? Never after a named human
    confirmed the emergency, resolved the task or answered the appeal, nor once
    the card is closed. A closed card ends neither an appeal, which is about a
    closed card, nor a high-need person nobody has reached. Of every other kind
    (harm risk, the freeze's own page among them, a stopped beat, a silent
    observer, a quarantine, record requests) the end is not seen here, and the
    answer is `unseen`: no text with no backup bound, one ("TRUE") to a bound
    backup and to the person on call beside them. Of a page of `waiting_alarm` the
    end is seen: FALSE once its clock is closed or nobody waits for its notice
    any more. One it wrote without its card stands until then: a card that is
    held longer than the page's ack clock delays its first text
    (`_attempt_open`), and must not cost it.

    What is over is FALSE, never NULL. A NULL counts as `unseen`: a list would
    choose the page in every pass, and the statement that writes its row refuse
    it."""
    def ends(what, table, key, subject="p.subject_id"):
        # One row by its key for each page, never the whole table: these
        # tables grow with the campus's age.
        return (f"NOT COALESCE((SELECT {what} FROM spine.{table} ls "
                f"WHERE ls.tenant_id = %(t)s AND ls.{key} = {subject}), FALSE) ")
    closed = ", ".join(sorted(f"'{base.value}'" for base in TERMINALS))
    card_open = ends(f"ls.base IN ({closed})", "cards", "card_id", "p.card_id")
    return (
        "COALESCE(CASE p.subject_kind "
        "WHEN 'emergency_handoff' THEN " + card_open + "AND "
        + ends("ls.phase = 'human_confirmed'", "emergency_handoffs", "episode_id")
        + "WHEN 'escalation_task' THEN " + card_open + "AND "
        + ends("ls.resolved_at IS NOT NULL", "escalation_tasks", "task_id")
        + "WHEN 'restore_reach_high_need' THEN "
        + ends("ls.resolved_at IS NOT NULL", "restore_reach_tasks", "task_id")
        + "WHEN %(appeal_kind)s THEN "
        + ends(sealed_appeal_answer_sql("ls"), "appeals", "appeal_id")
        + "WHEN 'harm_risk_notify' THEN COALESCE("
        + waiting_alarm.UNNAMED_WAITS + ", " + waiting_alarm.OVER + ") "
        + "END, " + unseen + ")")


#: May page `p` be tried at all, in any slot, for the first or the second time?
#: Asked by the lists of second tries, of backups and of first tries, where a
#: backup is bound, and again, under the page's lock, by the statement that
#: writes the try's row: what a list chooses and that statement refuses costs an
#: open wire in every pass, for ever. A page `waiting_alarm` wrote without its
#: card: while its notice waits, late or not, for the card held its text back, and
#: what held the card may have ended the notice. A late page, and an emergency's
#: whose time ran out: while it stands. Every other page: always, as before.
_OWED_SQL = ("COALESCE(" + waiting_alarm.UNNAMED_WAITS + ", NOT (" + _LATE_SQL
             + " OR p.subject_kind = 'emergency_handoff' "
             "AND p.stale_sealed_at IS NOT NULL) OR " + _stands_sql("TRUE") + ")")


#: Nobody was texted about page `p` yet, in either place.
_UNTRIED_SQL = (
    "NOT EXISTS (SELECT 1 FROM spine.page_delivery_attempts u "
    "  WHERE u.tenant_id = %(t)s AND u.page_id = p.page_id OFFSET 0)")


def _still_sql(row: str) -> str:
    """Does the roster of now still give the person in roster row `row` that
    number? FALSE if it gives them another one only, NULL if it does not name
    them."""
    return (
        f"(SELECT bool_or(has.endpoint = {row}.endpoint) "
        "  FROM spine.oncall_roster has WHERE has.tenant_id = %(t)s "
        f"    AND has.seat_ref = {row}.seat_ref "
        "    AND has.revision = (SELECT max(newest.revision) "
        "      FROM spine.oncall_roster newest WHERE newest.tenant_id = %(t)s))")


def _rings_sql(row: str) -> str:
    """May the number in roster row `row` be texted about page `p`? Not while the
    roster of now gives it only to people who may not be told of this page: a
    telephone that belongs to the post rings with whoever holds the post by now.
    One of them who may be told is enough, but only while what the page is about
    still stands (`_stands_sql`), if the person in `row` is not one of them: the
    text waits for no later holder about what is over. A number which that roster
    gives to nobody is texted as before: with no row both `bool_or` are NULL. The
    person in `row` is asked beside it."""
    return (
        "(SELECT bool_or(CASE WHEN p.subject_kind = %(appeal_kind)s THEN ("
        + _appeal_seat_eligible_sql("holder.seat_ref", "p.subject_id",
                                    card_id_expr="p.card_id")
        + ") ELSE ("
        + _non_appeal_seat_eligible_sql("holder.seat_ref",
                                        card_id_expr=waiting_alarm.PAGE_CARD)
        + f") END) AND (bool_or(holder.seat_ref = {row}.seat_ref) OR "
        + _stands_sql("TRUE") + ") FROM spine.oncall_roster holder "
        f"  WHERE holder.tenant_id = %(t)s AND holder.endpoint = {row}.endpoint "
        "    AND holder.revision = (SELECT max(newest.revision) "
        "      FROM spine.oncall_roster newest WHERE newest.tenant_id = %(t)s)) "
        "IS NOT FALSE")


def _replaced_sql(row: str) -> str:
    """Is page `p` an emergency's, and the number in roster row `row` one that the
    roster of now has replaced? No first text about it goes there; a second try
    goes where the first one went. Whom that roster does not name at all keeps
    the number they had, unless it is somebody else's by now (`_rings_sql`)."""
    return ("(p.subject_kind = 'emergency_handoff' AND "
            + _still_sql(row) + " IS FALSE)")


#: Late page `p` with its escalation row `d`: is no backup bound to it? For a
#: page that `waiting_alarm` wrote without its card (no other of its kind stands,
#: `_stands_sql`) also when the one bound may not be told: a card held longer than
#: the page's ack clock has it bound before anybody was texted, and the very
#: transaction that held the card may name that backup. For an emergency's page,
#: held by a freeze or a service that is away, the same, and also when the roster
#: of now does not name them at that number. Every other kind keeps its backup.
_NOBODY_BOUND_SQL = (
    "(d.roster_revision IS NULL OR (p.subject_kind IN "
    "    ('emergency_handoff', 'harm_risk_notify') "
    "  AND NOT EXISTS (SELECT 1 FROM spine.oncall_roster nb "
    "    WHERE nb.tenant_id = %(t)s AND nb.revision = d.roster_revision "
    "    AND nb.slot = d.backup_slot AND "
    + _non_appeal_seat_eligible_sql("nb.seat_ref",
                                    card_id_expr=waiting_alarm.PAGE_CARD)
    + " AND (p.subject_kind <> 'emergency_handoff' OR " + _still_sql("nb")
    + " IS TRUE))))")
#: Its one first try then goes by the rule of every first try: to the person on
#: call, or to the backup the roster names now if they may not be told. The bound
#: one has no turn before it; after it, an emergency's has theirs (`_free_sql`).
_ALONE_SQL = ("(" + _NOBODY_BOUND_SQL + " AND " + _UNTRIED_SQL
              + " AND " + _stands_sql() + ")")


#: Page `p` with its escalation row `d`: may the person on call have their second
#: try? While the backup's time runs. After it, or with no backup bound, about a
#: late page alone, and with none bound only while it is seen to stand.
_AGAIN_SQL = ("(d.phase = 'backup' OR " + _LATE_SQL
              + " AND (d.roster_revision IS NOT NULL OR " + _stands_sql() + "))")


def _free_sql(slot: str, try_no: str, revision: str) -> str:
    """May try `try_no` about page `p` go to the seat in `slot` of `revision`, as
    far as the tries so far say? Each place has one first and one second try,
    whoever holds it (0134). Before a page's time runs out only one place has a
    first try, and after it only the bound backup; both have theirs after it
    about a LATE page alone. There one telephone takes one text for both: none in
    this place once a text to it in the other was accepted or is on its way. A
    try there that got no answer leaves one more, in either place; a refusal ends
    the tries in its own place only. Asked of the telephone and never of the
    person: whose number was corrected since the page was bound must hear on the
    one the roster names now, whatever the old one took."""
    return (
        "NOT EXISTS (SELECT 1 FROM spine.page_delivery_attempts x "
        "  WHERE x.tenant_id = %(t)s AND x.page_id = p.page_id "
        f"    AND x.slot = {slot} AND x.try_no >= {try_no} OFFSET 0) "
        "AND NOT (" + _LATE_SQL + " AND EXISTS ("
        "  SELECT 1 FROM spine.page_delivery_attempts x "
        "  JOIN spine.oncall_roster who ON who.tenant_id = x.tenant_id "
        "    AND who.revision = x.roster_revision AND who.slot = x.slot "
        "  JOIN spine.oncall_roster me ON me.tenant_id = x.tenant_id "
        f"    AND me.revision = {revision} AND me.slot = {slot} "
        "  WHERE x.tenant_id = %(t)s AND x.page_id = p.page_id "
        f"    AND x.slot <> {slot} "
        "    AND who.endpoint = me.endpoint "
        "    AND (x.state IN ('accepted', 'submitting') OR x.try_no = 2 "
        f"      OR ({try_no} = 2 AND x.state = 'unknown')) OFFSET 0))")


#: The places in THE LATE ROUND, in its order.
_EMERGENCY, _HELD, _ALARM = range(3)


def _late_facts(conn, tenant_id, late) -> tuple[dict, dict, dict]:
    """What the order of THE LATE ROUND asks the record: `(age, told,
    failed)`. `age` puts the emergencies in the order they were written, since
    they come from more than one list, and every other page where its own list
    has it. `told`: was any text about this page accepted? `failed`: the numbers
    whose last try, about any page, got no answer or was refused less than
    `FAILED_NUMBER_WAITS` ago, with `[less than EMERGENCY_WAITS ago?, when, how]`:
    read from the record, so that a worker that begins again knows them too, and
    only when there is a choice between numbers."""
    age, told, failed = {}, {}, {}
    for n, (_place, _held, one) in enumerate(late):
        age.setdefault(one["page_id"], n)
    if len(late) < 2:
        return age, told, failed
    numbers = sorted({one["endpoint"] for _place, _held, one in late})
    with conn.cursor() as cur:
        cur.execute(
            "SELECT p.page_id, p.sent_at, "
            "  EXISTS (SELECT 1 FROM spine.page_delivery_attempts a "
            "    WHERE a.tenant_id = p.tenant_id AND a.page_id = p.page_id "
            "      AND a.state = 'accepted' OFFSET 0) "
            "FROM spine.pages p "
            "WHERE p.tenant_id = %s AND p.page_id = ANY(%s)",
            (tenant_id, list(age)))
        rows = cur.fetchall()
        if len(numbers) > 1:
            cur.execute(
                "SELECT DISTINCT ON (r.endpoint) r.endpoint, a.state, "
                "  a.created_at > now() - %s, a.created_at "
                "FROM spine.page_delivery_attempts a "
                "JOIN LATERAL (SELECT who.endpoint FROM spine.oncall_roster who "
                "  WHERE who.tenant_id = a.tenant_id AND who.slot = a.slot "
                "    AND who.revision = a.roster_revision OFFSET 0) r ON TRUE "
                "WHERE a.tenant_id = %s AND a.created_at > now() - %s "
                "  AND r.endpoint = ANY(%s) "
                "ORDER BY r.endpoint, a.created_at DESC, a.attempt_id",
                (EMERGENCY_WAITS, tenant_id, FAILED_NUMBER_WAITS, numbers))
            failed = {number: [*when, state]
                      for number, state, *when in cur.fetchall()
                      if state != "accepted"}
    told = {page_id: yes for page_id, _at, yes in rows}
    emergencies = {one["page_id"] for place, _held, one in late
                   if place == _EMERGENCY}
    by_age = sorted((row for row in rows if row[0] in emergencies),
                    key=lambda row: (row[1], age[row[0]]))
    age.update((row[0], n) for n, row in enumerate(by_age))
    return age, told, failed


def _next_turn(late, age, told, failed):
    """Whose text leaves next in THE LATE ROUND? A number that failed waits
    behind every text to the others, of any place; not so with an emergency
    nobody was told of, and with another only for `EMERGENCY_WAITS`. Then by
    place; then the numbers that did not fail, and of those that did, the one
    that failed first (a refused number counts as good for the single text left
    about an emergency nobody was told of); then the pages nobody was told of, by
    age. Among the pages that somebody was told of, a first try goes before a
    second one, and the person on call's before the backup's."""
    texts = collections.Counter(one["page_id"] for _place, _held, one in late)

    def order(turn):
        place, _held, one = turn
        page_id, backup = one["page_id"], one["slot"] == "backup"
        again = told.get(page_id, False)
        number = one["endpoint"]
        silent = number in failed and (
            place != _EMERGENCY or again or texts[page_id] > 1
            or failed[number][2] != "refused")
        waits = silent and (place != _EMERGENCY or again and failed[number][0])
        return (waits, place, (silent, silent and failed[number]), again,
                (one["try_no"], backup) if again else (0, False),
                age[page_id], backup)
    return min(late, key=order)


def _late_turn(conn, out, faults, *, tenant_id, page_id, slot, try_no, attempt,
               in_round=False) -> bool:
    """One page's try: was THIS try recorded? A page's second try has its first
    beside it, so the page alone does not say. What a late page raises goes to
    `faults`, for the end of the pass, so a page that cannot be written or texted
    never stops the next page's first text; `in_round`, any page. Else, or on a
    lost connection, it is raised at once, as it always was."""
    try:
        return bool(attempt())
    except Exception as exc:
        if conn.closed:
            raise
        with conn.cursor() as cur:
            cur.execute(
                "SELECT " + _LATE_SQL + ", EXISTS (SELECT 1 "
                "  FROM spine.page_delivery_attempts a "
                "  WHERE a.tenant_id = %(t)s AND a.page_id = p.page_id "
                "    AND a.slot = %(slot)s AND a.try_no = %(try_no)s) "
                "FROM spine.pages p "
                "WHERE p.tenant_id = %(t)s AND p.page_id = %(page_id)s",
                {"t": tenant_id, "page_id": page_id, "slot": slot,
                 "try_no": try_no})
            late, recorded = cur.fetchone()
        if not (late or in_round):
            raise
        faults.append(exc)
        return recorded


def _bound_to_backup(conn, tenant_id: str, page_id) -> bool:
    """Was the page escalated to a named backup? Not so for one whose FIRST
    text went to the backup because the primary could not be texted."""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT 1 FROM spine.page_deliveries d WHERE d.tenant_id = %s "
            "  AND d.page_id = %s AND d.roster_revision IS NOT NULL",
            (tenant_id, page_id))
        return cur.fetchone() is not None


def _frozen(cur, tenant_id: str, out: dict) -> bool:
    """Is a send freeze standing? If so, name it in the pass's result."""
    platform, campus = send_frozen(cur, tenant_id)
    if not (platform or campus):
        return False
    out["frozen"] = "platform" if platform else "campus"
    out.setdefault("held", 0)
    return True


def deliver_due(conn, *, tenant_id: str, wire, out=None, judgment=None) -> dict:
    """One delivery pass (steps 5, 6, then 2 to 4 for first tries).

    A freeze ends no step: the declarations run and each send holds at
    `_attempt`. Returns the four counts, plus `frozen` and `held` once a
    freeze is read. Every try asks `judgment` first (ONE FINDING PER ROUND);
    None makes one for this call."""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    wire_name = _wire_name(wire)
    out = _validate_out(out, int_keys=_DELIVER_OUT_KEYS, require_failed=False)
    judgment = _validate_judgment(judgment)
    return _deliver_due(conn, tenant_id=tenant_id, wire=wire,
                        wire_name=wire_name, out=out, judgment=judgment)


def _deliver_due(conn, *, tenant_id: str, wire, wire_name: str,
                 out=None, judgment=None, moved_now=frozenset()) -> dict:
    out = _validate_out(out, int_keys=_DELIVER_OUT_KEYS, require_failed=False)
    judgment = _validate_judgment(judgment)
    late: list = []  # the late round: (place, held with no backup, try)
    theirs: dict = {}  # pages whose backup has a turn in this pass: the roster

    def attempt(*, held=False, **one) -> None:
        """One try now, or in THE LATE ROUND."""
        if (one["slot"] == "backup"
                and one["subject_kind"] == "emergency_handoff"
                and _bound_to_backup(conn, tenant_id, one["page_id"])):
            late.append((_EMERGENCY, False, one))
        elif waiting_alarm.wrote(conn, {"tenant_id": tenant_id, **one}):
            late.append((_ALARM, False, one))
        elif held:
            late.append((_EMERGENCY if one["subject_kind"] == "emergency_handoff"
                         else _HELD, True, one))
        else:
            _attempt(conn, out, tenant_id=tenant_id, wire=wire,
                     wire_name=wire_name, judgment=judgment, **one)

    with _read_snapshot(conn, require_repeatable_intrans=False) as opened_rr:
        with conn.cursor() as cur:
            _require_read_committed(
                cur, conn=conn, default_only=opened_rr, action="deliver_due"
            )
    touched: set = set()
    faults: list = []  # what late pages raised (`_late_turn`)
    with conn.cursor() as cur:
        frozen = _frozen(cur, tenant_id, out)

    # step 5: a lease that ran out is declared unknown, sealed.
    with conn.cursor() as cur:
        cur.execute(
            "SELECT a.attempt_id FROM spine.page_delivery_attempts a "
            "WHERE a.tenant_id = %s AND a.state = 'submitting' "
            "  AND a.lease_until < now()", (tenant_id,))
        expired = [r[0] for r in cur.fetchall()]
    for attempt_id in expired:
        page_id = _settle(conn, tenant_id=tenant_id, attempt_id=attempt_id,
                          lease_token=None, outcome="unknown",
                          provider_ref=None)
        if page_id is not None:
            out["unknown"] += 1
            touched.add(page_id)

    # step 6: one re-send of an unknown try 1, never in the pass that
    # made it unknown.
    with conn.cursor() as cur:
        cur.execute(
            "SELECT a.page_id, a.slot, a.roster_revision, a.attempt_id, "
            "       r.endpoint, p.subject_kind, p.item_count "
            "FROM spine.page_delivery_attempts a "
            "JOIN spine.pages p ON p.tenant_id = a.tenant_id "
            "  AND p.page_id = a.page_id "
            "JOIN spine.oncall_roster r ON r.tenant_id = a.tenant_id "
            "  AND r.revision = a.roster_revision AND r.slot = a.slot "
            "WHERE a.tenant_id = %(t)s AND p.tenant_id = %(t)s "
            "  AND r.tenant_id = %(t)s AND a.try_no = 1 "
            "  AND a.state = 'unknown' AND p.acked_at IS NULL "
            "  AND CASE WHEN p.subject_kind = %(appeal_kind)s THEN ("
            + _appeal_seat_eligible_sql("r.seat_ref", "p.subject_id",
                                        card_id_expr="p.card_id")
            + ") ELSE ("
            + _non_appeal_seat_eligible_sql("r.seat_ref",
                                            card_id_expr=waiting_alarm.PAGE_CARD)
            + ") END AND " + _rings_sql("r") + " "
            # The person on call's: before the page's time runs out, and then
            # `_AGAIN_SQL`. The backup's: always (DRAFT, ruling 339: manual phase
            # does not cancel it; issues #730 & #3159: also of a direct-to-backup
            # first try).
            "  AND (a.slot = 'backup' OR COALESCE(("
            "    SELECT " + _AGAIN_SQL + " FROM spine.page_deliveries d "
            "    WHERE d.tenant_id = %(t)s AND d.page_id = p.page_id), TRUE)) "
            "  AND " + _free_sql("a.slot", "2", "a.roster_revision")
            + " AND " + _OWED_SQL + " "
            # The oldest page first, as for the new pages, and of one page the
            # person on call's before the backup's: the loop below skips a page
            # once its backup has a turn. No two rows are equal.
            "ORDER BY p.sent_at, p.page_id, (a.slot = 'backup'), a.attempt_id",
            {"t": tenant_id, "appeal_kind": APPEAL_KIND,
             "non_contested": _NON_CONTESTED_ACTS})
        resends = cur.fetchall()
        behind: dict = {}  # the late pages: is no backup bound?
        if resends:
            cur.execute(
                "SELECT p.page_id, (SELECT d.roster_revision IS NULL "
                "  FROM spine.page_deliveries d "
                "  WHERE d.tenant_id = %(t)s AND d.page_id = p.page_id) "
                "FROM spine.pages p "
                "WHERE p.tenant_id = %(t)s AND p.page_id = ANY(%(pages)s) "
                "  AND " + _LATE_SQL,
                {"t": tenant_id, "pages": [row[0] for row in resends]})
            behind = dict(cur.fetchall())
    resend_live = _live_record_request_counts(
        conn, tenant_id=tenant_id,
        page_fallbacks={
            str(pid): ic
            for pid, _s, _r, _fa, _ep, kind, ic in resends
            if kind == RECORD_KIND and ic is not None
        })
    for (page_id, slot, revision, first_attempt, endpoint,
         subject_kind, item_count) in resends:
        # After the new pages: a late page's, but a bound backup's own.
        beside = slot == "primary" and behind.get(page_id) is False
        held = beside or behind.get(page_id, False)
        if page_id in touched:
            continue
        if not beside:  # the backup's own text waits for no second try to
            touched.add(page_id)  # the person on call
        if slot == "backup":
            theirs[page_id] = revision
        if subject_kind == RECORD_KIND and item_count is not None:
            live_count = resend_live.get(str(page_id).lower(), item_count)
            if live_count == 0:
                continue
            item_count = live_count
        _late_turn(
            conn, out, faults, tenant_id=tenant_id, page_id=page_id,
            slot=slot, try_no=TRIES,
            attempt=functools.partial(
                attempt, held=held, page_id=page_id, slot=slot,
                try_no=TRIES, revision=revision, client_ref=first_attempt,
                endpoint=endpoint, subject_kind=subject_kind,
                item_count=item_count))

    _promote_implicated_backups(
        conn, tenant_id=tenant_id, out=out, touched=touched)

    # The bound backup seat gets the first try once, through the same
    # freeze-aware, one-try arbiter as the primary.
    with conn.cursor() as cur:
        cur.execute(
            "SELECT d.page_id, d.roster_revision, r.endpoint, "
            "       p.subject_kind, p.item_count "
            "FROM spine.page_deliveries d "
            "JOIN spine.pages p ON p.tenant_id = d.tenant_id "
            "  AND p.page_id = d.page_id "
            "JOIN spine.oncall_roster r ON r.tenant_id = d.tenant_id "
            "  AND r.revision = d.roster_revision AND r.slot = 'backup' "
            "WHERE d.tenant_id = %(t)s AND p.tenant_id = %(t)s "
            # DRAFT (ruling 339): the fixed deadline starts manual work
            # without cancelling an unanswered bound backup first try.
            "  AND r.tenant_id = %(t)s "
            "  AND d.phase IN ('backup', 'manual_required') "
            "  AND p.acked_at IS NULL "
            "  AND CASE WHEN p.subject_kind = %(appeal_kind)s THEN ("
            + _appeal_seat_eligible_sql("r.seat_ref", "p.subject_id",
                                        card_id_expr="p.card_id")
            + ") ELSE ("
            + _non_appeal_seat_eligible_sql("r.seat_ref",
                                            card_id_expr=waiting_alarm.PAGE_CARD)
            + ") END AND " + _rings_sql("r")
            + " AND NOT " + _replaced_sql("r") + " AND NOT " + _ALONE_SQL
            + " AND " + _free_sql("'backup'", "1", "d.roster_revision")
            + " AND " + _OWED_SQL + " "
            "ORDER BY d.escalated_at, d.page_id",
            {"t": tenant_id, "appeal_kind": APPEAL_KIND,
             "non_contested": _NON_CONTESTED_ACTS})
        backups = cur.fetchall()
    backup_live = _live_record_request_counts(
        conn, tenant_id=tenant_id,
        page_fallbacks={
            str(pid): ic
            for pid, _r, _ep, kind, ic in backups
            if kind == RECORD_KIND and ic is not None
        })
    for page_id, revision, endpoint, subject_kind, item_count in backups:
        if page_id in touched:
            continue
        touched.add(page_id)
        theirs[page_id] = revision
        if subject_kind == RECORD_KIND and item_count is not None:
            live_count = backup_live.get(str(page_id).lower(), item_count)
            if live_count == 0:
                continue
            item_count = live_count
        if type(endpoint) is not str or not has_visible_character(endpoint):
            # #3468: never burn Backup Try 1 as permanent refused when the
            # bound backup row carries a blank/invisible endpoint; advance
            # cleanly to manual_required under the page-first lock only while
            # the page remains unacknowledged (`acked_at IS NULL`).
            with conn.transaction(), conn.cursor() as cur:
                page = _lock_page(cur, tenant_id, page_id)
                if page is None or page[0] is not None:
                    continue
                if subject_kind == RECORD_KIND and item_count is not None:
                    pid = require_canonical_uuid(page_id, field="page_id")
                    if live_counted_page_counts(
                        conn, tenant_id=tenant_id,
                        page_fallbacks={pid: item_count},
                    ).get(pid, item_count) == 0:
                        continue
                cur.execute(
                    "UPDATE spine.page_deliveries d "
                    "SET phase = 'manual_required', "
                    "    manual_required_at = GREATEST(clock_timestamp(), "
                    "                                  d.escalated_at) "
                    "FROM spine.pages p "
                    "WHERE d.tenant_id = %s AND d.page_id = %s "
                    "  AND d.phase = 'backup' "
                    "  AND p.tenant_id = %s AND p.page_id = d.page_id "
                    "  AND p.acked_at IS NULL "
                    "RETURNING d.page_id",
                    (tenant_id, page_id, tenant_id))
                if cur.fetchone() is not None:
                    out["manual"] += 1
            continue
        attempt_id = uuid.uuid4()
        _late_turn(
            conn, out, faults, tenant_id=tenant_id, page_id=page_id,
            slot="backup", try_no=1,
            attempt=functools.partial(
                attempt, page_id=page_id, slot="backup", try_no=1,
                revision=revision, client_ref=attempt_id, endpoint=endpoint,
                attempt_id=attempt_id, subject_kind=subject_kind,
                item_count=item_count))

    # steps 2-4: a first try for every unanswered page with none, unless
    # `_attempt` holds it. A late page's goes to the late round.
    roster = _roster(conn, tenant_id)
    if roster is None:
        if faults:
            raise faults[0]
        return out
    revision, primary_seat, endpoint = roster
    backup_row = _roster_backup(conn, tenant_id, revision)
    backup_seat = backup_row[0] if backup_row is not None else None
    backup_endpoint = backup_row[1] if backup_row is not None else None
    due_params = {
        "t": tenant_id,
        "appeal_kind": APPEAL_KIND,
        "primary_seat": primary_seat,
        "revision": revision,
        "non_contested": _NON_CONTESTED_ACTS,
        "frozen": frozen,
    }
    if backup_seat is not None:
        due_params["backup_seat"] = backup_seat
        backup_elig_sql = (
            "CASE WHEN p.subject_kind = %(appeal_kind)s THEN ("
            + _appeal_seat_eligible_sql("%(backup_seat)s::text",
                                        "p.subject_id",
                                        card_id_expr="p.card_id")
            + ") ELSE ("
            + _non_appeal_seat_eligible_sql("%(backup_seat)s::text",
                                            card_id_expr=waiting_alarm.PAGE_CARD)
            + ") END")
    else:
        backup_elig_sql = "FALSE"
    with conn.cursor() as cur:
        cur.execute(
            "SELECT p.page_id, p.subject_kind, p.contact_ref, p.item_count, "
            "  CASE WHEN p.subject_kind = %(appeal_kind)s THEN ("
            + _appeal_seat_eligible_sql("%(primary_seat)s::text",
                                        "p.subject_id",
                                        card_id_expr="p.card_id")
            + ") ELSE ("
            + _non_appeal_seat_eligible_sql("%(primary_seat)s::text",
                                            card_id_expr=waiting_alarm.PAGE_CARD)
            + ") END, "
            + backup_elig_sql + ", d.page_id IS NOT NULL, "
            "  d.roster_revision IS NOT NULL AND NOT " + _ALONE_SQL + " "
            "FROM spine.pages p "
            "LEFT JOIN LATERAL (SELECT l.page_id, l.roster_revision, "
            "    l.backup_slot FROM spine.page_deliveries l "
            "  WHERE l.tenant_id = %(t)s AND l.page_id = p.page_id OFFSET 0) d "
            "  ON TRUE "
            "WHERE p.tenant_id = %(t)s AND p.acked_at IS NULL "
            "  AND CASE WHEN d.page_id IS NULL THEN " + _UNTRIED_SQL
            + " WHEN %(frozen)s THEN FALSE "
            "    ELSE " + _ALONE_SQL + " OR d.roster_revision IS NOT NULL "
            "      AND " + _LATE_SQL + " AND "
            + _free_sql("'primary'", "1", "%(revision)s")
            + " END AND " + _OWED_SQL + " "
            "ORDER BY p.sent_at, p.page_id",
            due_params)
        due = cur.fetchall()
    primary_has_endpoint = (
        type(endpoint) is str
        and has_visible_character(endpoint))
    backup_has_endpoint = (
        type(backup_endpoint) is str
        and has_visible_character(backup_endpoint))
    due_live = _live_record_request_counts(
        conn, tenant_id=tenant_id,
        page_fallbacks={
            str(pid): ic
            for pid, kind, _cr, ic, _pe, _be, *_late in due
            if kind == RECORD_KIND and ic is not None
        })

    def first_try(page_id, subject_kind, contact_ref, item_count,
                  primary_eligible, backup_eligible, *listed):
        bound = any(listed[1:])  # the person on call's, beside the backup's
        if page_id in touched and not bound:
            return
        touched.add(page_id)
        if subject_kind == RECORD_KIND and item_count is not None:
            live_count = due_live.get(str(page_id).lower(), item_count)
            if live_count == 0:
                return
            item_count = live_count
        if bound:
            if not (primary_eligible and primary_has_endpoint):
                return  # the bound backup is the one left to text
            if page_id in theirs and endpoint == _roster_backup(
                    conn, tenant_id, theirs[page_id])[1]:
                return  # one telephone: the backup's text stays
            slot, target_endpoint = "primary", endpoint
        elif subject_kind == APPEAL_KIND:
            # Issue #730 & #3468: an unanswered-appeal page never texts a
            # contested, shield, inactive, or blank-endpoint roster seat.
            # Deliver to an eligible primary unless the page already targets an
            # eligible backup; otherwise deliver try 1 directly to an eligible
            # backup, or suppress SMS and move directly to manual_required when
            # no roster slot is eligible with a visible endpoint.
            if (primary_eligible and primary_has_endpoint
                    and not (backup_eligible and backup_has_endpoint
                             and contact_ref == backup_seat)):
                slot, target_endpoint = "primary", endpoint
            elif backup_eligible and backup_has_endpoint:
                slot, target_endpoint = "backup", backup_endpoint
            else:
                if not any(listed) and _manual_unroutable_appeal(
                        conn, tenant_id=tenant_id, page_id=page_id,
                        subject_kind=subject_kind, item_count=item_count):
                    out["manual"] += 1
                return
        else:
            # Issue #3159 & #3468: a non-appeal page never texts a departed,
            # unknown, Ruling-140 shield, or blank-endpoint roster seat.
            # Deliver to an eligible primary; otherwise fall over directly to
            # an eligible backup, or suppress SMS and move directly to
            # manual_required when no roster slot is eligible with a visible
            # endpoint.
            if primary_eligible and primary_has_endpoint:
                slot, target_endpoint = "primary", endpoint
            elif backup_eligible and backup_has_endpoint:
                slot, target_endpoint = "backup", backup_endpoint
            else:
                if not any(listed) and _manual_unroutable_appeal(
                        conn, tenant_id=tenant_id, page_id=page_id,
                        subject_kind=subject_kind, item_count=item_count):
                    out["manual"] += 1
                return
        attempt_id = uuid.uuid4()
        attempt(held=any(listed), page_id=page_id, slot=slot, try_no=1,
                revision=revision, client_ref=attempt_id,
                endpoint=target_endpoint, attempt_id=attempt_id,
                subject_kind=subject_kind, item_count=item_count)

    # New pages in the order they always had.
    try:
        for row in due:
            if not any(row[6:]):
                first_try(*row)
    except Exception as exc:
        if conn.closed:
            raise
        # As before, it ends the turn of the other new pages; the late ones
        # still have theirs.
        faults.append(exc)
    for row in due:
        # A page this very pass put on the manual list waits for the next pass.
        if any(row[6:]) and row[0] not in moved_now:
            first_try(*row)

    if not judgment.last_pass:
        late = [one for one in late
                if judgment.after_break and one[0] == _ALARM]
    if late:
        age, told, failed = _late_facts(conn, tenant_id, late)
        held_texts, began = 0, judgment.now() - judgment.late_seconds
        while late:
            if judgment.now() - began >= LATE_ROUND_SECONDS:
                out["not_attempted"] = out.get("not_attempted", 0) + len(late)
                break
            turn = _next_turn(late, age, told, failed)
            late.remove(turn)
            _place, held, one = turn
            before = {word: out.get(word, 0)
                      for word in ("not_attempted", "held")}
            accepted = out["accepted"]
            recorded = _late_turn(
                conn, out, faults, tenant_id=tenant_id,
                page_id=one["page_id"], slot=one["slot"],
                try_no=one["try_no"], in_round=True,
                attempt=functools.partial(
                    _attempt, conn, out, tenant_id=tenant_id, wire=wire,
                    wire_name=wire_name, judgment=judgment, **one))
            held_texts += held and recorded
            if held_texts >= LATE_TEXTS:
                late = [turn for turn in late if not turn[1]]
            if out["accepted"] > accepted:
                told[one["page_id"]] = True
            # The wire could not be opened, or a freeze stands by now: the
            # rest would meet the same wall, and are counted as if they had.
            wall = [word for word in before if out.get(word, 0) > before[word]]
            if wall:
                out[wall[0]] += len(late)
                break
        judgment.late_seconds = judgment.now() - began
        out["late_seconds"] = round(judgment.late_seconds, 3)
        if not judgment.last_pass:
            out["late_first_pass"] = out["late_seconds"]
    if faults:
        # The round's time still comes out of the pause. Not so with an error the
        # worker leaves its beat for (#3475), also one the server cannot name.
        if not (_about_the_world(faults[0])
                or isinstance(faults[0], psycopg.InternalError)):
            faults[0].walked = out
        raise faults[0]
    return out


class _Refused:
    """An open send the wire refused outright before writing a byte (the product's fictional-register wall): the
    intent is written and settled `refused`, as a refusal at the wire always was."""

    def send(self):
        raise SendRefused("refused")

    def close(self):
        pass


def _live_record_request_counts(
    conn, *, tenant_id: str, page_fallbacks: dict[str, int],
) -> dict[str, int]:
    """Batch-compute live unanswered counts for counted record-request pages
    inside ONE `_read_snapshot` so live `IDLE` connections return cleanly to
    `IDLE` before network I/O (`opened`) or per-page write transactions."""
    if not page_fallbacks:
        return {}
    with _read_snapshot(conn, require_repeatable_intrans=False):
        return live_counted_page_counts(
            conn, tenant_id=tenant_id, page_fallbacks=page_fallbacks)


def _live_record_request_count(
    conn, *, tenant_id: str, page_id, fallback_count: int,
) -> int:
    """Compute how many record requests carried by one counted page are still
    unanswered at send time (#1522, R12 A)."""
    counts = _live_record_request_counts(
        conn, tenant_id=tenant_id, page_fallbacks={page_id: fallback_count})
    pid = require_canonical_uuid(page_id, field="page_id")
    return counts.get(pid, fallback_count)


def _card_held(out, exc) -> None:
    """No row, no text: the page stays owed, every pass asks again, and says so."""
    out.setdefault("failed", {})
    _failed(out, exc)


def _attempt(conn, out, *, tenant_id, wire, wire_name, page_id, slot,
             try_no, revision, client_ref, endpoint, judgment, attempt_id=None,
             subject_kind=None, item_count=None):
    """The wire opened, the freeze read, intent (committed), act, fenced result.
    True once the intent was committed.

    **THE WIRE IS ASKED FIRST (#502 slice 2).** `provider.opened` connects and writes nothing. A provider that
    cannot be reached (or a request that cannot be built) is NOT a refusal: no attempt row is written, the page
    stays owed, the pass counts it `not_attempted`, and the next pass tries again; the human clocks (the stale
    seal, the backup, the manual path) run on whatever the wire does. Measured by the design's attack: a one-beat
    outage classed as a refusal lost the on-call's page for good. Once the wire is open, the record is written
    and the request follows, under the crash contract above; a page that cannot be written after all (answered,
    held by a freeze, or another worker's try) is closed unwritten.

    **THE JUDGMENT IS ASKED FIRST (#946).** Once the beat's `judgment` has
    found the provider down, or its stop is asked, the wire is not opened:
    no row, counted `not_attempted`, the page still owed. The time inside
    `opened` is this try's first wire time; a refusal there is judged by
    what `opened` raised, never by the `_Refused` stand-in."""
    if subject_kind == RECORD_KIND and item_count is not None:
        live_count = _live_record_request_count(
            conn, tenant_id=tenant_id, page_id=page_id,
            fallback_count=item_count)
        if live_count == 0:
            return
        item_count = live_count
    if judgment.closed():
        out["not_attempted"] = out.get("not_attempted", 0) + 1
        return
    try:
        waiting_alarm.card_is_free(conn, tenant_id=tenant_id, page_id=page_id,
                                   kind=subject_kind)
    except waiting_alarm.CardHeld as exc:
        _card_held(out, exc)
        return
    attempt_id = attempt_id or uuid.uuid4()
    lease_token = uuid.uuid4()
    body = _page_body(slot=slot, page_id=page_id,
                      subject_kind=subject_kind, item_count=item_count)
    refusal = None
    began = judgment.now()
    try:
        wire_open = opened(wire, endpoint=endpoint, body=body, client_ref=str(client_ref))
    except SendNotAttempted:
        _judge_phases(judgment, _phase_elapsed(began, judgment.now()), answered=False)
        out["not_attempted"] = out.get("not_attempted", 0) + 1
        return
    except SendRefused as exc:
        refusal = exc
        wire_open = _Refused()
    except OSError as exc:
        # #3471: network/timeout wire crashes (`TimeoutError`, `OSError`,
        # `ConnectionError`) report elapsed wire time to `#946` `Judgment`
        # before propagating as `RuntimeError`, while non-I/O seam faults
        # (`ValueError`, `SendAmbiguous` at open) stay outside the round
        # bound per `test_page_round_bound`.
        _judge_phases(judgment, _phase_elapsed(began, judgment.now()), answered=False)
        raise RuntimeError(f"the wire raised {type(exc).__name__}") from None
    except Exception as exc:
        raise RuntimeError(f"the wire raised {type(exc).__name__}") from None
    opened_for = _phase_elapsed(began, judgment.now())
    body_failed = False
    try:
        return _attempt_open(conn, out, tenant_id=tenant_id, wire_open=wire_open, wire_name=wire_name,
                             page_id=page_id, slot=slot, try_no=try_no, revision=revision, client_ref=client_ref,
                             attempt_id=attempt_id, lease_token=lease_token, judgment=judgment,
                             opened_for=opened_for, refusal=refusal,
                             subject_kind=subject_kind, item_count=item_count)
    except BaseException:
        body_failed = True
        raise
    finally:
        try:
            wire_open.close()
        except Exception as exc:
            if not body_failed:
                raise RuntimeError(
                    f"the wire raised {type(exc).__name__}") from None


def _attempt_open(conn, out, *, tenant_id, wire_open, wire_name, page_id, slot, try_no, revision, client_ref,
                  attempt_id, lease_token, judgment, opened_for, refusal,
                  subject_kind=None, item_count=None):
    """The intent and the send of one open try: True once its row was written,
    whatever came of the send. `opened_for` is the wire time `opened` took;
    `refusal` is what `opened` raised, if it refused. The judgment hears this
    try once, at its end (#946)."""
    def closed_unwritten():
        _judge_phases(judgment, opened_for,
                      answered=refusal is not None and _a_no(refusal))

    for _attempt in range(3):
        try:
            with conn.transaction():
                with conn.cursor() as cur:
                    _require_read_committed(
                        cur, conn=conn, default_only=False,
                        action="page delivery",
                    )
                    # #3583 / #2230: serialize against concurrent operator
                    # deactivation, Ruling-140 shield promotion, and W6-3
                    # elevation strictly BEFORE _lock_page() in canonical
                    # global acyclic lock order.
                    if not _lock_page_w63_context(
                            cur, tenant_id, page_id,
                            slot_filter=(revision, slot)):
                        closed_unwritten()
                        return
                    if _lock_page(cur, tenant_id, page_id) is None:
                        closed_unwritten()
                        return
                    if _frozen(cur, tenant_id, out):
                        out["held"] += 1
                        closed_unwritten()
                        return  # no row, no wire
                    if subject_kind == RECORD_KIND and item_count is not None:
                        pid = require_canonical_uuid(page_id, field="page_id")
                        live_now = live_counted_page_counts(
                            conn, tenant_id=tenant_id,
                            page_fallbacks={pid: item_count},
                        ).get(pid, item_count)
                        if live_now != item_count:
                            closed_unwritten()
                            return  # count changed (0 or drifted) while wire opened; no row, no wire
                    cur.execute(
                        "INSERT INTO spine.page_delivery_attempts (tenant_id, "
                        "attempt_id, page_id, slot, try_no, roster_revision, "
                        "client_ref, wire, state, lease_token, lease_until, "
                        "created_at) "
                        "SELECT p.tenant_id, %(attempt_id)s, p.page_id, %(slot)s, "
                        "       %(try_no)s, %(revision)s, %(client_ref)s, "
                        "       %(wire_name)s, 'submitting', %(lease_token)s, "
                        "       now() + %(lease)s, clock_timestamp() "
                        "FROM spine.pages p "
                        "LEFT JOIN spine.page_deliveries d "
                        "  ON d.tenant_id = p.tenant_id AND d.page_id = p.page_id "
                        "WHERE p.tenant_id = %(t)s "
                        "  AND p.page_id = %(page_id)s AND p.acked_at IS NULL "
                        # Issues #730, #2230 & #3159: delivery intent never admits a
                        # departed, unknown, shield, or W6-3-implicated roster seat on
                        # either slot (nor a contested seat on an appeal page).
                        "  AND EXISTS (SELECT 1 FROM spine.oncall_roster r WHERE "
                        "    r.tenant_id = %(t)s AND r.revision = %(revision)s "
                        "    AND r.slot = %(slot)s AND ("
                        "      CASE WHEN p.subject_kind = %(appeal_kind)s THEN ("
                        + _appeal_seat_eligible_sql("r.seat_ref", "p.subject_id",
                                                    card_id_expr="p.card_id")
                        + ") ELSE ("
                        + _non_appeal_seat_eligible_sql("r.seat_ref",
                                                        card_id_expr=waiting_alarm.PAGE_CARD)
                        + ") END) AND " + _rings_sql("r")
                        + " AND (%(try_no)s = 2 OR NOT "
                        + _replaced_sql("r") + ")) "
                        # WHO MAY BE TEXTED, asked again under the page's lock.
                        "  AND " + _OWED_SQL
                        + " AND " + _free_sql("%(slot)s", "%(try_no)s",
                                              "%(revision)s")
                        + " AND CASE "
                        "    WHEN d.page_id IS NULL "
                        "      THEN %(try_no)s = 2 OR " + _UNTRIED_SQL
                        + " WHEN %(try_no)s = 2 "
                        "      THEN %(slot)s = 'backup' OR " + _AGAIN_SQL + " "
                        # DRAFT (ruling 339): ACK and the page lock govern late
                        # intent; a recorded manual claim does not count as ACK.
                        "    WHEN %(slot)s = 'backup' "
                        "      AND d.roster_revision = %(revision)s "
                        "      THEN NOT " + _ALONE_SQL
                        # Issues #730 & #3159: with no backup bound and nobody
                        # tried, either place, whichever may be texted.
                        + " ELSE " + _ALONE_SQL
                        + "   OR %(slot)s = 'primary' "
                        "        AND d.roster_revision IS NOT NULL "
                        "        AND " + _LATE_SQL + " END "
                        "ON CONFLICT ON CONSTRAINT page_delivery_one_try DO NOTHING "
                        "RETURNING attempt_id",
                        {"t": tenant_id, "attempt_id": attempt_id, "slot": slot,
                         "try_no": try_no, "revision": revision,
                         "client_ref": client_ref, "wire_name": wire_name,
                         "lease_token": lease_token, "lease": LEASE,
                         "page_id": page_id, "appeal_kind": APPEAL_KIND,
                         "non_contested": _NON_CONTESTED_ACTS})
                    if cur.fetchone() is None:
                        closed_unwritten()
                        return  # answered, or another worker holds this try
            break
        except _AppealCardSetChanged:
            continue
        except waiting_alarm.CardHeld as exc:
            closed_unwritten()
            _card_held(out, exc)
            return
    else:
        closed_unwritten()
        return
    began = judgment.now()
    try:
        provider_ref = wire_open.send()
        if _valid_provider_ref(provider_ref):
            outcome, answered = "accepted", True
        else:
            provider_ref, outcome, answered = None, "unknown", False
    except SendRefused as exc:
        provider_ref, outcome = None, "refused"
        answered = _a_no(refusal if refusal is not None else exc)
    except (SendAmbiguous, SendNotAttempted):
        provider_ref, outcome, answered = None, "unknown", False
    except OSError as exc:
        # #3471: network/timeout wire crashes report elapsed wire time to
        # `#946` `Judgment` before propagating as `RuntimeError`, preserving
        # `test_page_round_bound`'s seam-fault distinction for non-OSError.
        _judge_phases(judgment, opened_for,
                      _phase_elapsed(began, judgment.now()), answered=False)
        raise RuntimeError(f"the wire raised {type(exc).__name__}") from None
    except Exception as exc:
        raise RuntimeError(f"the wire raised {type(exc).__name__}") from None
    _judge_phases(judgment, opened_for,
                  _phase_elapsed(began, judgment.now()), answered=answered)
    if _settle(conn, tenant_id=tenant_id, attempt_id=attempt_id,
               lease_token=lease_token, outcome=outcome,
               provider_ref=provider_ref) is not None:
        out["sent"] = out.get("sent", 0) + 1
        out[outcome] = out.get(outcome, 0) + 1
    return True


def _settle(conn, *, tenant_id, attempt_id, lease_token, outcome,
            provider_ref):
    """The fenced result and its seal, one transaction. `lease_token=None`
    is the declared-unknown fence (the lease ran out on the database
    clock). Returns the page id if a row moved, else None."""
    fence = ("a.lease_until < now()" if lease_token is None
             else "a.lease_token = %s")
    args = (outcome, provider_ref, tenant_id, attempt_id) + (
        () if lease_token is None else (lease_token,))
    with conn.transaction():
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.page_delivery_attempts a SET state = %s, "
                "observed_at = now(), provider_ref = %s, "
                "lease_token = NULL, lease_until = NULL "
                "WHERE a.tenant_id = %s AND a.attempt_id = %s "
                "  AND a.state = 'submitting' AND " + fence + " "
                "RETURNING a.page_id, a.slot, a.try_no, a.wire, "
                "          a.roster_revision", args)
            row = cur.fetchone()
            if row is None:
                return None
            page_id, slot, try_no, wire_name, revision = row
            cur.execute(
                "SELECT p.card_id, r.seat_ref FROM spine.pages p "
                "JOIN spine.oncall_roster r ON r.tenant_id = p.tenant_id "
                "  AND r.revision = %s AND r.slot = %s "
                "WHERE p.tenant_id = %s AND r.tenant_id = %s "
                "  AND p.page_id = %s",
                (revision, slot, tenant_id, tenant_id, page_id))
            card_id, seat_ref = cur.fetchone()
            payload = {"page_id": str(page_id),
                       "attempt_id": str(attempt_id), "slot": slot,
                       "seat_ref": seat_ref, "wire": wire_name,
                       "outcome": outcome, "try_no": try_no,
                       "_actor": _ACTOR}
            if card_id is None:
                # card_scope's card-free arm: a fold-quarantine page.
                payload["scope"] = "system"
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, %s, %s, %s)",
                (tenant_id, card_id, "page.delivery_attempted",
                 json.dumps(payload)))
    return page_id
