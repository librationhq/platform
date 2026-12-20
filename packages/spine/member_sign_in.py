"""THE MEMBER'S CODE DOOR: its record and its lane (issue #504, slice 1.1, first part).

**WHOSE, AND UNDER WHAT.** The founder's ruling 144 (a one-time code sent to the contact on file opens the member's
record), his seated words (ruling 325; `api/member_code.py` holds them), and his decision of 26 November 2026 on
#504: a code opens a session only when exactly one current member holds that number, the campus's own records last
gave it to her, and her membership is live. Anyone else is sent to a named person at `/ask`.

**WHAT HAPPENS.** `request` writes one `code` row for each readable phone number asked for at `/m/code`, whatever
the database holds, in one statement. The worker's `member_code` organ (`lane`), LAST in the beat, after every
notice and both page passes and on a budget of its own, settles the junk in three statements (a send freeze, the
stale, the numbers nobody holds) and then texts, one row at a time, a number held by a current member, not stopped,
under its cap. Typing the code in the browser that asked, and the session it may open, are this slice's second
part.

**NO SECRET AT REST.** A code row holds the sha256 of the browser's challenge, an HMAC of the number and, once
sent, an HMAC of the code, each keyed by `SPINE_SESSION_SECRET` and the campus.
The number and the code reach the wire and nothing else. Reports and errors
name outcome classes, counts and exception types, never a value.

**THE NUMBERS** below are PROVISIONAL (ruling 209: a fictional campus only) and are not yet checked against the
founder's register of provisional settings.
"""
from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
import hashlib
import hmac
import logging
import os
import re
import secrets
import uuid

try:
    from unittest.mock import Base as _MockBase
except ImportError:  # pragma: no cover
    _MockBase = None

try:
    from psycopg.pq import TransactionStatus as _PgTransactionStatus
    _PG_TX_IDLE = _PgTransactionStatus.IDLE
    _PG_TX_INTRANS = _PgTransactionStatus.INTRANS
    _PG_TX_INERROR = _PgTransactionStatus.INERROR
    _PG_TX_ACTIVE = _PgTransactionStatus.ACTIVE
    _PG_TX_UNKNOWN = _PgTransactionStatus.UNKNOWN
except ImportError:  # pragma: no cover — stdlib-only zero-DB test runs
    _PgTransactionStatus = None
    _PG_TX_IDLE = None
    _PG_TX_INTRANS = None
    _PG_TX_INERROR = None
    _PG_TX_ACTIVE = None
    _PG_TX_UNKNOWN = None

from packages.spine.notify.freeze import send_frozen
from packages.spine.reasons import (
    has_visible_character,
    is_visible_single_line,
    require_visible_single_line,
)
from packages.spine.notify.provider import (SendAmbiguous, SendNotAttempted,
                                            SendRefused, opened)
from packages.spine.record_requests import fictional
from packages.spine.tenancy import assert_session_tenant

_MISSING = object()
_MAX_UTC_OFFSET = timedelta(hours=24)
MAX_ENDPOINT_LENGTH = 256
_TYPE_DIR = type.__dir__
_EXC_TB_GET = BaseException.__traceback__.__get__

#: Invisible / blank-rendering non-C*/Z* code points (Braille Pattern Blank
#: U+2800, Hangul fillers, variation selectors, invisible joiners, blank fillers).
_NON_VISIBLE_EXTRA = frozenset(
    {
        0x034F,   # COMBINING GRAPHEME JOINER
        0x115F,   # HANGUL CHOSEONG FILLER
        0x1160,   # HANGUL JUNGSEONG FILLER
        0x17B4,   # KHMER VOWEL INHERENT AQ
        0x17B5,   # KHMER VOWEL INHERENT AA
        0x2800,   # BRAILLE PATTERN BLANK
        0x3164,   # HANGUL FILLER
        0xFFA0,   # HALFWIDTH HANGUL FILLER
        0x13441,  # EGYPTIAN HIEROGLYPH FULL BLANK
        0x13442,  # EGYPTIAN HIEROGLYPH HALF BLANK
        0x16FE4,  # KHITAN SMALL SCRIPT FILLER
        0x1BC9D,  # DUPLOYAN THICK LETTER SELECTOR
        0x1D159,  # MUSICAL SYMBOL NULL NOTEHEAD
    }
    | set(range(0x180B, 0x1810))    # MONGOLIAN FREE VARIATION SELECTORS
    | set(range(0xFE00, 0xFE10))    # VARIATION SELECTORS 1..16
    | set(range(0xE0100, 0xE01F0))  # VARIATION SELECTORS SUPPLEMENT
)

_PG_UUID_RE = re.compile(
    r"(?:\{[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\}"
    r"|\{[0-9a-fA-F]{32}\}"
    r"|[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}"
    r"|[0-9a-fA-F]{32})",
    re.ASCII,
)

_VALID_OUTCOMES = frozenset({
    "frozen",
    "stale",
    "not_on_file",
    "not_sent_departed",
    "suppressed",
    "throttled",
    "sent",
    "ambiguous",
    "refused",
})

_SETTLE_STALE_WHERE = "AND s.requested_at < clock_timestamp() - make_interval(mins => %(m)s)"
_SETTLE_EMPTY_CONTACTS_WHERE = "AND cardinality(s.contact_ids) = 0"
_SETTLE_WHERES = frozenset({
    "",
    _SETTLE_STALE_WHERE,
    _SETTLE_EMPTY_CONTACTS_WHERE,
})


def _require_uuid(value: object, *, field: str = "id") -> str:
    """Validate an exact `uuid.UUID` (including `.int` bounds against forged
    `object.__new__(uuid.UUID)`) or exact PostgreSQL UUID `str`, returning
    canonical lowercase hyphenated RFC-4122 text with zero raw-value reflection."""
    t = type(value)
    if t is uuid.UUID:
        try:
            raw_int = value.int
        except AttributeError:
            raise ValueError(f"{field} must be a valid UUID") from None
        if type(raw_int) is not int or not (0 <= raw_int < (1 << 128)):
            raise ValueError(f"{field} must be a valid UUID")
        return str(uuid.UUID(int=raw_int))
    if t is not str or not (32 <= len(value) <= 38) or _PG_UUID_RE.fullmatch(value) is None:
        raise ValueError(f"{field} must be a valid UUID")
    return str(uuid.UUID(value))


