"""Gate-6 rolling-window aggregate send cap (#655).

Single-signature notices of one campus/tenant cannot defeat E9.2's
blast-radius cap (ratified 150) by splitting an audience across multiple
smaller notices inside a rolling window (e.g. 2x80 or 4x50).

Counting law (#655):
  * "Summed" means DISTINCT people (`member_ref` / `recipient_ref`) reached
    on a single signature inside the rolling window, each counted once.
  * Two notices to the same people, or a correction to people already told,
    add 0 new people and are not held.
  * People reached by a notice signed by two distinct humans are NOT
    counted against a later single-signature notice, and a candidate notice
    carrying two distinct human approvals satisfies E9.2 and is allowed.
  * Two concurrent workers claiming, dispatching, or thawing over-cap
    sibling notices serialize per tenant inside PostgreSQL
    (`pg_advisory_xact_lock`) on PostgreSQL's own monotonic clock
    (`clock_timestamp()`) so at most one executes.
  * Held / quiet-hours notices cannot bypass the rolling window on thaw:
    actual provider-accept (`delivery_projections.accepted_at`), active
    wire movement, and locked thaw reservations (`outbox.payload_ref.thaw_at`)
    all enter the rolling-window denominator.
  * Once a notice is held for exceeding the rolling-window aggregate cap,
    it is NOT released merely by the window moving on; a fresh notice
    drafted/dispatched after the window slides past older deliveries (or a
    distinct second human approval) succeeds.

No schema migration is required:
  * The cap ceiling is read from `spine.send_policy` (`blast_radius_cap`,
    ratified 150). An optional positive integer `window_seconds` on that
    policy row overrides the provisional 24-hour default
    (`DEFAULT_AGGREGATE_CAP_WINDOW_SECONDS = 86400`) without altering
    `send_policy_value_is_typed`.
  * A durable hold marker (`aggregate_cap_hold`, containing integer counts,
    approval_id UUID, and timestamps only — zero PII) is recorded on the
    notice's 1:1 `spine.outbox.payload_ref` row (`0097`'s unique index
    guarantees one `notice.dispatch` row per notice).
"""
from __future__ import annotations

import json
import math
import re
import unicodedata
import uuid
from collections import UserString
from collections.abc import Mapping
from contextlib import contextmanager
from dataclasses import dataclass, replace
from datetime import datetime, timedelta, timezone
from typing import Iterable

try:
    from psycopg.pq import TransactionStatus as _PgTransactionStatus

    _TX_IDLE = _PgTransactionStatus.IDLE
    _TX_INTRANS = _PgTransactionStatus.INTRANS
except Exception:  # pragma: no cover — defensive fallback when psycopg is absent
    _PgTransactionStatus = None
    _TX_IDLE = None
    _TX_INTRANS = None

from packages.spine.reasons import has_visible_character, require_canonical_uuid
from packages.spine.tenancy import assert_session_tenant

#: Provisional rolling window duration (24 hours) until founder ratification
#: of a dedicated window setting. Overridable via an optional positive int
#: `window_seconds` key on `spine.send_policy` (`blast_radius_cap`).
DEFAULT_AGGREGATE_CAP_WINDOW_SECONDS = 86400

#: Upper bound on `window_seconds` (366 days) so a huge configured value fails
#: closed with `ValueError` / `EpochStale` rather than overflowing Python
#: `timedelta` (`OverflowError`) or PostgreSQL `make_interval`
#: (`DatetimeFieldOverflow`).
MAX_AGGREGATE_CAP_WINDOW_SECONDS = 366 * 86400

#: Short in-flight thaw claim lease (seconds) for `outbox.payload_ref.thaw_at`.
#: Covers the brief gap between `verify_hold_epoch` returning and `_drive_queued`
#: moving rows into `sending` / `dispatched` (where Source 2 carries the full
#: `window_seconds` accounting) so unroutable/stalled rows never permanently
#: consume cap slots across beats.
#:
#: Mandatory invariant: `THAW_LEASE_SECONDS <= SEND_UNKNOWN_SECONDS` (matching
#: PS-5's 60s dead-worker ceiling in `packages.spine.notify.send` and
#: `claim_for_send`'s `lease_seconds=60`). Live drives extend their lease via
#: `renew_notice_thaw` before every wire call, so a longer lease never protects
#: live workers — it only creates a split-brain lockout when a worker is
#: SIGKILLed mid-dispatch and `_resume_stranded` takes over past
#: `SEND_UNKNOWN_SECONDS`.
THAW_LEASE_SECONDS = 60

#: Namespace prefix for the per-tenant transaction-scoped advisory lock that
#: serializes aggregate-cap accounting, fence transitions, and hold thaws.
_LOCK_NAMESPACE = "spine:notify:aggregate_cap:"

#: Migration `0070`'s exact lawful `spine.delivery_projections.state` enum
#: values (`delivery_projections_state_check`).
DELIVERY_STATES_0070 = frozenset({
    "queued",
    "sending",
    "dispatched",
    "gateway_accepted",
    "carrier_delivered",
    "confirmed_read",
    "outcome_ambiguous",
    "endpoint_suppressed",
    "failed",
})

#: Lawful `0070` delivery states counted toward recipients (excludes
#: `endpoint_suppressed`, where a member was withheld/opted-out/withdrawn
#: before any wire handoff).
DELIVERY_COUNTED_STATES = (
    "queued",
    "sending",
    "dispatched",
    "gateway_accepted",
    "carrier_delivered",
    "confirmed_read",
    "outcome_ambiguous",
    "failed",
)

#: Counted `0070` delivery states that represent actual wire attempts or
#: completions (excludes unsent `queued` rows). Used to account for a notice
#: carrying an active `aggregate_cap_hold` without letting its unsent `queued`
#: rows block unrelated lawful notices.
DELIVERY_SENT_COUNTED_STATES = tuple(
    s for s in DELIVERY_COUNTED_STATES if s != "queued"
)

#: Lawful `0070` delivery states indicating active pre-accept wire handoff
#: (where `d.accepted_at IS NULL` and `updated_at` tracks active send/ambiguity).
#: Post-accept passive receipt states (`dispatched`, `gateway_accepted`,
#: `carrier_delivered`, `confirmed_read`) are anchored exclusively to immutable
#: `0089` `d.accepted_at` so late carrier DLRs never resurrect expired notices.
DELIVERY_WIRE_STATES = (
    "sending",
    "outcome_ambiguous",
)

#: Lawful `0070` non-accept states that may carry `attempt_count > 0` after
#: bytes have already left the wire (`outcome_ambiguous -> queued` via
#: `reconcile_ambiguous`, `sending -> failed`, or `queued ->
#: endpoint_suppressed` via notice resolve/expire, opt-out/withdrawal, or
#: sibling cancel after an ambiguous attempt). Anchored strictly to the
#: immutable `delivery.state_changed` (`to='sending'`) seal timestamp so
#: non-wire mutations to mutable `d.updated_at` never resurrect aged-out rows.
#: Post-accept passive receipt states (`dispatched`, `gateway_accepted`,
#: `carrier_delivered`, `confirmed_read`) are NEVER included here and stay
#: anchored strictly to immutable `0089` `d.accepted_at`.
DELIVERY_WIRE_SEALED_ATTEMPTED_STATES = (
    "queued",
    "failed",
    "endpoint_suppressed",
)

#: Subset of `DELIVERY_WIRE_SEALED_ATTEMPTED_STATES` admitted by the legacy
#: no-seal `d.updated_at` fallback ONLY when no `delivery.state_changed`
#: (`to='sending'`) seal exists for the delivery row (e.g. synthetic direct-SQL
#: fixtures). `endpoint_suppressed` is deliberately EXCLUDED so a non-wire
#: suppression can NEVER resurrect an aged-out row via mutable `d.updated_at`.
DELIVERY_WIRE_ATTEMPTED_FALLBACK_STATES = (
    "queued",
    "failed",
)

#: Strict calendar-valid ISO-8601 timestamptz grammar enforced before casting
#: JSONB strings to `::timestamptz` so malformed payload timestamps never crash
#: PostgreSQL or `psycopg` (`InvalidDatetimeFormat`, `DatetimeFieldOverflow`,
#: `InvalidTimeZoneDisplacementValue`, or Python `datetime` year out of range):
#:   * Year restricted to `0002..9998` so `±15:59` UTC normalization never
#:     crosses into year `0` (BC) or year `10000` (`datetime.MAXYEAR == 9999`).
#:   * Fractional seconds bounded to `1..6` digits (max length 32 << MAXDATELEN 128).
#:   * Timezone offset bounded to PostgreSQL's exact `±15:59` limit.
_ISO_YEAR_SAFE = (
    r"(?:000[2-9]|00[1-9][0-9]|0[1-9][0-9]{2}"
    r"|[1-8][0-9]{3}|9[0-8][0-9]{2}|99[0-8][0-9]|999[0-8])"
)
_ISO_LEAP_YEAR = (
    r"(?:[0-9]{2}(?:0[48]|[2468][048]|[13579][26])"
    r"|(?:0[48]|[2468][048]|[13579][26])00)"
)
_ISO_DATE_REGEX = (
    rf"(?:{_ISO_YEAR_SAFE}-(?:0[13578]|1[02])-(?:0[1-9]|[12][0-9]|3[01])"
    rf"|{_ISO_YEAR_SAFE}-(?:0[469]|11)-(?:0[1-9]|[12][0-9]|30)"
    rf"|{_ISO_YEAR_SAFE}-02-(?:0[1-9]|1[0-9]|2[0-8])"
    rf"|{_ISO_LEAP_YEAR}-02-29)"
)
_ISO_TIME_REGEX = r"(?:[01][0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9](?:\.[0-9]{1,6})?"
_ISO_TZ_REGEX = r"(?:[Zz]|[+-](?:0[0-9]|1[0-5]):?[0-5][0-9])"
_TIMESTAMPTZ_REGEX = rf"^{_ISO_DATE_REGEX}[T ]{_ISO_TIME_REGEX}{_ISO_TZ_REGEX}$"
_TIMESTAMPTZ_RE = re.compile(_TIMESTAMPTZ_REGEX)


def _safe_jsonb_timestamptz(text_expr: str) -> str:
    """Return a SQL expression that safely casts a JSONB text value to
    `timestamptz` iff it matches `_TIMESTAMPTZ_REGEX`, else NULL."""
    return (
        f"(CASE WHEN ({text_expr}) ~ '{_TIMESTAMPTZ_REGEX}' "
        f"THEN ({text_expr})::timestamptz END)"
    )

#: Exact shared UUID grammar enforced identically in Python (`_canonical_uuid` /
#: `dispatch._notice_of`) and PostgreSQL (`btrim(...) ~* _UUID_REGEX` + `::uuid`):
#: optional leading/trailing ASCII spaces, optional balanced `{...}` braces, and
#: either standard 8-4-4-4-12 hyphenated hex or plain 32-hex. Rejects mismatched
#: braces, `urn:uuid:`, and tabs/newlines so Python and SQL can never diverge.
_UUID_HEX_HYPHEN = r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"
_UUID_HEX_PLAIN = r"[0-9a-f]{32}"
_UUID_CORE = rf"(?:{_UUID_HEX_HYPHEN}|{_UUID_HEX_PLAIN})"
_UUID_REGEX = rf"^(?:\{{{_UUID_CORE}\}}|{_UUID_CORE})$"
_UUID_RE = re.compile(_UUID_REGEX, re.IGNORECASE)
def _outbox_notice_uuid(alias: str = "o") -> str:
    return (
        f"(CASE WHEN btrim({alias}.payload_ref->>'notice_id') ~* '{_UUID_REGEX}' "
        f"THEN btrim({alias}.payload_ref->>'notice_id')::uuid END)"
    )


_OUTBOX_NOTICE_UUID = _outbox_notice_uuid("o")
_SNAPSHOT_UUID = (
    f"(CASE WHEN btrim(a.artifact->>'snapshot_id') ~* '{_UUID_REGEX}' "
    "THEN btrim(a.artifact->>'snapshot_id')::uuid END)"
)


def _outbox_cap_held_sql(alias: str = "o") -> str:
    """Strict JSONB predicate matching `console/notice_read.py` (#2804):
    True iff `payload_ref->'aggregate_cap_hold'` is a JSON object whose
    `'held'` field is exact JSON boolean `true` (never string `'true'`).
    Always evaluates to a non-NULL boolean (`COALESCE(..., FALSE)`) so both
    positive and `NOT (...)` forms are safe when the key is absent."""
    return (
        f"COALESCE("
        f"jsonb_typeof({alias}.payload_ref->'aggregate_cap_hold') = 'object' "
        f"AND ({alias}.payload_ref->'aggregate_cap_hold'->'held') = 'true'::jsonb, "
        f"FALSE)"
    )

