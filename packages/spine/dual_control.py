"""Phase 3 [P0] Two-person dual-control authorization engine for gravest powers.

Enforces `3_Engineering.md` section 7 & section 8 ("The gravest powers take two
humans: a send beyond the caps, a structural edit of the decision graph, a bulk
export of person-data, a capability grant"; Ruling 184) through a reusable,
fail-closed state machine persisted in `spine.dual_control_requests` (0157).

Key security invariants:
  1. Closed set of four gravest powers (`GRAVEST_POWERS`).
     - Live Phase 3A doors wired in this release: `over_cap_send`
       (`packages/spine/notify/dispatch.py` and `packages/spine/notify/send.py`,
       campus-wide `zone=None`), `bulk_person_export`
       (`packages/spine/proof/export.py`), and opt-in two-human dual-control
       freeze ceremonies (`packages/spine/notify/freeze.py`, alongside Founder
       Ruling R2's single-named-human campus freeze ceremony).
     - Hardened foundation primitives whose console UI and route wiring land
       in Phase 3B: `structural_graph_edit` and `privileged_capability_grant`.
  2. Deterministic SHA-256 `action_commitment` over domain tag +
     `(tenant_id, power_kind, target_ref, canonical_payload)` with length
     prefixes so boundary collisions and parameter tampering are impossible.
  3. Strict distinct-actor enforcement: both refs are NFKC-normalized,
     validated against leading/trailing/internal whitespace and
     invisible/control/format/bidi/Braille-blank/filler characters,
     casefolded, and resolved against `spine.operators` so neither
     casing, fullwidth Unicode, nor handle-vs-UUID tricks allow self-signing.
  4. Both actors must be `active = true` in the same tenant AND hold the
     required authority in `spine.operator_roles` (via `packages.spine.roles`),
     checked on initiation, countersignature, refusal, AND re-verified live on
     requirement/consumption.
  5. Explicit `now` clock parameter (timezone-aware UTC, never wall clock) with
     bounded TTL (`1 <= ttl_seconds <= 86400`); exact boundary `now >= expires_at`
     fails closed.
  6. Atomic row locking (`SELECT ... FOR UPDATE`) serializes concurrent second
     signers so strictly one wins; idempotent retry by the same second signer
     returns the existing record cleanly.
  7. Explicit refusal permanently closes a pending request; single-use
     consumption prevents replay onto another target or second execution.
  8. Every database cursor calls `assert_session_tenant(cur, tenant_id)` and
     every SQL statement scopes by `tenant_id`. Zero PII in error messages.
"""
from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import hashlib
import hmac
import json
import re
from types import MappingProxyType
from typing import Any
import unicodedata
from uuid import UUID

import psycopg

from packages.spine import roles
from packages.spine.reasons import has_visible_character, require_canonical_uuid
from packages.spine.tenancy import assert_session_tenant

#: Closed-table event literal staged atomically into `spine.event_staging` for
#: every dual-control lifecycle transition (`initiated`, `countersigned`,
#: `refused`, `revoked`, `consumed`). Card-free under `0136`'s `card_scope`
#: (`card_id IS NULL AND payload ? 'scope'`).
DUAL_CONTROL_EVENT_LITERAL = "access.holder_registered"
_HUMAN_ACTOR_TYPE = "human"
_SYSTEM_ACTOR_TYPE = "system_job"

#: Shield roles that `0137` requires to be campus-wide (`zone IS NULL`).
SHIELD_ROLES: frozenset[str] = frozenset({"shield_officer", "shield_backup"})

#: Operational roles that Ruling 140 keeps strictly disjoint from shield seats.
OPERATIONAL_ROLES: frozenset[str] = frozenset({"approver", "on_call"})

#: Domain separation tag for length-prefixed SHA-256 commitments.
COMMITMENT_DOMAIN = "libration.dual_control.v1"

#: Closed set of the four gravest powers (3_Engineering.md section 7).
POWER_OVER_CAP_SEND = "over_cap_send"
POWER_STRUCTURAL_GRAPH_EDIT = "structural_graph_edit"
POWER_BULK_PERSON_EXPORT = "bulk_person_export"
POWER_PRIVILEGED_CAPABILITY_GRANT = "privileged_capability_grant"

GRAVEST_POWERS: frozenset[str] = frozenset({
    POWER_OVER_CAP_SEND,
    POWER_STRUCTURAL_GRAPH_EDIT,
    POWER_BULK_PERSON_EXPORT,
    POWER_PRIVILEGED_CAPABILITY_GRANT,
})

#: Ruling 140 operational powers from which shield seats (`shield_officer`,
#: `shield_backup`) are strictly excluded as both signers and executors
#: (only `bulk_person_export` admits shield-seat participation).
_OPERATIONAL_SHIELD_BARRED_POWERS: frozenset[str] = frozenset(
    p for p in GRAVEST_POWERS if p != POWER_BULK_PERSON_EXPORT
)

#: Role requirements and zone-scoping law per gravest power.
#: Campus-wide powers (`allow_zone_scope=False`) refuse a non-None zone and
#: require a campus-wide role grant (`zone IS NULL` in `spine.operator_roles`).
_POWER_AUTHORITY: dict[str, tuple[tuple[str, ...], bool]] = {
    POWER_OVER_CAP_SEND: (("approver",), False),
    POWER_STRUCTURAL_GRAPH_EDIT: (("approver",), False),
    POWER_BULK_PERSON_EXPORT: (("approver", "shield_officer"), False),
    POWER_PRIVILEGED_CAPABILITY_GRANT: (("approver",), True),
}

MIN_TTL_SECONDS = 1
MAX_TTL_SECONDS = 86400
MAX_REASON_LENGTH = 1024
MAX_TARGET_REF_LENGTH = 256
MAX_PAYLOAD_DEPTH = 32
MAX_PAYLOAD_NODES = 10_000

_ZONE_RE = re.compile(r"^[!-~]{1,64}$")
_CAPABILITY_RE = re.compile(r"^[a-z0-9_.:-]{1,64}$")
_HEX64_RE = re.compile(r"^[0-9a-fA-F]{64}$")

#: Unicode categories forbidden in actor refs, target refs, and reasons.
_FORBIDDEN_CATEGORIES: frozenset[str] = frozenset({
    "Cc", "Cf", "Cs", "Co", "Cn", "Zl", "Zp",
})

#: Specific invisible / blank / filler / variation-selector codepoints whose
#: Unicode General Category is NOT in `Cc`/`Cf`/`Zl`/`Zp` (e.g. `Mn`, `So`, `Lo`).
_FORBIDDEN_CODEPOINTS: frozenset[int] = frozenset({
    0x034F,  # COMBINING GRAPHEME JOINER (Mn)
    0x061C,  # ARABIC LETTER MARK (Cf)
    0x115F,  # HANGUL CHOSEONG FILLER (Lo)
    0x1160,  # HANGUL JUNGSEONG FILLER (Lo)
    0x17B4,  # KHMER VOWEL INHERENT AQ (Mn)
    0x17B5,  # KHMER VOWEL INHERENT AA (Mn)
    0x180B,  # MONGOLIAN FREE VARIATION SELECTOR ONE (Mn)
    0x180C,  # MONGOLIAN FREE VARIATION SELECTOR TWO (Mn)
    0x180D,  # MONGOLIAN FREE VARIATION SELECTOR THREE (Mn)
    0x180E,  # MONGOLIAN VOWEL SEPARATOR (Cf)
    0x180F,  # MONGOLIAN FREE VARIATION SELECTOR FOUR (Mn)
    0x2800,  # BRAILLE PATTERN BLANK (So)
    0x3164,  # HANGUL FILLER (Lo)
    0xFFA0,  # HALFWIDTH HANGUL FILLER (Lo)
    0x13441,  # EGYPTIAN HIEROGLYPH FULL BLANK (Lo)
    0x13442,  # EGYPTIAN HIEROGLYPH HALF BLANK (Lo)
    0x16FE4,  # KHITAN SMALL SCRIPT FILLER (Lm)
    0x1BC9D,  # DUPLOYAN THICK LETTER SELECTOR (Mn)
    0x1D159,  # MUSICAL SYMBOL NULL NOTEHEAD (So)
    *range(0x200B, 0x2010),  # ZWSP, ZWNJ, ZWJ, LRM, RLM
    *range(0x202A, 0x202F),  # Bidi embedding / override
    *range(0x2060, 0x2070),  # Word joiner, invisible operators, bidi isolates
    *range(0xFE00, 0xFE10),  # Variation Selectors 1..16 (Mn)
    0xFEFF,                  # BOM / ZWNBSP
    *range(0xE0100, 0xE01F0),  # Variation Selectors Supplement (Mn)
})

_SELECT_COLUMNS = (
    "request_id, tenant_id, power_kind, target_ref, action_commitment, "
    "action_payload, zone, state, first_actor_ref, first_operator_id, "
    "reason, created_at, ttl_seconds, expires_at, second_actor_ref, "
    "second_operator_id, second_reason, countersigned_at, refused_by_ref, "
    "refused_operator_id, refusal_reason, refused_at, consumed_at, "
    "consumed_by_ref, revoked_by_ref, revoked_operator_id, revoked_reason, "
    "revoked_at"
)


@dataclass(frozen=True)
class DualControlRequest:
    """Persisted two-person dual-control authorization record."""

    request_id: str
    tenant_id: str
    power_kind: str
    target_ref: str
    action_commitment: bytes
    action_payload: Mapping[str, Any]
    zone: str | None
    state: str
    first_actor_ref: str
    first_operator_id: str
    reason: str
    created_at: datetime
    ttl_seconds: int
    expires_at: datetime
    second_actor_ref: str | None = None
    second_operator_id: str | None = None
    second_reason: str | None = None
    countersigned_at: datetime | None = None
    refused_by_ref: str | None = None
    refused_operator_id: str | None = None
    refusal_reason: str | None = None
    refused_at: datetime | None = None
    consumed_at: datetime | None = None
    consumed_by_ref: str | None = None
    revoked_by_ref: str | None = None
    revoked_operator_id: str | None = None
    revoked_reason: str | None = None
    revoked_at: datetime | None = None

    @property
    def action_commitment_hex(self) -> str:
        return self.action_commitment.hex()


# ── Pure validation & canonicalization helpers ─────────────────────────


def _assert_no_forbidden_chars(text: str, *, field_name: str) -> None:
    for ch in text:
        code = ord(ch)
        if code in _FORBIDDEN_CODEPOINTS or unicodedata.category(ch) in _FORBIDDEN_CATEGORIES:
            raise ValueError(
                f"{field_name} contains a forbidden control, format, bidi, or "
                f"invisible character"
            )


def canonicalize_actor_ref(actor_ref: str, *, field_name: str = "actor_ref") -> str:
    """Canonicalize an operator reference for strict identity comparison.

    Rejects `str` subclasses, control, format, bidi, Braille-blank,
    Hangul-filler, variation selector, and ANY leading, trailing, or internal
    whitespace characters before NFKC, after NFKC, and after Unicode §3.13
    `toNFKC_Casefold`, requires at least one visible character, and enforces
    `MAX_TARGET_REF_LENGTH` after casefold expansion.
    """
    if type(actor_ref) is not str:
        raise ValueError(f"{field_name} must be a non-empty string")
    _assert_no_forbidden_chars(actor_ref, field_name=field_name)
    if any(ch.isspace() for ch in actor_ref):
        raise ValueError(f"{field_name} must not contain whitespace")
    normalized = unicodedata.normalize("NFKC", actor_ref)
    _assert_no_forbidden_chars(normalized, field_name=field_name)
    if any(ch.isspace() for ch in normalized):
        raise ValueError(f"{field_name} must not contain whitespace")
    if not has_visible_character(normalized):
        raise ValueError(f"{field_name} must contain a visible character")
    if len(normalized) > MAX_TARGET_REF_LENGTH:
        raise ValueError(f"{field_name} exceeds maximum length")
    folded = unicodedata.normalize("NFKC", normalized.casefold())
    _assert_no_forbidden_chars(folded, field_name=field_name)
    if any(ch.isspace() for ch in folded):
        raise ValueError(f"{field_name} must not contain whitespace")
    if not has_visible_character(folded):
        raise ValueError(f"{field_name} must contain a visible character")
    if len(folded) > MAX_TARGET_REF_LENGTH:
        raise ValueError(f"{field_name} exceeds maximum length")
    return folded


def validate_visible_reason(
    reason: str,
    *,
    field_name: str = "reason",
    max_length: int = MAX_REASON_LENGTH,
) -> str:
    """Require a visible reason with no control, format, bidi, or blank-smuggling chars.

    Returns the original string unmodified when valid (never silently rewrites).
    """
    if type(reason) is not str:
        raise ValueError(f"{field_name} must be a non-empty string")
    _assert_no_forbidden_chars(reason, field_name=field_name)
    if not has_visible_character(reason):
        raise ValueError(f"{field_name} must contain a visible character")
    if len(reason) > max_length:
        raise ValueError(f"{field_name} exceeds maximum length ({max_length})")
    return reason


def validate_tenant_id(tenant_id: str) -> str:
    if type(tenant_id) is not str:
        raise ValueError("tenant_id must be a UUID string")
    return require_canonical_uuid(tenant_id, field="tenant_id")


def validate_request_id(request_id: str) -> str:
    if type(request_id) is not str:
        raise ValueError("request_id must be a UUID string")
    return require_canonical_uuid(request_id, field="request_id")


def validate_power_kind(power_kind: str) -> str:
    if type(power_kind) is not str or power_kind not in GRAVEST_POWERS:
        raise ValueError(
            "power_kind must be one of the four gravest powers: "
            + ", ".join(sorted(GRAVEST_POWERS))
        )
    return power_kind


def validate_target_ref(target_ref: str) -> str:
    if type(target_ref) is not str:
        raise ValueError("target_ref must be a non-empty string")
    _assert_no_forbidden_chars(target_ref, field_name="target_ref")
    if any(ch.isspace() for ch in target_ref):
        raise ValueError("target_ref must not contain whitespace")
    if not has_visible_character(target_ref):
        raise ValueError("target_ref must contain a visible character")
    if len(target_ref) > MAX_TARGET_REF_LENGTH:
        raise ValueError("target_ref exceeds maximum length")
    return target_ref


