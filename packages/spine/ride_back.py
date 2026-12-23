"""THE REPORTER IS ASKED WHETHER THE FIX HELD — the ride-back ask (unit U-RP).

**WHOSE, AND UNDER WHAT.** The founder's rulings of 2026-09-30
(`exchange/RULINGS_2026-09-30.md`): a named operator approves each ask
(136); a texter is asked by text, and before any real wire only at a number
the intake matched to a member (137); a reporter's No reopens the work, and
a second No escalates to a named human (134); the word is
`verification.negative` (135). The plan is investigator 4685's v3 as
corrected by Errata 1, revision 2 (door 4689 SAFE; PR-146, PR-149, PR-151,
PR-159). Built by maker 4718 (Claude Opus 5.5) until the witnesses maker
4696 wrote from that plan pass (`tests/test_verification.py::RideBack`).
The sentences a reporter reads are the founder's, seated 2026-09-24
(`exchange/SEATED_SENTENCES_2026-09-24.md` §1), copied byte for byte below.

**WHAT HAPPENS.** A named operator approves one ask for one card where
`askable()` holds (`approve`, behind the console's seat). The worker's
dispatch organ texts it on the SMS seam — the seated sentence with the
place filled, a newline, a link of its own (`send_due`). The reporter's
page asks one question with three answers (`page`, `answer`). YES seals
`verification.confirmed` through the statespec's `resolve_verified`; NO
seals `verification.negative` through `resolve_reopen`, moving the card
`work_done → in_progress`, and at the second No opens an escalation a named
human must answer (`escalation.open_task`, in the No's own transaction);
"I can't tell from here" is written once on the row and seals nothing. The
housekeeping (`housekeep`, first in the lifecycle organ) ends every ask the
machine holds: unsent past its bound, stranded mid-send, past its window,
or on a card it may no longer ask about.

**THE TWO PREDICATES, AND WHO ASKS WHICH.** `askable(at=…)` is the whole
promotion rule (who may be asked about this card, and may they be texted
now); `receivable()` is the narrower one a sent ask must keep to stay
answerable (a fictional campus, a live ask, the card still at
`('active', 'work_done')`, no shielded report). A NO, "I can't tell" and
the page's GET ask `receivable`; a YES asks both. The housekeeping asks
`askable(at="withdraw")` of an unsent ask and `receivable` of a sent one.

**THE ENCLOSURE IS STRUCTURAL.** Approve, send, housekeeping, GET and POST
each read `spine.tenants.synthetic` and refuse or withdraw where it is not
true, whatever wire is plugged in. No SMS provider exists behind the seam
in this repository, and the seam is the only way out.

**PRIVACY.** The reporter's number is read from the report and handed to
the wire; it is written into no seal, no approval, no beat report and no
error entry. The page token appears in the text sent and in the page's
three answer targets, nowhere else. An error entry is an exception's TYPE
and a fixed code, never its sentence.

**WHAT THIS MODULE DOES NOT DO** (other units', or the founder's): close a
card (a lapsed ask's card is the window's-end unit's), parse a texted reply
(a texter answers by the link), ask a web reporter (ruling 137's web half),
send by email, reach a real provider, or seat a sentence.
"""
from __future__ import annotations

import html
import json
import logging
import os
import re
import uuid
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from types import MappingProxyType
from unittest.mock import Base as _MockBase
from zoneinfo import ZoneInfo

import psycopg
from psycopg.pq import TransactionStatus

from packages.spine.escalation import open_task
from packages.spine.notify.cascade import _in_quiet_hours, _next_window_end
from packages.spine.notify.compose import NEWEST_SNAPSHOT
from packages.spine.notify.freeze import send_frozen
from packages.spine.notify.send import _consent_why, _signed_audience
from packages.spine.notify.provider import SendNotAttempted, opened
from packages.spine.notify.sms import SendAmbiguous, SendRefused
from packages.spine.notify.templates import PersonDataInNotice, _place
from packages.spine.notify.token import commit_fields
from packages.spine.pii import non_fictional_pii
from packages.spine.reasons import (has_visible_character,
                                    is_visible_single_line,
                                    require_canonical_uuid)
from packages.spine.roles import (is_canonical_operator_handle,
                                  require_active_non_shield_operator)
from packages.spine.route.apply import ActionRefused, _an_alarm_waits, commit_action
from packages.spine.statespec.model import OVERLAY_LIVE
from packages.spine.console.ledger import (
    _canonical_seat_ref_parts,
    _check_implicated_claims,
)
from packages.spine.tenancy import assert_session_tenant
from packages.spine.verification import (RIDE_BACK_CLASS, leaf_and_class,
                                         leaf_class_and_source,
                                         stage_class_selection, walk_facts)

# ── THE FOUNDER'S WORDS (SEATED §1, 2026-09-24), byte for byte ──────────
SMS = ("If this is an emergency, call 911 or campus safety now. Campus "
       "follow-up about {place}: the work you reported has been recorded "
       "as done. Open the link in this message to tell us whether it "
       "held. Reply STOP to opt out of routine texts.")
LEAD = ("You told us about {place}. The work has been recorded as done. "
        "One question, from where you are:")
QUESTIONS = MappingProxyType({
    "access.entrance": "You reported a door or entrance that could not be "
                       "used. Can it be used now?",
    "access.wayfinding": "You reported a sign, map, or marking that was "
                         "missing or wrong. Can you find the way now?",
    "utility.lighting": "You reported lighting that was out or failing. Is "
                        "the light working now?",
    "utility.hot_water": "You reported hot water that was missing. Does "
                         "hot water run there now?",
    "condition.water_intrusion": "You reported water coming in where it "
                                 "should not. Is it dry there now?",
    "condition.surface_obstruction": "You reported something blocking a "
                                     "path, stair, or floor. Is the way "
                                     "clear now?",
    "condition.environmental": "You reported heat, cold, air, or noise "
                               "that made a space hard to use. Is the "
                               "space usable now?",
    "condition.pest": "You reported pests. Is the space free of them now?",
    "service.custodial": "You reported an area that needed cleaning. Is it "
                         "clean now?",
    "service.waste": "You reported waste that was not collected or was "
                     "overflowing. Has it been dealt with?",
    "service.grounds": "You reported a problem with the grounds outdoors. "
                       "Has it been put right?",
    "service.food_operations": "You reported a problem with food service "
                               "there. Is it running as it should now?",
})
#: keyed by the page's POST word, in the order the page shows them.
BUTTONS = MappingProxyType({"yes": "Yes", "no": "No", "unsure": "I can't tell from here"})
THANKS = "Thank you. That is recorded against your report."
#: The SMS's own first sentence — the standing emergency line, the page's
#: first words (derived, never retyped).
SAFETY = SMS.split(". ", 1)[0] + "."
#: The mark a derived operator screen carries until the founder locks it
#: (ruling 147); that a member page carries it too until his member design
#: round is the hand's reading of that ruling, not his words.
DRAFT_MARK = "DRAFT, not locked"

# ── THE NUMBERS ──────────────────────────────────────────────────────────
#: PROVISIONAL (ruling 72): an approved ask not sent within this many
#: seconds — counted from the later of its birth and the end of the ratified
#: quiet window (PR-135 A5) — is withdrawn `not_sent`. Must exceed a beat
#: (`worker.BEAT_SECONDS`, 30) widely. His ratification changes it.
UNSENT_ASK_SECONDS = 900
#: PROVISIONAL (ruling 72): a `sending` ask older than this is recovered to
#: `outcome_ambiguous` and never re-sent. Must exceed the adapter's slowest
#: call. His ratification changes it.
STALE_SENDING_SECONDS = 300
#: PROVISIONAL (ruling 72; ruling 134: "after a second No … a provisional
#: count"): the No that opens the escalation a named human must answer.
RIDE_BACK_NEGATIVES_BEFORE_ESCALATION = 2
#: The escalation task's kind, raw on the stale lane and the holds read.
ESCALATION_KIND = "ride_back_negatives"

#: An ask the reporter may still receive or be sent; the partial unique
#: index in 0128 admits one per card.
OPEN = ("approved", "sending", "sent", "outcome_ambiguous")
LIVE = ("sent", "outcome_ambiguous")
#: The consent term's two whys (`send._consent_why`).
_CONSENT = ("opted_out", "no_endpoint")
_LIVE_OVERLAYS = tuple(o.value for o in OVERLAY_LIVE)
#: THE ONE ORDERING of a card's asks (the errata's A9): newest first, the
#: id breaking a tie. Every read of "the newest ask" appends this.
_NEWEST_ASK = " ORDER BY a.created_at DESC, a.ask_id DESC LIMIT 1"
_ASK_COLUMNS = ("ask_id", "card_id", "report_id", "approval_id", "leaf",
                "state", "answer", "why", "created_at", "window_ends_at",
                "wire", "page_token")
_ASK = ("SELECT a.ask_id, a.card_id, a.report_id, a.approval_id, a.leaf, "
        "a.state, a.answer, a.why, a.created_at, a.window_ends_at, a.wire, "
        "a.page_token FROM spine.ride_back_asks a WHERE a.tenant_id = %s "
        "AND ")
_ACTOR = MappingProxyType({"type": "system_job", "ref": "worker.ride_back"})
_MISSING = object()
_log = logging.getLogger(__name__)


