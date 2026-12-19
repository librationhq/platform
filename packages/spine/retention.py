"""Institutional retention schedule, clocks, holds, and worker shredder (#854).

Closes `3_Engineering.md` §7 l.244 ("We keep it only as long as helping
requires — OWED: nothing produces a retention clock yet") without touching the
Ruling 48 slice-scoped destruction primitive (`store/envelope.py::shred_envelope`).

Who establishes institutional policy:
  * Only an active campus operator (`spine.operators.active = true`) holding a
    campus-wide governance role (`approver` with `zone IS NULL` or
    `shield_officer`) in `spine.operator_roles` may establish or supersede an
    institutional retention schedule (`spine.retention_policies`).
  * A campus with no established policy receives no invented clock: intake and
    the worker remain honestly unconfigured until an authorized seat sets one.

Who places and releases holds / pauses:
  * An active campus operator holding `shield_officer`, `shield_backup`, or
    campus-wide `approver` (`zone IS NULL`) may place/lift a legal hold
    (`spine.legal_holds`) or manually pause/resume a retention clock
    (`spine.retention_pauses`).

How the worker enforces expiry (`sweep_retention`):
  * Phase 1 backfills any unshredded report missing a `report_content` clock
    from the campus's active `spine.retention_policies` schedule (idempotent).
  * Phase 2 groups due/paused unshredded clocks by Ruling 48 DEK slice
    `(tenant_id, person_ref, card_id)` and processes each slice in its own
    transaction, locking the slice's `dek_registry` rows in canonical
    `ORDER BY data_class ASC FOR UPDATE SKIP LOCKED` (matching `shred_envelope`)
    and all sibling `retention_clocks` in `ORDER BY clock_id ASC FOR UPDATE
    SKIP LOCKED`, checking across EVERY sibling report in the slice:
      (a) open manual `spine.retention_pauses` (never auto-resumed) and
          fail-closed `state = 'paused'` without worker pauses,
      (b) active `spine.legal_holds` (fail-closed on unrecognized/extra keys),
      (c) active appeals / contests (`spine.appeals.state IN ('opened','routed')`,
          including `concerns->'emergency'` references),
      (d) active emergency overlays (`spine.cards.overlay IN
          ('engaged','contact_attempted')` — life-safety hold),
      (e) harm-correction reopen (`spine.cards.base = 'reopened_for_correction'`),
      (f) any unclocked or not-yet-due sibling report in the shared slice.
  * Overlapping pause intervals are coalesced so concurrent pauses never
    double-count when computing effective expiry.
  * Only when ALL sibling clocks in the slice have zero remaining holds and
    merged effective expiry `<= now` does the worker resume all worker-paused
    clocks in the slice together, invoke `envelope.shred_envelope(conn,
    tenant_id=tenant_id, dek_id=dek_id)` ONCE, and stage `retention.shredded`
    atomically in the same transaction.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import json
import math
import re
from typing import Any, Sequence
import uuid

import psycopg

from packages.spine.console.ledger import (
    _canonical_seat_ref_parts,
    _handle_matches_operator,
    _is_stripped_seat_char,
)
from packages.spine.escalation import appeal_unanswered_sql
from packages.spine.intake.damper import WORLD
from packages.spine.reasons import (
    _PG_UUID_RE,
    has_visible_character,
    require_visible_single_line,
)
from packages.spine.roles import (
    holds as holds_role,
    is_canonical_operator_handle,
)
from packages.spine.store.envelope import (
    _lock_slice,
    _slice_lock_key,
    shred_envelope,
)
from packages.spine.tenancy import assert_session_tenant

REPORT_CONTENT_CLASS = "report_content"
ALLOWED_DATA_CLASSES = frozenset({REPORT_CONTENT_CLASS})

#: Whole-second bounds matching `0156_institutional_retention_schedule.sql`.
MIN_RETENTION_SECONDS = 60
MAX_RETENTION_SECONDS = 315_360_000  # 10 years

PAUSE_CAUSES = frozenset({"hold", "discovery", "restore", "exit"})

#: Live emergency overlays (`statespec/model.py::OVERLAY_LIVE`) that MUST hold
#: report contents from erasure until an authorized human confirms handoff.
ACTIVE_EMERGENCY_OVERLAYS = frozenset({"engaged", "contact_attempted"})

#: Campus-wide roles (`zone=None`) authorized to establish institutional
#: retention schedules, and to place/lift legal holds or manual clock pauses.
POLICY_ESTABLISHER_ROLES = ("approver", "shield_officer")
HOLD_OPERATOR_ROLES = ("shield_officer", "shield_backup", "approver")

WORKER_ACTOR_REF = "worker.retention"

_POLICY_REF_RE = re.compile(r"\A[!-~]{1,128}\Z")
_EXACT_DASHED_UUID_RE = re.compile(
    r"\A[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\Z"
)
_DATETIME_TYPE = datetime
_TIMEDELTA_TYPE = timedelta
_FATAL_TX_STATUS_INTS = frozenset({
    int(psycopg.pq.TransactionStatus.INERROR),
    int(psycopg.pq.TransactionStatus.UNKNOWN),
})


def _flag_is_set(val: Any) -> bool:
    """Return True iff `val` is exact `True` or a non-zero exact `int` (#3506).

    Avoids misclassifying an unconfigured `MagicMock().broken` child mock as
    broken while catching both psycopg 3 booleans (`True`) and integer flags
    (`1`, `2`, ...).
    """
    return (val is True) or (type(val) is int and val != 0)


class RetentionSweepPartial(Exception):
    """Some retention work committed (or was attempted), and at least one
    backfill, discovery, or slice failed on a live connection (#3209).

    `report` carries every committed count and zero-PII error entry; the
    exception message carries counts and exception types only (never PII or
    raw DB detail). `worker._retention_clock()` translates this to
    `worker._Partial` so `beat()["retention"]` retains committed progress
    and `beat()["errors"]["retention"]` records the failure.
    """

    def __init__(self, report: dict[str, Any], sentence: str):
        super().__init__(sentence)
        self.report = report


def _is_fatal_world_error(conn, exc: BaseException) -> bool:
    """Return True iff `exc` signals a closed/broken DB connection, an
    unhealthy `UNKNOWN`/`INERROR` transaction status, or a fatal non-DB
    environment error (`InterfaceError`, `OSError`, `MemoryError`) (#3209, #3506).

    Matches `worker.py`'s organ contract (#3209): in psycopg 3, live-connection
    transient errors (`DeadlockDetected`, `LockNotAvailable`, `QueryCanceled`,
    `SerializationFailure`) subclass `OperationalError` and therefore match
    `damper.WORLD` even when `conn.closed` is False; isolating them on a live
    connection prevents one contended/poisoned row or slice from aborting
    remaining backfills or Phase-2 shredding.
    """
    if conn is None:
        return True
    try:
        closed = getattr(conn, "closed", False)
        broken = getattr(conn, "broken", False)
    except Exception:  # noqa: BLE001 — broken descriptor fails closed
        return True
    if _flag_is_set(closed) or _flag_is_set(broken):
        return True
    try:
        info = getattr(conn, "info", None)
        status = getattr(info, "transaction_status", None) if info is not None else None
    except Exception:  # noqa: BLE001 — broken descriptor fails closed
        return True
    if (
        status is psycopg.pq.TransactionStatus.UNKNOWN
        or status is psycopg.pq.TransactionStatus.INERROR
        or (type(status) is int and status in _FATAL_TX_STATUS_INTS)
    ):
        return True
    return isinstance(exc, (psycopg.InterfaceError, OSError, MemoryError))


def _flag_is_clear(val: Any) -> bool:
    """Return True iff `val` is exact `False` or exact integer `0` (#3506)."""
    return (val is False) or (type(val) is int and val == 0)


def _assert_read_committed_attr(conn, *, action: str) -> None:
    """Reject closed/broken or non-READ COMMITTED psycopg connections before SQL (#854 F3, #3506)."""
    if conn is None:
        raise ValueError(f"{action} requires an open database connection")
    try:
        closed = getattr(conn, "closed", False)
        broken = getattr(conn, "broken", False)
        iso = getattr(conn, "isolation_level", None)
    except AttributeError as exc:
        raise ValueError(f"{action} received an invalid database connection") from exc
    if not _flag_is_clear(closed) or not _flag_is_clear(broken):
        raise ValueError(f"{action} requires an open, unbroken database connection")
    if iso is not None and iso is not psycopg.IsolationLevel.READ_COMMITTED:
        raise ValueError(
            f"{action} requires READ COMMITTED isolation "
            f"(got isolation_level type={type(iso).__name__})"
        )


def _assert_read_committed_server(cur, *, action: str) -> None:
    """Verify live server-side `SHOW transaction_isolation == 'read committed'` (#854 F3)."""
    cur.execute("SHOW transaction_isolation")
    row = cur.fetchone()
    level = row[0] if row is not None else None
    if type(level) is not str or level != "read committed":
        raise ValueError(
            f"{action} requires READ COMMITTED isolation "
            f"(got transaction_isolation type={type(level).__name__})"
        )


def _assert_sweep_connection_contract(conn) -> None:
    """Enforce autocommit + IDLE + READ COMMITTED at entry to `sweep_retention` (#854 F3, #3506).

    Mirrors `notify/dispatch.py::_assert_connection_contract` and
    `triage/handoff.py`: without autocommit + IDLE, per-slice
    `conn.transaction()` degrades to savepoints inside an implicit/caller
    transaction (leaking advisory locks across slices and leaving writes
    uncommitted); under REPEATABLE READ / SERIALIZABLE, pre-lock snapshots
    hide concurrent holds, appeals, and reopens.
    """
    _assert_read_committed_attr(conn, action="sweep_retention")
    try:
        autocommit = getattr(conn, "autocommit", None)
        info = getattr(conn, "info", None)
        status = getattr(info, "transaction_status", None) if info is not None else None
    except AttributeError as exc:
        raise ValueError(
            "sweep_retention requires an autocommit connection with no transaction open"
        ) from exc
    if autocommit is not True or status is not psycopg.pq.TransactionStatus.IDLE:
        raise ValueError(
            "sweep_retention requires an autocommit connection with no "
            f"transaction open (autocommit_type={type(autocommit).__name__}, "
            f"status_type={type(status).__name__})"
        )
    with conn.cursor() as cur:
        _assert_read_committed_server(cur, action="sweep_retention")


def _legal_hold_lock_key(tenant_id: str) -> str:
    """Canonical UUID-normalized advisory-lock key for tenant legal holds."""
    val = tenant_id.strip(" ") if type(tenant_id) is str else tenant_id
    return f"retention:legal_hold:{_canonical_uuid(val, 'tenant_id')}"


def _policy_lock_key(tenant_id: str, data_class: str) -> str:
    """Canonical advisory-lock key for per-(tenant, data_class) policy updates (#3225)."""
    return f"retention:policy:{_canonical_uuid(tenant_id, 'tenant_id')}:{data_class}"


def _protective_hold_id(tenant_id: str, source_hold_id: str, card_id: str) -> str:
    """Deterministic UUIDv5 for a protective card hold preserving a lifted broad hold (#3115).

    Keyed strictly on `(tenant_id, source_hold_id, card_id)` so lifting a broad
    hold never deduplicates against unrelated active `kind='card'` holds (nor
    against protective holds from other broad holds), while remaining strictly
    idempotent for the same `(source_hold_id, card_id)` pair.
    """
    return str(
        uuid.uuid5(
            uuid.NAMESPACE_URL,
            "libration:spine:protective_legal_hold:"
            f"{_canonical_uuid(tenant_id, 'tenant_id')}:"
            f"{_canonical_uuid(source_hold_id, 'hold_id')}:"
            f"{_canonical_uuid(card_id, 'card_id')}",
        )
    )


def _backfill_clock_start(
    received_at: datetime, provenance_time: Any = None
) -> datetime:
    """Anchor backfilled clock start strictly to server-recorded `received_at` (#3143).

    Matches `intake.py`'s clock anchor invariant: caller/channel-supplied
    `provenance->>'time'` is untrusted (preserved verbatim via
    `provenance.setdefault("time", ...)`) and is strictly ignored here so a
    forged past/future `provenance.time` can neither trigger immediate early
    evidence spoliation nor freeze deletion for decades across a shared slice.
    The optional `provenance_time` parameter is kept solely for signature
    compatibility with existing callers and tests.
    """
    del provenance_time
    return _require_aware_utc(received_at, "received_at")


def _human_actor(ref: str) -> dict[str, str]:
    return {"type": "human", "ref": ref}


def _worker_actor() -> dict[str, str]:
    return {"type": "system_job", "ref": WORKER_ACTOR_REF}


def _exact_uuid_instance_str(value: Any) -> str | None:
    """Return canonical lowercase dashed UUID ONLY for an exact, well-formed
    `uuid.UUID` instance whose `.int` is an exact `int` in `[0, 2^128)` (#3505)."""
    if type(value) is not uuid.UUID:
        return None
    raw_int = getattr(value, "int", None)
    if type(raw_int) is not int or not (0 <= raw_int < (1 << 128)):
        return None
    hex_s = f"{raw_int:032x}"
    return f"{hex_s[:8]}-{hex_s[8:12]}-{hex_s[12:16]}-{hex_s[16:20]}-{hex_s[20:]}"


def _canonical_uuid(value: Any, label: str) -> str:
    if type(value) is uuid.UUID:
        u_str = _exact_uuid_instance_str(value)
        if u_str is not None:
            return u_str
        raise ValueError(f"{label} must be a valid UUID (got {type(value).__name__})")
    if type(value) is str and _PG_UUID_RE.fullmatch(value) is not None:
        return str(uuid.UUID(value))
    raise ValueError(f"{label} must be a valid UUID (got {type(value).__name__})")


def _require_aware_utc(dt: Any, name: str) -> datetime:
    if type(dt) is not _DATETIME_TYPE:
        raise ValueError(f"{name} must be a timezone-aware datetime")
    try:
        offset = dt.utcoffset()
    except Exception as exc:  # noqa: BLE001 — hostile tzinfo.utcoffset() fails closed
        raise ValueError(f"{name} must have a valid timezone offset") from exc
    if type(offset) is not _TIMEDELTA_TYPE:
        raise ValueError(f"{name} must be a timezone-aware datetime")
    if not (-_TIMEDELTA_TYPE(days=1) < offset < _TIMEDELTA_TYPE(days=1)):
        raise ValueError(f"{name} has an out-of-range timezone offset")
    try:
        utc_naive = _DATETIME_TYPE(
            dt.year,
            dt.month,
            dt.day,
            dt.hour,
            dt.minute,
            dt.second,
            dt.microsecond,
        ) - _TIMEDELTA_TYPE(
            days=offset.days,
            seconds=offset.seconds,
            microseconds=offset.microseconds,
        )
    except OverflowError as exc:
        raise ValueError(f"{name} exceeds UTC datetime bounds") from exc
    return _DATETIME_TYPE(
        utc_naive.year,
        utc_naive.month,
        utc_naive.day,
        utc_naive.hour,
        utc_naive.minute,
        utc_naive.second,
        utc_naive.microsecond,
        tzinfo=timezone.utc,
    )


def _optional_now_utc(now: datetime | None, name: str = "now") -> datetime:
    if now is None:
        return _DATETIME_TYPE.now(timezone.utc)
    return _require_aware_utc(now, name)


def _post_lock_now_utc(cur, explicit_now: datetime | None) -> datetime:
    """Return pre-validated `explicit_now`, or sample DB `clock_timestamp()`
    strictly after locks are held so waiters never race behind a newer
    committed timestamp (#3507)."""
    if explicit_now is not None:
        return explicit_now
    cur.execute("SELECT clock_timestamp()")
    row = cur.fetchone()
    if row is not None and row[0] is not None:
        return _require_aware_utc(row[0], "now")
    return _DATETIME_TYPE.now(timezone.utc)


def _add_timedelta_checked(
    ts: datetime, delta: timedelta, *, name: str
) -> datetime:
    """Add `delta` to `ts`, translating datetime `OverflowError` into `ValueError`."""
    try:
        return ts + delta
    except OverflowError as exc:
        raise ValueError(
            f"{name} exceeds datetime bounds when adding {delta}"
        ) from exc


def _validate_policy_ref(policy_ref: Any) -> str:
    if type(policy_ref) is not str or not _POLICY_REF_RE.fullmatch(policy_ref):
        raise ValueError(
            "policy_ref must be 1..128 printable ASCII non-whitespace "
            f"characters (got {type(policy_ref).__name__})"
        )
    return policy_ref


def _validate_retention_seconds(retention_seconds: Any) -> int:
    if type(retention_seconds) is not int:
        raise ValueError(
            "retention_seconds must be an integer number of seconds "
            f"(got {type(retention_seconds).__name__})"
        )
    if not (MIN_RETENTION_SECONDS <= retention_seconds <= MAX_RETENTION_SECONDS):
        raise ValueError(
            f"retention_seconds must be between {MIN_RETENTION_SECONDS} and "
            f"{MAX_RETENTION_SECONDS}, got {retention_seconds}"
        )
    return retention_seconds


def _validate_data_class(data_class: Any) -> str:
    if type(data_class) is not str or data_class not in ALLOWED_DATA_CLASSES:
        raise ValueError(
            f"unsupported retention data_class (got {type(data_class).__name__}); "
            f"expected one of {sorted(ALLOWED_DATA_CLASSES)}"
        )
    return data_class


def _validate_json_value(value: Any, *, field: str, depth: int = 0) -> Any:
    """Validate and copy a strictly plain JSON value (no subclasses, no NaN/Inf) (#3505)."""
    if depth > 16:
        raise ValueError(f"{field} exceeds maximum JSON nesting depth")
    t = type(value)
    if value is None or t is bool or t is int:
        return value
    if t is str:
        if "\x00" in value:
            raise ValueError(f"{field} must not contain NUL characters")
        try:
            value.encode("utf-8")
        except UnicodeEncodeError as exc:
            raise ValueError(f"{field} must contain valid UTF-8 strings") from exc
        return value
    if t is float:
        if not math.isfinite(value):
            raise ValueError(f"{field} must not contain non-finite floats")
        return value
    if t is list:
        return [_validate_json_value(item, field=field, depth=depth + 1) for item in value]
    if t is dict:
        out: dict[str, Any] = {}
        for k, v in value.items():
            if type(k) is not str:
                raise ValueError(f"{field} JSON object keys must be exact strings")
            clean_k = _validate_json_value(k, field=field, depth=depth + 1)
            out[clean_k] = _validate_json_value(v, field=field, depth=depth + 1)
        return out
    raise ValueError(
        f"{field} contains unsupported JSON value type {t.__name__}"
    )


def _validate_json_object(obj: Any, *, field: str) -> dict[str, Any]:
    if type(obj) is not dict:
        raise ValueError(f"{field} must be a JSON object (dict) or None")
    clean = _validate_json_value(obj, field=field, depth=0)
    try:
        json.dumps(clean, allow_nan=False)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{field} must be JSON-serializable") from exc
    return clean


def report_subject_ref(report_id: str) -> str:
    """Canonical `spine.retention_clocks.subject_ref` for a report."""
    return f"report:{_canonical_uuid(report_id, 'report_id')}"


def parse_report_subject_ref(subject_ref: Any) -> str | None:
    """Extract canonical report UUID from `'report:<uuid>'`, or None."""
    if type(subject_ref) is not str:
        return None
    if not subject_ref.startswith("report:"):
        return None
    tail = subject_ref[7:]
    if not tail or _PG_UUID_RE.fullmatch(tail) is None:
        return None
    return str(uuid.UUID(tail))


def _merged_pause_span(
    pauses: Sequence[tuple[datetime, datetime | None]],
) -> timedelta:
    """Return total duration of completed pause intervals with overlaps merged.

    Negative/reversed pause intervals are ignored so a malformed timestamp can
    never shorten a clock early; concurrent/overlapping intervals coalesce so
    two simultaneous pauses never double-count.
    """
    spans: list[tuple[datetime, datetime]] = []
    for paused_at, resumed_at in pauses:
        if resumed_at is None:
            continue
        p_utc = _require_aware_utc(paused_at, "paused_at")
        r_utc = _require_aware_utc(resumed_at, "resumed_at")
        if r_utc > p_utc:
            spans.append((p_utc, r_utc))
    if not spans:
        return timedelta(0)
    spans.sort(key=lambda pair: (pair[0], pair[1]))
    total = timedelta(0)
    cur_start, cur_end = spans[0]
    for start, end in spans[1:]:
        if start <= cur_end:
            if end > cur_end:
                cur_end = end
        else:
            total += cur_end - cur_start
            cur_start, cur_end = start, end
    total += cur_end - cur_start
    return total


def _incremental_pause_delta(
    completed: Sequence[tuple[datetime, datetime]],
    newly_resumed: Sequence[tuple[datetime, datetime]],
) -> timedelta:
    """Exact non-overlapping duration added by resuming `newly_resumed` pauses."""
    before = _merged_pause_span(completed)
    after = _merged_pause_span(list(completed) + list(newly_resumed))
    delta = after - before
    return delta if delta > timedelta(0) else timedelta(0)


def effective_expiry(
    nominal_expires_at: datetime,
    pauses: Sequence[tuple[datetime, datetime | None]],
) -> datetime:
    """Compute effective expiry = nominal expiry + merged completed pause span."""
    eff = _require_aware_utc(nominal_expires_at, "nominal_expires_at")
    return _add_timedelta_checked(
        eff, _merged_pause_span(pauses), name="effective_expiry"
    )


def validate_legal_hold_scope(scope: Any) -> dict[str, str]:
    """Strict write-time validation for `spine.legal_holds.scope`."""
    if type(scope) is not dict or not all(type(k) is str for k in scope):
        raise ValueError("legal hold scope must be a JSON object")
    kind = scope.get("kind")
    if type(kind) is not str:
        raise ValueError(
            f"unsupported legal hold scope kind (got {type(kind).__name__}); expected one of "
            "('card', 'report', 'person', 'tenant')"
        )
    if kind == "tenant":
        if set(scope) != {"kind"}:
            raise ValueError("tenant legal hold scope accepts no extra keys")
        return {"kind": "tenant"}
    if kind == "card":
        if set(scope) != {"kind", "card_id"}:
            raise ValueError("card legal hold scope requires exact keys {kind, card_id}")
        return {"kind": "card", "card_id": _canonical_uuid(scope["card_id"], "card_id")}
    if kind == "report":
        if set(scope) != {"kind", "report_id"}:
            raise ValueError("report legal hold scope requires exact keys {kind, report_id}")
        return {
            "kind": "report",
            "report_id": _canonical_uuid(scope["report_id"], "report_id"),
        }
    if kind == "person":
        if set(scope) != {"kind", "person_ref"}:
            raise ValueError("person legal hold scope requires exact keys {kind, person_ref}")
        ref = scope["person_ref"]
        if type(ref) is not str or not has_visible_character(ref):
            raise ValueError("person legal hold scope requires a non-blank person_ref")
        clean_ref = ref.strip()
        if not clean_ref or "\x00" in clean_ref:
            raise ValueError("person legal hold scope requires a non-blank person_ref")
        try:
            clean_ref.encode("utf-8")
        except UnicodeEncodeError as exc:
            raise ValueError(
                "person legal hold scope requires a valid UTF-8 person_ref"
            ) from exc
        return {"kind": "person", "person_ref": clean_ref}
    raise ValueError(
        f"unsupported legal hold scope kind (got {type(kind).__name__}); expected one of "
        "('card', 'report', 'person', 'tenant')"
    )


def _sealed_scope_summary(scope: Any) -> dict[str, Any]:
    """Strict whitelisted scope summary for `spine.events` (never leaks raw
    `person_ref` or unexpected extra fields into the sealed event log)."""
    if type(scope) is not dict or not all(type(k) is str for k in scope):
        return {"kind": "unknown"}
    kind = scope.get("kind")
    if type(kind) is not str:
        return {"kind": "unknown"}
    if kind == "card" and type(scope.get("card_id")) is str:
        try:
            return {"kind": "card", "card_id": _canonical_uuid(scope["card_id"], "card_id")}
        except ValueError:
            return {"kind": "unknown"}
    if kind == "report" and type(scope.get("report_id")) is str:
        try:
            return {"kind": "report", "report_id": _canonical_uuid(scope["report_id"], "report_id")}
        except ValueError:
            return {"kind": "unknown"}
    if kind == "tenant":
        return {"kind": "tenant"}
    if kind == "person":
        return {"kind": "person", "person_ref_redacted": True}
    return {"kind": "unknown"}


def _normalize_hold_person_ref(raw: Any) -> str:
    """Canonical `person_ref` normalization shared by `legal_hold_matches()` and
    `_resolve_scope_cards()` so Unicode whitespace (`\\u00a0`, `\\x0c`, `\\x0b`,
    `\\u3000`, etc.) and blank/NULL anonymous refs never diverge (#3505)."""
    if raw is None or type(raw) is not str:
        return "anonymous"
    cleaned = raw.strip()
    if cleaned == "":
        return "anonymous"
    return cleaned


def legal_hold_matches(
    scope: Any, *, card_id: str, report_id: str, person_ref: str
) -> tuple[bool, str]:
    """Return `(matched, detail)` for an active `spine.legal_holds.scope`.

    FAIL-CLOSED: any unrecognized, missing-key, extra-key, or malformed scope
    on an active legal hold row returns `(True, "..._fail_closed")` so
    automation can never spoliate evidence behind a hold shape it does not
    understand.
    """
    if type(scope) is not dict or not all(type(k) is str for k in scope):
        return True, "unrecognized_scope_fail_closed"
    kind = scope.get("kind")
    if type(kind) is not str:
        return True, "unknown_scope_kind_fail_closed"
    if kind == "tenant":
        if set(scope) != {"kind"}:
            return True, "malformed_tenant_scope_fail_closed"
        return True, "tenant"
    if kind == "card":
        if set(scope) != {"kind", "card_id"}:
            return True, "malformed_card_scope_fail_closed"
        try:
            target = _canonical_uuid(scope.get("card_id"), "card_id")
        except ValueError:
            return True, "malformed_card_scope_fail_closed"
        return (target == _canonical_uuid(card_id, "card_id")), "card"
    if kind == "report":
        if set(scope) != {"kind", "report_id"}:
            return True, "malformed_report_scope_fail_closed"
        try:
            target = _canonical_uuid(scope.get("report_id"), "report_id")
        except ValueError:
            return True, "malformed_report_scope_fail_closed"
        return (target == _canonical_uuid(report_id, "report_id")), "report"
    if kind == "person":
        if set(scope) != {"kind", "person_ref"}:
            return True, "malformed_person_scope_fail_closed"
        raw = scope.get("person_ref")
        if type(raw) is not str or not has_visible_character(raw):
            return True, "malformed_person_scope_fail_closed"
        if type(person_ref) is not str:
            return True, "malformed_person_ref_fail_closed"
        target = _normalize_hold_person_ref(raw)
        norm_person = _normalize_hold_person_ref(person_ref)
        return (target == norm_person), "person"
    return True, "unknown_scope_kind_fail_closed"


def _require_campus_role(
    conn,
    cur,
    *,
    tenant_id: str,
    handle: str,
    roles: tuple[str, ...],
    action: str,
) -> tuple[str, str | None]:
    if not is_canonical_operator_handle(handle):
        raise ValueError(
            f"{action} requires a canonical operator handle without leading, "
            "trailing, whitespace, invisible, or control characters"
        )
    clean = handle
    # Lock order matching `roles.py` / Ruling 140:
    #   1. `spine.operators` (FOR SHARE) — serializes concurrent deactivation;
    #      unknown/inactive seats fail before taking any table lock.
    #   2. `LOCK TABLE spine.operator_roles IN SHARE MODE` — serializes
    #      concurrent role revocations before reading `roles.holds()`.
    cur.execute(
        "SELECT o.active, o.operator_id FROM spine.operators o "
        "WHERE o.tenant_id = %s AND o.handle = %s FOR SHARE",
        (tenant_id, clean),
    )
    row = cur.fetchone()
    if row is None or not row[0]:
        raise PermissionError(
            f"operator {clean!r} is not authorized to {action} on tenant "
            f"{tenant_id}: requires an active campus-wide seat in {roles}"
        )
    operator_id = str(row[1]) if len(row) > 1 and row[1] is not None else None
    cur.execute("LOCK TABLE spine.operator_roles IN SHARE MODE")
    for role in roles:
        if holds_role(conn, tenant_id=tenant_id, handle=clean, role=role, zone=None):
            return clean, operator_id
    raise PermissionError(
        f"operator {clean!r} is not authorized to {action} on tenant "
        f"{tenant_id}: requires an active campus-wide seat in {roles}"
    )


_W63_SESSION_GUCS_SQL = (
    "SELECT current_setting('app.reader_seat', true), "
    "       current_setting('app.operator_ref', true), "
    "       current_setting('app.reader_operator_id', true), "
    "       current_setting('app.operator_id', true)"
)


def _read_w63_session_gucs(cur) -> tuple[Any, ...]:
    """Read the four PostgreSQL W6-3 session identity GUCs (parity with `console/ledger.py`)."""
    cur.execute(_W63_SESSION_GUCS_SQL)
    return cur.fetchone() or ()


def _is_exact_self_lift_str(value: str) -> bool:
    """Return True iff `value` is a non-empty exact `str` with zero whitespace,
    control, separator, or invisible/ignorable code points (#3144, #3167)."""
    if type(value) is not str or not value:
        return False
    return not any(_is_stripped_seat_char(ch) for ch in value)


def _exact_canonical_uuid(value: Any) -> str | None:
    """Return canonical lowercase dashed UUID ONLY for exact `uuid.UUID` or an
    exact 36-char dashed hex `str` (rejecting subclasses, forged instances,
    whitespace, wrappers, and 32-hex)."""
    if type(value) is uuid.UUID:
        return _exact_uuid_instance_str(value)
    if type(value) is str and _EXACT_DASHED_UUID_RE.fullmatch(value):
        return str(uuid.UUID(value))
    return None


def _matches_exact_placer(
    claim: Any,
    *,
    allowed_handle: str | None,
    allowed_uuid: str | None,
    uuid_only: bool = False,
) -> bool:
    """Match a single authority-granting identity claim against a single resolved
    operator's exact case-sensitive `handle` or exact canonical lowercase UUID."""
    if type(claim) is uuid.UUID:
        claim_u = _exact_uuid_instance_str(claim)
        return allowed_uuid is not None and claim_u is not None and claim_u == allowed_uuid
    if type(claim) is not str or not _is_exact_self_lift_str(claim):
        return False
    if not uuid_only and allowed_handle is not None and claim == allowed_handle:
        return True
    if allowed_uuid is not None:
        claim_uuid = _exact_canonical_uuid(claim)
        if claim_uuid is not None and claim_uuid == allowed_uuid:
            return True
    return False


def _query_matching_operators(
    cur,
    *,
    tenant_id: str,
    exact_handles: list[str],
    lower_uuids: list[str],
    uuids: list[str],
) -> list[tuple[Any, Any]]:
    """Query `spine.operators` rows in `tenant_id` matching any exact handle,
    any lowercase UUID handle collision, or any operator UUID."""
    clauses: list[str] = []
    params: list[Any] = [tenant_id]
    if exact_handles:
        clauses.append("handle = ANY(%s::text[])")
        params.append(exact_handles)
    if lower_uuids:
        clauses.append("lower(handle) = ANY(%s::text[])")
        params.append(lower_uuids)
    if uuids:
        clauses.append("operator_id = ANY(%s::uuid[])")
        params.append(uuids)
    if not clauses:
        return []
    cur.execute(
        "SELECT operator_id, handle FROM spine.operators "
        f"WHERE tenant_id = %s AND ({' OR '.join(clauses)})",
        tuple(params),
    )
    return list(cur.fetchall())


def _is_genuine_self_lift(
    cur,
    *,
    tenant_id: str,
    placed_by: Any,
    raw_handle: Any,
    actor: str,
    operator_id: str | None,
    session_gucs: tuple[Any, ...],
) -> bool:
    """Return True ONLY when the hold placer and EVERY active caller/session
    identity claim resolve to the exact same single tenant operator (#3144).

    Authority-granting invariant (strictly exact, NEVER `.casefold()`):
    `spine.operators` enforces case-sensitive `UNIQUE (tenant_id, handle)` and
    `_require_campus_role()` authenticates exact `o.handle = %s`. Therefore:
      1. `placed_by` is resolved against `spine.operators` using exact
         case-sensitive `handle` OR exact canonical UUID `operator_id` to at
         most ONE operator row (failing closed if ambiguous).
      2. ALL non-empty claims (`placed_by`, `actor`, `raw_handle`,
         `operator_id`, all non-empty `session_gucs`, plus `allowed_uuid`
         itself) are checked against `spine.operators` (`handle = ANY(...)`,
         `lower(handle) = ANY(...)`, `operator_id = ANY(...)`): if ANY second
         operator (`operator_id != allowed_uuid`) matches ANY claim's exact
         handle, `lower(handle) == uuid`, or UUID, fail closed (`False`).
      3. Every explicit caller claim (`raw_handle`, `actor`, `operator_id`)
         AND every non-empty W6-3 session GUC (`app.reader_seat`,
         `app.operator_ref`, `app.reader_operator_id`, `app.operator_id`) must
         match ONLY that single operator's exact handle or canonical lowercase
         UUID, with `uuid_only=True` enforced on `operator_id` and the UUID-only
         GUC slots `session_gucs[2]` (`app.reader_operator_id`) and
         `session_gucs[3]` (`app.operator_id`).
    """
    if type(placed_by) is uuid.UUID:
        placer_handle: str | None = None
        placer_uuid: str | None = _exact_uuid_instance_str(placed_by)
        if placer_uuid is None:
            return False
    elif type(placed_by) is str and _is_exact_self_lift_str(placed_by):
        placer_handle = placed_by
        placer_uuid = _exact_canonical_uuid(placed_by)
    else:
        return False

    if not (
        _exact_uuid_instance_str(actor) is not None
        or (type(actor) is str and _is_exact_self_lift_str(actor))
    ):
        return False
    if raw_handle is not None and not (
        _exact_uuid_instance_str(raw_handle) is not None
        or (type(raw_handle) is str and _is_exact_self_lift_str(raw_handle))
    ):
        return False
    if operator_id is not None and _exact_canonical_uuid(operator_id) is None:
        return False

    non_empty_gucs: list[tuple[int, Any]] = []
    for idx, raw_guc in enumerate(session_gucs):
        if raw_guc is None or (type(raw_guc) is str and raw_guc == ""):
            continue
        if idx in (2, 3):
            if _exact_canonical_uuid(raw_guc) is None:
                return False
        elif not (
            _exact_uuid_instance_str(raw_guc) is not None
            or (type(raw_guc) is str and _is_exact_self_lift_str(raw_guc))
        ):
            return False
        non_empty_gucs.append((idx, raw_guc))

    claim_handles: set[str] = set()
    claim_uuids: set[str] = set()

    def _collect_claim(val: Any) -> None:
        if val is None:
            return
        if type(val) is str:
            claim_handles.add(val)
        cu = _exact_canonical_uuid(val)
        if cu is not None:
            claim_uuids.add(cu)

    _collect_claim(placed_by)
    _collect_claim(actor)
    _collect_claim(raw_handle)
    _collect_claim(operator_id)
    for _idx, raw_guc in non_empty_gucs:
        _collect_claim(raw_guc)

    def _valid_op_rows(raw_rows: Sequence[Any]) -> list[tuple[str, str]]:
        out: list[tuple[str, str]] = []
        for op_row in raw_rows:
            if len(op_row) < 2:
                continue
            row_uuid = _exact_canonical_uuid(op_row[0])
            row_handle = (
                op_row[1]
                if type(op_row[1]) is str and _is_exact_self_lift_str(op_row[1])
                else None
            )
            if row_uuid is not None and row_handle is not None:
                out.append((row_uuid, row_handle))
        return out

    op_rows = _valid_op_rows(
        _query_matching_operators(
            cur,
            tenant_id=tenant_id,
            exact_handles=sorted(claim_handles),
            lower_uuids=sorted(claim_uuids),
            uuids=sorted(claim_uuids),
        )
    )

    placer_matched: dict[str, tuple[str, str]] = {}
    for row_uuid, row_handle in op_rows:
        if (
            (placer_handle is not None and row_handle == placer_handle)
            or (placer_uuid is not None and row_uuid == placer_uuid)
        ):
            placer_matched[row_uuid] = (row_uuid, row_handle)

    if len(placer_matched) > 1:
        return False
    if len(placer_matched) == 1:
        allowed_uuid, allowed_handle = next(iter(placer_matched.values()))
    else:
        allowed_handle = placer_handle
        allowed_uuid = placer_uuid

    uuid_targets = set(claim_uuids)
    if allowed_uuid is not None and allowed_uuid not in uuid_targets:
        uuid_targets.add(allowed_uuid)
        op_rows.extend(
            _valid_op_rows(
                _query_matching_operators(
                    cur,
                    tenant_id=tenant_id,
                    exact_handles=[],
                    lower_uuids=[allowed_uuid],
                    uuids=[],
                )
            )
        )

    for row_uuid, row_handle in op_rows:
        if row_uuid == allowed_uuid:
            continue
        if (
            row_handle in claim_handles
            or row_uuid in uuid_targets
            or row_handle.lower() in uuid_targets
        ):
            return False

    if not _matches_exact_placer(
        actor, allowed_handle=allowed_handle, allowed_uuid=allowed_uuid
    ):
        return False
    if raw_handle is not None and not _matches_exact_placer(
        raw_handle, allowed_handle=allowed_handle, allowed_uuid=allowed_uuid
    ):
        return False
    if operator_id is not None and not _matches_exact_placer(
        operator_id,
        allowed_handle=allowed_handle,
        allowed_uuid=allowed_uuid,
        uuid_only=True,
    ):
        return False

    for idx, raw_guc in non_empty_gucs:
        if not _matches_exact_placer(
            raw_guc,
            allowed_handle=allowed_handle,
            allowed_uuid=allowed_uuid,
            uuid_only=(idx in (2, 3)),
        ):
            return False
    return True


def _caller_is_designated_shield_seat(
    cur,
    *,
    tenant_id: str,
    raw_handle: Any,
    actor: str,
    operator_id: str | None,
    session_gucs: tuple[Any, ...],
) -> bool:
    """Return True iff the authenticated caller AND every non-empty W6-3
    session GUC bind to ONE SINGLE active campus-wide designated shield seat
    (`shield_officer` or `shield_backup`) on `tenant_id`, with zero handle or
    UUID collision against any non-shield operator (#3220, #3504)."""
    if type(actor) is not str or not _is_exact_self_lift_str(actor):
        return False
    actor_uuid = _exact_canonical_uuid(operator_id) if operator_id is not None else None
    if operator_id is not None and actor_uuid is None:
        return False
    if raw_handle is not None and not (
        _exact_uuid_instance_str(raw_handle) is not None
        or (type(raw_handle) is str and _is_exact_self_lift_str(raw_handle))
    ):
        return False

    non_empty_gucs: list[tuple[int, Any]] = []
    for idx, raw_guc in enumerate(session_gucs):
        if raw_guc is None or (type(raw_guc) is str and raw_guc == ""):
            continue
        if idx in (2, 3):
            if _exact_canonical_uuid(raw_guc) is None:
                return False
        elif not (
            _exact_uuid_instance_str(raw_guc) is not None
            or (type(raw_guc) is str and _is_exact_self_lift_str(raw_guc))
        ):
            return False
        non_empty_gucs.append((idx, raw_guc))

    cur.execute(
        "SELECT o.operator_id, o.handle "
        "FROM spine.operator_roles r "
        "JOIN spine.operators o "
        "  ON o.tenant_id = r.tenant_id AND o.handle = r.handle "
        "WHERE r.tenant_id = %s AND o.tenant_id = %s "
        "  AND o.active AND r.zone IS NULL "
        "  AND r.role IN ('shield_officer', 'shield_backup')",
        (tenant_id, tenant_id),
    )
    matched_shield: dict[str, tuple[str, str]] = {}
    for row in cur.fetchall():
        if len(row) < 2:
            continue
        row_uuid = _exact_canonical_uuid(row[0])
        row_handle = (
            row[1]
            if type(row[1]) is str and _is_exact_self_lift_str(row[1])
            else None
        )
        if row_uuid is None or row_handle is None:
            continue
        if row_handle == actor and (actor_uuid is None or row_uuid == actor_uuid):
            matched_shield[row_uuid] = (row_uuid, row_handle)
    if len(matched_shield) != 1:
        return False
    shield_uuid, shield_handle = next(iter(matched_shield.values()))

    if raw_handle is not None and not _matches_exact_placer(
        raw_handle, allowed_handle=shield_handle, allowed_uuid=shield_uuid
    ):
        return False
    for idx, raw_guc in non_empty_gucs:
        if not _matches_exact_placer(
            raw_guc,
            allowed_handle=shield_handle,
            allowed_uuid=shield_uuid,
            uuid_only=(idx in (2, 3)),
        ):
            return False

    claim_handles: set[str] = {shield_handle}
    claim_uuids: set[str] = {shield_uuid}

    def _collect(val: Any) -> None:
        if val is None:
            return
        if type(val) is str:
            claim_handles.add(val)
        cu = _exact_canonical_uuid(val)
        if cu is not None:
            claim_uuids.add(cu)

    _collect(actor)
    _collect(raw_handle)
    _collect(operator_id)
    for _idx, raw_guc in non_empty_gucs:
        _collect(raw_guc)

    op_rows = _query_matching_operators(
        cur,
        tenant_id=tenant_id,
        exact_handles=sorted(claim_handles),
        lower_uuids=sorted(claim_uuids),
        uuids=sorted(claim_uuids),
    )
    for op_row in op_rows:
        if len(op_row) < 2:
            continue
        row_uuid = _exact_canonical_uuid(op_row[0])
        row_handle = (
            op_row[1]
            if type(op_row[1]) is str and _is_exact_self_lift_str(op_row[1])
            else None
        )
        if row_uuid is None or row_handle is None:
            continue
        if row_uuid == shield_uuid:
            continue
        if (
            row_handle in claim_handles
            or row_uuid in claim_uuids
            or row_handle.lower() in claim_uuids
        ):
            return False
    return True


def _elevated_implicated_card_ids(
    cur,
    *,
    tenant_id: str,
    card_ids: Sequence[str],
    raw_handle: Any,
    actor: str,
    operator_id: str | None,
    session_gucs: tuple[Any, ...] | None = None,
) -> set[str]:
    """Return canonical card_ids in `card_ids` that are elevated and hidden from caller.

    Enforces Floor-2 W6-3 / AC-16 reporter-shield & implicated-subject scoping
    with 100% `#3167`/`#3208` parity by delegating directly to
    `console.ledger._canonical_seat_ref_parts()` and
    `console.ledger._handle_matches_operator()`:
      - arbitrary-depth symmetric/asymmetric brace peeling & O(N) unwrap;
      - exact `str`/`uuid.UUID` subclass hardening;
      - all `#3167` invisible blank fillers (`U+2800`, `U+13441`, `U+13442`,
        `U+16FE4`, `U+1BC9D`, `U+1D159`);
      - fail-closed `has_unparseable_caller` on any unparseable/invisible-only
        caller or session GUC claim;
      - canonical `cards -> reports` `FOR SHARE` locking (preventing concurrent
        retro-elevation write-skew);
      - fail-closed handling of pre-routing `NULL`/empty and invisible-only
        `implicated_refs`;
      - per-operator-row case-sensitive matching (`Dean-Rivera` vs `dean-rivera`
        never fuse) with case-varied unmatched GUC fallback (`"DEAN-RIVERA"` ->
        `OP_LOWER_ID`).
    """
    if not card_ids:
        return set()
    gucs = _read_w63_session_gucs(cur) if session_gucs is None else session_gucs
    caller_parts: list[tuple[str, str, bool]] = []
    has_unparseable_caller = False
    for raw in (raw_handle, actor, operator_id):
        if raw is None:
            continue
        parsed = _canonical_seat_ref_parts(raw)
        if parsed is None:
            has_unparseable_caller = True
        else:
            caller_parts.append(parsed)
    for raw in gucs:
        if raw is None or (type(raw) is str and raw == ""):
            continue
        parsed = _canonical_seat_ref_parts(raw)
        if parsed is None:
            has_unparseable_caller = True
        else:
            caller_parts.append(parsed)
    if not caller_parts and not has_unparseable_caller:
        return set()
    canon_cards = sorted({_canonical_uuid(cid, "card_id") for cid in card_ids})
    # Lock target cards (`ORDER BY card_id ASC FOR SHARE`) THEN target reports
    # (`ORDER BY report_id ASC FOR SHARE`) BEFORE reading `shield_level` /
    # `implicated_refs` under READ COMMITTED so concurrent `route_card()` or
    # retro-elevation commits before W6-3 evaluates (no TOCTOU / write-skew),
    # while preserving canonical lock order:
    #   legal_hold EXCL -> legal_holds FOR UPDATE / slice EXCL
    #   -> cards ORDER BY card_id ASC FOR SHARE
    #   -> reports ORDER BY report_id ASC FOR SHARE
    #   -> dek_registry -> retention_clocks -> retention_pauses
    cur.execute(
        "SELECT 1 FROM spine.cards "
        "WHERE tenant_id = %s AND card_id = ANY(%s::uuid[]) "
        "ORDER BY card_id ASC FOR SHARE",
        (tenant_id, canon_cards),
    )
    cur.execute(
        "SELECT 1 FROM spine.reports "
        "WHERE tenant_id = %s AND card_id = ANY(%s::uuid[]) "
        "ORDER BY report_id ASC FOR SHARE",
        (tenant_id, canon_cards),
    )
    cur.execute(
        "SELECT DISTINCT c.card_id, c.implicated_refs "
        "FROM spine.cards c "
        "JOIN spine.reports r "
        "  ON r.tenant_id = c.tenant_id "
        " AND r.card_id = c.card_id "
        "WHERE c.tenant_id = %s "
        "  AND c.card_id = ANY(%s::uuid[]) "
        "  AND (r.shield_level <> 'default' OR r.shield_level = 'elevated')",
        (tenant_id, canon_cards),
    )
    elevated_rows = cur.fetchall()
    if not elevated_rows:
        return set()
    if has_unparseable_caller:
        return {_canonical_uuid(cid_raw, "card_id") for cid_raw, _ in elevated_rows}

    cur.execute(
        "SELECT operator_id, handle FROM spine.operators "
        "WHERE tenant_id = %s",
        (tenant_id,),
    )
    operators = cur.fetchall()
    parsed_ops: list[tuple[frozenset[str], str | None, str | None]] = []
    exact_op_handles: set[str] = set()
    for op_row in operators:
        if len(op_row) < 2:
            continue
        id_parts = _canonical_seat_ref_parts(op_row[0])
        h_parts = _canonical_seat_ref_parts(op_row[1])
        op_uuid = id_parts[0] if (id_parts is not None and id_parts[2]) else None
        op_handle_uuid = h_parts[0] if (h_parts is not None and h_parts[2]) else None
        op_uuids = frozenset(u for u in (op_uuid, op_handle_uuid) if u is not None)
        op_exact = h_parts[1] if (h_parts is not None and not h_parts[2]) else None
        op_folded = h_parts[0] if (h_parts is not None and not h_parts[2]) else None
        if op_exact is not None:
            exact_op_handles.add(op_exact)
        if op_uuids or op_exact is not None:
            parsed_ops.append((op_uuids, op_exact, op_folded))

    caller_uuids = {folded for folded, _exact, is_uuid in caller_parts if is_uuid}
    caller_handles = [
        (exact, folded) for folded, exact, is_uuid in caller_parts if not is_uuid
    ]
    caller_exact_handles = {exact for exact, _folded in caller_handles}
    caller_hit_ops = [
        (op_uuids, op_exact, op_folded)
        for op_uuids, op_exact, op_folded in parsed_ops
        if (
            bool(op_uuids & caller_uuids)
            or (
                op_exact is not None
                and op_folded is not None
                and any(
                    _handle_matches_operator(
                        ce, cf, op_exact, op_folded, exact_op_handles
                    )
                    for ce, cf in caller_handles
                )
            )
        )
    ]

    caller_is_shield: bool | None = None
    blocked: set[str] = set()
    for card_id_raw, implicated_refs in elevated_rows:
        canon_cid = _canonical_uuid(card_id_raw, "card_id")
        if not implicated_refs:
            # Pre-routing elevated card (`implicated_refs IS NULL` or empty):
            # fail closed unless caller (and any active W6-3 session GUC) is a
            # designated campus-wide shield seat (`shield_officer`/`shield_backup`).
            if caller_is_shield is None:
                caller_is_shield = _caller_is_designated_shield_seat(
                    cur,
                    tenant_id=tenant_id,
                    raw_handle=raw_handle,
                    actor=actor,
                    operator_id=operator_id,
                    session_gucs=gucs,
                )
            if not caller_is_shield:
                blocked.add(canon_cid)
            continue
        impl_parts = [
            parsed
            for ref in implicated_refs
            if (parsed := _canonical_seat_ref_parts(ref)) is not None
        ]
        if not impl_parts:
            # Non-empty `implicated_refs` whose elements all canonicalize to None
            # (e.g. ZWSP, spaces, Braille blank U+2800, #3167 fillers) MUST fail closed.
            blocked.add(canon_cid)
            continue
        impl_uuids = {folded for folded, _exact, is_uuid in impl_parts if is_uuid}
        if caller_uuids & impl_uuids:
            blocked.add(canon_cid)
            continue
        impl_handles = [
            (exact, folded) for folded, exact, is_uuid in impl_parts if not is_uuid
        ]
        impl_exact_handles = {exact for exact, _folded in impl_handles}
        if caller_exact_handles & impl_exact_handles:
            blocked.add(canon_cid)
            continue
        # Direct case-folded handle match (fail-closed unless BOTH exact strings
        # name distinct case-sensitive operator rows in spine.operators).
        if any(
            cf == if_ and not (ce in exact_op_handles and ie in exact_op_handles)
            for ce, cf in caller_handles
            for ie, if_ in impl_handles
        ):
            blocked.add(canon_cid)
            continue
        # Per-operator-row matching (#3167, #3220): evaluate whether the SAME
        # operator row matches BOTH caller and implicated_refs.
        if any(
            bool(op_uuids & impl_uuids)
            or (
                op_exact is not None
                and op_folded is not None
                and any(
                    _handle_matches_operator(
                        ie, if_, op_exact, op_folded, exact_op_handles
                    )
                    for ie, if_ in impl_handles
                )
            )
            for op_uuids, op_exact, op_folded in caller_hit_ops
        ):
            blocked.add(canon_cid)
    return blocked


def establish_retention_policy(
    conn,
    *,
    tenant_id: str,
    policy_ref: str,
    retention_seconds: int,
    established_by: str,
    data_class: str = REPORT_CONTENT_CLASS,
    now: datetime | None = None,
) -> dict[str, Any]:
    """Establish (or supersede) a campus's institutional retention schedule.

    Requires an active campus-wide `approver` (`zone IS NULL`) or
    `shield_officer` seat on `tenant_id`. Existing clocks attached under an
    earlier policy retain their original policy and expiry; future reports and
    worker backfills attach the newly active schedule.
    """
    tid = _canonical_uuid(tenant_id, "tenant_id")
    cls = _validate_data_class(data_class)
    ref = _validate_policy_ref(policy_ref)
    secs = _validate_retention_seconds(retention_seconds)
    explicit_now = _require_aware_utc(now, "now") if now is not None else None
    _assert_read_committed_attr(conn, action="establish_retention_policy")
    with conn.transaction():
        with conn.cursor() as cur:
            _assert_read_committed_server(cur, action="establish_retention_policy")
            assert_session_tenant(cur, tid)
            actor, _actor_op_id = _require_campus_role(
                conn,
                cur,
                tenant_id=tid,
                handle=established_by,
                roles=POLICY_ESTABLISHER_ROLES,
                action="establish a retention policy",
            )
            # Serialize concurrent `establish_retention_policy()` calls per
            # `(tenant_id, data_class)` before `FOR UPDATE` so READ COMMITTED
            # EPQ 0-row skip never triggers `UniqueViolation` (#3225).
            cur.execute(
                "SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))",
                (_policy_lock_key(tid, cls),),
            )
            cur.execute(
                "SELECT policy_id, policy_ref, established_at "
                "FROM spine.retention_policies "
                "WHERE tenant_id = %s AND data_class = %s "
                "AND superseded_at IS NULL FOR UPDATE",
                (tid, cls),
            )
            prior = cur.fetchone()
            at = _post_lock_now_utc(cur, explicit_now)
            superseded_ref = None
            if prior is not None:
                prior_id, superseded_ref, prior_established_at = (
                    prior[0], prior[1], prior[2]
                )
                if at < _require_aware_utc(prior_established_at, "prior_established_at"):
                    raise ValueError(
                        "supersession timestamp cannot precede the prior "
                        "policy's established_at"
                    )
                cur.execute(
                    "UPDATE spine.retention_policies "
                    "SET superseded_at = %s, superseded_by = %s "
                    "WHERE tenant_id = %s AND policy_id = %s",
                    (at, actor, tid, prior_id),
                )
            cur.execute(
                "INSERT INTO spine.retention_policies "
                "(tenant_id, data_class, policy_ref, retention_seconds, "
                " established_by, established_at) "
                "VALUES (%s, %s, %s, %s, %s, %s) "
                "RETURNING policy_id, established_at",
                (tid, cls, ref, secs, actor, at),
            )
            policy_id, established_at = cur.fetchone()
    return {
        "policy_id": str(policy_id),
        "tenant_id": tid,
        "data_class": cls,
        "policy_ref": ref,
        "retention_seconds": secs,
        "established_by": actor,
        "established_at": established_at,
        "superseded_policy_ref": superseded_ref,
    }


def active_retention_policy(
    conn, *, tenant_id: str, data_class: str = REPORT_CONTENT_CLASS
) -> dict[str, Any] | None:
    """Read the campus's currently active retention schedule, or None."""
    tid = _canonical_uuid(tenant_id, "tenant_id")
    cls = _validate_data_class(data_class)
    with conn.cursor() as cur:
        assert_session_tenant(cur, tid)
        cur.execute(
            "SELECT policy_id, policy_ref, retention_seconds, "
            "established_by, established_at "
            "FROM spine.retention_policies "
            "WHERE tenant_id = %s AND data_class = %s "
            "AND superseded_at IS NULL",
            (tid, cls),
        )
        row = cur.fetchone()
    if row is None:
        return None
    return {
        "policy_id": str(row[0]),
        "tenant_id": tid,
        "data_class": cls,
        "policy_ref": row[1],
        "retention_seconds": int(row[2]),
        "established_by": row[3],
        "established_at": row[4],
    }


def attach_report_clock(
    conn,
    *,
    tenant_id: str,
    report_id: str,
    started_at: datetime,
    data_class: str = REPORT_CONTENT_CLASS,
) -> dict[str, Any] | None:
    """Attach a `spine.retention_clocks` row for a report under the active policy.

    Runs inside the caller's transaction (e.g. `intake_report`'s atomic block)
    so the report and its clock commit together. Returns None without writing
    if the campus has not established an active policy for `data_class`.
    Idempotent on `(tenant_id, subject_ref, data_class)`.
    """
    tid = _canonical_uuid(tenant_id, "tenant_id")
    rid = _canonical_uuid(report_id, "report_id")
    cls = _validate_data_class(data_class)
    start = _require_aware_utc(started_at, "started_at")
    subject = report_subject_ref(rid)
    with conn.cursor() as cur:
        assert_session_tenant(cur, tid)
        cur.execute(
            "SELECT policy_ref, retention_seconds "
            "FROM spine.retention_policies "
            "WHERE tenant_id = %s AND data_class = %s "
            "AND superseded_at IS NULL",
            (tid, cls),
        )
        pol = cur.fetchone()
        if pol is None:
            return None
        policy_ref, secs = pol[0], int(pol[1])
        expires_at = _add_timedelta_checked(
            start, timedelta(seconds=secs), name="retention_clock.expires_at"
        )
        cur.execute(
            "INSERT INTO spine.retention_clocks "
            "(tenant_id, subject_ref, data_class, policy_ref, expires_at, state) "
            "VALUES (%s, %s, %s, %s, %s, 'running') "
            "ON CONFLICT (tenant_id, subject_ref, data_class) "
            "WHERE data_class = 'report_content' DO NOTHING "
            "RETURNING clock_id, expires_at, state",
            (tid, subject, cls, policy_ref, expires_at),
        )
        inserted = cur.fetchone()
        if inserted is not None:
            return {
                "clock_id": str(inserted[0]),
                "tenant_id": tid,
                "subject_ref": subject,
                "data_class": cls,
                "policy_ref": policy_ref,
                "expires_at": inserted[1],
                "state": inserted[2],
                "created": True,
            }
        cur.execute(
            "SELECT clock_id, policy_ref, expires_at, state "
            "FROM spine.retention_clocks "
            "WHERE tenant_id = %s AND subject_ref = %s AND data_class = %s",
            (tid, subject, cls),
        )
        existing = cur.fetchone()
    if existing is None:
        return None
    return {
        "clock_id": str(existing[0]),
        "tenant_id": tid,
        "subject_ref": subject,
        "data_class": cls,
        "policy_ref": existing[1],
        "expires_at": existing[2],
        "state": existing[3],
        "created": False,
    }


def _resolve_scope_cards(cur, tenant_id: str, scope: dict[str, Any]) -> list[str]:
    """Resolve existing `card_id`s in `tenant_id` covered by a validated scope."""
    kind = scope["kind"]
    if kind == "card":
        cid = scope["card_id"]
        cur.execute(
            "SELECT card_id FROM spine.cards "
            "WHERE tenant_id = %s AND card_id = %s::uuid",
            (tenant_id, cid),
        )
        row = cur.fetchone()
        if row is None:
            raise LookupError(f"no card {cid!r} in tenant {tenant_id}")
        return [str(row[0])]
    if kind == "report":
        rid = scope["report_id"]
        cur.execute(
            "SELECT card_id FROM spine.reports "
            "WHERE tenant_id = %s AND report_id = %s::uuid",
            (tenant_id, rid),
        )
        row = cur.fetchone()
        if row is None:
            raise LookupError(f"no report {rid!r} in tenant {tenant_id}")
        return [str(row[0])]
    if kind == "person":
        pref = _normalize_hold_person_ref(scope["person_ref"])
        cur.execute(
            "SELECT DISTINCT card_id, reporter_ref FROM spine.reports "
            "WHERE tenant_id = %s "
            "ORDER BY card_id",
            (tenant_id,),
        )
        matched_cards: list[str] = []
        seen_cards: set[str] = set()
        for row in cur.fetchall():
            if len(row) >= 2 and _normalize_hold_person_ref(row[1]) != pref:
                continue
            cid_s = str(row[0])
            if cid_s not in seen_cards:
                seen_cards.add(cid_s)
                matched_cards.append(cid_s)
        return matched_cards
    if kind == "tenant":
        cur.execute(
            "SELECT DISTINCT r.card_id FROM spine.reports r "
            "WHERE r.tenant_id = %s ORDER BY r.card_id",
            (tenant_id,),
        )
        return [str(r[0]) for r in cur.fetchall()]
    raise ValueError(f"unsupported scope kind (got {type(kind).__name__})")


def place_legal_hold(
    conn,
    *,
    tenant_id: str,
    scope: dict[str, Any],
    placed_by: str,
    reason: str,
    two_person_review: dict[str, Any] | None = None,
    now: datetime | None = None,
) -> dict[str, Any]:
    """Place an institutional legal hold and seal `retention.hold_placed`."""
    tid = _canonical_uuid(tenant_id, "tenant_id")
    clean_scope = validate_legal_hold_scope(scope)
    require_visible_single_line(
        reason,
        empty_message="placing a legal hold requires a non-blank reason",
        field="reason",
    )
    clean_tpr = (
        _validate_json_object(two_person_review, field="two_person_review")
        if two_person_review is not None
        else None
    )
    explicit_now = _require_aware_utc(now, "now") if now is not None else None
    _assert_read_committed_attr(conn, action="place_legal_hold")
    with conn.transaction():
        with conn.cursor() as cur:
            _assert_read_committed_server(cur, action="place_legal_hold")
            assert_session_tenant(cur, tid)
            actor, actor_op_id = _require_campus_role(
                conn,
                cur,
                tenant_id=tid,
                handle=placed_by,
                roles=HOLD_OPERATOR_ROLES,
                action="place a legal hold",
            )
            # Serialize with `sweep_retention()`'s shared tenant hold lock
            # BEFORE checking shred state or inserting the hold (W1).
            cur.execute(
                "SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))",
                (_legal_hold_lock_key(tid),),
            )
            cards = _resolve_scope_cards(cur, tid, clean_scope)
            visible_cards = list(cards)
            # For card/report-targeted holds, serialize on the canonical
            # `(tenant, person, card)` slice advisory lock (`_lock_slice`)
            # BEFORE `cards FOR SHARE`, W6-3 check, and `dek_registry` so direct
            # `shred_envelope()` calls cannot race with `place_legal_hold()`
            # (W1, R2-5) and implicated callers see zero shredded-state oracle.
            if clean_scope["kind"] == "card":
                target_card = clean_scope["card_id"]
                cur.execute(
                    "SELECT DISTINCT person_ref FROM ("
                    "  SELECT COALESCE(NULLIF(person_ref, ''), 'anonymous') AS person_ref "
                    "  FROM spine.dek_registry "
                    "  WHERE tenant_id = %s AND card_id = %s::uuid "
                    "  UNION "
                    "  SELECT COALESCE(NULLIF(reporter_ref, ''), 'anonymous') AS person_ref "
                    "  FROM spine.reports "
                    "  WHERE tenant_id = %s AND card_id = %s::uuid"
                    ") slices ORDER BY person_ref ASC",
                    (tid, target_card, tid, target_card),
                )
                card_slice_persons = [str(r[0]) for r in cur.fetchall()]
                for slice_person in card_slice_persons:
                    _lock_slice(
                        cur,
                        tenant_id=tid,
                        person_ref=slice_person,
                        card_id=target_card,
                    )
                cur.execute(
                    "SELECT 1 FROM spine.cards "
                    "WHERE tenant_id = %s AND card_id = %s::uuid FOR SHARE",
                    (tid, target_card),
                )
                if _elevated_implicated_card_ids(
                    cur,
                    tenant_id=tid,
                    card_ids=[target_card],
                    raw_handle=placed_by,
                    actor=actor,
                    operator_id=actor_op_id,
                ):
                    raise LookupError(f"no card {target_card!r} in tenant {tid}")
                cur.execute(
                    "SELECT COUNT(*), COUNT(*) FILTER (WHERE shredded_at IS NULL) "
                    "FROM spine.dek_registry "
                    "WHERE tenant_id = %s AND card_id = %s::uuid",
                    (tid, target_card),
                )
                dek_counts = cur.fetchone()
                if dek_counts is not None and dek_counts[0] > 0 and dek_counts[1] == 0:
                    raise ValueError(
                        f"card {target_card!r} content is already shredded"
                    )
            elif clean_scope["kind"] == "report":
                target_report = clean_scope["report_id"]
                cur.execute(
                    "SELECT card_id, COALESCE(NULLIF(reporter_ref, ''), 'anonymous') "
                    "FROM spine.reports "
                    "WHERE tenant_id = %s AND report_id = %s::uuid",
                    (tid, target_report),
                )
                rep_slice_row = cur.fetchone()
                if rep_slice_row is None:
                    raise LookupError(f"no report {target_report!r} in tenant {tid}")
                target_card = str(rep_slice_row[0])
                target_person = str(rep_slice_row[1])
                _lock_slice(
                    cur,
                    tenant_id=tid,
                    person_ref=target_person,
                    card_id=target_card,
                )
                cur.execute(
                    "SELECT 1 FROM spine.cards "
                    "WHERE tenant_id = %s AND card_id = %s::uuid FOR SHARE",
                    (tid, target_card),
                )
                if _elevated_implicated_card_ids(
                    cur,
                    tenant_id=tid,
                    card_ids=[target_card],
                    raw_handle=placed_by,
                    actor=actor,
                    operator_id=actor_op_id,
                ):
                    raise LookupError(f"no report {target_report!r} in tenant {tid}")
                cur.execute(
                    "SELECT COUNT(*), COUNT(*) FILTER (WHERE d.shredded_at IS NULL) "
                    "FROM spine.reports r "
                    "JOIN spine.dek_registry d "
                    "  ON d.tenant_id = r.tenant_id "
                    " AND d.card_id = r.card_id "
                    " AND COALESCE(NULLIF(d.person_ref, ''), 'anonymous') "
                    "     = COALESCE(NULLIF(r.reporter_ref, ''), 'anonymous') "
                    "WHERE r.tenant_id = %s AND r.report_id = %s::uuid",
                    (tid, target_report),
                )
                dek_counts = cur.fetchone()
                if dek_counts is not None and dek_counts[0] > 0 and dek_counts[1] == 0:
                    raise ValueError(
                        f"report {target_report!r} content is already shredded"
                    )
            else:
                hidden_cards = _elevated_implicated_card_ids(
                    cur,
                    tenant_id=tid,
                    card_ids=cards,
                    raw_handle=placed_by,
                    actor=actor,
                    operator_id=actor_op_id,
                )
                if hidden_cards:
                    visible_cards = [
                        cid for cid in cards
                        if _canonical_uuid(cid, "card_id") not in hidden_cards
                    ]
            at = _post_lock_now_utc(cur, explicit_now)
            cur.execute(
                "INSERT INTO spine.legal_holds "
                "(tenant_id, scope, placed_by, two_person_review, placed_at) "
                "VALUES (%s, %s, %s, %s, %s) "
                "RETURNING hold_id, placed_at",
                (
                    tid,
                    json.dumps(clean_scope),
                    actor,
                    json.dumps(clean_tpr, allow_nan=False) if clean_tpr is not None else None,
                    at,
                ),
            )
            hold_id, placed_at = cur.fetchone()
            hid = str(hold_id)
            payload = {
                "hold_id": hid,
                "scope": _sealed_scope_summary(clean_scope),
                "reason": reason.strip(),
                "placed_by": actor,
                "placed_at": placed_at.isoformat(),
                "_actor": _human_actor(actor),
            }
            # Stage caller-attributed `retention.hold_placed` ONLY for
            # `visible_cards` so broad (`person`/`tenant`) holds protect
            # shielded cards in `spine.legal_holds` without polluting
            # caller-attributed events onto elevated cards implicating caller.
            for cid in visible_cards:
                cur.execute(
                    "INSERT INTO spine.event_staging "
                    "(tenant_id, card_id, literal, payload, created_at) "
                    "VALUES (%s, %s::uuid, 'retention.hold_placed', %s, clock_timestamp())",
                    (tid, cid, json.dumps(payload)),
                )
    return {
        "hold_id": hid,
        "tenant_id": tid,
        "scope": clean_scope,
        "placed_by": actor,
        "placed_at": placed_at,
        "affected_cards": visible_cards,
    }


def lift_legal_hold(
    conn,
    *,
    tenant_id: str,
    hold_id: str,
    lifted_by: str,
    reason: str,
    now: datetime | None = None,
) -> dict[str, Any]:
    """Lift an active legal hold and seal `retention.hold_lifted`."""
    tid = _canonical_uuid(tenant_id, "tenant_id")
    hid = _canonical_uuid(hold_id, "hold_id")
    require_visible_single_line(
        reason,
        empty_message="lifting a legal hold requires a non-blank reason",
        field="reason",
    )
    explicit_now = _require_aware_utc(now, "now") if now is not None else None
    _assert_read_committed_attr(conn, action="lift_legal_hold")
    with conn.transaction():
        with conn.cursor() as cur:
            _assert_read_committed_server(cur, action="lift_legal_hold")
            assert_session_tenant(cur, tid)
            actor, actor_op_id = _require_campus_role(
                conn,
                cur,
                tenant_id=tid,
                handle=lifted_by,
                roles=HOLD_OPERATOR_ROLES,
                action="lift a legal hold",
            )
            # Canonical lock order matching `place_legal_hold()` / `sweep_retention()`:
            # take tenant EXCL legal-hold advisory lock BEFORE `legal_holds FOR UPDATE`
            # so staged `hold_placed`/`hold_lifted`/`shredded` causality never inverts.
            cur.execute(
                "SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))",
                (_legal_hold_lock_key(tid),),
            )
            cur.execute(
                "SELECT scope, placed_at, lifted_at, placed_by, two_person_review "
                "FROM spine.legal_holds "
                "WHERE tenant_id = %s AND hold_id = %s::uuid FOR UPDATE",
                (tid, hid),
            )
            row = cur.fetchone()
            if row is None:
                raise LookupError(f"no legal hold {hid!r} in tenant {tid}")
            scope, placed_at, lifted_at = row[0], row[1], row[2]
            hold_placed_by = row[3] if len(row) > 3 else None
            hold_two_person_review = row[4] if len(row) > 4 else None
            # Resolve covered cards BEFORE checking lifted_at / placed_at so
            # W6-3 enforces a flat LookupError with zero state/timestamp oracle.
            # Malformed scopes fail closed to tenant scope (matching
            # `legal_hold_matches`), covering all tenant report cards for both
            # W6-3 and `retention.hold_lifted` staging.
            scope_is_valid = True
            try:
                valid_scope = validate_legal_hold_scope(scope)
            except ValueError:
                scope_is_valid = False
                valid_scope = {"kind": "tenant"}
            try:
                cards = _resolve_scope_cards(cur, tid, valid_scope)
            except LookupError:
                cards = []
            session_gucs = _read_w63_session_gucs(cur)
            hidden_cards = _elevated_implicated_card_ids(
                cur,
                tenant_id=tid,
                card_ids=cards,
                raw_handle=lifted_by,
                actor=actor,
                operator_id=actor_op_id,
                session_gucs=session_gucs,
            )
            visible_cards = [
                cid for cid in cards
                if _canonical_uuid(cid, "card_id") not in hidden_cards
            ]
            # Evaluate broad-hold / malformed-scope authority unconditionally
            # BEFORE branching on `hidden_cards` and BEFORE `lifted_at` /
            # `placed_at` checks so World 0 (`hidden_cards == set()`) and
            # World 1 (`hidden_cards != set()`) are 100% indistinguishable
            # regardless of `visible_cards` count (#3223, #3144):
            #   - Malformed scopes (`not scope_is_valid`, which fail closed to
            #     tenant scope per #2941) are refused with flat `LookupError`
            #     for every non-shield / GUC-spoofed caller in BOTH worlds, and
            #     treated as broad tenant holds (preserving `H_prot` on any
            #     hidden cards) ONLY for an unspoofed designated shield seat.
            #   - Broad holds with zero visible cards require genuine self-lift
            #     identically in both World 0 and World 1.
            if not scope_is_valid and not _caller_is_designated_shield_seat(
                cur,
                tenant_id=tid,
                raw_handle=lifted_by,
                actor=actor,
                operator_id=actor_op_id,
                session_gucs=session_gucs,
            ):
                raise LookupError(f"no legal hold {hid!r} in tenant {tid}")
            is_broad_preserve_scope = (
                (scope_is_valid and valid_scope["kind"] in ("person", "tenant"))
                or not scope_is_valid
            )
            if is_broad_preserve_scope and not visible_cards:
                if not _is_genuine_self_lift(
                    cur,
                    tenant_id=tid,
                    placed_by=hold_placed_by,
                    raw_handle=lifted_by,
                    actor=actor,
                    operator_id=actor_op_id,
                    session_gucs=session_gucs,
                ):
                    raise LookupError(f"no legal hold {hid!r} in tenant {tid}")
            preserve_hidden_cards: list[str] = []
            if hidden_cards:
                if not is_broad_preserve_scope:
                    raise LookupError(f"no legal hold {hid!r} in tenant {tid}")
                preserve_hidden_cards = sorted(hidden_cards)
            if lifted_at is not None:
                raise ValueError(f"legal hold {hid!r} is already lifted")
            orig_placed_at = _require_aware_utc(placed_at, "placed_at")
            at = _post_lock_now_utc(cur, explicit_now)
            if at < orig_placed_at:
                raise ValueError(
                    "legal hold lift timestamp cannot precede placed_at"
                )
            # Zero-spoliation preservation on broad (`person`/`tenant`) hold
            # lifts covering shielded cards (#3115): atomically install an
            # independent protective `WORKER_ACTOR_REF` card hold keyed strictly
            # on `(tenant_id, source_hold_id, card_id)` BEFORE lifting `hold_id`
            # so `sweep_retention()` cannot shred `card_elev` (even when
            # unrelated active `kind='card'` holds exist and are later lifted),
            # while preserving `H_broad`'s original `placed_at` (never the
            # caller's unbounded `at`) and `two_person_review`.
            prot_tpr_json = (
                json.dumps(hold_two_person_review)
                if hold_two_person_review is not None
                else None
            )
            for hc in preserve_hidden_cards:
                prot_hold_id = _protective_hold_id(tid, hid, hc)
                prot_scope = {"kind": "card", "card_id": hc}
                cur.execute(
                    "INSERT INTO spine.legal_holds "
                    "(tenant_id, scope, placed_by, two_person_review, placed_at, hold_id) "
                    "VALUES (%s, %s, %s, %s, %s, %s::uuid) "
                    "ON CONFLICT (hold_id) DO NOTHING "
                    "RETURNING hold_id, placed_at",
                    (
                        tid,
                        json.dumps(prot_scope),
                        WORKER_ACTOR_REF,
                        prot_tpr_json,
                        orig_placed_at,
                        prot_hold_id,
                    ),
                )
                prot_row = cur.fetchone()
                if prot_row is not None:
                    prot_hid = str(prot_row[0])
                    prot_placed_at = _require_aware_utc(prot_row[1], "placed_at")
                    prot_payload = {
                        "hold_id": prot_hid,
                        "preserved_from_hold_id": hid,
                        "scope": _sealed_scope_summary(prot_scope),
                        "reason": "protective_hold_preserved_under_shield",
                        "placed_by": WORKER_ACTOR_REF,
                        "placed_at": prot_placed_at.isoformat(),
                        "_actor": _worker_actor(),
                    }
                    cur.execute(
                        "INSERT INTO spine.event_staging "
                        "(tenant_id, card_id, literal, payload, created_at) "
                        "VALUES (%s, %s::uuid, 'retention.hold_placed', %s, clock_timestamp())",
                        (tid, hc, json.dumps(prot_payload)),
                    )
            cur.execute(
                "UPDATE spine.legal_holds SET lifted_at = %s "
                "WHERE tenant_id = %s AND hold_id = %s::uuid",
                (at, tid, hid),
            )
            payload = {
                "hold_id": hid,
                "scope": _sealed_scope_summary(scope),
                "reason": reason.strip(),
                "lifted_by": actor,
                "lifted_at": at.isoformat(),
                "_actor": _human_actor(actor),
            }
            for cid in visible_cards:
                cur.execute(
                    "INSERT INTO spine.event_staging "
                    "(tenant_id, card_id, literal, payload, created_at) "
                    "VALUES (%s, %s::uuid, 'retention.hold_lifted', %s, clock_timestamp())",
                    (tid, cid, json.dumps(payload)),
                )
    return {
        "hold_id": hid,
        "tenant_id": tid,
        "lifted_by": actor,
        "lifted_at": at,
        "affected_cards": visible_cards,
    }


def pause_retention_clock(
    conn,
    *,
    tenant_id: str,
    clock_id: str,
    cause: str,
    paused_by: str,
    reason: str,
    now: datetime | None = None,
) -> dict[str, Any]:
    """Pause a report retention clock by an authorized seat and seal why."""
    tid = _canonical_uuid(tenant_id, "tenant_id")
    cid = _canonical_uuid(clock_id, "clock_id")
    if type(cause) is not str or cause not in PAUSE_CAUSES:
        raise ValueError(
            f"invalid pause cause (got {type(cause).__name__}); "
            f"expected one of {sorted(PAUSE_CAUSES)}"
        )
    require_visible_single_line(
        reason,
        empty_message="pausing a retention clock requires a non-blank reason",
        field="reason",
    )
    explicit_now = _require_aware_utc(now, "now") if now is not None else None
    _assert_read_committed_attr(conn, action="pause_retention_clock")
    with conn.transaction():
        with conn.cursor() as cur:
            _assert_read_committed_server(cur, action="pause_retention_clock")
            assert_session_tenant(cur, tid)
            actor, actor_op_id = _require_campus_role(
                conn,
                cur,
                tenant_id=tid,
                handle=paused_by,
                roles=HOLD_OPERATOR_ROLES,
                action="pause a retention clock",
            )
            # Read-only lookup of clock -> report -> (card_id, person_ref)
            # first so we acquire locks in the canonical order of
            # `sweep_retention()` / `shred_envelope()` (R2-2, zero AB-BA):
            #   1. slice:{tid}:{card_id} EXCL advisory xact lock
            #   2. spine.dek_registry (all slice classes ORDER BY data_class ASC FOR SHARE)
            #   3. spine.retention_clocks FOR UPDATE
            cur.execute(
                "SELECT subject_ref, data_class, policy_ref, expires_at, state "
                "FROM spine.retention_clocks "
                "WHERE tenant_id = %s AND clock_id = %s::uuid",
                (tid, cid),
            )
            clk_probe = cur.fetchone()
            if clk_probe is None:
                raise LookupError(f"no retention clock {cid!r} in tenant {tid}")
            rep_id = parse_report_subject_ref(clk_probe[0])
            if rep_id is None:
                raise ValueError(f"clock {cid!r} does not reference a report subject")
            cur.execute(
                "SELECT card_id, COALESCE(NULLIF(reporter_ref, ''), 'anonymous') "
                "FROM spine.reports "
                "WHERE tenant_id = %s AND report_id = %s::uuid",
                (tid, rep_id),
            )
            rep_probe = cur.fetchone()
            if rep_probe is None:
                raise LookupError(f"report {rep_id!r} for clock {cid!r} not found")
            card_id, person_ref = str(rep_probe[0]), str(rep_probe[1])

            _lock_slice(cur, tenant_id=tid, person_ref=person_ref, card_id=card_id)
            if _elevated_implicated_card_ids(
                cur,
                tenant_id=tid,
                card_ids=[card_id],
                raw_handle=paused_by,
                actor=actor,
                operator_id=actor_op_id,
            ):
                raise LookupError(f"no retention clock {cid!r} in tenant {tid}")
            cur.execute(
                "SELECT dek_id, shredded_at "
                "FROM spine.dek_registry "
                "WHERE tenant_id = %s "
                "AND (person_ref = %s "
                "     OR (%s = 'anonymous' AND person_ref = '')) "
                "AND card_id = %s::uuid "
                "ORDER BY data_class ASC FOR SHARE",
                (tid, person_ref, person_ref, card_id),
            )
            dek_rows = cur.fetchall()
            if dek_rows and all(sh_at is not None for _, sh_at in dek_rows):
                raise ValueError(f"clock {cid!r} content is already shredded")

            cur.execute(
                "SELECT subject_ref, data_class, policy_ref, expires_at, state "
                "FROM spine.retention_clocks "
                "WHERE tenant_id = %s AND clock_id = %s::uuid FOR UPDATE",
                (tid, cid),
            )
            clk = cur.fetchone()
            if clk is None:
                raise LookupError(f"no retention clock {cid!r} in tenant {tid}")
            subject_ref, _data_class, policy_ref, _expires_at, _state = clk
            at = _post_lock_now_utc(cur, explicit_now)
            cur.execute(
                "INSERT INTO spine.retention_pauses "
                "(tenant_id, clock_id, cause, paused_at) "
                "VALUES (%s, %s::uuid, %s, %s) RETURNING pause_id, paused_at",
                (tid, cid, cause, at),
            )
            pause_id, paused_at = cur.fetchone()
            cur.execute(
                "UPDATE spine.retention_clocks SET state = 'paused' "
                "WHERE tenant_id = %s AND clock_id = %s::uuid",
                (tid, cid),
            )
            payload = {
                "clock_id": cid,
                "pause_id": str(pause_id),
                "subject_ref": subject_ref,
                "policy_ref": policy_ref,
                "cause": cause,
                "reason": reason.strip(),
                "paused_at": paused_at.isoformat(),
                "_actor": _human_actor(actor),
            }
            cur.execute(
                "INSERT INTO spine.event_staging "
                "(tenant_id, card_id, literal, payload, created_at) "
                "VALUES (%s, %s::uuid, 'retention.clock_paused', %s, clock_timestamp())",
                (tid, card_id, json.dumps(payload)),
            )
    return {
        "pause_id": str(pause_id),
        "clock_id": cid,
        "tenant_id": tid,
        "cause": cause,
        "paused_at": paused_at,
        "state": "paused",
    }


def resume_retention_clock(
    conn,
    *,
    tenant_id: str,
    clock_id: str,
    resumed_by: str,
    reason: str,
    pause_id: str | None = None,
    now: datetime | None = None,
) -> dict[str, Any]:
    """Resume a paused report retention clock by an authorized seat and seal why."""
    tid = _canonical_uuid(tenant_id, "tenant_id")
    cid = _canonical_uuid(clock_id, "clock_id")
    target_pid = _canonical_uuid(pause_id, "pause_id") if pause_id is not None else None
    require_visible_single_line(
        reason,
        empty_message="resuming a retention clock requires a non-blank reason",
        field="reason",
    )
    explicit_now = _require_aware_utc(now, "now") if now is not None else None
    _assert_read_committed_attr(conn, action="resume_retention_clock")
    with conn.transaction():
        with conn.cursor() as cur:
            _assert_read_committed_server(cur, action="resume_retention_clock")
            assert_session_tenant(cur, tid)
            actor, actor_op_id = _require_campus_role(
                conn,
                cur,
                tenant_id=tid,
                handle=resumed_by,
                roles=HOLD_OPERATOR_ROLES,
                action="resume a retention clock",
            )
            # Canonical lock order matching `sweep_retention()` / `shred_envelope()`
            # (R2-2, zero AB-BA):
            #   1. slice:{tid}:{card_id} EXCL advisory xact lock
            #   2. spine.dek_registry (all slice classes ORDER BY data_class ASC FOR SHARE)
            #   3. spine.retention_clocks FOR UPDATE
            #   4. spine.retention_pauses FOR UPDATE
            cur.execute(
                "SELECT subject_ref, data_class, policy_ref, expires_at, state "
                "FROM spine.retention_clocks "
                "WHERE tenant_id = %s AND clock_id = %s::uuid",
                (tid, cid),
            )
            clk_probe = cur.fetchone()
            if clk_probe is None:
                raise LookupError(f"no retention clock {cid!r} in tenant {tid}")
            rep_id = parse_report_subject_ref(clk_probe[0])
            if rep_id is None:
                raise ValueError(f"clock {cid!r} does not reference a report subject")
            cur.execute(
                "SELECT card_id, COALESCE(NULLIF(reporter_ref, ''), 'anonymous') "
                "FROM spine.reports "
                "WHERE tenant_id = %s AND report_id = %s::uuid",
                (tid, rep_id),
            )
            rep_probe = cur.fetchone()
            if rep_probe is None:
                raise LookupError(f"report {rep_id!r} for clock {cid!r} not found")
            card_id, person_ref = str(rep_probe[0]), str(rep_probe[1])

            _lock_slice(cur, tenant_id=tid, person_ref=person_ref, card_id=card_id)
            if _elevated_implicated_card_ids(
                cur,
                tenant_id=tid,
                card_ids=[card_id],
                raw_handle=resumed_by,
                actor=actor,
                operator_id=actor_op_id,
            ):
                raise LookupError(f"no retention clock {cid!r} in tenant {tid}")
            cur.execute(
                "SELECT dek_id, shredded_at "
                "FROM spine.dek_registry "
                "WHERE tenant_id = %s "
                "AND (person_ref = %s "
                "     OR (%s = 'anonymous' AND person_ref = '')) "
                "AND card_id = %s::uuid "
                "ORDER BY data_class ASC FOR SHARE",
                (tid, person_ref, person_ref, card_id),
            )
            dek_rows = cur.fetchall()
            if dek_rows and all(sh_at is not None for _, sh_at in dek_rows):
                raise ValueError(f"clock {cid!r} content is already shredded")

            cur.execute(
                "SELECT subject_ref, data_class, policy_ref, expires_at, state "
                "FROM spine.retention_clocks "
                "WHERE tenant_id = %s AND clock_id = %s::uuid FOR UPDATE",
                (tid, cid),
            )
            clk = cur.fetchone()
            if clk is None:
                raise LookupError(f"no retention clock {cid!r} in tenant {tid}")
            subject_ref, _data_class, policy_ref, expires_at, _state = clk
            # Lock ALL pauses for this clock so overlapping completed/open
            # intervals coalesce without double-counting.
            cur.execute(
                "SELECT pause_id, cause, paused_at, resumed_at "
                "FROM spine.retention_pauses "
                "WHERE tenant_id = %s AND clock_id = %s::uuid "
                "ORDER BY paused_at, pause_id FOR UPDATE",
                (tid, cid),
            )
            all_pauses = cur.fetchall()
            completed: list[tuple[datetime, datetime]] = []
            to_resume: list[tuple[str, str, datetime]] = []
            remaining_open = 0
            for pid, cause, paused_at, resumed_at in all_pauses:
                pid_s = str(pid)
                if resumed_at is not None:
                    completed.append((paused_at, resumed_at))
                    continue
                _has_event, is_worker = _pause_event_info(cur, tid, card_id, pid_s)
                if is_worker:
                    if target_pid is not None and pid_s == target_pid:
                        raise ValueError(
                            f"retention pause {pid_s!r} on clock {cid!r} is "
                            "worker-managed and cannot be resumed manually"
                        )
                    remaining_open += 1
                elif target_pid is None or pid_s == target_pid:
                    to_resume.append((pid_s, cause, paused_at))
                else:
                    remaining_open += 1
            if not to_resume:
                raise ValueError(f"no open retention pause to resume on clock {cid!r}")
            at = _post_lock_now_utc(cur, explicit_now)
            for _pid_s, _cause, paused_at in to_resume:
                if at < _require_aware_utc(paused_at, "paused_at"):
                    raise ValueError(
                        "retention clock resume timestamp cannot precede paused_at"
                    )
            resumed_ids = [pid_s for pid_s, _, _ in to_resume]
            for pid_s in resumed_ids:
                cur.execute(
                    "UPDATE spine.retention_pauses SET resumed_at = %s "
                    "WHERE tenant_id = %s AND pause_id = %s::uuid",
                    (at, tid, pid_s),
                )
            delta = _incremental_pause_delta(
                completed, [(paused_at, at) for _, _, paused_at in to_resume]
            )
            new_expires = _add_timedelta_checked(
                _require_aware_utc(expires_at, "expires_at"),
                delta,
                name="retention_clock.expires_at",
            )
            new_state = "paused" if remaining_open > 0 else "running"
            cur.execute(
                "UPDATE spine.retention_clocks SET state = %s, expires_at = %s "
                "WHERE tenant_id = %s AND clock_id = %s::uuid",
                (new_state, new_expires, tid, cid),
            )
            for pid_s, cause, paused_at in to_resume:
                payload = {
                    "clock_id": cid,
                    "pause_id": pid_s,
                    "subject_ref": subject_ref,
                    "policy_ref": policy_ref,
                    "cause": cause,
                    "reason": reason.strip(),
                    "paused_at": paused_at.isoformat(),
                    "resumed_at": at.isoformat(),
                    "effective_expires_at": new_expires.isoformat(),
                    "_actor": _human_actor(actor),
                }
                cur.execute(
                    "INSERT INTO spine.event_staging "
                    "(tenant_id, card_id, literal, payload, created_at) "
                    "VALUES (%s, %s::uuid, 'retention.clock_resumed', %s, clock_timestamp())",
                    (tid, card_id, json.dumps(payload)),
                )
    return {
        "clock_id": cid,
        "resumed_pause_ids": resumed_ids,
        "state": new_state,
        "effective_expires_at": new_expires,
    }


def _pause_event_info(cur, tenant_id: str, card_id: str, pause_id: str) -> tuple[bool, bool]:
    """Return `(event_exists, managed_by_worker)` for `pause_id` on `card_id`.

    Checks BOTH the sealed chain (`spine.events`) AND unfolded staging rows
    (`spine.event_staging WHERE NOT folded`, never folded/quarantined staging
    rows) in ONE single atomic `UNION ALL` SQL statement so a concurrent
    `fold_tenant()` commit under READ COMMITTED can never split the MVCC
    snapshot across two queries and hide a live worker pause. Fails closed
    (`managed_by_worker = False`) unless at least one matching row exists AND
    EVERY matching row across both tables carries authentic `system_job` /
    `WORKER_ACTOR_REF` actor and `managed_by`.
    """
    cur.execute(
        "SELECT actor_type, actor_ref, payload->>'managed_by' "
        "FROM spine.events "
        "WHERE tenant_id = %s AND card_id = %s::uuid "
        "AND literal = 'retention.clock_paused' "
        "AND payload->>'pause_id' = %s "
        "UNION ALL "
        "SELECT payload->'_actor'->>'type', payload->'_actor'->>'ref', "
        "payload->>'managed_by' "
        "FROM spine.event_staging "
        "WHERE tenant_id = %s AND card_id = %s::uuid "
        "AND literal = 'retention.clock_paused' "
        "AND NOT folded "
        "AND payload->>'pause_id' = %s",
        (tenant_id, card_id, pause_id, tenant_id, card_id, pause_id),
    )
    all_rows = cur.fetchall()
    if not all_rows:
        return False, False
    is_worker = all(
        len(r) >= 3
        and r[0] == "system_job"
        and r[1] == WORKER_ACTOR_REF
        and r[2] == WORKER_ACTOR_REF
        for r in all_rows
    )
    return True, is_worker


def _backfill_missing_clocks(
    conn,
    *,
    tenant_id: str,
    errors: list[dict[str, str]] | None = None,
) -> int:
    """Attach `report_content` clocks to unshredded reports missing one.

    Each report is attached in its own independent transaction so a single
    poisoned or contended report (e.g., boundary `received_at` overflowing
    `expires_at`, or a live-connection `DeadlockDetected` / `LockNotAvailable`
    / `QueryCanceled` / `SerializationFailure`) never aborts healthy backfills
    or Phase 2 shredding (#3209). Non-fatal errors on a live connection are
    recorded with zero PII in `errors` when provided; closed connections and
    fatal non-DB world errors (`InterfaceError`, `OSError`, `MemoryError`)
    propagate.
    """
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT policy_ref, retention_seconds "
            "FROM spine.retention_policies "
            "WHERE tenant_id = %s AND data_class = %s "
            "AND superseded_at IS NULL",
            (tenant_id, REPORT_CONTENT_CLASS),
        )
        if cur.fetchone() is None:
            return 0
        cur.execute(
            "SELECT r.report_id, r.received_at, r.provenance->>'time' "
            "FROM spine.reports r "
            "WHERE r.tenant_id = %s "
            "  AND EXISTS ("
            "      SELECT 1 FROM spine.dek_registry d "
            "      WHERE d.tenant_id = r.tenant_id "
            "        AND d.card_id = r.card_id "
            "        AND COALESCE(NULLIF(d.person_ref, ''), 'anonymous') "
            "            = COALESCE(NULLIF(r.reporter_ref, ''), 'anonymous') "
            "        AND d.shredded_at IS NULL"
            "  ) "
            "  AND NOT EXISTS ("
            "      SELECT 1 FROM spine.retention_clocks k "
            "      WHERE k.tenant_id = r.tenant_id "
            "        AND k.data_class = %s "
            "        AND k.subject_ref = 'report:' || r.report_id::text"
            "  ) "
            "ORDER BY r.received_at, r.report_id",
            (tenant_id, REPORT_CONTENT_CLASS),
        )
        missing = cur.fetchall()

    policy_lock_key = _policy_lock_key(tenant_id, REPORT_CONTENT_CLASS)
    attached = 0
    for report_id, received_at, provenance_time in missing:
        rid_s = str(report_id)
        try:
            subject = report_subject_ref(rid_s)
            clock_start = _backfill_clock_start(received_at, provenance_time)
            with conn.transaction():
                with conn.cursor() as cur:
                    assert_session_tenant(cur, tenant_id)
                    # Serialize with concurrent `establish_retention_policy()`
                    # and re-read the currently active schedule inside EACH
                    # transaction so a superseded short policy never leaks
                    # across backfill transactions (#3503).
                    cur.execute(
                        "SELECT pg_advisory_xact_lock_shared(hashtextextended(%s, 0))",
                        (policy_lock_key,),
                    )
                    cur.execute(
                        "SELECT policy_ref, retention_seconds "
                        "FROM spine.retention_policies "
                        "WHERE tenant_id = %s AND data_class = %s "
                        "AND superseded_at IS NULL",
                        (tenant_id, REPORT_CONTENT_CLASS),
                    )
                    pol = cur.fetchone()
                    if pol is None:
                        continue
                    policy_ref, secs = pol[0], int(pol[1])
                    expires_at = _add_timedelta_checked(
                        clock_start,
                        timedelta(seconds=secs),
                        name="retention_clock.expires_at",
                    )
                    cur.execute(
                        "INSERT INTO spine.retention_clocks "
                        "(tenant_id, subject_ref, data_class, policy_ref, expires_at, state) "
                        "VALUES (%s, %s, %s, %s, %s, 'running') "
                        "ON CONFLICT (tenant_id, subject_ref, data_class) "
                        "WHERE data_class = 'report_content' DO NOTHING "
                        "RETURNING clock_id",
                        (tenant_id, subject, REPORT_CONTENT_CLASS, policy_ref, expires_at),
                    )
                    inserted = cur.fetchone() is not None
            if inserted:
                attached += 1
        except Exception as exc:  # noqa: BLE001 — isolate poisoned/contended backfill; zero PII
            if _is_fatal_world_error(conn, exc):
                raise
            if errors is not None:
                errors.append({
                    "report_id": rid_s,
                    "error_type": type(exc).__name__,
                })
    return attached


def _collect_slice_external_holds(
    cur,
    *,
    tenant_id: str,
    card_id: str,
    slice_report_ids: list[str],
    person_ref: str,
    card_base: str,
    card_overlay: str,
) -> tuple[list[str], list[str], list[str]]:
    """Return `(reasons, hold_ids, appeal_ids)` across ALL reports in a slice."""
    reasons: list[str] = []
    hold_ids: list[str] = []
    seen_holds: set[str] = set()
    appeal_ids: list[str] = []

    # 1. Active legal holds across EVERY sibling report in the slice (fail-closed)
    cur.execute(
        "SELECT hold_id, scope FROM spine.legal_holds "
        "WHERE tenant_id = %s AND lifted_at IS NULL "
        "ORDER BY placed_at, hold_id",
        (tenant_id,),
    )
    for hid, scope in cur.fetchall():
        hid_s = str(hid)
        for rid in slice_report_ids:
            matched, detail = legal_hold_matches(
                scope, card_id=card_id, report_id=rid, person_ref=person_ref
            )
            if matched:
                if hid_s not in seen_holds:
                    seen_holds.add(hid_s)
                    hold_ids.append(hid_s)
                reasons.append(f"legal_hold:{detail}")
                break

    # 2. Active/unanswered appeals / contests referencing the card or ANY report
    #    in slice (including `concerns->'emergency'` nested references), enforcing
    #    #696 `appeal_unanswered_sql("a")` (so unsealed, quarantined, or
    #    future-dated `'answered'` appeals still hold) and safely normalizing
    #    hyphenated, 32-hex, `{braced}`, and `urn:uuid:` JSONB UUIDs (#3221).
    card_id_lower = _canonical_uuid(card_id, "card_id")
    report_ids_lower = [_canonical_uuid(rid, "report_id") for rid in slice_report_ids]
    uuid_pat = (
        "^(?:[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"
        "|[0-9a-f]{32}"
        "|\\{[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\\}"
        "|\\{[0-9a-f]{32}\\})$"
    )

    def _safe_jsonb_uuid(raw_expr: str) -> str:
        norm = (
            f"btrim(regexp_replace(btrim({raw_expr}, E' \\t\\r\\n'), "
            f"'^urn:uuid:', ''), E' \\t\\r\\n')"
        )
        return f"(CASE WHEN {norm} ~ '{uuid_pat}' THEN ({norm})::uuid ELSE NULL END)"

    cur.execute(
        "SELECT a.appeal_id FROM spine.appeals a "
        "WHERE a.tenant_id = %s AND " + appeal_unanswered_sql("a") + " "
        "AND (a.card_id = %s::uuid "
        f"     OR {_safe_jsonb_uuid("lower(concerns->>'card_id')")} = %s::uuid "
        f"     OR {_safe_jsonb_uuid("lower(concerns->'emergency'->>'card_id')")} = %s::uuid "
        f"     OR {_safe_jsonb_uuid("lower(concerns->>'report_id')")} = ANY(%s::uuid[]) "
        f"     OR {_safe_jsonb_uuid("lower(concerns->'emergency'->>'report_id')")} = ANY(%s::uuid[])) "
        "ORDER BY a.created_at, a.appeal_id",
        (
            tenant_id,
            card_id_lower,
            card_id_lower,
            card_id_lower,
            report_ids_lower,
            report_ids_lower,
        ),
    )
    for (aid,) in cur.fetchall():
        appeal_ids.append(str(aid))
    if appeal_ids:
        reasons.append("active_appeal")

    # 2b. Queued appeals / waiting alarms in `spine.intake_overflow` across
    #     ANY report on this card via 0155's leakproof indexed
    #     `contested_report_id` column (matching `route/apply.py::_ALARM_WAITS_SQL`
    #     so PostgreSQL uses `intake_overflow_waiting_contested_report` under
    #     `spine_app` FORCE RLS while holding campus door locks).
    cur.execute(
        "SELECT EXISTS ("
        "  SELECT 1 FROM spine.intake_overflow o "
        "  JOIN spine.reports r "
        "    ON r.tenant_id = o.tenant_id "
        "   AND r.report_id = o.contested_report_id "
        "  WHERE o.tenant_id = %s "
        "    AND o.drained_at IS NULL "
        "    AND o.priority = 'tripwire_lexicon' "
        "    AND o.contested_report_id IS NOT NULL "
        "    AND r.card_id = %s::uuid"
        ")",
        (tenant_id, card_id_lower),
    )
    ov_row = cur.fetchone()
    if ov_row is not None and bool(ov_row[0]):
        reasons.append("waiting_alarm")

    # 3. Life-safety hold: active emergency overlay (`engaged` or
    #    `contact_attempted`) must never be shredded by a short clock.
    if card_overlay in ACTIVE_EMERGENCY_OVERLAYS:
        reasons.append("active_emergency_overlay")

    # 4. Active understanding pipeline (`base = 'understanding'`) must never
    #    have report content shredded out from under U-steps (W2).
    if card_base == "understanding":
        reasons.append("active_understanding")

    # 5. Harm-correction reopen (ARCHITECTURE §5.7 W7-1)
    if card_base == "reopened_for_correction":
        reasons.append("harm_correction_reopen")

    # 6. Unconfessed harm-correction (`correction.issued` with non-empty or
    #    unreadable `harmed_recipients`, staged, sealed without a completed
    #    confession, or quarantined), any in-flight confession notice, any open
    #    `restore_reach_tasks` on a confession notice, OR any ended confession
    #    notice whose `confession_told_first` still holds unreached harmed
    #    people (W3, F2, #3503).
    #    Confession lineage matches `notify/correction.py:564-577` and
    #    `worker.py:942-953`: mutable `n.harm_correction`, non-NULL
    #    `n.correction_event_id`, OR immutable `impact_snapshots.harm_correction`.
    q_card_uuid_sql = _safe_jsonb_uuid("lower(q.staging_row->>'card_id')")
    snap_uuid_sql = _safe_jsonb_uuid("lower(ap.artifact->>'snapshot_id')")
    cur.execute(
        (
            "SELECT ("
            "  EXISTS ("
            "    SELECT 1 FROM spine.event_staging s "
            "    WHERE s.tenant_id = %s AND s.card_id = %s::uuid "
            "      AND s.literal = 'correction.issued' AND NOT s.folded "
            "      AND CASE WHEN jsonb_typeof(s.payload->'harmed_recipients') = 'array' "
            "               THEN jsonb_array_length(s.payload->'harmed_recipients') > 0 "
            "               ELSE true END"
            "  ) OR EXISTS ("
            "    SELECT 1 FROM spine.events e "
            "    WHERE e.tenant_id = %s AND e.card_id = %s::uuid "
            "      AND e.literal = 'correction.issued' "
            "      AND CASE WHEN jsonb_typeof(e.payload->'harmed_recipients') = 'array' "
            "               THEN jsonb_array_length(e.payload->'harmed_recipients') > 0 "
            "               ELSE true END "
            "      AND NOT EXISTS ("
            "        SELECT 1 FROM spine.notices n "
            "        JOIN spine.events x "
            "          ON x.tenant_id = e.tenant_id "
            "         AND x.card_id = n.card_id "
            "         AND x.literal IN ('notice.resolved', 'notice.expired') "
            "         AND x.payload->>'notice_id' = n.notice_id::text "
            "        WHERE n.tenant_id = e.tenant_id "
            "          AND n.card_id = e.card_id "
            "          AND n.harm_correction "
            "          AND n.correction_event_id = e.event_id"
            "      )"
            "  ) OR EXISTS ("
            "    SELECT 1 FROM spine.staging_quarantine q "
            "    WHERE q.tenant_id = %s "
            "      AND {q_card_uuid} = %s::uuid "
            "      AND q.staging_row->>'literal' = 'correction.issued' "
            "      AND CASE WHEN jsonb_typeof(q.staging_row->'payload'->'harmed_recipients') = 'array' "
            "               THEN jsonb_array_length(q.staging_row->'payload'->'harmed_recipients') > 0 "
            "               ELSE true END "
            "      AND q.reconciled_at IS NULL"
            "  ) OR EXISTS ("
            "    SELECT 1 FROM spine.notices n "
            "    LEFT JOIN spine.approvals ap "
            "      ON ap.tenant_id = n.tenant_id AND ap.approval_id = n.approval_id "
            "    LEFT JOIN spine.impact_snapshots s "
            "      ON s.tenant_id = n.tenant_id AND s.card_id = n.card_id "
            "     AND s.snapshot_id = {snap_uuid} "
            "    WHERE n.tenant_id = %s AND n.card_id = %s::uuid "
            "      AND (n.harm_correction "
            "           OR n.correction_event_id IS NOT NULL "
            "           OR COALESCE(s.harm_correction, FALSE)) "
            "      AND n.state NOT IN ('withdrawn', 'rejected', 'expired', "
            "                          'dispatch_expired', 'notice_resolved')"
            "  ) OR EXISTS ("
            "    SELECT 1 FROM spine.restore_reach_tasks t "
            "    JOIN spine.notices n "
            "      ON n.tenant_id = t.tenant_id AND n.notice_id = t.notice_id "
            "    LEFT JOIN spine.approvals ap "
            "      ON ap.tenant_id = n.tenant_id AND ap.approval_id = n.approval_id "
            "    LEFT JOIN spine.impact_snapshots s "
            "      ON s.tenant_id = n.tenant_id AND s.card_id = n.card_id "
            "     AND s.snapshot_id = {snap_uuid} "
            "    WHERE t.tenant_id = %s AND n.card_id = %s::uuid "
            "      AND (n.harm_correction "
            "           OR n.correction_event_id IS NOT NULL "
            "           OR COALESCE(s.harm_correction, FALSE)) "
            "      AND t.resolved_at IS NULL"
            "  )"
            ")"
        ).format(q_card_uuid=q_card_uuid_sql, snap_uuid=snap_uuid_sql),
        (
            tenant_id, card_id_lower,
            tenant_id, card_id_lower,
            tenant_id, card_id_lower,
            tenant_id, card_id_lower,
            tenant_id, card_id_lower,
        ),
    )
    hc_row = cur.fetchone()
    if hc_row is not None and bool(hc_row[0]):
        reasons.append("active_harm_correction")
    else:
        cur.execute(
            (
                "SELECT DISTINCT n.notice_id::text "
                "FROM spine.notices n "
                "LEFT JOIN spine.approvals ap "
                "  ON ap.tenant_id = n.tenant_id AND ap.approval_id = n.approval_id "
                "LEFT JOIN spine.impact_snapshots s "
                "  ON s.tenant_id = n.tenant_id AND s.card_id = n.card_id "
                " AND s.snapshot_id = {snap_uuid} "
                "WHERE n.tenant_id = %s AND n.card_id = %s::uuid "
                "  AND (n.harm_correction "
                "       OR n.correction_event_id IS NOT NULL "
                "       OR COALESCE(s.harm_correction, FALSE)) "
                "  AND (n.state IN ('expired', 'dispatch_expired', 'notice_resolved') "
                "       OR EXISTS ("
                "           SELECT 1 FROM spine.events e "
                "           WHERE e.tenant_id = n.tenant_id "
                "             AND e.card_id = n.card_id "
                "             AND e.literal IN ('notice.resolved', 'notice.expired') "
                "             AND e.payload->>'notice_id' = n.notice_id::text"
                "       ))"
            ).format(snap_uuid=snap_uuid_sql),
            (tenant_id, card_id_lower),
        )
        ended_confessions = [str(r[0]) for r in cur.fetchall()]
        if ended_confessions:
            from packages.spine.notify.confession import confession_told_first

            for notice_id in ended_confessions:
                tf = confession_told_first(
                    cur.connection, tenant_id=tenant_id, notice_id=notice_id
                )
                if not tf.get("told_first"):
                    reasons.append("active_harm_correction")
                    break

    return sorted(set(reasons)), hold_ids, appeal_ids


def sweep_retention(
    conn, *, tenant_id: str, now: datetime | None = None
) -> dict[str, Any]:
    """One slice-atomic retention worker pass for `tenant_id` at clock `now`.

    Groups due/paused unshredded clocks by Ruling 48 DEK slice
    `(tenant_id, person_ref, card_id)`. Locks DEKs in canonical `ORDER BY
    data_class ASC` (matching `envelope.shred_envelope`) and sibling clocks in
    `ORDER BY clock_id ASC`, preventing AB-BA deadlocks, sibling-report
    spoliation, and mutual sibling pause deadlocks.
    """
    tid = _canonical_uuid(tenant_id, "tenant_id")
    raw_tid = tenant_id if type(tenant_id) is str else tid
    lock_tids = tuple(dict.fromkeys((tid, tid.upper(), raw_tid)))
    at = _optional_now_utc(now, "now")
    _assert_sweep_connection_contract(conn)

    backfill_errors: list[dict[str, str]] = []
    attached = _backfill_missing_clocks(
        conn, tenant_id=tid, errors=backfill_errors
    )

    # Candidate discovery checks whether ANY DEK in the person×card slice is
    # still live (`d.shredded_at IS NULL`) across ALL data classes (e.g. a
    # surviving `ai_prose` DEK when `report_content` was already shredded — W2).
    try:
        with conn.cursor() as cur:
            assert_session_tenant(cur, tid)
            cur.execute(
                "SELECT DISTINCT r.card_id, "
                "COALESCE(NULLIF(r.reporter_ref, ''), 'anonymous') AS person_ref "
                "FROM spine.retention_clocks k "
                "JOIN spine.reports r "
                "  ON r.tenant_id = k.tenant_id "
                " AND k.subject_ref = 'report:' || r.report_id::text "
                "WHERE k.tenant_id = %s "
                "  AND k.data_class = %s "
                "  AND EXISTS ("
                "      SELECT 1 FROM spine.dek_registry d "
                "      WHERE d.tenant_id = r.tenant_id "
                "        AND d.card_id = r.card_id "
                "        AND COALESCE(NULLIF(d.person_ref, ''), 'anonymous') "
                "            = COALESCE(NULLIF(r.reporter_ref, ''), 'anonymous') "
                "        AND d.shredded_at IS NULL"
                "  ) "
                "  AND ((k.state = 'running' AND k.expires_at <= %s) "
                "       OR k.state = 'paused') "
                "ORDER BY r.card_id, person_ref",
                (tid, REPORT_CONTENT_CLASS, at),
            )
            candidate_slices = [(str(r[0]), str(r[1])) for r in cur.fetchall()]
    except Exception as exc:  # noqa: BLE001 — preserve committed Phase-1 progress (#3209)
        if _is_fatal_world_error(conn, exc):
            raise
        if attached or backfill_errors:
            partial_report = {
                k: v
                for k, v in (
                    ("attached", attached),
                    ("failed_backfills", len(backfill_errors)),
                    ("backfill_errors", backfill_errors),
                )
                if v
            }
            raise RetentionSweepPartial(
                partial_report,
                f"retention candidate discovery failed ({type(exc).__name__})",
            ) from exc
        raise

    shredded = 0
    held = 0
    resumed = 0
    already_shredded = 0
    skipped_locked = 0
    held_details: list[dict[str, Any]] = []
    slice_errors: list[dict[str, str]] = []

    for card_id, person_ref in candidate_slices:
        slice_shredded = 0
        slice_held = 0
        slice_resumed = 0
        slice_held_details: list[dict[str, Any]] = []
        try:
            with conn.transaction():
                with conn.cursor() as cur:
                    assert_session_tenant(cur, tid)

                    # 0. Canonical non-blocking lock acquisition (W1, W2, F1):
                    #    (a) tenant legal-hold shared lock (pairs with place_legal_hold EXCL)
                    #    (b) tenant appeal shared lock across canonical lowercase,
                    #        uppercase, and caller raw UUID spellings (pairs with
                    #        appeal.open_appeal EXCL on raw tenant_id — #854 R3-1)
                    #    (c) tenant member_web shared lock across the same spellings
                    #        (pairs with appeal.submit_appeal / damper EXCL — #854 R3-1)
                    #    (d) slice exclusive lock (pairs with understand.runs.record_step &
                    #        envelope.shred_envelope EXCL)
                    #    (e) spine.cards FOR SHARE SKIP LOCKED (pairs with open_appeal /
                    #        reopen_for_correction / commit_action FOR NO KEY UPDATE)
                    cur.execute(
                        "SELECT pg_try_advisory_xact_lock_shared(hashtextextended(%s, 0))",
                        (_legal_hold_lock_key(tid),),
                    )
                    lh_row = cur.fetchone()
                    if not (lh_row and lh_row[0]):
                        skipped_locked += 1
                        continue

                    appeal_locked = True
                    for lock_tid in lock_tids:
                        cur.execute(
                            "SELECT pg_try_advisory_xact_lock_shared(hashtext(%s))",
                            (f"{lock_tid}:appeal",),
                        )
                        ap_row = cur.fetchone()
                        if not (ap_row and ap_row[0]):
                            appeal_locked = False
                            break
                    if not appeal_locked:
                        skipped_locked += 1
                        continue

                    member_web_locked = True
                    for lock_tid in lock_tids:
                        cur.execute(
                            "SELECT pg_try_advisory_xact_lock_shared(hashtext(%s))",
                            (f"{lock_tid}:member_web",),
                        )
                        web_row = cur.fetchone()
                        if not (web_row and web_row[0]):
                            member_web_locked = False
                            break
                    if not member_web_locked:
                        skipped_locked += 1
                        continue

                    cur.execute(
                        "SELECT pg_try_advisory_xact_lock(hashtextextended(%s, 0))",
                        (_slice_lock_key(tid, person_ref, card_id),),
                    )
                    sl_row = cur.fetchone()
                    if not (sl_row and sl_row[0]):
                        skipped_locked += 1
                        continue

                    cur.execute(
                        "SELECT base, overlay FROM spine.cards "
                        "WHERE tenant_id = %s AND card_id = %s::uuid "
                        "FOR SHARE SKIP LOCKED",
                        (tid, card_id),
                    )
                    if cur.fetchone() is None:
                        skipped_locked += 1
                        continue

                    # 1. Lock ALL slice DEKs in canonical `ORDER BY data_class ASC`
                    #    (exact same lock order as `envelope.shred_envelope`).
                    cur.execute(
                        "SELECT dek_id FROM spine.dek_registry "
                        "WHERE tenant_id = %s "
                        "AND (person_ref = %s "
                        "     OR (%s = 'anonymous' AND person_ref = '')) "
                        "AND card_id = %s::uuid "
                        "ORDER BY data_class ASC",
                        (tid, person_ref, person_ref, card_id),
                    )
                    expected_dek_ids = [str(r[0]) for r in cur.fetchall()]
                    if not expected_dek_ids:
                        continue

                    cur.execute(
                        "SELECT dek_id, data_class, shredded_at "
                        "FROM spine.dek_registry "
                        "WHERE tenant_id = %s "
                        "AND (person_ref = %s "
                        "     OR (%s = 'anonymous' AND person_ref = '')) "
                        "AND card_id = %s::uuid "
                        "ORDER BY data_class ASC "
                        "FOR UPDATE SKIP LOCKED",
                        (tid, person_ref, person_ref, card_id),
                    )
                    deks = cur.fetchall()
                    if len(deks) < len(expected_dek_ids):
                        skipped_locked += 1
                        continue
                    if all(sh_at is not None for _, _, sh_at in deks):
                        already_shredded += 1
                        continue
                    report_dek_id = next(
                        (str(d_id) for d_id, d_cls, _ in deks if d_cls == REPORT_CONTENT_CLASS),
                        None,
                    )
                    if report_dek_id is None:
                        report_dek_id = next(
                            (str(d_id) for d_id, _, sh_at in deks if sh_at is None),
                            None,
                        )
                    if report_dek_id is None:
                        continue

                    # 2. Load ALL reports + locked card state `(base, overlay)` in slice.
                    cur.execute(
                        "SELECT r.report_id, r.content_text, c.base, c.overlay "
                        "FROM spine.reports r "
                        "JOIN spine.cards c "
                        "  ON c.tenant_id = r.tenant_id AND c.card_id = r.card_id "
                        "WHERE r.tenant_id = %s AND r.card_id = %s::uuid "
                        "  AND COALESCE(NULLIF(r.reporter_ref, ''), 'anonymous') = %s "
                        "ORDER BY r.report_id ASC",
                        (tid, card_id, person_ref),
                    )
                    slice_reports = cur.fetchall()
                    if not slice_reports:
                        continue
                    slice_report_ids = [_canonical_uuid(r[0], "report_id") for r in slice_reports]
                    non_empty_report_ids = {
                        _canonical_uuid(r[0], "report_id") for r in slice_reports if r[1]
                    }
                    card_base = slice_reports[0][2]
                    card_overlay = slice_reports[0][3]
                    subject_refs = [report_subject_ref(rid) for rid in slice_report_ids]

                    # 3. Lock ALL sibling clocks in deterministic `ORDER BY clock_id ASC`.
                    cur.execute(
                        "SELECT clock_id FROM spine.retention_clocks "
                        "WHERE tenant_id = %s AND data_class = %s "
                        "AND subject_ref = ANY(%s) "
                        "ORDER BY clock_id ASC",
                        (tid, REPORT_CONTENT_CLASS, subject_refs),
                    )
                    expected_clock_ids = [str(r[0]) for r in cur.fetchall()]
                    if not expected_clock_ids:
                        continue

                    cur.execute(
                        "SELECT clock_id, subject_ref, data_class, policy_ref, "
                        "expires_at, state "
                        "FROM spine.retention_clocks "
                        "WHERE tenant_id = %s AND data_class = %s "
                        "AND subject_ref = ANY(%s) "
                        "ORDER BY clock_id ASC "
                        "FOR UPDATE SKIP LOCKED",
                        (tid, REPORT_CONTENT_CLASS, subject_refs),
                    )
                    locked_rows = cur.fetchall()
                    if len(locked_rows) < len(expected_clock_ids):
                        skipped_locked += 1
                        continue

                    # 4. Inspect ALL pauses (completed + open) per clock under lock.
                    clock_states: list[dict[str, Any]] = []
                    clocked_report_ids: set[str] = set()
                    for cid_raw, sub_ref, d_cls, pol_ref, exp_at, st in locked_rows:
                        cid_s = str(cid_raw)
                        rid_s = parse_report_subject_ref(sub_ref)
                        if rid_s is None:
                            continue
                        clocked_report_ids.add(rid_s)
                        # Non-blocking fail-closed lock (#3209): NOWAIT never
                        # blocks on a contended pause row AND never skips a
                        # locked legal-hold/manual pause row into shredding.
                        cur.execute(
                            "SELECT pause_id, cause, paused_at, resumed_at "
                            "FROM spine.retention_pauses "
                            "WHERE tenant_id = %s AND clock_id = %s::uuid "
                            "ORDER BY paused_at, pause_id FOR UPDATE NOWAIT",
                            (tid, cid_s),
                        )
                        all_pauses = cur.fetchall()
                        completed_pauses: list[tuple[datetime, datetime]] = []
                        worker_pauses: list[tuple[str, str, datetime]] = []
                        manual_pauses: list[tuple[str, str, datetime, bool]] = []
                        for pid, cause, paused_at, resumed_at in all_pauses:
                            if resumed_at is not None:
                                completed_pauses.append((paused_at, resumed_at))
                                continue
                            pid_s = str(pid)
                            has_event, is_worker = _pause_event_info(
                                cur, tid, card_id, pid_s
                            )
                            if is_worker:
                                worker_pauses.append((pid_s, cause, paused_at))
                            else:
                                manual_pauses.append((pid_s, cause, paused_at, has_event))

                        delta_if_resumed = (
                            _incremental_pause_delta(
                                completed_pauses,
                                [(p_at, at) for _, _, p_at in worker_pauses],
                            )
                            if worker_pauses
                            else timedelta(0)
                        )
                        projected_exp = _add_timedelta_checked(
                            _require_aware_utc(exp_at, "expires_at"),
                            delta_if_resumed,
                            name="retention_clock.projected_expires_at",
                        )
                        state_only_paused = (
                            st == "paused" and not worker_pauses and not manual_pauses
                        )
                        future_worker_pause = any(
                            _require_aware_utc(p_at, "paused_at") > at
                            for _, _, p_at in worker_pauses
                        )
                        clock_states.append({
                            "clock_id": cid_s,
                            "report_id": rid_s,
                            "subject_ref": sub_ref,
                            "data_class": d_cls,
                            "policy_ref": pol_ref,
                            "expires_at": exp_at,
                            "state": st,
                            "completed_pauses": completed_pauses,
                            "worker_pauses": worker_pauses,
                            "manual_pauses": manual_pauses,
                            "state_only_paused": state_only_paused,
                            "future_worker_pause": future_worker_pause,
                            "projected_expires_at": projected_exp,
                        })

                    if not clock_states:
                        continue

                    # 5. Evaluate ALL external holds across EVERY report in the slice
                    #    under our canonical locks in READ COMMITTED.
                    ext_reasons, hold_ids, appeal_ids = _collect_slice_external_holds(
                        cur,
                        tenant_id=tid,
                        card_id=card_id,
                        slice_report_ids=slice_report_ids,
                        person_ref=person_ref,
                        card_base=card_base,
                        card_overlay=card_overlay,
                    )

                    unclocked_sibling = bool(non_empty_report_ids - clocked_report_ids)
                    any_manual_pause = any(
                        cs["manual_pauses"] or cs["state_only_paused"]
                        for cs in clock_states
                    )
                    any_not_yet_due = any(
                        cs["projected_expires_at"] > at for cs in clock_states
                    )
                    any_future_worker_pause = any(
                        cs["future_worker_pause"] for cs in clock_states
                    )

                    # 6. Branch A: ANY hold, manual pause, unclocked sibling,
                    #    not-yet-due sibling, or future worker pause (`paused_at > now`)
                    #    blocks shredding the shared slice.
                    if (
                        ext_reasons
                        or any_manual_pause
                        or unclocked_sibling
                        or any_not_yet_due
                        or any_future_worker_pause
                    ):
                        slice_block_reasons = list(ext_reasons)
                        if unclocked_sibling or any_not_yet_due:
                            slice_block_reasons.append("sibling_slice_report_not_due")
                        if any_manual_pause:
                            slice_block_reasons.append("sibling_slice_report_paused")
                        if any_future_worker_pause:
                            slice_block_reasons.append("worker_pause_after_clock_now")

                        for cs in clock_states:
                            cid_s = cs["clock_id"]
                            rid_s = cs["report_id"]
                            if cs["manual_pauses"]:
                                if cs["state"] != "paused":
                                    cur.execute(
                                        "UPDATE spine.retention_clocks SET state = 'paused' "
                                        "WHERE tenant_id = %s AND clock_id = %s::uuid",
                                        (tid, cid_s),
                                    )
                                p_reasons = list(ext_reasons)
                                for pid_s, cause, paused_at, has_event in cs["manual_pauses"]:
                                    p_reasons.append(f"retention_pause:{cause}")
                                    if not has_event:
                                        payload = {
                                            "clock_id": cid_s,
                                            "pause_id": pid_s,
                                            "subject_ref": cs["subject_ref"],
                                            "policy_ref": cs["policy_ref"],
                                            "cause": cause,
                                            "reasons": sorted(set(p_reasons)),
                                            "paused_at": paused_at.isoformat(),
                                            "_actor": _worker_actor(),
                                        }
                                        cur.execute(
                                            "INSERT INTO spine.event_staging "
                                            "(tenant_id, card_id, literal, payload, created_at) "
                                            "VALUES (%s, %s::uuid, 'retention.clock_paused', %s, clock_timestamp())",
                                            (tid, card_id, json.dumps(payload)),
                                        )
                                slice_held += 1
                                slice_held_details.append({
                                    "clock_id": cid_s,
                                    "report_id": rid_s,
                                    "card_id": card_id,
                                    "reasons": sorted(set(p_reasons)),
                                })
                            elif cs["state_only_paused"]:
                                slice_held += 1
                                slice_held_details.append({
                                    "clock_id": cid_s,
                                    "report_id": rid_s,
                                    "card_id": card_id,
                                    "reasons": ["clock_state_paused"],
                                })
                            elif (
                                cs["worker_pauses"]
                                and not ext_reasons
                                and not any_manual_pause
                                and not unclocked_sibling
                                and not any_future_worker_pause
                                and cs["projected_expires_at"] > at
                            ):
                                # External holds cleared and this clock still has
                                # remaining time after resume -> resume to running
                                # without shredding.
                                new_exp = cs["projected_expires_at"]
                                for pid_s, _cause, _paused_at in cs["worker_pauses"]:
                                    cur.execute(
                                        "UPDATE spine.retention_pauses SET resumed_at = %s "
                                        "WHERE tenant_id = %s AND pause_id = %s::uuid",
                                        (at, tid, pid_s),
                                    )
                                cur.execute(
                                    "UPDATE spine.retention_clocks "
                                    "SET state = 'running', expires_at = %s "
                                    "WHERE tenant_id = %s AND clock_id = %s::uuid",
                                    (new_exp, tid, cid_s),
                                )
                                for pid_s, cause, paused_at in cs["worker_pauses"]:
                                    payload = {
                                        "clock_id": cid_s,
                                        "pause_id": pid_s,
                                        "subject_ref": cs["subject_ref"],
                                        "policy_ref": cs["policy_ref"],
                                        "cause": cause,
                                        "reason": "holds_cleared",
                                        "managed_by": WORKER_ACTOR_REF,
                                        "paused_at": paused_at.isoformat(),
                                        "resumed_at": at.isoformat(),
                                        "effective_expires_at": new_exp.isoformat(),
                                        "_actor": _worker_actor(),
                                    }
                                    cur.execute(
                                        "INSERT INTO spine.event_staging "
                                        "(tenant_id, card_id, literal, payload, created_at) "
                                        "VALUES (%s, %s::uuid, 'retention.clock_resumed', %s, clock_timestamp())",
                                        (tid, card_id, json.dumps(payload)),
                                    )
                                slice_resumed += 1
                            elif (
                                cs["worker_pauses"]
                                or (cs["state"] == "running" and cs["expires_at"] <= at)
                            ):
                                reasons_for_clk = sorted(set(slice_block_reasons))
                                if not cs["worker_pauses"]:
                                    cause = (
                                        "discovery"
                                        if set(reasons_for_clk) <= {
                                            "harm_correction_reopen",
                                            "active_harm_correction",
                                        }
                                        else "hold"
                                    )
                                    cur.execute(
                                        "INSERT INTO spine.retention_pauses "
                                        "(tenant_id, clock_id, cause, paused_at) "
                                        "VALUES (%s, %s::uuid, %s, %s) RETURNING pause_id",
                                        (tid, cid_s, cause, at),
                                    )
                                    pid_s = str(cur.fetchone()[0])
                                    cur.execute(
                                        "UPDATE spine.retention_clocks SET state = 'paused' "
                                        "WHERE tenant_id = %s AND clock_id = %s::uuid",
                                        (tid, cid_s),
                                    )
                                    payload = {
                                        "clock_id": cid_s,
                                        "pause_id": pid_s,
                                        "subject_ref": cs["subject_ref"],
                                        "policy_ref": cs["policy_ref"],
                                        "cause": cause,
                                        "reasons": reasons_for_clk,
                                        "hold_ids": hold_ids,
                                        "appeal_ids": appeal_ids,
                                        "managed_by": WORKER_ACTOR_REF,
                                        "paused_at": at.isoformat(),
                                        "_actor": _worker_actor(),
                                    }
                                    cur.execute(
                                        "INSERT INTO spine.event_staging "
                                        "(tenant_id, card_id, literal, payload, created_at) "
                                        "VALUES (%s, %s::uuid, 'retention.clock_paused', %s, clock_timestamp())",
                                        (tid, card_id, json.dumps(payload)),
                                    )
                                slice_held += 1
                                slice_held_details.append({
                                    "clock_id": cid_s,
                                    "report_id": rid_s,
                                    "card_id": card_id,
                                    "reasons": reasons_for_clk,
                                })
                    else:
                        # 7. Branch B: EVERY clock in the slice has zero remaining
                        #    holds/manual pauses and merged effective expiry <= `at`.
                        #    Resume all worker-paused clocks in the slice together,
                        #    shred the shared DEK ONCE, and seal `retention.shredded`
                        #    for each clock atomically in the same transaction.
                        for cs in clock_states:
                            if not cs["worker_pauses"]:
                                continue
                            cid_s = cs["clock_id"]
                            new_exp = cs["projected_expires_at"]
                            for pid_s, _cause, _paused_at in cs["worker_pauses"]:
                                cur.execute(
                                    "UPDATE spine.retention_pauses SET resumed_at = %s "
                                    "WHERE tenant_id = %s AND pause_id = %s::uuid",
                                    (at, tid, pid_s),
                                )
                            cur.execute(
                                "UPDATE spine.retention_clocks "
                                "SET state = 'running', expires_at = %s "
                                "WHERE tenant_id = %s AND clock_id = %s::uuid",
                                (new_exp, tid, cid_s),
                            )
                            for pid_s, cause, paused_at in cs["worker_pauses"]:
                                payload = {
                                    "clock_id": cid_s,
                                    "pause_id": pid_s,
                                    "subject_ref": cs["subject_ref"],
                                    "policy_ref": cs["policy_ref"],
                                    "cause": cause,
                                    "reason": "holds_cleared",
                                    "managed_by": WORKER_ACTOR_REF,
                                    "paused_at": paused_at.isoformat(),
                                    "resumed_at": at.isoformat(),
                                    "effective_expires_at": new_exp.isoformat(),
                                    "_actor": _worker_actor(),
                                }
                                cur.execute(
                                    "INSERT INTO spine.event_staging "
                                    "(tenant_id, card_id, literal, payload, created_at) "
                                    "VALUES (%s, %s::uuid, 'retention.clock_resumed', %s, clock_timestamp())",
                                    (tid, card_id, json.dumps(payload)),
                                )
                            cs["expires_at"] = new_exp
                            cs["state"] = "running"
                            slice_resumed += 1

                        shred_envelope(conn, tenant_id=tid, dek_id=report_dek_id)
                        for cs in clock_states:
                            shred_payload = {
                                "clock": {
                                    "clock_id": cs["clock_id"],
                                    "subject_ref": cs["subject_ref"],
                                    "data_class": cs["data_class"],
                                    "effective_expires_at": cs["expires_at"].isoformat(),
                                    "shredded_at": at.isoformat(),
                                },
                                "policy": cs["policy_ref"],
                                "dek_ref": report_dek_id,
                                "_actor": _worker_actor(),
                            }
                            cur.execute(
                                "INSERT INTO spine.event_staging "
                                "(tenant_id, card_id, literal, payload, created_at) "
                                "VALUES (%s, %s::uuid, 'retention.shredded', %s, clock_timestamp())",
                                (tid, card_id, json.dumps(shred_payload)),
                            )
                            slice_shredded += 1
            # Commit buffered per-slice counters ONLY AFTER `conn.transaction()`
            # committed cleanly (F5).
            shredded += slice_shredded
            held += slice_held
            resumed += slice_resumed
            held_details.extend(slice_held_details)
        except Exception as exc:  # noqa: BLE001 — isolate poisoned/contended slice; zero PII (#3209)
            if _is_fatal_world_error(conn, exc):
                raise
            slice_errors.append({
                "card_id": card_id,
                "error_type": type(exc).__name__,
            })

    report = {
        k: v
        for k, v in (
            ("attached", attached),
            ("shredded", shredded),
            ("held", held),
            ("resumed", resumed),
            ("already_shredded", already_shredded),
            ("skipped_locked", skipped_locked),
            ("held_details", held_details),
            ("failed_backfills", len(backfill_errors)),
            ("backfill_errors", backfill_errors),
            ("failed_slices", len(slice_errors)),
            ("slice_errors", slice_errors),
        )
        if v
    }
    if backfill_errors or slice_errors:
        parts: list[str] = []
        if backfill_errors:
            bf_types = sorted({e["error_type"] for e in backfill_errors})
            parts.append(
                f"{len(backfill_errors)} retention backfill(s) failed "
                f"({', '.join(bf_types)})"
            )
        if slice_errors:
            sl_types = sorted({e["error_type"] for e in slice_errors})
            parts.append(
                f"{len(slice_errors)} retention slice(s) failed "
                f"({', '.join(sl_types)})"
            )
        raise RetentionSweepPartial(report, "; ".join(parts))
    return report
