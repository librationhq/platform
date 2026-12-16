"""RP-1 — an inbound SMS is threaded to the recent notice deliveries of
its From endpoint, as provenance only.

`thread` lists the SMS deliveries this campus's gateway accepted to the
sender's endpoint inside `WINDOW`; `sms_inbound` (`api/app.py`) merges
`provenance(threads, channel="sms")` into the report's provenance, so the
existing intake seal carries it into `report.received`. Nothing the sender
reads changes: the reply, its disposition and its redirect are computed
exactly as before, threaded or not.

**PROVENANCE, NEVER A TIER (rulings 144 and 145).** A sender's number is
not authentication. A delivery row proves only that a notice went to that
number, so every thread says `sender_verified: False`, and this module
never reads or writes the verification tier or the phone-match fact.
Matching is byte-exact on the endpoint, like the phone-match beside it.

**THE WINDOW IS PROVISIONAL (ruling 72).** `WINDOW` is 72 hours, measured
back from the moment of receipt to `delivery_projections.accepted_at`
(0089; a NULL accept never threads). The row that records this value
sits in the RP-1 settings section of `exchange/PROVISIONAL_SETTINGS.md`.

**THREADING NEVER BLOCKS A REPORT.** `thread` runs its whole body inside
`with cur.connection.transaction():` within one `try`. The route's
connection runs in autocommit, so there the block opens and commits a
transaction of its own; when a caller already holds a transaction open,
the same block is a savepoint, and a statement that fails inside it is
rolled back to that savepoint without aborting the caller's following
statement. Any exception returns `[]` and logs one line naming only the
exception's class: never the endpoint, the tenant, the text or a
delivery id.

**WHAT IT DOES NOT DO:** it routes no reply to a person (routing a reply
to its named owner belongs to a later unit), reads no email (the email
unit's), and verifies no sender (the inbound signature validator's unit).

ponytail: the read is unindexed on (tenant_id, channel, endpoint); add
that index in a migration when a campus's delivery count makes the scan
show up in the inbound route's latency.
ponytail: the query runs for every non-keyword text, so whether it runs
leaks nothing, but its result size is not equalized; pad or fix the work
if a timing oracle on the reply is ever measured.
ponytail: the list is unbounded (no LIMIT), so a long emergency with many
notices to one number seals a long list; cap it with a stated rule when a
measured provenance size calls for one.
ponytail: a failure is only logged; an operator-visible failure counter
waits for the unit in which a reply first reaches a person.
"""
import logging
import re
import uuid
from datetime import timedelta

from packages.spine.reasons import (
    is_visible_single_line,
    normalize_db_uuid,
    require_canonical_uuid,
)
from packages.spine.tenancy import assert_session_tenant

try:
    import psycopg as _psycopg
    from psycopg.pq import TransactionStatus as _PgTransactionStatus
    _TX_IDLE = _PgTransactionStatus.IDLE
    _TX_INTRANS = _PgTransactionStatus.INTRANS
    _TX_INERROR = _PgTransactionStatus.INERROR
    _TX_UNKNOWN = _PgTransactionStatus.UNKNOWN
    _FATAL_EXC_TYPES = (_psycopg.InterfaceError, OSError, MemoryError)
except ImportError:  # pragma: no cover — stdlib-only zero-DB test runs
    _PgTransactionStatus = None
    _TX_IDLE = None
    _TX_INTRANS = None
    _TX_INERROR = None
    _TX_UNKNOWN = None
    _FATAL_EXC_TYPES = (OSError, MemoryError)

log = logging.getLogger(__name__)

_SMS_CHANNEL = "sms"
_EXACT_MATCH = "exact"
_STRICT_UUID_RE = re.compile(
    r"\A[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\Z",
    re.ASCII,
)

#: PROVISIONAL (ruling 72), register row in exchange/PROVISIONAL_SETTINGS.md
#: (RP-1 settings). It mirrors the ratified ride-back non-response window
#: (`ride_back.py`: 0005, D-058, 72 h), the span the campus already waits
#: for a person's answer to its own text. It also bounds the reach of a
#: recycled number: a number reassigned to a new holder more than 72 hours
#: after a notice threads nothing, and `sender_verified: False` labels the
#: rest.
WINDOW = timedelta(hours=72)

#: Lawful 0070 delivery states that may be threaded into inbound report
#: provenance (#2718): post-accept active/delivered rungs only. Excludes
#: `failed`, `outcome_ambiguous`, `endpoint_suppressed`, `sending`, and
#: `queued`, because `0089` `accepted_at` is write-once and remains non-NULL
#: when a carrier DLR later demotes a dispatched/accepted SMS row to `failed`
#: (Ruling 161 / #512) or `outcome_ambiguous`.
THREADABLE_STATES = (
    "dispatched",
    "gateway_accepted",
    "carrier_delivered",
    "confirmed_read",
)