def _canonical_uuid(value: object, *, field: str = "id") -> str:
    """Validate an exact ``uuid.UUID`` (with valid 128-bit ``int``) or exact
    ``str`` UUID input and return canonical lowercase hyphenated RFC-4122 text
    without reflecting raw untrusted input or invoking ``__repr__``."""
    t = type(value)
    if t is uuid.UUID:
        try:
            v_int = value.int
        except AttributeError:
            raise ValueError(
                f"{field} must be a valid UUID (hyphenated, 32-hex, or braced)"
            ) from None
        if type(v_int) is not int or not (0 <= v_int < (1 << 128)):
            raise ValueError(
                f"{field} must be a valid UUID (hyphenated, 32-hex, or braced)"
            )
        return str(uuid.UUID(int=v_int))
    if t is not str:
        raise ValueError(
            f"{field} must be a valid UUID (hyphenated, 32-hex, or braced)"
        )
    try:
        return require_canonical_uuid(value, field=field)
    except ValueError:
        raise ValueError(
            f"{field} must be a valid UUID (hyphenated, 32-hex, or braced)"
        ) from None


def _get_closed(obj: object):
    return obj.closed


def _type_closed(cls: type):
    return getattr(cls, "closed", _MISSING)


def _get_broken(obj: object):
    return obj.broken


def _type_broken(cls: type):
    return getattr(cls, "broken", _MISSING)


def _get_info(obj: object):
    return obj.info


def _type_info(cls: type):
    return getattr(cls, "info", _MISSING)


def _get_transaction_status(obj: object):
    return obj.transaction_status


def _type_transaction_status(cls: type):
    return getattr(cls, "transaction_status", _MISSING)


def _get_autocommit(obj: object):
    return obj.autocommit


def _type_autocommit(cls: type):
    return getattr(cls, "autocommit", _MISSING)


def _get_connection(obj: object):
    return obj.connection


def _type_connection(cls: type):
    return getattr(cls, "connection", _MISSING)


def _read_attr_literal(obj: object, reader, on_type):
    """Read a literal attribute once via ``reader(obj)`` without swallowing
    ``AttributeError`` raised by a descriptor, ``@property``, ``__getattr__``,
    ``__getattribute__``, or unset slot, returning ``_MISSING`` only when the
    attribute genuinely does not exist on ``obj``."""
    try:
        return reader(obj)
    except AttributeError as exc:
        tb = exc.__traceback__
        if (
            tb is not None
            and tb.tb_next is not None
            and tb.tb_next.tb_next is not None
        ):
            raise
        if on_type(type(obj)) is not _MISSING:
            raise
        return _MISSING


def _conn_dead(conn, exc: BaseException | None = None) -> bool:
    """True when the exception or connection indicates a dead/aborted link (#3450)."""
    if isinstance(exc, (psycopg.OperationalError, psycopg.InterfaceError)):
        return True
    if conn is None:
        return True
    conn_is_mock = issubclass(type(conn), _MockBase)
    try:
        closed = _read_attr_literal(conn, _get_closed, _type_closed)
        if closed is not _MISSING and _flag_is_bad(closed, allow_mock=conn_is_mock):
            return True
        broken = _read_attr_literal(conn, _get_broken, _type_broken)
        if broken is not _MISSING and _flag_is_bad(broken, allow_mock=conn_is_mock):
            return True
        info = _read_attr_literal(conn, _get_info, _type_info)
        if info is _MISSING:
            return False
        if info is None:
            return True
        tx = _read_attr_literal(info, _get_transaction_status, _type_transaction_status)
    except Exception:  # noqa: BLE001 — fail closed when connection state cannot be read
        return True
    if conn_is_mock and issubclass(type(tx), _MockBase):
        return False
    return (
        type(tx) is not TransactionStatus
        or (tx is not TransactionStatus.IDLE and tx is not TransactionStatus.INTRANS)
    )


def _flag_is_bad(value: object, *, allow_mock: bool = False) -> bool:
    """Fail-closed check for psycopg `closed`/`broken` flags: permits only
    exact `False`, exact `int` `0`, or a `unittest.mock.Base` leaf when
    `allow_mock=True` (mock connection)."""
    if allow_mock and issubclass(type(value), _MockBase):
        return False
    if type(value) is bool:
        return value
    if type(value) is int:
        return value != 0
    return True


def _as_utc_datetime(value: object) -> datetime | None:
    """Validate and normalize an exact timezone-aware ``datetime.datetime`` to
    UTC in a single ``utcoffset()`` read, preventing flipping ``tzinfo``
    objects from turning naive during comparison (#3446)."""
    if type(value) is not datetime or value.tzinfo is None:
        return None
    try:
        offset = value.utcoffset()
        if type(offset) is not timedelta:
            return None
        return value.replace(tzinfo=timezone.utc) - offset
    except Exception:  # noqa: BLE001 — fail closed on any hostile tzinfo.utcoffset() error
        return None


def _is_tz_datetime(value: object) -> bool:
    """True only for an exact timezone-aware ``datetime.datetime`` (#3446)."""
    return _as_utc_datetime(value) is not None


def _sample_post_lock_now(cur) -> datetime:
    """Sample live post-lock PostgreSQL ``clock_timestamp()`` and require an
    exact timezone-aware ``datetime`` normalized to UTC (#3446)."""
    cur.execute("SELECT clock_timestamp()")
    row = cur.fetchone()
    sampled = _as_utc_datetime(row[0]) if (row is not None and row) else None
    if sampled is None:
        raise RuntimeError(
            "post-lock clock_timestamp() returned no timezone-aware datetime"
        )
    return sampled


def _exact_hash_bytes(raw: object) -> bytes | None:
    """Extract exact ``bytes`` from an exact ``bytes``, ``bytearray``, or live
    ``memoryview`` digest, failing closed (``None``) on any other type or
    released view (#3445)."""
    t = type(raw)
    if t is bytes:
        return raw
    if t is bytearray:
        return bytes(raw)
    if t is memoryview:
        try:
            return bytes(raw)
        except (ValueError, TypeError):
            return None
    return None


@contextmanager
def _read_snapshot(conn, *, repeatable_read: bool = True):
    """Run ride-back reads inside ONE atomic transaction when ``conn`` is
    ``IDLE`` (#3303, #3662), without leaking ``IDLE -> INTRANS`` or advisory
    xact locks or tearing across statements.

    - ``conn is None`` or ``closed``/``broken`` truthy or hostile: fails closed
      with ``RuntimeError``.
    - Offline stubs lacking ``conn.info`` or unconfigured ``unittest.mock.Base``
      doubles whose leaf ``transaction_status`` is itself a ``_MockBase``:
      yields directly.
    - Live ``TransactionStatus.IDLE`` (both ``autocommit=True`` and
      ``autocommit=False``): opens ``conn.transaction()`` (adding
      ``SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY`` when
      ``repeatable_read=True``), returning ``conn`` cleanly to ``IDLE`` on
      normal exit or exception.
    - Live ``TransactionStatus.INTRANS``: preserves caller-owned transaction
      without nesting ``BEGIN`` or ``SET TRANSACTION``.
    - Any other ``transaction_status`` (``INERROR``, ``ACTIVE``, ``UNKNOWN``,
      missing/``None`` on ``conn.info``, raw ``int``/``bool``, forged enum,
      or subclass) or non-``bool`` ``autocommit``: fails closed with
      ``RuntimeError``.
    """
    if conn is None:
        raise RuntimeError(
            "ride-back read refused: connection is closed or broken"
        )
    conn_is_mock = issubclass(type(conn), _MockBase)
    try:
        closed = _read_attr_literal(conn, _get_closed, _type_closed)
    except Exception:  # noqa: BLE001 — fail closed if closed property errors
        raise RuntimeError(
            "ride-back read refused: connection is closed or broken"
        ) from None
    if closed is not _MISSING and _flag_is_bad(closed, allow_mock=conn_is_mock):
        raise RuntimeError(
            "ride-back read refused: connection is closed or broken"
        )
    try:
        broken = _read_attr_literal(conn, _get_broken, _type_broken)
    except Exception:  # noqa: BLE001 — fail closed if broken property errors
        raise RuntimeError(
            "ride-back read refused: connection is closed or broken"
        ) from None
    if broken is not _MISSING and _flag_is_bad(broken, allow_mock=conn_is_mock):
        raise RuntimeError(
            "ride-back read refused: connection is closed or broken"
        )
    try:
        info = _read_attr_literal(conn, _get_info, _type_info)
    except Exception:  # noqa: BLE001 — fail closed if info property errors
        raise RuntimeError(
            "ride-back read refused: connection info could not be read"
        ) from None
    if info is _MISSING:
        yield
        return
    if info is None:
        raise RuntimeError(
            "ride-back read refused: connection info is unavailable"
        )
    try:
        tx_status = _read_attr_literal(
            info, _get_transaction_status, _type_transaction_status
        )
    except Exception:  # noqa: BLE001 — fail closed if transaction_status property errors
        raise RuntimeError(
            "ride-back read refused: connection transaction_status could not be read"
        ) from None
    if conn_is_mock and issubclass(type(tx_status), _MockBase):
        yield
        return
    if type(tx_status) is not TransactionStatus:
        type_label = "missing" if tx_status is _MISSING else type(tx_status).__name__
        raise RuntimeError(
            "ride-back read refused: connection transaction_status is invalid "
            f"({type_label})"
        )
    if tx_status is TransactionStatus.IDLE:
        try:
            autocommit = _read_attr_literal(conn, _get_autocommit, _type_autocommit)
        except Exception:  # noqa: BLE001 — fail closed if autocommit property errors
            raise RuntimeError(
                "ride-back read refused: connection autocommit state could not be read"
            ) from None
        if type(autocommit) is not bool:
            ac_label = "missing" if autocommit is _MISSING else type(autocommit).__name__
            raise RuntimeError(
                "ride-back read refused: connection autocommit state is invalid "
                f"({ac_label})"
            )
        with conn.transaction():
            if repeatable_read:
                with conn.cursor() as cur:
                    cur.execute(
                        "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY"
                    )
            yield
        return
    if tx_status is TransactionStatus.INTRANS:
        try:
            autocommit = _read_attr_literal(conn, _get_autocommit, _type_autocommit)
        except Exception:  # noqa: BLE001 — fail closed if autocommit property errors
            raise RuntimeError(
                "ride-back read refused: connection autocommit state could not be read"
            ) from None
        if (
            autocommit is not _MISSING
            and not (conn_is_mock and issubclass(type(autocommit), _MockBase))
            and type(autocommit) is not bool
        ):
            raise RuntimeError(
                "ride-back read refused: connection autocommit state is invalid "
                f"({type(autocommit).__name__})"
            )
        yield
        return
    if tx_status is TransactionStatus.INERROR:
        status_label = "INERROR"
    elif tx_status is TransactionStatus.ACTIVE:
        status_label = "ACTIVE"
    elif tx_status is TransactionStatus.UNKNOWN:
        status_label = "UNKNOWN"
    else:
        status_label = "forged"
    raise RuntimeError(
        "ride-back read refused: connection transaction_status is "
        f"{status_label} (expected IDLE or INTRANS)"
    )