def validate_zone(zone: str | None) -> str | None:
    if zone is None:
        return None
    if type(zone) is not str:
        raise ValueError("zone must be None or a non-empty ASCII name")
    _assert_no_forbidden_chars(zone, field_name="zone")
    if not _ZONE_RE.fullmatch(zone):
        raise ValueError("zone must be 1..64 printable non-whitespace ASCII characters")
    return zone


def validate_ttl_seconds(ttl_seconds: int) -> int:
    if type(ttl_seconds) is not int:
        raise ValueError("ttl_seconds must be an integer")
    if ttl_seconds < MIN_TTL_SECONDS or ttl_seconds > MAX_TTL_SECONDS:
        raise ValueError(
            f"ttl_seconds must be between {MIN_TTL_SECONDS} and {MAX_TTL_SECONDS}"
        )
    return ttl_seconds


def _validate_bool(value: bool, *, field_name: str) -> bool:
    if type(value) is not bool:
        raise ValueError(f"{field_name} must be a boolean")
    return value


def validate_clock(now: datetime) -> datetime:
    if type(now) is not datetime or now.tzinfo is None:
        raise ValueError("now must be a timezone-aware datetime")
    try:
        offset = now.utcoffset()
    except (OverflowError, TypeError, ValueError) as exc:
        raise ValueError("now must be a timezone-aware datetime") from exc
    if (
        offset is None
        or type(offset) is not timedelta
        or not (-timedelta(days=1) < offset < timedelta(days=1))
    ):
        raise ValueError("now must be a timezone-aware datetime")
    try:
        naive_utc = (
            datetime(
                now.year,
                now.month,
                now.day,
                now.hour,
                now.minute,
                now.second,
                now.microsecond,
            )
            - offset
        )
    except OverflowError as exc:
        raise ValueError("now overflows UTC datetime range") from exc
    utc = naive_utc.replace(tzinfo=timezone.utc)
    if type(utc) is not datetime or utc.tzinfo is not timezone.utc:
        raise ValueError("now must be a timezone-aware datetime")
    return utc


def _normalize_digest_bytes(value: bytes | bytearray | memoryview | str, *, field_name: str) -> bytes:
    if type(value) in (bytes, bytearray, memoryview):
        raw = bytes(value)
        if len(raw) != 32:
            raise ValueError(f"{field_name} must be exactly 32 bytes")
        return raw
    if type(value) is str:
        if not _HEX64_RE.fullmatch(value):
            raise ValueError(f"{field_name} must be 32 bytes or 64 hex characters")
        return bytes.fromhex(value)
    raise ValueError(f"{field_name} must be 32 bytes or 64 hex characters")


def _validate_json_value(
    value: Any,
    *,
    _depth: int = 0,
    _budget: list[int] | None = None,
    _active: set[int] | None = None,
) -> Any:
    if _budget is None:
        _budget = [MAX_PAYLOAD_NODES]
    if _active is None:
        _active = set()
    _budget[0] -= 1
    if _budget[0] < 0:
        raise ValueError(
            f"action_payload exceeds maximum node count ({MAX_PAYLOAD_NODES})"
        )
    if _depth > MAX_PAYLOAD_DEPTH:
        raise ValueError(
            f"action_payload nesting depth exceeds maximum ({MAX_PAYLOAD_DEPTH})"
        )
    if value is None or type(value) is bool or type(value) is int:
        return value
    if isinstance(value, float):
        raise ValueError(
            "action_payload cannot contain floating-point numbers (PostgreSQL "
            "jsonb numeric normalization breaks commitment round-trip); use an "
            "exact int or decimal str instead"
        )
    if type(value) is str:
        _assert_no_forbidden_chars(value, field_name="action_payload")
        return value
    if type(value) is list or type(value) is tuple:
        obj_id = id(value)
        if obj_id in _active:
            raise ValueError("action_payload contains a circular reference")
        _active.add(obj_id)
        try:
            return [
                _validate_json_value(
                    item,
                    _depth=_depth + 1,
                    _budget=_budget,
                    _active=_active,
                )
                for item in value
            ]
        finally:
            _active.discard(obj_id)
    if type(value) is dict or type(value) is MappingProxyType:
        obj_id = id(value)
        if obj_id in _active:
            raise ValueError("action_payload contains a circular reference")
        _active.add(obj_id)
        try:
            out: dict[str, Any] = {}
            for k, v in value.items():
                if type(k) is not str:
                    raise ValueError("action_payload keys must be strings")
                _assert_no_forbidden_chars(k, field_name="action_payload")
                out[k] = _validate_json_value(
                    v,
                    _depth=_depth + 1,
                    _budget=_budget,
                    _active=_active,
                )
            return out
        finally:
            _active.discard(obj_id)
    raise ValueError(
        f"action_payload contains unsupported type {type(value).__name__}"
    )


def _materialize_action_payload(
    action_payload: Mapping[str, Any],
) -> tuple[dict[str, Any], str]:
    """Validate and freeze `action_payload` in ONE pass into `(plain_dict, canonical_json)`."""
    if type(action_payload) is not dict and type(action_payload) is not MappingProxyType:
        raise ValueError("action_payload must be a mapping")
    cleaned = _validate_json_value(action_payload, _depth=0)
    payload_json = json.dumps(
        cleaned,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
        allow_nan=False,
    )
    return cleaned, payload_json


def canonical_payload_json(action_payload: Mapping[str, Any]) -> str:
    """Serialize an action payload to deterministic sorted-key compact JSON."""
    return _materialize_action_payload(action_payload)[1]


def _compute_commitment_from_canonical(
    *,
    tenant_id: str,
    power_kind: str,
    target_ref: str,
    validated_zone: str | None,
    payload_json: str,
) -> bytes:
    zone_part = (
        b"zone:" + validated_zone.encode("utf-8")
        if validated_zone is not None
        else b"campus"
    )
    payload_bytes = payload_json.encode("utf-8")
    parts = (
        COMMITMENT_DOMAIN.encode("utf-8"),
        tenant_id.encode("utf-8"),
        power_kind.encode("utf-8"),
        target_ref.encode("utf-8"),
        zone_part,
        payload_bytes,
    )
    digest = hashlib.sha256()
    digest.update(len(parts).to_bytes(2, "big"))
    for part in parts:
        digest.update(len(part).to_bytes(8, "big"))
        digest.update(part)
    return digest.digest()


def compute_action_commitment(
    *,
    tenant_id: str,
    power_kind: str,
    target_ref: str,
    action_payload: Mapping[str, Any],
    zone: str | None = None,
) -> bytes:
    """Deterministic 32-byte SHA-256 commitment over the exact proposed action.

    Uses length-prefixed framing with a fixed domain tag over
    `(tenant_id, power_kind, target_ref, zone_binding, canonical_payload_json)`
    so field boundary collisions and cross-tenant/cross-power/cross-zone replays
    are impossible.
    """
    tenant_id = validate_tenant_id(tenant_id)
    power_kind = validate_power_kind(power_kind)
    target_ref = validate_target_ref(target_ref)
    validated_zone = _check_zone_for_power(power_kind, zone)
    _cleaned, payload_json = _materialize_action_payload(action_payload)
    return _compute_commitment_from_canonical(
        tenant_id=tenant_id,
        power_kind=power_kind,
        target_ref=target_ref,
        validated_zone=validated_zone,
        payload_json=payload_json,
    )


# ── Internal DB & authorization helpers ────────────────────────────────


def _parse_optional_uuid(text: str) -> str | None:
    try:
        return str(UUID(text))
    except (ValueError, AttributeError, TypeError):
        return None


def _assert_conn_isolation_attr(conn) -> None:
    """Reject a connection configured with non-READ-COMMITTED `isolation_level`
    BEFORE entering `conn.transaction()` (psycopg3 delays applying
    `conn.isolation_level` until `BEGIN`, so `SHOW transaction_isolation`
    outside a transaction alone would miss `IsolationLevel.REPEATABLE_READ`)."""
    conn_iso = getattr(conn, "isolation_level", None)
    if conn_iso is not None:
        is_rc_enum = (
            isinstance(conn_iso, psycopg.IsolationLevel)
            and conn_iso == psycopg.IsolationLevel.READ_COMMITTED
        )
        is_rc_str = (
            type(conn_iso) is str
            and conn_iso.lower() == "read committed"
        )
        if not (is_rc_enum or is_rc_str):
            raise ValueError(
                f"dual-control requires READ COMMITTED and this connection has "
                f"isolation_level={conn_iso!r}: snapshot isolation would read "
                "stale operator/role rows after deactivation or revocation"
            )


def _assert_tx_read_committed(cur) -> None:
    """Verify INSIDE an open transaction that `SHOW transaction_isolation` is
    strictly `'read committed'`."""
    cur.execute("SHOW transaction_isolation")
    row = cur.fetchone()
    level = row[0] if row else None
    if level != "read committed":
        raise ValueError(
            f"dual-control requires READ COMMITTED and this transaction is "
            f"{level!r}: snapshot isolation would read stale operator/role "
            "rows after deactivation or revocation"
        )


def _lock_operator_roles_share(conn, *, tenant_id: str) -> None:
    """Acquire `SHARE` lock on `spine.operator_roles` inside an active
    transaction to serialize role reads against concurrent role grants/revokes."""
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute("LOCK TABLE spine.operator_roles IN SHARE MODE")


def _assert_connection_contract(conn) -> None:
    """Enforce `dispatch.py`'s connection contract (`autocommit=True`, `IDLE`,
    and `READ COMMITTED`) across dual-control live-reverification and mutation
    paths so snapshot isolation cannot hide a concurrent deactivation/revocation
    and an enclosing caller transaction cannot roll back a consumption or
    permanent refusal/revocation.
    """
    try:
        autocommit = bool(conn.autocommit)
        status = conn.info.transaction_status
    except AttributeError as exc:
        raise ValueError(
            "dual-control requires a psycopg-compatible autocommit IDLE "
            "READ COMMITTED connection"
        ) from exc
    if not autocommit or status != psycopg.pq.TransactionStatus.IDLE:
        raise ValueError(
            f"dual-control requires an autocommit connection with no "
            f"transaction open (autocommit={autocommit}, status={status!r}): "
            "an enclosing transaction could roll back single-use consumption "
            "or permanent refusal/revocation"
        )
    _assert_conn_isolation_attr(conn)
    with conn.cursor() as cur:
        _assert_tx_read_committed(cur)


def _stage_dual_control_event(
    cur,
    *,
    tenant_id: str,
    act: str,
    record: DualControlRequest,
    actor_type: str,
    actor_ref: str,
    reason: str | None,
    now_utc: datetime,
) -> None:
    """Atomically stage a proof-chain event in `spine.event_staging` inside the
    caller's open transaction.
    """
    payload: dict[str, Any] = {
        "scope": "dual_control",
        "act": act,
        "request_id": record.request_id,
        "power_kind": record.power_kind,
        "target_ref": record.target_ref,
        "action_commitment": record.action_commitment_hex,
        "zone": record.zone,
        "state": record.state,
        "at": now_utc.isoformat(),
        "_actor": {"type": actor_type, "ref": actor_ref},
    }
    if reason is not None:
        payload["reason"] = reason
    cur.execute(
        "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload, created_at) "
        "VALUES (%s, NULL, %s, %s::jsonb, clock_timestamp())",
        (
            tenant_id,
            DUAL_CONTROL_EVENT_LITERAL,
            json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True),
        ),
    )


def _resolve_executor_actor(
    conn,
    *,
    tenant_id: str,
    executor: str,
    power_kind: str | None = None,
    require_human: bool = False,
    lock_roles: bool = True,
) -> tuple[str, str]:
    """Return `(actor_type, actor_ref)` for a dual-control consumer.

    - Locks any matching `spine.operators` row `FOR SHARE` so concurrent
      deactivation serializes cleanly.
    - If `executor` matches an active operator seat in `spine.operators`,
      attributes the seal and `consumed_by_ref` to that seat's canonical handle
      (and for all operational powers `power_kind != POWER_BULK_PERSON_EXPORT`,
      enforces Ruling 140 shield-seat exclusion).
    - If `executor` matches an INACTIVE operator seat or is AMBIGUOUS across
      multiple seats, fails closed with `PermissionError` (never silently
      downgrades a deactivated operator to `system_job`).
    - If `executor` matches no operator seat: raises `PermissionError` when
      `require_human=True` (e.g. freeze ceremonies), otherwise records it
      honestly as a `system_job` (e.g. `dispatch-fence`, `dispatch-hold`,
      `export-worker`).
    """
    _validate_bool(require_human, field_name="require_human")
    _validate_bool(lock_roles, field_name="lock_roles")
    canonical_ref = canonicalize_actor_ref(executor, field_name="executed_by_ref")
    as_uuid = _parse_optional_uuid(canonical_ref)
    locked_rows = _lock_operators_for_share(
        conn,
        tenant_id=tenant_id,
        handles_lower=(canonical_ref,),
        operator_ids=(as_uuid,) if as_uuid is not None else (),
    )
    actor_type, actor_ref = _resolve_executor_from_locked_rows(
        locked_rows,
        executor=executor,
        canonical_ref=canonical_ref,
        as_uuid=as_uuid,
        require_human=require_human,
    )
    if actor_type == _HUMAN_ACTOR_TYPE and power_kind in _OPERATIONAL_SHIELD_BARRED_POWERS:
        if lock_roles:
            _lock_operator_roles_share(conn, tenant_id=tenant_id)
        with conn.cursor() as cur:
            if roles.is_shield_seat(cur, tenant_id, actor_ref):
                raise roles.ShieldSeatRefused()
    return (actor_type, actor_ref)