def _as_exact_bytes(value: object, *, field: str, expected_len: int | None = None) -> bytes:
    """Convert exact `bytes`/`bytearray`/`memoryview` to exact `bytes` with
    O(1) length check before copying and clean `ValueError` on released views."""
    t = type(value)
    if t is bytes:
        raw = value
    elif t is bytearray:
        if expected_len is not None and len(value) != expected_len:
            raise ValueError(f"{field} must be {expected_len} raw bytes")
        raw = bytes(value)
    elif t is memoryview:
        try:
            nbytes = value.nbytes
        except ValueError:
            raise ValueError(f"{field} must be readable bytes") from None
        if expected_len is not None and nbytes != expected_len:
            raise ValueError(f"{field} must be {expected_len} raw bytes")
        raw = value.tobytes()
    else:
        raise ValueError(f"{field} must be exact bytes/bytearray/memoryview")
    if expected_len is not None and len(raw) != expected_len:
        raise ValueError(f"{field} must be {expected_len} raw bytes")
    return raw


def _require_aware_datetime(value: object, *, field: str) -> datetime:
    """Validate an exact timezone-aware `datetime` using a single `utcoffset()`
    read and return a clean fixed-offset `datetime` so later comparisons or SQL
    binds never re-enter caller `tzinfo`."""
    if type(value) is not datetime or value.tzinfo is None:
        raise ValueError(f"{field} must be a timezone-aware datetime")
    try:
        offset = value.utcoffset()
    except Exception:  # noqa: BLE001 — hostile tzinfo.utcoffset()
        raise ValueError(f"{field} must be a timezone-aware datetime") from None
    if type(offset) is not timedelta or not (-_MAX_UTC_OFFSET < offset < _MAX_UTC_OFFSET):
        raise ValueError(f"{field} must be a timezone-aware datetime")
    return datetime(
        value.year,
        value.month,
        value.day,
        value.hour,
        value.minute,
        value.second,
        value.microsecond,
        tzinfo=timezone(offset),
    )


def _is_mock_obj(obj: object) -> bool:
    return _MockBase is not None and issubclass(type(obj), _MockBase)


def _safe_type_name(t: object) -> str:
    """Return a bounded ASCII identifier type name (`<= 64` chars) or `'<type>'`."""
    if not isinstance(t, type):
        return "<type>"
    try:
        name = t.__name__
    except Exception:  # noqa: BLE001 — hostile metaclass
        return "<type>"
    if type(name) is str and 1 <= len(name) <= 64 and name.isascii() and name.isidentifier():
        return name
    return "<type>"


def _is_descriptor_or_getattr_attr_error(obj: object, exc: AttributeError, attr: str) -> bool:
    """Return True iff `exc` originated from a descriptor, `__getattr__`, or
    missing/spoofed traceback rather than an absent plain attribute on `obj`."""
    tb = _EXC_TB_GET(exc)
    if tb is None or tb.tb_next is not None:
        return True
    try:
        type_dir = _TYPE_DIR(type(obj))
    except Exception:  # noqa: BLE001 — hostile type
        return True
    return attr in type_dir or "__getattr__" in type_dir


def _read_closed(obj: object, *, action: str, label: str) -> object:
    try:
        return obj.closed
    except AttributeError as exc:
        if _is_descriptor_or_getattr_attr_error(obj, exc, "closed"):
            raise RuntimeError(f"{action} refused: {label} is unavailable") from None
        return _MISSING
    except Exception:  # noqa: BLE001 — hostile property
        raise RuntimeError(f"{action} refused: {label} is unavailable") from None


def _read_broken(obj: object, *, action: str, label: str) -> object:
    try:
        return obj.broken
    except AttributeError as exc:
        if _is_descriptor_or_getattr_attr_error(obj, exc, "broken"):
            raise RuntimeError(f"{action} refused: {label} is unavailable") from None
        return _MISSING
    except Exception:  # noqa: BLE001 — hostile property
        raise RuntimeError(f"{action} refused: {label} is unavailable") from None


def _read_cursor(conn: object, *, action: str) -> object:
    try:
        return conn.cursor
    except AttributeError as exc:
        if _is_descriptor_or_getattr_attr_error(conn, exc, "cursor"):
            raise RuntimeError(f"{action} refused: database connection cursor is unavailable") from None
        return _MISSING
    except Exception:  # noqa: BLE001
        raise RuntimeError(f"{action} refused: database connection cursor is unavailable") from None


def _read_transaction(conn: object, *, action: str) -> object:
    try:
        return conn.transaction
    except AttributeError as exc:
        if _is_descriptor_or_getattr_attr_error(conn, exc, "transaction"):
            raise RuntimeError(
                f"{action} refused: database connection transaction is unavailable"
            ) from None
        return _MISSING
    except Exception:  # noqa: BLE001
        raise RuntimeError(
            f"{action} refused: database connection transaction is unavailable"
        ) from None


def _read_autocommit(conn: object, *, action: str) -> object:
    try:
        return conn.autocommit
    except AttributeError as exc:
        if _is_descriptor_or_getattr_attr_error(conn, exc, "autocommit"):
            raise RuntimeError(
                f"{action} refused: database connection autocommit is unavailable"
            ) from None
        return _MISSING
    except Exception:  # noqa: BLE001
        raise RuntimeError(
            f"{action} refused: database connection autocommit is unavailable"
        ) from None


def _read_info(conn: object, *, action: str) -> object:
    try:
        return conn.info
    except AttributeError as exc:
        if _is_descriptor_or_getattr_attr_error(conn, exc, "info"):
            raise RuntimeError(f"{action} refused: database connection info is unavailable") from None
        return _MISSING
    except Exception:  # noqa: BLE001
        raise RuntimeError(f"{action} refused: database connection info is unavailable") from None