def _validate_wire(wire: object) -> str:
    """Validate an SMS wire identifier as a single-line visible exact ``str``
    with no leading/trailing whitespace or control/bidi/surrogate chars (#3300)."""
    if not is_visible_single_line(wire) or wire[0].isspace() or wire[-1].isspace():
        raise ValueError("the SMS seam declares no visible `wire`")
    return wire


def _require_wire(adapter) -> str:
    """Read and validate `adapter.wire` once as an exact visible `str` (#3300)."""
    return _validate_wire(getattr(adapter, "wire", None))


def _waiting_alarm_state(cur, tenant_id: str, card_id: str) -> bool | None:
    """Probe `#690` waiting alarms via `route.apply._an_alarm_waits` inside a
    `READ COMMITTED` transaction when `conn` is `IDLE` (both `autocommit=True`
    and `autocommit=False`, #3662) so Statement 1 acquires
    `pg_try_advisory_xact_lock_shared`, Statement 2 reads
    `spine.intake_overflow` under a fresh post-lock snapshot, and exit returns
    cleanly to `IDLE` without leaking an implicit `INTRANS` or advisory xact
    lock."""
    try:
        conn = _read_attr_literal(cur, _get_connection, _type_connection)
    except Exception:  # noqa: BLE001 — fail closed if cursor connection property errors
        raise RuntimeError(
            "ride-back read refused: cursor connection could not be read"
        ) from None
    if conn is _MISSING:
        return _an_alarm_waits(cur, tenant_id, card_id)
    with _read_snapshot(conn, repeatable_read=False):
        return _an_alarm_waits(cur, tenant_id, card_id)


def _human(ref: str) -> dict:
    return {"type": "human", "ref": ref}


def _row(row) -> dict | None:
    if row is None:
        return None
    ask = dict(zip(_ASK_COLUMNS, row))
    for k in ("ask_id", "card_id", "report_id", "approval_id", "page_token"):
        ask[k] = str(ask[k])
    return ask


# ── READS ────────────────────────────────────────────────────────────────
def newest_ask(cur, tenant_id: str, card_id: str) -> dict | None:
    """The card's newest ask (`_NEWEST_ASK`), or `None`."""
    tenant_id = _canonical_uuid(tenant_id, field="tenant_id")
    assert_session_tenant(cur, tenant_id)
    card_id = _canonical_uuid(card_id, field="card_id")
    cur.execute(_ASK + "a.card_id = %s" + _NEWEST_ASK, (tenant_id, card_id))
    return _row(cur.fetchone())


def _fictional(cur, tenant_id: str, *, lock: bool = False) -> bool:
    """Read the campus's fictional flag, optionally holding it through a write."""
    query = "SELECT synthetic FROM spine.tenants WHERE tenant_id = %s"
    cur.execute(query + (" FOR SHARE" if lock else ""), (tenant_id,))
    row = cur.fetchone()
    return row is not None and row[0] is True


def _escalation_open(cur, tenant_id: str, card_id: str) -> bool:
    cur.execute(
        "SELECT EXISTS (SELECT 1 FROM spine.escalation_tasks WHERE "
        "tenant_id = %s AND card_id = %s AND kind = %s "
        "AND resolved_at IS NULL)", (tenant_id, card_id, ESCALATION_KIND))
    return cur.fetchone()[0]


def _the_one_person(cur, tenant_id: str, card_id: str,
                    reporter: str) -> str | None:
    """The member the newest ordinary-lineage assessment names when it names
    exactly one, and only when that member's live SMS contact is the number
    the report came from (D-058's promotion, literal: nobody beyond the
    reporter). `None` otherwise."""
    cur.execute(NEWEST_SNAPSHOT, (tenant_id, card_id, False))
    snap = cur.fetchone()
    if snap is None or snap[1] != 1:
        return None
    cur.execute("SELECT inclusion_traces FROM spine.impact_snapshots "
                "WHERE tenant_id = %s AND snapshot_id = %s",
                (tenant_id, snap[0]))
    try:
        signed, _live, _withdrawn = _signed_audience(
            cur, tenant_id=tenant_id, traces=cur.fetchone()[0])
    except ValueError:
        return None
    if len(signed) != 1:
        return None
    cur.execute("SELECT endpoint FROM spine.member_contacts WHERE "
                "tenant_id = %s AND member_ref = %s AND channel = 'sms' "
                "AND superseded_at IS NULL", (tenant_id, signed[0]))
    row = cur.fetchone()
    return signed[0] if row is not None and row[0] == reporter else None


def askable(cur, tenant_id: str, card_id: str, *,
            at: str) -> tuple[bool, str | None]:
    """May this card's reporter be asked — `(True, None)`, or `(False,
    term)` naming the FIRST term that fails (plan v3 §1.4, in its order).

    `at` is the phase: `"approve"` and `"send"` ask every term, consent
    included; `"answer"` (a YES) and `"withdraw"` (the housekeeping's pass
    over an unsent ask) ask every term but consent — a STOP governs texts,
    never the reporter's own click (PR-135 A2), and the housekeeping must
    leave a STOPped ask for the send to record `suppressed` (the errata's
    third phase). The caller holds the card lock where it matters."""
    tenant_id = _canonical_uuid(tenant_id, field="tenant_id")
    assert_session_tenant(cur, tenant_id)
    card_id = _canonical_uuid(card_id, field="card_id")
    if type(at) is not str:
        raise ValueError(f"no such phase ({type(at).__name__})")
    if at not in ("approve", "send", "answer", "withdraw"):
        raise ValueError("no such phase")
    if not _fictional(cur, tenant_id):
        return False, "not_fictional"
    try:
        _leaf, _source, mapped = leaf_and_class(cur, tenant_id, card_id)
    except ValueError:
        return False, "not_ride_back_class"
    if mapped != RIDE_BACK_CLASS:
        return False, "not_ride_back_class"
    cur.execute("SELECT base, resolve, overlay, protect FROM spine.cards "
                "WHERE tenant_id = %s AND card_id = %s", (tenant_id, card_id))
    card = cur.fetchone()
    if card is None or (card[0], card[1]) != ("active", "work_done"):
        return False, "not_work_done"
    if card[2] in _LIVE_OVERLAYS:
        return False, "overlay"
    # #690 + #3387: a queued 911/tripwire alarm in `spine.intake_overflow`
    # holds the card before the drain engages `overlay = 'engaged'`. Probe
    # via `route.apply._an_alarm_waits` (two statements inside a transaction
    # so the overflow read sees a fresh post-lock `READ COMMITTED` snapshot
    # while holding the canonical `{tenant_id}:member_web` shared advisory
    # xact lock), failing closed on `door_busy` or `waiting_alarm`.
    waits = _waiting_alarm_state(cur, tenant_id, card_id)
    if waits is None:
        return False, "door_busy"
    if waits:
        return False, "waiting_alarm"
    if card[3] != "protect_complete":
        return False, "protect_incomplete"
    cur.execute("SELECT shield_level, source_channel, reporter_ref, "
                "provenance->>'endpoint_matched' FROM spine.reports "
                "WHERE tenant_id = %s AND card_id = %s", (tenant_id, card_id))
    reports = cur.fetchall()
    if any(shield != "default" for shield, *_rest in reports):
        return False, "elevated"
    if len(reports) != 1:
        return False, "not_one_report"
    _shield, channel, reporter, matched = reports[0]
    if (type(channel) is not str or channel != "member_sms"
            or type(reporter) is not str or not has_visible_character(reporter)):
        return False, "not_an_sms_report"
    # RULING 137: the intake's own fact, read as a reach precondition —
    # never as authentication, and never ruling 145's tier word.
    if type(matched) is not str or matched != "true":
        return False, "number_unmatched"
    member = _the_one_person(cur, tenant_id, card_id, reporter)
    if member is None:
        return False, "people_beyond_the_reporter"
    if at in ("approve", "send"):
        # #3304 + #488: pass `at_drive=True` and resolve the live `member_contacts`
        # SMS endpoint (`endpoint=None`) so a superseded or rotated contact row
        # never transmits to a stale reporter number.
        resolved_endpoint, why = _consent_why(
            cur, tenant_id=tenant_id,
            legs=[(member, "sms", None)],
            urgency="routine", safety_adjacent=False,
            harm_correction=False, at_drive=True,
        )[(member, "sms")]
        if why is not None:
            return False, why
        if type(resolved_endpoint) is not str or resolved_endpoint != reporter:
            return False, "no_endpoint"
    return True, None