#: Strict allowlist of non-negative status values admitted on a
#: `second_approval` object when a `status` key is present.
_VALID_SECOND_APPROVAL_STATUSES = frozenset({"approved", "confirmed", "active"})


class EpochStale(Exception):
    """The authorization moved between the claim and the wire.

    Its own type because the caller must fail CLOSED on it — §5.7 says
    a stale claimant *"fails closed back to re-validation before the
    wire"*, which is a different act from a transport error or a
    provider refusal, and a bare `ValueError` would invite one `except`
    to swallow all three.
    """


class AggregateCapExceeded(EpochStale):
    """Typed refusal when a single-signature send breaches Gate 6's
    rolling-window aggregate cap or hits an existing aggregate-cap hold."""

    def __init__(self, message: str, *, decision: AggregateCapDecision | None = None):
        super().__init__(message)
        self.decision = decision


@dataclass(frozen=True)
class PriorDispatch:
    """One prior dispatched/executed/accepted notice in or near the rolling window."""

    tenant_id: str
    notice_id: str
    dispatched_at: datetime
    recipients: tuple[str, ...]
    two_human: bool = False


@dataclass(frozen=True)
class InFlightDispatch:
    """One live, unexpired single-signature outbox claim for the same tenant."""

    tenant_id: str
    notice_id: str
    recipients: tuple[str, ...]
    two_human: bool = False


@dataclass(frozen=True)
class AggregateCapDecision:
    """Structured, PII-free result of evaluating the rolling-window cap."""

    allowed: bool
    held_prior: bool
    cap: int
    window_seconds: int
    prior_distinct: int
    candidate_distinct: int
    combined_distinct: int
    in_flight_distinct: int
    reason: str | None = None
    vetted_delivery_ids: frozenset[str] | None = None


@dataclass(frozen=True)
class ThawGrant:
    """Result of `verify_hold_epoch(..., return_vetted=True)` (#2619).

    Carries the exclusive thaw lease token (or None when no lease was stamped)
    and the exact `vetted_delivery_ids` snapshot vetted under
    `lock_tenant_aggregate_cap` so `_drive_queued()` cannot drive rows requeued
    after the lock released. `vetted_delivery_ids` is None only for cap-exempt
    notices (`two_human` or `harm_correction`).
    """

    lease_id: str | None
    vetted_delivery_ids: frozenset[str] | None = None


_MIN_PG_UTC_OFFSET = timedelta(hours=-15, minutes=-59)
_MAX_PG_UTC_OFFSET = timedelta(hours=15, minutes=59)

_EXACT_JSON_NON_FLOAT_SCALARS = (type(None), bool, int, str)
_MAX_EXACT_JSON_DEPTH = 64
_MAX_EXACT_JSON_VISITS = 10_000


def _is_exact_json_value(
    value,
    *,
    _ancestors: set[int] | None = None,
    _validated: set[int] | None = None,
    _budget: list[int] | None = None,
    _depth: int = 0,
) -> bool:
    """Return True iff `value` is a cycle-free exact JSON value composed
    exclusively of exact `NoneType`, `bool`, `int`, finite `float`, `str`,
    `list`, and `dict` (with exact `str` keys) — never subclasses, non-finite
    floats (`NaN`/`Inf`), cycles, or exponential shared-DAG blowups."""
    budget = [_MAX_EXACT_JSON_VISITS] if _budget is None else _budget
    budget[0] -= 1
    if budget[0] < 0:
        return False
    t = type(value)
    if t in _EXACT_JSON_NON_FLOAT_SCALARS:
        return True
    if t is float:
        return math.isfinite(value)
    if _depth > _MAX_EXACT_JSON_DEPTH:
        return False
    if t is list:
        ancestors = set() if _ancestors is None else _ancestors
        validated = set() if _validated is None else _validated
        oid = id(value)
        if oid in ancestors:
            return False
        if oid in validated:
            return True
        ancestors.add(oid)
        try:
            for item in value:
                if not _is_exact_json_value(
                    item,
                    _ancestors=ancestors,
                    _validated=validated,
                    _budget=budget,
                    _depth=_depth + 1,
                ):
                    return False
        finally:
            ancestors.remove(oid)
        validated.add(oid)
        return True
    if t is dict:
        ancestors = set() if _ancestors is None else _ancestors
        validated = set() if _validated is None else _validated
        oid = id(value)
        if oid in ancestors:
            return False
        if oid in validated:
            return True
        ancestors.add(oid)
        try:
            for k, v in value.items():
                if type(k) is not str:
                    return False
                if not _is_exact_json_value(
                    v,
                    _ancestors=ancestors,
                    _validated=validated,
                    _budget=budget,
                    _depth=_depth + 1,
                ):
                    return False
        finally:
            ancestors.remove(oid)
        validated.add(oid)
        return True
    return False


def _is_exact_json_object(value) -> bool:
    return type(value) is dict and _is_exact_json_value(value)


def _cursor_tx_status(cur):
    conn = getattr(cur, "connection", None)
    if conn is None or _PgTransactionStatus is None:
        return None, None
    info = getattr(conn, "info", None)
    tx_status = getattr(info, "transaction_status", None)
    if not isinstance(tx_status, _PgTransactionStatus):
        return conn, None
    return conn, tx_status


@contextmanager
def _cursor_read_scope(cur):
    """Run a cursor read helper safely without leaking `INTRANS` on an
    `autocommit=False, IDLE` connection and failing closed on `INERROR` /
    `ACTIVE` / `UNKNOWN` states before running any SQL."""
    conn, tx_status = _cursor_tx_status(cur)
    if tx_status is None:
        yield
        return
    if tx_status == _TX_IDLE:
        if getattr(conn, "autocommit", False):
            yield
            return
        with conn.transaction():
            yield
        return
    if tx_status == _TX_INTRANS:
        yield
        return
    raise RuntimeError(
        f"aggregate_cap read refused: connection transaction_status is "
        f"{tx_status!r} (expected IDLE or INTRANS)"
    )


@contextmanager
def _rollback_if_started_from_idle(cur):
    """Guard a cursor write/lock helper: fail closed on `INERROR`/`ACTIVE`/
    `UNKNOWN` before SQL, preserve caller-owned `INTRANS` transactions, and
    roll back to `IDLE` if an `autocommit=False, IDLE` connection raises (or
    exits on a zero-write no-op via the yielded callback) after implicitly
    entering a transaction during tenancy verification."""
    conn, tx_status = _cursor_tx_status(cur)
    if tx_status is not None and tx_status not in (_TX_IDLE, _TX_INTRANS):
        raise RuntimeError(
            f"aggregate_cap refused: connection transaction_status is "
            f"{tx_status!r} (expected IDLE or INTRANS)"
        )
    started_from_idle = (
        conn is not None
        and tx_status == _TX_IDLE
        and not getattr(conn, "autocommit", False)
    )

    def _rollback_noop() -> None:
        if started_from_idle:
            cur_status = getattr(
                getattr(conn, "info", None), "transaction_status", None
            )
            if (
                _PgTransactionStatus is not None
                and isinstance(cur_status, _PgTransactionStatus)
                and cur_status != _TX_IDLE
            ):
                try:
                    conn.rollback()
                except Exception:
                    pass

    try:
        yield _rollback_noop
    except BaseException:
        _rollback_noop()
        raise


def should_stamp_aggregate_cap_hold(
    decision: AggregateCapDecision | None,
) -> bool:
    """Return True iff `decision` represents a genuine rolling-window
    aggregate-cap breach (`prior_distinct > 0`, `candidate_distinct > 0`,
    `candidate_distinct <= cap`, `combined_distinct > prior_distinct`,
    and `combined_distinct > cap`) that warrants persisting a sticky
    `aggregate_cap_hold`.

    A lone-notice or mid-race cap-drop (`prior_distinct == 0` or
    `candidate_distinct > cap`), a 0-new-people correction
    (`combined_distinct == prior_distinct`), or transient in-flight
    claim/thaw contention (`combined_distinct <= cap`) refuses or admits
    without permanently bricking the notice once policy or contention clears.
    """
    if type(decision) is not AggregateCapDecision:
        return False
    allowed = object.__getattribute__(decision, "allowed")
    held_prior = object.__getattribute__(decision, "held_prior")
    prior_distinct = object.__getattribute__(decision, "prior_distinct")
    candidate_distinct = object.__getattribute__(decision, "candidate_distinct")
    cap = object.__getattribute__(decision, "cap")
    combined_distinct = object.__getattribute__(decision, "combined_distinct")
    window_seconds = object.__getattribute__(decision, "window_seconds")
    return (
        allowed is False
        and held_prior is False
        and type(prior_distinct) is int
        and type(candidate_distinct) is int
        and type(cap) is int
        and type(combined_distinct) is int
        and type(window_seconds) is int
        and 0 < window_seconds <= MAX_AGGREGATE_CAP_WINDOW_SECONDS
        and prior_distinct > 0
        and candidate_distinct > 0
        and candidate_distinct <= cap
        and combined_distinct > prior_distinct
        and combined_distinct > cap
    )


def _require_aware_utc(clock: datetime, *, label: str = "clock") -> datetime:
    if type(clock) is not datetime or clock.tzinfo is None:
        raise ValueError(
            f"{label} must be an exact timezone-aware datetime (got {clock!r}): "
            "refusing to evaluate a rolling window on a naive or subclassed clock"
        )
    offset = clock.utcoffset()
    if type(offset) is not timedelta:
        raise ValueError(
            f"{label} must carry an exact timedelta UTC offset (got {offset!r}): "
            "refusing to evaluate a rolling window on a naive or invalid tzinfo"
        )
    if offset < _MIN_PG_UTC_OFFSET or offset > _MAX_PG_UTC_OFFSET:
        raise ValueError(
            f"{label} UTC offset {offset!r} exceeds PostgreSQL's ±15:59 bounds"
        )
    try:
        return (
            datetime(
                clock.year,
                clock.month,
                clock.day,
                clock.hour,
                clock.minute,
                clock.second,
                clock.microsecond,
                tzinfo=timezone.utc,
            )
            - offset
        )
    except OverflowError as exc:
        raise ValueError(
            f"{label} exceeds UTC datetime bounds"
        ) from exc


def _subtract_seconds_checked(ts_utc: datetime, seconds: int, *, label: str = "now") -> datetime:
    """Subtract `seconds` from `ts_utc`, translating `OverflowError` to `ValueError` (#2807)."""
    try:
        return ts_utc - timedelta(seconds=seconds)
    except OverflowError as exc:
        raise ValueError(
            f"{label} ({ts_utc.isoformat()}) - {seconds}s exceeds datetime bounds"
        ) from exc


def _canonical_uuid(value, *, label: str) -> str:
    """Normalize a UUID string to canonical lowercase hyphenated form using
    the exact same grammar as SQL (`btrim(...) ~* _UUID_REGEX` + `::uuid`)."""
    if type(value) is not str:
        raise ValueError(f"{label} must be an exact UUID string (got {value!r})")
    trimmed = value.strip(" ")
    if not _UUID_RE.fullmatch(trimmed):
        raise ValueError(f"malformed {label} {value!r}")
    try:
        return str(uuid.UUID(trimmed))
    except (ValueError, AttributeError, TypeError) as exc:
        raise ValueError(f"malformed {label} {value!r}") from exc


def canonical_tenant_id(tenant_id) -> str:
    """Normalize a tenant UUID to canonical lowercase hyphenated form.

    Fails closed with `ValueError` on missing, non-string, or malformed UUIDs
    so hyphenless, uppercase, or whitespace-padded spellings of the same
    campus always share the exact same advisory lock key and window
    denominator.
    """
    return _canonical_uuid(tenant_id, label="tenant_id")


def canonical_notice_id(notice_id) -> str:
    """Normalize a notice UUID to canonical lowercase hyphenated form.

    Fails closed with `ValueError` on missing, non-string, or malformed UUIDs
    so uppercase, hyphenless, or whitespace-padded spellings always match the
    exact same hold marker, outbox row, and self-exclusion predicate.
    """
    return _canonical_uuid(notice_id, label="notice_id")


_FORBIDDEN_MEMBER_CONTAINERS = (
    str,
    UserString,
    bytes,
    bytearray,
    memoryview,
    Mapping,
)


def _require_exact_bool(value, *, label: str) -> bool:
    if type(value) is not bool:
        raise ValueError(
            f"{label} must be an exact bool (got {type(value).__name__}: {value!r})"
        )
    return value