def _row_to_request(row: tuple[Any, ...]) -> DualControlRequest:
    (
        request_id, tenant_id, power_kind, target_ref, action_commitment,
        action_payload, zone, state, first_actor_ref, first_operator_id,
        reason, created_at, ttl_seconds, expires_at, second_actor_ref,
        second_operator_id, second_reason, countersigned_at, refused_by_ref,
        refused_operator_id, refusal_reason, refused_at, consumed_at,
        consumed_by_ref, revoked_by_ref, revoked_operator_id, revoked_reason,
        revoked_at,
    ) = row
    payload_obj = (
        json.loads(action_payload) if type(action_payload) is str
        else dict(action_payload)
    )
    return DualControlRequest(
        request_id=str(request_id),
        tenant_id=str(tenant_id),
        power_kind=power_kind,
        target_ref=target_ref,
        action_commitment=bytes(action_commitment),
        action_payload=MappingProxyType(payload_obj),
        zone=zone,
        state=state,
        first_actor_ref=first_actor_ref,
        first_operator_id=str(first_operator_id),
        reason=reason,
        created_at=created_at.astimezone(timezone.utc),
        ttl_seconds=int(ttl_seconds),
        expires_at=expires_at.astimezone(timezone.utc),
        second_actor_ref=second_actor_ref,
        second_operator_id=str(second_operator_id) if second_operator_id is not None else None,
        second_reason=second_reason,
        countersigned_at=(
            countersigned_at.astimezone(timezone.utc)
            if countersigned_at is not None else None
        ),
        refused_by_ref=refused_by_ref,
        refused_operator_id=(
            str(refused_operator_id) if refused_operator_id is not None else None
        ),
        refusal_reason=refusal_reason,
        refused_at=(
            refused_at.astimezone(timezone.utc) if refused_at is not None else None
        ),
        consumed_at=(
            consumed_at.astimezone(timezone.utc) if consumed_at is not None else None
        ),
        consumed_by_ref=consumed_by_ref,
        revoked_by_ref=revoked_by_ref,
        revoked_operator_id=(
            str(revoked_operator_id) if revoked_operator_id is not None else None
        ),
        revoked_reason=revoked_reason,
        revoked_at=(
            revoked_at.astimezone(timezone.utc) if revoked_at is not None else None
        ),
    )


def _check_zone_for_power(power_kind: str, zone: str | None) -> str | None:
    zone = validate_zone(zone)
    _required_roles, allow_zone_scope = _POWER_AUTHORITY[power_kind]
    if not allow_zone_scope and zone is not None:
        raise ValueError(
            f"{power_kind} is a campus-wide power and does not accept a zone scope"
        )
    return zone


def _resolve_active_operator(
    conn,
    *,
    tenant_id: str,
    actor_ref: str,
    field_name: str = "actor_ref",
) -> tuple[str, str]:
    """Resolve an active operator in `spine.operators` (locking `ORDER BY
    operator_id ASC FOR SHARE`) without checking roles.

    Matches by canonical handle OR operator UUID so handle-vs-UUID tricks map
    to the exact same underlying `(operator_id, handle)` identity.
    """
    tenant_id = validate_tenant_id(tenant_id)
    canonical_ref = canonicalize_actor_ref(actor_ref, field_name=field_name)
    as_uuid = _parse_optional_uuid(canonical_ref)
    locked_rows = _lock_operators_for_share(
        conn,
        tenant_id=tenant_id,
        handles_lower=(canonical_ref,),
        operator_ids=(as_uuid,) if as_uuid is not None else (),
    )
    matched = _match_locked_operator_rows(
        locked_rows,
        canonical_ref=canonical_ref,
        as_uuid=as_uuid,
    )
    return _validate_locked_operator_rows(matched, field_name=field_name)


def _assert_operator_role_authorized(
    conn,
    *,
    tenant_id: str,
    handle: str,
    power_kind: str,
    zone: str | None,
) -> None:
    """Verify `handle` satisfies `power_kind`'s role and shield-seat rules
    (caller must already hold `LOCK TABLE spine.operator_roles IN SHARE MODE`
    in the active transaction)."""
    if power_kind in _OPERATIONAL_SHIELD_BARRED_POWERS:
        with conn.cursor() as cur:
            if roles.is_shield_seat(cur, tenant_id, handle):
                raise roles.ShieldSeatRefused()
    required_roles, allow_zone_scope = _POWER_AUTHORITY[power_kind]
    effective_zone = zone if allow_zone_scope else None
    authorized = any(
        roles.holds(
            conn,
            tenant_id=tenant_id,
            handle=handle,
            role=role_name,
            zone=effective_zone,
        )
        for role_name in required_roles
    )
    if not authorized:
        raise PermissionError(
            f"operator seat lacks required authority for {power_kind}"
        )


def _resolve_authorized_operator(
    conn,
    *,
    tenant_id: str,
    actor_ref: str,
    power_kind: str,
    zone: str | None,
    field_name: str = "actor_ref",
    lock_roles: bool = True,
) -> tuple[str, str]:
    """Resolve an active operator in `spine.operators` (`FOR SHARE`) and verify
    role authority under `LOCK TABLE spine.operator_roles IN SHARE MODE`."""
    _validate_bool(lock_roles, field_name="lock_roles")
    operator_id, handle = _resolve_active_operator(
        conn,
        tenant_id=tenant_id,
        actor_ref=actor_ref,
        field_name=field_name,
    )
    if lock_roles:
        _lock_operator_roles_share(conn, tenant_id=tenant_id)
    _assert_operator_role_authorized(
        conn,
        tenant_id=tenant_id,
        handle=handle,
        power_kind=power_kind,
        zone=zone,
    )
    return (operator_id, handle)


_GLOBAL_SEND_FREEZE_TARGET_REF = "policy:global_send_freeze"


def _is_global_send_freeze_target(
    target_ref: str | None,
    action_payload: Mapping[str, Any] | None,
) -> bool:
    """True when a dual-control request targets platform-wide `global_send_freeze`."""
    if type(target_ref) is str and target_ref.lower() == _GLOBAL_SEND_FREEZE_TARGET_REF:
        return True
    if type(action_payload) is dict or type(action_payload) is MappingProxyType:
        pk = action_payload.get("policy_key")
        if type(pk) is str and pk.lower() == "global_send_freeze":
            return True
    return False


def _require_platform_role_for_global_freeze(conn, *, action: str) -> None:
    """Refuse tenant-scoped `spine_app` (or any non-superuser role) from
    creating, countersigning, refusing, revoking, or consuming a
    platform-wide `global_send_freeze` dual-control request."""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT current_user, "
            "COALESCE((SELECT r.rolsuper FROM pg_catalog.pg_roles r WHERE r.rolname = current_user), false)"
        )
        row = cur.fetchone()
    if row is None or not bool(row[1]) or str(row[0]) == "spine_app":
        raise PermissionError(
            f"{action} affects platform-wide global_send_freeze and cannot be "
            "executed by tenant-scoped role spine_app"
        )


def _validate_locked_operator_rows(
    rows: list[tuple[str, str, bool]],
    *,
    field_name: str,
) -> tuple[str, str]:
    if not rows:
        raise PermissionError(f"{field_name} seat is not registered in this tenant")
    if len(rows) > 1:
        raise PermissionError(f"ambiguous {field_name} reference matches multiple seats")
    operator_id, handle, active = rows[0]
    if not active:
        raise PermissionError(
            f"{field_name} seat is inactive and cannot participate in dual-control"
        )
    return (str(operator_id), str(handle))


def _lock_operators_for_share(
    conn,
    *,
    tenant_id: str,
    handles_lower: Iterable[str],
    operator_ids: Iterable[str],
) -> list[tuple[str, str, bool]]:
    """Lock all matching `spine.operators` rows in ONE query ordered by
    `operator_id ASC FOR SHARE`, strictly BEFORE any `operator_roles` lock."""
    sorted_handles = sorted({h for h in handles_lower if h})
    sorted_ids = sorted({validate_request_id(oid) for oid in operator_ids if oid})
    if not sorted_handles and not sorted_ids:
        return []
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT operator_id, handle, active FROM spine.operators "
            "WHERE tenant_id = %s "
            "AND (lower(handle) = ANY(%s) OR operator_id = ANY(%s::uuid[])) "
            "ORDER BY operator_id ASC FOR SHARE",
            (tenant_id, sorted_handles, sorted_ids),
        )
        return [(str(r[0]), str(r[1]), bool(r[2])) for r in cur.fetchall()]


def _match_locked_operator_rows(
    locked_rows: list[tuple[str, str, bool]],
    *,
    canonical_ref: str,
    as_uuid: str | None,
) -> list[tuple[str, str, bool]]:
    if as_uuid is not None:
        canon_uuid = validate_request_id(as_uuid)
        return [
            r for r in locked_rows
            if r[1].lower() == canonical_ref or validate_request_id(r[0]) == canon_uuid
        ]
    return [r for r in locked_rows if r[1].lower() == canonical_ref]


def _validate_persisted_signer_row(
    locked_rows: list[tuple[str, str, bool]],
    *,
    expected_operator_id: str,
    expected_handle: str,
    field_name: str,
) -> tuple[str, str]:
    """Re-verify a persisted signer by exact `operator_id` + exact `handle` + `active=true`.

    Avoids `lower(handle)` lookups on persisted signers so a deactivated
    case-variant seat (e.g. `'Alice'` alongside `'alice'` under `0092`'s
    case-sensitive `UNIQUE (tenant_id, handle)`) never bricks live grants.
    """
    canon_expected_id = validate_request_id(expected_operator_id)
    matches = [
        r for r in locked_rows
        if validate_request_id(r[0]) == canon_expected_id
    ]
    if not matches:
        raise PermissionError(f"{field_name} seat is not registered in this tenant")
    if len(matches) > 1:
        raise PermissionError(f"ambiguous {field_name} reference matches multiple seats")
    operator_id, handle, active = matches[0]
    if handle != expected_handle:
        raise PermissionError("operator directory identity changed after signing")
    if not active:
        raise PermissionError(
            f"{field_name} seat is inactive and cannot participate in dual-control"
        )
    return (str(operator_id), str(handle))


def _resolve_executor_from_locked_rows(
    locked_rows: list[tuple[str, str, bool]],
    *,
    executor: str,
    canonical_ref: str,
    as_uuid: str | None,
    require_human: bool,
) -> tuple[str, str]:
    """Resolve `(actor_type, actor_ref)` from already-locked `spine.operators` rows."""
    _validate_bool(require_human, field_name="require_human")
    rows = _match_locked_operator_rows(
        locked_rows, canonical_ref=canonical_ref, as_uuid=as_uuid
    )
    if len(rows) > 1:
        raise PermissionError("ambiguous executed_by_ref matches multiple operator seats")
    if len(rows) == 1:
        if not rows[0][2]:
            raise PermissionError(
                "executed_by_ref seat is inactive and cannot execute a dual-control authorization"
            )
        return (_HUMAN_ACTOR_TYPE, str(rows[0][1]))
    if require_human:
        raise PermissionError("actor_ref seat is not registered in this tenant")
    return (_SYSTEM_ACTOR_TYPE, executor)


def _extract_grantee_lock_target(
    action_payload: Mapping[str, Any],
) -> tuple[str | None, str | None]:
    g_ref = action_payload.get("grantee_ref")
    if type(g_ref) is not str:
        return (None, None)
    try:
        canon_grantee = canonicalize_actor_ref(g_ref, field_name="grantee_ref")
    except ValueError:
        return (None, None)
    return (canon_grantee, _parse_optional_uuid(canon_grantee))


def _collect_and_lock_record_operators(
    conn,
    *,
    tenant_id: str,
    record: DualControlRequest,
    executor: str | None = None,
) -> tuple[
    list[tuple[str, str, bool]],
    str | None,
    str | None,
    list[tuple[str, str, bool]],
]:
    """Acquire ONE canonical `ORDER BY operator_id ASC FOR SHARE` lock across
    persisted signers (by exact `operator_id` only), optional `executor`, and
    optional `grantee_ref`, strictly BEFORE `LOCK TABLE spine.operator_roles`."""
    handles_to_lock: list[str] = []
    ids_to_lock: list[str] = []

    first_uid = _parse_optional_uuid(record.first_operator_id)
    if first_uid is not None:
        ids_to_lock.append(first_uid)
    if record.second_operator_id is not None:
        second_uid = _parse_optional_uuid(record.second_operator_id)
        if second_uid is not None:
            ids_to_lock.append(second_uid)

    canon_exec: str | None = None
    exec_uuid: str | None = None
    if executor is not None:
        canon_exec = canonicalize_actor_ref(executor, field_name="executed_by_ref")
        handles_to_lock.append(canon_exec)
        exec_uuid = _parse_optional_uuid(canon_exec)
        if exec_uuid is not None:
            ids_to_lock.append(exec_uuid)

    canon_grantee: str | None = None
    grantee_uuid: str | None = None
    if record.power_kind == POWER_PRIVILEGED_CAPABILITY_GRANT:
        canon_grantee, grantee_uuid = _extract_grantee_lock_target(record.action_payload)
        if canon_grantee is not None:
            handles_to_lock.append(canon_grantee)
        if grantee_uuid is not None:
            ids_to_lock.append(grantee_uuid)

    locked_rows = _lock_operators_for_share(
        conn,
        tenant_id=tenant_id,
        handles_lower=handles_to_lock,
        operator_ids=ids_to_lock,
    )
    prelocked_grantee_rows = (
        _match_locked_operator_rows(
            locked_rows, canonical_ref=canon_grantee, as_uuid=grantee_uuid
        )
        if canon_grantee is not None
        else []
    )
    return locked_rows, canon_exec, exec_uuid, prelocked_grantee_rows