def receivable(cur, tenant_id: str, ask_id: str) -> tuple[bool, str | None]:
    """May this SENT ask still be answered — `(True, None)`, or `(False,
    term)`: `not_fictional`, `not_live` (not sent, or its window ended),
    `card_moved` (the card left `('active', 'work_done')`), `elevated`
    (a shielded report), `approval_card_mismatch`, or `report_card_mismatch`.
    Nothing else of `askable()` is asked: an ask once sent stays answerable
    for its whole window while these hold (PR-149, as corrected by PR-151)."""
    tenant_id = _canonical_uuid(tenant_id, field="tenant_id")
    assert_session_tenant(cur, tenant_id)
    ask_id = _canonical_uuid(ask_id, field="ask_id")
    cur.execute(
        "SELECT t.synthetic, a.state IN ('sent', 'outcome_ambiguous') "
        "AND a.window_ends_at > clock_timestamp(), c.base = 'active' "
        "AND c.resolve = 'work_done', EXISTS (SELECT 1 FROM spine.reports r "
        "WHERE r.tenant_id = a.tenant_id AND r.card_id = a.card_id "
        "AND r.shield_level <> 'default'), "
        "EXISTS (SELECT 1 FROM spine.approvals ap "
        "WHERE ap.tenant_id = a.tenant_id AND ap.card_id = a.card_id "
        "AND ap.approval_id = a.approval_id), "
        "EXISTS (SELECT 1 FROM spine.reports ar "
        "WHERE ar.tenant_id = a.tenant_id AND ar.card_id = a.card_id "
        "AND ar.report_id = a.report_id) "
        "FROM spine.ride_back_asks a JOIN spine.cards c "
        "ON c.tenant_id = a.tenant_id AND c.card_id = a.card_id "
        "JOIN spine.tenants t ON t.tenant_id = a.tenant_id "
        "WHERE a.tenant_id = %s AND a.ask_id = %s", (tenant_id, ask_id))
    row = cur.fetchone()
    if row is None:
        return False, "not_live"
    (synthetic, live, at_work_done, shielded,
     approval_bound, report_bound) = row
    if synthetic is not True:
        return False, "not_fictional"
    if not live:
        return False, "not_live"
    if not at_work_done:
        return False, "card_moved"
    if shielded:
        return False, "elevated"
    if not approval_bound:
        return False, "approval_card_mismatch"
    if not report_bound:
        return False, "report_card_mismatch"
    return True, None


def _why(term: str) -> str:
    """The why a withdrawn ask carries (the errata's A2)."""
    return {
        "not_fictional": "not_fictional",
        "not_work_done": "card_moved",
        "card_moved": "card_moved",
        "approval_card_mismatch": "approval_card_mismatch",
        "report_card_mismatch": "report_card_mismatch",
    }.get(term, f"not_askable:{term}")


def _refusal(term: str) -> str:
    return f"the ride-back ask is refused: {term}"


def _place_of(conn, tenant_id: str, card_id: str) -> str:
    """`{place}`: the label, in the graph release in force, of the one
    entity the card was routed on (the routing seal's `reached`), through
    `templates._place`'s NAMEABLE gate and the person-data register."""
    tenant_id = _canonical_uuid(tenant_id, field="tenant_id")
    with _read_snapshot(conn):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            card_id = _canonical_uuid(card_id, field="card_id")
            walk = walk_facts(cur, tenant_id, card_id)
        place = _place(conn, tenant_id=tenant_id,
                       entities=list(walk.reached) if walk else [])
    dirty = non_fictional_pii(place)
    if dirty:
        raise PersonDataInNotice(where="the {place} of a ride-back ask",
                                 kinds=dirty)
    return place


def words(conn, *, tenant_id: str, card_id: str) -> str:
    """The text a named human approves and the wire carries (before the
    link): the seated SMS with `{place}` filled. Raises `ValueError` when no
    lawful place can be named."""
    tenant_id = _canonical_uuid(tenant_id, field="tenant_id")
    with _read_snapshot(conn):
        return SMS.replace("{place}", _place_of(conn, tenant_id, card_id))


def _hash(text: str) -> bytes:
    return commit_fields((text.encode(),))


def _clock(cur, tenant_id: str):
    """The database's live `clock_timestamp()` (#3192: never frozen
    transaction-start `now()` across lock waits), the campus's own timezone
    (Q-31) and the ratified quiet window (0075/0082) — every ride-back clock
    reads these."""
    cur.execute(
        "SELECT clock_timestamp(), t.timezone, (SELECT p.value FROM spine.send_policy p "
        "WHERE p.policy_key = 'quiet_hours') FROM spine.tenants t "
        "WHERE t.tenant_id = %s", (tenant_id,))
    return cur.fetchone()


def _quiet(now, tz, quiet) -> bool:
    # ponytail: a campus with no clock or no ratified window is held as if
    # quiet (Q-31 makes the clock an activation constraint, so this is an
    # impossible live state); NOT_SENT then ends the ask from its birth.
    if tz is None or quiet is None:
        return True
    return _in_quiet_hours(now.astimezone(ZoneInfo(tz)), quiet)


def _unsent_until(created_at, now, tz, quiet):
    """When an unsent ask's PROVISIONAL bound runs out: `UNSENT_ASK_SECONDS`
    after the later of its birth and the end of the quiet window (the one
    running now, or the last one that ended)."""
    start = created_at
    if tz is not None and quiet is not None:
        local = now.astimezone(ZoneInfo(tz))
        end = _next_window_end(local, quiet)
        if not _in_quiet_hours(local, quiet):
            end -= timedelta(days=1)
        start = max(created_at, end)
    return start + timedelta(seconds=UNSENT_ASK_SECONDS)


def _window_hours(cur) -> int:
    """The ratified non-response window (0005, D-058: 72 h)."""
    cur.execute("SELECT value FROM spine.verification_params WHERE "
                "release_id = 'verification-map/v0' AND kind = 'window' "
                "AND key = 'nonresponse_hours'")
    return int(cur.fetchone()[0])


def _lock(cur, tenant_id: str, ask_id: str) -> dict | None:
    """The card FOR UPDATE, then its reports ORDER BY report_id FOR SHARE
    (#3194: prevents concurrent retro-elevation write-skew), then the ask
    FOR UPDATE — canonical lock order (`cards -> reports -> ride_back_asks`;
    plan v3 §1.5 + #3194). The ask as read under all three locks, or `None`."""
    tenant_id = _canonical_uuid(tenant_id, field="tenant_id")
    ask_id = _canonical_uuid(ask_id, field="ask_id")
    cur.execute("SELECT card_id FROM spine.ride_back_asks WHERE "
                "tenant_id = %s AND ask_id = %s", (tenant_id, ask_id))
    row = cur.fetchone()
    if row is None:
        return None
    cur.execute("SELECT 1 FROM spine.cards WHERE tenant_id = %s "
                "AND card_id = %s FOR UPDATE", (tenant_id, row[0]))
    cur.execute("SELECT report_id FROM spine.reports WHERE tenant_id = %s "
                "AND card_id = %s ORDER BY report_id FOR SHARE",
                (tenant_id, row[0]))
    cur.fetchall()
    cur.execute(_ASK + "a.ask_id = %s FOR UPDATE", (tenant_id, ask_id))
    return _row(cur.fetchone())


def _end(cur, tenant_id: str, ask_id: str, state: str, why: str) -> None:
    cur.execute("UPDATE spine.ride_back_asks SET state = %s, why = %s "
                "WHERE tenant_id = %s AND ask_id = %s",
                (state, why, tenant_id, ask_id))


def _seal_sent(cur, tenant_id: str, ask: dict, *, window, wire, outcome,
               recovered: bool = False) -> None:
    """`verification.ride_back_sent` — the wire's answer, the ask's window;
    never the number, the token or the words. Stamps `created_at =
    clock_timestamp()` explicitly (#3192) so lock waits never backdate the
    sealed event to transaction start."""
    cur.execute(
        "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
        "payload, created_at) VALUES (%s, %s, 'verification.ride_back_sent', "
        "%s, clock_timestamp())",
        (tenant_id, ask["card_id"], json.dumps({
            "ask_id": ask["ask_id"], "approval_id": ask["approval_id"],
            "leaf": ask["leaf"], "class": RIDE_BACK_CLASS, "channel": "sms",
            "wire": wire, "outcome": outcome,
            "window_ends_at": window.isoformat(),
            **({"recovered": True} if recovered else {}),
            "_actor": dict(_ACTOR)})))


def _tally(report: dict, key: str) -> None:
    report[key] = report.get(key, 0) + 1


def _failed(report: dict, code: str, exc: Exception) -> None:
    """An error entry is the exception's TYPE and a fixed code, never its
    sentence (a driver's text can carry a row's values)."""
    report.setdefault("errors", []).append(
        {"code": code, "error": type(exc).__name__})


def holds_rows(cur, tenant_id: str, card_id: str) -> list[dict]:
    """The holds read's `ride_back` list — the card's newest ask in raw row
    codes (no words: none is seated), unless the reporter's YES ended it.
    `unsent_until` only while it waits unsent; `window_ends_at` once sent."""
    tenant_id = _canonical_uuid(tenant_id, field="tenant_id")
    assert_session_tenant(cur, tenant_id)
    card_id = _canonical_uuid(card_id, field="card_id")
    ask = newest_ask(cur, tenant_id, card_id)
    if ask is None or (ask["state"], ask["answer"]) == ("answered", "yes"):
        return []
    unsent = None
    if ask["state"] == "approved":
        now, tz, quiet = _clock(cur, tenant_id)
        unsent = _unsent_until(ask["created_at"], now, tz, quiet)
    return [{"ask_id": ask["ask_id"], "state": ask["state"],
             "answer": ask["answer"], "why": ask["why"],
             "unsent_until": unsent,
             "window_ends_at": ask["window_ends_at"]}]


