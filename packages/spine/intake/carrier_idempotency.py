"""Inbound carrier message idempotency (issue #486, DD-050).

Records each inbound SMS carrier delivery outcome in
`intake_meta.carrier_message_receipts` keyed on `(tenant_id, channel,
carrier_message_id)` so a carrier retry within the retention window replays
the exact recorded HTTP 200 outcome (`reply`, `disposition`,
`emergency_redirect`) without producing a second report, consent act, reply
side effect, or follow-up.

Laws enforced here:
  * **Strict tenant separation:** every statement carries `tenant_id = %s`
    under `FORCE ROW LEVEL SECURITY` (`tenant_isolation`) and asserts the
    session tenant via `assert_session_tenant`.
  * **Concurrency safety:** concurrent retries for the same
    `(tenant_id, channel, carrier_message_id)` serialize on a transaction-
    scoped advisory lock (`pg_advisory_xact_lock`) ordered strictly BEFORE
    `damper.submit_report`'s per-channel advisory lock (deadlock-free by
    construction). Under PostgreSQL READ COMMITTED, the waiting duplicate
    reads the winner's newly committed receipt and replays it without running
    a second intake or consent write.
  * **Retention window policy:** when the campus has an active approved
    institutional retention schedule in `spine.retention_policies`
    (`data_class = 'report_content' AND superseded_at IS NULL`), its
    `retention_seconds` and `policy_ref` govern `expires_at`. When no
    schedule has been established yet, a bounded provisional default window
    (`DEFAULT_RETENTION_SECONDS = 86_400`, 24 hours) applies with
    `policy_ref = None`. Once `expires_at <= clock_timestamp()`, the receipt no
    longer suppresses a fresh delivery and may be overwritten or swept by
    `sweep_expired_carrier_receipts`.
  * **DD-050 (savepoint resilience):** replay record lookup and write each
    run inside their own savepoint (`with conn.transaction():`). Any failure
    of the replay table (other than a concurrent duplicate's wait error or a
    dead database connection) rolls back only that savepoint and falls back
    to id-less delivery so no failure of the replay table can ever cost a
    texter her report, her STOP, or her emergency page.
"""
from __future__ import annotations

from dataclasses import dataclass
import logging
import re

import psycopg

try:
    from psycopg.pq import TransactionStatus as _PgTransactionStatus
    _PG_TX_INTRANS = _PgTransactionStatus.INTRANS
    _PG_TX_DEAD = frozenset((
        _PgTransactionStatus.INERROR,
        _PgTransactionStatus.UNKNOWN,
    ))
except ImportError:  # pragma: no cover — stdlib-only zero-DB test runs
    _PgTransactionStatus = None
    _PG_TX_INTRANS = None
    _PG_TX_DEAD = frozenset()

from packages.spine.reasons import (
    has_visible_character,
    require_canonical_uuid,
    require_visible_single_line,
)
from packages.spine.tenancy import assert_session_tenant

_log = logging.getLogger(__name__)

SMS_CARRIER_CHANNEL = "member_sms"
ALLOWED_CARRIER_CHANNELS = frozenset({SMS_CARRIER_CHANNEL})
ALLOWED_DISPOSITIONS = frozenset({"admitted", "queued", "consent", "help"})

MAX_CARRIER_MESSAGE_ID_LEN = 256
MAX_REPLY_TEXT_LEN = 4096
_UNSTORABLE_REPLY_RE = re.compile(r"[\x00\ud800-\udfff]")

#: Whole-second bounds aligned with `spine.retention_policies` (0156).
MIN_RETENTION_SECONDS = 60
MAX_RETENTION_SECONDS = 315_360_000

#: PROVISIONAL (ruling 209): 24-hour carrier retry deduplication window used
#: only when a campus has not yet established an active approved schedule in
#: `spine.retention_policies`.
DEFAULT_RETENTION_SECONDS = 86_400

_CONCURRENT_WAIT_ERRORS = (
    psycopg.errors.DeadlockDetected,
    psycopg.errors.LockNotAvailable,
    psycopg.errors.QueryCanceled,
    psycopg.errors.SerializationFailure,
)
_CONCURRENT_WAIT_SQLSTATES = frozenset({"40P01", "55P03", "57014", "40001"})