def _validate_window_seconds(window_seconds) -> int:
    if (
        type(window_seconds) is not int
        or window_seconds <= 0
        or window_seconds > MAX_AGGREGATE_CAP_WINDOW_SECONDS
    ):
        raise ValueError(f"invalid window_seconds {window_seconds!r}")
    return window_seconds


def _validate_lease_id(lease_id, *, allow_none: bool = False) -> str | None:
    if lease_id is None and allow_none:
        return None
    if (
        type(lease_id) is not str
        or not lease_id
        or not has_visible_character(lease_id)
        or any(_is_forbidden_approver_char(ch) for ch in lease_id)
    ):
        raise ValueError(f"invalid lease_id {lease_id!r}")
    return lease_id


def _collect_members(members, *, label: str) -> set[str]:
    if isinstance(members, _FORBIDDEN_MEMBER_CONTAINERS):
        raise ValueError(
            f"{label} must be an iterable of recipient strings, not "
            f"{type(members).__name__}"
        )
    try:
        iterator = iter(members)
    except TypeError as exc:
        raise ValueError(
            f"{label} must be an iterable of recipient strings "
            f"(got {type(members).__name__})"
        ) from exc
    out: set[str] = set()
    for m in iterator:
        if type(m) is not str or not has_visible_character(m):
            raise ValueError(
                f"{label} entries must be non-empty exact strings "
                f"(got {type(m).__name__}: {m!r})"
            )
        out.add(m)
    return out


def _safe_nonneg_int(value, default: int) -> int:
    if type(value) is int and value >= 0:
        return value
    return default


def _is_forbidden_approver_char(ch: str) -> bool:
    """True for any invisible, control, format, line/paragraph separator,
    non-ASCII space, default-ignorable, variation-selector, or blank-filler
    character that could spoof a distinct human approver identity."""
    if not ch.isprintable():
        return True
    cat = unicodedata.category(ch)
    if cat[0] == "C" or cat in ("Zl", "Zp"):
        return True
    cp = ord(ch)
    if cp in (
        0x034F,
        0x115F,
        0x1160,
        0x17B4,
        0x17B5,
        0x2800,
        0x3164,
        0xFFA0,
        0x13441,  # Egyptian Hieroglyph Full Blank
        0x13442,  # Egyptian Hieroglyph Half Blank
        0x16FE4,  # Khitan Small Script Filler
        0x1BC9D,  # Duployan Thick Letter Selector
        0x1D159,  # Musical Symbol Null Notehead
    ):
        return True
    if 0x180B <= cp <= 0x180F:
        return True
    if 0xFE00 <= cp <= 0xFE0F:
        return True
    if 0xE0000 <= cp <= 0xE0FFF:
        return True
    return False


def _nfkc_casefold(value: str) -> str:
    """Return Unicode §3.13 D145/D146 compatibility caseless closure
    (`NFKD -> casefold -> NFKD -> casefold -> NFKC`), closing Greek
    iota-subscript scalars (`U+1FB7`, `U+1FC7`, `U+1FF7`) identically across
    all case and normalization forms."""
    folded = unicodedata.normalize("NFKD", value).casefold()
    folded = unicodedata.normalize("NFKD", folded).casefold()
    return unicodedata.normalize("NFKC", folded)


def _normalize_approver_ref(ref) -> str | None:
    """Return Unicode §3.13 D145/D146 `toNFKC_Casefold`-closed approver ref
    (`NFKD -> casefold -> NFKD -> casefold -> NFKC`), or None if not an exact
    `str`, invisible, or carrying any forbidden control/format/separator/
    default-ignorable/blank character. Uses `has_visible_character` (never
    `.strip()` truthiness)."""
    if type(ref) is not str or not has_visible_character(ref):
        return None
    if any(_is_forbidden_approver_char(ch) for ch in ref):
        return None
    normalized = _nfkc_casefold(ref).strip()
    if not has_visible_character(normalized):
        return None
    if any(_is_forbidden_approver_char(ch) for ch in normalized):
        return None
    return normalized


def parse_cap_policy(cap_value) -> tuple[int, int]:
    """Validate `spine.send_policy` (`blast_radius_cap`) fail-closed.

    Returns `(cap, window_seconds)`. `cap` must be a non-negative integer
    (not bool). Optional `window_seconds`, if present, must be a positive
    integer (not bool) at most `MAX_AGGREGATE_CAP_WINDOW_SECONDS`; when
    absent, returns `DEFAULT_AGGREGATE_CAP_WINDOW_SECONDS`.
    """
    if not _is_exact_json_object(cap_value):
        raise ValueError(
            "the blast_radius_cap value is malformed — refusing to "
            "read a cap whose shape cannot be trusted"
        )
    cap = cap_value.get("cap")
    if type(cap) is not int or cap < 0:
        raise ValueError(
            "the blast_radius_cap value is malformed — refusing to "
            "read a cap whose shape cannot be trusted"
        )
    if "window_seconds" in cap_value:
        window_seconds = cap_value["window_seconds"]
        try:
            window_seconds = _validate_window_seconds(window_seconds)
        except ValueError as exc:
            raise ValueError(
                "the blast_radius_cap window_seconds value is malformed — "
                "refusing to read a rolling window whose shape cannot be trusted"
            ) from exc
    else:
        window_seconds = DEFAULT_AGGREGATE_CAP_WINDOW_SECONDS
    return cap, window_seconds


def is_two_human_approval(approver_ref, artifact) -> bool:
    """Return True iff the approval record carries two DISTINCT non-empty
    visible human approvers free of invisible/spoof Unicode characters and
    malformed `second_approval` structures.

    Compatible with the follow-up two-human second-signature ceremony
    (`artifact.second_approval.approver_ref` or `artifact.second_approver_ref`).
    Any malformed `second_approval` payload, revoked/rejected second approval,
    disagreement between `second_approval` and `second_approver_ref`,
    self-countersigning (exact, case-folded, NFKC-equivalent NFC/NFD,
    toNFKC_Casefold closure, or whitespace-padded), or forbidden Unicode
    character fails closed (False).
    """
    first = _normalize_approver_ref(approver_ref)
    if first is None or not _is_exact_json_object(artifact):
        return False

    has_obj = "second_approval" in artifact
    has_flat = "second_approver_ref" in artifact
    if not has_obj and not has_flat:
        return False

    second_from_obj: str | None = None
    if has_obj:
        second_obj = artifact["second_approval"]
        if type(second_obj) is not dict:
            return False
        if "revoked_at" in second_obj and second_obj["revoked_at"] is not None:
            return False
        if "revoked" in second_obj and second_obj["revoked"] is not False:
            return False
        if "approved" in second_obj and second_obj["approved"] is not True:
            return False
        if "status" in second_obj:
            status = second_obj["status"]
            if type(status) is not str or not has_visible_character(status):
                return False
            if any(_is_forbidden_approver_char(ch) for ch in status):
                return False
            norm_status = _nfkc_casefold(status).strip()
            if norm_status not in _VALID_SECOND_APPROVAL_STATUSES:
                return False
        second_from_obj = _normalize_approver_ref(second_obj.get("approver_ref"))
        if second_from_obj is None:
            return False

    second_from_flat: str | None = None
    if has_flat:
        second_from_flat = _normalize_approver_ref(artifact["second_approver_ref"])
        if second_from_flat is None:
            return False

    if has_obj and has_flat and second_from_obj != second_from_flat:
        return False

    second = second_from_obj if has_obj else second_from_flat
    if second is None:
        return False
    return first != second


def evaluate_windowed_aggregate_cap(
    *,
    tenant_id: str,
    cap: int,
    window_seconds: int,
    now: datetime,
    candidate_members: Iterable[str],
    prior_dispatches: Iterable[PriorDispatch],
    in_flight_dispatches: Iterable[InFlightDispatch] = (),
    prior_hold: dict | None = None,
    candidate_two_human: bool = False,
    harm_correction: bool = False,
    enforce_upper_bound: bool = True,
) -> AggregateCapDecision:
    """Pure, deterministic evaluation of Gate 6's rolling-window aggregate cap.

    All timestamps are explicit (never reads wall clock). Refusal messages
    carry counts and policy bounds only — zero recipient identifiers or PII.
    When `enforce_upper_bound` is False (live database-clock mode), any prior
    dispatch strictly after `cutoff` is counted even under slight cross-host
    clock skew so concurrent workers can never race past `<= now`.
    """
    canon_tenant = canonical_tenant_id(tenant_id)
    if type(cap) is not int or cap < 0:
        raise ValueError(f"invalid cap {cap!r}")
    window_seconds = _validate_window_seconds(window_seconds)
    now_utc = _require_aware_utc(now, label="now")
    candidate_two_human = _require_exact_bool(
        candidate_two_human, label="candidate_two_human"
    )
    harm_correction = _require_exact_bool(
        harm_correction, label="harm_correction"
    )
    enforce_upper_bound = _require_exact_bool(
        enforce_upper_bound, label="enforce_upper_bound"
    )
    cutoff = _subtract_seconds_checked(now_utc, window_seconds, label="now")

    hold_active = False
    held_cap_raw = None
    held_prior_raw = None
    held_combined_raw = None
    held_window_raw = None
    if prior_hold is not None:
        if not _is_exact_json_object(prior_hold):
            raise ValueError(
                f"prior_hold must be None or a plain JSON object dict "
                f"(got {type(prior_hold).__name__})"
            )
        if prior_hold.get("held") is True:
            hold_active = True
            held_cap_raw = prior_hold.get("cap")
            held_prior_raw = prior_hold.get("prior_distinct")
            held_combined_raw = prior_hold.get("combined_distinct")
            held_window_raw = prior_hold.get("window_seconds")

    candidate_set = _collect_members(candidate_members, label="candidate_members")
    candidate_count = len(candidate_set)

    if isinstance(prior_dispatches, _FORBIDDEN_MEMBER_CONTAINERS):
        raise ValueError(
            f"prior_dispatches must be an iterable of PriorDispatch, not "
            f"{type(prior_dispatches).__name__}"
        )
    try:
        prior_iter = iter(prior_dispatches)
    except TypeError as exc:
        raise ValueError(
            f"prior_dispatches must be an iterable of PriorDispatch "
            f"(got {type(prior_dispatches).__name__})"
        ) from exc
    validated_priors: list[tuple[str, bool, datetime, set[str]]] = []
    for prior in prior_iter:
        if type(prior) is not PriorDispatch:
            raise ValueError(
                f"prior_dispatches entries must be exact PriorDispatch "
                f"(got {type(prior).__name__})"
            )
        p_tenant = canonical_tenant_id(object.__getattribute__(prior, "tenant_id"))
        p_notice_id = object.__getattribute__(prior, "notice_id")
        if type(p_notice_id) is not str or not has_visible_character(p_notice_id):
            raise ValueError(
                f"PriorDispatch.notice_id must be a non-empty exact str "
                f"(got {type(p_notice_id).__name__}: {p_notice_id!r})"
            )
        p_two_human = _require_exact_bool(
            object.__getattribute__(prior, "two_human"),
            label="PriorDispatch.two_human",
        )
        p_dispatched_utc = _require_aware_utc(
            object.__getattribute__(prior, "dispatched_at"),
            label="dispatched_at",
        )
        p_recips = _collect_members(
            object.__getattribute__(prior, "recipients"),
            label="PriorDispatch.recipients",
        )
        validated_priors.append(
            (p_tenant, p_two_human, p_dispatched_utc, p_recips)
        )

    if isinstance(in_flight_dispatches, _FORBIDDEN_MEMBER_CONTAINERS):
        raise ValueError(
            f"in_flight_dispatches must be an iterable of InFlightDispatch, not "
            f"{type(in_flight_dispatches).__name__}"
        )
    try:
        in_flight_iter = iter(in_flight_dispatches)
    except TypeError as exc:
        raise ValueError(
            f"in_flight_dispatches must be an iterable of InFlightDispatch "
            f"(got {type(in_flight_dispatches).__name__})"
        ) from exc
    validated_in_flight: list[tuple[str, bool, set[str]]] = []
    for claim in in_flight_iter:
        if type(claim) is not InFlightDispatch:
            raise ValueError(
                f"in_flight_dispatches entries must be exact InFlightDispatch "
                f"(got {type(claim).__name__})"
            )
        c_tenant = canonical_tenant_id(object.__getattribute__(claim, "tenant_id"))
        c_notice_id = object.__getattribute__(claim, "notice_id")
        if type(c_notice_id) is not str or not has_visible_character(c_notice_id):
            raise ValueError(
                f"InFlightDispatch.notice_id must be a non-empty exact str "
                f"(got {type(c_notice_id).__name__}: {c_notice_id!r})"
            )
        c_two_human = _require_exact_bool(
            object.__getattribute__(claim, "two_human"),
            label="InFlightDispatch.two_human",
        )
        c_recips = _collect_members(
            object.__getattribute__(claim, "recipients"),
            label="InFlightDispatch.recipients",
        )
        validated_in_flight.append((c_tenant, c_two_human, c_recips))

    # A candidate notice approved by two DISTINCT humans satisfies E9.2, and
    # a Canon §5.6 `harm_correction=True` confession outranks comfort/cap holds
    # always (#2645): neither is blocked by prior single-signature traffic or
    # held by an earlier single-signature `aggregate_cap_hold`.
    if candidate_two_human or harm_correction:
        return AggregateCapDecision(
            allowed=True,
            held_prior=False,
            cap=cap,
            window_seconds=window_seconds,
            prior_distinct=0,
            candidate_distinct=candidate_count,
            combined_distinct=candidate_count,
            in_flight_distinct=candidate_count,
            reason=None,
        )

    # Once a notice is held for exceeding the rolling-window aggregate cap,
    # it is NOT released merely by the window moving on (#655).
    if hold_active:
        held_cap = _safe_nonneg_int(held_cap_raw, cap)
        held_prior_distinct = _safe_nonneg_int(held_prior_raw, 0)
        held_combined = _safe_nonneg_int(held_combined_raw, candidate_count)
        held_window = _safe_nonneg_int(held_window_raw, window_seconds)
        return AggregateCapDecision(
            allowed=False,
            held_prior=True,
            cap=cap,
            window_seconds=window_seconds,
            prior_distinct=held_prior_distinct,
            candidate_distinct=candidate_count,
            combined_distinct=held_combined,
            in_flight_distinct=held_combined,
            reason=(
                f"notice is already HELD for exceeding the rolling-window "
                f"aggregate send cap ({held_combined} distinct people > cap "
                f"{held_cap} in {held_window}s): a held notice is not "
                "released merely by the window moving on — a DISTINCT SECOND "
                "approval or a fresh notice is required"
            ),
        )

    prior_set: set[str] = set()
    for p_tenant, p_two_human, dispatched_utc, p_recips in validated_priors:
        if p_tenant != canon_tenant:
            continue
        if p_two_human:
            continue
        if dispatched_utc <= cutoff:
            continue
        if enforce_upper_bound and dispatched_utc > now_utc:
            continue
        prior_set.update(p_recips)

    combined_set = prior_set | candidate_set
    prior_count = len(prior_set)
    combined_count = len(combined_set)

    # Counting law (#655): two notices to the same people, a correction to
    # people already told, or a 0-recipient thaw adds 0 new people
    # (`combined_count == prior_count`) and is NOT held when the notice itself
    # does not exceed the current per-send cap (`candidate_count <= cap`).
    if combined_count == prior_count and candidate_count <= cap:
        return AggregateCapDecision(
            allowed=True,
            held_prior=False,
            cap=cap,
            window_seconds=window_seconds,
            prior_distinct=prior_count,
            candidate_distinct=candidate_count,
            combined_distinct=combined_count,
            in_flight_distinct=combined_count,
            reason=None,
        )

    if combined_count > cap:
        return AggregateCapDecision(
            allowed=False,
            held_prior=False,
            cap=cap,
            window_seconds=window_seconds,
            prior_distinct=prior_count,
            candidate_distinct=candidate_count,
            combined_distinct=combined_count,
            in_flight_distinct=combined_count,
            reason=(
                f"rolling-window aggregate cap exceeded: {prior_count} "
                f"distinct people already reached on single-signature notices "
                f"in the last {window_seconds}s plus this notice reaches "
                f"{combined_count} distinct people, exceeding E9.2's cap of "
                f"{cap} — a DISTINCT SECOND approval is required"
            ),
        )

    in_flight_set = set(combined_set)
    for c_tenant, c_two_human, c_recips in validated_in_flight:
        if c_tenant != canon_tenant:
            continue
        if c_two_human:
            continue
        in_flight_set.update(c_recips)

    in_flight_count = len(in_flight_set)
    if in_flight_count > cap:
        return AggregateCapDecision(
            allowed=False,
            held_prior=False,
            cap=cap,
            window_seconds=window_seconds,
            prior_distinct=prior_count,
            candidate_distinct=candidate_count,
            combined_distinct=combined_count,
            in_flight_distinct=in_flight_count,
            reason=(
                f"rolling-window aggregate cap contended by an active "
                f"concurrent single-signature claim ({in_flight_count} "
                f"distinct people > E9.2 cap {cap} in {window_seconds}s): "
                "failing closed back to re-validation"
            ),
        )

    return AggregateCapDecision(
        allowed=True,
        held_prior=False,
        cap=cap,
        window_seconds=window_seconds,
        prior_distinct=prior_count,
        candidate_distinct=candidate_count,
        combined_distinct=combined_count,
        in_flight_distinct=in_flight_count,
        reason=None,
    )