def _read_transaction_status(info: object, *, action: str) -> object:
    try:
        return info.transaction_status
    except AttributeError as exc:
        if _is_descriptor_or_getattr_attr_error(info, exc, "transaction_status"):
            raise RuntimeError(
                f"{action} refused: database connection transaction_status is unavailable"
            ) from None
        return _MISSING
    except Exception:  # noqa: BLE001
        raise RuntimeError(
            f"{action} refused: database connection transaction_status is unavailable"
        ) from None


def _read_execute(cur: object, *, action: str) -> object:
    try:
        return cur.execute
    except AttributeError as exc:
        if _is_descriptor_or_getattr_attr_error(cur, exc, "execute"):
            raise RuntimeError(f"{action} refused: database cursor execute is unavailable") from None
        return _MISSING
    except Exception:  # noqa: BLE001
        raise RuntimeError(f"{action} refused: database cursor execute is unavailable") from None


def _read_connection(cur: object, *, action: str) -> object:
    try:
        return cur.connection
    except AttributeError as exc:
        if _is_descriptor_or_getattr_attr_error(cur, exc, "connection"):
            raise RuntimeError(
                f"{action} refused: database cursor connection is unavailable"
            ) from None
        return _MISSING
    except Exception:  # noqa: BLE001
        raise RuntimeError(
            f"{action} refused: database cursor connection is unavailable"
        ) from None


def _read_spent(budget: object) -> object:
    try:
        return budget.spent
    except AttributeError as exc:
        if _is_descriptor_or_getattr_attr_error(budget, exc, "spent"):
            raise ValueError("budget must provide a callable spent() method") from None
        return _MISSING
    except Exception:  # noqa: BLE001
        raise ValueError("budget must provide a callable spent() method") from None


def _tx_status_label(tx_status: object) -> str:
    """Identity-only `TransactionStatus` label (never accesses `.name` or `repr()`)."""
    if _PgTransactionStatus is not None:
        if tx_status is _PG_TX_IDLE:
            return "IDLE"
        if tx_status is _PG_TX_INTRANS:
            return "INTRANS"
        if tx_status is _PG_TX_INERROR:
            return "INERROR"
        if tx_status is _PG_TX_ACTIVE:
            return "ACTIVE"
        if tx_status is _PG_TX_UNKNOWN:
            return "UNKNOWN"
    return "invalid"


def _check_not_flagged(
    obj: object,
    attr: str,
    *,
    action: str,
    label: str,
    allow_mock: bool,
) -> None:
    if attr == "closed":
        val = _read_closed(obj, action=action, label=label)
    elif attr == "broken":
        val = _read_broken(obj, action=action, label=label)
    else:
        raise RuntimeError(f"{action} refused: {label} has unsupported flag check")
    if val is _MISSING or val is False:
        return
    if allow_mock and _is_mock_obj(val):
        return
    if val is True:
        raise RuntimeError(f"{action} refused: {label} is {attr}")
    raise RuntimeError(f"{action} refused: {label} has invalid {attr} state")


def _inspect_conn(
    conn,
    *,
    action: str,
    require_transaction: bool = False,
    allow_mock: bool = True,
) -> tuple[bool, object, object]:
    """Single-read connection readiness and transaction state check (no TOCTOU).

    Returns `(wrap_tx, cursor_fn, tx_fn)` where `wrap_tx` is `True` iff the
    connection is `autocommit=False` and `TransactionStatus.IDLE`. Fails closed
    with `RuntimeError` on closed/broken/non-exact flags, forged or non-IDLE/INTRANS
    `TransactionStatus` (identity-only), descriptor `AttributeError`, or
    non-callable `cursor`/`transaction`, while preserving minimal offline stub
    and `MagicMock` compatibility.
    """
    if conn is None:
        raise RuntimeError(f"{action} refused: database connection is unavailable")
    conn_is_mock = allow_mock and _is_mock_obj(conn)
    _check_not_flagged(conn, "closed", action=action, label="database connection", allow_mock=conn_is_mock)
    _check_not_flagged(conn, "broken", action=action, label="database connection", allow_mock=conn_is_mock)
    cursor_fn = _read_cursor(conn, action=action)
    if not callable(cursor_fn):
        raise RuntimeError(f"{action} refused: database connection cursor is not callable")
    tx_fn = _read_transaction(conn, action=action)
    if require_transaction and not callable(tx_fn):
        raise RuntimeError(f"{action} refused: database connection transaction is not callable")
    autocommit = _read_autocommit(conn, action=action)
    if autocommit is not _MISSING and type(autocommit) is not bool:
        if not (conn_is_mock and _is_mock_obj(autocommit)):
            raise RuntimeError(f"{action} refused: database connection autocommit state is invalid")
    info = _read_info(conn, action=action)
    if info is _MISSING:
        if autocommit is False:
            raise RuntimeError(f"{action} refused: database connection info is unavailable")
        return False, cursor_fn, tx_fn
    if info is None:
        raise RuntimeError(f"{action} refused: database connection info is unavailable")
    info_is_mock = conn_is_mock and _is_mock_obj(info)
    tx_status = _read_transaction_status(info, action=action)
    if info_is_mock and _is_mock_obj(tx_status):
        return False, cursor_fn, tx_fn
    if _PgTransactionStatus is None:
        if tx_status is _MISSING or tx_status is None:
            return False, cursor_fn, tx_fn
        raise RuntimeError(f"{action} refused: connection transaction_status is invalid")
    if tx_status is _PG_TX_IDLE:
        if autocommit is _MISSING:
            raise RuntimeError(
                f"{action} refused: database connection autocommit state is unavailable"
            )
        wrap_tx = autocommit is False
        if wrap_tx and not callable(tx_fn):
            raise RuntimeError(
                f"{action} refused: database connection transaction is not callable"
            )
        return wrap_tx, cursor_fn, tx_fn
    if tx_status is _PG_TX_INTRANS:
        return False, cursor_fn, tx_fn
    label = _tx_status_label(tx_status)
    raise RuntimeError(
        f"{action} refused: connection transaction_status is {label} "
        "(expected IDLE or INTRANS)"
    )