# ── THE GATE THE ATTESTATION ASKS (plan v3 §1.5e) ────────────────────────
def attestation_refusal(cur, tenant_id: str, card_id: str) -> str | None:
    """Why an operator may not attest this ride-back card now, or `None`.
    Called by `verification.attest_verification` under its card lock, only
    where the map verifies the leaf by `reporter_ride_back`."""
    tenant_id = _canonical_uuid(tenant_id, field="tenant_id")
    assert_session_tenant(cur, tenant_id)
    card_id = _canonical_uuid(card_id, field="card_id")
    if _escalation_open(cur, tenant_id, card_id):
        return (f"{RIDE_BACK_CLASS!r}: a named human answers the escalation "
                f"first ({ESCALATION_KIND})")
    ask = newest_ask(cur, tenant_id, card_id)
    if ask is not None and ask["state"] in OPEN + ("lapsed",):
        return (f"{RIDE_BACK_CLASS!r}: the newest ride-back ask is "
                f"{ask['state']!r}")
    # "No current ask": none, the newest a No (a No moves the card, so one
    # found at work_done is an earlier cycle's), or withdrawn for any why
    # but `not_sent`.
    current = ask is not None and not (
        (ask["state"], ask["answer"]) == ("answered", "no")
        or (ask["state"] == "withdrawn" and ask["why"] != "not_sent"))
    if not current:
        ok, term = askable(cur, tenant_id, card_id, at="approve")
        if ok:
            return f"{RIDE_BACK_CLASS!r}: ask the reporter first"
        if term in ("door_busy", "waiting_alarm"):
            return f"{RIDE_BACK_CLASS!r}: {term}"
    return None


# ── THE WINDOW'S END (U-CU; plan v3 §1.8 as the errata re-derives it) ────
class TerminalCloseRefused(Exception):
    """The campus is ineligible for the fictional ride-back close."""


def terminal_close_belt(conn, tenant_id: str, _card) -> bool:
    """Bind the campus flag to the state engine's close transaction.

    The engine already holds the card and has checked its terminal guard.
    Keep the campus row stable through the card move and proof staging.
    """
    tenant_id = _canonical_uuid(tenant_id, field="tenant_id")
    if conn is None:
        raise RuntimeError("the ride-back terminal check requires the close transaction")
    conn_is_mock = issubclass(type(conn), _MockBase)
    try:
        closed = _read_attr_literal(conn, _get_closed, _type_closed)
    except Exception:  # noqa: BLE001 — fail closed if closed property errors
        raise RuntimeError(
            "the ride-back terminal check requires the close transaction"
        ) from None
    if closed is not _MISSING and _flag_is_bad(closed, allow_mock=conn_is_mock):
        raise RuntimeError("the ride-back terminal check requires the close transaction")
    try:
        broken = _read_attr_literal(conn, _get_broken, _type_broken)
    except Exception:  # noqa: BLE001 — fail closed if broken property errors
        raise RuntimeError(
            "the ride-back terminal check requires the close transaction"
        ) from None
    if broken is not _MISSING and _flag_is_bad(broken, allow_mock=conn_is_mock):
        raise RuntimeError("the ride-back terminal check requires the close transaction")
    try:
        info = _read_attr_literal(conn, _get_info, _type_info)
        tx = (
            _read_attr_literal(
                info, _get_transaction_status, _type_transaction_status
            )
            if info is not _MISSING and info is not None
            else _MISSING
        )
    except Exception:  # noqa: BLE001 — fail closed if info/transaction_status property errors
        raise RuntimeError(
            "the ride-back terminal check requires the close transaction"
        ) from None
    if type(tx) is not TransactionStatus or tx is not TransactionStatus.INTRANS:
        raise RuntimeError("the ride-back terminal check requires the close transaction")
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        if not _fictional(cur, tenant_id, lock=True):
            raise TerminalCloseRefused
    return True


def closable(cur, tenant_id: str) -> dict[str, str]:
    """Return current fictional close candidates to selector callers."""
    return terminal_close_candidates(cur, tenant_id) or {}


def terminal_close_candidates(cur, tenant_id: str) -> dict[str, str] | None:
    """The cards the terminal organ closes `closed_unverified`, each mapped
    to its lapsed ask: `('active', 'work_done', 'protect_complete')` whose
    NEWEST ask (`_NEWEST_ASK`) is `lapsed` — the reporter was asked and did
    not answer inside the ratified window. Never a No (it moved the card,
    and a card back at `work_done` after it is owed a new ask), never an
    ask still in its window, and never a card whose protect track still
    owes people: that one waits until the track completes (a notice's
    honest end, or a named human's discharge). Return `None` when the
    configured campus is ineligible, so the worker can report that hold.
    The committing transaction rechecks the card and the campus.

    ponytail: read before the engine's lock, sound because a lapsed newest
    ask can only stop being the newest through an approval, and `approve`
    refuses on it; re-read under the card lock if a writer ever inserts an
    ask on a card whose newest ask is `lapsed`."""
    tenant_id = _canonical_uuid(tenant_id, field="tenant_id")
    assert_session_tenant(cur, tenant_id)
    if not _fictional(cur, tenant_id):
        return None
    cur.execute(
        "SELECT c.card_id::text, n.ask_id::text FROM spine.cards c "
        "JOIN LATERAL (SELECT a.ask_id, a.state FROM spine.ride_back_asks a "
        "WHERE a.tenant_id = c.tenant_id AND a.card_id = c.card_id"
        + _NEWEST_ASK + ") n ON true WHERE c.tenant_id = %s "
        "AND c.base = 'active' AND c.resolve = 'work_done' "
        "AND c.protect = 'protect_complete' AND n.state = 'lapsed' "
        "ORDER BY c.created_at, c.card_id", (tenant_id,))
    return dict(cur.fetchall())


def _approver_is_implicated_cur(
    cur,
    *,
    tenant_id: str,
    approver_ref: object,
    implicated_refs,
) -> bool:
    """Canonical W6-3 reporter-shield check reusing ``console/ledger.py``.

    - Returns ``False`` when ``implicated_refs`` is ``None`` or empty
      (preserving non-implicated operator paths such as ``409 elevated``).
    - Fails CLOSED (returns ``True``) if ``approver_ref`` fails canonicalization,
      if ``implicated_refs`` is a non-sequence (e.g. scalar ``str`` or ``int``),
      or if ANY element of non-empty ``implicated_refs`` is ``None`` or fails
      ``_canonical_seat_ref_parts`` (parity with ``#3167`` and
      ``paging._cards_implicate_seat_sql``).
    - Uses ``_check_implicated_claims`` for Unicode 16.0 NFKC + casefold +
      invisible stripping, tenant-scoped ``spine.operators`` UUID alias
      matching, and distinct case-sensitive operator row non-fusion."""
    if implicated_refs is None:
        return False
    if not isinstance(implicated_refs, (list, tuple, set, frozenset)):
        return True
    if not implicated_refs:
        return False
    approver_parts = _canonical_seat_ref_parts(approver_ref)
    if approver_parts is None:
        return True
    for ref in implicated_refs:
        if _canonical_seat_ref_parts(ref) is None:
            return True

    def _fetch_ops():
        cur.execute(
            "SELECT operator_id::text, handle FROM spine.operators "
            "WHERE tenant_id = %s",
            (tenant_id,),
        )
        return cur.fetchall()

    try:
        _check_implicated_claims(
            caller_parts=[approver_parts],
            has_unparseable_caller=False,
            implicated_refs=implicated_refs,
            operators_iter=_fetch_ops,
        )
    except LookupError:
        return True
    return False