def _verify_capability_grant_policy(
    conn,
    *,
    tenant_id: str,
    action_payload: Mapping[str, Any],
    zone: str | None,
    signer_operator_ids: tuple[str, ...],
    prelocked_grantee_rows: list[tuple[str, str, bool]] | None = None,
) -> None:
    """Enforce D5, R2-F3, Ruling 140, and `0137` invariants for `privileged_capability_grant`:
    - `action_payload` must explicitly declare `zone` matching the request `zone`
      (prevents zoned approvers escalating to campus-wide or another zone)
    - `capability_name` in `SHIELD_ROLES` must have `zone is None` (`0137` parity)
    - `grantee_ref` must resolve to an active same-tenant `spine.operators` row
    - Neither signer may self-grant (`grantee_operator_id not in signer_operator_ids`)
    - Under `LOCK TABLE spine.operator_roles IN SHARE MODE`:
      (a) Operational roles (`approver`, `on_call`) cannot be granted to a shield seat (Ruling 140)
      (b) Shield roles (`shield_officer`, `shield_backup`) cannot be granted to a seat
          that already holds an operational role (`approver`, `on_call`, any zone) (Ruling 140)
      (c) Shield roles (`shield_officer`, `shield_backup`) are refused unless
          `spine.tenants.synthetic IS TRUE` (`0137:40-43, 114-122`)
    """
    capability_name = action_payload.get("capability_name")
    if type(capability_name) is not str or not _CAPABILITY_RE.fullmatch(capability_name):
        raise ValueError("privileged_capability_grant requires a valid capability_name")
    if "zone" not in action_payload:
        raise ValueError("privileged_capability_grant action_payload must declare zone")
    payload_zone = validate_zone(action_payload.get("zone"))
    if payload_zone != zone:
        raise ValueError(
            "privileged_capability_grant action_payload zone must match request zone"
        )
    if capability_name in SHIELD_ROLES and (zone is not None or payload_zone is not None):
        raise ValueError(
            f"{capability_name} is a campus-wide shield role and does not accept a zone scope"
        )
    grantee_ref = action_payload.get("grantee_ref")
    if type(grantee_ref) is not str:
        raise ValueError("privileged_capability_grant requires a valid grantee_ref")
    if prelocked_grantee_rows is not None:
        canonicalize_actor_ref(grantee_ref, field_name="grantee_ref")
        grantee_operator_id, grantee_handle = _validate_locked_operator_rows(
            prelocked_grantee_rows,
            field_name="grantee_ref",
        )
    else:
        grantee_operator_id, grantee_handle = _resolve_active_operator(
            conn,
            tenant_id=tenant_id,
            actor_ref=grantee_ref,
            field_name="grantee_ref",
        )
    grantee_uuid = validate_request_id(grantee_operator_id)
    for signer_id in signer_operator_ids:
        if grantee_uuid == validate_request_id(signer_id):
            raise PermissionError(
                "an operator cannot initiate or countersign a privileged capability grant for themselves"
            )
    if capability_name in OPERATIONAL_ROLES:
        with conn.cursor() as cur:
            if roles.is_shield_seat(cur, tenant_id, grantee_handle):
                raise roles.ShieldSeatRefused()
    elif capability_name in SHIELD_ROLES:
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            cur.execute(
                "SELECT EXISTS ("
                "SELECT 1 FROM spine.operator_roles r "
                "WHERE r.tenant_id = %s AND r.handle = %s "
                "AND r.role IN ('approver', 'on_call')"
                ")",
                (tenant_id, grantee_handle),
            )
            if bool(cur.fetchone()[0]):
                raise roles.ShieldSeatRefused(
                    "an operational seat stands inside the dispatch and approval "
                    "chain and cannot be granted a shield role (ruling 140)"
                )
            cur.execute(
                "SELECT t.synthetic FROM spine.tenants t "
                "WHERE t.tenant_id = %s FOR SHARE",
                (tenant_id,),
            )
            trow = cur.fetchone()
            if trow is None or trow[0] is not True:
                raise PermissionError(
                    "a shield seat outside the fictional enclosure is the "
                    "founder's to create (ruling 140); the build refuses "
                    "to authorize a shield capability grant on a non-synthetic tenant"
                )


def _assert_distinct_actors(
    *,
    first_actor_ref: str,
    first_operator_id: str,
    second_actor_ref: str,
    second_operator_id: str,
    act_name: str,
) -> None:
    same_handle = (
        canonicalize_actor_ref(first_actor_ref)
        == canonicalize_actor_ref(second_actor_ref)
    )
    same_id = (
        validate_request_id(first_operator_id)
        == validate_request_id(second_operator_id)
    )
    if same_handle or same_id:
        raise PermissionError(
            f"a second distinct operator is required to {act_name} a dual-control request"
        )


def _verify_countersigned_record(
    conn,
    *,
    record: DualControlRequest,
    tenant_id: str,
    power_kind: str,
    target_ref: str,
    expected_commitment: bytes,
    zone: str | None,
    now_utc: datetime,
    lock_roles: bool = True,
    prelocked_operator_rows: list[tuple[str, str, bool]] | None = None,
    prelocked_grantee_rows: list[tuple[str, str, bool]] | None = None,
) -> None:
    # D1: Re-validate persisted text fields against invisible / bidi smuggling
    # so pre-existing or forged rows can never be consumed.
    _validate_bool(lock_roles, field_name="lock_roles")
    validate_target_ref(record.target_ref)
    validate_visible_reason(record.reason, field_name="reason")

    if record.power_kind != power_kind:
        raise ValueError("dual-control request power_kind does not match requested action")
    if record.target_ref != target_ref:
        raise ValueError("dual-control request target_ref does not match requested action")
    if record.zone != zone:
        raise ValueError("dual-control request zone does not match requested action")
    persisted_commitment = compute_action_commitment(
        tenant_id=record.tenant_id,
        power_kind=record.power_kind,
        target_ref=record.target_ref,
        action_payload=record.action_payload,
        zone=record.zone,
    )
    if not hmac.compare_digest(record.action_commitment, persisted_commitment):
        raise ValueError(
            "dual-control persisted action_payload does not match action_commitment"
        )
    if not hmac.compare_digest(record.action_commitment, expected_commitment):
        raise ValueError("dual-control action_commitment mismatch")

    if record.state == "pending":
        raise PermissionError("dual-control request lacks a second operator countersignature")
    if record.state == "refused":
        raise PermissionError("dual-control request was explicitly refused")
    if record.state == "revoked":
        raise PermissionError("dual-control request was revoked")
    if record.state == "consumed":
        raise PermissionError("dual-control request has already been consumed")
    if record.state != "countersigned":
        raise PermissionError("dual-control request is not in countersigned state")

    if record.second_reason is None:
        raise ValueError("dual-control request is missing countersignature reason")
    validate_visible_reason(record.second_reason, field_name="second_reason")

    if record.countersigned_at is None:
        raise ValueError("dual-control request is missing countersignature timestamp")
    if now_utc < record.created_at:
        raise ValueError("dual-control verification timestamp precedes request creation")
    if now_utc < record.countersigned_at:
        raise ValueError("dual-control verification timestamp precedes countersignature")
    if now_utc >= record.expires_at:
        raise PermissionError("dual-control request has expired")
    if record.second_actor_ref is None or record.second_operator_id is None:
        raise PermissionError("dual-control request is missing countersigner identity")

    _assert_distinct_actors(
        first_actor_ref=record.first_actor_ref,
        first_operator_id=record.first_operator_id,
        second_actor_ref=record.second_actor_ref,
        second_operator_id=record.second_operator_id,
        act_name="authorize",
    )

    # Re-verify BOTH persisted signers by exact `operator_id` + `handle` +
    # `active=true` from ONE ordered `spine.operators ORDER BY operator_id ASC
    # FOR SHARE` lock acquired strictly BEFORE `LOCK TABLE spine.operator_roles`.
    if prelocked_operator_rows is None:
        locked_rows, _ce, _eu, prelocked_grantee_rows = _collect_and_lock_record_operators(
            conn,
            tenant_id=tenant_id,
            record=record,
            executor=None,
        )
    else:
        locked_rows = prelocked_operator_rows

    first_op_id, first_handle = _validate_persisted_signer_row(
        locked_rows,
        expected_operator_id=record.first_operator_id,
        expected_handle=record.first_actor_ref,
        field_name="first_actor_ref",
    )
    second_op_id, second_handle = _validate_persisted_signer_row(
        locked_rows,
        expected_operator_id=record.second_operator_id,
        expected_handle=record.second_actor_ref,
        field_name="second_actor_ref",
    )
    _assert_distinct_actors(
        first_actor_ref=first_handle,
        first_operator_id=first_op_id,
        second_actor_ref=second_handle,
        second_operator_id=second_op_id,
        act_name="authorize",
    )
    if lock_roles:
        _lock_operator_roles_share(conn, tenant_id=tenant_id)
    if power_kind == POWER_PRIVILEGED_CAPABILITY_GRANT:
        _verify_capability_grant_policy(
            conn,
            tenant_id=tenant_id,
            action_payload=record.action_payload,
            zone=record.zone,
            signer_operator_ids=(first_op_id, second_op_id),
            prelocked_grantee_rows=prelocked_grantee_rows,
        )
    _assert_operator_role_authorized(
        conn,
        tenant_id=tenant_id,
        handle=first_handle,
        power_kind=power_kind,
        zone=zone,
    )
    _assert_operator_role_authorized(
        conn,
        tenant_id=tenant_id,
        handle=second_handle,
        power_kind=power_kind,
        zone=zone,
    )


# ── Public Dual-Control State Machine API ──────────────────────────────


def initiate_dual_control(
    conn,
    *,
    tenant_id: str,
    power_kind: str,
    target_ref: str,
    action_payload: Mapping[str, Any],
    first_actor_ref: str,
    reason: str,
    ttl_seconds: int,
    now: datetime,
    zone: str | None = None,
) -> DualControlRequest:
    """Initiate a two-person dual-control request for one of the four gravest powers."""
    tenant_id = validate_tenant_id(tenant_id)
    power_kind = validate_power_kind(power_kind)
    target_ref = validate_target_ref(target_ref)
    zone = _check_zone_for_power(power_kind, zone)
    reason = validate_visible_reason(reason, field_name="reason")
    ttl_seconds = validate_ttl_seconds(ttl_seconds)
    now_utc = validate_clock(now)
    # Materialize and freeze `action_payload` ONCE (closes 4-read Mapping TOCTOU)
    # and pass the single frozen dict/JSON to commitment, global-freeze detection,
    # capability-grant policy validation, and DB persistence.
    cleaned_payload, payload_json = _materialize_action_payload(action_payload)
    commitment = _compute_commitment_from_canonical(
        tenant_id=tenant_id,
        power_kind=power_kind,
        target_ref=target_ref,
        validated_zone=zone,
        payload_json=payload_json,
    )
    try:
        expires_at = now_utc + timedelta(seconds=ttl_seconds)
    except OverflowError as exc:
        raise ValueError("now + ttl_seconds overflows datetime range") from exc
    _assert_connection_contract(conn)
    if _is_global_send_freeze_target(target_ref, cleaned_payload):
        _require_platform_role_for_global_freeze(conn, action="initiate_dual_control")

    canon_first = canonicalize_actor_ref(first_actor_ref, field_name="first_actor_ref")
    first_uuid = _parse_optional_uuid(canon_first)
    handles_to_lock: list[str] = [canon_first]
    ids_to_lock: list[str] = [first_uuid] if first_uuid is not None else []
    canon_grantee: str | None = None
    grantee_uuid: str | None = None
    if power_kind == POWER_PRIVILEGED_CAPABILITY_GRANT:
        canon_grantee, grantee_uuid = _extract_grantee_lock_target(cleaned_payload)
        if canon_grantee is not None:
            handles_to_lock.append(canon_grantee)
        if grantee_uuid is not None:
            ids_to_lock.append(grantee_uuid)

    with conn.transaction():
        with conn.cursor() as cur:
            _assert_tx_read_committed(cur)
        locked_op_rows = _lock_operators_for_share(
            conn,
            tenant_id=tenant_id,
            handles_lower=handles_to_lock,
            operator_ids=ids_to_lock,
        )
        first_operator_id, first_handle = _validate_locked_operator_rows(
            _match_locked_operator_rows(
                locked_op_rows, canonical_ref=canon_first, as_uuid=first_uuid
            ),
            field_name="first_actor_ref",
        )
        prelocked_grantee_rows = (
            _match_locked_operator_rows(
                locked_op_rows, canonical_ref=canon_grantee, as_uuid=grantee_uuid
            )
            if canon_grantee is not None
            else []
        )
        _lock_operator_roles_share(conn, tenant_id=tenant_id)
        _assert_operator_role_authorized(
            conn,
            tenant_id=tenant_id,
            handle=first_handle,
            power_kind=power_kind,
            zone=zone,
        )
        if power_kind == POWER_PRIVILEGED_CAPABILITY_GRANT:
            _verify_capability_grant_policy(
                conn,
                tenant_id=tenant_id,
                action_payload=cleaned_payload,
                zone=zone,
                signer_operator_ids=(first_operator_id,),
                prelocked_grantee_rows=prelocked_grantee_rows,
            )
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            cur.execute(
                "INSERT INTO spine.dual_control_requests ("
                "tenant_id, power_kind, target_ref, action_commitment, "
                "action_payload, zone, state, first_actor_ref, first_operator_id, "
                "reason, created_at, ttl_seconds, expires_at"
                ") VALUES (%s, %s, %s, %s, %s::jsonb, %s, 'pending', %s, %s, %s, %s, %s, %s) "
                "RETURNING " + _SELECT_COLUMNS,
                (
                    tenant_id,
                    power_kind,
                    target_ref,
                    commitment,
                    payload_json,
                    zone,
                    first_handle,
                    first_operator_id,
                    reason,
                    now_utc,
                    ttl_seconds,
                    expires_at,
                ),
            )
            row = cur.fetchone()
            if row is None:
                raise RuntimeError("failed to persist dual-control request")
            record = _row_to_request(row)
            _stage_dual_control_event(
                cur,
                tenant_id=tenant_id,
                act="initiated",
                record=record,
                actor_type=_HUMAN_ACTOR_TYPE,
                actor_ref=first_handle,
                reason=reason,
                now_utc=now_utc,
            )
    return record