def _assert_conn_ready(conn, *, action: str) -> None:
    """Fail closed with `RuntimeError` when `conn` is closed, broken, or not
    in `IDLE`/`INTRANS` (#3319). Offline-stub & `MagicMock`-compatible."""
    _inspect_conn(conn, action=action, require_transaction=False)


def _assert_cursor_ready(cur, *, action: str) -> None:
    """Fail closed with `RuntimeError` when `cur` or its connection is closed,
    broken, or not in `IDLE`/`INTRANS` (#3319). Offline-stub & `MagicMock`-compatible."""
    if cur is None:
        raise RuntimeError(f"{action} refused: database cursor is unavailable")
    cur_is_mock = _is_mock_obj(cur)
    _check_not_flagged(cur, "closed", action=action, label="database cursor", allow_mock=cur_is_mock)
    exec_fn = _read_execute(cur, action=action)
    if not callable(exec_fn):
        raise RuntimeError(f"{action} refused: database cursor execute is not callable")
    conn = _read_connection(cur, action=action)
    if conn is _MISSING:
        return
    if conn is None:
        raise RuntimeError(f"{action} refused: database cursor connection is unavailable")
    _inspect_conn(conn, action=action, require_transaction=False, allow_mock=cur_is_mock)


@contextmanager
def _read_snapshot(conn, *, action: str):
    """Wrap `autocommit=False, IDLE` reads in `REPEATABLE READ, READ ONLY`
    with zero `IDLE -> INTRANS` leak while preserving caller `INTRANS` and
    `MagicMock` compatibility (#3319)."""
    wrap_tx, cursor_fn, tx_fn = _inspect_conn(conn, action=action, require_transaction=True)
    if wrap_tx:
        with tx_fn():
            with cursor_fn() as cur:
                cur.execute(
                    "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY"
                )
            yield
        return
    yield


@contextmanager
def _write_tx(conn, *, action: str):
    """Wrap `autocommit=False, IDLE` writes in `conn.transaction()` with zero
    `IDLE -> INTRANS` leak while preserving caller `INTRANS`, `autocommit=True`,
    and `MagicMock` compatibility (#3319)."""
    wrap_tx, cursor_fn, tx_fn = _inspect_conn(conn, action=action, require_transaction=True)
    if wrap_tx:
        with tx_fn():
            yield cursor_fn
        return
    yield cursor_fn

#: PROVISIONAL (ruling 209): the code's digits, drawn from `secrets`.
CODE_DIGITS = 8
#: PROVISIONAL (ruling 209): a code's life, from the moment it is committed `sending`.
CODE_MINUTES = 10
#: PROVISIONAL (ruling 209): a request not sent within this is `stale`.
STALE_MINUTES = 10
#: PROVISIONAL (ruling 209): sends per number, (count, window minutes), short and long.
CAP_SHORT = (3, 15)
#: PROVISIONAL (ruling 209)
CAP_LONG = (5, 24 * 60)
#: PROVISIONAL (ruling 209): rows sent per beat.
SENDS_PER_BEAT = 20
#: PROVISIONAL (ruling 209): seconds the lane may keep handing rows to the wire in one beat.
MEMBER_CODE_BUDGET_SECONDS = 5.0

_HANDLE = b"libration.member_handle\x00"
_CODE = b"libration.member_code\x00"
_log = logging.getLogger(__name__)

#: Fail-closed institutional mirror source prefixes for Ruling #504 ("the campus's own
#: records last gave it to her"). Member-originated (`member_sms_start`, `member_sms_stop`,
#: `member_sms_stop_all`, `member.declaration`), self-asserted, unknown, blank, padded, or
#: non-ASCII sources are refused.
_CAMPUS_CONTACT_SOURCE_PREFIXES = (
    "sis.",
    "hr.",
    "registrar.",
    "directory.",
    "idp.",
    "campus.",
)


def _is_campus_contact_source(source: object) -> bool:
    """Return True iff `source` names a campus institutional mirror feed (Ruling #504)."""
    if type(source) is not str or not source or len(source) > 64:
        return False
    if not all(0x21 <= ord(ch) <= 0x7E for ch in source):
        return False
    lowered = source.lower()
    if not lowered.startswith(_CAMPUS_CONTACT_SOURCE_PREFIXES):
        return False
    segments = lowered.split(".")
    if len(segments) < 2 or any(not seg for seg in segments):
        return False
    return all(
        seg[0].isalnum() and all(ch.isalnum() or ch in ("_", "-") for ch in seg)
        for seg in segments
    )


def _normalize_row_ts(rows) -> list[tuple[datetime, datetime]]:
    return [
        (
            _require_aware_datetime(row[3], field="as_of"),
            _require_aware_datetime(row[4], field="mirrored_at"),
        )
        for row in rows
    ]


def _campus_records_last_gave_to(live_holders, superseded_rows, sole_member: str) -> bool:
    """Return True iff `sole_member` holds a live campus-record contact row whose timestamps
    strictly dominate (`as_of > other.as_of` and `mirrored_at >= other.mirrored_at`):
      * every non-campus live contact row for `sole_member`,
      * every other live holder on the number, AND
      * every superseded campus-record assignment to another member on the number."""
    if type(sole_member) is not str:
        return False
    try:
        live_rows = tuple(live_holders)
        sup_rows = tuple(superseded_rows)
    except TypeError:
        return False
    if any(type(row) is not tuple or len(row) < 5 for row in live_rows):
        return False
    if any(type(row) is not tuple or len(row) < 5 for row in sup_rows):
        return False
    sole_rows = [row for row in live_rows if type(row[0]) is str and row[0] == sole_member]
    other_live_rows = [row for row in live_rows if type(row[0]) is not str or row[0] != sole_member]
    other_superseded_campus_rows = [
        row for row in sup_rows
        if (type(row[0]) is not str or row[0] != sole_member) and _is_campus_contact_source(row[2])
    ]
    sole_campus_rows = [row for row in sole_rows if _is_campus_contact_source(row[2])]
    sole_non_campus_rows = [row for row in sole_rows if not _is_campus_contact_source(row[2])]
    if not sole_campus_rows:
        return False
    try:
        sole_campus_ts = _normalize_row_ts(sole_campus_rows)
        competing_ts = (
            _normalize_row_ts(sole_non_campus_rows)
            + _normalize_row_ts(other_live_rows)
            + _normalize_row_ts(other_superseded_campus_rows)
        )
    except ValueError:
        return False
    return any(
        all(c_as_of > comp_as_of and c_mirrored >= comp_mirrored for comp_as_of, comp_mirrored in competing_ts)
        for c_as_of, c_mirrored in sole_campus_ts
    )