def lock_tenant_aggregate_cap(cur, *, tenant_id: str) -> None:
    """Serialize per-tenant rolling-window cap accounting inside the active
    PostgreSQL transaction. Automatically released on commit or rollback."""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    with _rollback_if_started_from_idle(cur):
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT pg_advisory_xact_lock("
            "hashtextextended(%s || %s, 0))",
            (_LOCK_NAMESPACE, tenant_id),
        )


def read_cap_policy(cur) -> tuple[int, int, int]:
    """Read `(cap, window_seconds, version)` from `spine.send_policy`."""
    with _cursor_read_scope(cur):
        cur.execute(
            "SELECT value, version FROM spine.send_policy "
            "WHERE policy_key = 'blast_radius_cap'"
        )
        row = cur.fetchone()
    if row is None:
        raise ValueError(
            "the blast_radius_cap row is missing — refusing to authorize "
            "against an absent send cap"
        )
    cap, window_seconds = parse_cap_policy(row[0])
    return cap, window_seconds, int(row[1])


def _extract_reason_refs(traces) -> tuple[list[str], list[str]]:
    """Split snapshot `inclusion_traces` reason_refs into valid UUIDs and
    non-UUID synthetic refs (used by bare `seal_assessment` unit fixtures)."""
    if type(traces) is not list:
        return [], []
    valid_uuids: set[str] = set()
    non_uuids: set[str] = set()
    for entry in traces:
        if type(entry) is not dict:
            continue
        refs = entry.get("reason_refs")
        if type(refs) not in (list, tuple):
            continue
        for ref in refs:
            if type(ref) is not str or not ref:
                continue
            try:
                valid_uuids.add(str(uuid.UUID(ref)))
            except ValueError:
                non_uuids.add(ref)
    return sorted(valid_uuids), sorted(non_uuids)


def _resolve_notice_recipients(
    cur,
    *,
    tenant_id: str,
    notice_id: str,
    recipient_count: int | None,
    traces,
    known_projection_recipients: Iterable[str] = (),
    queued_only: bool = False,
    exclude_queued: bool = False,
) -> tuple[str, ...]:
    """Resolve the distinct people of one notice through the minimization
    shield (`delivery_projections`, falling back to `memberships` ∪
    `declared_dependencies` + `recipient_count` ONLY before projections exist).

    Once any `spine.delivery_projections` row exists for the notice (post-mint),
    counts strictly `DELIVERY_COUNTED_STATES` plus any row with
    `attempt_count > 0` (excluding never-sent `endpoint_suppressed` rows with
    `attempt_count = 0`) without unioning snapshot traces or padding with
    `recipient_count`. When `queued_only=True` (used for short thaw leases on
    aged-out notices), counts only currently `queued` deliveries. When
    `exclude_queued=True` (used for `aggregate_cap_hold`-held notices), counts
    only already-sent/wire-attempted rows (`DELIVERY_SENT_COUNTED_STATES` or
    `queued`/`endpoint_suppressed` rows carrying `attempt_count > 0`) with no
    snapshot fallback.
    """
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    with _cursor_read_scope(cur):
        assert_session_tenant(cur, tenant_id)
        notice_id = canonical_notice_id(notice_id)
        queued_only = _require_exact_bool(queued_only, label="queued_only")
        exclude_queued = _require_exact_bool(exclude_queued, label="exclude_queued")
        resolved: set[str] = {
            r for r in known_projection_recipients if type(r) is str and r
        }
        if exclude_queued:
            cur.execute(
                "SELECT DISTINCT recipient_ref FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND notice_id = %s::uuid "
                "  AND (state = ANY(%s) "
                "       OR (state IN ('queued', 'endpoint_suppressed') "
                "           AND attempt_count > 0))",
                (tenant_id, notice_id, list(DELIVERY_SENT_COUNTED_STATES)),
            )
            for (ref,) in cur.fetchall():
                if type(ref) is str and ref:
                    resolved.add(ref)
            return tuple(sorted(resolved))

        if queued_only:
            cur.execute(
                "SELECT DISTINCT recipient_ref FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND notice_id = %s::uuid "
                "  AND state = 'queued'",
                (tenant_id, notice_id),
            )
            for (ref,) in cur.fetchall():
                if type(ref) is str and ref:
                    resolved.add(ref)
            return tuple(sorted(resolved))

        cur.execute(
            "SELECT DISTINCT recipient_ref, "
            "       (state = ANY(%s) OR attempt_count > 0) AS counted "
            "FROM spine.delivery_projections "
            "WHERE tenant_id = %s AND notice_id = %s::uuid",
            (list(DELIVERY_COUNTED_STATES), tenant_id, notice_id),
        )
        proj_rows = cur.fetchall()
        if proj_rows:
            for ref, counted in proj_rows:
                if counted and type(ref) is str and ref:
                    resolved.add(ref)
            return tuple(sorted(resolved))

        valid_uuids, non_uuids = _extract_reason_refs(traces)
        if valid_uuids:
            cur.execute(
                "SELECT DISTINCT member_ref FROM spine.memberships "
                "WHERE tenant_id = %s AND membership_id = ANY(%s::uuid[]) "
                "UNION "
                "SELECT DISTINCT member_ref FROM spine.declared_dependencies "
                "WHERE tenant_id = %s AND dep_id = ANY(%s::uuid[])",
                (tenant_id, valid_uuids, tenant_id, valid_uuids),
            )
            for (ref,) in cur.fetchall():
                if type(ref) is str and ref:
                    resolved.add(ref)

        for ref in non_uuids:
            resolved.add(f"ref:{ref}")

        if type(recipient_count) is int and recipient_count > len(resolved):
            shortfall = recipient_count - len(resolved)
            for idx in range(shortfall):
                resolved.add(f"unresolved:{notice_id}:{idx}")

        return tuple(sorted(resolved))


def effective_window_clock(cur, window_clock: datetime | None) -> datetime:
    """Return validated UTC `window_clock`, or PostgreSQL `clock_timestamp()`
    when None.

    Uses `clock_timestamp()` rather than `now()` (`transaction_timestamp()`)
    so a transaction that waited behind `pg_advisory_xact_lock` reads the
    real post-lock PostgreSQL monotonic clock instead of a stale pre-lock
    timestamp.
    """
    if window_clock is not None:
        return _require_aware_utc(window_clock, label="window_clock")
    with _cursor_read_scope(cur):
        cur.execute("SELECT clock_timestamp()")
        return _require_aware_utc(cur.fetchone()[0], label="database clock_timestamp()")


def _in_window_sql(
    col: str,
    *,
    enforce_upper_bound: bool,
    cutoff_param: str = "cutoff",
) -> str:
    """SQL predicate testing whether `col` falls in the rolling window."""
    if enforce_upper_bound:
        return f"({col} > %({cutoff_param})s AND {col} <= %(now)s)"
    return f"({col} > %({cutoff_param})s)"