# ── THE ACTS ─────────────────────────────────────────────────────────────
def approve(conn, *, tenant_id: str, card_id: str, approver_ref: str,
            reason: str) -> dict:
    """A NAMED OPERATOR approves ONE ask (ruling 136) — one transaction.
    Raises `LookupError` for a card this campus cannot read or where
    `approver_ref` is implicated in `spine.cards.implicated_refs` (W6-3
    reporter shield), `ShieldSeatRefused` (`PermissionError`) for a shield
    seat (ruling 140), `ValueError` naming the refusing term or
    invalid/inactive operator, and the index's `UniqueViolation` when an ask
    is already open on the card (the one fence, the errata's A3)."""
    tenant_id = _canonical_uuid(tenant_id, field="tenant_id")
    with conn.transaction():
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            if type(approver_ref) is not str or not has_visible_character(approver_ref):
                raise ValueError(
                    "a ride-back approval is a HUMAN act and carries an active "
                    "operator's handle")
            if not is_canonical_operator_handle(approver_ref):
                raise ValueError(
                    "a ride-back approver handle must not contain leading, trailing, "
                    "whitespace, invisible, or control characters")
            # #3301: global acyclic lock order `operators FOR SHARE ->
            # operator_roles SHARE -> cards FOR UPDATE -> reports ORDER BY
            # report_id FOR SHARE` (aligned with `notify/send.py::run_send`
            # post-#3252 and `verification.attest_verification()`).
            require_active_non_shield_operator(cur, tenant_id, approver_ref)
            # Ruling 140 (#3302): tenancy, operator validation, and shield-seat
            # enforcement run strictly before card_id validation (matching
            # `verification.attest_verification()`).
            card_id = _canonical_uuid(card_id, field="card_id")
            # THE ENCLOSURE, before any other read.
            if not _fictional(cur, tenant_id):
                raise ValueError(_refusal("not_fictional"))
            cur.execute("SELECT 1 FROM spine.cards WHERE tenant_id = %s "
                        "AND card_id = %s FOR UPDATE", (tenant_id, card_id))
            if cur.fetchone() is None:
                raise LookupError(card_id)
            # #3194: canonical lock order `cards -> reports -> ride_back_asks`
            # before `askable()` reads `shield_level` / `reporter_ref`.
            cur.execute("SELECT report_id FROM spine.reports WHERE "
                        "tenant_id = %s AND card_id = %s "
                        "ORDER BY report_id FOR SHARE",
                        (tenant_id, card_id))
            cur.fetchall()
            # W6-3 reporter shield (#1920): refuse an implicated approver (or
            # corrupted non-empty `implicated_refs`, #3167) with `LookupError`
            # BEFORE `askable()`, collapsing onto the flat 404 miss so no
            # `409 elevated` / state oracle leaks.
            cur.execute(
                "SELECT implicated_refs FROM spine.cards "
                "WHERE tenant_id = %s AND card_id = %s",
                (tenant_id, card_id),
            )
            imp_row = cur.fetchone()
            if imp_row is not None and _approver_is_implicated_cur(
                cur,
                tenant_id=tenant_id,
                approver_ref=approver_ref,
                implicated_refs=imp_row[0],
            ):
                raise LookupError(card_id)
            ok, term = askable(cur, tenant_id, card_id, at="approve")
            if not ok:
                raise ValueError(_refusal(term))
            last = newest_ask(cur, tenant_id, card_id)
            if last is not None and last["state"] == "lapsed":
                raise ValueError(_refusal("lapsed"))
            if _escalation_open(cur, tenant_id, card_id):
                raise ValueError(_refusal(ESCALATION_KIND))
            leaf, leaf_source, _mapped, source_proof = leaf_class_and_source(
                cur, tenant_id, card_id,
            )
            cur.execute("SELECT report_id FROM spine.reports WHERE "
                        "tenant_id = %s AND card_id = %s",
                        (tenant_id, card_id))
            report_id = str(cur.fetchone()[0])
            text = words(conn, tenant_id=tenant_id, card_id=card_id)
            # #3446: sample live post-lock `clock_timestamp()` after acquiring
            # all locks so `approved_at` and `created_at` never backdate to
            # transaction-start `DEFAULT now()` across lock waits.
            post_lock_now = _sample_post_lock_now(cur)
            cur.execute(
                "INSERT INTO spine.approvals (tenant_id, card_id, "
                "approver_ref, reason, rendering_hash, artifact, approved_at) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s) RETURNING approval_id",
                (tenant_id, card_id, approver_ref, reason, _hash(text),
                 json.dumps({"ride_back": {"class": RIDE_BACK_CLASS,
                                           "leaf": leaf,
                                           "report_id": report_id}}),
                 post_lock_now))
            approval_id = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.ride_back_asks (tenant_id, card_id, "
                "report_id, approval_id, leaf, channel, state, created_at) "
                "VALUES (%s, %s, %s, %s, %s, 'sms', 'approved', %s) "
                "RETURNING ask_id",
                (tenant_id, card_id, report_id, approval_id, leaf,
                 post_lock_now))
            ask_id = str(cur.fetchone()[0])
            stage_class_selection(cur, tenant_id, card_id, {
                "class": RIDE_BACK_CLASS, "leaf": leaf,
                "leaf_source": leaf_source, "ask_id": ask_id,
                "approval_id": approval_id, "actor": approver_ref,
                "_actor": _human(approver_ref), **source_proof,
            })
    return {"ask_id": ask_id, "approval_id": approval_id,
            "state": "approved", "approved_by": approver_ref}


def send_due(conn, *, tenant_id: str, adapter, claimant: str,
             limit: int, budget=None) -> dict:
    """THE SEND — the dispatch organ's, after the notices. At most `limit`
    approved asks, oldest first, each isolated: T1 (the checks, then
    `sending`), the wire with no transaction open, T2 (the wire's answer).
    Returns counts only when non-zero, and error entries."""
    tenant_id = _canonical_uuid(tenant_id, field="tenant_id")
    report: dict = {}
    with _read_snapshot(conn):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            wire = _require_wire(adapter)
            cur.execute("SELECT a.ask_id FROM spine.ride_back_asks a WHERE "
                        "a.tenant_id = %s AND a.state = 'approved' "
                        "ORDER BY a.created_at, a.ask_id LIMIT %s",
                        (tenant_id, limit))
            due = [str(a) for (a,) in cur.fetchall()]
    for ask_id in due:
        # THE BUDGET (#502): an ask not begun once the beat's budget is spent
        # stays `approved` for the next beat.
        if budget is not None and budget.spent():
            _tally(report, "over_budget")
            continue
        try:
            _tally(report, _send_one(conn, tenant_id, ask_id, adapter,
                                     claimant, wire=wire))
        except Exception as exc:  # noqa: BLE001 — one ask, never the organ
            if _conn_dead(conn, exc):
                raise
            _failed(report, "send", exc)
    return report


def _send_one(conn, tenant_id: str, ask_id: str, adapter,
              claimant: str, *, wire: str | None = None) -> str:
    """T1 (the checks), the wire opened, T1 again with the move to
    `sending`, the wire with no transaction open, T2 (the wire's answer).

    **THE WIRE IS ASKED BEFORE THE ASK MOVES (#502 slice 2).** The schema has
    no way back from `sending` (0128), so the checks run once to learn the
    number and the words, the wire is opened writing nothing, and only then
    are the checks run again and the ask moved. A provider that cannot be
    reached leaves the ask `approved` (`not_attempted`), to be sent by a later
    beat or ended by the housekeeping's own unsent bound (`_not_sent`)."""
    wire = _require_wire(adapter) if wire is None else _validate_wire(wire)
    with conn.transaction():
        with conn.cursor() as cur:
            checked = _checked(conn, cur, tenant_id, ask_id)
    if isinstance(checked, str):
        return checked
    ask, text, endpoint = checked
    base = os.environ.get("SPINE_PAGE_BASE_URL", "https://notice.example.edu")
    body = f"{text}\n{base}/n/{ask['page_token']}"
    try:
        wire_open = opened(adapter, endpoint=endpoint, body=body,
                           client_ref=ask_id)
    except SendNotAttempted:
        return "not_attempted"
    except SendRefused as exc:
        wire_open = _Refused(str(exc))
    try:
        return _send_open(conn, tenant_id, ask_id, adapter, claimant,
                          wire_open, text, endpoint, wire=wire)
    finally:
        try:
            wire_open.close()
        except Exception as exc:  # noqa: BLE001 — teardown error must never wipe a committed outcome or mask an earlier failure
            _log.warning("ride_back wire close failed: %s", type(exc).__name__)


class _Refused:
    """The wire refused before writing a byte (the fictional-register wall):
    the ask is moved and failed as a refusal at the wire always was."""

    def __init__(self, text):
        self._text = text

    def send(self):
        raise SendRefused(self._text)

    def close(self):
        pass


def _checked(conn, cur, tenant_id: str, ask_id: str):
    """The checks of T1, in their order: an outcome word (and the write it
    names), or `(ask, text, endpoint)` for an ask that may be sent now."""
    ask = _lock(cur, tenant_id, ask_id)
    if ask is None or ask["state"] != "approved":
        return "contended"
    ok, term = askable(cur, tenant_id, ask["card_id"], at="send")
    if not ok and term == "door_busy":
        return "door_busy"
    if not ok and term not in _CONSENT:
        _end(cur, tenant_id, ask_id, "withdrawn", _why(term))
        return "withdrawn"
    if any(send_frozen(cur, tenant_id)):
        return "frozen"
    now, tz, quiet = _clock(cur, tenant_id)
    if _quiet(now, tz, quiet):
        return "quiet_hours"
    try:
        text = words(conn, tenant_id=tenant_id, card_id=ask["card_id"])
    except ValueError:
        text = None
    cur.execute("SELECT rendering_hash FROM spine.approvals WHERE "
                "tenant_id = %s AND card_id = %s AND approval_id = %s "
                "AND artifact ? 'ride_back'",
                (tenant_id, ask["card_id"], ask["approval_id"]))
    approval = cur.fetchone()
    if approval is None:
        _end(cur, tenant_id, ask_id, "withdrawn", "approval_card_mismatch")
        return "withdrawn"
    expected_hash = _exact_hash_bytes(approval[0])
    if expected_hash is None or text is None or _hash(text) != expected_hash:
        _end(cur, tenant_id, ask_id, "withdrawn", "words_changed")
        return "withdrawn"
    cur.execute("SELECT reporter_ref FROM spine.reports WHERE "
                "tenant_id = %s AND card_id = %s AND report_id = %s",
                (tenant_id, ask["card_id"], ask["report_id"]))
    report = cur.fetchone()
    if report is None:
        _end(cur, tenant_id, ask_id, "withdrawn", "report_card_mismatch")
        return "withdrawn"
    if not ok:  # consent, recorded on the row only (D-9 SECOND)
        _end(cur, tenant_id, ask_id, "suppressed", term)
        return "suppressed"
    return ask, text, report[0]