def _is_genuinely_visible_char(ch: str) -> bool:
    return ch.isprintable() and not ch.isspace() and ord(ch) not in _NON_VISIBLE_EXTRA


def _require_endpoint(endpoint: object) -> str:
    """Enforce exact `str`, bounded length (`<= MAX_ENDPOINT_LENGTH`), trimmed
    (no leading/trailing whitespace or invisible/Braille-blank characters), and
    genuinely visible single-line text without reflecting the raw value."""
    if type(endpoint) is not str:
        raise ValueError("endpoint must be a non-empty plain-text string")
    if not endpoint or len(endpoint) > MAX_ENDPOINT_LENGTH:
        raise ValueError(f"endpoint must be between 1 and {MAX_ENDPOINT_LENGTH} characters")
    endpoint = require_visible_single_line(endpoint, field="endpoint")
    if not _is_genuinely_visible_char(endpoint[0]) or not _is_genuinely_visible_char(endpoint[-1]):
        raise ValueError("endpoint must be trimmed with no leading or trailing whitespace or invisible characters")
    if not any(_is_genuinely_visible_char(ch) for ch in endpoint):
        raise ValueError("endpoint must contain at least one visible character")
    return endpoint


def secret() -> bytes | None:
    """`SPINE_SESSION_SECRET`, read every call; unset, empty, or with no visible character (white space or
    zero-width characters only, a key anyone would guess) is unconfigured, by the product's one reader of
    "blank" (`reasons.has_visible_character`). Never `session._secret`'s per-process fallback, which would forget
    every code at a restart."""
    value = os.environ.get("SPINE_SESSION_SECRET")
    if type(value) is not str or not has_visible_character(value) or "\x00" in value:
        return None
    try:
        return value.encode("utf-8")
    except UnicodeEncodeError:
        return None


def handle_mac(key: bytes, tenant_id: str, handle: str) -> bytes:
    tenant_id = _require_uuid(tenant_id, field="tenant_id")
    if type(key) is not bytes or not key:
        raise ValueError("key must be non-empty bytes")
    if type(handle) is not str or not handle:
        raise ValueError("handle must be a non-empty exact str")
    if "\x00" in handle:
        raise ValueError("handle must not contain NUL bytes")
    try:
        handle_bytes = handle.encode("utf-8")
    except UnicodeEncodeError:
        raise ValueError("handle must be valid UTF-8") from None
    return hmac.new(key, _HANDLE + tenant_id.encode("ascii") + handle_bytes, hashlib.sha256).digest()


def code_mac(key: bytes, tenant_id: str, challenge_hash: bytes, code: str) -> bytes:
    tenant_id = _require_uuid(tenant_id, field="tenant_id")
    if type(key) is not bytes or not key:
        raise ValueError("key must be non-empty bytes")
    if type(challenge_hash) is not bytes or len(challenge_hash) != 32:
        raise ValueError("challenge_hash must be 32 raw bytes")
    if type(code) is not str or not code:
        raise ValueError("code must be a non-empty exact str")
    if "\x00" in code:
        raise ValueError("code must not contain NUL bytes")
    try:
        code_bytes = code.encode("ascii")
    except UnicodeEncodeError:
        raise ValueError("code must be ASCII") from None
    return hmac.new(key, _CODE + tenant_id.encode("ascii") + challenge_hash + code_bytes, hashlib.sha256).digest()


# ── the request ─────────────────────────────────────────────────────────────────────────────────────────────────
#: ONE statement for every readable phone number, whatever the database holds: no lock, and no read of a
#: suppression, a freeze, a membership or a source. A double tap (this browser already has this number queued)
#: inserts nothing.
_REQUEST = (
    "INSERT INTO spine.member_sign_ins (tenant_id, kind, channel, challenge_hash, handle_mac, contact_ids, "
    "requested_at, state, tries) "
    "SELECT %(t)s, 'code', 'sms', %(c)s, %(h)s, ARRAY(SELECT m.contact_id FROM spine.member_contacts m "
    "WHERE m.tenant_id = %(t)s AND m.channel = 'sms' AND m.endpoint = %(e)s AND m.superseded_at IS NULL "
    "ORDER BY m.contact_id), clock_timestamp(), 'queued', 0 "
    "ON CONFLICT (tenant_id, challenge_hash, handle_mac) WHERE state = 'queued' DO NOTHING")


def request(conn, *, tenant_id: str, challenge_hash: bytes, endpoint: str) -> None:
    tenant_id = _require_uuid(tenant_id, field="tenant_id")
    key = secret()
    if key is None:
        raise ValueError("SPINE_SESSION_SECRET is unset or has no visible character")
    if type(challenge_hash) is not bytes or len(challenge_hash) != 32:
        raise ValueError("challenge_hash must be 32 raw bytes")
    endpoint = _require_endpoint(endpoint)
    mac = handle_mac(key, tenant_id, endpoint)
    with _write_tx(conn, action="member_sign_in.request") as cursor_fn:
        with cursor_fn() as cur:
            assert_session_tenant(cur, tenant_id)
            cur.execute(_REQUEST, {"t": tenant_id, "c": challenge_hash, "e": endpoint, "h": mac})