def countersign_dual_control(
    conn,
    *,
    tenant_id: str,
    request_id: str,
    expected_commitment: bytes | bytearray | memoryview | str,
    second_actor_ref: str,
    reason: str,
    now: datetime,
) -> DualControlRequest:
    """Co-sign a pending dual-control request as a distinct active authorized operator.

    Uses `SELECT ... FOR UPDATE` inside a transaction so concurrent second
    signers serialize atomically: strictly one succeeds, competing second
    signers fail closed, and idempotent retry by the same second signer returns
    the existing record cleanly (while unexpired).
    """
    tenant_id = validate_tenant_id(tenant_id)
    request_id = validate_request_id(request_id)
    expected_bytes = _normalize_digest_bytes(
        expected_commitment, field_name="expected_commitment"
    )
    canonicalize_actor_ref(second_actor_ref, field_name="second_actor_ref")
    reason = validate_visible_reason(reason, field_name="reason")
    now_utc = validate_clock(now)
    _assert_connection_contract(conn)

    with conn.transaction():
        with conn.cursor() as cur:
            _assert_tx_read_committed(cur)
            assert_session_tenant(cur, tenant_id)
            cur.execute(
                "SELECT " + _SELECT_COLUMNS + " FROM spine.dual_control_requests "
                "WHERE tenant_id = %s AND request_id = %s FOR UPDATE",
                (tenant_id, request_id),
            )
            row = cur.fetchone()
        if row is None:
            raise ValueError("dual-control request not found in this tenant")
        record = _row_to_request(row)
        if _is_global_send_freeze_target(record.target_ref, record.action_payload):
            _require_platform_role_for_global_freeze(
                conn, action="countersign_dual_control"
            )

        # D8(1): Authorize and verify distinctness BEFORE comparing the
        # commitment so unauthorized callers cannot use this as a digest oracle.
        # Strict acyclic lock order (Side-Kick R1 [P1-1]): lock ALL operator
        # rows (`second`, `first`, and optional `grantee`) in ONE canonical
        # `ORDER BY operator_id ASC FOR SHARE` query BEFORE taking
        # `LOCK TABLE spine.operator_roles IN SHARE MODE`, and validate `first`
        # and `grantee` from those already-locked in-memory rows (preserving
        # D8(1) no-oracle order while executing ZERO `spine.operators FOR SHARE`
        # after `operator_roles SHARE`).
        canon_second = canonicalize_actor_ref(
            second_actor_ref, field_name="second_actor_ref"
        )
        second_uuid = _parse_optional_uuid(canon_second)
        handles_to_lock: list[str] = [canon_second]
        ids_to_lock: list[str] = []
        first_uid = _parse_optional_uuid(record.first_operator_id)
        if first_uid is not None:
            ids_to_lock.append(first_uid)
        if second_uuid is not None:
            ids_to_lock.append(second_uuid)
        canon_grantee: str | None = None
        grantee_ref_uuid: str | None = None
        if record.power_kind == POWER_PRIVILEGED_CAPABILITY_GRANT:
            canon_grantee, grantee_ref_uuid = _extract_grantee_lock_target(
                record.action_payload
            )
            if canon_grantee is not None:
                handles_to_lock.append(canon_grantee)
            if grantee_ref_uuid is not None:
                ids_to_lock.append(grantee_ref_uuid)

        locked_op_rows = _lock_operators_for_share(
            conn,
            tenant_id=tenant_id,
            handles_lower=handles_to_lock,
            operator_ids=ids_to_lock,
        )
        second_operator_id, second_handle = _validate_locked_operator_rows(
            _match_locked_operator_rows(
                locked_op_rows, canonical_ref=canon_second, as_uuid=second_uuid
            ),
            field_name="second_actor_ref",
        )
        prelocked_grantee_rows = (
            _match_locked_operator_rows(
                locked_op_rows,
                canonical_ref=canon_grantee,
                as_uuid=grantee_ref_uuid,
            )
            if canon_grantee is not None
            else []
        )
        _lock_operator_roles_share(conn, tenant_id=tenant_id)
        _assert_operator_role_authorized(
            conn,
            tenant_id=tenant_id,
            handle=second_handle,
            power_kind=record.power_kind,
            zone=record.zone,
        )
        _assert_distinct_actors(
            first_actor_ref=record.first_actor_ref,
            first_operator_id=record.first_operator_id,
            second_actor_ref=second_handle,
            second_operator_id=second_operator_id,
            act_name="countersign",
        )

        # R2-P2-8(a): Re-validate persisted target_ref and reason before
        # countersigning so forged rows carrying Braille-blank/invisible/bidi
        # text can never be countersigned.
        validate_target_ref(record.target_ref)
        validate_visible_reason(record.reason, field_name="reason")

        # R2-F2: Verify persisted action_payload hashes to persisted
        # action_commitment (closes split-brain decoy-payload bypass).
        persisted_commitment = compute_action_commitment(
            tenant_id=record.tenant_id,
            power_kind=record.power_kind,
            target_ref=record.target_ref,
            action_payload=record.action_payload,
            zone=record.zone,
        )
        if not hmac.compare_digest(record.action_commitment, persisted_commitment):
            raise ValueError(
                "dual-control persisted action_payload does not match action_commitment"
            )

        if not hmac.compare_digest(record.action_commitment, expected_bytes):
            raise ValueError("dual-control action_commitment mismatch")

        if record.state == "refused":
            raise PermissionError("dual-control request was explicitly refused")
        if record.state == "revoked":
            raise PermissionError("dual-control request was revoked")
        if record.state == "consumed":
            raise PermissionError("dual-control request has already been consumed")
        if now_utc < record.created_at:
            raise ValueError("dual-control countersign timestamp precedes request creation")

        def _validate_prelocked_first_and_grantee() -> None:
            canonicalize_actor_ref(record.first_actor_ref, field_name="first_actor_ref")
            first_op_id, first_handle = _validate_persisted_signer_row(
                locked_op_rows,
                expected_operator_id=record.first_operator_id,
                expected_handle=record.first_actor_ref,
                field_name="first_actor_ref",
            )
            _assert_operator_role_authorized(
                conn,
                tenant_id=tenant_id,
                handle=first_handle,
                power_kind=record.power_kind,
                zone=record.zone,
            )
            if record.power_kind == POWER_PRIVILEGED_CAPABILITY_GRANT:
                _verify_capability_grant_policy(
                    conn,
                    tenant_id=tenant_id,
                    action_payload=record.action_payload,
                    zone=record.zone,
                    signer_operator_ids=(first_op_id, second_operator_id),
                    prelocked_grantee_rows=prelocked_grantee_rows,
                )

        if record.state == "countersigned":
            same_second = (
                record.second_operator_id is not None
                and record.second_actor_ref is not None
                and validate_request_id(record.second_operator_id)
                == validate_request_id(second_operator_id)
                and canonicalize_actor_ref(record.second_actor_ref)
                == canonicalize_actor_ref(second_handle)
            )
            if same_second:
                if record.countersigned_at is None or now_utc < record.countersigned_at:
                    raise ValueError(
                        "dual-control countersign retry timestamp precedes recorded countersignature"
                    )
                if now_utc >= record.expires_at:
                    raise PermissionError("dual-control request has expired")
                _validate_prelocked_first_and_grantee()
                return record
            raise ValueError(
                "dual-control request has already been countersigned by another operator"
            )
        if record.state != "pending":
            raise PermissionError("dual-control request is not pending")

        if now_utc >= record.expires_at:
            raise PermissionError("dual-control request has expired")

        # Re-verify initiating operator (and optional grantee) from the rows
        # already locked FOR SHARE before `operator_roles SHARE`.
        _validate_prelocked_first_and_grantee()

        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            cur.execute(
                "UPDATE spine.dual_control_requests "
                "SET state = 'countersigned', second_actor_ref = %s, "
                "second_operator_id = %s, second_reason = %s, countersigned_at = %s "
                "WHERE tenant_id = %s AND request_id = %s AND state = 'pending' "
                "RETURNING " + _SELECT_COLUMNS,
                (
                    second_handle,
                    second_operator_id,
                    reason,
                    now_utc,
                    tenant_id,
                    request_id,
                ),
            )
            updated = cur.fetchone()
            if updated is None:
                raise ValueError("dual-control request state changed concurrently")
            updated_record = _row_to_request(updated)
            _stage_dual_control_event(
                cur,
                tenant_id=tenant_id,
                act="countersigned",
                record=updated_record,
                actor_type=_HUMAN_ACTOR_TYPE,
                actor_ref=second_handle,
                reason=reason,
                now_utc=now_utc,
            )
    return updated_record


def refuse_dual_control(
    conn,
    *,
    tenant_id: str,
    request_id: str,
    refused_by_ref: str,
    reason: str,
    now: datetime,
) -> DualControlRequest:
    """Explicitly refuse a pending dual-control request as a second eligible operator.

    Permanently closes the request so it can never later be countersigned or
    executed. Idempotent when retried by the same refuser.
    """
    tenant_id = validate_tenant_id(tenant_id)
    request_id = validate_request_id(request_id)
    canonicalize_actor_ref(refused_by_ref, field_name="refused_by_ref")
    reason = validate_visible_reason(reason, field_name="reason")
    now_utc = validate_clock(now)
    _assert_connection_contract(conn)

    with conn.transaction():
        with conn.cursor() as cur:
            _assert_tx_read_committed(cur)
            assert_session_tenant(cur, tenant_id)
            cur.execute(
                "SELECT " + _SELECT_COLUMNS + " FROM spine.dual_control_requests "
                "WHERE tenant_id = %s AND request_id = %s FOR UPDATE",
                (tenant_id, request_id),
            )
            row = cur.fetchone()
        if row is None:
            raise ValueError("dual-control request not found in this tenant")
        record = _row_to_request(row)
        if _is_global_send_freeze_target(record.target_ref, record.action_payload):
            _require_platform_role_for_global_freeze(conn, action="refuse_dual_control")

        refuser_operator_id, refuser_handle = _resolve_authorized_operator(
            conn,
            tenant_id=tenant_id,
            actor_ref=refused_by_ref,
            power_kind=record.power_kind,
            zone=record.zone,
            field_name="refused_by_ref",
        )
        _assert_distinct_actors(
            first_actor_ref=record.first_actor_ref,
            first_operator_id=record.first_operator_id,
            second_actor_ref=refuser_handle,
            second_operator_id=refuser_operator_id,
            act_name="refuse",
        )

        if now_utc < record.created_at:
            raise ValueError("dual-control refusal timestamp precedes request creation")

        if record.state == "revoked":
            raise PermissionError("dual-control request was revoked")
        if record.state == "refused":
            same_refuser = (
                record.refused_operator_id is not None
                and record.refused_by_ref is not None
                and validate_request_id(record.refused_operator_id)
                == validate_request_id(refuser_operator_id)
                and canonicalize_actor_ref(record.refused_by_ref)
                == canonicalize_actor_ref(refuser_handle)
            )
            if same_refuser:
                if record.refused_at is None or now_utc < record.refused_at:
                    raise ValueError(
                        "dual-control refusal retry timestamp precedes recorded refusal"
                    )
                return record
            raise ValueError("dual-control request was already refused by another operator")
        if record.state != "pending":
            raise ValueError("only a pending dual-control request can be refused")
        if now_utc >= record.expires_at:
            raise PermissionError("dual-control request has expired")

        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            cur.execute(
                "UPDATE spine.dual_control_requests "
                "SET state = 'refused', refused_by_ref = %s, "
                "refused_operator_id = %s, refusal_reason = %s, refused_at = %s "
                "WHERE tenant_id = %s AND request_id = %s AND state = 'pending' "
                "RETURNING " + _SELECT_COLUMNS,
                (
                    refuser_handle,
                    refuser_operator_id,
                    reason,
                    now_utc,
                    tenant_id,
                    request_id,
                ),
            )
            updated = cur.fetchone()
            if updated is None:
                raise ValueError("dual-control request state changed concurrently")
            updated_record = _row_to_request(updated)
            _stage_dual_control_event(
                cur,
                tenant_id=tenant_id,
                act="refused",
                record=updated_record,
                actor_type=_HUMAN_ACTOR_TYPE,
                actor_ref=refuser_handle,
                reason=reason,
                now_utc=now_utc,
            )
    return updated_record


def revoke_dual_control(
    conn,
    *,
    tenant_id: str,
    request_id: str,
    revoked_by_ref: str,
    reason: str,
    now: datetime,
) -> DualControlRequest:
    """Permanently revoke a `pending` or live `countersigned` dual-control request.

    Allows the initiator to retract a pending request, OR either signer /
    another active authorized operator for `(power_kind, zone)` to revoke a
    pending or live countersigned grant before execution. Terminal once
    revoked; idempotent when retried by the same revoker at `now >= revoked_at`.
    """
    tenant_id = validate_tenant_id(tenant_id)
    request_id = validate_request_id(request_id)
    canonicalize_actor_ref(revoked_by_ref, field_name="revoked_by_ref")
    reason = validate_visible_reason(reason, field_name="reason")
    now_utc = validate_clock(now)
    _assert_connection_contract(conn)

    with conn.transaction():
        with conn.cursor() as cur:
            _assert_tx_read_committed(cur)
            assert_session_tenant(cur, tenant_id)
            cur.execute(
                "SELECT " + _SELECT_COLUMNS + " FROM spine.dual_control_requests "
                "WHERE tenant_id = %s AND request_id = %s FOR UPDATE",
                (tenant_id, request_id),
            )
            row = cur.fetchone()
        if row is None:
            raise ValueError("dual-control request not found in this tenant")
        record = _row_to_request(row)
        if _is_global_send_freeze_target(record.target_ref, record.action_payload):
            _require_platform_role_for_global_freeze(conn, action="revoke_dual_control")

        revoker_operator_id, revoker_handle = _resolve_authorized_operator(
            conn,
            tenant_id=tenant_id,
            actor_ref=revoked_by_ref,
            power_kind=record.power_kind,
            zone=record.zone,
            field_name="revoked_by_ref",
        )

        if now_utc < record.created_at:
            raise ValueError("dual-control revocation timestamp precedes request creation")

        if record.state == "revoked":
            same_revoker = (
                record.revoked_operator_id is not None
                and record.revoked_by_ref is not None
                and validate_request_id(record.revoked_operator_id)
                == validate_request_id(revoker_operator_id)
                and canonicalize_actor_ref(record.revoked_by_ref)
                == canonicalize_actor_ref(revoker_handle)
            )
            if same_revoker:
                if record.revoked_at is None or now_utc < record.revoked_at:
                    raise ValueError(
                        "dual-control revocation retry timestamp precedes recorded revocation"
                    )
                return record
            raise ValueError("dual-control request was already revoked by another operator")
        if record.state == "consumed":
            raise PermissionError("dual-control request has already been consumed")
        if record.state == "refused":
            raise ValueError("dual-control request was already refused")
        if record.state not in ("pending", "countersigned"):
            raise ValueError("only a pending or countersigned dual-control request can be revoked")
        if record.state == "countersigned":
            if record.countersigned_at is None or now_utc < record.countersigned_at:
                raise ValueError(
                    "dual-control revocation timestamp precedes countersignature"
                )
        if now_utc >= record.expires_at:
            raise PermissionError("dual-control request has expired")

        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            cur.execute(
                "UPDATE spine.dual_control_requests "
                "SET state = 'revoked', revoked_by_ref = %s, "
                "revoked_operator_id = %s, revoked_reason = %s, revoked_at = %s "
                "WHERE tenant_id = %s AND request_id = %s "
                "AND state IN ('pending', 'countersigned') "
                "RETURNING " + _SELECT_COLUMNS,
                (
                    revoker_handle,
                    revoker_operator_id,
                    reason,
                    now_utc,
                    tenant_id,
                    request_id,
                ),
            )
            updated = cur.fetchone()
            if updated is None:
                raise ValueError("dual-control request state changed concurrently")
            updated_record = _row_to_request(updated)
            _stage_dual_control_event(
                cur,
                tenant_id=tenant_id,
                act="revoked",
                record=updated_record,
                actor_type=_HUMAN_ACTOR_TYPE,
                actor_ref=revoker_handle,
                reason=reason,
                now_utc=now_utc,
            )
    return updated_record


