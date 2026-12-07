"""Transactional known-ID outcomes for the six fictional operator triage acts.

Implements issue #619 under delegated decisions DD-051, DD-052 and DD-053 and
founder ruling 312 (PRODUCT_RULINGS.md:1496):
  - One outer PostgreSQL transaction commits the triage writer's effect and
    its witnessed command outcome atomically (or commits a domain writer 409
    refusal after rolling back the writer's savepoint).
  - Nothing is stored for 401, 422, flat 404, 5xx, commit abort, or house-fault
    tenancy-context 409 (`TenancyContextError`).
  - Four command-id refusals write nothing: malformed ID, same ID reused for a
    different route/target/body, same ID past its retention window, and a
    second concurrent request under the same ID at the same moment.
  - Retention is bounded by append-only registered windows; expired rows are
    scrubbed via UPDATE by the worker (no DELETE on spine.*, no SECURITY
    DEFINER).
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import json
import re
from typing import Callable, Literal
import unicodedata
from uuid import RFC_4122, UUID

import psycopg

from packages.spine.tenancy import TenancyContextError, assert_session_tenant


#: Strictly canonical 36-character hyphenated UUID syntax.
_UUID_RE = re.compile(
    r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-"
    r"[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$"
)

#: The six declared triage operations (DD-051).
OPERATIONS = frozenset({
    "handoff-confirm",
    "ratify",
    "not-campus",
    "stale-resolve",
    "audience-discharge",
    "notice-resolve",
})

#: Deferred card-hold constraints raised at outer commit; never stored as
#: writer refusals (DD-052).
_HOUSE_HOLD_CONSTRAINTS = frozenset({
    "card_hold_consistency",
    "card_hold_context",
})


class Unavailable(Exception):
    """The ID has no currently visible, usable outcome."""


class WindowUnavailable(Unavailable):
    """The ID is outside any active/replay retention window."""


class BindingConflict(Exception):
    """A currently visible ID is already bound to a different request."""


class ConcurrentCommand(Exception):
    """Another request under the same command ID is currently in flight."""


class TargetUnavailable(Exception):
    """The requested target is not readable in this campus (flat 404)."""

    def __init__(self, detail: str):
        super().__init__(detail)
        self.detail = detail


@dataclass(frozen=True)
class Outcome:
    command_id: UUID
    card_id: UUID
    operation: str
    state: Literal["committed", "refused"]


@dataclass(frozen=True)
class Submission:
    outcome: Outcome
    status_code: int
    body: dict


def command_issued_at(command_id: UUID) -> datetime:
    """Read the immutable millisecond timestamp in a standard RFC 9562 UUIDv7."""
    if command_id.version != 7 or command_id.variant != RFC_4122:
        raise ValueError("command_id must be a standard UUIDv7")
    epoch = datetime(1970, 1, 1, tzinfo=timezone.utc)
    try:
        return epoch + timedelta(milliseconds=command_id.int >> 80)
    except OverflowError as exc:
        raise ValueError("command_id timestamp is unrepresentable") from exc


def parse_command_id(raw: str) -> UUID:
    """Strictly parse a canonical 36-char hyphenated UUIDv7 string."""
    if not isinstance(raw, str) or not _UUID_RE.fullmatch(raw):
        raise ValueError("malformed command_id")
    identifier = UUID(raw)
    command_issued_at(identifier)
    return identifier


def request_fingerprint(operation: str, target: dict, body: dict) -> bytes:
    """Deterministic SHA-256 digest binding route, target, and request body."""
    canonical = json.dumps(
        [operation, target, body], sort_keys=True, separators=(",", ":"),
    ).encode("utf-8")
    return sha256(canonical).digest()


def _is_ignorable_edge(ch: str) -> bool:
    return ch.isspace() or unicodedata.category(ch) in ("Cf", "Zs", "Cc")


def _strip_format_and_edges(value: str) -> str:
    """NFKC-normalize, strip Unicode format chars (Cf), and trim edge
    whitespace/control/Zs."""
    normalized = unicodedata.normalize("NFKC", value)
    no_cf = "".join(ch for ch in normalized if unicodedata.category(ch) != "Cf")
    start = 0
    end = len(no_cf)
    while start < end and _is_ignorable_edge(no_cf[start]):
        start += 1
    while end > start and _is_ignorable_edge(no_cf[end - 1]):
        end -= 1
    return no_cf[start:end]


def _normalize_ref_handle(value: str) -> str:
    return _strip_format_and_edges(value).casefold()


def _parse_ref_uuid(value: str) -> UUID | None:
    cleaned = _strip_format_and_edges(value).casefold()
    while True:
        prev = cleaned
        if cleaned.startswith("{") and cleaned.endswith("}"):
            cleaned = _strip_format_and_edges(cleaned[1:-1]).casefold()
        for prefix in ("urn:uuid:", "uuid:"):
            if cleaned.startswith(prefix):
                cleaned = _strip_format_and_edges(cleaned[len(prefix):]).casefold()
        if cleaned == prev:
            break
    if not cleaned:
        return None
    try:
        return UUID(cleaned)
    except (ValueError, AttributeError, TypeError):
        return None


def _canonical_operator_id(operator_id: str | UUID) -> str:
    try:
        return str(UUID(str(operator_id)))
    except (ValueError, AttributeError, TypeError):
        raise Unavailable from None


def _try_canonical_tenant_id(tenant_id: str | UUID) -> str:
    try:
        return str(UUID(str(tenant_id).strip()))
    except (ValueError, AttributeError, TypeError):
        return str(tenant_id)


def _ref_implicates_operator(
    ref: str, *, normalized_handle: str, operator_uuid: UUID | None,
) -> bool:
    if not isinstance(ref, str):
        return False
    if normalized_handle and _normalize_ref_handle(ref) == normalized_handle:
        return True
    if operator_uuid is not None:
        parsed = _parse_ref_uuid(ref)
        if parsed is not None and parsed == operator_uuid:
            return True
    return False


def _prepare(
    cur, tenant_id: str, operator_id: str, command_id: UUID, *, lock: bool,
) -> str:
    operator_id = _canonical_operator_id(operator_id)
    tenant_id = _try_canonical_tenant_id(tenant_id)
    assert_session_tenant(cur, tenant_id)
    tenant_id = str(UUID(str(tenant_id).strip()))
    cur.execute(
        "SELECT 1 FROM spine.tenants WHERE tenant_id = %s AND synthetic FOR SHARE",
        (tenant_id,),
    )
    if cur.fetchone() is None:
        raise Unavailable
    cur.execute(
        "SELECT handle FROM spine.operators "
        "WHERE tenant_id = %s AND operator_id = %s AND active FOR SHARE",
        (tenant_id, operator_id),
    )
    operator = cur.fetchone()
    if operator is None:
        raise Unavailable
    if lock:
        cur.execute(
            "SELECT pg_try_advisory_xact_lock(hashtextextended(%s, 0))",
            (f"operator_command:{tenant_id}:{operator_id}:{command_id}",),
        )
        if not cur.fetchone()[0]:
            raise ConcurrentCommand
    return operator[0]


def _window(cur, tenant_id: str, command_id: UUID) -> tuple[bool, datetime]:
    tenant_id = _try_canonical_tenant_id(tenant_id)
    issued_at = command_issued_at(command_id)
    cur.execute(
        "SELECT clock_timestamp() < issue_until, replay_until "
        "FROM spine.operator_command_windows "
        "WHERE tenant_id = %s AND issue_from <= %s AND %s < issue_until "
        "AND %s <= clock_timestamp() + interval '1 second' "
        "AND clock_timestamp() < replay_until",
        (tenant_id, issued_at, issued_at, issued_at),
    )
    row = cur.fetchone()
    if row is None:
        raise WindowUnavailable
    return row


def _visible_card(
    cur,
    tenant_id: str,
    card_id: str,
    handle: str,
    operator_id: str,
    *,
    lock_card: bool = False,
) -> None:
    """Ruling 312 live card entitlement with 0038's W6-3 implicated_refs guard.

    When `lock_card=True` (first-submission writes for the five parent-first
    operations: `handoff-confirm`, `ratify`, `not-campus`, `audience-discharge`,
    `notice-resolve`), locks the parent `spine.cards` row with `FOR UPDATE` in
    canonical parent-first lock order so concurrent `route_card` or
    shield/implication updates serialize cleanly without lock-upgrade deadlocks
    or W6-3 TOCTOU races.

    `stale-resolve` is the sole child-first writer (`escalation.resolve_stale_task`
    locks `spine.escalation_tasks` -> `spine.cards` in `escalation.py:511-536`),
    so `submit()` passes `lock_card=False` pre-write for `stale-resolve` to avoid
    an AB-BA deadlock (`40P01`) against direct `stale-resolve` callers without
    `X-Command-Id`. Post-write `_visible_card(..., lock_card=False)` still runs
    on both committed and refused branches before storing any command outcome,
    rolling back the outer transaction to flat 404 on concurrent W6-3 races.
    Read and replay paths also keep `lock_card=False`.
    """
    tenant_id = _try_canonical_tenant_id(tenant_id)
    lock_clause = " FOR UPDATE" if lock_card else ""
    cur.execute(
        "SELECT c.implicated_refs, "
        "       EXISTS (SELECT 1 FROM spine.reports e "
        "               WHERE e.tenant_id = c.tenant_id "
        "                 AND e.card_id = c.card_id "
        "                 AND e.shield_level = 'elevated') "
        "FROM spine.cards c "
        f"WHERE c.tenant_id = %s AND c.card_id = %s{lock_clause}",
        (tenant_id, card_id),
    )
    row = cur.fetchone()
    if row is None:
        raise Unavailable
    implicated_refs, elevated = row
    if elevated and implicated_refs:
        normalized_handle = _normalize_ref_handle(handle)
        operator_uuid = _parse_ref_uuid(str(operator_id))
        for ref in implicated_refs:
            if ref is not None and _ref_implicates_operator(
                ref,
                normalized_handle=normalized_handle,
                operator_uuid=operator_uuid,
            ):
                raise Unavailable


def _recorded(
    cur,
    tenant_id: str,
    operator_id: str,
    handle: str,
    command_id: UUID,
    deadline: datetime,
) -> tuple[Submission, bytes] | None:
    tenant_id = _try_canonical_tenant_id(tenant_id)
    operator_id = _canonical_operator_id(operator_id)
    cur.execute(
        "SELECT operator_id, card_id, operation, request_digest, state, "
        "response_status, response_body, expires_at "
        "FROM spine.operator_commands "
        "WHERE tenant_id = %s AND command_id = %s",
        (tenant_id, command_id),
    )
    row = cur.fetchone()
    if row is None:
        return None
    (owner, card_id, operation, digest, state,
     response_status, response_body, expires_at) = row
    if state == "expired":
        raise WindowUnavailable
    if str(owner) != operator_id:
        raise Unavailable
    _visible_card(cur, tenant_id, str(card_id), handle, operator_id, lock_card=False)
    cur.execute(
        "SELECT clock_timestamp() < %s AND clock_timestamp() < %s",
        (deadline, expires_at),
    )
    if not cur.fetchone()[0]:
        raise WindowUnavailable
    outcome = Outcome(command_id, card_id, operation, state)
    return Submission(outcome, int(response_status), dict(response_body)), bytes(digest)


def submit(
    conn,
    *,
    tenant_id: str,
    operator_id: str,
    command_id: UUID,
    operation: str,
    target: dict,
    body: dict,
    resolve_card: Callable[[object], str],
    write: Callable[[str], dict],
    refusal_exceptions: tuple[type[BaseException], ...],
    format_refusal: Callable[[Exception], str],
) -> Submission:
    """Execute one triage act and commit its outcome atomically in one tx."""
    if operation not in OPERATIONS:
        raise ValueError(f"unsupported operator command operation: {operation!r}")
    tenant_id = _try_canonical_tenant_id(tenant_id)
    operator_id = _canonical_operator_id(operator_id)
    fingerprint = request_fingerprint(operation, target, body)
    try:
        with conn.transaction(), conn.cursor() as cur:
            cur.execute("SET TRANSACTION ISOLATION LEVEL READ COMMITTED")
            handle = _prepare(cur, tenant_id, operator_id, command_id, lock=True)
            accepting, deadline = _window(cur, tenant_id, command_id)
            recorded = _recorded(
                cur, tenant_id, operator_id, handle, command_id, deadline,
            )
            if recorded is not None:
                submission, previous = recorded
                if previous != fingerprint:
                    raise BindingConflict
                return submission
            if not accepting:
                raise WindowUnavailable
            card_id = resolve_card(cur)
            # Five operations (handoff-confirm, ratify, not-campus,
            # audience-discharge, notice-resolve) are parent-first on
            # spine.cards, so FOR UPDATE preserves canonical lock order.
            # stale-resolve is the sole child-first writer
            # (escalation.resolve_stale_task locks spine.escalation_tasks ->
            # spine.cards in escalation.py:511-536), so locking spine.cards
            # pre-write would AB-BA deadlock (40P01) against direct callers.
            # Post-write _visible_card(..., lock_card=False) below still
            # rolls back the outer tx to flat 404 on concurrent W6-3 races.
            _visible_card(
                cur,
                tenant_id,
                card_id,
                handle,
                operator_id,
                lock_card=(operation != "stale-resolve"),
            )
            try:
                # A domain refusal may have done preliminary writes. Roll back the
                # savepoint before recording the refusal in the outer transaction.
                with conn.transaction():
                    response_body = write(handle)
            except TenancyContextError:
                # DD-052: a 409 raised for a house-fault tenancy-context check is
                # stored nowhere, like a 5xx.
                raise
            except LookupError:
                # DD-052: flat 404 is stored nowhere.
                raise
            except refusal_exceptions as exc:
                if (isinstance(exc, psycopg.errors.CheckViolation)
                        and exc.diag.constraint_name in _HOUSE_HOLD_CONSTRAINTS):
                    raise
                state: Literal["committed", "refused"] = "refused"
                status_code = 409
                response_body = {"detail": format_refusal(exc)}
            else:
                state = "committed"
                status_code = 200
            _visible_card(
                cur, tenant_id, card_id, handle, operator_id, lock_card=False,
            )
            try:
                cur.execute(
                    "INSERT INTO spine.operator_commands "
                    "(tenant_id, command_id, operator_id, card_id, operation, "
                    "request_digest, state, response_status, response_body, expires_at) "
                    "SELECT %s, %s, %s, %s, %s, %s, %s, %s, %s::jsonb, %s "
                    "WHERE clock_timestamp() < %s",
                    (tenant_id, command_id, operator_id, card_id, operation,
                     fingerprint, state, status_code, json.dumps(response_body),
                     deadline, deadline),
                )
            except psycopg.errors.CheckViolation as exc:
                if "operator command expiry refused" in str(exc):
                    raise WindowUnavailable from None
                raise
            if cur.rowcount != 1:
                raise WindowUnavailable
            return Submission(
                Outcome(command_id, UUID(str(card_id)), operation, state),
                status_code,
                response_body,
            )
    except psycopg.errors.UniqueViolation as exc:
        if exc.diag.constraint_name == "operator_commands_pkey":
            # Another operator raced concurrently under the same command_id and
            # committed first; outer tx rolled back cleanly, answer flat 404.
            raise Unavailable from None
        raise


def outcome(
    conn, *, tenant_id: str, operator_id: str, command_id: UUID,
) -> Outcome:
    """Read a visible outcome for one exact ID, with no discovery surface."""
    tenant_id = _try_canonical_tenant_id(tenant_id)
    operator_id = _canonical_operator_id(operator_id)
    with conn.transaction(), conn.cursor() as cur:
        cur.execute("SET TRANSACTION ISOLATION LEVEL READ COMMITTED")
        handle = _prepare(cur, tenant_id, operator_id, command_id, lock=False)
        _, deadline = _window(cur, tenant_id, command_id)
        recorded = _recorded(
            cur, tenant_id, operator_id, handle, command_id, deadline,
        )
        if recorded is None:
            raise Unavailable
        return recorded[0].outcome


def expire(conn, *, tenant_id: str) -> int:
    """Scrub expired command associations for the worker's tenant session."""
    tenant_id = _try_canonical_tenant_id(tenant_id)
    with conn.transaction(), conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        tenant_id = str(UUID(str(tenant_id).strip()))
        cur.execute(
            "UPDATE spine.operator_commands "
            "SET operator_id = NULL, card_id = NULL, operation = NULL, "
            "request_digest = NULL, state = 'expired', "
            "response_status = NULL, response_body = NULL, "
            "scrubbed_at = clock_timestamp() "
            "WHERE tenant_id = %s AND state <> 'expired' "
            "AND expires_at <= statement_timestamp()",
            (tenant_id,),
        )
        return cur.rowcount