# ── the lane ────────────────────────────────────────────────────────────────────────────────────────────────────
def _tally(report: dict, key: str, n: int = 1) -> None:
    if type(n) is not int or n < 0:
        raise ValueError("member_sign_in._tally count must be a non-negative exact int")
    if n:
        report[key] = report.get(key, 0) + n


def _is_frozen(cur, tenant_id: str) -> bool:
    frozen = send_frozen(cur, tenant_id)
    if type(frozen) is not tuple or len(frozen) != 2:
        return True
    return frozen[0] is not False or frozen[1] is not False


def _settle(cur, tenant_id: str, outcome: str, where: str) -> int:
    """One statement: every queued row `where` holds is done as `outcome`. Rows another lane holds are skipped."""
    tenant_id = _require_uuid(tenant_id, field="tenant_id")
    _assert_cursor_ready(cur, action="member_sign_in._settle")
    assert_session_tenant(cur, tenant_id)
    if type(outcome) is not str or outcome not in _VALID_OUTCOMES:
        raise ValueError("outcome must be a known member_sign_in outcome")
    if type(where) is not str or where not in _SETTLE_WHERES:
        raise ValueError("where clause must be an allowlisted member_sign_in predicate")
    cur.execute(
        "UPDATE spine.member_sign_ins SET state = 'done', outcome = %(o)s, contact_ids = NULL "
        "WHERE tenant_id = %(t)s AND sign_in_id IN (SELECT s.sign_in_id FROM spine.member_sign_ins s "
        "WHERE s.tenant_id = %(t)s AND s.state = 'queued' " + where + " FOR UPDATE SKIP LOCKED)",
        {"o": outcome, "t": tenant_id, "m": STALE_MINUTES})
    rc = cur.rowcount
    if type(rc) is not int or rc < 0:
        raise RuntimeError("member_sign_in._settle received invalid cursor rowcount")
    return rc


def lane(conn, *, tenant_id: str, adapter, budget) -> dict:
    """THE MEMBER CODE ORGAN (`worker.beat`, last). Counts by outcome class only."""
    tenant_id = _require_uuid(tenant_id, field="tenant_id")
    with _read_snapshot(conn, action="member_sign_in.lane"):
        if not fictional(conn, tenant_id):
            return {"enclosure": "not_fictional"}
    key = secret()
    if key is None:
        return {"unconfigured": "SPINE_SESSION_SECRET"}
    budget_spent = _read_spent(budget)
    if not callable(budget_spent):
        raise ValueError("budget must provide a callable spent() method")
    report: dict = {}
    _, cursor_fn, tx_fn = _inspect_conn(conn, action="member_sign_in.lane", require_transaction=True)
    with tx_fn(), cursor_fn() as cur:
        assert_session_tenant(cur, tenant_id)
        if _is_frozen(cur, tenant_id):
            _tally(report, "frozen", _settle(cur, tenant_id, "frozen", ""))
            return report
        _tally(report, "stale", _settle(cur, tenant_id, "stale", _SETTLE_STALE_WHERE))
        _tally(report, "not_on_file", _settle(cur, tenant_id, "not_on_file", _SETTLE_EMPTY_CONTACTS_WHERE))
    tried: list[str] = []
    moved: list[str] = []
    while len(moved) < SENDS_PER_BEAT:
        try:
            spent = budget_spent()
        except Exception as exc:  # noqa: BLE001 — fail closed on budget error (#3684)
            report.setdefault("errors", []).append(
                {"code": "budget", "error": _safe_type_name(type(exc))}
            )
            _tally(report, "over_budget")
            break
        if type(spent) is not bool:
            report.setdefault("errors", []).append(
                {"code": "budget", "error": "TypeError"}
            )
            _tally(report, "over_budget")
            break
        if spent:
            _tally(report, "over_budget")
            break
        claimed = len(tried)
        try:
            outcome = _one(conn, tenant_id, key, adapter, tried, moved)
        except Exception as exc:  # noqa: BLE001 — one row, never the organ
            report.setdefault("errors", []).append({"code": "send", "error": _safe_type_name(type(exc))})
            if len(tried) == claimed:
                break
            continue
        if outcome is None:
            break
        _tally(report, outcome)
    return report


#: The oldest queued row not yet tried this beat, locked; another lane's row is skipped.
_CLAIM = ("SELECT s.sign_in_id::text FROM spine.member_sign_ins s WHERE s.tenant_id = %s AND s.state = 'queued' "
          "AND NOT (s.sign_in_id = ANY(%s::uuid[])) ORDER BY s.requested_at, s.sign_in_id LIMIT 1 "
          "FOR UPDATE SKIP LOCKED")
_ROW = ("SELECT s.state, s.challenge_hash, s.handle_mac, s.contact_ids, s.requested_at "
        "FROM spine.member_sign_ins s "
        "WHERE s.tenant_id = %s AND s.sign_in_id = %s FOR UPDATE")


def _done(cur, tenant_id: str, sign_in_id: str, outcome: str, state: str = "queued") -> None:
    tenant_id = _require_uuid(tenant_id, field="tenant_id")
    _assert_cursor_ready(cur, action="member_sign_in._done")
    assert_session_tenant(cur, tenant_id)
    sign_in_id = _require_uuid(sign_in_id, field="sign_in_id")
    if type(outcome) is not str or outcome not in _VALID_OUTCOMES:
        raise ValueError("outcome must be a known member_sign_in outcome")
    if type(state) is not str or state not in ("queued", "sending"):
        raise ValueError("state must be 'queued' or 'sending'")
    cur.execute("UPDATE spine.member_sign_ins SET state = 'done', outcome = %s, contact_ids = NULL "
                "WHERE tenant_id = %s AND sign_in_id = %s AND state = %s", (outcome, tenant_id, sign_in_id, state))