def _require_dual_control_in_tx(
    conn,
    *,
    tenant_id: str,
    request_id: str,
    power_kind: str,
    target_ref: str,
    action_payload: Mapping[str, Any],
    now: datetime | None = None,
    zone: str | None = None,
) -> DualControlRequest:
    """Read-only verification of a countersigned grant INSIDE a caller's open
    `READ COMMITTED` transaction (acquires `FOR SHARE` on the request row so
    concurrent revocation/consumption blocks until the guarded tx ends).

    When `now is None`, evaluates `SELECT clock_timestamp()` STRICTLY AFTER
    acquiring `dual_control_requests FOR SHARE`, `spine.operators ORDER BY
    operator_id ASC FOR SHARE`, and `LOCK TABLE spine.operator_roles IN SHARE
    MODE`, so grants expiring across lock waits fail closed.
    """
    tenant_id = validate_tenant_id(tenant_id)
    request_id = validate_request_id(request_id)
    power_kind = validate_power_kind(power_kind)
    target_ref = validate_target_ref(target_ref)
    zone = _check_zone_for_power(power_kind, zone)
    now_utc: datetime | None = validate_clock(now) if now is not None else None
    cleaned_payload, payload_json = _materialize_action_payload(action_payload)
    expected_commitment = _compute_commitment_from_canonical(
        tenant_id=tenant_id,
        power_kind=power_kind,
        target_ref=target_ref,
        validated_zone=zone,
        payload_json=payload_json,
    )
    _assert_in_transaction_contract(conn)

    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT " + _SELECT_COLUMNS + " FROM spine.dual_control_requests "
            "WHERE tenant_id = %s AND request_id = %s FOR SHARE",
            (tenant_id, request_id),
        )
        row = cur.fetchone()
    if row is None:
        raise ValueError("dual-control request not found in this tenant")
    record = _row_to_request(row)
    if _is_global_send_freeze_target(target_ref, cleaned_payload) or _is_global_send_freeze_target(
        record.target_ref, record.action_payload
    ):
        _require_platform_role_for_global_freeze(
            conn, action="_require_dual_control_in_tx"
        )
    locked_op_rows, _ce, _eu, prelocked_grantee_rows = _collect_and_lock_record_operators(
        conn,
        tenant_id=tenant_id,
        record=record,
        executor=None,
    )
    _lock_operator_roles_share(conn, tenant_id=tenant_id)
    if now_utc is None:
        with conn.cursor() as cur:
            cur.execute("SELECT clock_timestamp()")
            now_utc = validate_clock(cur.fetchone()[0])
    _verify_countersigned_record(
        conn,
        record=record,
        tenant_id=tenant_id,
        power_kind=power_kind,
        target_ref=target_ref,
        expected_commitment=expected_commitment,
        zone=zone,
        now_utc=now_utc,
        lock_roles=False,
        prelocked_operator_rows=locked_op_rows,
        prelocked_grantee_rows=prelocked_grantee_rows,
    )
    return record


def _require_dual_control_with_executor(
    conn,
    *,
    tenant_id: str,
    request_id: str,
    power_kind: str,
    target_ref: str,
    action_payload: Mapping[str, Any],
    executed_by_ref: str,
    now: datetime | None = None,
    zone: str | None = None,
    require_human_executor: bool = False,
) -> DualControlRequest:
    """Read-only (`consume=False`) verification of BOTH a countersigned grant
    AND its executing actor inside ONE `READ COMMITTED` transaction, preserving
    the strict acyclic lock order `dual_control_requests -> operators -> operator_roles`.

    When `now is None`, evaluates `SELECT clock_timestamp()` STRICTLY AFTER
    acquiring all three locks inside the transaction (and AFTER checking
    `_assert_connection_contract(conn)`, keeping `autocommit=False, IDLE` safe).
    """
    _validate_bool(require_human_executor, field_name="require_human_executor")
    tenant_id = validate_tenant_id(tenant_id)
    request_id = validate_request_id(request_id)
    power_kind = validate_power_kind(power_kind)
    target_ref = validate_target_ref(target_ref)
    zone = _check_zone_for_power(power_kind, zone)
    executor = validate_target_ref(executed_by_ref)
    now_utc: datetime | None = validate_clock(now) if now is not None else None
    cleaned_payload, payload_json = _materialize_action_payload(action_payload)
    expected_commitment = _compute_commitment_from_canonical(
        tenant_id=tenant_id,
        power_kind=power_kind,
        target_ref=target_ref,
        validated_zone=zone,
        payload_json=payload_json,
    )
    _assert_connection_contract(conn)
    if _is_global_send_freeze_target(target_ref, cleaned_payload):
        _require_platform_role_for_global_freeze(
            conn, action="_require_dual_control_with_executor"
        )

    with conn.transaction():
        with conn.cursor() as cur:
            _assert_tx_read_committed(cur)
            assert_session_tenant(cur, tenant_id)
            cur.execute(
                "SELECT " + _SELECT_COLUMNS + " FROM spine.dual_control_requests "
                "WHERE tenant_id = %s AND request_id = %s FOR SHARE",
                (tenant_id, request_id),
            )
            row = cur.fetchone()
        if row is None:
            raise ValueError("dual-control request not found in this tenant")
        record = _row_to_request(row)
        if _is_global_send_freeze_target(record.target_ref, record.action_payload):
            _require_platform_role_for_global_freeze(
                conn, action="_require_dual_control_with_executor"
            )
        locked_op_rows, canon_exec, exec_uuid, prelocked_grantee_rows = (
            _collect_and_lock_record_operators(
                conn,
                tenant_id=tenant_id,
                record=record,
                executor=executor,
            )
        )
        assert canon_exec is not None
        actor_type, actor_ref = _resolve_executor_from_locked_rows(
            locked_op_rows,
            executor=executor,
            canonical_ref=canon_exec,
            as_uuid=exec_uuid,
            require_human=require_human_executor,
        )
        _lock_operator_roles_share(conn, tenant_id=tenant_id)
        if actor_type == _HUMAN_ACTOR_TYPE and power_kind in _OPERATIONAL_SHIELD_BARRED_POWERS:
            with conn.cursor() as cur:
                if roles.is_shield_seat(cur, tenant_id, actor_ref):
                    raise roles.ShieldSeatRefused()
        if now_utc is None:
            with conn.cursor() as cur:
                cur.execute("SELECT clock_timestamp()")
                now_utc = validate_clock(cur.fetchone()[0])
        _verify_countersigned_record(
            conn,
            record=record,
            tenant_id=tenant_id,
            power_kind=power_kind,
            target_ref=target_ref,
            expected_commitment=expected_commitment,
            zone=zone,
            now_utc=now_utc,
            lock_roles=False,
            prelocked_operator_rows=locked_op_rows,
            prelocked_grantee_rows=prelocked_grantee_rows,
        )
    return record


def require_dual_control(
    conn,
    *,
    tenant_id: str,
    request_id: str,
    power_kind: str,
    target_ref: str,
    action_payload: Mapping[str, Any],
    now: datetime,
    zone: str | None = None,
) -> DualControlRequest:
    """Read-only fail-closed verification gate for a countersigned dual-control request."""
    tenant_id = validate_tenant_id(tenant_id)
    request_id = validate_request_id(request_id)
    power_kind = validate_power_kind(power_kind)
    target_ref = validate_target_ref(target_ref)
    zone = _check_zone_for_power(power_kind, zone)
    now_utc = validate_clock(now)
    cleaned_payload, payload_json = _materialize_action_payload(action_payload)
    expected_commitment = _compute_commitment_from_canonical(
        tenant_id=tenant_id,
        power_kind=power_kind,
        target_ref=target_ref,
        validated_zone=zone,
        payload_json=payload_json,
    )
    _assert_connection_contract(conn)
    if _is_global_send_freeze_target(target_ref, cleaned_payload):
        _require_platform_role_for_global_freeze(conn, action="require_dual_control")

    with conn.transaction():
        with conn.cursor() as cur:
            _assert_tx_read_committed(cur)
            assert_session_tenant(cur, tenant_id)
            cur.execute(
                "SELECT " + _SELECT_COLUMNS + " FROM spine.dual_control_requests "
                "WHERE tenant_id = %s AND request_id = %s FOR SHARE",
                (tenant_id, request_id),
            )
            row = cur.fetchone()
        if row is None:
            raise ValueError("dual-control request not found in this tenant")
        record = _row_to_request(row)
        if _is_global_send_freeze_target(record.target_ref, record.action_payload):
            _require_platform_role_for_global_freeze(conn, action="require_dual_control")
        locked_op_rows, _ce, _eu, prelocked_grantee_rows = (
            _collect_and_lock_record_operators(
                conn,
                tenant_id=tenant_id,
                record=record,
                executor=None,
            )
        )
        _lock_operator_roles_share(conn, tenant_id=tenant_id)
        _verify_countersigned_record(
            conn,
            record=record,
            tenant_id=tenant_id,
            power_kind=power_kind,
            target_ref=target_ref,
            expected_commitment=expected_commitment,
            zone=zone,
            now_utc=now_utc,
            lock_roles=False,
            prelocked_operator_rows=locked_op_rows,
            prelocked_grantee_rows=prelocked_grantee_rows,
        )
    return record


def _assert_in_transaction_contract(conn) -> None:
    """Verify caller holds an open `with conn.transaction():` on an
    `autocommit=True`, `READ COMMITTED` connection before calling
    `_consume_dual_control_in_tx`.
    """
    try:
        autocommit = bool(conn.autocommit)
        status = conn.info.transaction_status
    except AttributeError as exc:
        raise ValueError(
            "in-transaction dual-control consumption requires a psycopg-compatible "
            "autocommit READ COMMITTED connection inside an open transaction"
        ) from exc
    if not autocommit or status != psycopg.pq.TransactionStatus.INTRANS:
        raise ValueError(
            f"_consume_dual_control_in_tx must be called inside an open "
            f"conn.transaction() on an autocommit connection "
            f"(autocommit={autocommit}, status={status!r})"
        )
    _assert_conn_isolation_attr(conn)
    with conn.cursor() as cur:
        _assert_tx_read_committed(cur)


def _consume_dual_control_in_tx(
    conn,
    *,
    tenant_id: str,
    request_id: str,
    power_kind: str,
    target_ref: str,
    action_payload: Mapping[str, Any],
    executed_by_ref: str,
    now: datetime | None = None,
    zone: str | None = None,
    require_human_executor: bool = False,
) -> DualControlRequest:
    """Verify and consume a countersigned dual-control grant INSIDE a caller-owned
    `with conn.transaction():` block so consumption, `spine.event_staging`, and
    the guarded domain action commit or roll back atomically together.

    When `now is None`, evaluates `SELECT clock_timestamp()` STRICTLY AFTER
    acquiring `dual_control_requests FOR UPDATE`, `spine.operators ORDER BY
    operator_id ASC FOR SHARE`, and `LOCK TABLE spine.operator_roles IN SHARE
    MODE`, so grants that expire during lock waits are refused fail-closed.

    The wired door MUST call `_assert_connection_contract(conn)` before opening
    `with conn.transaction():` and then call this helper inside that transaction.
    """
    _validate_bool(require_human_executor, field_name="require_human_executor")
    tenant_id = validate_tenant_id(tenant_id)
    request_id = validate_request_id(request_id)
    power_kind = validate_power_kind(power_kind)
    target_ref = validate_target_ref(target_ref)
    zone = _check_zone_for_power(power_kind, zone)
    executor = validate_target_ref(executed_by_ref)
    now_utc: datetime | None = validate_clock(now) if now is not None else None
    cleaned_payload, payload_json = _materialize_action_payload(action_payload)
    expected_commitment = _compute_commitment_from_canonical(
        tenant_id=tenant_id,
        power_kind=power_kind,
        target_ref=target_ref,
        validated_zone=zone,
        payload_json=payload_json,
    )
    _assert_in_transaction_contract(conn)
    if _is_global_send_freeze_target(target_ref, cleaned_payload):
        _require_platform_role_for_global_freeze(conn, action="consume_dual_control")

    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT " + _SELECT_COLUMNS + " FROM spine.dual_control_requests "
            "WHERE tenant_id = %s AND request_id = %s FOR UPDATE",
            (tenant_id, request_id),
        )
        row = cur.fetchone()
    if row is None:
        raise ValueError("dual-control request not found in this tenant")
    record = _row_to_request(row)
    if _is_global_send_freeze_target(record.target_ref, record.action_payload):
        _require_platform_role_for_global_freeze(conn, action="consume_dual_control")
    # Strict acyclic lock order: `dual_control_requests FOR UPDATE` ->
    # ONE `spine.operators ORDER BY operator_id ASC FOR SHARE` ->
    # `LOCK TABLE spine.operator_roles IN SHARE MODE` -> post-lock `clock_timestamp()`.
    locked_op_rows, canon_exec, exec_uuid, prelocked_grantee_rows = (
        _collect_and_lock_record_operators(
            conn,
            tenant_id=tenant_id,
            record=record,
            executor=executor,
        )
    )
    assert canon_exec is not None
    actor_type, actor_ref = _resolve_executor_from_locked_rows(
        locked_op_rows,
        executor=executor,
        canonical_ref=canon_exec,
        as_uuid=exec_uuid,
        require_human=require_human_executor,
    )
    _lock_operator_roles_share(conn, tenant_id=tenant_id)
    if actor_type == _HUMAN_ACTOR_TYPE and power_kind in _OPERATIONAL_SHIELD_BARRED_POWERS:
        with conn.cursor() as cur:
            if roles.is_shield_seat(cur, tenant_id, actor_ref):
                raise roles.ShieldSeatRefused()
    if now_utc is None:
        with conn.cursor() as cur:
            cur.execute("SELECT clock_timestamp()")
            now_utc = validate_clock(cur.fetchone()[0])
    _verify_countersigned_record(
        conn,
        record=record,
        tenant_id=tenant_id,
        power_kind=power_kind,
        target_ref=target_ref,
        expected_commitment=expected_commitment,
        zone=zone,
        now_utc=now_utc,
        lock_roles=False,
        prelocked_operator_rows=locked_op_rows,
        prelocked_grantee_rows=prelocked_grantee_rows,
    )
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "UPDATE spine.dual_control_requests "
            "SET state = 'consumed', consumed_at = %s, consumed_by_ref = %s "
            "WHERE tenant_id = %s AND request_id = %s AND state = 'countersigned' "
            "RETURNING " + _SELECT_COLUMNS,
            (now_utc, actor_ref, tenant_id, request_id),
        )
        updated = cur.fetchone()
        if updated is None:
            raise PermissionError("dual-control request has already been consumed")
        updated_record = _row_to_request(updated)
        _stage_dual_control_event(
            cur,
            tenant_id=tenant_id,
            act="consumed",
            record=updated_record,
            actor_type=actor_type,
            actor_ref=actor_ref,
            reason=None,
            now_utc=now_utc,
        )
    return updated_record