# Most recent accept first, then by delivery id: deterministic sealed bytes.
# #2717 (W6-3 reporter shield): join `spine.cards` and exclude any card with
# presumptive `implicated_refs` or any report whose `shield_level` is distinct
# from `'default'` (`'elevated'`), so notices on elevated cards never leak into
# an ordinary inbound SMS report's sealed `notice_thread` provenance.
# #2718 (Ruling 161 / 0089): whitelist post-accept active/delivered states so
# carrier-failed or ambiguous rows retaining write-once `accepted_at` never
# thread.
# #2954: anchor both window bounds on live `clock_timestamp()` (never
# transaction-start `now()`) and enforce `d.accepted_at <= clock_timestamp()`
# so future-dated rows never thread past the 72h recycled-number window.
_THREAD_SQL = (
    "SELECT d.delivery_id, d.notice_id, n.card_id "
    "FROM spine.delivery_projections d "
    "JOIN spine.notices n ON n.tenant_id = d.tenant_id "
    "AND n.notice_id = d.notice_id "
    "JOIN spine.cards c ON c.tenant_id = n.tenant_id "
    "AND c.card_id = n.card_id "
    "WHERE d.tenant_id = %s AND n.tenant_id = %s AND c.tenant_id = %s "
    "AND d.channel = %s AND d.endpoint = %s "
    "AND d.state = ANY(%s) "
    "AND d.accepted_at > clock_timestamp() - %s "
    "AND d.accepted_at <= clock_timestamp() "
    "AND (c.implicated_refs IS NULL OR cardinality(c.implicated_refs) = 0) "
    "AND NOT EXISTS ("
    "SELECT 1 FROM spine.reports r "
    "WHERE r.tenant_id = c.tenant_id AND r.card_id = c.card_id "
    "AND r.shield_level IS DISTINCT FROM 'default') "
    "ORDER BY d.accepted_at DESC, d.delivery_id")


def _require_sms_channel(channel: object) -> str:
    """RP-1 is strictly SMS-only (#2954): refuse email, voice, or non-str."""
    if type(channel) is not str or channel != _SMS_CHANNEL:
        raise ValueError("reply_thread supports only channel='sms'")
    return channel


def _require_canonical_delivery_id(value: object) -> str:
    """Validate `delivery_id` as a strict UUID and return canonical lowercase
    hyphenated text (#2954); never echo the rejected value."""
    if type(value) is uuid.UUID:
        return str(value)
    if type(value) is str and _STRICT_UUID_RE.fullmatch(value) is not None:
        return str(uuid.UUID(value))
    raise ValueError("reply_thread delivery_id must be a canonical UUID")


def _require_exact_match(value: object) -> str:
    """Validate `match` as exact `'exact'` (#2954); never echo the rejected value."""
    if type(value) is not str or value != _EXACT_MATCH:
        raise ValueError("reply_thread match must be 'exact'")
    return value


def _require_canonical_tenant_id(value: object) -> str:
    """Validate `tenant_id` as a strict PostgreSQL UUID input (exact `str` or
    exact `uuid.UUID`) without echoing the rejected value (#3294)."""
    try:
        return require_canonical_uuid(value, field="tenant_id")
    except ValueError:
        raise ValueError(
            "tenant_id must be a valid UUID (hyphenated, 32-hex, or braced)"
        ) from None


def _conn_flag_true(conn: object, attr: str) -> bool:
    """True when a connection's ``closed``/``broken`` attribute is a truthy
    exact ``bool`` or ``int`` (e.g. ``True`` or psycopg2-style ``1``), while
    staying compatible with minimal fakes and ``MagicMock`` doubles."""
    val = getattr(conn, attr, False)
    return (type(val) is bool or type(val) is int) and bool(val)


def _assert_usable_tx_status(conn: object) -> None:
    """Fail closed when a connection is closed/broken or in
    INERROR/ACTIVE/UNKNOWN so `thread()` never masks a dead connection or
    leaves `IDLE -> INTRANS` (#3294, #3487)."""
    if _conn_flag_true(conn, "closed"):
        raise RuntimeError("reply_thread refused: connection is closed")
    if _conn_flag_true(conn, "broken"):
        raise RuntimeError("reply_thread refused: connection is broken")
    info = getattr(conn, "info", None)
    tx_status = getattr(info, "transaction_status", None)
    if type(tx_status) is int and tx_status not in (0, 2):
        raise RuntimeError(
            "reply_thread refused: connection transaction_status is "
            f"{tx_status!r} (expected IDLE or INTRANS)"
        )
    if (
        _PgTransactionStatus is not None
        and isinstance(tx_status, _PgTransactionStatus)
        and tx_status is not _TX_IDLE
        and tx_status is not _TX_INTRANS
    ):
        raise RuntimeError(
            "reply_thread refused: connection transaction_status is "
            f"{tx_status!r} (expected IDLE or INTRANS)"
        )