def _check_locked(
    cur,
    tenant_id: str,
    row,
    *,
    key: bytes | None = None,
) -> tuple[str | None, str | None, datetime | None]:
    """The checks, in their order, on a locked queued row:
    `(outcome, None, None)` or `(None, endpoint, post_lock_at)`."""
    tenant_id = _require_uuid(tenant_id, field="tenant_id")
    _assert_cursor_ready(cur, action="member_sign_in._check")
    assert_session_tenant(cur, tenant_id)
    if key is None:
        key = secret()
        if key is None:
            raise ValueError("SPINE_SESSION_SECRET is unset or has no visible character")
    elif type(key) is not bytes or not key:
        raise ValueError("key must be non-empty bytes")
    if type(row) is not tuple or len(row) != 5:
        raise ValueError("member_sign_in._check requires a 5-tuple row")
    _state, challenge, mac, contact_ids, requested_at = row
    _as_exact_bytes(challenge, field="challenge_hash", expected_len=32)
    mac_bytes = _as_exact_bytes(mac, field="handle_mac", expected_len=32)
    if contact_ids is not None and type(contact_ids) is not list and type(contact_ids) is not tuple:
        raise ValueError("member_sign_in._check requires contact_ids to be None, list, or tuple")
    canon_contact_ids = [
        _require_uuid(cid, field="contact_id")
        for cid in (contact_ids or ())
    ]
    requested_at = _require_aware_datetime(requested_at, field="requested_at")
    if not canon_contact_ids:
        return "not_on_file", None, None
    # #3597: filter strictly to `c.channel = 'sms'` and verify `row.handle_mac`
    # against `handle_mac(key, tenant_id, endpoint)` under the active key before
    # acquiring the per-number advisory lock or counting rate caps.
    cur.execute(
        "SELECT DISTINCT c.endpoint FROM spine.member_contacts c "
        "WHERE c.tenant_id = %s AND c.channel = 'sms' AND c.contact_id = ANY(%s::uuid[])",
        (tenant_id, canon_contact_ids),
    )
    endpoints = cur.fetchall()
    if len(endpoints) != 1 or type(endpoints[0]) is not tuple or len(endpoints[0]) != 1:
        return "not_on_file", None, None
    [(endpoint,)] = endpoints
    if not is_visible_single_line(endpoint):
        return "not_on_file", None, None
    expected_mac = handle_mac(key, tenant_id, endpoint)
    if not hmac.compare_digest(mac_bytes, expected_mac):
        return "not_on_file", None, None
    cur.execute(
        "SELECT pg_advisory_xact_lock(hashtextextended('member_code:' || %s || ':sms:' || %s, 0))",
        (tenant_id, expected_mac.hex()),
    )
    # #3596 (D2 rule): read `clock_timestamp()` strictly AFTER acquiring the
    # blocking advisory lock so staleness, membership validity, rate-cap windows,
    # `sent_at`, and `expires_at` never evaluate against a frozen pre-lock `now()`.
    cur.execute("SELECT clock_timestamp()")
    clock_row = cur.fetchone()
    if type(clock_row) is not tuple or len(clock_row) != 1:
        raise RuntimeError("member_sign_in._check failed to read database clock_timestamp()")
    at = _require_aware_datetime(clock_row[0], field="clock_timestamp")
    if _is_frozen(cur, tenant_id):
        return "frozen", None, None
    if (at - requested_at) > timedelta(minutes=STALE_MINUTES):
        return "stale", None, None
    cur.execute(
        "SELECT c.member_ref, c.opted_out, c.source, c.as_of, c.mirrored_at, "
        "EXISTS (SELECT 1 FROM spine.memberships m WHERE m.tenant_id = %s "
        "AND m.member_ref = c.member_ref AND m.superseded_at IS NULL "
        "AND m.valid_from <= %s::timestamptz "
        "AND (m.valid_to IS NULL OR m.valid_to > %s::timestamptz)), "
        "c.superseded_at IS NULL FROM spine.member_contacts c "
        "WHERE c.tenant_id = %s AND c.channel = 'sms' AND c.endpoint = %s",
        (tenant_id, at, at, tenant_id, endpoint),
    )
    all_rows = cur.fetchall()
    for r in all_rows:
        if type(r) is not tuple or len(r) != 7 or type(r[5]) is not bool or type(r[6]) is not bool:
            return "not_on_file", None, None
    live_holders = [r for r in all_rows if r[6]]
    superseded_rows = [r for r in all_rows if not r[6]]
    if not live_holders:
        return "not_on_file", None, None
    current_rows = [r for r in live_holders if r[5]]
    if not current_rows:
        return "not_sent_departed", None, None
    if any(type(r[0]) is not str for r in current_rows):
        return "not_on_file", None, None
    current_members = {r[0] for r in current_rows}
    if len(current_members) != 1:
        return "not_on_file", None, None
    [sole_member] = current_members
    if (
        not is_visible_single_line(sole_member)
        or sole_member[0].isspace()
        or sole_member[-1].isspace()
        or any(type(r[0]) is str and r[0] == sole_member and not r[5] for r in live_holders)
    ):
        return "not_on_file", None, None
    cur.execute(
        "SELECT EXISTS (SELECT 1 FROM spine.channel_suppressions x WHERE x.tenant_id = %s "
        "AND x.channel = 'sms' AND x.endpoint = %s AND x.suppressed AND x.superseded_at IS NULL)",
        (tenant_id, endpoint),
    )
    supp_row = cur.fetchone()
    if type(supp_row) is not tuple or len(supp_row) != 1 or type(supp_row[0]) is not bool:
        return "suppressed", None, None
    if supp_row[0] or any(r[1] is not False for r in live_holders):
        return "suppressed", None, None
    if not _campus_records_last_gave_to(live_holders, superseded_rows, sole_member):
        return "not_on_file", None, None
    cur.execute(
        "SELECT count(*) FILTER (WHERE s.sent_at > %s::timestamptz - make_interval(mins => %s)), "
        "count(*) FILTER (WHERE s.sent_at > %s::timestamptz - make_interval(mins => %s)) "
        "FROM spine.member_sign_ins s "
        "WHERE s.tenant_id = %s AND s.kind = 'code' AND s.channel = 'sms' AND s.handle_mac = %s "
        "AND (s.state = 'sending' OR s.outcome IN ('sent', 'ambiguous'))",
        (at, CAP_SHORT[1], at, CAP_LONG[1], tenant_id, expected_mac),
    )
    cap_row = cur.fetchone()
    if (
        type(cap_row) is not tuple
        or len(cap_row) != 2
        or type(cap_row[0]) is not int
        or type(cap_row[1]) is not int
    ):
        raise RuntimeError("member_sign_in._check failed to read rate-cap counts")
    short, long_ = cap_row
    if short >= CAP_SHORT[0] or long_ >= CAP_LONG[0]:
        return "throttled", None, None
    return None, endpoint, at