def _wire_attempt_lateral_sql(*, enforce_upper_bound: bool, one_notice: bool = False) -> str:
    """Return the FROM items `d`, `n` and `wa`: every delivery of the campus
    except the candidate's (`one_notice=True`: only the candidate's), `n`, its
    notice's card and approval, and `wa`, the immutable `delivery.state_changed`
    (`to='sending'`) handoff timestamps of that delivery on that card.

    Reads both `spine.event_staging` (retaining every staged row permanently,
    indexed by `(tenant_id, literal, card_id)`) and `spine.events` (INSERT-only
    sealed chain). Prefers the explicit `attempted_at` stamped by `send._move`
    (validated by `_TIMESTAMPTZ_REGEX`) and falls back to `created_at` /
    `recorded_at`. Non-wire mutations (`lifecycle.py`, `record_dlr`, drive-time
    opt-out, `reconcile_ambiguous`) never emit a `to='sending'` seal, so
    mutable `d.updated_at` can never resurrect an aged-out notice.

    Each source is read ONCE and grouped. It was a lateral lookup per delivery
    (hence the name), and `spine.events` has no index that starts at a card,
    so one check read the campus's whole chain once for every message the
    campus had ever sent.

    Keep the FULL JOINs and both `OFFSET 0`. PostgreSQL has no statistics on
    these payload fields, expects a handful of seals, and gives a LEFT JOIN a
    nested loop: every delivery times every seal, only now in memory. A FULL
    JOIN can only be hashed or merged. The outer `OFFSET 0` stops the caller's
    WHERE from turning it back into a LEFT JOIN; the inner one has the
    timestamp grammar run once per seal instead of once per use. The caller
    drops the seals that match no delivery (`d.delivery_id IS NOT NULL`).
    """
    ts_in_win = _in_window_sql("ts", enforce_upper_bound=enforce_upper_bound)
    notice_scope = "=" if one_notice else "<>"

    def seals(alias: str, table: str, recorded: str, kept: str = "") -> str:
        attempted = _safe_jsonb_timestamptz(f"{alias}.payload->>'attempted_at'")
        card_scope = (
            f"          AND {alias}.card_id = ("
            "              SELECT c.card_id FROM spine.notices c "
            "              WHERE c.tenant_id = %(t)s AND c.notice_id = %(n)s::uuid) "
            if one_notice else ""
        )
        return (
            "    FULL JOIN ("
            "        SELECT card_id, delivery_id, max(ts) AS attempted_at, "
            f"               max(ts) FILTER (WHERE {ts_in_win}) AS attempted_in_window_at "
            "        FROM ("
            f"            SELECT {alias}.card_id, {alias}.payload->>'delivery_id' AS delivery_id, "
            f"                   COALESCE({attempted}, {alias}.{recorded}) AS ts "
            f"            FROM {table} {alias} "
            f"            WHERE {alias}.tenant_id = %(t)s "
            f"              AND {alias}.literal = 'delivery.state_changed' "
            f"              AND {alias}.payload->>'to' = 'sending' "
            f"{card_scope}{kept}"
            "            OFFSET 0"
            "        ) wa_src GROUP BY card_id, delivery_id"
            f"    ) {alias} ON {alias}.card_id = n.card_id "
            f"        AND {alias}.delivery_id = n.delivery_id::text "
        )

    staged = seals(
        "es", "spine.event_staging", "created_at",
        "              AND NOT EXISTS ("
        "                  SELECT 1 FROM spine.staging_quarantine sq "
        "                  WHERE sq.tenant_id = es.tenant_id "
        "                    AND sq.staging_row->>'staging_id' = es.staging_id::text) ",
    )
    sealed = seals("ev", "spine.events", "recorded_at")
    return (
        "(SELECT n.*, "
        "        GREATEST(es.attempted_at, ev.attempted_at) AS attempted_at, "
        "        GREATEST(es.attempted_in_window_at, ev.attempted_in_window_at) "
        "            AS attempted_in_window_at "
        "    FROM ("
        "        SELECT d.delivery_id, d.tenant_id, d.notice_id, d.recipient_ref, "
        "               d.state, d.attempt_count, d.created_at, d.accepted_at, "
        "               d.updated_at, n.card_id, n.approval_id "
        "        FROM spine.delivery_projections d "
        "        JOIN spine.notices n "
        "          ON n.tenant_id = d.tenant_id AND n.notice_id = d.notice_id "
        f"        WHERE d.tenant_id = %(t)s AND d.notice_id {notice_scope} %(n)s::uuid"
        "    ) n "
        f"{staged}{sealed}"
        "    OFFSET 0"
        ") d CROSS JOIN LATERAL ("
        "    SELECT d.attempted_at, d.attempted_in_window_at) wa "
        "CROSS JOIN LATERAL ("
        "    SELECT d.tenant_id, d.card_id, d.approval_id) n"
    )


def check_windowed_aggregate_cap(
    cur,
    *,
    tenant_id: str,
    notice_id: str,
    cap: int,
    window_seconds: int,
    window_clock: datetime | None = None,
    include_live_claims: bool = False,
    thaw_only: bool = False,
    dual_control_authorized: bool = False,
) -> tuple[AggregateCapDecision, datetime]:
    """Evaluate Gate 6's rolling-window aggregate cap against live PG state.

    Returns `(decision, effective_now_utc)`. Always verifies session tenancy
    and scopes every query to canonical `tenant_id` and `notice_id`.

    When `thaw_only=True` (hold-release / thaw path), the candidate notice's
    recipient set includes ONLY its currently `queued` deliveries plus any
    counted deliveries of that same notice already inside the rolling window,
    excluding already-delivered rows that aged out (`<= cutoff`).
    """
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    with _cursor_read_scope(cur):
        assert_session_tenant(cur, tenant_id)
        notice_id = canonical_notice_id(notice_id)
        if type(cap) is not int or cap < 0:
            raise ValueError(f"invalid cap {cap!r}")
        window_seconds = _validate_window_seconds(window_seconds)
        include_live_claims = _require_exact_bool(
            include_live_claims, label="include_live_claims"
        )
        thaw_only = _require_exact_bool(thaw_only, label="thaw_only")
        dual_control_authorized = _require_exact_bool(
            dual_control_authorized, label="dual_control_authorized"
        )
        return _check_windowed_aggregate_cap_body(
            cur,
            tenant_id=tenant_id,
            notice_id=notice_id,
            cap=cap,
            window_seconds=window_seconds,
            window_clock=window_clock,
            include_live_claims=include_live_claims,
            thaw_only=thaw_only,
            dual_control_authorized=dual_control_authorized,
        )