def consume_dual_control(
    conn,
    *,
    tenant_id: str,
    request_id: str,
    power_kind: str,
    target_ref: str,
    action_payload: Mapping[str, Any],
    executed_by_ref: str,
    now: datetime | None = None,
    zone: str | None = None,
    require_human_executor: bool = False,
) -> DualControlRequest:
    """Atomically verify and consume a countersigned dual-control authorization (single-use)."""
    _validate_bool(require_human_executor, field_name="require_human_executor")
    tenant_id = validate_tenant_id(tenant_id)
    request_id = validate_request_id(request_id)
    power_kind = validate_power_kind(power_kind)
    target_ref = validate_target_ref(target_ref)
    zone = _check_zone_for_power(power_kind, zone)
    executor = validate_target_ref(executed_by_ref)
    now_utc: datetime | None = validate_clock(now) if now is not None else None
    # Materialize payload ONCE before opening a transaction
    cleaned_payload, _payload_json = _materialize_action_payload(action_payload)
    _assert_connection_contract(conn)
    if _is_global_send_freeze_target(target_ref, cleaned_payload):
        _require_platform_role_for_global_freeze(conn, action="consume_dual_control")

    with conn.transaction():
        return _consume_dual_control_in_tx(
            conn,
            tenant_id=tenant_id,
            request_id=request_id,
            power_kind=power_kind,
            target_ref=target_ref,
            action_payload=cleaned_payload,
            executed_by_ref=executor,
            now=now_utc,
            zone=zone,
            require_human_executor=require_human_executor,
        )


# ── Explicit Typed Enforcement Entry Points for All Four Gravest Powers ─


def build_over_cap_send_payload(
    *,
    notice_id: str,
    recipient_count: int,
    artifact_hash: bytes | bytearray | memoryview | str,
    zone: str | None = None,
) -> tuple[str, dict[str, Any]]:
    """Build canonical `(target_ref, payload)` bound to `(notice_id, recipient_count, artifact_hash)`.

    `over_cap_send` is strictly campus-wide (`zone=None`) so caller-chosen
    zones can never let zoned-only approvers authorize a send outside their
    scope.
    """
    target_ref = validate_request_id(notice_id)
    if type(recipient_count) is not int or recipient_count <= 0:
        raise ValueError("recipient_count must be a positive integer")
    artifact_hex = _normalize_digest_bytes(artifact_hash, field_name="artifact_hash").hex()
    validated_zone = _check_zone_for_power(POWER_OVER_CAP_SEND, zone)
    return (
        target_ref,
        {
            "notice_id": target_ref,
            "recipient_count": recipient_count,
            "artifact_hash": artifact_hex,
            "zone": validated_zone,
        },
    )


def _load_and_validate_consumed_over_cap_record(
    conn,
    *,
    tenant_id: str,
    request_id: str,
    target_ref: str,
    expected_commitment: bytes,
    now_utc: datetime | None,
) -> DualControlRequest:
    """Load one consumed `over_cap_send` request and validate all row-level
    shape, commitment, causal-timestamp, expiry, and distinct-actor invariants
    (acquires NO `spine.operators` or `spine.operator_roles` locks)."""
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT " + _SELECT_COLUMNS + " FROM spine.dual_control_requests "
            "WHERE tenant_id = %s AND request_id = %s",
            (tenant_id, request_id),
        )
        row = cur.fetchone()
    if row is None:
        raise ValueError("dual-control request not found in this tenant")
    record = _row_to_request(row)

    validate_target_ref(record.target_ref)
    validate_visible_reason(record.reason, field_name="reason")
    if record.power_kind != POWER_OVER_CAP_SEND:
        raise ValueError("dual-control request power_kind is not over_cap_send")
    if record.target_ref != target_ref:
        raise ValueError("dual-control request target_ref does not match notice")
    if record.zone is not None:
        raise ValueError("over_cap_send dual-control request must be campus-wide")
    persisted_commitment = compute_action_commitment(
        tenant_id=record.tenant_id,
        power_kind=record.power_kind,
        target_ref=record.target_ref,
        action_payload=record.action_payload,
        zone=record.zone,
    )
    if not hmac.compare_digest(record.action_commitment, persisted_commitment):
        raise ValueError(
            "dual-control persisted action_payload does not match action_commitment"
        )
    if not hmac.compare_digest(record.action_commitment, expected_commitment):
        raise ValueError("dual-control action_commitment mismatch")
    if record.state != "consumed":
        raise PermissionError("dual-control request is not in consumed state")
    if record.second_reason is None:
        raise ValueError("dual-control request is missing countersignature reason")
    validate_visible_reason(record.second_reason, field_name="second_reason")
    if record.countersigned_at is None or record.consumed_at is None:
        raise ValueError("dual-control consumed request is missing timestamps")
    if now_utc is not None:
        if now_utc < record.created_at:
            raise ValueError("dual-control verification timestamp precedes request creation")
        if now_utc < record.consumed_at or now_utc < record.countersigned_at:
            raise ValueError("dual-control verification timestamp precedes consumption")
        if now_utc >= record.expires_at:
            raise PermissionError("dual-control request has expired")
    if record.second_actor_ref is None or record.second_operator_id is None:
        raise PermissionError("dual-control request is missing countersigner identity")

    _assert_distinct_actors(
        first_actor_ref=record.first_actor_ref,
        first_operator_id=record.first_operator_id,
        second_actor_ref=record.second_actor_ref,
        second_operator_id=record.second_operator_id,
        act_name="authorize",
    )
    return record


def _verify_consumed_over_cap_send_body(
    conn,
    *,
    tenant_id: str,
    request_id: str,
    target_ref: str,
    expected_commitment: bytes,
    now_utc: datetime | None,
) -> DualControlRequest:
    record = _load_and_validate_consumed_over_cap_record(
        conn,
        tenant_id=tenant_id,
        request_id=request_id,
        target_ref=target_ref,
        expected_commitment=expected_commitment,
        now_utc=now_utc,
    )
    assert record.second_actor_ref is not None and record.second_operator_id is not None
    locked_rows = _lock_operators_for_share(
        conn,
        tenant_id=tenant_id,
        handles_lower=(),
        operator_ids=(record.first_operator_id, record.second_operator_id),
    )
    _lock_operator_roles_share(conn, tenant_id=tenant_id)
    if now_utc is None:
        with conn.cursor() as cur:
            cur.execute("SELECT clock_timestamp()")
            now_utc = validate_clock(cur.fetchone()[0])
        assert record.consumed_at is not None and record.countersigned_at is not None
        if now_utc < record.created_at:
            raise ValueError("dual-control verification timestamp precedes request creation")
        if now_utc < record.consumed_at or now_utc < record.countersigned_at:
            raise ValueError("dual-control verification timestamp precedes consumption")
        if now_utc >= record.expires_at:
            raise PermissionError("dual-control request has expired")
    first_op_id, first_handle = _validate_persisted_signer_row(
        locked_rows,
        expected_operator_id=record.first_operator_id,
        expected_handle=record.first_actor_ref,
        field_name="first_actor_ref",
    )
    second_op_id, second_handle = _validate_persisted_signer_row(
        locked_rows,
        expected_operator_id=record.second_operator_id,
        expected_handle=record.second_actor_ref,
        field_name="second_actor_ref",
    )
    _assert_distinct_actors(
        first_actor_ref=first_handle,
        first_operator_id=first_op_id,
        second_actor_ref=second_handle,
        second_operator_id=second_op_id,
        act_name="authorize",
    )
    _assert_operator_role_authorized(
        conn,
        tenant_id=tenant_id,
        handle=first_handle,
        power_kind=POWER_OVER_CAP_SEND,
        zone=None,
    )
    _assert_operator_role_authorized(
        conn,
        tenant_id=tenant_id,
        handle=second_handle,
        power_kind=POWER_OVER_CAP_SEND,
        zone=None,
    )
    return record


def _verify_any_consumed_over_cap_send_in_tx(
    conn,
    *,
    tenant_id: str,
    request_ids: Iterable[str],
    notice_id: str,
    recipient_count: int,
    artifact_hash: bytes | bytearray | memoryview | str,
    now: datetime | None = None,
) -> DualControlRequest:
    """Two-phase multi-candidate sibling of `_verify_consumed_over_cap_send_in_tx`.

    Preserves the strict canonical lock order (ONE `spine.operators ORDER BY
    operator_id ASC FOR SHARE` query across all candidate persisted signers by
    exact `operator_id`, strictly BEFORE a single `LOCK TABLE
    spine.operator_roles IN SHARE MODE`), preventing both 40P01 AB-BA deadlocks
    and case-variant seat bricking.
    """
    tenant_id = validate_tenant_id(tenant_id)
    now_utc: datetime | None = validate_clock(now) if now is not None else None
    target_ref, payload = build_over_cap_send_payload(
        notice_id=notice_id,
        recipient_count=recipient_count,
        artifact_hash=artifact_hash,
        zone=None,
    )
    expected_commitment = compute_action_commitment(
        tenant_id=tenant_id,
        power_kind=POWER_OVER_CAP_SEND,
        target_ref=target_ref,
        action_payload=payload,
        zone=None,
    )
    _assert_in_transaction_contract(conn)

    # Phase 1a: load & shape-validate each candidate (zero operator/role locks).
    shape_ok: list[DualControlRequest] = []
    last_exc: Exception | None = None
    for raw_req_id in request_ids:
        try:
            canon_req_id = validate_request_id(raw_req_id)
            rec = _load_and_validate_consumed_over_cap_record(
                conn,
                tenant_id=tenant_id,
                request_id=canon_req_id,
                target_ref=target_ref,
                expected_commitment=expected_commitment,
                now_utc=now_utc,
            )
            shape_ok.append(rec)
        except (ValueError, PermissionError) as exc:
            last_exc = exc
    if not shape_ok:
        if last_exc is not None:
            raise last_exc
        raise PermissionError("no consumed over_cap_send dual-control candidates")

    # Phase 1b: acquire ONE ordered `spine.operators ORDER BY operator_id ASC
    # FOR SHARE` lock across ALL persisted signer UUIDs strictly BEFORE taking
    # `LOCK TABLE spine.operator_roles IN SHARE MODE`.
    all_signer_ids: list[str] = []
    for rec in shape_ok:
        assert rec.second_operator_id is not None
        all_signer_ids.append(validate_request_id(rec.first_operator_id))
        all_signer_ids.append(validate_request_id(rec.second_operator_id))
    locked_rows = _lock_operators_for_share(
        conn,
        tenant_id=tenant_id,
        handles_lower=(),
        operator_ids=all_signer_ids,
    )

    # Phase 2: acquire `LOCK TABLE spine.operator_roles IN SHARE MODE` ONCE,
    # strictly after `spine.operators FOR SHARE`, then evaluate post-lock
    # `clock_timestamp()` (if `now is None`) and verify signers/roles in
    # original candidate priority order.
    _lock_operator_roles_share(conn, tenant_id=tenant_id)
    if now_utc is None:
        with conn.cursor() as cur:
            cur.execute("SELECT clock_timestamp()")
            now_utc = validate_clock(cur.fetchone()[0])

    for rec in shape_ok:
        assert (
            rec.second_actor_ref is not None
            and rec.second_operator_id is not None
            and rec.consumed_at is not None
            and rec.countersigned_at is not None
        )
        try:
            if now_utc < rec.created_at:
                raise ValueError("dual-control verification timestamp precedes request creation")
            if now_utc < rec.consumed_at or now_utc < rec.countersigned_at:
                raise ValueError("dual-control verification timestamp precedes consumption")
            if now_utc >= rec.expires_at:
                raise PermissionError("dual-control request has expired")
            first_op_id, first_handle = _validate_persisted_signer_row(
                locked_rows,
                expected_operator_id=rec.first_operator_id,
                expected_handle=rec.first_actor_ref,
                field_name="first_actor_ref",
            )
            second_op_id, second_handle = _validate_persisted_signer_row(
                locked_rows,
                expected_operator_id=rec.second_operator_id,
                expected_handle=rec.second_actor_ref,
                field_name="second_actor_ref",
            )
            _assert_distinct_actors(
                first_actor_ref=first_handle,
                first_operator_id=first_op_id,
                second_actor_ref=second_handle,
                second_operator_id=second_op_id,
                act_name="authorize",
            )
            _assert_operator_role_authorized(
                conn,
                tenant_id=tenant_id,
                handle=first_handle,
                power_kind=POWER_OVER_CAP_SEND,
                zone=None,
            )
            _assert_operator_role_authorized(
                conn,
                tenant_id=tenant_id,
                handle=second_handle,
                power_kind=POWER_OVER_CAP_SEND,
                zone=None,
            )
            return rec
        except (ValueError, PermissionError) as exc:
            last_exc = exc
    assert last_exc is not None
    raise last_exc