def _check(cur, tenant_id: str, row, *, key: bytes | None = None) -> tuple[str | None, str | None]:
    """The checks, in their order, on a locked queued row: `(outcome, None)` or `(None, endpoint)`."""
    outcome, endpoint, _at = _check_locked(cur, tenant_id, row, key=key)
    return outcome, endpoint


def _body(code: str) -> str:
    from packages.spine.api.member_code import CODE_MESSAGE  # the seated words' one home
    return CODE_MESSAGE.replace("{code}", code).replace("{minutes}", str(CODE_MINUTES))


def _one(conn, tenant_id: str, key: bytes, adapter, tried: list, moved: list) -> str | None:
    """T1 (the checks, the code drawn, nothing written), the wire opened with no transaction open, T1 again (every
    check re-run; then `sending`), the wire written, T2 (its answer). Follows `ride_back._send_one`."""
    tenant_id = _require_uuid(tenant_id, field="tenant_id")
    _, cursor_fn, tx_fn = _inspect_conn(conn, action="member_sign_in._one", require_transaction=True)
    with tx_fn(), cursor_fn() as cur:
        assert_session_tenant(cur, tenant_id)
        if type(key) is not bytes or not key:
            raise ValueError("key must be non-empty bytes")
        if type(tried) is not list:
            raise ValueError("tried must be a list of sign_in_id UUIDs")
        if type(moved) is not list:
            raise ValueError("moved must be a list")
        tried_ids = [
            _require_uuid(sid, field="sign_in_id") for sid in tried
        ]
        cur.execute(_CLAIM, (tenant_id, tried_ids))
        claimed = cur.fetchone()
        if claimed is None:
            return None
        if type(claimed) is not tuple or len(claimed) != 1:
            raise RuntimeError("member_sign_in._one received malformed claim row")
        sign_in_id = _require_uuid(claimed[0], field="sign_in_id")
        tried.append(sign_in_id)
        cur.execute(_ROW, (tenant_id, sign_in_id))
        row = cur.fetchone()
        if row is None or type(row) is not tuple or len(row) != 5 or type(row[0]) is not str or row[0] != "queued":
            return "contended"
        outcome, endpoint, _at = _check_locked(cur, tenant_id, row, key=key)
        if outcome is not None:
            _done(cur, tenant_id, sign_in_id, outcome)
            return outcome
    challenge = _as_exact_bytes(row[1], field="challenge_hash", expected_len=32)
    code = f"{secrets.randbelow(10 ** CODE_DIGITS):0{CODE_DIGITS}d}"
    try:
        wire_open = opened(adapter, endpoint=endpoint, body=_body(code), client_ref=sign_in_id)
    except SendNotAttempted:
        return "not_attempted"
    except SendRefused:
        _, cursor_fn, tx_fn = _inspect_conn(conn, action="member_sign_in._one", require_transaction=True)
        with tx_fn(), cursor_fn() as cur:
            assert_session_tenant(cur, tenant_id)
            _done(cur, tenant_id, sign_in_id, "refused")
        return "refused"
    try:
        _, cursor_fn, tx_fn = _inspect_conn(conn, action="member_sign_in._one", require_transaction=True)
        with tx_fn(), cursor_fn() as cur:
            assert_session_tenant(cur, tenant_id)
            cur.execute(_ROW, (tenant_id, sign_in_id))
            row = cur.fetchone()
            if row is None or type(row) is not tuple or len(row) != 5 or type(row[0]) is not str or row[0] != "queued":
                return "contended"
            outcome, again, at = _check_locked(cur, tenant_id, row, key=key)
            if outcome is not None:
                _done(cur, tenant_id, sign_in_id, outcome)
                return outcome
            if again != endpoint or _as_exact_bytes(row[1], field="challenge_hash", expected_len=32) != challenge:
                return "contended"
            cur.execute(
                "UPDATE spine.member_sign_ins SET state = 'sending', code_mac = %s, "
                "sent_at = %s::timestamptz, "
                "expires_at = %s::timestamptz + make_interval(mins => %s) "
                "WHERE tenant_id = %s AND sign_in_id = %s AND state = 'queued'",
                (code_mac(key, tenant_id, challenge, code), at, at, CODE_MINUTES, tenant_id, sign_in_id),
            )
            rc = cur.rowcount
            if type(rc) is not int:
                raise RuntimeError("member_sign_in._one received invalid sending rowcount")
            if rc == 0:
                return "contended"
            if rc != 1:
                raise RuntimeError("member_sign_in._one received unexpected sending rowcount")
        moved.append(sign_in_id)
        try:
            wire_open.send()
        except SendRefused:
            outcome = "refused"
        except (SendAmbiguous, SendNotAttempted):
            outcome = "ambiguous"
        except Exception as exc:  # noqa: BLE001 — post-commit wire failure must settle & scrub PII (#3684)
            _log.warning("member_sign_in wire send failed: %s", _safe_type_name(type(exc)))
            outcome = "ambiguous"
        else:
            outcome = "sent"
        _, cursor_fn, tx_fn = _inspect_conn(conn, action="member_sign_in._one", require_transaction=True)
        with tx_fn(), cursor_fn() as cur:
            assert_session_tenant(cur, tenant_id)
            _done(cur, tenant_id, sign_in_id, outcome, state="sending")
        return outcome
    finally:
        try:
            wire_open.close()
        except Exception as exc:  # noqa: BLE001 — teardown error must never abort settlement or mask an earlier failure
            _log.warning("member_sign_in wire close failed: %s", _safe_type_name(type(exc)))