@dataclass(frozen=True)
class RecordedOutcome:
    """Recorded inbound carrier webhook outcome stored for retry replay."""

    status_code: int
    disposition: str
    reply: str
    emergency_redirect: bool
    policy_ref: str | None = None


def validate_carrier_message_id(value: str) -> str:
    """Validate an inbound carrier delivery identifier without mutating it.

    Refuses non-`str`, empty/blank/invisible strings, leading or trailing
    whitespace, control characters, newlines, bidi overrides, lone surrogates,
    and strings longer than `MAX_CARRIER_MESSAGE_ID_LEN` characters.
    """
    if type(value) is not str:
        raise ValueError("carrier_message_id must be a plain string")
    if len(value) < 1 or len(value) > MAX_CARRIER_MESSAGE_ID_LEN:
        raise ValueError(
            f"carrier_message_id must be 1..{MAX_CARRIER_MESSAGE_ID_LEN} characters"
        )
    require_visible_single_line(value, field="carrier_message_id")
    if value[0].isspace() or value[-1].isspace():
        raise ValueError("carrier_message_id must not have leading or trailing whitespace")
    return value


def _validate_channel(channel: str) -> str:
    if type(channel) is not str or channel not in ALLOWED_CARRIER_CHANNELS:
        raise ValueError(f"unsupported carrier channel: {channel!r}")
    return channel


def _validate_outcome(outcome: RecordedOutcome) -> RecordedOutcome:
    if type(outcome) is not RecordedOutcome:
        raise ValueError("outcome must be a RecordedOutcome")
    if type(outcome.status_code) is not int or outcome.status_code != 200:
        raise ValueError(f"only HTTP 200 outcomes may be recorded, got {outcome.status_code!r}")
    if type(outcome.disposition) is not str or outcome.disposition not in ALLOWED_DISPOSITIONS:
        raise ValueError(f"unknown disposition: {outcome.disposition!r}")
    if (
        type(outcome.reply) is not str
        or len(outcome.reply) < 1
        or len(outcome.reply) > MAX_REPLY_TEXT_LEN
        or _UNSTORABLE_REPLY_RE.search(outcome.reply) is not None
        or not has_visible_character(outcome.reply)
    ):
        raise ValueError("recorded reply must be bounded visible storable text")
    if type(outcome.emergency_redirect) is not bool:
        raise ValueError("emergency_redirect must be bool")
    return outcome


def _lock_key(tenant_id: str, channel: str, carrier_message_id: str) -> str:
    return f"carrier_idempotency:{tenant_id}:{channel}:{carrier_message_id}"


def _require_open_transaction(conn, *, action: str) -> None:
    """Require a live connection inside an active transaction (`INTRANS`) so
    `pg_advisory_xact_lock` stays held until the caller commits side effects
    and the replay receipt together. Minimal offline stubs lacking `conn.info`
    are tolerated, matching `consent_commands._assert_cursor_ready`."""
    if conn is None:
        raise RuntimeError(f"{action} refused: database connection is None")
    if getattr(conn, "closed", False) is True:
        raise RuntimeError(f"{action} refused: database connection is closed")
    if getattr(conn, "broken", False) is True:
        raise RuntimeError(f"{action} refused: database connection is broken")
    info = getattr(conn, "info", None)
    tx_status = getattr(info, "transaction_status", None) if info is not None else None
    if _PgTransactionStatus is not None and isinstance(tx_status, _PgTransactionStatus):
        if tx_status is not _PG_TX_INTRANS:
            raise RuntimeError(
                f"{action} refused: connection transaction_status is "
                f"{tx_status!r} (expected INTRANS)"
            )


def _is_dead_connection(conn, exc: BaseException) -> bool:
    if getattr(conn, "closed", False) is True or getattr(conn, "broken", False) is True:
        return True
    info = getattr(conn, "info", None)
    tx_status = getattr(info, "transaction_status", None) if info is not None else None
    if _PgTransactionStatus is not None and isinstance(tx_status, _PgTransactionStatus):
        if tx_status in _PG_TX_DEAD:
            return True
    return isinstance(exc, (psycopg.InterfaceError, OSError, MemoryError))