def _check_windowed_aggregate_cap_body(
    cur,
    *,
    tenant_id: str,
    notice_id: str,
    cap: int,
    window_seconds: int,
    window_clock: datetime | None,
    include_live_claims: bool,
    thaw_only: bool,
    dual_control_authorized: bool,
) -> tuple[AggregateCapDecision, datetime]:
    enforce_upper_bound = window_clock is not None
    now_utc = effective_window_clock(cur, window_clock)
    cutoff_utc = _subtract_seconds_checked(now_utc, window_seconds, label="window_clock")

    created_in = _in_window_sql("d.created_at", enforce_upper_bound=enforce_upper_bound)
    accepted_in = (
        f"(d.accepted_at IS NOT NULL AND "
        f"{_in_window_sql('d.accepted_at', enforce_upper_bound=enforce_upper_bound)})"
    )
    wire_updated_in = (
        f"(d.accepted_at IS NULL "
        f"AND ("
        f"  ((d.state = ANY(%(wire_states)s) "
        f"    OR (d.state = ANY(%(wire_sealed_states)s) AND d.attempt_count > 0)) "
        f"   AND wa.attempted_in_window_at IS NOT NULL) "
        f"  OR (wa.attempted_at IS NULL "
        f"      AND (d.state = ANY(%(wire_states)s) "
        f"           OR (d.state = ANY(%(wire_attempted_states)s) "
        f"               AND d.attempt_count > 0)) "
        f"      AND {_in_window_sql('d.updated_at', enforce_upper_bound=enforce_upper_bound)})"
        f"))"
    )
    wire_effective_ts = (
        "(CASE WHEN wa.attempted_in_window_at IS NOT NULL "
        "THEN wa.attempted_in_window_at ELSE d.updated_at END)"
    )

    cur.execute(
        f"SELECT o.payload_ref->'aggregate_cap_hold' FROM spine.outbox o "
        f"WHERE o.tenant_id = %s AND o.side_effect_type = 'notice.dispatch' "
        f"  AND {_OUTBOX_NOTICE_UUID} = %s::uuid "
        f"  AND o.state <> 'dead_letter' "
        f"  AND jsonb_typeof(o.payload_ref->'aggregate_cap_hold') = 'object' "
        f"  AND (o.payload_ref->'aggregate_cap_hold'->'held') = 'true'::jsonb "
        f"ORDER BY o.created_at DESC, o.outbox_id DESC "
        f"LIMIT 1",
        (tenant_id, notice_id),
    )
    hrow = cur.fetchone()
    if hrow is None or hrow[0] is None:
        prior_hold = None
    elif _is_exact_json_object(hrow[0]):
        prior_hold = hrow[0]
    else:
        raise ValueError(
            f"malformed aggregate_cap_hold payload (got {type(hrow[0]).__name__})"
        )

    cur.execute(
        f"SELECT n.approval_id, a.approver_ref, a.artifact, "
        f"       s.recipient_count, s.inclusion_traces, "
        f"       (COALESCE(n.harm_correction, false) "
        f"        AND COALESCE(s.harm_correction, false)) "
        f"FROM spine.notices n "
        f"LEFT JOIN spine.approvals a "
        f"  ON a.tenant_id = n.tenant_id AND a.approval_id = n.approval_id "
        f" AND a.card_id = n.card_id "
        f"LEFT JOIN spine.impact_snapshots s "
        f"  ON s.tenant_id = n.tenant_id "
        f" AND s.card_id = n.card_id "
        f" AND s.snapshot_id = {_SNAPSHOT_UUID} "
        f"WHERE n.tenant_id = %s AND n.notice_id = %s::uuid",
        (tenant_id, notice_id),
    )
    crow = cur.fetchone()
    if crow is None:
        raise EpochStale(f"no notice {notice_id!r} in this tenant")
    _cand_approval_id, cand_approver_ref, cand_artifact, cand_count, cand_traces = crow[:5]
    cand_harm_correction = len(crow) >= 6 and crow[5] is True

    cand_two_human = (
        is_two_human_approval(cand_approver_ref, cand_artifact)
        or dual_control_authorized
    )

    vetted_queued_ids: frozenset[str] | None = None
    if thaw_only:
        cur.execute(
            f"SELECT d.recipient_ref, "
            f"       (d.state = 'queued' "
            f"        OR ((d.state = ANY(%(counted_states)s) OR d.attempt_count > 0) "
            f"            AND ({created_in} OR {accepted_in} OR {wire_updated_in}))) "
            f"         AS active_for_thaw, "
            f"       d.delivery_id::text, "
            f"       (d.state = 'queued') AS is_queued "
            f"FROM {_wire_attempt_lateral_sql(enforce_upper_bound=enforce_upper_bound, one_notice=True)} "
            f"WHERE d.delivery_id IS NOT NULL",
            {
                "t": tenant_id,
                "n": notice_id,
                "counted_states": list(DELIVERY_COUNTED_STATES),
                "wire_states": list(DELIVERY_WIRE_STATES),
                "wire_sealed_states": list(DELIVERY_WIRE_SEALED_ATTEMPTED_STATES),
                "wire_attempted_states": list(DELIVERY_WIRE_ATTEMPTED_FALLBACK_STATES),
                "cutoff": cutoff_utc,
                "now": now_utc,
            },
        )
        thaw_proj_rows = cur.fetchall()
        if thaw_proj_rows:
            candidate_members = tuple(sorted({
                row[0] for row in thaw_proj_rows
                if row[1] and type(row[0]) is str and row[0]
            }))
            if any(len(row) >= 4 for row in thaw_proj_rows):
                vetted_queued_ids = frozenset(
                    _canonical_uuid(row[2], label="delivery_id")
                    for row in thaw_proj_rows
                    if len(row) >= 4
                    and row[3] is True
                    and type(row[2]) is str
                    and row[2]
                )
        else:
            vetted_queued_ids = frozenset()
            candidate_members = _resolve_notice_recipients(
                cur,
                tenant_id=tenant_id,
                notice_id=notice_id,
                recipient_count=cand_count,
                traces=cand_traces,
            )
    else:
        candidate_members = _resolve_notice_recipients(
            cur,
            tenant_id=tenant_id,
            notice_id=notice_id,
            recipient_count=cand_count,
            traces=cand_traces,
        )

    if cand_two_human or cand_harm_correction:
        decision = evaluate_windowed_aggregate_cap(
            tenant_id=tenant_id,
            cap=cap,
            window_seconds=window_seconds,
            now=now_utc,
            candidate_members=candidate_members,
            prior_dispatches=(),
            prior_hold=prior_hold,
            candidate_two_human=cand_two_human,
            harm_correction=cand_harm_correction,
            enforce_upper_bound=enforce_upper_bound,
        )
        return decision, now_utc

    if prior_hold is not None and prior_hold.get("held") is True:
        decision = evaluate_windowed_aggregate_cap(
            tenant_id=tenant_id,
            cap=cap,
            window_seconds=window_seconds,
            now=now_utc,
            candidate_members=candidate_members,
            prior_dispatches=(),
            prior_hold=prior_hold,
            enforce_upper_bound=enforce_upper_bound,
        )
        return decision, now_utc

    priors: list[PriorDispatch] = []
    in_flight: list[InFlightDispatch] = []
    seen_outbox_notices: set[str] = set()

    # Source 1: executed / acknowledged notice dispatches on the outbox rail
    # whose initial dispatch timestamp falls inside the rolling window OR whose
    # short locked thaw lease (`THAW_LEASE_SECONDS`) is active while queued
    # deliveries still exist. Pure thaw leases (`not base_in_window`) enter
    # `in_flight` (transient contention, never stamping a permanent sticky hold
    # until real wire movement enters Source 2).
    thaw_lease_seconds = min(window_seconds, THAW_LEASE_SECONDS)
    thaw_cutoff_utc = _subtract_seconds_checked(
        now_utc, thaw_lease_seconds, label="window_clock"
    )
    dispatched_ts = _safe_jsonb_timestamptz("o.payload_ref->>'dispatched_at'")
    base_ts = f"COALESCE({dispatched_ts}, o.claimed_at, o.created_at)"
    thaw_ts = _safe_jsonb_timestamptz("o.payload_ref->>'thaw_at'")
    has_queued_sql = (
        "EXISTS (SELECT 1 FROM spine.delivery_projections d "
        "WHERE d.tenant_id = o.tenant_id "
        "  AND d.notice_id = n.notice_id "
        "  AND d.state = 'queued')"
    )
    base_in = _in_window_sql(base_ts, enforce_upper_bound=enforce_upper_bound)
    not_held_sql = f"(NOT {_outbox_cap_held_sql('o')})"
    thaw_in = (
        f"({thaw_ts} IS NOT NULL AND {not_held_sql} AND "
        f"{_in_window_sql(thaw_ts, enforce_upper_bound=enforce_upper_bound, cutoff_param='thaw_cutoff')} "
        f"AND {has_queued_sql})"
    )
    effective_outbox_ts = (
        f"GREATEST("
        f"CASE WHEN {base_in} THEN {base_ts} ELSE '-infinity'::timestamptz END, "
        f"CASE WHEN {thaw_in} THEN {thaw_ts} ELSE '-infinity'::timestamptz END"
        f")"
    )
    cur.execute(
        f"SELECT n.notice_id::text, "
        f"       {effective_outbox_ts}, "
        f"       a.approver_ref, a.artifact, "
        f"       s.recipient_count, s.inclusion_traces, "
        f"       ({base_in}) AS base_in_window, "
        f"       {_outbox_cap_held_sql('o')} AS is_held, "
        f"       EXISTS ("
        f"           SELECT 1 FROM spine.dual_control_requests dcr "
        f"           WHERE dcr.tenant_id = o.tenant_id "
        f"             AND dcr.power_kind = 'over_cap_send' "
        f"             AND dcr.zone IS NULL "
        f"             AND dcr.target_ref = lower(n.notice_id::text) "
        f"             AND dcr.state = 'consumed' "
        f"             AND dcr.second_actor_ref IS NOT NULL "
        f"             AND lower(dcr.second_actor_ref) <> lower(dcr.first_actor_ref) "
        f"             AND dcr.second_operator_id IS NOT NULL "
        f"             AND dcr.second_operator_id <> dcr.first_operator_id "
        f"             AND ("
        f"                 lower(COALESCE(o.claimed_epoch->'policy_cap'->>'dual_control_request_id', '')) = dcr.request_id::text "
        f"                 OR ("
        f"                     s.recipient_count IS NOT NULL "
        f"                     AND a.rendering_hash IS NOT NULL "
        f"                     AND dcr.action_payload->'recipient_count' = to_jsonb(s.recipient_count) "
        f"                     AND dcr.action_payload->>'artifact_hash' = encode(a.rendering_hash, 'hex')"
        f"                 )"
        f"             )"
        f"       ) AS dc_two_human "
        f"FROM spine.outbox o "
        f"JOIN spine.notices n "
        f"  ON n.tenant_id = o.tenant_id "
        f" AND n.notice_id = {_OUTBOX_NOTICE_UUID} "
        f"LEFT JOIN spine.approvals a "
        f"  ON a.tenant_id = n.tenant_id AND a.approval_id = n.approval_id "
        f" AND a.card_id = n.card_id "
        f"LEFT JOIN spine.impact_snapshots s "
        f"  ON s.tenant_id = n.tenant_id "
        f" AND s.card_id = n.card_id "
        f" AND s.snapshot_id = {_SNAPSHOT_UUID} "
        f"WHERE o.tenant_id = %(t)s "
        f"  AND o.side_effect_type = 'notice.dispatch' "
        f"  AND o.state IN ('executed', 'acknowledged') "
        f"  AND n.notice_id <> %(n)s::uuid "
        f"  AND ({base_in} OR {thaw_in})",
        {
            "t": tenant_id,
            "n": notice_id,
            "cutoff": cutoff_utc,
            "thaw_cutoff": thaw_cutoff_utc,
            "now": now_utc,
        },
    )
    outbox_rows = cur.fetchall()
    for row in outbox_rows:
        (
            p_nid,
            p_at,
            p_approver,
            p_artifact,
            p_count,
            p_traces,
            p_base_in,
            p_is_held,
        ) = row[:8]
        p_dc_two_human = len(row) >= 9 and row[8] is True
        canon_p_nid = canonical_notice_id(str(p_nid))
        if p_base_in:
            seen_outbox_notices.add(canon_p_nid)
        if p_is_held and not p_base_in:
            continue
        two_human = is_two_human_approval(p_approver, p_artifact) or p_dc_two_human
        if two_human:
            continue
        p_members = _resolve_notice_recipients(
            cur,
            tenant_id=tenant_id,
            notice_id=canon_p_nid,
            recipient_count=p_count,
            traces=p_traces,
            queued_only=not bool(p_base_in),
            exclude_queued=bool(p_is_held),
        )
        if p_base_in:
            if p_members:
                priors.append(
                    PriorDispatch(
                        tenant_id=tenant_id,
                        notice_id=canon_p_nid,
                        dispatched_at=p_at,
                        recipients=p_members,
                        two_human=False,
                    )
                )
        elif p_members:
            in_flight.append(
                InFlightDispatch(
                    tenant_id=tenant_id,
                    notice_id=canon_p_nid,
                    recipients=p_members,
                    two_human=False,
                )
            )

    # Source 2: notices with counted `0070` delivery projections (or any
    # wire-attempted row carrying `attempt_count > 0`) whose mint (`created_at`),
    # provider accept (`accepted_at`), or pre-accept wire handoff / resend
    # (`accepted_at IS NULL` with `state IN ('sending', 'outcome_ambiguous')`
    # or `(state IN ('queued', 'failed', 'endpoint_suppressed') AND
    # attempt_count > 0)` against `updated_at`) falls inside the rolling
    # window. Post-accept passive DLRs (`record_dlr`) never resurrect expired
    # notices because immutable `0089` `d.accepted_at` is authoritative.
    # Only truly unsent `queued` rows (`attempt_count = 0`) on an
    # `aggregate_cap_hold`-held notice are excluded so held-unsent notices
    # never occupy cap slots while wire-attempted resent rows still count.
    effective_proj_ts = (
        f"max(GREATEST("
        f"CASE WHEN {created_in} THEN d.created_at ELSE '-infinity'::timestamptz END, "
        f"CASE WHEN {accepted_in} THEN d.accepted_at ELSE '-infinity'::timestamptz END, "
        f"CASE WHEN {wire_updated_in} THEN {wire_effective_ts} ELSE '-infinity'::timestamptz END"
        f"))"
    )
    outbox_hold_notice_uuid = _outbox_notice_uuid("o_hold")
    outbox_dc_notice_uuid = _outbox_notice_uuid("o_dc")
    cur.execute(
        f"SELECT d.notice_id::text, {effective_proj_ts}, "
        f"       a.approver_ref, a.artifact, "
        f"       array_agg(DISTINCT d.recipient_ref), "
        f"       EXISTS ("
        f"           SELECT 1 FROM spine.dual_control_requests dcr "
        f"           WHERE dcr.tenant_id = %(t)s::uuid "
        f"             AND dcr.power_kind = 'over_cap_send' "
        f"             AND dcr.zone IS NULL "
        f"             AND dcr.target_ref = lower(d.notice_id::text) "
        f"             AND dcr.state = 'consumed' "
        f"             AND dcr.second_actor_ref IS NOT NULL "
        f"             AND lower(dcr.second_actor_ref) <> lower(dcr.first_actor_ref) "
        f"             AND dcr.second_operator_id IS NOT NULL "
        f"             AND dcr.second_operator_id <> dcr.first_operator_id "
        f"             AND ("
        f"                 EXISTS ("
        f"                     SELECT 1 FROM spine.outbox o_dc "
        f"                     WHERE o_dc.tenant_id = dcr.tenant_id "
        f"                       AND o_dc.side_effect_type = 'notice.dispatch' "
        f"                       AND o_dc.state IN ('executed', 'acknowledged') "
        f"                       AND {outbox_dc_notice_uuid} = d.notice_id "
        f"                       AND lower(COALESCE(o_dc.claimed_epoch->'policy_cap'->>'dual_control_request_id', '')) = dcr.request_id::text"
        f"                 ) "
        f"                 OR ("
        f"                     s.recipient_count IS NOT NULL "
        f"                     AND a.rendering_hash IS NOT NULL "
        f"                     AND dcr.action_payload->'recipient_count' = to_jsonb(s.recipient_count) "
        f"                     AND dcr.action_payload->>'artifact_hash' = encode(a.rendering_hash, 'hex')"
        f"                 )"
        f"             )"
        f"       ) AS dc_two_human "
        f"FROM {_wire_attempt_lateral_sql(enforce_upper_bound=enforce_upper_bound)} "
        f"LEFT JOIN spine.approvals a "
        f"  ON a.tenant_id = n.tenant_id AND a.approval_id = n.approval_id "
        f" AND a.card_id = n.card_id "
        f"LEFT JOIN spine.impact_snapshots s "
        f"  ON s.tenant_id = n.tenant_id "
        f" AND s.card_id = n.card_id "
        f" AND s.snapshot_id = {_SNAPSHOT_UUID} "
        f"WHERE d.delivery_id IS NOT NULL "
        f"  AND (d.state = ANY(%(counted_states)s) OR d.attempt_count > 0) "
        f"  AND (d.state <> 'queued' OR d.attempt_count > 0 OR NOT EXISTS ("
        f"           SELECT 1 FROM spine.outbox o_hold "
        f"           WHERE o_hold.tenant_id = d.tenant_id "
        f"             AND o_hold.side_effect_type = 'notice.dispatch' "
        f"             AND {outbox_hold_notice_uuid} = d.notice_id "
        f"             AND o_hold.state <> 'dead_letter' "
        f"             AND jsonb_typeof(o_hold.payload_ref->'aggregate_cap_hold') = 'object' "
        f"             AND (o_hold.payload_ref->'aggregate_cap_hold'->'held') = 'true'::jsonb"
        f"       )) "
        f"  AND ({created_in} OR {accepted_in} OR {wire_updated_in}) "
        f"GROUP BY d.notice_id, a.approver_ref, a.artifact, a.rendering_hash, s.recipient_count "
        f"ORDER BY d.notice_id",
        {
            "t": tenant_id,
            "n": notice_id,
            "counted_states": list(DELIVERY_COUNTED_STATES),
            "wire_states": list(DELIVERY_WIRE_STATES),
            "wire_sealed_states": list(DELIVERY_WIRE_SEALED_ATTEMPTED_STATES),
            "wire_attempted_states": list(DELIVERY_WIRE_ATTEMPTED_FALLBACK_STATES),
            "cutoff": cutoff_utc,
            "now": now_utc,
        },
    )
    proj_rows = cur.fetchall()
    for row in proj_rows:
        p_nid, p_at, p_approver, p_artifact, p_refs = row[:5]
        p_dc_two_human = len(row) >= 6 and row[5] is True
        canon_p_nid = canonical_notice_id(str(p_nid))
        if canon_p_nid in seen_outbox_notices:
            continue
        two_human = is_two_human_approval(p_approver, p_artifact) or p_dc_two_human
        if two_human:
            continue
        priors.append(
            PriorDispatch(
                tenant_id=tenant_id,
                notice_id=canon_p_nid,
                dispatched_at=p_at,
                recipients=tuple(sorted(r for r in (p_refs or ()) if type(r) is str and r)),
                two_human=False,
            )
        )

    if include_live_claims:
        cur.execute(
            f"SELECT n.notice_id::text, "
            f"       a.approver_ref, a.artifact, "
            f"       s.recipient_count, s.inclusion_traces, "
            f"       EXISTS ("
            f"           SELECT 1 FROM spine.dual_control_requests dcr "
            f"           WHERE dcr.tenant_id = o.tenant_id "
            f"             AND dcr.power_kind = 'over_cap_send' "
            f"             AND dcr.zone IS NULL "
            f"             AND dcr.target_ref = lower(n.notice_id::text) "
            f"             AND dcr.state IN ('countersigned', 'consumed') "
            f"             AND dcr.second_actor_ref IS NOT NULL "
            f"             AND lower(dcr.second_actor_ref) <> lower(dcr.first_actor_ref) "
            f"             AND dcr.second_operator_id IS NOT NULL "
            f"             AND dcr.second_operator_id <> dcr.first_operator_id "
            f"             AND lower(COALESCE(o.claimed_epoch->'policy_cap'->>'dual_control_request_id', '')) = dcr.request_id::text"
            f"       ) AS dc_two_human "
            f"FROM spine.outbox o "
            f"JOIN spine.notices n "
            f"  ON n.tenant_id = o.tenant_id "
            f" AND n.notice_id = {_OUTBOX_NOTICE_UUID} "
            f"LEFT JOIN spine.approvals a "
            f"  ON a.tenant_id = n.tenant_id AND a.approval_id = n.approval_id "
            f" AND a.card_id = n.card_id "
            f"LEFT JOIN spine.impact_snapshots s "
            f"  ON s.tenant_id = n.tenant_id "
            f" AND s.card_id = n.card_id "
            f" AND s.snapshot_id = {_SNAPSHOT_UUID} "
            f"WHERE o.tenant_id = %s "
            f"  AND o.side_effect_type = 'notice.dispatch' "
            f"  AND o.state = 'claimed' "
            f"  AND o.lease_expires_at > clock_timestamp() "
            f"  AND n.notice_id <> %s::uuid",
            (tenant_id, notice_id),
        )
        claim_rows = cur.fetchall()
        for row in claim_rows:
            c_nid, c_approver, c_artifact, c_count, c_traces = row[:5]
            c_dc_two_human = len(row) >= 6 and row[5] is True
            if is_two_human_approval(c_approver, c_artifact) or c_dc_two_human:
                continue
            canon_c_nid = canonical_notice_id(str(c_nid))
            c_members = _resolve_notice_recipients(
                cur,
                tenant_id=tenant_id,
                notice_id=canon_c_nid,
                recipient_count=c_count,
                traces=c_traces,
            )
            in_flight.append(
                InFlightDispatch(
                    tenant_id=tenant_id,
                    notice_id=canon_c_nid,
                    recipients=c_members,
                    two_human=False,
                )
            )

    decision = evaluate_windowed_aggregate_cap(
        tenant_id=tenant_id,
        cap=cap,
        window_seconds=window_seconds,
        now=now_utc,
        candidate_members=candidate_members,
        prior_dispatches=priors,
        in_flight_dispatches=in_flight,
        prior_hold=prior_hold,
        candidate_two_human=False,
        harm_correction=False,
        enforce_upper_bound=enforce_upper_bound,
    )
    if thaw_only and decision.allowed and vetted_queued_ids is not None:
        decision = replace(decision, vetted_delivery_ids=vetted_queued_ids)
    return decision, now_utc