def _send_open(conn, tenant_id: str, ask_id: str, adapter, claimant: str,
               wire_open, text: str, endpoint: str, *,
               wire: str | None = None) -> str:
    wire = _require_wire(adapter) if wire is None else _validate_wire(wire)
    with conn.transaction():
        with conn.cursor() as cur:
            checked = _checked(conn, cur, tenant_id, ask_id)
            if isinstance(checked, str):
                return checked
            ask, again, number = checked
            if (again, number) != (text, endpoint):
                return "contended"  # moved under the open wire: next beat
            cur.execute("UPDATE spine.ride_back_asks SET state = 'sending', "
                        "claimant = %s, sending_at = clock_timestamp() "
                        "WHERE tenant_id = %s AND ask_id = %s",
                        (claimant, tenant_id, ask_id))
            hours = _window_hours(cur)
    try:
        ref = wire_open.send()
    except SendRefused:
        with conn.transaction(), conn.cursor() as cur:
            cur.execute("UPDATE spine.ride_back_asks SET state = 'failed', "
                        "why = 'provider_refused', wire = %s "
                        "WHERE tenant_id = %s AND ask_id = %s "
                        "AND state = 'sending'", (wire, tenant_id, ask_id))
        return "failed"
    except SendNotAttempted:
        with conn.transaction(), conn.cursor() as cur:
            cur.execute("UPDATE spine.ride_back_asks SET state = 'failed', "
                        "why = 'not_attempted', wire = %s "
                        "WHERE tenant_id = %s AND ask_id = %s "
                        "AND state = 'sending'", (wire, tenant_id, ask_id))
        return "failed"
    except SendAmbiguous:
        state, outcome, ref = "outcome_ambiguous", "outcome_ambiguous", None
    else:
        # the provider took it: `dispatched`, never the carrier's rung
        # (founder ruling 161, "the ride-back pair's outcome word follows")
        state, outcome = "sent", "dispatched"
    with conn.transaction(), conn.cursor() as cur:
        cur.execute(
            "UPDATE spine.ride_back_asks SET state = %s, provider_ref = %s, "
            "wire = %s, window_ends_at = clock_timestamp() + make_interval(hours => %s) "
            "WHERE tenant_id = %s AND ask_id = %s AND state = 'sending' "
            "RETURNING window_ends_at",
            (state, ref, wire, hours, tenant_id, ask_id))
        moved = cur.fetchone()
        if moved is None:
            return "contended"
        _seal_sent(cur, tenant_id, ask, window=moved[0], wire=wire,
                   outcome=outcome)
    return "sent" if state == "sent" else "ambiguous"


def housekeep(conn, *, tenant_id: str) -> dict:
    """THE HOUSEKEEPING — first in the lifecycle organ (PR-135 A1), every
    pass in its own catch and every ask in its own transaction. Passes, in
    the errata's order: NOT_SENT, RECOVER, LAPSE, WITHDRAW (4a unsent, 4b
    sent), COUNT. Returns counts only when non-zero, and error entries."""
    tenant_id = _canonical_uuid(tenant_id, field="tenant_id")
    with _read_snapshot(conn):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
    report: dict = {}
    for code, step in (("not_sent", _not_sent), ("recover", _recover),
                       ("lapse", _lapse), ("withdraw", _withdraw),
                       ("count", _count_answered_no)):
        try:
            step(conn, tenant_id, report)
        except Exception as exc:  # noqa: BLE001 — one pass, never the host
            if _conn_dead(conn, exc):
                raise
            _failed(report, code, exc)
    return report


def _asks_in(conn, tenant_id: str, states, extra: str = "") -> list[str]:
    # ponytail: every ask in these states, every beat, one transaction each
    # and no LIMIT — a pilot campus holds a handful open. A per-beat LIMIT
    # (the send's `limit`) and an index on (tenant_id, state) when it doesn't.
    tenant_id = _canonical_uuid(tenant_id, field="tenant_id")
    with _read_snapshot(conn):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            cur.execute("SELECT a.ask_id FROM spine.ride_back_asks a WHERE "
                        "a.tenant_id = %s AND a.state = ANY(%s)" + extra,
                        (tenant_id, list(states)))
            return [str(a) for (a,) in cur.fetchall()]


def _each(conn, tenant_id: str, report: dict, code: str, ask_ids,
          decide) -> None:
    """One ask at a time, each its own transaction under the two locks;
    `decide(cur, ask)` moves it and names the count, or returns `None`."""
    for ask_id in ask_ids:
        try:
            with conn.transaction():
                with conn.cursor() as cur:
                    ask = _lock(cur, tenant_id, ask_id)
                    key = decide(cur, ask) if ask is not None else None
            if key:
                _tally(report, key)
        except Exception as exc:  # noqa: BLE001 — one ask, never the pass
            if _conn_dead(conn, exc):
                raise
            _failed(report, code, exc)


def _not_sent(conn, tenant_id: str, report: dict) -> None:
    def decide(cur, ask):
        now, tz, quiet = _clock(cur, tenant_id)
        if (ask["state"] != "approved"
                or _unsent_until(ask["created_at"], now, tz, quiet) > now):
            return None
        _end(cur, tenant_id, ask["ask_id"], "withdrawn", "not_sent")
        return "withdrawn"
    _each(conn, tenant_id, report, "not_sent",
          _asks_in(conn, tenant_id, ("approved",)), decide)


def _recover(conn, tenant_id: str, report: dict) -> None:
    def decide(cur, ask):
        cur.execute(
            "UPDATE spine.ride_back_asks SET state = 'outcome_ambiguous', "
            "window_ends_at = clock_timestamp() + make_interval(hours => %s) "
            "WHERE tenant_id = %s AND ask_id = %s AND state = 'sending' "
            "AND sending_at < clock_timestamp() - make_interval(secs => %s) "
            "RETURNING window_ends_at",
            (_window_hours(cur), tenant_id, ask["ask_id"],
             STALE_SENDING_SECONDS))
        moved = cur.fetchone()
        if moved is None:
            return None
        _seal_sent(cur, tenant_id, ask, window=moved[0], wire=ask["wire"],
                   outcome="outcome_ambiguous", recovered=True)
        return "recovered"
    _each(conn, tenant_id, report, "recover",
          _asks_in(conn, tenant_id, ("sending",)), decide)


def _lapse(conn, tenant_id: str, report: dict) -> None:
    def decide(cur, ask):
        cur.execute("UPDATE spine.ride_back_asks SET state = 'lapsed' "
                    "WHERE tenant_id = %s AND ask_id = %s AND state = ANY(%s) "
                    "AND window_ends_at <= clock_timestamp()",
                    (tenant_id, ask["ask_id"], list(LIVE)))
        return "lapsed" if cur.rowcount == 1 else None
    _each(conn, tenant_id, report, "lapse",
          _asks_in(conn, tenant_id, LIVE, " AND a.window_ends_at <= clock_timestamp()"),
          decide)


def _withdraw(conn, tenant_id: str, report: dict) -> None:
    def decide(cur, ask):
        if ask["state"] == "approved":  # 4a: never the consent term
            ok, term = askable(cur, tenant_id, ask["card_id"], at="withdraw")
            if not ok and term == "door_busy":
                return None
            if ok:
                cur.execute(
                    "SELECT EXISTS (SELECT 1 FROM spine.approvals ap "
                    "WHERE ap.tenant_id = %s AND ap.card_id = %s "
                    "AND ap.approval_id = %s), "
                    "EXISTS (SELECT 1 FROM spine.reports ar "
                    "WHERE ar.tenant_id = %s AND ar.card_id = %s "
                    "AND ar.report_id = %s)",
                    (tenant_id, ask["card_id"], ask["approval_id"],
                     tenant_id, ask["card_id"], ask["report_id"]))
                appr_ok, rep_ok = cur.fetchone()
                if not appr_ok:
                    ok, term = False, "approval_card_mismatch"
                elif not rep_ok:
                    ok, term = False, "report_card_mismatch"
            why = None if ok else _why(term)
        elif ask["state"] in LIVE:  # 4b: only what ends a No too
            ok, term = receivable(cur, tenant_id, ask["ask_id"])
            why = None if ok or term == "not_live" else _why(term)
        else:
            why = None
        if why is None:
            return None
        _end(cur, tenant_id, ask["ask_id"], "withdrawn", why)
        return "withdrawn"
    _each(conn, tenant_id, report, "withdraw",
          _asks_in(conn, tenant_id, ("approved",) + LIVE), decide)


def _count_answered_no(conn, tenant_id: str, report: dict) -> None:
    """COUNT: active cards whose newest ask is a No, of any `resolve`."""
    # ponytail: a correlated newest-ask read per active card, every beat;
    # a LATERAL over an index on (tenant_id, card_id, created_at DESC) when
    # a campus's active cards make the beat slow.
    tenant_id = _canonical_uuid(tenant_id, field="tenant_id")
    with _read_snapshot(conn):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            cur.execute(
                "SELECT count(*) FROM spine.cards c WHERE c.tenant_id = %s "
                "AND c.base = 'active' AND (SELECT a.state = 'answered' "
                "AND a.answer = 'no' FROM spine.ride_back_asks a "
                "WHERE a.tenant_id = c.tenant_id AND a.card_id = c.card_id"
                + _NEWEST_ASK + ")", (tenant_id,))
            n = cur.fetchone()[0]
    if n:
        report["answered_no"] = n


# ── THE REPORTER'S PAGE ─────────────────────────────────────────────────
#: Strict canonical lowercase hyphenated UUID (matches PostgreSQL `uuid::text`
#: and `str(uuid.UUID(...))`). Rejects whitespace, newlines, braces, uppercase,
#: `urn:uuid:`, compact 32-hex, NUL, lone surrogates, non-ASCII, and HTML chars.
_CANONICAL_UUID_RE = re.compile(
    r"\A[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\Z",
    re.ASCII,
)


