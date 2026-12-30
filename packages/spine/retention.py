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
import hashlib
import hmac
import json
import re
from typing import Any, Sequence
import uuid

import psycopg

from packages.spine import dual_control
from packages.spine.console.ledger import (
    _canonical_seat_ref_parts,
    _handle_matches_operator,
    _is_stripped_seat_char,
)
from packages.spine.escalation import appeal_unanswered_sql
from packages.spine.intake.damper import WORLD
from packages.spine.reasons import (
    has_visible_character,
    require_visible_single_line,
)
from packages.spine.roles import (
    holds as holds_role,
    is_canonical_operator_handle,
)
from packages.spine.store.envelope import (
    _lock_slice,
    _set_aside_appeal_covers,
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
_HEX64_RE = re.compile(r"\A[0-9a-fA-F]{64}\Z")

#: Two-human dual-control proposal constants (issue #3743, Founder Ruling B3).
POLICY_PROPOSAL_COMMITMENT_DOMAIN = "libration.retention_policy_proposal.v1"
MIN_PROPOSAL_TTL_SECONDS = 60
MAX_PROPOSAL_TTL_SECONDS = 86400
DEFAULT_PROPOSAL_TTL_SECONDS = 86400
MAX_REASON_LENGTH = 2000
#: One look at the console's retention screen. The access record of a look names every
#: report and card it showed and holds 4,096 values at most (`access._MAX_JSON_NODES`).
CLOCK_PAGE_SIZE = 100
_CLOCK_CURSOR_RE = re.compile(
    r"\A([0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}\.[0-9]{6})Z_"
    r"([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})\Z"
)
#: Card-free event literal admitted under 0136's `card_scope` (`card_id IS NULL
#: AND payload ? 'scope'`), matching `packages/spine/dual_control.py`.
POLICY_PROPOSAL_EVENT_LITERAL = "access.holder_registered"
POLICY_PROPOSAL_EVENT_SCOPE = "retention_policy_dual_control"


class RetentionConflictError(ValueError):
    """State conflict on a retention policy proposal, hold, or clock (HTTP 409)."""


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
    """Return True iff `exc` signals a closed/broken DB connection or a fatal
    non-DB environment error (`InterfaceError`, `OSError`, `MemoryError`).

    Matches `worker.py`'s organ contract (#3209): in psycopg 3, live-connection
    transient errors (`DeadlockDetected`, `LockNotAvailable`, `QueryCanceled`,
    `SerializationFailure`) subclass `OperationalError` and therefore match
    `damper.WORLD` even when `conn.closed` is False; isolating them on a live
    connection prevents one contended/poisoned row or slice from aborting
    remaining backfills or Phase-2 shredding.
    """
    if getattr(conn, "closed", False) is True or getattr(conn, "broken", False) is True:
        return True
    return isinstance(exc, (psycopg.InterfaceError, OSError, MemoryError))


def _assert_read_committed_attr(conn, *, action: str) -> None:
    """Reject non-READ COMMITTED psycopg isolation_level before issuing SQL (#854 F3)."""
    import psycopg

    if getattr(conn, "isolation_level", None) not in (
        None,
        psycopg.IsolationLevel.READ_COMMITTED,
    ):
        raise ValueError(
            f"{action} requires READ COMMITTED isolation "
            f"(got isolation_level={conn.isolation_level!r})"
        )


def _assert_read_committed_server(cur, *, action: str) -> None:
    """Verify live server-side `SHOW transaction_isolation == 'read committed'` (#854 F3)."""
    cur.execute("SHOW transaction_isolation")
    row = cur.fetchone()
    level = row[0] if row is not None else None
    if level != "read committed":
        raise ValueError(
            f"{action} requires READ COMMITTED isolation "
            f"(got transaction_isolation={level!r})"
        )


def _assert_sweep_connection_contract(conn) -> None:
    """Enforce autocommit + IDLE + READ COMMITTED at entry to `sweep_retention` (#854 F3).

    Mirrors `notify/dispatch.py::_assert_connection_contract` and
    `triage/handoff.py`: without autocommit + IDLE, per-slice
    `conn.transaction()` degrades to savepoints inside an implicit/caller
    transaction (leaking advisory locks across slices and leaving writes
    uncommitted); under REPEATABLE READ / SERIALIZABLE, pre-lock snapshots
    hide concurrent holds, appeals, and reopens.
    """
    import psycopg

    _assert_read_committed_attr(conn, action="sweep_retention")
    status = conn.info.transaction_status
    if not conn.autocommit or status != psycopg.pq.TransactionStatus.IDLE:
        raise ValueError(
            "sweep_retention requires an autocommit connection with no "
            f"transaction open (autocommit={conn.autocommit}, "
            f"status={status!r})"
        )
    with conn.cursor() as cur:
        _assert_read_committed_server(cur, action="sweep_retention")


def _legal_hold_lock_key(tenant_id: str) -> str:
    """Canonical UUID-normalized advisory-lock key for tenant legal holds."""
    return f"retention:legal_hold:{_canonical_uuid(tenant_id, 'tenant_id')}"


def _policy_lock_key(tenant_id: str, data_class: str) -> str:
    """Canonical advisory-lock key for per-(tenant, data_class) policy updates (#3225)."""
    return f"retention:policy:{_canonical_uuid(tenant_id, 'tenant_id')}:{data_class}"


def _policy_proposal_lock_key(tenant_id: str, proposal_id: str) -> str:
    """Canonical advisory-lock key for per-proposal dual-control transitions (#3743)."""
    return (
        f"retention:policy_proposal:{_canonical_uuid(tenant_id, 'tenant_id')}:"
        f"{_canonical_uuid(proposal_id, 'proposal_id')}"
    )


def _validate_proposal_ttl(ttl_seconds: Any) -> int:
    if isinstance(ttl_seconds, bool) or not isinstance(ttl_seconds, int):
        raise ValueError(
            f"ttl_seconds must be an integer number of seconds, got {ttl_seconds!r}"
        )
    if not (MIN_PROPOSAL_TTL_SECONDS <= ttl_seconds <= MAX_PROPOSAL_TTL_SECONDS):
        raise ValueError(
            f"ttl_seconds must be between {MIN_PROPOSAL_TTL_SECONDS} and "
            f"{MAX_PROPOSAL_TTL_SECONDS}, got {ttl_seconds}"
        )
    return ttl_seconds


def _validate_proposal_reason(reason: Any, *, action: str) -> str:
    require_visible_single_line(
        reason,
        empty_message=f"{action} requires a non-blank single-line reason",
        field="reason",
    )
    dual_control.validate_visible_reason(
        reason, field_name="reason", max_length=MAX_REASON_LENGTH
    )
    return reason.strip()


def _validate_commitment_hex(expected_commitment: Any) -> bytes:
    if type(expected_commitment) is not str or not _HEX64_RE.fullmatch(
        expected_commitment
    ):
        raise ValueError(
            "expected_commitment must be a 64-character hexadecimal SHA-256 digest"
        )
    return bytes.fromhex(expected_commitment)


def compute_policy_proposal_commitment(
    *,
    tenant_id: str,
    data_class: str,
    policy_ref: str,
    retention_seconds: int,
) -> bytes:
    """Deterministic length-prefixed SHA-256 commitment over a retention policy proposal."""
    tid = _canonical_uuid(tenant_id, "tenant_id")
    cls = _validate_data_class(data_class)
    ref = _validate_policy_ref(policy_ref)
    secs = _validate_retention_seconds(retention_seconds)
    digest = hashlib.sha256()
    for part in (
        POLICY_PROPOSAL_COMMITMENT_DOMAIN,
        tid,
        cls,
        ref,
        str(secs),
    ):
        raw = part.encode("utf-8")
        digest.update(f"{len(raw)}:".encode("ascii"))
        digest.update(raw)
        digest.update(b"\n")
    return digest.digest()


def _stage_policy_proposal_event(
    cur,
    *,
    tenant_id: str,
    act: str,
    proposal_id: str,
    data_class: str,
    policy_ref: str,
    retention_seconds: int,
    actor: str,
    reason: str,
    at: datetime,
    extra: dict[str, Any] | None = None,
) -> None:
    """Stage a card-free proof-chain event for a retention policy dual-control act."""
    payload: dict[str, Any] = {
        "scope": POLICY_PROPOSAL_EVENT_SCOPE,
        "act": act,
        "proposal_id": proposal_id,
        "data_class": data_class,
        "policy_ref": policy_ref,
        "retention_seconds": retention_seconds,
        "reason": reason,
        "at": at.isoformat(),
        "_actor": _human_actor(actor),
    }
    if extra:
        payload.update(extra)
    cur.execute(
        "INSERT INTO spine.event_staging "
        "(tenant_id, card_id, literal, payload, created_at) "
        "VALUES (%s, NULL, %s, %s, clock_timestamp())",
        (tenant_id, POLICY_PROPOSAL_EVENT_LITERAL, json.dumps(payload)),
    )


_PROPOSAL_SELECT_COLUMNS = (
    "proposal_id, tenant_id, data_class, policy_ref, retention_seconds, "
    "action_commitment, state, proposed_by, proposed_operator_id, "
    "proposal_reason, proposed_at, ttl_seconds, expires_at, "
    "co_signed_by, co_signed_operator_id, co_sign_reason, co_signed_at, "
    "decided_by, decided_operator_id, decision_reason, decided_at, "
    "resulting_policy_id"
)


def _row_to_policy_proposal(row: Sequence[Any]) -> dict[str, Any]:
    raw_comm = row[5]
    comm_bytes = bytes(raw_comm) if isinstance(raw_comm, (bytes, bytearray, memoryview)) else bytes.fromhex(str(raw_comm))
    return {
        "proposal_id": str(row[0]),
        "tenant_id": str(row[1]),
        "data_class": str(row[2]),
        "policy_ref": str(row[3]),
        "retention_seconds": int(row[4]),
        "action_commitment": comm_bytes.hex(),
        "_action_commitment_bytes": comm_bytes,
        "state": str(row[6]),
        "proposed_by": str(row[7]),
        "proposed_operator_id": str(row[8]),
        "proposal_reason": str(row[9]),
        "proposed_at": row[10],
        "ttl_seconds": int(row[11]),
        "expires_at": row[12],
        "co_signed_by": row[13],
        "co_signed_operator_id": str(row[14]) if row[14] is not None else None,
        "co_sign_reason": row[15],
        "co_signed_at": row[16],
        "decided_by": row[17],
        "decided_operator_id": str(row[18]) if row[18] is not None else None,
        "decision_reason": row[19],
        "decided_at": row[20],
        "resulting_policy_id": str(row[21]) if row[21] is not None else None,
    }


def _public_policy_proposal(prop: dict[str, Any]) -> dict[str, Any]:
    return {
        "proposal_id": prop["proposal_id"],
        "tenant_id": prop["tenant_id"],
        "data_class": prop["data_class"],
        "policy_ref": prop["policy_ref"],
        "retention_seconds": prop["retention_seconds"],
        "action_commitment": prop["action_commitment"],
        "state": prop["state"],
        "proposed_by": prop["proposed_by"],
        "proposal_reason": prop["proposal_reason"],
        "proposed_at": prop["proposed_at"],
        "ttl_seconds": prop["ttl_seconds"],
        "expires_at": prop["expires_at"],
        "co_signed_by": prop["co_signed_by"],
        "co_sign_reason": prop["co_sign_reason"],
        "co_signed_at": prop["co_signed_at"],
        "decided_by": prop["decided_by"],
        "decision_reason": prop["decision_reason"],
        "decided_at": prop["decided_at"],
        "resulting_policy_id": prop["resulting_policy_id"],
    }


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


def _canonical_uuid(value: Any, label: str) -> str:
    if not isinstance(value, (str, uuid.UUID)):
        raise ValueError(f"{label} must be a valid UUID, got {value!r}")
    raw = str(value).strip()
    try:
        return str(uuid.UUID(raw))
    except (ValueError, AttributeError, TypeError) as exc:
        raise ValueError(f"{label} must be a valid UUID, got {value!r}") from exc


def _require_aware_utc(dt: Any, name: str) -> datetime:
    if not isinstance(dt, datetime) or dt.utcoffset() is None:
        raise ValueError(f"{name} must be a timezone-aware datetime")
    try:
        return dt.astimezone(timezone.utc)
    except OverflowError as exc:
        raise ValueError(f"{name} exceeds UTC datetime bounds") from exc


def _optional_now_utc(now: datetime | None, name: str = "now") -> datetime:
    if now is None:
        return datetime.now(timezone.utc)
    return _require_aware_utc(now, name)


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
    if not isinstance(policy_ref, str) or not _POLICY_REF_RE.fullmatch(policy_ref):
        raise ValueError(
            "policy_ref must be 1..128 printable ASCII non-whitespace "
            f"characters, got {policy_ref!r}"
        )
    return policy_ref


def _validate_retention_seconds(retention_seconds: Any) -> int:
    if isinstance(retention_seconds, bool) or not isinstance(retention_seconds, int):
        raise ValueError(
            "retention_seconds must be an integer number of seconds, "
            f"got {retention_seconds!r}"
        )
    if not (MIN_RETENTION_SECONDS <= retention_seconds <= MAX_RETENTION_SECONDS):
        raise ValueError(
            f"retention_seconds must be between {MIN_RETENTION_SECONDS} and "
            f"{MAX_RETENTION_SECONDS}, got {retention_seconds}"
        )
    return retention_seconds


def _validate_data_class(data_class: Any) -> str:
    if not isinstance(data_class, str) or data_class not in ALLOWED_DATA_CLASSES:
        raise ValueError(
            f"unsupported retention data_class {data_class!r}; expected one "
            f"of {sorted(ALLOWED_DATA_CLASSES)}"
        )
    return data_class


def report_subject_ref(report_id: str) -> str:
    """Canonical `spine.retention_clocks.subject_ref` for a report."""
    return f"report:{_canonical_uuid(report_id, 'report_id')}"


def parse_report_subject_ref(subject_ref: Any) -> str | None:
    """Extract canonical report UUID from `'report:<uuid>'`, or None."""
    if not isinstance(subject_ref, str):
        return None
    if not subject_ref.startswith("report:"):
        return None
    tail = subject_ref[7:]
    if not tail or any(ch.isspace() for ch in tail):
        return None
    try:
        return str(uuid.UUID(tail))
    except (ValueError, AttributeError, TypeError):
        return None


def parse_card_subject_ref(subject_ref: Any) -> str | None:
    """Extract canonical card UUID from `'card:<uuid>'`, or None."""
    if not isinstance(subject_ref, str):
        return None
    if not subject_ref.startswith("card:"):
        return None
    tail = subject_ref[5:]
    if not tail or any(ch.isspace() for ch in tail):
        return None
    try:
        return str(uuid.UUID(tail))
    except (ValueError, AttributeError, TypeError):
        return None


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
    if not isinstance(scope, dict):
        raise ValueError("legal hold scope must be a JSON object")
    kind = scope.get("kind")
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
        if not isinstance(ref, str) or not has_visible_character(ref):
            raise ValueError("person legal hold scope requires a non-blank person_ref")
        return {"kind": "person", "person_ref": ref.strip()}
    raise ValueError(
        f"unsupported legal hold scope kind {kind!r}; expected one of "
        "('card', 'report', 'person', 'tenant')"
    )


def _sealed_scope_summary(scope: Any) -> dict[str, Any]:
    """Strict whitelisted scope summary for `spine.events` (never leaks raw
    `person_ref` or unexpected extra fields into the sealed event log)."""
    if not isinstance(scope, dict):
        return {"kind": "unknown"}
    kind = scope.get("kind")
    if kind == "card" and isinstance(scope.get("card_id"), str):
        try:
            return {"kind": "card", "card_id": _canonical_uuid(scope["card_id"], "card_id")}
        except ValueError:
            return {"kind": "unknown"}
    if kind == "report" and isinstance(scope.get("report_id"), str):
        try:
            return {"kind": "report", "report_id": _canonical_uuid(scope["report_id"], "report_id")}
        except ValueError:
            return {"kind": "unknown"}
    if kind == "tenant":
        return {"kind": "tenant"}
    if kind == "person":
        return {"kind": "person", "person_ref_redacted": True}
    return {"kind": "unknown"}


def legal_hold_matches(
    scope: Any, *, card_id: str, report_id: str, person_ref: str
) -> tuple[bool, str]:
    """Return `(matched, detail)` for an active `spine.legal_holds.scope`.

    FAIL-CLOSED: any unrecognized, missing-key, extra-key, or malformed scope
    on an active legal hold row returns `(True, "..._fail_closed")` so
    automation can never spoliate evidence behind a hold shape it does not
    understand.
    """
    if not isinstance(scope, dict):
        return True, "unrecognized_scope_fail_closed"
    kind = scope.get("kind")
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
        if not isinstance(raw, str) or not has_visible_character(raw):
            return True, "malformed_person_scope_fail_closed"
        target = raw.strip()
        return (target == person_ref), "person"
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


def _lock_campus_operators_and_roles(
    cur,
    *,
    tenant_id: str,
    handles: Sequence[str],
    operator_ids: Sequence[str] = (),
    action: str,
) -> tuple[dict[str, tuple[str, bool]], dict[str, tuple[str, bool]]]:
    """Canonical batch pre-lock of `spine.operators` then `spine.operator_roles`.

    Prevents AB-BA lock-order inversion (operator_roles SHARE -> operators
    FOR SHARE) and multi-operator row-lock inversions by locking every needed
    `spine.operators` row in ONE `ORDER BY o.operator_id ASC FOR SHARE` query
    BEFORE issuing `LOCK TABLE spine.operator_roles IN SHARE MODE`.
    """
    clean_handles: list[str] = []
    seen_handles: set[str] = set()
    for h in handles:
        if not is_canonical_operator_handle(h):
            raise ValueError(
                f"{action} requires a canonical operator handle without leading, "
                "trailing, whitespace, invisible, or control characters"
            )
        if h not in seen_handles:
            seen_handles.add(h)
            clean_handles.append(h)
    clean_handles.sort()

    clean_op_ids = sorted(
        {_canonical_uuid(oid, "operator_id") for oid in operator_ids}
    )

    cur.execute(
        "SELECT o.operator_id, o.handle, o.active "
        "FROM spine.operators o "
        "WHERE o.tenant_id = %s "
        "  AND (o.handle = ANY(%s::text[]) OR o.operator_id = ANY(%s::uuid[])) "
        "ORDER BY o.operator_id ASC "
        "FOR SHARE",
        (tenant_id, clean_handles, clean_op_ids),
    )
    rows = cur.fetchall()
    cur.execute("LOCK TABLE spine.operator_roles IN SHARE MODE")

    by_handle: dict[str, tuple[str, bool]] = {}
    by_id: dict[str, tuple[str, bool]] = {}
    for row in rows:
        if len(row) < 3:
            continue
        oid = _exact_canonical_uuid(row[0])
        h = row[1] if type(row[1]) is str else None
        active = bool(row[2])
        if oid is not None and h is not None:
            by_handle[h] = (oid, active)
            by_id[oid] = (h, active)
    return by_handle, by_id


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
    exact 36-char dashed hex `str` (rejecting subclasses, whitespace, wrappers,
    and 32-hex)."""
    if type(value) is uuid.UUID:
        return uuid.UUID.__str__(value)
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
        return allowed_uuid is not None and uuid.UUID.__str__(claim) == allowed_uuid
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
    if isinstance(placed_by, uuid.UUID):
        placer_handle: str | None = None
        placer_uuid: str | None = str(placed_by).lower()
    elif isinstance(placed_by, str) and _is_exact_self_lift_str(placed_by):
        placer_handle = placed_by
        placer_uuid = _exact_canonical_uuid(placed_by)
    else:
        return False

    if not (
        isinstance(actor, uuid.UUID)
        or (isinstance(actor, str) and _is_exact_self_lift_str(actor))
    ):
        return False
    if raw_handle is not None and not (
        isinstance(raw_handle, uuid.UUID)
        or (isinstance(raw_handle, str) and _is_exact_self_lift_str(raw_handle))
    ):
        return False
    if operator_id is not None and _exact_canonical_uuid(operator_id) is None:
        return False

    non_empty_gucs: list[tuple[int, Any]] = []
    for idx, raw_guc in enumerate(session_gucs):
        if raw_guc is None or raw_guc == "":
            continue
        if idx in (2, 3):
            if _exact_canonical_uuid(raw_guc) is None:
                return False
        elif not (
            isinstance(raw_guc, uuid.UUID)
            or (isinstance(raw_guc, str) and _is_exact_self_lift_str(raw_guc))
        ):
            return False
        non_empty_gucs.append((idx, raw_guc))

    claim_handles: set[str] = set()
    claim_uuids: set[str] = set()

    def _collect_claim(val: Any) -> None:
        if val is None:
            return
        if isinstance(val, str):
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
                if isinstance(op_row[1], str) and _is_exact_self_lift_str(op_row[1])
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
    session GUC resolve exclusively to an active campus-wide designated shield
    seat (`shield_officer` or `shield_backup`) on `tenant_id` (#3220)."""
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
    shield_pairs: list[tuple[str, str]] = []
    for row in cur.fetchall():
        if len(row) < 2:
            continue
        row_uuid = _exact_canonical_uuid(row[0])
        row_handle = (
            row[1]
            if type(row[1]) is str and _is_exact_self_lift_str(row[1])
            else None
        )
        if row_uuid is not None and row_handle is not None:
            shield_pairs.append((row_uuid, row_handle))
    if not shield_pairs:
        return False

    actor_uuid = _exact_canonical_uuid(operator_id) if operator_id is not None else None
    if operator_id is not None and actor_uuid is None:
        return False
    if not any(
        h == actor and (actor_uuid is None or u == actor_uuid)
        for u, h in shield_pairs
    ):
        return False
    if raw_handle is not None and not any(
        _matches_exact_placer(raw_handle, allowed_handle=h, allowed_uuid=u)
        for u, h in shield_pairs
    ):
        return False
    for idx, raw_guc in enumerate(session_gucs):
        if raw_guc is None or (type(raw_guc) is str and raw_guc == ""):
            continue
        if not any(
            _matches_exact_placer(
                raw_guc,
                allowed_handle=h,
                allowed_uuid=u,
                uuid_only=(idx in (2, 3)),
            )
            for u, h in shield_pairs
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
    lock: bool = True,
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
    # `lock=False` is a first look only: whoever shows a card asks again with the locks.
    if lock:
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


def _establish_retention_policy_locked(
    conn,
    cur,
    *,
    tid: str,
    cls: str,
    ref: str,
    secs: int,
    established_by: str,
    at: datetime,
    co_signed_by: str | None = None,
    proposal_id: str | None = None,
    superseded_by: str | None = None,
    preverified_actors: dict[str, str] | None = None,
) -> dict[str, Any]:
    """Internal helper executed inside an active READ COMMITTED transaction.

    When `proposal_id` and `co_signed_by` are provided, the caller
    (`co_sign_retention_policy`) MUST already hold the proposal advisory lock
    (`_policy_proposal_lock_key`) and `FOR UPDATE` row lock, and pass
    `preverified_actors` (locked via `_lock_campus_operators_and_roles`) so
    lock order is strictly `proposal_lock -> proposals FOR UPDATE ->
    operators ORDER BY operator_id ASC FOR SHARE -> operator_roles SHARE ->
    policy_lock` and ZERO additional `operators FOR SHARE` locks occur.
    """
    pid = _canonical_uuid(proposal_id, "proposal_id") if proposal_id is not None else None
    if preverified_actors is not None:
        if established_by not in preverified_actors:
            raise PermissionError(
                f"operator {established_by!r} is not authorized to establish "
                f"a retention policy on tenant {tid}"
            )
        actor = established_by
        actor_op_id: str | None = preverified_actors[established_by]
        co_signer: str | None = None
        if co_signed_by is not None:
            if co_signed_by not in preverified_actors:
                raise PermissionError(
                    f"operator {co_signed_by!r} is not authorized to co-sign "
                    f"a retention policy on tenant {tid}"
                )
            co_signer = co_signed_by
            co_signer_op_id = preverified_actors[co_signed_by]
            if actor_op_id == co_signer_op_id:
                raise PermissionError(
                    "co_signed_by must be a distinct authorized operator from established_by"
                )
        supersede_actor = (
            co_signer
            if (superseded_by is None and co_signer is not None)
            else (superseded_by or actor)
        )
        if supersede_actor not in preverified_actors:
            raise PermissionError(
                f"operator {supersede_actor!r} is not authorized to supersede "
                f"a retention policy on tenant {tid}"
            )
    else:
        needed_handles: list[str] = [established_by]
        if co_signed_by is not None and co_signed_by not in needed_handles:
            needed_handles.append(co_signed_by)
        raw_supersede = (
            co_signed_by
            if (superseded_by is None and co_signed_by is not None)
            else (superseded_by or established_by)
        )
        if raw_supersede not in needed_handles:
            needed_handles.append(raw_supersede)

        if len(needed_handles) == 1:
            actor, actor_op_id = _require_campus_role(
                conn,
                cur,
                tenant_id=tid,
                handle=established_by,
                roles=POLICY_ESTABLISHER_ROLES,
                action="establish a retention policy",
            )
            co_signer = None
            supersede_actor = actor
        else:
            by_handle, _by_id = _lock_campus_operators_and_roles(
                cur,
                tenant_id=tid,
                handles=needed_handles,
                action="establish a retention policy",
            )
            verified: dict[str, str] = {}
            for h in needed_handles:
                rec = by_handle.get(h)
                if rec is None or not rec[1] or not any(
                    holds_role(
                        conn, tenant_id=tid, handle=h, role=role, zone=None
                    )
                    for role in POLICY_ESTABLISHER_ROLES
                ):
                    raise PermissionError(
                        f"operator {h!r} is not authorized to establish or "
                        f"supersede a retention policy on tenant {tid}: "
                        f"requires an active campus-wide seat in {POLICY_ESTABLISHER_ROLES}"
                    )
                verified[h] = rec[0]
            actor = established_by
            actor_op_id = verified[established_by]
            co_signer = co_signed_by
            if co_signer is not None and verified[co_signer] == actor_op_id:
                raise PermissionError(
                    "co_signed_by must be a distinct authorized operator from established_by"
                )
            supersede_actor = raw_supersede
    # Serialize concurrent policy writes per `(tenant_id, data_class)` before
    # `FOR UPDATE` so READ COMMITTED EPQ 0-row skip never triggers
    # `UniqueViolation` (#3225).
    cur.execute(
        "SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))",
        (_policy_lock_key(tid, cls),),
    )
    if pid is not None:
        cur.execute(
            "SELECT 1 FROM spine.retention_policies "
            "WHERE tenant_id = %s AND policy_ref = %s",
            (tid, ref),
        )
        if cur.fetchone() is not None:
            raise RetentionConflictError(
                f"retention policy_ref {ref!r} already exists on tenant {tid}"
            )
    cur.execute(
        "SELECT policy_id, policy_ref, established_at "
        "FROM spine.retention_policies "
        "WHERE tenant_id = %s AND data_class = %s "
        "AND superseded_at IS NULL FOR UPDATE",
        (tid, cls),
    )
    prior = cur.fetchone()
    superseded_ref = None
    if prior is not None:
        prior_id, superseded_ref, prior_established_at = (
            prior[0], prior[1], prior[2]
        )
        if at < _require_aware_utc(prior_established_at, "prior_established_at"):
            if pid is not None:
                raise RetentionConflictError(
                    "supersession timestamp cannot precede the prior "
                    "policy's established_at"
                )
            raise ValueError(
                "supersession timestamp cannot precede the prior "
                "policy's established_at"
            )
        cur.execute(
            "UPDATE spine.retention_policies "
            "SET superseded_at = %s, superseded_by = %s "
            "WHERE tenant_id = %s AND policy_id = %s",
            (at, supersede_actor, tid, prior_id),
        )
    if pid is not None:
        cur.execute(
            "INSERT INTO spine.retention_policies "
            "(tenant_id, data_class, policy_ref, retention_seconds, "
            " established_by, established_at, co_signed_by, proposal_id) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s::uuid) "
            "RETURNING policy_id, established_at",
            (tid, cls, ref, secs, actor, at, co_signer, pid),
        )
    else:
        cur.execute(
            "INSERT INTO spine.retention_policies "
            "(tenant_id, data_class, policy_ref, retention_seconds, "
            " established_by, established_at) "
            "VALUES (%s, %s, %s, %s, %s, %s) "
            "RETURNING policy_id, established_at",
            (tid, cls, ref, secs, actor, at),
        )
    policy_id, established_at = cur.fetchone()
    out: dict[str, Any] = {
        "policy_id": str(policy_id),
        "tenant_id": tid,
        "data_class": cls,
        "policy_ref": ref,
        "retention_seconds": secs,
        "established_by": actor,
        "established_at": established_at,
        "superseded_policy_ref": superseded_ref,
    }
    if pid is not None:
        out["co_signed_by"] = co_signer
        out["proposal_id"] = pid
    return out


def establish_retention_policy(
    conn,
    *,
    tenant_id: str,
    policy_ref: str,
    retention_seconds: int,
    established_by: str,
    data_class: str = REPORT_CONTENT_CLASS,
    now: datetime | None = None,
    co_signed_by: str | None = None,
    proposal_id: str | None = None,
    superseded_by: str | None = None,
) -> dict[str, Any]:
    """Establish (or supersede) a campus's institutional retention schedule.

    Requires an active campus-wide `approver` (`zone IS NULL`) or
    `shield_officer` seat on `tenant_id`. Existing clocks attached under an
    earlier policy retain their original policy and expiry; future reports and
    worker backfills attach the newly active schedule.

    Proposal-linked dual-control policies (`proposal_id` / `co_signed_by`)
    must be established strictly through `co_sign_retention_policy` so lock
    order (`proposal_lock -> policy_lock`) and atomic proposal approval are
    never bypassed.
    """
    if co_signed_by is not None or proposal_id is not None:
        raise ValueError(
            "proposal-linked retention policies must be established via "
            "co_sign_retention_policy"
        )
    tid = _canonical_uuid(tenant_id, "tenant_id")
    cls = _validate_data_class(data_class)
    ref = _validate_policy_ref(policy_ref)
    secs = _validate_retention_seconds(retention_seconds)
    at = _optional_now_utc(now, "now")
    _assert_read_committed_attr(conn, action="establish_retention_policy")
    with conn.transaction():
        with conn.cursor() as cur:
            _assert_read_committed_server(cur, action="establish_retention_policy")
            assert_session_tenant(cur, tid)
            return _establish_retention_policy_locked(
                conn,
                cur,
                tid=tid,
                cls=cls,
                ref=ref,
                secs=secs,
                established_by=established_by,
                at=at,
                superseded_by=superseded_by,
            )


def propose_retention_policy(
    conn,
    *,
    tenant_id: str,
    policy_ref: str,
    retention_seconds: int,
    proposed_by: str,
    reason: str,
    data_class: str = REPORT_CONTENT_CLASS,
    ttl_seconds: int = DEFAULT_PROPOSAL_TTL_SECONDS,
    now: datetime | None = None,
) -> dict[str, Any]:
    """Step 1 of two-human dual control for establishing/superseding a retention policy (#3743)."""
    tid = _canonical_uuid(tenant_id, "tenant_id")
    cls = _validate_data_class(data_class)
    ref = _validate_policy_ref(policy_ref)
    secs = _validate_retention_seconds(retention_seconds)
    ttl = _validate_proposal_ttl(ttl_seconds)
    clean_reason = _validate_proposal_reason(
        reason, action="proposing a retention policy"
    )
    at = _optional_now_utc(now, "now")
    expires_at = _add_timedelta_checked(
        at, timedelta(seconds=ttl), name="retention_policy_proposal.expires_at"
    )
    commitment = compute_policy_proposal_commitment(
        tenant_id=tid,
        data_class=cls,
        policy_ref=ref,
        retention_seconds=secs,
    )
    _assert_read_committed_attr(conn, action="propose_retention_policy")
    with conn.transaction():
        with conn.cursor() as cur:
            _assert_read_committed_server(cur, action="propose_retention_policy")
            assert_session_tenant(cur, tid)
            actor, actor_op_id = _require_campus_role(
                conn,
                cur,
                tenant_id=tid,
                handle=proposed_by,
                roles=POLICY_ESTABLISHER_ROLES,
                action="propose a retention policy",
            )
            if actor_op_id is None:
                raise PermissionError(
                    f"operator {actor!r} has no operator_id in tenant {tid}"
                )
            cur.execute(
                "SELECT 1 FROM spine.retention_policies "
                "WHERE tenant_id = %s AND policy_ref = %s",
                (tid, ref),
            )
            if cur.fetchone() is not None:
                raise RetentionConflictError(
                    f"retention policy_ref {ref!r} already exists on tenant {tid}"
                )
            cur.execute(
                "INSERT INTO spine.retention_policy_proposals "
                "(tenant_id, data_class, policy_ref, retention_seconds, "
                " action_commitment, state, proposed_by, proposed_operator_id, "
                " proposal_reason, proposed_at, ttl_seconds, expires_at) "
                "VALUES (%s, %s, %s, %s, %s, 'pending', %s, %s::uuid, %s, %s, %s, %s) "
                "RETURNING proposal_id, proposed_at, expires_at",
                (
                    tid,
                    cls,
                    ref,
                    secs,
                    commitment,
                    actor,
                    actor_op_id,
                    clean_reason,
                    at,
                    ttl,
                    expires_at,
                ),
            )
            pid_raw, inserted_at, inserted_exp = cur.fetchone()
            pid = str(pid_raw)
            _stage_policy_proposal_event(
                cur,
                tenant_id=tid,
                act="proposed",
                proposal_id=pid,
                data_class=cls,
                policy_ref=ref,
                retention_seconds=secs,
                actor=actor,
                reason=clean_reason,
                at=at,
                extra={
                    "action_commitment": commitment.hex(),
                    "ttl_seconds": ttl,
                    "expires_at": _require_aware_utc(inserted_exp, "expires_at").isoformat(),
                },
            )
    return {
        "proposal_id": pid,
        "tenant_id": tid,
        "data_class": cls,
        "policy_ref": ref,
        "retention_seconds": secs,
        "action_commitment": commitment.hex(),
        "state": "pending",
        "proposed_by": actor,
        "proposal_reason": clean_reason,
        "proposed_at": inserted_at,
        "ttl_seconds": ttl,
        "expires_at": inserted_exp,
        "co_signed_by": None,
        "co_sign_reason": None,
        "co_signed_at": None,
        "decided_by": None,
        "decision_reason": None,
        "decided_at": None,
        "resulting_policy_id": None,
    }


def co_sign_retention_policy(
    conn,
    *,
    tenant_id: str,
    proposal_id: str,
    expected_commitment: str,
    co_signed_by: str,
    reason: str,
    now: datetime | None = None,
) -> dict[str, Any]:
    """Step 2 of two-human dual control: co-sign and atomically establish policy (#3743)."""
    tid = _canonical_uuid(tenant_id, "tenant_id")
    pid = _canonical_uuid(proposal_id, "proposal_id")
    expected_comm_bytes = _validate_commitment_hex(expected_commitment)
    if not is_canonical_operator_handle(co_signed_by):
        raise ValueError(
            "co-sign a retention policy proposal requires a canonical operator "
            "handle without leading, trailing, whitespace, invisible, or control characters"
        )
    clean_reason = _validate_proposal_reason(
        reason, action="co-signing a retention policy proposal"
    )
    at = _optional_now_utc(now, "now")
    _assert_read_committed_attr(conn, action="co_sign_retention_policy")
    with conn.transaction():
        with conn.cursor() as cur:
            _assert_read_committed_server(cur, action="co_sign_retention_policy")
            assert_session_tenant(cur, tid)
            # Canonical lock order (zero AB-BA deadlock):
            #   1. advisory(_policy_proposal_lock_key)
            #   2. spine.retention_policy_proposals FOR UPDATE
            #   3. single spine.operators ORDER BY operator_id ASC FOR SHARE (caller + proposer)
            #   4. LOCK TABLE spine.operator_roles IN SHARE MODE
            #   5. check caller authorization FIRST (before `row is None` -> D8(1) zero oracle)
            cur.execute(
                "SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))",
                (_policy_proposal_lock_key(tid, pid),),
            )
            cur.execute(
                f"SELECT {_PROPOSAL_SELECT_COLUMNS} "
                "FROM spine.retention_policy_proposals "
                "WHERE tenant_id = %s AND proposal_id = %s::uuid FOR UPDATE",
                (tid, pid),
            )
            row = cur.fetchone()
            prop = _row_to_policy_proposal(row) if row is not None else None
            lock_handles = [co_signed_by]
            lock_op_ids: list[str] = []
            if prop is not None:
                if is_canonical_operator_handle(prop["proposed_by"]):
                    lock_handles.append(prop["proposed_by"])
                prop_op_uuid = _exact_canonical_uuid(prop["proposed_operator_id"])
                if prop_op_uuid is not None:
                    lock_op_ids.append(prop_op_uuid)
            by_handle, by_id = _lock_campus_operators_and_roles(
                cur,
                tenant_id=tid,
                handles=lock_handles,
                operator_ids=lock_op_ids,
                action="co-sign a retention policy proposal",
            )
            # Authorize caller BEFORE branching on `prop is None` (D8(1) zero oracle).
            caller_rec = by_handle.get(co_signed_by)
            if caller_rec is None or not caller_rec[1]:
                raise PermissionError(
                    f"operator {co_signed_by!r} is not authorized to co-sign a "
                    f"retention policy proposal on tenant {tid}: requires an "
                    f"active campus-wide seat in {POLICY_ESTABLISHER_ROLES}"
                )
            co_signer = co_signed_by
            co_signer_op_id = caller_rec[0]
            if not any(
                holds_role(
                    conn, tenant_id=tid, handle=co_signer, role=role, zone=None
                )
                for role in POLICY_ESTABLISHER_ROLES
            ):
                raise PermissionError(
                    f"operator {co_signer!r} is not authorized to co-sign a "
                    f"retention policy proposal on tenant {tid}: requires an "
                    f"active campus-wide seat in {POLICY_ESTABLISHER_ROLES}"
                )
            if prop is None:
                raise LookupError(
                    f"no retention policy proposal {pid!r} in tenant {tid}"
                )
            proposer_op_id = _exact_canonical_uuid(prop["proposed_operator_id"])
            proposer_rec = by_id.get(proposer_op_id) if proposer_op_id is not None else None
            if (
                proposer_op_id is None
                or proposer_rec is None
                or proposer_rec[0] != prop["proposed_by"]
                or not proposer_rec[1]
                or not any(
                    holds_role(
                        conn,
                        tenant_id=tid,
                        handle=prop["proposed_by"],
                        role=role,
                        zone=None,
                    )
                    for role in POLICY_ESTABLISHER_ROLES
                )
            ):
                raise PermissionError(
                    f"proposer {prop['proposed_by']!r} is no longer an active "
                    f"authorized policy seat on tenant {tid}"
                )
            if prop["state"] != "pending":
                raise RetentionConflictError(
                    f"retention policy proposal {pid!r} is already {prop['state']}"
                )
            # Distinct human enforcement: BOTH operator_id AND NFKC+casefold handle.
            if co_signer_op_id == proposer_op_id or (
                dual_control.canonicalize_actor_ref(
                    co_signer, field_name="co_signed_by"
                )
                == dual_control.canonicalize_actor_ref(
                    prop["proposed_by"], field_name="proposed_by"
                )
            ):
                raise PermissionError(
                    "retention policy approval requires a second distinct "
                    "authorized operator"
                )
            proposed_at = _require_aware_utc(prop["proposed_at"], "proposed_at")
            expires_at = _require_aware_utc(prop["expires_at"], "expires_at")
            if at < proposed_at:
                raise RetentionConflictError(
                    "co-signature timestamp cannot precede proposed_at"
                )
            if at >= expires_at:
                raise RetentionConflictError(
                    f"retention policy proposal {pid!r} has expired"
                )
            stored_comm = prop["_action_commitment_bytes"]
            recomputed_comm = compute_policy_proposal_commitment(
                tenant_id=tid,
                data_class=prop["data_class"],
                policy_ref=prop["policy_ref"],
                retention_seconds=prop["retention_seconds"],
            )
            if not (
                hmac.compare_digest(stored_comm, recomputed_comm)
                and hmac.compare_digest(stored_comm, expected_comm_bytes)
            ):
                raise RetentionConflictError(
                    "action_commitment mismatch for retention policy proposal"
                )
            # Establish the policy atomically under already-locked actors & proposal lock
            # (strict lock order: proposal_lock -> proposals -> operators -> operator_roles -> policy_lock).
            policy = _establish_retention_policy_locked(
                conn,
                cur,
                tid=tid,
                cls=_validate_data_class(prop["data_class"]),
                ref=_validate_policy_ref(prop["policy_ref"]),
                secs=_validate_retention_seconds(prop["retention_seconds"]),
                established_by=prop["proposed_by"],
                at=at,
                co_signed_by=co_signer,
                proposal_id=pid,
                superseded_by=co_signer,
                preverified_actors={
                    prop["proposed_by"]: proposer_op_id,
                    co_signer: co_signer_op_id,
                },
            )
            cur.execute(
                "UPDATE spine.retention_policy_proposals "
                "SET state = 'approved', "
                "    co_signed_by = %s, "
                "    co_signed_operator_id = %s::uuid, "
                "    co_sign_reason = %s, "
                "    co_signed_at = %s, "
                "    decided_by = %s, "
                "    decided_operator_id = %s::uuid, "
                "    decision_reason = %s, "
                "    decided_at = %s, "
                "    resulting_policy_id = %s::uuid "
                "WHERE tenant_id = %s AND proposal_id = %s::uuid",
                (
                    co_signer,
                    co_signer_op_id,
                    clean_reason,
                    at,
                    co_signer,
                    co_signer_op_id,
                    clean_reason,
                    at,
                    policy["policy_id"],
                    tid,
                    pid,
                ),
            )
            _stage_policy_proposal_event(
                cur,
                tenant_id=tid,
                act="approved",
                proposal_id=pid,
                data_class=prop["data_class"],
                policy_ref=prop["policy_ref"],
                retention_seconds=prop["retention_seconds"],
                actor=co_signer,
                reason=clean_reason,
                at=at,
                extra={
                    "proposed_by": prop["proposed_by"],
                    "co_signed_by": co_signer,
                    "resulting_policy_id": policy["policy_id"],
                    "action_commitment": stored_comm.hex(),
                },
            )
    prop.update(
        {
            "state": "approved",
            "co_signed_by": co_signer,
            "co_signed_operator_id": co_signer_op_id,
            "co_sign_reason": clean_reason,
            "co_signed_at": at,
            "decided_by": co_signer,
            "decided_operator_id": co_signer_op_id,
            "decision_reason": clean_reason,
            "decided_at": at,
            "resulting_policy_id": policy["policy_id"],
        }
    )
    return {
        "proposal": _public_policy_proposal(prop),
        "policy": policy,
    }


def refuse_retention_policy_proposal(
    conn,
    *,
    tenant_id: str,
    proposal_id: str,
    refused_by: str,
    reason: str,
    now: datetime | None = None,
) -> dict[str, Any]:
    """Refuse a pending retention policy proposal by a distinct authorized operator (#3743)."""
    tid = _canonical_uuid(tenant_id, "tenant_id")
    pid = _canonical_uuid(proposal_id, "proposal_id")
    if not is_canonical_operator_handle(refused_by):
        raise ValueError(
            "refuse a retention policy proposal requires a canonical operator "
            "handle without leading, trailing, whitespace, invisible, or control characters"
        )
    clean_reason = _validate_proposal_reason(
        reason, action="refusing a retention policy proposal"
    )
    at = _optional_now_utc(now, "now")
    _assert_read_committed_attr(conn, action="refuse_retention_policy_proposal")
    with conn.transaction():
        with conn.cursor() as cur:
            _assert_read_committed_server(cur, action="refuse_retention_policy_proposal")
            assert_session_tenant(cur, tid)
            cur.execute(
                "SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))",
                (_policy_proposal_lock_key(tid, pid),),
            )
            cur.execute(
                f"SELECT {_PROPOSAL_SELECT_COLUMNS} "
                "FROM spine.retention_policy_proposals "
                "WHERE tenant_id = %s AND proposal_id = %s::uuid FOR UPDATE",
                (tid, pid),
            )
            row = cur.fetchone()
            prop = _row_to_policy_proposal(row) if row is not None else None
            lock_handles = [refused_by]
            lock_op_ids: list[str] = []
            if prop is not None:
                if is_canonical_operator_handle(prop["proposed_by"]):
                    lock_handles.append(prop["proposed_by"])
                prop_op_uuid = _exact_canonical_uuid(prop["proposed_operator_id"])
                if prop_op_uuid is not None:
                    lock_op_ids.append(prop_op_uuid)
            by_handle, by_id = _lock_campus_operators_and_roles(
                cur,
                tenant_id=tid,
                handles=lock_handles,
                operator_ids=lock_op_ids,
                action="refuse a retention policy proposal",
            )
            caller_rec = by_handle.get(refused_by)
            if caller_rec is None or not caller_rec[1]:
                raise PermissionError(
                    f"operator {refused_by!r} is not authorized to refuse a "
                    f"retention policy proposal on tenant {tid}: requires an "
                    f"active campus-wide seat in {POLICY_ESTABLISHER_ROLES}"
                )
            actor = refused_by
            actor_op_id = caller_rec[0]
            if not any(
                holds_role(conn, tenant_id=tid, handle=actor, role=role, zone=None)
                for role in POLICY_ESTABLISHER_ROLES
            ):
                raise PermissionError(
                    f"operator {actor!r} is not authorized to refuse a "
                    f"retention policy proposal on tenant {tid}: requires an "
                    f"active campus-wide seat in {POLICY_ESTABLISHER_ROLES}"
                )
            if prop is None:
                raise LookupError(
                    f"no retention policy proposal {pid!r} in tenant {tid}"
                )
            proposer_op_id = _exact_canonical_uuid(prop["proposed_operator_id"])
            proposer_rec = by_id.get(proposer_op_id) if proposer_op_id is not None else None
            if (
                proposer_op_id is None
                or proposer_rec is None
                or proposer_rec[0] != prop["proposed_by"]
            ):
                raise PermissionError(
                    f"persisted proposer identity for proposal {pid!r} does not "
                    f"match spine.operators on tenant {tid}"
                )
            if prop["state"] != "pending":
                raise RetentionConflictError(
                    f"retention policy proposal {pid!r} is already {prop['state']}"
                )
            if actor_op_id == proposer_op_id or (
                dual_control.canonicalize_actor_ref(actor, field_name="refused_by")
                == dual_control.canonicalize_actor_ref(
                    prop["proposed_by"], field_name="proposed_by"
                )
            ):
                raise PermissionError(
                    "refusing a retention policy proposal requires a second "
                    "distinct authorized operator; revoke your own proposal instead"
                )
            proposed_at = _require_aware_utc(prop["proposed_at"], "proposed_at")
            expires_at = _require_aware_utc(prop["expires_at"], "expires_at")
            if at < proposed_at:
                raise RetentionConflictError(
                    "refusal timestamp cannot precede proposed_at"
                )
            if at >= expires_at:
                raise RetentionConflictError(
                    f"retention policy proposal {pid!r} has expired"
                )
            cur.execute(
                "UPDATE spine.retention_policy_proposals "
                "SET state = 'refused', "
                "    decided_by = %s, "
                "    decided_operator_id = %s::uuid, "
                "    decision_reason = %s, "
                "    decided_at = %s "
                "WHERE tenant_id = %s AND proposal_id = %s::uuid",
                (actor, actor_op_id, clean_reason, at, tid, pid),
            )
            _stage_policy_proposal_event(
                cur,
                tenant_id=tid,
                act="refused",
                proposal_id=pid,
                data_class=prop["data_class"],
                policy_ref=prop["policy_ref"],
                retention_seconds=prop["retention_seconds"],
                actor=actor,
                reason=clean_reason,
                at=at,
                extra={"proposed_by": prop["proposed_by"]},
            )
    prop.update(
        {
            "state": "refused",
            "decided_by": actor,
            "decided_operator_id": actor_op_id,
            "decision_reason": clean_reason,
            "decided_at": at,
        }
    )
    return _public_policy_proposal(prop)


def revoke_retention_policy_proposal(
    conn,
    *,
    tenant_id: str,
    proposal_id: str,
    revoked_by: str,
    reason: str,
    now: datetime | None = None,
) -> dict[str, Any]:
    """Revoke (withdraw) a pending retention policy proposal by initiator or authorized peer (#3743)."""
    tid = _canonical_uuid(tenant_id, "tenant_id")
    pid = _canonical_uuid(proposal_id, "proposal_id")
    if not is_canonical_operator_handle(revoked_by):
        raise ValueError(
            "revoke a retention policy proposal requires a canonical operator "
            "handle without leading, trailing, whitespace, invisible, or control characters"
        )
    clean_reason = _validate_proposal_reason(
        reason, action="revoking a retention policy proposal"
    )
    at = _optional_now_utc(now, "now")
    _assert_read_committed_attr(conn, action="revoke_retention_policy_proposal")
    with conn.transaction():
        with conn.cursor() as cur:
            _assert_read_committed_server(cur, action="revoke_retention_policy_proposal")
            assert_session_tenant(cur, tid)
            cur.execute(
                "SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))",
                (_policy_proposal_lock_key(tid, pid),),
            )
            cur.execute(
                f"SELECT {_PROPOSAL_SELECT_COLUMNS} "
                "FROM spine.retention_policy_proposals "
                "WHERE tenant_id = %s AND proposal_id = %s::uuid FOR UPDATE",
                (tid, pid),
            )
            row = cur.fetchone()
            prop = _row_to_policy_proposal(row) if row is not None else None
            lock_handles = [revoked_by]
            lock_op_ids: list[str] = []
            if prop is not None:
                if is_canonical_operator_handle(prop["proposed_by"]):
                    lock_handles.append(prop["proposed_by"])
                prop_op_uuid = _exact_canonical_uuid(prop["proposed_operator_id"])
                if prop_op_uuid is not None:
                    lock_op_ids.append(prop_op_uuid)
            by_handle, by_id = _lock_campus_operators_and_roles(
                cur,
                tenant_id=tid,
                handles=lock_handles,
                operator_ids=lock_op_ids,
                action="revoke a retention policy proposal",
            )
            caller_rec = by_handle.get(revoked_by)
            if caller_rec is None or not caller_rec[1]:
                raise PermissionError(
                    f"operator {revoked_by!r} is not authorized to revoke a "
                    f"retention policy proposal on tenant {tid}: requires an "
                    f"active campus-wide seat in {POLICY_ESTABLISHER_ROLES}"
                )
            actor = revoked_by
            actor_op_id = caller_rec[0]
            if not any(
                holds_role(conn, tenant_id=tid, handle=actor, role=role, zone=None)
                for role in POLICY_ESTABLISHER_ROLES
            ):
                raise PermissionError(
                    f"operator {actor!r} is not authorized to revoke a "
                    f"retention policy proposal on tenant {tid}: requires an "
                    f"active campus-wide seat in {POLICY_ESTABLISHER_ROLES}"
                )
            if prop is None:
                raise LookupError(
                    f"no retention policy proposal {pid!r} in tenant {tid}"
                )
            proposer_op_id = _exact_canonical_uuid(prop["proposed_operator_id"])
            proposer_rec = by_id.get(proposer_op_id) if proposer_op_id is not None else None
            if (
                proposer_op_id is None
                or proposer_rec is None
                or proposer_rec[0] != prop["proposed_by"]
            ):
                raise PermissionError(
                    f"persisted proposer identity for proposal {pid!r} does not "
                    f"match spine.operators on tenant {tid}"
                )
            if prop["state"] != "pending":
                raise RetentionConflictError(
                    f"retention policy proposal {pid!r} is already {prop['state']}"
                )
            proposed_at = _require_aware_utc(prop["proposed_at"], "proposed_at")
            expires_at = _require_aware_utc(prop["expires_at"], "expires_at")
            if at < proposed_at:
                raise RetentionConflictError(
                    "revocation timestamp cannot precede proposed_at"
                )
            if at >= expires_at:
                raise RetentionConflictError(
                    f"retention policy proposal {pid!r} has expired"
                )
            cur.execute(
                "UPDATE spine.retention_policy_proposals "
                "SET state = 'revoked', "
                "    decided_by = %s, "
                "    decided_operator_id = %s::uuid, "
                "    decision_reason = %s, "
                "    decided_at = %s "
                "WHERE tenant_id = %s AND proposal_id = %s::uuid",
                (actor, actor_op_id, clean_reason, at, tid, pid),
            )
            _stage_policy_proposal_event(
                cur,
                tenant_id=tid,
                act="revoked",
                proposal_id=pid,
                data_class=prop["data_class"],
                policy_ref=prop["policy_ref"],
                retention_seconds=prop["retention_seconds"],
                actor=actor,
                reason=clean_reason,
                at=at,
                extra={"proposed_by": prop["proposed_by"]},
            )
    prop.update(
        {
            "state": "revoked",
            "decided_by": actor,
            "decided_operator_id": actor_op_id,
            "decision_reason": clean_reason,
            "decided_at": at,
        }
    )
    return _public_policy_proposal(prop)


def retention_seat_capabilities(
    conn,
    *,
    tenant_id: str,
    viewer_ref: str,
    viewer_operator_id: str | None = None,
) -> dict[str, bool]:
    """Return retention capabilities for an active campus-wide seat, or raise PermissionError."""
    tid = _canonical_uuid(tenant_id, "tenant_id")
    _assert_read_committed_attr(conn, action="retention_seat_capabilities")
    with conn.transaction():
        with conn.cursor() as cur:
            _assert_read_committed_server(cur, action="retention_seat_capabilities")
            assert_session_tenant(cur, tid)
            actor, resolved_op_id = _require_campus_role(
                conn,
                cur,
                tenant_id=tid,
                handle=viewer_ref,
                roles=HOLD_OPERATOR_ROLES,
                action="inspect institutional retention controls",
            )
            can_manage_policy = any(
                holds_role(conn, tenant_id=tid, handle=actor, role=role, zone=None)
                for role in POLICY_ESTABLISHER_ROLES
            )
            session_gucs = _read_w63_session_gucs(cur)
            can_manage_person_holds = _caller_is_designated_shield_seat(
                cur,
                tenant_id=tid,
                raw_handle=viewer_ref,
                actor=actor,
                operator_id=viewer_operator_id or resolved_op_id,
                session_gucs=session_gucs,
            )
    return {
        "can_manage_policy": can_manage_policy,
        "can_manage_holds": True,
        "can_manage_person_holds": can_manage_person_holds,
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
            "established_by, established_at, co_signed_by, proposal_id "
            "FROM spine.retention_policies "
            "WHERE tenant_id = %s AND data_class = %s "
            "AND superseded_at IS NULL",
            (tid, cls),
        )
        row = cur.fetchone()
    if row is None:
        return None
    out: dict[str, Any] = {
        "policy_id": str(row[0]),
        "tenant_id": tid,
        "data_class": cls,
        "policy_ref": row[1],
        "retention_seconds": int(row[2]),
        "established_by": row[3],
        "established_at": row[4],
    }
    if len(row) > 5:
        out["co_signed_by"] = row[5]
        out["proposal_id"] = str(row[6]) if len(row) > 6 and row[6] is not None else None
    return out


def list_retention_policies(
    conn, *, tenant_id: str, data_class: str = REPORT_CONTENT_CLASS
) -> list[dict[str, Any]]:
    """List active and historical institutional retention schedules for `tenant_id` (no PII)."""
    tid = _canonical_uuid(tenant_id, "tenant_id")
    cls = _validate_data_class(data_class)
    with conn.cursor() as cur:
        assert_session_tenant(cur, tid)
        cur.execute(
            "SELECT policy_id, data_class, policy_ref, retention_seconds, "
            "       established_by, established_at, superseded_at, "
            "       superseded_by, co_signed_by, proposal_id "
            "FROM spine.retention_policies "
            "WHERE tenant_id = %s AND data_class = %s "
            "ORDER BY (superseded_at IS NULL) DESC, established_at DESC, policy_id DESC",
            (tid, cls),
        )
        rows = cur.fetchall()
    out: list[dict[str, Any]] = []
    for r in rows:
        out.append(
            {
                "policy_id": str(r[0]),
                "tenant_id": tid,
                "data_class": str(r[1]),
                "policy_ref": str(r[2]),
                "retention_seconds": int(r[3]),
                "established_by": str(r[4]),
                "established_at": r[5],
                "superseded_at": r[6],
                "superseded_by": r[7],
                "co_signed_by": r[8] if len(r) > 8 else None,
                "proposal_id": (
                    str(r[9]) if len(r) > 9 and r[9] is not None else None
                ),
                "active": r[6] is None,
            }
        )
    return out


def list_retention_policy_proposals(
    conn,
    *,
    tenant_id: str,
    data_class: str = REPORT_CONTENT_CLASS,
    include_closed: bool = False,
    now: datetime | None = None,
) -> list[dict[str, Any]]:
    """List retention policy dual-control proposals for `tenant_id`."""
    tid = _canonical_uuid(tenant_id, "tenant_id")
    cls = _validate_data_class(data_class)
    at = _optional_now_utc(now, "now")
    with conn.cursor() as cur:
        assert_session_tenant(cur, tid)
        if include_closed:
            cur.execute(
                f"SELECT {_PROPOSAL_SELECT_COLUMNS} "
                "FROM spine.retention_policy_proposals "
                "WHERE tenant_id = %s AND data_class = %s "
                "ORDER BY proposed_at DESC, proposal_id DESC",
                (tid, cls),
            )
        else:
            cur.execute(
                f"SELECT {_PROPOSAL_SELECT_COLUMNS} "
                "FROM spine.retention_policy_proposals "
                "WHERE tenant_id = %s AND data_class = %s "
                "  AND state = 'pending' AND expires_at > %s "
                "ORDER BY proposed_at DESC, proposal_id DESC",
                (tid, cls, at),
            )
        rows = cur.fetchall()
    return [_public_policy_proposal(_row_to_policy_proposal(r)) for r in rows]


def list_legal_holds(
    conn,
    *,
    tenant_id: str,
    viewer_ref: str,
    viewer_operator_id: str | None = None,
    include_lifted: bool = False,
) -> list[dict[str, Any]]:
    """List legal holds visible to `viewer_ref` with W6-3 filtering and C3-4 zero-PII redaction."""
    tid = _canonical_uuid(tenant_id, "tenant_id")
    _assert_read_committed_attr(conn, action="list_legal_holds")
    with conn.transaction():
        with conn.cursor() as cur:
            _assert_read_committed_server(cur, action="list_legal_holds")
            assert_session_tenant(cur, tid)
            actor, resolved_op_id = _require_campus_role(
                conn,
                cur,
                tenant_id=tid,
                handle=viewer_ref,
                roles=HOLD_OPERATOR_ROLES,
                action="list legal holds",
            )
            effective_op_id = viewer_operator_id or resolved_op_id
            session_gucs = _read_w63_session_gucs(cur)
            is_shield = _caller_is_designated_shield_seat(
                cur,
                tenant_id=tid,
                raw_handle=viewer_ref,
                actor=actor,
                operator_id=effective_op_id,
                session_gucs=session_gucs,
            )
            if include_lifted:
                cur.execute(
                    "SELECT hold_id, scope, placed_by, placed_at, lifted_at "
                    "FROM spine.legal_holds "
                    "WHERE tenant_id = %s "
                    "ORDER BY (lifted_at IS NULL) DESC, placed_at DESC, hold_id DESC",
                    (tid,),
                )
            else:
                cur.execute(
                    "SELECT hold_id, scope, placed_by, placed_at, lifted_at "
                    "FROM spine.legal_holds "
                    "WHERE tenant_id = %s AND lifted_at IS NULL "
                    "ORDER BY placed_at DESC, hold_id DESC",
                    (tid,),
                )
            raw_rows = cur.fetchall()
            if not raw_rows:
                return []

            parsed_rows: list[tuple[str, dict[str, Any] | None, str, Any, Any]] = []
            direct_card_ids: set[str] = set()
            report_ids_needed: set[str] = set()
            person_refs_needed: set[str] = set()
            for r in raw_rows:
                hid = str(r[0])
                raw_scope = r[1]
                placed_by = str(r[2])
                placed_at = r[3]
                lifted_at = r[4]
                try:
                    valid_scope: dict[str, Any] | None = validate_legal_hold_scope(raw_scope)
                except ValueError:
                    valid_scope = None
                parsed_rows.append((hid, valid_scope, placed_by, placed_at, lifted_at))
                if valid_scope is not None:
                    kind = valid_scope["kind"]
                    if kind == "card":
                        direct_card_ids.add(valid_scope["card_id"])
                    elif kind == "report":
                        report_ids_needed.add(valid_scope["report_id"])
                    elif kind == "person":
                        person_refs_needed.add(valid_scope["person_ref"])

            report_to_card: dict[str, str] = {}
            if report_ids_needed:
                cur.execute(
                    "SELECT report_id, card_id FROM spine.reports "
                    "WHERE tenant_id = %s AND report_id = ANY(%s::uuid[])",
                    (tid, sorted(report_ids_needed)),
                )
                for rep_id_raw, card_id_raw in cur.fetchall():
                    cid_s = _canonical_uuid(card_id_raw, "card_id")
                    report_to_card[_canonical_uuid(rep_id_raw, "report_id")] = cid_s
                    direct_card_ids.add(cid_s)

            person_to_cards: dict[str, list[str]] = {}
            for pref in sorted(person_refs_needed):
                pcards = _resolve_scope_cards(cur, tid, {"kind": "person", "person_ref": pref})
                person_to_cards[pref] = pcards
                for pc in pcards:
                    direct_card_ids.add(_canonical_uuid(pc, "card_id"))

            hidden_cards = _elevated_implicated_card_ids(
                cur,
                tenant_id=tid,
                card_ids=sorted(direct_card_ids),
                raw_handle=viewer_ref,
                actor=actor,
                operator_id=effective_op_id,
                session_gucs=session_gucs,
            )

            visible_holds: list[dict[str, Any]] = []
            for hid, valid_scope, placed_by, placed_at, lifted_at in parsed_rows:
                if valid_scope is None:
                    if not is_shield:
                        continue
                    out_scope: dict[str, Any] = {"kind": "unknown"}
                else:
                    kind = valid_scope["kind"]
                    if kind == "card":
                        if valid_scope["card_id"] in hidden_cards:
                            continue
                        out_scope = dict(valid_scope)
                    elif kind == "report":
                        rcard = report_to_card.get(valid_scope["report_id"])
                        if rcard is not None and rcard in hidden_cards:
                            continue
                        out_scope = dict(valid_scope)
                    elif kind == "person":
                        is_self = _is_genuine_self_lift(
                            cur,
                            tenant_id=tid,
                            placed_by=placed_by,
                            raw_handle=viewer_ref,
                            actor=actor,
                            operator_id=effective_op_id,
                            session_gucs=session_gucs,
                        )
                        # Person-scoped holds are shield-only: completely omit from
                        # non-shield seats unless genuine self-lift (zero existence
                        # or identity disclosure).
                        if not is_shield and not is_self:
                            continue
                        pcards = person_to_cards.get(valid_scope["person_ref"], [])
                        visible_pcards = [
                            c
                            for c in pcards
                            if _canonical_uuid(c, "card_id") not in hidden_cards
                        ]
                        # Enforce World-0 vs World-1 indistinguishability AND zero
                        # W6-3 bypass for implicated shield seats (R2 P0-2 / P0-3,
                        # R3 P0-R2-1): omit any person hold with zero visible cards
                        # unless genuine self-lift, regardless of `is_shield`. Once
                        # the hold survives that gate, branch solely on `is_shield`
                        # (never on whether any hidden card exists) so World 0 and
                        # World 1 produce byte-identical output across all 4 quadrants.
                        if not visible_pcards and not is_self:
                            continue
                        if is_shield:
                            out_scope = {
                                "kind": "person",
                                "person_ref": valid_scope["person_ref"],
                                "person_ref_redacted": False,
                            }
                        else:
                            out_scope = {
                                "kind": "person",
                                "person_ref_redacted": True,
                            }
                    else:
                        out_scope = {"kind": "tenant"}
                visible_holds.append(
                    {
                        "hold_id": hid,
                        "tenant_id": tid,
                        "scope": out_scope,
                        "placed_by": placed_by,
                        "placed_at": placed_at,
                        "lifted_at": lifted_at,
                        "active": lifted_at is None,
                    }
                )
    return visible_holds


def list_retention_clocks(
    conn,
    *,
    tenant_id: str,
    viewer_ref: str,
    viewer_operator_id: str | None = None,
    card_id: str | None = None,
) -> list[dict[str, Any]]:
    """List retention clocks and open pauses visible to `viewer_ref` with W6-3 filtering."""
    return _read_retention_clocks(
        conn,
        tenant_id=tenant_id,
        viewer_ref=viewer_ref,
        viewer_operator_id=viewer_operator_id,
        card_id=card_id,
    )["clocks"]


def page_retention_clocks(
    conn,
    *,
    tenant_id: str,
    viewer_ref: str,
    viewer_operator_id: str | None = None,
    card_id: str | None = None,
    after: tuple[datetime, str] | None = None,
    keep_clock_id: str | None = None,
) -> dict[str, Any]:
    """`CLOCK_PAGE_SIZE` clocks of `list_retention_clocks`, from the first one past `after`.

    `total` and `before` count what this seat may see (W6-3), never what is hidden.
    `kept` is `keep_clock_id` when the seat may see it and it is not on the page.
    """
    return _read_retention_clocks(
        conn,
        tenant_id=tenant_id,
        viewer_ref=viewer_ref,
        viewer_operator_id=viewer_operator_id,
        card_id=card_id,
        page=(after, keep_clock_id),
    )


def clock_page_cursor(expires_at: datetime, clock_id: str) -> str:
    """A clock's place in the list. The place, not the row: a resume moves the row."""
    at = _require_aware_utc(expires_at, "expires_at")
    return f"{at.replace(tzinfo=None).isoformat(timespec='microseconds')}Z_{clock_id}"


def parse_clock_page_cursor(raw: str) -> tuple[datetime, str]:
    """Read what `clock_page_cursor` wrote, or raise `ValueError`."""
    match = _CLOCK_CURSOR_RE.fullmatch(raw)
    if match is None:
        raise ValueError("not the cursor of a page of retention clocks")
    return datetime.fromisoformat(match[1]).replace(tzinfo=timezone.utc), match[2]


def _read_retention_clocks(
    conn,
    *,
    tenant_id: str,
    viewer_ref: str,
    viewer_operator_id: str | None,
    card_id: str | None,
    page: tuple[tuple[datetime, str] | None, str | None] | None = None,
) -> dict[str, Any]:
    nothing = {"clocks": [], "total": 0, "before": 0, "next_after": None, "kept": None}
    tid = _canonical_uuid(tenant_id, "tenant_id")
    filter_card = _canonical_uuid(card_id, "card_id") if card_id is not None else None
    _assert_read_committed_attr(conn, action="list_retention_clocks")
    with conn.transaction():
        with conn.cursor() as cur:
            _assert_read_committed_server(cur, action="list_retention_clocks")
            assert_session_tenant(cur, tid)
            actor, resolved_op_id = _require_campus_role(
                conn,
                cur,
                tenant_id=tid,
                handle=viewer_ref,
                roles=HOLD_OPERATOR_ROLES,
                action="list retention clocks",
            )
            effective_op_id = viewer_operator_id or resolved_op_id
            session_gucs = _read_w63_session_gucs(cur)
            is_shield = _caller_is_designated_shield_seat(
                cur,
                tenant_id=tid,
                raw_handle=viewer_ref,
                actor=actor,
                operator_id=effective_op_id,
                session_gucs=session_gucs,
            )
            cur.execute(
                "SELECT clock_id, subject_ref, data_class, policy_ref, expires_at, state "
                "FROM spine.retention_clocks "
                "WHERE tenant_id = %s "
                "ORDER BY expires_at ASC, clock_id ASC",
                (tid,),
            )
            clock_rows = cur.fetchall()
            if not clock_rows:
                return nothing

            report_ids: set[str] = set()
            direct_card_ids: set[str] = set()
            parsed_clocks: list[tuple[str, str, str | None, str | None, str, str, Any, str]] = []
            for r in clock_rows:
                clk_id = str(r[0])
                subj = str(r[1])
                rep_id = parse_report_subject_ref(subj)
                direct_cid = parse_card_subject_ref(subj) if rep_id is None else None
                if rep_id is not None:
                    report_ids.add(rep_id)
                if direct_cid is not None:
                    direct_card_ids.add(direct_cid)
                parsed_clocks.append(
                    (clk_id, subj, rep_id, direct_cid, str(r[2]), str(r[3]), r[4], str(r[5]))
                )

            report_to_card: dict[str, str] = {}
            if report_ids:
                cur.execute(
                    "SELECT report_id, card_id FROM spine.reports "
                    "WHERE tenant_id = %s AND report_id = ANY(%s::uuid[])",
                    (tid, sorted(report_ids)),
                )
                for rep_raw, card_raw in cur.fetchall():
                    report_to_card[_canonical_uuid(rep_raw, "report_id")] = _canonical_uuid(
                        card_raw, "card_id"
                    )

            candidate_cards = sorted(set(report_to_card.values()) | direct_card_ids)
            if filter_card is not None and filter_card not in candidate_cards:
                candidate_cards.append(filter_card)
            hidden_cards = _elevated_implicated_card_ids(
                cur,
                tenant_id=tid,
                card_ids=candidate_cards,
                raw_handle=viewer_ref,
                actor=actor,
                operator_id=effective_op_id,
                session_gucs=session_gucs,
                # A page locks only what it shows (below): with a share lock on every card of
                # the campus, no report could be routed while somebody looked at this screen.
                lock=page is None,
            )

            visible_clocks: list[tuple[str, str, str | None, str | None, str, str, Any, str]] = []
            for clk_id, subj, rep_id, direct_cid, data_class, policy_ref, expires_at, state in parsed_clocks:
                cid_resolved = (
                    report_to_card.get(rep_id)
                    if rep_id is not None
                    else direct_cid
                )
                if cid_resolved is None:
                    if filter_card is not None or not is_shield:
                        continue
                else:
                    if cid_resolved in hidden_cards:
                        continue
                    if filter_card is not None and cid_resolved != filter_card:
                        continue
                visible_clocks.append(
                    (clk_id, subj, rep_id, cid_resolved, data_class, policy_ref, expires_at, state)
                )

            if not visible_clocks:
                return nothing

            # Cut after the W6-3 filter: a page is full, and its counts are true, for this seat.
            total, before, next_after, kept_id = len(visible_clocks), 0, None, None
            if page is not None:
                after, keep_id = page
                while True:
                    total = len(visible_clocks)
                    if after is not None:
                        # In UTC: Python calls no time in an hour that a clock change repeats equal to
                        # the same instant in another zone, and would never come to compare the ids.
                        before = sum((c[6].astimezone(timezone.utc), c[0]) <= after for c in visible_clocks)
                    cut = visible_clocks[before : before + CLOCK_PAGE_SIZE]
                    kept = [c for c in visible_clocks if c[0] == keep_id and c not in cut]
                    # Judged again under the locks: a card elevated since the first look goes, and
                    # the page is cut anew. It ends, because every round takes a clock away.
                    with conn.transaction() as locks:
                        hidden_now = _elevated_implicated_card_ids(
                            cur,
                            tenant_id=tid,
                            card_ids=sorted({c[3] for c in cut + kept if c[3] is not None}),
                            raw_handle=viewer_ref,
                            actor=actor,
                            operator_id=effective_op_id,
                            session_gucs=session_gucs,
                        )
                        if hidden_now:
                            # This round's locks go back first: the next round's cards would
                            # else be locked after reports, against the canonical order.
                            raise psycopg.Rollback(locks)
                    if not hidden_now:
                        break
                    visible_clocks = [c for c in visible_clocks if c[3] not in hidden_now]
                if before + len(cut) < total:
                    next_after = clock_page_cursor(cut[-1][6], cut[-1][0])
                kept_id = keep_id if kept else None
                visible_clocks = cut + kept

            vis_clock_ids = [c[0] for c in visible_clocks]
            vis_report_ids = sorted({c[2] for c in visible_clocks if c[2] is not None})
            shredded_reports: set[str] = set()
            if vis_report_ids:
                cur.execute(
                    "SELECT r.report_id, "
                    "       COUNT(d.dek_id) > 0 "
                    "       AND COUNT(d.dek_id) FILTER (WHERE d.shredded_at IS NULL) = 0 "
                    "FROM spine.reports r "
                    "JOIN spine.dek_registry d "
                    "  ON d.tenant_id = r.tenant_id "
                    " AND d.card_id = r.card_id "
                    " AND COALESCE(NULLIF(d.person_ref, ''), 'anonymous') "
                    "     = COALESCE(NULLIF(r.reporter_ref, ''), 'anonymous') "
                    "WHERE r.tenant_id = %s AND r.report_id = ANY(%s::uuid[]) "
                    "GROUP BY r.report_id",
                    (tid, vis_report_ids),
                )
                for rep_raw, is_shredded in cur.fetchall():
                    if is_shredded:
                        shredded_reports.add(_canonical_uuid(rep_raw, "report_id"))
            cur.execute(
                "SELECT pause_id, clock_id, cause, paused_at "
                "FROM spine.retention_pauses "
                "WHERE tenant_id = %s AND clock_id = ANY(%s::uuid[]) "
                "  AND resumed_at IS NULL "
                "ORDER BY paused_at ASC, pause_id ASC",
                (tid, vis_clock_ids),
            )
            pauses_by_clock: dict[str, list[tuple[str, str, Any]]] = {}
            for p_id, c_id, cause, paused_at in cur.fetchall():
                pauses_by_clock.setdefault(str(c_id), []).append(
                    (str(p_id), str(cause), paused_at)
                )

            out: list[dict[str, Any]] = []
            for clk_id, subj, rep_id, cid_resolved, data_class, policy_ref, expires_at, state in visible_clocks:
                open_pauses_out: list[dict[str, Any]] = []
                for pid_s, cause, paused_at in pauses_by_clock.get(clk_id, []):
                    if cid_resolved is not None:
                        _has_ev, is_worker, paused_by = _pause_event_details(
                            cur, tid, cid_resolved, pid_s
                        )
                    else:
                        is_worker, paused_by = False, None
                    open_pauses_out.append(
                        {
                            "pause_id": pid_s,
                            "cause": cause,
                            "paused_by": paused_by,
                            "paused_at": paused_at,
                            "is_worker_pause": is_worker,
                        }
                    )
                out.append(
                    {
                        "clock_id": clk_id,
                        "tenant_id": tid,
                        "card_id": cid_resolved,
                        "report_id": rep_id,
                        "subject_ref": subj,
                        "data_class": data_class,
                        "policy_ref": policy_ref,
                        "state": state,
                        "expires_at": expires_at,
                        "shredded": bool(rep_id is not None and rep_id in shredded_reports),
                        "open_pauses": open_pauses_out,
                    }
                )
    return {
        "clocks": [c for c in out if c["clock_id"] != kept_id],
        "total": total,
        "before": before,
        "next_after": next_after,
        "kept": next((c for c in out if c["clock_id"] == kept_id), None),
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
        pref = scope["person_ref"]
        cur.execute(
            "SELECT DISTINCT card_id FROM spine.reports "
            "WHERE tenant_id = %s "
            "AND (reporter_ref = %s "
            "     OR (%s = 'anonymous' "
            "         AND (reporter_ref IS NULL OR reporter_ref = ''))) "
            "ORDER BY card_id",
            (tenant_id, pref, pref),
        )
        return [str(r[0]) for r in cur.fetchall()]
    if kind == "tenant":
        cur.execute(
            "SELECT DISTINCT r.card_id FROM spine.reports r "
            "WHERE r.tenant_id = %s ORDER BY r.card_id",
            (tenant_id,),
        )
        return [str(r[0]) for r in cur.fetchall()]
    raise ValueError(f"unsupported scope kind {kind!r}")


def place_legal_hold(
    conn,
    *,
    tenant_id: str,
    scope: dict[str, Any],
    placed_by: str,
    reason: str,
    two_person_review: dict[str, Any] | None = None,
    now: datetime | None = None,
    shield_only_person_holds: bool = False,
) -> dict[str, Any]:
    """Place an institutional legal hold and seal `retention.hold_placed`."""
    tid = _canonical_uuid(tenant_id, "tenant_id")
    clean_scope = validate_legal_hold_scope(scope)
    require_visible_single_line(
        reason,
        empty_message="placing a legal hold requires a non-blank reason",
        field="reason",
    )
    if two_person_review is not None and not isinstance(two_person_review, dict):
        raise ValueError(
            "two_person_review must be a JSON object (dict) or None"
        )
    at = _optional_now_utc(now, "now")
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
            if shield_only_person_holds and clean_scope["kind"] == "person":
                session_gucs = _read_w63_session_gucs(cur)
                if not _caller_is_designated_shield_seat(
                    cur,
                    tenant_id=tid,
                    raw_handle=placed_by,
                    actor=actor,
                    operator_id=actor_op_id,
                    session_gucs=session_gucs,
                ):
                    raise PermissionError(
                        f"operator {actor!r} is not authorized to place a "
                        f"person-scoped legal hold on tenant {tid}: requires "
                        "an active designated shield seat"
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
            cur.execute(
                "INSERT INTO spine.legal_holds "
                "(tenant_id, scope, placed_by, two_person_review, placed_at) "
                "VALUES (%s, %s, %s, %s, %s) "
                "RETURNING hold_id, placed_at",
                (
                    tid,
                    json.dumps(clean_scope),
                    actor,
                    json.dumps(two_person_review) if two_person_review is not None else None,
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
            # One event a card, in one statement: one wait, not one a card.
            # Their text is the same and its reason may be long: sent once.
            if visible_cards:
                cur.execute(
                    "INSERT INTO spine.event_staging "
                    "(tenant_id, card_id, literal, payload, created_at) "
                    "SELECT %s::uuid, c.card_id, 'retention.hold_placed', %s::jsonb, "
                    "clock_timestamp() FROM unnest(%s::uuid[]) "
                    "WITH ORDINALITY AS c(card_id, n) ORDER BY c.n",
                    (tid, json.dumps(payload), visible_cards),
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
    shield_only_person_holds: bool = False,
) -> dict[str, Any]:
    """Lift an active legal hold and seal `retention.hold_lifted`."""
    tid = _canonical_uuid(tenant_id, "tenant_id")
    hid = _canonical_uuid(hold_id, "hold_id")
    require_visible_single_line(
        reason,
        empty_message="lifting a legal hold requires a non-blank reason",
        field="reason",
    )
    at = _optional_now_utc(now, "now")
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
            session_gucs = _read_w63_session_gucs(cur)
            if (
                shield_only_person_holds
                and scope_is_valid
                and valid_scope["kind"] == "person"
            ):
                if not _caller_is_designated_shield_seat(
                    cur,
                    tenant_id=tid,
                    raw_handle=lifted_by,
                    actor=actor,
                    operator_id=actor_op_id,
                    session_gucs=session_gucs,
                ) and not _is_genuine_self_lift(
                    cur,
                    tenant_id=tid,
                    placed_by=hold_placed_by,
                    raw_handle=lifted_by,
                    actor=actor,
                    operator_id=actor_op_id,
                    session_gucs=session_gucs,
                ):
                    raise LookupError(f"no legal hold {hid!r} in tenant {tid}")
            try:
                cards = _resolve_scope_cards(cur, tid, valid_scope)
            except LookupError:
                cards = []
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
            # One event a card, in one statement: one wait, not one a card.
            # Their text is the same and its reason may be long: sent once.
            if visible_cards:
                cur.execute(
                    "INSERT INTO spine.event_staging "
                    "(tenant_id, card_id, literal, payload, created_at) "
                    "SELECT %s::uuid, c.card_id, 'retention.hold_lifted', %s::jsonb, "
                    "clock_timestamp() FROM unnest(%s::uuid[]) "
                    "WITH ORDINALITY AS c(card_id, n) ORDER BY c.n",
                    (tid, json.dumps(payload), visible_cards),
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
    if not isinstance(cause, str) or cause not in PAUSE_CAUSES:
        raise ValueError(
            f"invalid pause cause {cause!r}; expected one of {sorted(PAUSE_CAUSES)}"
        )
    require_visible_single_line(
        reason,
        empty_message="pausing a retention clock requires a non-blank reason",
        field="reason",
    )
    at = _optional_now_utc(now, "now")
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
    at = _optional_now_utc(now, "now")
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


def _pause_event_details(
    cur, tenant_id: str, card_id: str, pause_id: str
) -> tuple[bool, bool, str | None]:
    """Return `(event_exists, managed_by_worker, paused_by)` for `pause_id` on `card_id`.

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
        return False, False, None
    is_worker = all(
        len(r) >= 3
        and r[0] == "system_job"
        and r[1] == WORKER_ACTOR_REF
        and r[2] == WORKER_ACTOR_REF
        for r in all_rows
    )
    if is_worker:
        return True, True, WORKER_ACTOR_REF
    first_ref = all_rows[0][1] if len(all_rows[0]) >= 2 and isinstance(all_rows[0][1], str) else None
    return True, False, first_ref


def _pause_event_info(cur, tenant_id: str, card_id: str, pause_id: str) -> tuple[bool, bool]:
    """Return `(event_exists, managed_by_worker)` for `pause_id` on `card_id`."""
    has_event, is_worker, _paused_by = _pause_event_details(
        cur, tenant_id, card_id, pause_id
    )
    return has_event, is_worker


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
        pol = cur.fetchone()
        if pol is None:
            return 0
        policy_ref, secs = pol[0], int(pol[1])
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

    attached = 0
    for report_id, received_at, provenance_time in missing:
        rid_s = str(report_id)
        try:
            subject = report_subject_ref(rid_s)
            clock_start = _backfill_clock_start(received_at, provenance_time)
            expires_at = _add_timedelta_checked(
                clock_start, timedelta(seconds=secs), name="retention_clock.expires_at"
            )
            with conn.transaction():
                with conn.cursor() as cur:
                    assert_session_tenant(cur, tenant_id)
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

    # 2c. A contest the queue could not file, set aside for a named human. It is unanswered
    #     like any other; it has no appeal id yet, so `appeal_ids` does not name it.
    if _set_aside_appeal_covers(cur, tenant_id=tenant_id, card_id=card_id_lower):
        reasons.append("active_appeal")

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
    #    confession, or quarantined), any in-flight `harm_correction` notice,
    #    any open `restore_reach_tasks` on a `harm_correction` notice, OR any
    #    ended `harm_correction` notice whose `confession_told_first` still
    #    holds unreached harmed people (W3, F2).
    cur.execute(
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
        "    WHERE q.tenant_id = %s AND q.staging_row->>'card_id' = %s "
        "      AND q.staging_row->>'literal' = 'correction.issued' "
        "      AND CASE WHEN jsonb_typeof(q.staging_row->'payload'->'harmed_recipients') = 'array' "
        "               THEN jsonb_array_length(q.staging_row->'payload'->'harmed_recipients') > 0 "
        "               ELSE true END "
        "      AND q.reconciled_at IS NULL"
        "  ) OR EXISTS ("
        "    SELECT 1 FROM spine.notices n "
        "    WHERE n.tenant_id = %s AND n.card_id = %s::uuid "
        "      AND n.harm_correction "
        "      AND n.state NOT IN ('withdrawn', 'rejected', 'expired', "
        "                          'dispatch_expired', 'notice_resolved')"
        "  ) OR EXISTS ("
        "    SELECT 1 FROM spine.restore_reach_tasks t "
        "    JOIN spine.notices n "
        "      ON n.tenant_id = t.tenant_id AND n.notice_id = t.notice_id "
        "    WHERE t.tenant_id = %s AND n.card_id = %s::uuid "
        "      AND n.harm_correction AND t.resolved_at IS NULL"
        "  )"
        ")",
        (
            tenant_id, card_id,
            tenant_id, card_id,
            tenant_id, card_id,
            tenant_id, card_id,
            tenant_id, card_id,
        ),
    )
    hc_row = cur.fetchone()
    if hc_row is not None and bool(hc_row[0]):
        reasons.append("active_harm_correction")
    else:
        cur.execute(
            "SELECT DISTINCT n.notice_id::text "
            "FROM spine.notices n "
            "WHERE n.tenant_id = %s AND n.card_id = %s::uuid "
            "  AND n.harm_correction "
            "  AND (n.state IN ('expired', 'dispatch_expired', 'notice_resolved') "
            "       OR EXISTS ("
            "           SELECT 1 FROM spine.events e "
            "           WHERE e.tenant_id = n.tenant_id "
            "             AND e.card_id = n.card_id "
            "             AND e.literal IN ('notice.resolved', 'notice.expired') "
            "             AND e.payload->>'notice_id' = n.notice_id::text"
            "       ))",
            (tenant_id, card_id),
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
    raw_tid = tenant_id.strip() if isinstance(tenant_id, str) else str(tenant_id)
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