def stamp_aggregate_cap_hold(
    cur,
    *,
    tenant_id: str,
    outbox_id: str | None = None,
    notice_id: str | None = None,
    decision: AggregateCapDecision,
    held_at: datetime,
    approval_id: str | None = None,
    claimant: str | None = None,
    expected_state: str | None = None,
) -> None:
    """Persist a PII-free `aggregate_cap_hold` marker on the notice's outbox
    row so the held notice is NOT released merely by the rolling window moving
    on (#655).

    Preserves `payload_ref->>'notice_id'` untouched, records `approval_id`
    when supplied, enforces claimant/lease ownership when stamping a claimed
    row (or `expected_state='pending'` when stamping a pending row), and never
    stamps an already-executed, acknowledged, or dead-lettered row.
    """
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    with _rollback_if_started_from_idle(cur):
        assert_session_tenant(cur, tenant_id)
        if type(decision) is not AggregateCapDecision:
            raise ValueError(
                f"decision must be an exact AggregateCapDecision "
                f"(got {type(decision).__name__})"
            )
        d_cap = object.__getattribute__(decision, "cap")
        d_window = _validate_window_seconds(
            object.__getattribute__(decision, "window_seconds")
        )
        d_prior = object.__getattribute__(decision, "prior_distinct")
        d_cand = object.__getattribute__(decision, "candidate_distinct")
        d_combined = object.__getattribute__(decision, "combined_distinct")
        for field_label, field_val in (
            ("decision.cap", d_cap),
            ("decision.prior_distinct", d_prior),
            ("decision.candidate_distinct", d_cand),
            ("decision.combined_distinct", d_combined),
        ):
            if type(field_val) is not int or field_val < 0:
                raise ValueError(
                    f"{field_label} must be a non-negative exact int "
                    f"(got {type(field_val).__name__}: {field_val!r})"
                )
        held_utc = _require_aware_utc(held_at, label="held_at")
        body: dict[str, object] = {
            "held": True,
            "cap": d_cap,
            "window_seconds": d_window,
            "prior_distinct": d_prior,
            "candidate_distinct": d_cand,
            "combined_distinct": d_combined,
            "held_at": held_utc.isoformat(),
        }
        if approval_id is not None:
            body["approval_id"] = _canonical_uuid(approval_id, label="approval_id")
        if claimant is not None and type(claimant) is not str:
            raise ValueError(
                f"claimant must be an exact str (got {type(claimant).__name__})"
            )
        if expected_state is not None and (
            type(expected_state) is not str
            or expected_state not in ("pending", "queued_hold")
        ):
            raise ValueError(
                f"invalid expected_state {expected_state!r} "
                "(expected None, 'pending', or 'queued_hold')"
            )
        if outbox_id is None and notice_id is None:
            raise ValueError(
                "stamp_aggregate_cap_hold requires outbox_id or notice_id"
            )
        hold_payload = json.dumps(body, allow_nan=False)

        if claimant is not None:
            state_clause = (
                "AND o.state = 'claimed' AND o.claimant = %(claimant)s "
                "AND o.lease_expires_at > clock_timestamp()"
            )
        elif expected_state == "pending":
            state_clause = "AND o.state = 'pending'"
        elif expected_state == "queued_hold":
            if notice_id is None:
                raise ValueError("queued_hold requires notice_id")
            state_clause = (
                "AND o.state IN ('executed', 'acknowledged') "
                "AND EXISTS ("
                "    SELECT 1 FROM spine.delivery_projections d "
                "    WHERE d.tenant_id = o.tenant_id "
                "      AND d.notice_id = %(n)s::uuid "
                "      AND d.state = 'queued'"
                ")"
            )
        else:
            state_clause = (
                "AND (o.state = 'pending' "
                "     OR (o.state = 'claimed' AND o.lease_expires_at > clock_timestamp()))"
            )

        params: dict[str, object] = {
            "hold": hold_payload,
            "t": tenant_id,
            "claimant": claimant,
        }
        canon_nid: str | None = None
        if notice_id is not None:
            canon_nid = canonical_notice_id(notice_id)
            params["n"] = canon_nid
        if outbox_id is not None:
            params["o"] = _canonical_uuid(outbox_id, label="outbox_id")
            cur.execute(
                f"UPDATE spine.outbox o "
                f"SET payload_ref = o.payload_ref || "
                f"    jsonb_build_object('aggregate_cap_hold', %(hold)s::jsonb) "
                f"WHERE o.tenant_id = %(t)s AND o.outbox_id = %(o)s::uuid "
                f"  {state_clause}",
                params,
            )
        elif canon_nid is not None:
            cur.execute(
                f"UPDATE spine.outbox o "
                f"SET payload_ref = o.payload_ref || "
                f"    jsonb_build_object('aggregate_cap_hold', %(hold)s::jsonb) "
                f"WHERE o.tenant_id = %(t)s "
                f"  AND o.side_effect_type = 'notice.dispatch' "
                f"  AND {_OUTBOX_NOTICE_UUID} = %(n)s::uuid "
                f"  {state_clause}",
                params,
            )
            if expected_state == "queued_hold" and getattr(cur, "rowcount", 1) == 0:
                cur.execute(
                    "SELECT EXISTS ("
                    "    SELECT 1 FROM spine.delivery_projections d "
                    "    WHERE d.tenant_id = %(t)s AND d.notice_id = %(n)s::uuid "
                    "      AND d.state = 'queued'"
                    "), ("
                    "    SELECT min(d.created_at) FROM spine.delivery_projections d "
                    "    WHERE d.tenant_id = %(t)s AND d.notice_id = %(n)s::uuid"
                    "), ("
                    f"    SELECT o.state FROM spine.outbox o "
                    f"    WHERE o.tenant_id = %(t)s "
                    f"      AND o.side_effect_type = 'notice.dispatch' "
                    f"      AND {_OUTBOX_NOTICE_UUID} = %(n)s::uuid "
                    "    LIMIT 1"
                    ")",
                    {"t": tenant_id, "n": canon_nid},
                )
                qrow = cur.fetchone()
                if qrow and qrow[0] and qrow[2] is None:
                    min_crt = qrow[1]
                    dispatched_iso = (
                        _require_aware_utc(min_crt, label="min_created_at").isoformat()
                        if type(min_crt) is datetime
                        else held_utc.isoformat()
                    )
                    anchor_payload = json.dumps({
                        "notice_id": canon_nid,
                        "dispatched_at": dispatched_iso,
                        "aggregate_cap_hold": body,
                    }, allow_nan=False)
                    cur.execute(
                        "INSERT INTO spine.outbox "
                        "(tenant_id, side_effect_type, payload_ref, state) "
                        "VALUES (%(t)s, 'notice.dispatch', %(payload)s::jsonb, 'executed') "
                        "ON CONFLICT DO NOTHING",
                        {"t": tenant_id, "payload": anchor_payload},
                    )