def _is_concurrent_wait_error(exc: BaseException) -> bool:
    if isinstance(exc, _CONCURRENT_WAIT_ERRORS):
        return True
    sqlstate = getattr(exc, "sqlstate", None)
    return isinstance(sqlstate, str) and sqlstate in _CONCURRENT_WAIT_SQLSTATES


def resolve_retention_window(conn, *, tenant_id: str) -> tuple[int, str | None]:
    """Return `(retention_seconds, policy_ref)` using the campus's active
    approved `spine.retention_policies` schedule when available, or
    `(DEFAULT_RETENTION_SECONDS, None)` otherwise.

    Runs inside its own savepoint so a policy lookup fault never aborts an
    enclosing delivery transaction (DD-050).
    """
    tid = require_canonical_uuid(tenant_id, field="tenant_id")
    try:
        with conn.transaction():
            with conn.cursor() as cur:
                assert_session_tenant(cur, tid)
                cur.execute(
                    "SELECT policy_ref, retention_seconds "
                    "FROM spine.retention_policies "
                    "WHERE tenant_id = %s AND data_class = %s "
                    "AND superseded_at IS NULL",
                    (tid, "report_content"),
                )
                row = cur.fetchone()
        if row is not None:
            policy_ref, seconds = row[0], row[1]
            if (
                type(policy_ref) is str
                and type(seconds) is int
                and MIN_RETENTION_SECONDS <= seconds <= MAX_RETENTION_SECONDS
            ):
                return seconds, policy_ref
    except psycopg.Error as exc:
        if _is_dead_connection(conn, exc) or _is_concurrent_wait_error(exc):
            raise
        _log.warning(
            "carrier idempotency: retention policy lookup failed (%s, SQLSTATE %s); "
            "using provisional fallback window",
            type(exc).__name__,
            getattr(exc, "sqlstate", None),
        )
    return DEFAULT_RETENTION_SECONDS, None


def lookup_recorded_outcome(
    conn,
    *,
    tenant_id: str,
    channel: str,
    carrier_message_id: str,
) -> tuple[RecordedOutcome | None, bool]:
    """Serialize concurrent deliveries for `(tenant_id, channel, carrier_message_id)`
    and return `(recorded_outcome, store_available)`.

    Must be called inside an open outer transaction (`with conn.transaction():`)
    so the advisory lock stays held until the caller commits the side effect
    and its receipt together.

    Per DD-050, the receipt table lookup runs under its own savepoint: any
    failure other than a concurrent duplicate's wait error or a dead
    connection rolls back only the savepoint and returns `(None, False)`,
    degrading cleanly to id-less delivery without losing the texter's report,
    STOP, or emergency page.
    """
    tid = require_canonical_uuid(tenant_id, field="tenant_id")
    ch = _validate_channel(channel)
    cid = validate_carrier_message_id(carrier_message_id)
    _require_open_transaction(conn, action="lookup_recorded_outcome")

    # Acquire transaction-scoped per-delivery advisory lock first. A wait
    # failure (DeadlockDetected / LockNotAvailable / QueryCanceled) is NOT
    # swallowed into id-less double-filing (DD-050).
    with conn.cursor() as cur:
        assert_session_tenant(cur, tid)
        cur.execute(
            "SELECT pg_catalog.pg_advisory_xact_lock("
            "pg_catalog.hashtextextended(%s, 0))",
            (_lock_key(tid, ch, cid),),
        )

    try:
        with conn.transaction():
            with conn.cursor() as cur:
                assert_session_tenant(cur, tid)
                cur.execute(
                    "SELECT status_code, disposition, reply_text, "
                    "emergency_redirect, policy_ref "
                    "FROM intake_meta.carrier_message_receipts "
                    "WHERE tenant_id = %s AND channel = %s "
                    "AND carrier_message_id = %s "
                    "AND expires_at > pg_catalog.clock_timestamp()",
                    (tid, ch, cid),
                )
                row = cur.fetchone()
    except psycopg.Error as exc:
        if _is_dead_connection(conn, exc) or _is_concurrent_wait_error(exc):
            raise
        _log.warning(
            "carrier idempotency: replay lookup failed (%s, SQLSTATE %s); "
            "continuing as id-less delivery (DD-050)",
            type(exc).__name__,
            getattr(exc, "sqlstate", None),
        )
        return None, False

    if row is None:
        return None, True
    return (
        RecordedOutcome(
            status_code=int(row[0]),
            disposition=str(row[1]),
            reply=str(row[2]),
            emergency_redirect=bool(row[3]),
            policy_ref=row[4],
        ),
        True,
    )