def _is_fatal_conn_error(conn: object, exc: BaseException) -> bool:
    """True when `conn` became closed/broken or `UNKNOWN`/`INERROR`, or when
    `exc` is a fatal interface/OS/memory error (#3487)."""
    if _conn_flag_true(conn, "closed") or _conn_flag_true(conn, "broken"):
        return True
    info = getattr(conn, "info", None)
    tx_status = getattr(info, "transaction_status", None)
    if (
        _PgTransactionStatus is not None
        and isinstance(tx_status, _PgTransactionStatus)
        and (tx_status is _TX_UNKNOWN or tx_status is _TX_INERROR)
    ):
        return True
    if type(tx_status) is int and tx_status in (3, 4):
        return True
    return isinstance(exc, _FATAL_EXC_TYPES)


def thread(cur, *, tenant_id: str, endpoint: str, channel: str) -> list[dict]:
    """The non-elevated, active/delivered SMS deliveries accepted to
    `endpoint` inside `WINDOW` (and not future-dated), each
    `{"delivery_id", "notice_id", "card_id", "match"}`; `[]` on any
    post-guard DB failure or non-visible/control `str` endpoint (logged
    without PII).

    Canonicalizes `tenant_id` first (refusing `str`/`UUID` subclasses and
    `urn:uuid:` before SQL), enforces `assert_session_tenant(cur, tenant_id)`
    strictly before channel/endpoint validation, refuses `INERROR` connections,
    and runs inside `cur.connection.transaction()` so `autocommit=False, IDLE`
    never leaks `INTRANS` and caller-owned `INTRANS` is preserved via savepoint.
    """
    tenant_id = _require_canonical_tenant_id(tenant_id)
    _assert_usable_tx_status(cur.connection)
    validated = False
    try:
        with cur.connection.transaction():
            assert_session_tenant(cur, tenant_id)
            _require_sms_channel(channel)
            if type(endpoint) is not str:
                raise ValueError("reply_thread endpoint must be a string")
            if not is_visible_single_line(endpoint):
                log.warning("reply thread skipped: invalid_endpoint")
                return []
            validated = True
            cur.execute(_THREAD_SQL, (tenant_id, tenant_id, tenant_id,
                                      channel, endpoint,
                                      list(THREADABLE_STATES), WINDOW))
            rows = cur.fetchall()
    except Exception as exc:
        if not validated or _is_fatal_conn_error(cur.connection, exc):
            raise
        log.warning("reply thread skipped: %s", type(exc).__name__)
        return []
    return [{"delivery_id": normalize_db_uuid(d),
             "notice_id": normalize_db_uuid(n),
             "card_id": None if c is None else normalize_db_uuid(c),
             "match": _EXACT_MATCH}
            for d, n, c in rows]


def provenance(threads: list[dict], *, channel: str) -> dict:
    """`{}` for no threads, else the one sealed `notice_thread` shape.

    Enforces `channel == 'sms'`, strict pointer-identity `list`/`tuple` of
    exact `dict` entries, strict canonical UUID `delivery_id` (normalized to
    lowercase hyphenated text), and `match == 'exact'` loudly with
    `ValueError`."""
    _require_sms_channel(channel)
    t_threads = type(threads)
    if t_threads is not list and t_threads is not tuple:
        raise ValueError("reply_thread threads must be a list or tuple")
    items = tuple(
        list.__iter__(threads) if t_threads is list else tuple.__iter__(threads)
    )
    if not items:
        return {}
    deliveries: list[str] = []
    matches: list[str] = []
    for entry in items:
        if type(entry) is not dict:
            raise ValueError("reply_thread entry must be an exact dict")
        if (
            not dict.__contains__(entry, "delivery_id")
            or not dict.__contains__(entry, "match")
        ):
            raise ValueError(
                "reply_thread entry must include 'delivery_id' and 'match'"
            )
        deliveries.append(
            _require_canonical_delivery_id(dict.__getitem__(entry, "delivery_id"))
        )
        matches.append(_require_exact_match(dict.__getitem__(entry, "match")))
    return {"notice_thread": {
        "channel": _SMS_CHANNEL,
        "deliveries": deliveries,
        "matches": matches,
        "sender_verified": False}}