def stamp_notice_thaw(
    cur,
    *,
    tenant_id: str,
    notice_id: str,
    thawed_at: datetime,
    lease_id: str | None = None,
    window_seconds: int = DEFAULT_AGGREGATE_CAP_WINDOW_SECONDS,
    vetted_delivery_ids: Iterable[str] | None = None,
) -> str | None:
    """Record a fresh exclusive token-owned thaw reservation (`thaw_at` +
    `thaw_lease_id` + `thaw_vetted_ids`) on an executed/acknowledged notice's
    outbox row when it holds queued deliveries about to be driven.

    Called inside `verify_hold_epoch`'s (or `renew_notice_thaw_cur`'s)
    per-tenant advisory-lock transaction so concurrent thaw/send workers
    serialize and immediately see the thawing notice in the rolling window
    before a single provider call leaves the wire:
      * If zero `queued` deliveries exist, writes nothing and returns None.
      * Refuses with transient `EpochStale` if another worker already holds a
        live unexpired `thaw_lease_id` on the same notice (never hijacks or
        lets a second worker's `clear_notice_thaw` wipe an active drive).
      * Always writes a fresh live `thaw_at` + `thaw_lease_id` once any prior
        lease has expired or been cleared (no lockout on retry beats).
      * Records `thaw_vetted_ids` (the exact vetted queued delivery UUIDs —
        zero PII) so `renew_notice_thaw_cur` detects any newly requeued rows
        and re-verifies the rolling-window cap before extending (#2619).
      * If a queued notice was minted without an outbox row, anchors a durable
        `executed` rail row carrying `dispatched_at`, `thaw_at`,
        `thaw_lease_id`, and `thaw_vetted_ids` inside the lock so concurrent
        thaws still serialize.
      * If an outbox row exists in a non-executed state (`pending`, `claimed`,
        `dead_letter`), fails closed with `EpochStale`.
    """
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    with _rollback_if_started_from_idle(cur) as rollback_noop:
        assert_session_tenant(cur, tenant_id)
        notice_id = canonical_notice_id(notice_id)
        window_seconds = _validate_window_seconds(window_seconds)
        validated_lease = _validate_lease_id(lease_id, allow_none=True)
        thawed_utc = _require_aware_utc(thawed_at, label="thawed_at")
        vetted_ids_list: list[str] | None = None
        if vetted_delivery_ids is not None:
            raw_vetted = _collect_members(
                vetted_delivery_ids, label="vetted_delivery_ids"
            )
            vetted_ids_list = sorted({
                _canonical_uuid(did, label="delivery_id") for did in raw_vetted
            })

        cur.execute(
            "SELECT count(*) FILTER (WHERE d.state = 'queued'), "
            "       min(d.created_at), "
            "       COALESCE("
            "           array_agg(d.delivery_id::text ORDER BY d.delivery_id) "
            "           FILTER (WHERE d.state = 'queued'), "
            "           ARRAY[]::text[]"
            "       ) "
            "FROM spine.delivery_projections d "
            "WHERE d.tenant_id = %(t)s AND d.notice_id = %(n)s::uuid",
            {"t": tenant_id, "n": notice_id},
        )
        prow = cur.fetchone()
        if prow is None or not prow[0]:
            rollback_noop()
            return None
        _queued_cnt = prow[0]
        min_crt = prow[1]
        if vetted_ids_list is None and len(prow) >= 3 and isinstance(prow[2], (list, tuple)):
            vetted_ids_list = sorted({
                _canonical_uuid(did, label="delivery_id")
                for did in prow[2]
                if type(did) is str and did
            })
        lease_token = validated_lease if validated_lease is not None else str(uuid.uuid4())
        thaw_lease_seconds = min(window_seconds, THAW_LEASE_SECONDS)
        thaw_cutoff_utc = _subtract_seconds_checked(
            thawed_utc, thaw_lease_seconds, label="thawed_at"
        )
        thaw_ts = _safe_jsonb_timestamptz("o.payload_ref->>'thaw_at'")

        update_params: dict[str, object] = {
            "t": tenant_id,
            "n": notice_id,
            "thaw_at": thawed_utc.isoformat(),
            "thaw_cutoff": thaw_cutoff_utc,
            "lease_id": lease_token,
        }
        if vetted_ids_list is not None:
            update_params["vetted_ids"] = json.dumps(vetted_ids_list, allow_nan=False)
            cur.execute(
                f"UPDATE spine.outbox o "
                f"SET payload_ref = o.payload_ref || "
                f"    jsonb_build_object('thaw_at', %(thaw_at)s::text, "
                f"                       'thaw_lease_id', %(lease_id)s::text, "
                f"                       'thaw_vetted_ids', %(vetted_ids)s::jsonb) "
                f"WHERE o.tenant_id = %(t)s "
                f"  AND o.side_effect_type = 'notice.dispatch' "
                f"  AND {_OUTBOX_NOTICE_UUID} = %(n)s::uuid "
                f"  AND o.state IN ('executed', 'acknowledged') "
                f"  AND NOT ("
                f"      {thaw_ts} IS NOT NULL "
                f"      AND {thaw_ts} > %(thaw_cutoff)s "
                f"      AND COALESCE(o.payload_ref->>'thaw_lease_id', '') <> '' "
                f"      AND o.payload_ref->>'thaw_lease_id' <> %(lease_id)s"
                f"  ) "
                f"  AND EXISTS ("
                f"      SELECT 1 FROM spine.delivery_projections d "
                f"      WHERE d.tenant_id = o.tenant_id "
                f"        AND d.notice_id = %(n)s::uuid "
                f"        AND d.state = 'queued'"
                f"  )",
                update_params,
            )
        else:
            cur.execute(
                f"UPDATE spine.outbox o "
                f"SET payload_ref = o.payload_ref || "
                f"    jsonb_build_object('thaw_at', %(thaw_at)s::text, "
                f"                       'thaw_lease_id', %(lease_id)s::text) "
                f"WHERE o.tenant_id = %(t)s "
                f"  AND o.side_effect_type = 'notice.dispatch' "
                f"  AND {_OUTBOX_NOTICE_UUID} = %(n)s::uuid "
                f"  AND o.state IN ('executed', 'acknowledged') "
                f"  AND NOT ("
                f"      {thaw_ts} IS NOT NULL "
                f"      AND {thaw_ts} > %(thaw_cutoff)s "
                f"      AND COALESCE(o.payload_ref->>'thaw_lease_id', '') <> '' "
                f"      AND o.payload_ref->>'thaw_lease_id' <> %(lease_id)s"
                f"  ) "
                f"  AND EXISTS ("
                f"      SELECT 1 FROM spine.delivery_projections d "
                f"      WHERE d.tenant_id = o.tenant_id "
                f"        AND d.notice_id = %(n)s::uuid "
                f"        AND d.state = 'queued'"
                f"  )",
                update_params,
            )
        if getattr(cur, "rowcount", 1) >= 1:
            return lease_token

        cur.execute(
            f"SELECT o.state, o.payload_ref->>'thaw_lease_id' "
            f"FROM spine.outbox o "
            f"WHERE o.tenant_id = %(t)s "
            f"  AND o.side_effect_type = 'notice.dispatch' "
            f"  AND {_OUTBOX_NOTICE_UUID} = %(n)s::uuid "
            f"LIMIT 1",
            {"t": tenant_id, "n": notice_id},
        )
        orow = cur.fetchone()
        if orow is not None:
            o_state = orow[0]
            holder_lease = orow[1] if len(orow) > 1 else None
            if o_state not in ("executed", "acknowledged"):
                raise EpochStale(
                    f"notice {notice_id!r} cannot thaw: its dispatch outbox row "
                    f"is {o_state!r}, not 'executed' or 'acknowledged'"
                )
            if holder_lease and holder_lease != lease_token:
                raise EpochStale(
                    f"notice {notice_id!r} cannot thaw: another worker holds an "
                    "active thaw lease"
                )
            raise EpochStale(
                f"notice {notice_id!r} could not record a durable thaw reservation"
            )

        # Outbox-less queued notice: anchor a durable `executed` rail row inside
        # the per-tenant advisory lock so concurrent thaws serialize cleanly.
        dispatched_iso = (
            _require_aware_utc(min_crt, label="min_created_at").isoformat()
            if type(min_crt) is datetime
            else thawed_utc.isoformat()
        )
        anchor_obj: dict[str, object] = {
            "notice_id": notice_id,
            "dispatched_at": dispatched_iso,
            "thaw_at": thawed_utc.isoformat(),
            "thaw_lease_id": lease_token,
        }
        if vetted_ids_list is not None:
            anchor_obj["thaw_vetted_ids"] = vetted_ids_list
        anchor_payload = json.dumps(anchor_obj, allow_nan=False)
        cur.execute(
            "INSERT INTO spine.outbox "
            "(tenant_id, side_effect_type, payload_ref, state) "
            "VALUES (%(t)s, 'notice.dispatch', %(payload)s::jsonb, 'executed') "
            "ON CONFLICT DO NOTHING",
            {"t": tenant_id, "payload": anchor_payload},
        )
        if getattr(cur, "rowcount", 1) != 1:
            raise EpochStale(
                f"notice {notice_id!r} failed to anchor durable thaw reservation"
            )
        return lease_token


def clear_notice_thaw(
    cur,
    *,
    tenant_id: str,
    notice_id: str,
    lease_id: str,
) -> None:
    """Release this worker's thaw lease token from `spine.outbox.payload_ref`
    when `_drive_queued` exits so unroutable/over-budget/completed passes
    never leave lingering cap reservations behind.

    Scoped strictly by `o.payload_ref->>'thaw_lease_id' = %(lease_id)s` so a
    worker can never clear another concurrent worker's active lease.
    """
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    with _rollback_if_started_from_idle(cur):
        assert_session_tenant(cur, tenant_id)
        notice_id = canonical_notice_id(notice_id)
        validated_lease = _validate_lease_id(lease_id, allow_none=False)
        cur.execute(
            f"UPDATE spine.outbox o "
            f"SET payload_ref = o.payload_ref - 'thaw_at' - 'thaw_lease_id' - 'thaw_vetted_ids' "
            f"WHERE o.tenant_id = %(t)s "
            f"  AND o.side_effect_type = 'notice.dispatch' "
            f"  AND {_OUTBOX_NOTICE_UUID} = %(n)s::uuid "
            f"  AND o.payload_ref->>'thaw_lease_id' = %(lease_id)s",
            {"t": tenant_id, "n": notice_id, "lease_id": validated_lease},
        )


def renew_notice_thaw_cur(
    cur,
    *,
    tenant_id: str,
    notice_id: str,
    lease_id: str,
    window_clock: datetime | None = None,
) -> AggregateCapExceeded | None:
    """Extend an active thaw lease mid-drive under `lock_tenant_aggregate_cap`,
    or re-verify the rolling aggregate cap fail-closed if the lease lapsed or
    the notice's queued audience expanded with unvetted rows (#2619).

    Returns `None` if the drive may proceed to the next wire handoff, or an
    `AggregateCapExceeded` instance (after stamping any warranted sticky hold
    inside the caller's transaction so the caller can commit before raising).
    """
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    with _rollback_if_started_from_idle(cur):
        assert_session_tenant(cur, tenant_id)
        notice_id = canonical_notice_id(notice_id)
        validated_lease = _validate_lease_id(lease_id, allow_none=False)

        try:
            cap, window_seconds, _ = read_cap_policy(cur)
        except ValueError as exc:
            raise EpochStale(str(exc)) from None

        now_utc = effective_window_clock(cur, window_clock)
        thaw_lease_seconds = min(window_seconds, THAW_LEASE_SECONDS)
        thaw_cutoff_utc = _subtract_seconds_checked(
            now_utc, thaw_lease_seconds, label="window_clock"
        )
        thaw_ts = _safe_jsonb_timestamptz("o.payload_ref->>'thaw_at'")

        cur.execute(
            f"UPDATE spine.outbox o "
            f"SET payload_ref = o.payload_ref || "
            f"    jsonb_build_object('thaw_at', %(thaw_at)s::text) "
            f"WHERE o.tenant_id = %(t)s "
            f"  AND o.side_effect_type = 'notice.dispatch' "
            f"  AND {_OUTBOX_NOTICE_UUID} = %(n)s::uuid "
            f"  AND o.state IN ('executed', 'acknowledged') "
            f"  AND o.payload_ref->>'thaw_lease_id' = %(lease_id)s "
            f"  AND NOT {_outbox_cap_held_sql('o')} "
            f"  AND {thaw_ts} IS NOT NULL "
            f"  AND {thaw_ts} > %(thaw_cutoff)s "
            f"  AND jsonb_typeof(o.payload_ref->'thaw_vetted_ids') = 'array' "
            f"  AND NOT EXISTS ("
            f"      SELECT 1 FROM spine.delivery_projections d "
            f"      WHERE d.tenant_id = o.tenant_id "
            f"        AND d.notice_id = %(n)s::uuid "
            f"        AND d.state = 'queued' "
            f"        AND NOT (o.payload_ref->'thaw_vetted_ids' @> to_jsonb(d.delivery_id::text))"
            f"  )",
            {
                "t": tenant_id,
                "n": notice_id,
                "lease_id": validated_lease,
                "thaw_at": now_utc.isoformat(),
                "thaw_cutoff": thaw_cutoff_utc,
            },
        )
        if getattr(cur, "rowcount", 1) == 1:
            return None

        # Lease lapsed, was invalidated/held, or queued audience expanded with
        # unvetted rows (#2619): re-verify under lock BEFORE handing the next row
        # to the wire!
        agg_decision, effective_now = check_windowed_aggregate_cap(
            cur,
            tenant_id=tenant_id,
            notice_id=notice_id,
            cap=cap,
            window_seconds=window_seconds,
            window_clock=window_clock,
            include_live_claims=True,
            thaw_only=True,
        )
        if not agg_decision.allowed:
            if should_stamp_aggregate_cap_hold(agg_decision):
                cur.execute(
                    "SELECT n.approval_id FROM spine.notices n "
                    "WHERE n.tenant_id = %s AND n.notice_id = %s::uuid",
                    (tenant_id, notice_id),
                )
                arow = cur.fetchone()
                approval_id = str(arow[0]) if arow and arow[0] is not None else None
                stamp_aggregate_cap_hold(
                    cur,
                    tenant_id=tenant_id,
                    notice_id=notice_id,
                    decision=agg_decision,
                    held_at=effective_now,
                    approval_id=approval_id,
                    expected_state="queued_hold",
                )
            return AggregateCapExceeded(
                agg_decision.reason or "rolling-window aggregate cap exceeded",
                decision=agg_decision,
            )

        stamp_notice_thaw(
            cur,
            tenant_id=tenant_id,
            notice_id=notice_id,
            thawed_at=effective_now,
            lease_id=validated_lease,
            window_seconds=window_seconds,
            vetted_delivery_ids=agg_decision.vetted_delivery_ids,
        )
        return None