def record_delivery_outcome(
    conn,
    *,
    tenant_id: str,
    channel: str,
    carrier_message_id: str,
    outcome: RecordedOutcome,
) -> bool:
    """Persist a carrier delivery's recorded HTTP 200 outcome under its own
    savepoint (DD-050).

    Returns `True` when the receipt was recorded, or `False` if the replay
    store failed inside its savepoint (leaving the enclosing transaction and
    its committed report/STOP/page unharmed).
    """
    tid = require_canonical_uuid(tenant_id, field="tenant_id")
    ch = _validate_channel(channel)
    cid = validate_carrier_message_id(carrier_message_id)
    out = _validate_outcome(outcome)

    retention_seconds, policy_ref = resolve_retention_window(conn, tenant_id=tid)
    try:
        with conn.transaction():
            with conn.cursor() as cur:
                assert_session_tenant(cur, tid)
                cur.execute(
                    "WITH clk AS (SELECT pg_catalog.clock_timestamp() AS ts) "
                    "INSERT INTO intake_meta.carrier_message_receipts ("
                    "tenant_id, channel, carrier_message_id, status_code, "
                    "disposition, reply_text, emergency_redirect, "
                    "received_at, expires_at, policy_ref"
                    ") SELECT "
                    "%s, %s, %s, %s, %s, %s, %s, "
                    "clk.ts, "
                    "clk.ts + pg_catalog.make_interval(secs => %s), "
                    "%s "
                    "FROM clk "
                    "ON CONFLICT (tenant_id, channel, carrier_message_id) "
                    "DO UPDATE SET "
                    "status_code = EXCLUDED.status_code, "
                    "disposition = EXCLUDED.disposition, "
                    "reply_text = EXCLUDED.reply_text, "
                    "emergency_redirect = EXCLUDED.emergency_redirect, "
                    "received_at = EXCLUDED.received_at, "
                    "expires_at = EXCLUDED.expires_at, "
                    "policy_ref = EXCLUDED.policy_ref "
                    "WHERE intake_meta.carrier_message_receipts.tenant_id = %s "
                    "AND intake_meta.carrier_message_receipts.expires_at <= EXCLUDED.received_at",
                    (
                        tid,
                        ch,
                        cid,
                        out.status_code,
                        out.disposition,
                        out.reply,
                        out.emergency_redirect,
                        retention_seconds,
                        policy_ref,
                        tid,
                    ),
                )
                recorded = bool(cur.rowcount)
        return recorded
    except psycopg.Error as exc:
        if _is_dead_connection(conn, exc) or _is_concurrent_wait_error(exc):
            raise
        _log.warning(
            "carrier idempotency: replay write failed (%s, SQLSTATE %s); "
            "delivery proceeds without replay record (DD-050)",
            type(exc).__name__,
            getattr(exc, "sqlstate", None),
        )
        return False


def sweep_expired_carrier_receipts(conn, *, tenant_id: str) -> int:
    """Delete expired carrier delivery receipts for `tenant_id`. Returns count."""
    tid = require_canonical_uuid(tenant_id, field="tenant_id")
    with conn.transaction():
        with conn.cursor() as cur:
            assert_session_tenant(cur, tid)
            cur.execute(
                "DELETE FROM intake_meta.carrier_message_receipts "
                "WHERE tenant_id = %s AND expires_at <= pg_catalog.clock_timestamp()",
                (tid,),
            )
            return cur.rowcount