def _verify_consumed_over_cap_send_in_tx(
    conn,
    *,
    tenant_id: str,
    request_id: str,
    notice_id: str,
    recipient_count: int,
    artifact_hash: bytes | bytearray | memoryview | str,
    now: datetime | None = None,
) -> DualControlRequest:
    """In-transaction sibling of `verify_consumed_over_cap_send` for doors
    already inside `with conn.transaction():` (e.g. `dispatch.verify_hold_epoch`)."""
    tenant_id = validate_tenant_id(tenant_id)
    request_id = validate_request_id(request_id)
    now_utc: datetime | None = validate_clock(now) if now is not None else None
    target_ref, payload = build_over_cap_send_payload(
        notice_id=notice_id,
        recipient_count=recipient_count,
        artifact_hash=artifact_hash,
        zone=None,
    )
    expected_commitment = compute_action_commitment(
        tenant_id=tenant_id,
        power_kind=POWER_OVER_CAP_SEND,
        target_ref=target_ref,
        action_payload=payload,
        zone=None,
    )
    _assert_in_transaction_contract(conn)
    return _verify_consumed_over_cap_send_body(
        conn,
        tenant_id=tenant_id,
        request_id=request_id,
        target_ref=target_ref,
        expected_commitment=expected_commitment,
        now_utc=now_utc,
    )


def verify_consumed_over_cap_send(
    conn,
    *,
    tenant_id: str,
    request_id: str,
    notice_id: str,
    recipient_count: int,
    artifact_hash: bytes | bytearray | memoryview | str,
    now: datetime,
) -> DualControlRequest:
    """Verify an already-consumed campus-wide `over_cap_send` grant bound to
    this exact `(tenant_id, notice_id, recipient_count, artifact_hash)` whose
    TTL has not expired and whose two distinct campus-wide approvers are STILL
    active and authorized right now.

    Used by `dispatch.verify_hold_epoch` on same-notice retry/re-evaluation
    after initial single-use consumption so an unconsumed grant can never be
    replayed indefinitely while a legitimately consumed same-notice hold
    release still re-checks signer liveness and exact notice binding.
    """
    tenant_id = validate_tenant_id(tenant_id)
    request_id = validate_request_id(request_id)
    now_utc = validate_clock(now)
    target_ref, payload = build_over_cap_send_payload(
        notice_id=notice_id,
        recipient_count=recipient_count,
        artifact_hash=artifact_hash,
        zone=None,
    )
    expected_commitment = compute_action_commitment(
        tenant_id=tenant_id,
        power_kind=POWER_OVER_CAP_SEND,
        target_ref=target_ref,
        action_payload=payload,
        zone=None,
    )
    _assert_connection_contract(conn)
    with conn.transaction():
        with conn.cursor() as cur:
            _assert_tx_read_committed(cur)
        return _verify_consumed_over_cap_send_body(
            conn,
            tenant_id=tenant_id,
            request_id=request_id,
            target_ref=target_ref,
            expected_commitment=expected_commitment,
            now_utc=now_utc,
        )


def initiate_over_cap_send(
    conn,
    *,
    tenant_id: str,
    notice_id: str,
    recipient_count: int,
    artifact_hash: bytes | bytearray | memoryview | str,
    first_actor_ref: str,
    reason: str,
    ttl_seconds: int,
    now: datetime,
    zone: str | None = None,
) -> DualControlRequest:
    target_ref, payload = build_over_cap_send_payload(
        notice_id=notice_id,
        recipient_count=recipient_count,
        artifact_hash=artifact_hash,
        zone=zone,
    )
    return initiate_dual_control(
        conn,
        tenant_id=tenant_id,
        power_kind=POWER_OVER_CAP_SEND,
        target_ref=target_ref,
        action_payload=payload,
        first_actor_ref=first_actor_ref,
        reason=reason,
        ttl_seconds=ttl_seconds,
        now=now,
        zone=zone,
    )


def authorize_over_cap_send(
    conn,
    *,
    tenant_id: str,
    request_id: str,
    notice_id: str,
    recipient_count: int,
    artifact_hash: bytes | bytearray | memoryview | str,
    executed_by_ref: str,
    now: datetime | None = None,
    zone: str | None = None,
    consume: bool = True,
) -> DualControlRequest:
    _validate_bool(consume, field_name="consume")
    target_ref, payload = build_over_cap_send_payload(
        notice_id=notice_id,
        recipient_count=recipient_count,
        artifact_hash=artifact_hash,
        zone=zone,
    )
    validated_executor = validate_target_ref(executed_by_ref)
    if consume:
        return consume_dual_control(
            conn,
            tenant_id=tenant_id,
            request_id=request_id,
            power_kind=POWER_OVER_CAP_SEND,
            target_ref=target_ref,
            action_payload=payload,
            executed_by_ref=validated_executor,
            now=now,
            zone=zone,
        )
    return _require_dual_control_with_executor(
        conn,
        tenant_id=tenant_id,
        request_id=request_id,
        power_kind=POWER_OVER_CAP_SEND,
        target_ref=target_ref,
        action_payload=payload,
        executed_by_ref=validated_executor,
        now=now,
        zone=zone,
    )


def build_structural_graph_edit_payload(
    *,
    graph_id: str,
    release_hash: bytes | bytearray | memoryview | str,
) -> tuple[str, dict[str, Any]]:
    """Build canonical `(target_ref, payload)` bound to `(graph_id, release_hash)`."""
    target_ref = validate_target_ref(graph_id)
    release_hex = _normalize_digest_bytes(release_hash, field_name="release_hash").hex()
    return (
        target_ref,
        {
            "graph_id": target_ref,
            "release_hash": release_hex,
        },
    )


def initiate_structural_graph_edit(
    conn,
    *,
    tenant_id: str,
    graph_id: str,
    release_hash: bytes | bytearray | memoryview | str,
    first_actor_ref: str,
    reason: str,
    ttl_seconds: int,
    now: datetime,
) -> DualControlRequest:
    target_ref, payload = build_structural_graph_edit_payload(
        graph_id=graph_id,
        release_hash=release_hash,
    )
    return initiate_dual_control(
        conn,
        tenant_id=tenant_id,
        power_kind=POWER_STRUCTURAL_GRAPH_EDIT,
        target_ref=target_ref,
        action_payload=payload,
        first_actor_ref=first_actor_ref,
        reason=reason,
        ttl_seconds=ttl_seconds,
        now=now,
        zone=None,
    )


def authorize_structural_graph_edit(
    conn,
    *,
    tenant_id: str,
    request_id: str,
    graph_id: str,
    release_hash: bytes | bytearray | memoryview | str,
    executed_by_ref: str,
    now: datetime,
    consume: bool = True,
) -> DualControlRequest:
    _validate_bool(consume, field_name="consume")
    target_ref, payload = build_structural_graph_edit_payload(
        graph_id=graph_id,
        release_hash=release_hash,
    )
    validated_executor = validate_target_ref(executed_by_ref)
    if consume:
        return consume_dual_control(
            conn,
            tenant_id=tenant_id,
            request_id=request_id,
            power_kind=POWER_STRUCTURAL_GRAPH_EDIT,
            target_ref=target_ref,
            action_payload=payload,
            executed_by_ref=validated_executor,
            now=now,
            zone=None,
        )
    return _require_dual_control_with_executor(
        conn,
        tenant_id=tenant_id,
        request_id=request_id,
        power_kind=POWER_STRUCTURAL_GRAPH_EDIT,
        target_ref=target_ref,
        action_payload=payload,
        executed_by_ref=validated_executor,
        now=now,
        zone=None,
    )


def build_bulk_person_export_payload(
    *,
    export_scope: str,
    subject_count: int,
    query_hash: bytes | bytearray | memoryview | str,
) -> tuple[str, dict[str, Any]]:
    """Build canonical `(target_ref, payload)` bound to `(export_scope, subject_count, query_hash)`."""
    target_ref = validate_target_ref(export_scope)
    if type(subject_count) is not int or subject_count <= 0:
        raise ValueError("subject_count must be a positive integer")
    query_hex = _normalize_digest_bytes(query_hash, field_name="query_hash").hex()
    return (
        target_ref,
        {
            "export_scope": target_ref,
            "subject_count": subject_count,
            "query_hash": query_hex,
        },
    )


def initiate_bulk_person_export(
    conn,
    *,
    tenant_id: str,
    export_scope: str,
    subject_count: int,
    query_hash: bytes | bytearray | memoryview | str,
    first_actor_ref: str,
    reason: str,
    ttl_seconds: int,
    now: datetime,
) -> DualControlRequest:
    target_ref, payload = build_bulk_person_export_payload(
        export_scope=export_scope,
        subject_count=subject_count,
        query_hash=query_hash,
    )
    return initiate_dual_control(
        conn,
        tenant_id=tenant_id,
        power_kind=POWER_BULK_PERSON_EXPORT,
        target_ref=target_ref,
        action_payload=payload,
        first_actor_ref=first_actor_ref,
        reason=reason,
        ttl_seconds=ttl_seconds,
        now=now,
        zone=None,
    )


def authorize_bulk_person_export(
    conn,
    *,
    tenant_id: str,
    request_id: str,
    export_scope: str,
    subject_count: int,
    query_hash: bytes | bytearray | memoryview | str,
    executed_by_ref: str,
    now: datetime,
    consume: bool = True,
) -> DualControlRequest:
    _validate_bool(consume, field_name="consume")
    target_ref, payload = build_bulk_person_export_payload(
        export_scope=export_scope,
        subject_count=subject_count,
        query_hash=query_hash,
    )
    validated_executor = validate_target_ref(executed_by_ref)
    if consume:
        return consume_dual_control(
            conn,
            tenant_id=tenant_id,
            request_id=request_id,
            power_kind=POWER_BULK_PERSON_EXPORT,
            target_ref=target_ref,
            action_payload=payload,
            executed_by_ref=validated_executor,
            now=now,
            zone=None,
        )
    return _require_dual_control_with_executor(
        conn,
        tenant_id=tenant_id,
        request_id=request_id,
        power_kind=POWER_BULK_PERSON_EXPORT,
        target_ref=target_ref,
        action_payload=payload,
        executed_by_ref=validated_executor,
        now=now,
        zone=None,
    )


def build_privileged_capability_grant_payload(
    *,
    grantee_ref: str,
    capability_name: str,
    zone: str | None = None,
) -> tuple[str, dict[str, Any]]:
    """Build canonical `(target_ref, payload)` bound to `(grantee_ref, capability_name, zone)`.

    Enforces `0137`'s campus-wide law for shield roles (`zone is None`) and uses
    length-prefixed target framing so `zone=None` vs `zone='*'` and colon-split
    handle/capability names can never collide.
    """
    canonical_grantee = canonicalize_actor_ref(grantee_ref, field_name="grantee_ref")
    if type(capability_name) is not str:
        raise ValueError("capability_name must be a non-empty string")
    _assert_no_forbidden_chars(capability_name, field_name="capability_name")
    if not _CAPABILITY_RE.fullmatch(capability_name):
        raise ValueError(
            "capability_name must match ^[a-z0-9_.:-]{1,64}$"
        )
    validated_zone = validate_zone(zone)
    if capability_name in SHIELD_ROLES and validated_zone is not None:
        raise ValueError(
            f"{capability_name} is a campus-wide shield role and does not accept a zone scope"
        )
    grantee_part = f"{len(canonical_grantee)}:{canonical_grantee}"
    cap_part = f"{len(capability_name)}:{capability_name}"
    zone_part = (
        "campus"
        if validated_zone is None
        else f"zone:{len(validated_zone)}:{validated_zone}"
    )
    target_ref = f"capgrant|{grantee_part}|{cap_part}|{zone_part}"
    return (
        validate_target_ref(target_ref),
        {
            "grantee_ref": canonical_grantee,
            "capability_name": capability_name,
            "zone": validated_zone,
        },
    )


def initiate_privileged_capability_grant(
    conn,
    *,
    tenant_id: str,
    grantee_ref: str,
    capability_name: str,
    zone: str | None,
    first_actor_ref: str,
    reason: str,
    ttl_seconds: int,
    now: datetime,
) -> DualControlRequest:
    target_ref, payload = build_privileged_capability_grant_payload(
        grantee_ref=grantee_ref,
        capability_name=capability_name,
        zone=zone,
    )
    return initiate_dual_control(
        conn,
        tenant_id=tenant_id,
        power_kind=POWER_PRIVILEGED_CAPABILITY_GRANT,
        target_ref=target_ref,
        action_payload=payload,
        first_actor_ref=first_actor_ref,
        reason=reason,
        ttl_seconds=ttl_seconds,
        now=now,
        zone=zone,
    )


def authorize_privileged_capability_grant(
    conn,
    *,
    tenant_id: str,
    request_id: str,
    grantee_ref: str,
    capability_name: str,
    zone: str | None,
    executed_by_ref: str,
    now: datetime,
    consume: bool = True,
) -> DualControlRequest:
    _validate_bool(consume, field_name="consume")
    target_ref, payload = build_privileged_capability_grant_payload(
        grantee_ref=grantee_ref,
        capability_name=capability_name,
        zone=zone,
    )
    validated_executor = validate_target_ref(executed_by_ref)
    if consume:
        return consume_dual_control(
            conn,
            tenant_id=tenant_id,
            request_id=request_id,
            power_kind=POWER_PRIVILEGED_CAPABILITY_GRANT,
            target_ref=target_ref,
            action_payload=payload,
            executed_by_ref=validated_executor,
            now=now,
            zone=zone,
        )
    return _require_dual_control_with_executor(
        conn,
        tenant_id=tenant_id,
        request_id=request_id,
        power_kind=POWER_PRIVILEGED_CAPABILITY_GRANT,
        target_ref=target_ref,
        action_payload=payload,
        executed_by_ref=validated_executor,
        now=now,
        zone=zone,
    )