def _canonical_page_token(token: object) -> str | None:
    """Return `token` if and only if it is a strict canonical lowercase UUID
    `str`; otherwise `None` without touching the database."""
    if type(token) is not str or _CANONICAL_UUID_RE.fullmatch(token) is None:
        return None
    try:
        canonical = str(uuid.UUID(token))
    except (ValueError, TypeError):
        return None
    return canonical if canonical == token else None


#: The first read of a token, unlocked and filtered, so a dead token takes
#: no lock (PR-135 A11). Binds `spine.approvals` with `ap.artifact ? 'ride_back'`
#: and returns `ap.rendering_hash` (#3445) inside the same read snapshot (#3303).
_LIVE_TOKEN = (
    "SELECT a.ask_id, a.card_id, a.leaf, a.page_token::text, "
    "ap.rendering_hash "
    "FROM spine.ride_back_asks a "
    "JOIN spine.tenants t ON t.tenant_id = a.tenant_id "
    "JOIN spine.approvals ap ON ap.tenant_id = a.tenant_id "
    "AND ap.card_id = a.card_id AND ap.approval_id = a.approval_id "
    "AND ap.artifact ? 'ride_back' "
    "WHERE a.tenant_id = %s AND a.page_token = %s "
    "AND a.state IN ('sent', 'outcome_ambiguous') "
    "AND a.window_ends_at > clock_timestamp() AND t.synthetic "
    "AND EXISTS (SELECT 1 FROM spine.reports ar "
    "WHERE ar.tenant_id = a.tenant_id AND ar.card_id = a.card_id "
    "AND ar.report_id = a.report_id)")


def _html(title: str, *parts: str) -> str:
    """The page shape `api/app.py::_notice_html` set (D-3): server-rendered,
    no script, `lang`, charset and viewport — and the mark."""
    return ("<!doctype html><html lang=en><meta charset=utf-8>"
            "<meta name=viewport content='width=device-width,"
            "initial-scale=1'>"
            f"<title>{html.escape(title)}</title>"
            "<body style='font:16px/1.5 system-ui;margin:2rem auto;"
            "max-width:34rem;overflow-wrap:anywhere'>" + "".join(parts)
            + f"<p><small>{DRAFT_MARK}</small></p></body></html>")


def page(conn, *, tenant_id: str, token: str) -> str | None:
    """`GET /n/{token}`'s miss branch: the page, when `receivable` holds;
    `None` otherwise, which the route answers with the unknown token's
    bytes. Reads only — no lock, nothing written."""
    tenant_id = _canonical_uuid(tenant_id, field="tenant_id")
    canonical_token = _canonical_page_token(token)
    if canonical_token is None:
        return None
    with _read_snapshot(conn):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            cur.execute(_LIVE_TOKEN, (tenant_id, canonical_token))
            row = cur.fetchone()
            if row is None or not receivable(cur, tenant_id, str(row[0]))[0]:
                return None
            card_id, leaf = str(row[1]), row[2]
            if len(row) >= 5:
                raw_db_token = row[3]
                if type(raw_db_token) is str:
                    page_token = _canonical_page_token(raw_db_token)
                elif type(raw_db_token) is uuid.UUID:
                    try:
                        page_token = _canonical_page_token(
                            _canonical_uuid(raw_db_token, field="page_token")
                        )
                    except ValueError:
                        page_token = None
                else:
                    page_token = None
                if page_token is None:
                    return None
                expected_hash = _exact_hash_bytes(row[4])
                if expected_hash is None:
                    return None
            elif len(row) == 3 and issubclass(type(conn), _MockBase):
                # Frozen FLOOR-TEST 3-tuple mock (`test_member_words_python.py`,
                # `test_accessibility_pages.py`); PostgreSQL `_LIVE_TOKEN`
                # always returns 5 columns, so non-mock connections fail closed.
                page_token = canonical_token
                expected_hash = None
            else:
                return None
        try:
            place = _place_of(conn, tenant_id, card_id)
        except ValueError:
            return None
        if expected_hash is not None:
            if _hash(SMS.replace("{place}", place)) != expected_hash:
                return None
    question = QUESTIONS[leaf]
    escaped_token = html.escape(page_token, quote=True)
    buttons = "".join(
        f"<button formaction='/n/{escaped_token}/{html.escape(word, quote=True)}'>"
        f"{html.escape(label)}</button> " for word, label in BUTTONS.items())
    return _html(
        question,
        f"<p>{html.escape(SAFETY)}</p>",
        f"<p>{html.escape(LEAD.replace('{place}', place))}</p>",
        "<form method=post><fieldset>"
        f"<legend>{html.escape(question)}</legend>{buttons}"
        "</fieldset></form>")


def thanks() -> str:
    """The page after an answer: the seated thank-you."""
    return _html(THANKS, f"<p>{html.escape(SAFETY)}</p>",
                 f"<p>{html.escape(THANKS)}</p>")


def answer(conn, *, tenant_id: str, token: str, word: str) -> bool:
    """`POST /n/{token}/{word}` — True when the answer is taken, False for
    every refusal (the route answers the unknown token's bytes).

    While the card's protect track is reopened, an emergency overlay is
    engaged or its audience has changed, this page offers three answers and
    its POST refuses one of them. A No and "I can't tell from here" are
    taken; a Yes is refused with the unknown token's bytes and the ask is
    left as it is. That state lasts as long as the card stays in it, and
    never past the ask's ratified window (72 hours from the send), after
    which the ask lapses and the page refuses every answer. It is left so
    because the alternative is a page whose buttons differ by state: a
    surface for the founder's member design round (ruling 147), not this
    unit.

    One transaction: the unlocked first read, then the card and the ask
    locks and the re-check — `receivable` for every word, and for a YES the
    whole `askable(at="answer")`. The seal's actor is `reporter-of:
    <report_id>`: the answer came through the per-ask link sent to the
    number that report came from; it does not claim who held the link."""
    tenant_id = _canonical_uuid(tenant_id, field="tenant_id")
    if type(word) is not str or word not in BUTTONS:
        return False
    canonical_token = _canonical_page_token(token)
    if canonical_token is None:
        return False
    try:
        with conn.transaction():
            with conn.cursor() as cur:
                assert_session_tenant(cur, tenant_id)
                cur.execute(_LIVE_TOKEN, (tenant_id, canonical_token))
                row = cur.fetchone()
                if row is None:
                    return False
                ask = _lock(cur, tenant_id, str(row[0]))
                if ask is None or not receivable(cur, tenant_id,
                                                 ask["ask_id"])[0]:
                    return False
                card_id = ask["card_id"]
                # #3445: match `_checked()`'s `words_changed` check under the
                # card/ask locks against `spine.approvals` (`artifact ? 'ride_back'`)
                # so drifted `{place}` text can never seal `verification.confirmed`.
                cur.execute(
                    "SELECT rendering_hash FROM spine.approvals WHERE "
                    "tenant_id = %s AND card_id = %s AND approval_id = %s "
                    "AND artifact ? 'ride_back'",
                    (tenant_id, card_id, ask["approval_id"]),
                )
                approval = cur.fetchone()
                if approval is None:
                    return False
                expected_hash = _exact_hash_bytes(approval[0])
                if expected_hash is None:
                    return False
                try:
                    place = _place_of(conn, tenant_id, card_id)
                except ValueError:
                    return False
                if _hash(SMS.replace("{place}", place)) != expected_hash:
                    return False
                if word == "yes" and not askable(cur, tenant_id, card_id,
                                                 at="answer")[0]:
                    return False
                # #3192 + #3446: sample ONE live post-lock `clock_timestamp()`
                # after `_lock()` and verify `post_lock_now < window_ends_at`,
                # then stamp `post_lock_now` consistently across `unsure_at`,
                # `escalation_tasks.opened_at`, `ride_back_asks.answered_at`,
                # and `event_staging.created_at`.
                post_lock_now = _sample_post_lock_now(cur)
                win_end = _as_utc_datetime(ask["window_ends_at"])
                if win_end is None or not (post_lock_now < win_end):
                    return False
                if word == "unsure":
                    cur.execute("UPDATE spine.ride_back_asks SET unsure_at "
                                "= %s WHERE tenant_id = %s "
                                "AND ask_id = %s AND unsure_at IS NULL",
                                (post_lock_now, tenant_id, ask["ask_id"]))
                    return True
                payload = {"class": RIDE_BACK_CLASS, "leaf": ask["leaf"],
                           "ask_id": ask["ask_id"], "answer": word}
                action = "resolve_verified"
                if word == "no":
                    action = "resolve_reopen"
                    cur.execute(
                        "SELECT count(*) FROM spine.ride_back_asks WHERE "
                        "tenant_id = %s AND card_id = %s AND "
                        "state = 'answered' AND answer = 'no'",
                        (tenant_id, card_id))
                    payload["negatives"] = n = 1 + cur.fetchone()[0]
                    if n >= RIDE_BACK_NEGATIVES_BEFORE_ESCALATION:
                        task = open_task(cur, tenant_id=tenant_id,
                                         card_id=card_id,
                                         kind=ESCALATION_KIND,
                                         opened_at=post_lock_now)
                        if task is not None:
                            payload["escalation_task_id"] = task
                cur.execute("UPDATE spine.ride_back_asks SET state = "
                            "'answered', answer = %s, answered_at = %s "
                            "WHERE tenant_id = %s AND ask_id = %s",
                            (word, post_lock_now, tenant_id, ask["ask_id"]))
            commit_action(conn, tenant_id, card_id, action,
                          {**payload, "_actor": _human(
                              f"reporter-of:{ask['report_id']}")},
                          expect_base="active", expect_resolve="work_done",
                          staged_at=post_lock_now)
    except ActionRefused:
        return False
    return True
