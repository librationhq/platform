"""Gate 7 — Append-Only Refusal Log & Fail-Closed Hard-Stop in Code.

3_Engineering.md §0 (Gate 7) & §7:
  "If this serves a customer, institution, government, or use we have vowed
   to refuse, it goes in the refusal log and it stops — no matter the money."
  "The refusal log: each refusal (who or what was refused, the date, who
   decided) ... is kept forever."

Design invariants:
  1. Append-only: neither the in-memory `RefusalLog` nor the PostgreSQL table
     `spine.refusal_log` exposes any update, delete, revoke, or truncate path.
     In PostgreSQL, two `ENABLE ALWAYS` triggers unconditionally refuse UPDATE,
     DELETE, and TRUNCATE even under `session_replication_role = replica`.
     In memory, a monotonic SHA-256 chain detects tampering and fails closed.
  2. Canonicalization: tenant IDs are canonicalized via `uuid.UUID` (so upper/
     lower case, hyphenless hex, braces, and NFKC fullwidth forms collapse to
     one canonical lowercase hyphenated UUID); domains are NFKC-normalized,
     case-folded, stripped of trailing dots, and IDNA-canonicalized; customer,
     institution, government, and use-case identifiers are NFKC-normalized,
     whitespace-collapsed, and case-folded. Invisible/format/control characters
     are rejected on record and fail closed on check.
  3. Fail-closed: any active refusal match, unreadable/missing/broken store,
     unset or mismatched tenant session context, corrupt refusal row, or
     obfuscated/malformed subject raises `RefusedUseError` (or its subclass
     `RefusalCheckError`) — NEVER returns False / allowed.
  4. Zero PII in errors and logs: `RefusedUseError` messages and log lines
     carry only structured non-PII metadata (`subject_kind`, `refusal_id`,
     `decided_at`, `fail_closed_cause`), never raw `subject_ref`, `reason`,
     or `decided_by`.
  5. Subject-kind coverage: tenant-scoped admission, intake, appeal, record-
     request, worker, and outbound wire paths automatically check `tenant`
     (UUID) plus `customer`/`institution`/`government` (matched against the
     tenant's canonicalized `spine.tenants.slug`). Pre-onboarding and domain /
     use-case callers screen `domain` and `use_case` entries directly through
     `RefusalLog.assert_not_refused`, `assert_not_refused_db`, or the
     `also_check` parameter on `assert_tenant_not_refused_*`.
"""
from __future__ import annotations

import hashlib
import json
import logging
import re
import unicodedata
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Callable, Iterable

from packages.spine.reasons import has_visible_character
from packages.spine.tenancy import assert_session_tenant

logger = logging.getLogger(__name__)

#: Closed set of Gate 7 refusal subject kinds (matches spine.refusal_log CHECK).
SUBJECT_KINDS = frozenset({
    "tenant",
    "customer",
    "institution",
    "government",
    "domain",
    "use_case",
})

#: Subject kinds matched against a tenant's slug during tenant admission/dispatch.
TENANT_SLUG_SUBJECT_KINDS = ("customer", "institution", "government")

_MAX_SUBJECT_LEN = 256
_MAX_REASON_LEN = 2000
_MAX_DECIDER_LEN = 128
_MIN_INSTANT = datetime(2000, 1, 1, tzinfo=timezone.utc)
_MAX_INSTANT = datetime(2100, 1, 1, tzinfo=timezone.utc)

#: Unicode Default_Ignorable / bidi / format / filler / Braille-blank code points
#: that could be injected to split or spoof an identifier or human text field.
_DISALLOWED_INVISIBLE = re.compile(
    "[\u00ad\u034f\u061c\u115f\u1160\u17b4\u17b5\u180b-\u180f"
    "\u200b-\u200f\u202a-\u202e\u2060-\u206f\u2800\u3164\ufe00-\ufe0f"
    "\ufeff\uffa0\ufff0-\ufff8"
    "\U0001bca0-\U0001bca3\U0001d173-\U0001d17a\U000e0000-\U000e0fff]"
)

_EMPTY_CHAIN_DIGEST = hashlib.sha256(b"gate7:refusal_log:genesis:v1").hexdigest()


def _safe_subject_kind(subject_kind: object) -> str:
    """Return `subject_kind` only when it belongs to the closed SUBJECT_KINDS set."""
    if isinstance(subject_kind, str) and subject_kind in SUBJECT_KINDS:
        return subject_kind
    return "unknown"


class RefusedUseError(RuntimeError):
    """Typed Gate 7 hard-stop: operation refused and must stop.

    Carries only non-PII structured metadata (`subject_kind`, `refusal_id`,
    `decided_at`, `fail_closed_cause`) in both attributes and string message.
    """

    def __init__(
        self,
        *,
        subject_kind: str = "unknown",
        refusal_id: str | None = None,
        decided_at: datetime | None = None,
        fail_closed_cause: str = "recorded_refusal",
    ) -> None:
        safe_kind = _safe_subject_kind(subject_kind)
        self.subject_kind = safe_kind
        self.refusal_id = refusal_id
        self.decided_at = decided_at
        self.fail_closed_cause = fail_closed_cause
        if refusal_id is not None:
            when = decided_at.isoformat() if decided_at is not None else "unknown"
            msg = (
                f"Gate 7 refusal active (subject_kind={safe_kind!r}, "
                f"refusal_id={refusal_id!r}, decided_at={when!r}): "
                "operation stopped"
            )
        else:
            msg = (
                f"Gate 7 refusal check failed closed "
                f"(subject_kind={safe_kind!r}, cause={fail_closed_cause!r}): "
                "operation stopped"
            )
        super().__init__(msg)


class RefusalCheckError(RefusedUseError):
    """Fail-closed Gate 7 error when refusal state cannot be trusted or read."""


@dataclass(frozen=True)
class RefusalRecord:
    """One immutable Gate 7 refusal entry."""

    refusal_id: str
    subject_kind: str
    subject_ref: str
    reason: str
    decided_by: str
    decided_at: datetime
    tenant_id: str | None = None


def _contains_disallowed_char(text: str) -> bool:
    """True if `text` contains control, format, surrogate, unassigned, or
    ignorable characters (ASCII tabs/newlines/spaces are handled separately)."""
    for ch in text:
        if ch in (" ", "\t", "\n", "\r"):
            continue
        if _DISALLOWED_INVISIBLE.match(ch):
            return True
        cat = unicodedata.category(ch)
        if cat.startswith("C"):
            return True
    return False


def normalize_subject_kind(subject_kind: str) -> str:
    if not isinstance(subject_kind, str):
        raise ValueError("subject_kind must be a string")
    if _contains_disallowed_char(subject_kind):
        raise ValueError("subject_kind contains disallowed characters")
    norm = unicodedata.normalize("NFKC", subject_kind).strip().lower()
    if norm not in SUBJECT_KINDS:
        raise ValueError(
            f"unknown subject_kind {norm!r}; expected one of {sorted(SUBJECT_KINDS)}"
        )
    return norm


def _canonical_uuid(value: str | uuid.UUID, *, label: str) -> str:
    if isinstance(value, uuid.UUID):
        return str(value)
    if not isinstance(value, str) or not has_visible_character(value):
        raise ValueError(f"{label} must be a non-empty UUID string")
    if _contains_disallowed_char(value):
        raise ValueError(f"{label} contains disallowed control or invisible characters")
    norm = unicodedata.normalize("NFKC", value).strip()
    try:
        return str(uuid.UUID(norm))
    except (ValueError, AttributeError, TypeError) as exc:
        raise ValueError(f"{label} is not a valid UUID") from exc


def canonicalize_subject(subject_kind: str, subject_ref: str) -> tuple[str, str]:
    """Return `(canonical_kind, canonical_ref)` or raise `ValueError`.

    Defeats casing, hyphenation, brace-wrapping, trailing-dot, whitespace,
    IDNA, and NFKC fullwidth bypasses while refusing control/invisible chars.
    """
    kind = normalize_subject_kind(subject_kind)
    if not isinstance(subject_ref, str) or not has_visible_character(subject_ref):
        raise ValueError("subject_ref must contain at least one visible character")
    if _contains_disallowed_char(subject_ref):
        raise ValueError("subject_ref contains disallowed control or invisible characters")
    norm = unicodedata.normalize("NFKC", subject_ref)
    if _contains_disallowed_char(norm):
        raise ValueError("subject_ref contains disallowed characters after NFKC")
    stripped = norm.strip()
    if not stripped:
        raise ValueError("subject_ref must not be blank")

    if kind == "tenant":
        canon = _canonical_uuid(stripped, label="tenant subject_ref")
    elif kind == "domain":
        if any(ch.isspace() for ch in stripped):
            raise ValueError("domain subject_ref must not contain whitespace")
        dom = stripped.rstrip(".\u3002\uff0e\uff61").casefold()
        if not dom or dom.startswith(".") or ".." in dom:
            raise ValueError("domain subject_ref is malformed")
        try:
            canon = dom.encode("idna").decode("ascii").lower()
        except UnicodeError as exc:
            raise ValueError("domain subject_ref failed IDNA canonicalization") from exc
        canon = canon.rstrip(".")
        if not canon or canon.startswith(".") or ".." in canon:
            raise ValueError("domain subject_ref is malformed after IDNA")
    else:
        # customer, institution, government, use_case
        canon = " ".join(stripped.split()).casefold()

    if not canon or len(canon) > _MAX_SUBJECT_LEN:
        raise ValueError(
            f"canonical subject_ref length must be 1..{_MAX_SUBJECT_LEN}"
        )
    return kind, canon


def _validate_decided_at(
    decided_at: datetime | None,
    clock: Callable[[], datetime] | None,
) -> datetime:
    dt = decided_at if decided_at is not None else (
        clock() if clock is not None else datetime.now(timezone.utc)
    )
    if not isinstance(dt, datetime) or dt.tzinfo is None or dt.utcoffset() is None:
        raise ValueError("decided_at must be a timezone-aware datetime")
    utc = dt.astimezone(timezone.utc)
    if utc < _MIN_INSTANT or utc >= _MAX_INSTANT:
        raise ValueError("decided_at is outside the permitted UTC range [2000, 2100)")
    return utc


def _validate_human_text(value: str | None, *, field: str, max_len: int) -> str:
    if not isinstance(value, str) or not has_visible_character(value):
        raise ValueError(f"{field} must contain at least one visible character")
    if _contains_disallowed_char(value):
        raise ValueError(f"{field} contains disallowed control or invisible characters")
    if len(value) > max_len:
        raise ValueError(f"{field} exceeds maximum length of {max_len}")
    return value


def _record_digest(prev_digest: str, rec: RefusalRecord) -> str:
    payload = json.dumps(
        {
            "prev": prev_digest,
            "refusal_id": rec.refusal_id,
            "tenant_id": rec.tenant_id,
            "subject_kind": rec.subject_kind,
            "subject_ref": rec.subject_ref,
            "reason": rec.reason,
            "decided_by": rec.decided_by,
            "decided_at": rec.decided_at.isoformat(),
        },
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def _normalize_also_check(
    also_check: Iterable[tuple[str, str]],
) -> list[tuple[str, str]]:
    """Validate `also_check` into `(subject_kind, subject_ref)` pairs; fail closed."""
    if isinstance(also_check, (str, bytes)):
        err = RefusalCheckError(
            subject_kind="tenant", fail_closed_cause="invalid_subject"
        )
        _log_refusal_block(err)
        raise err
    try:
        pairs = list(also_check)
    except TypeError as exc:
        err = RefusalCheckError(
            subject_kind="tenant", fail_closed_cause="invalid_subject"
        )
        _log_refusal_block(err)
        raise err from exc
    out: list[tuple[str, str]] = []
    for item in pairs:
        if not isinstance(item, (tuple, list)) or len(item) != 2:
            err = RefusalCheckError(
                subject_kind="tenant", fail_closed_cause="invalid_subject"
            )
            _log_refusal_block(err)
            raise err
        out.append((item[0], item[1]))
    return out


def _require_durable_conn(conn) -> None:
    """Refuse `autocommit=False` IDLE (or closed) connections so refusals are never lost."""
    if conn is None or getattr(conn, "closed", False):
        raise ValueError("record_refusal_db requires an open database connection")
    autocommit = getattr(conn, "autocommit", None)
    info = getattr(conn, "info", None)
    status = getattr(info, "transaction_status", None) if info is not None else None
    if status is not None:
        import psycopg

        in_tx = status == psycopg.pq.TransactionStatus.INTRANS
        if not in_tx and not autocommit:
            raise ValueError(
                "record_refusal_db requires an active transaction "
                "(with conn.transaction():) or an autocommit=True connection; "
                "refusing an autocommit=False IDLE connection so Gate 7 "
                "refusals are never left silently uncommitted"
            )
    elif autocommit is False:
        raise ValueError(
            "record_refusal_db requires an active transaction "
            "(with conn.transaction():) or an autocommit=True connection; "
            "refusing an autocommit=False connection so Gate 7 refusals are "
            "never left silently uncommitted"
        )


def refusal_fence_sql(tenant_expr: str) -> str:
    """Return an atomic SQL `NOT EXISTS (...)` fence against `spine.refusal_log`.

    Matches either an active `tenant` refusal for `tenant_expr` or a
    `customer`/`institution`/`government` refusal whose canonicalized
    `subject_ref` matches the tenant's canonicalized `spine.tenants.slug`.
    Both sides apply identical NFKC normalization, PostgreSQL 18 Unicode
    casefolding (`casefold(... COLLATE "unicode")`), whitespace collapse
    (including NFKC-surviving Unicode spaces U+1680, U+2028, U+2029), and
    trimming — matching `canonicalize_subject()` 1-for-1.
    """
    if tenant_expr.strip().lower() == "tenant_id":
        raise ValueError(
            "refusal_fence_sql requires a qualified column or bound parameter "
            "(not bare 'tenant_id', which would bind to inner r.tenant_id / t.tenant_id)"
        )
    ws_pat = r"U&'[[:space:]\1680\2028\2029]+'"
    return (
        "NOT EXISTS (SELECT 1 FROM spine.refusal_log r "
        f"WHERE r.tenant_id = {tenant_expr} "
        "AND ((r.subject_kind = 'tenant' "
        f"AND r.subject_ref = ({tenant_expr})::uuid::text) "
        "OR EXISTS (SELECT 1 FROM spine.tenants t "
        f"WHERE t.tenant_id = {tenant_expr} "
        "AND r.subject_kind IN ('customer', 'institution', 'government') "
        "AND btrim(regexp_replace("
        'casefold(normalize(r.subject_ref, NFKC) COLLATE "unicode"), '
        f"{ws_pat}, ' ', 'g')) = "
        "btrim(regexp_replace("
        'casefold(normalize(t.slug, NFKC) COLLATE "unicode"), '
        f"{ws_pat}, ' ', 'g')))))"
    )


def _log_refusal_block(err: RefusedUseError) -> None:
    """Emit a structured warning with ZERO PII (no raw subject_ref/reason/decider)."""
    logger.warning(
        "gate7_refusal_stop subject_kind=%s refusal_id=%s cause=%s",
        err.subject_kind,
        err.refusal_id or "none",
        err.fail_closed_cause,
    )


class RefusalLog:
    """Append-only in-memory Gate 7 refusal log with fail-closed integrity verification.

    Intended for pre-onboarding / domain / use-case screening and zero-DB
    enforcement. Exposes no delete, update, clear, or revoke operations; any
    detected tampering with internal storage causes lookups to fail closed.
    """

    def __init__(self) -> None:
        self._records: list[RefusalRecord] = []
        self._head_hash: str = _EMPTY_CHAIN_DIGEST
        self._count: int = 0

    def verify_integrity(self) -> None:
        """Recompute the append-only digest chain; raise RefusalCheckError on tamper."""
        if not isinstance(self._records, list) or len(self._records) != self._count:
            err = RefusalCheckError(
                subject_kind="unknown", fail_closed_cause="corrupt_record"
            )
            _log_refusal_block(err)
            raise err
        digest = _EMPTY_CHAIN_DIGEST
        for rec in self._records:
            if not isinstance(rec, RefusalRecord):
                err = RefusalCheckError(
                    subject_kind="unknown", fail_closed_cause="corrupt_record"
                )
                _log_refusal_block(err)
                raise err
            digest = _record_digest(digest, rec)
        if digest != self._head_hash:
            err = RefusalCheckError(
                subject_kind="unknown", fail_closed_cause="corrupt_record"
            )
            _log_refusal_block(err)
            raise err

    def record(
        self,
        *,
        subject_kind: str,
        subject_ref: str,
        reason: str,
        decided_by: str,
        decided_at: datetime | None = None,
        clock: Callable[[], datetime] | None = None,
        tenant_id: str | None = None,
        refusal_id: str | None = None,
    ) -> RefusalRecord:
        self.verify_integrity()
        kind, canon_ref = canonicalize_subject(subject_kind, subject_ref)
        clean_reason = _validate_human_text(reason, field="reason", max_len=_MAX_REASON_LEN)
        clean_decider = _validate_human_text(
            decided_by, field="decided_by", max_len=_MAX_DECIDER_LEN
        )
        when = _validate_decided_at(decided_at, clock)
        rid = (
            _canonical_uuid(refusal_id, label="refusal_id")
            if refusal_id is not None
            else str(uuid.uuid4())
        )
        canon_tenant: str | None
        if tenant_id is not None:
            canon_tenant = _canonical_uuid(tenant_id, label="tenant_id")
            if kind == "tenant" and canon_ref != canon_tenant:
                raise ValueError("tenant refusal subject_ref must match tenant_id")
        elif kind == "tenant":
            canon_tenant = canon_ref
        else:
            canon_tenant = None

        rec = RefusalRecord(
            refusal_id=rid,
            subject_kind=kind,
            subject_ref=canon_ref,
            reason=clean_reason,
            decided_by=clean_decider,
            decided_at=when,
            tenant_id=canon_tenant,
        )
        self._records.append(rec)
        self._head_hash = _record_digest(self._head_hash, rec)
        self._count += 1
        return rec

    def entries(self) -> tuple[RefusalRecord, ...]:
        self.verify_integrity()
        return tuple(self._records)

    def find(
        self,
        *,
        subject_kind: str,
        subject_ref: str,
        tenant_id: str | None = None,
    ) -> RefusalRecord | None:
        self.verify_integrity()
        try:
            kind, canon_ref = canonicalize_subject(subject_kind, subject_ref)
            canon_tenant = (
                _canonical_uuid(tenant_id, label="tenant_id")
                if tenant_id is not None
                else None
            )
        except ValueError as exc:
            err = RefusalCheckError(
                subject_kind=_safe_subject_kind(subject_kind),
                fail_closed_cause="invalid_subject",
            )
            _log_refusal_block(err)
            raise err from exc

        for rec in self._records:
            if rec.subject_kind != kind or rec.subject_ref != canon_ref:
                continue
            if canon_tenant is not None and rec.tenant_id is not None:
                if rec.tenant_id != canon_tenant:
                    continue
            return rec
        return None

    def is_refused(
        self,
        *,
        subject_kind: str,
        subject_ref: str,
        tenant_id: str | None = None,
    ) -> bool:
        return self.find(
            subject_kind=subject_kind,
            subject_ref=subject_ref,
            tenant_id=tenant_id,
        ) is not None

    def assert_not_refused(
        self,
        *,
        subject_kind: str,
        subject_ref: str,
        tenant_id: str | None = None,
    ) -> None:
        match = self.find(
            subject_kind=subject_kind,
            subject_ref=subject_ref,
            tenant_id=tenant_id,
        )
        if match is not None:
            err = RefusedUseError(
                subject_kind=match.subject_kind,
                refusal_id=match.refusal_id,
                decided_at=match.decided_at,
                fail_closed_cause="recorded_refusal",
            )
            _log_refusal_block(err)
            raise err

    def assert_tenant_not_refused(
        self,
        tenant_id: str,
        *,
        also_check: Iterable[tuple[str, str]] = (),
    ) -> None:
        try:
            canon_tenant = _canonical_uuid(tenant_id, label="tenant_id")
        except ValueError as exc:
            err = RefusalCheckError(
                subject_kind="tenant", fail_closed_cause="invalid_subject"
            )
            _log_refusal_block(err)
            raise err from exc
        self.assert_not_refused(
            subject_kind="tenant", subject_ref=canon_tenant, tenant_id=canon_tenant
        )
        for kind, ref in _normalize_also_check(also_check):
            self.assert_not_refused(
                subject_kind=kind, subject_ref=ref, tenant_id=canon_tenant
            )


# ── PostgreSQL-backed append-only refusal log (`spine.refusal_log`) ─────────


def _parse_db_row(row: tuple, *, expected_tenant: str) -> RefusalRecord:
    """Validate and canonicalize a row read from `spine.refusal_log`.

    Any malformed, invisible-only, or cross-tenant row fails closed.
    """
    if not isinstance(row, tuple) or len(row) != 7:
        raise ValueError("malformed refusal_log row shape")
    rid, tid, kind, ref, reason, decider, decided_at = row
    canon_rid = _canonical_uuid(str(rid), label="refusal_id")
    canon_tid = _canonical_uuid(str(tid), label="tenant_id")
    if canon_tid != expected_tenant:
        raise ValueError("refusal_log row tenant_id does not match requested tenant")
    canon_kind, canon_ref = canonicalize_subject(kind, ref)
    if canon_kind == "tenant" and canon_ref != canon_tid:
        raise ValueError("tenant refusal row subject_ref does not match tenant_id")
    clean_reason = _validate_human_text(reason, field="reason", max_len=_MAX_REASON_LEN)
    clean_decider = _validate_human_text(
        decider, field="decided_by", max_len=_MAX_DECIDER_LEN
    )
    when = _validate_decided_at(decided_at, None)
    return RefusalRecord(
        refusal_id=canon_rid,
        tenant_id=canon_tid,
        subject_kind=canon_kind,
        subject_ref=canon_ref,
        reason=clean_reason,
        decided_by=clean_decider,
        decided_at=when,
    )


def record_refusal_db(
    conn,
    *,
    tenant_id: str,
    subject_kind: str,
    subject_ref: str,
    reason: str,
    decided_by: str,
    decided_at: datetime | None = None,
    clock: Callable[[], datetime] | None = None,
    refusal_id: str | None = None,
) -> RefusalRecord:
    """Append a permanent Gate 7 refusal row into `spine.refusal_log`."""
    _require_durable_conn(conn)
    tenant_id = _canonical_uuid(tenant_id, label="tenant_id")
    kind, canon_ref = canonicalize_subject(subject_kind, subject_ref)
    if kind == "tenant" and canon_ref != tenant_id:
        raise ValueError("tenant refusal subject_ref must match tenant_id")
    clean_reason = _validate_human_text(reason, field="reason", max_len=_MAX_REASON_LEN)
    clean_decider = _validate_human_text(
        decided_by, field="decided_by", max_len=_MAX_DECIDER_LEN
    )
    when = _validate_decided_at(decided_at, clock)
    rid = (
        _canonical_uuid(refusal_id, label="refusal_id")
        if refusal_id is not None
        else str(uuid.uuid4())
    )

    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "INSERT INTO spine.refusal_log "
            "(refusal_id, tenant_id, subject_kind, subject_ref, "
            " reason, decided_by, decided_at) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s) "
            "RETURNING refusal_id, tenant_id, subject_kind, subject_ref, "
            "          reason, decided_by, decided_at",
            (rid, tenant_id, kind, canon_ref, clean_reason, clean_decider, when),
        )
        row = cur.fetchone()
    if row is None:
        raise RuntimeError("spine.refusal_log insert returned no row")
    return _parse_db_row(row, expected_tenant=tenant_id)


def list_refusals_db(conn, *, tenant_id: str) -> tuple[RefusalRecord, ...]:
    """Return every refusal recorded in `spine.refusal_log` for `tenant_id`."""
    tenant_id = _canonical_uuid(tenant_id, label="tenant_id")
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT refusal_id, tenant_id, subject_kind, subject_ref, "
            "       reason, decided_by, decided_at "
            "FROM spine.refusal_log "
            "WHERE tenant_id = %s "
            "ORDER BY decided_at ASC, refusal_id ASC",
            (tenant_id,),
        )
        rows = cur.fetchall()
    return tuple(_parse_db_row(r, expected_tenant=tenant_id) for r in rows)


def _find_matching_refusal_cur(
    cur,
    *,
    tenant_id: str,
    subjects: Iterable[tuple[str, str]],
    include_tenant_slug: bool = False,
) -> RefusalRecord | None:
    """Fail-closed lookup against `spine.refusal_log` using an active cursor."""
    try:
        tenant_id = _canonical_uuid(tenant_id, label="tenant_id")
        checked: list[tuple[str, str]] = [
            canonicalize_subject(kind, ref) for kind, ref in subjects
        ]
    except ValueError as exc:
        err = RefusalCheckError(
            subject_kind="tenant", fail_closed_cause="invalid_subject"
        )
        _log_refusal_block(err)
        raise err from exc

    if cur is None:
        err = RefusalCheckError(
            subject_kind="tenant", fail_closed_cause="unreadable_log"
        )
        _log_refusal_block(err)
        raise err

    try:
        try:
            assert_session_tenant(cur, tenant_id)
        except ValueError as exc:
            err = RefusalCheckError(
                subject_kind="tenant", fail_closed_cause="session_context"
            )
            _log_refusal_block(err)
            raise err from exc
        except Exception as exc:
            err = RefusalCheckError(
                subject_kind="tenant", fail_closed_cause="unreadable_log"
            )
            _log_refusal_block(err)
            raise err from exc

        if include_tenant_slug:
            cur.execute(
                "SELECT slug FROM spine.tenants WHERE tenant_id = %s",
                (tenant_id,),
            )
            trow = cur.fetchone()
            if trow is None or not isinstance(trow[0], str) or not has_visible_character(trow[0]):
                err = RefusalCheckError(
                    subject_kind="tenant", fail_closed_cause="unreadable_log"
                )
                _log_refusal_block(err)
                raise err
            slug = trow[0]
            for slug_kind in TENANT_SLUG_SUBJECT_KINDS:
                checked.append(canonicalize_subject(slug_kind, slug))

        wanted = set(checked)
        if not wanted:
            return None

        cur.execute(
            "SELECT refusal_id, tenant_id, subject_kind, subject_ref, "
            "       reason, decided_by, decided_at "
            "FROM spine.refusal_log "
            "WHERE tenant_id = %s "
            "ORDER BY decided_at ASC, refusal_id ASC",
            (tenant_id,),
        )
        rows = cur.fetchall()
    except RefusedUseError:
        raise
    except Exception as exc:
        err = RefusalCheckError(
            subject_kind="tenant", fail_closed_cause="unreadable_log"
        )
        _log_refusal_block(err)
        raise err from exc

    for row in rows:
        try:
            rec = _parse_db_row(row, expected_tenant=tenant_id)
        except Exception as exc:
            err = RefusalCheckError(
                subject_kind="tenant", fail_closed_cause="corrupt_record"
            )
            _log_refusal_block(err)
            raise err from exc
        if (rec.subject_kind, rec.subject_ref) in wanted:
            return rec
    return None


def _find_matching_refusal_db(
    conn,
    *,
    tenant_id: str,
    subjects: Iterable[tuple[str, str]],
    include_tenant_slug: bool = False,
) -> RefusalRecord | None:
    """Fail-closed lookup against `spine.refusal_log`."""
    if conn is None:
        err = RefusalCheckError(
            subject_kind="tenant", fail_closed_cause="unreadable_log"
        )
        _log_refusal_block(err)
        raise err

    try:
        with conn.cursor() as cur:
            return _find_matching_refusal_cur(
                cur,
                tenant_id=tenant_id,
                subjects=subjects,
                include_tenant_slug=include_tenant_slug,
            )
    except RefusedUseError:
        raise
    except Exception as exc:
        err = RefusalCheckError(
            subject_kind="tenant", fail_closed_cause="unreadable_log"
        )
        _log_refusal_block(err)
        raise err from exc


def assert_tenant_not_refused_cur(
    cur,
    *,
    tenant_id: str,
    also_check: Iterable[tuple[str, str]] = (),
) -> None:
    """Cursor-level hard-stop gate for callers already inside an active cursor."""
    try:
        canon_tenant = _canonical_uuid(tenant_id, label="tenant_id")
    except ValueError as exc:
        err = RefusalCheckError(
            subject_kind="tenant", fail_closed_cause="invalid_subject"
        )
        _log_refusal_block(err)
        raise err from exc

    subjects: list[tuple[str, str]] = [("tenant", canon_tenant)]
    subjects.extend(_normalize_also_check(also_check))
    match = _find_matching_refusal_cur(
        cur,
        tenant_id=canon_tenant,
        subjects=subjects,
        include_tenant_slug=True,
    )
    if match is not None:
        err = RefusedUseError(
            subject_kind=match.subject_kind,
            refusal_id=match.refusal_id,
            decided_at=match.decided_at,
            fail_closed_cause="recorded_refusal",
        )
        _log_refusal_block(err)
        raise err


def is_refused_db(
    conn,
    *,
    tenant_id: str,
    subject_kind: str,
    subject_ref: str,
) -> bool:
    """Return True if `(subject_kind, subject_ref)` is in `spine.refusal_log`.

    Fails closed (raises `RefusalCheckError`) if the log cannot be read,
    the session tenant is wrong/unset, a row is corrupt, or the subject is
    invalid/obfuscated.
    """
    return (
        _find_matching_refusal_db(
            conn,
            tenant_id=tenant_id,
            subjects=((subject_kind, subject_ref),),
            include_tenant_slug=False,
        )
        is not None
    )


def assert_not_refused_db(
    conn,
    *,
    tenant_id: str,
    subject_kind: str,
    subject_ref: str,
) -> None:
    """Hard-stop gate: raise `RefusedUseError` if refused or unreadable."""
    match = _find_matching_refusal_db(
        conn,
        tenant_id=tenant_id,
        subjects=((subject_kind, subject_ref),),
        include_tenant_slug=False,
    )
    if match is not None:
        err = RefusedUseError(
            subject_kind=match.subject_kind,
            refusal_id=match.refusal_id,
            decided_at=match.decided_at,
            fail_closed_cause="recorded_refusal",
        )
        _log_refusal_block(err)
        raise err


def assert_tenant_not_refused_db(
    conn,
    *,
    tenant_id: str,
    also_check: Iterable[tuple[str, str]] = (),
) -> None:
    """Hard-stop gate for tenant admission, activation, intake, and dispatch.

    Checks `("tenant", tenant_id)`, the tenant's own `spine.tenants.slug`
    against `customer`/`institution`/`government` refusals, and any additional
    `(subject_kind, subject_ref)` pairs supplied by the caller.
    """
    try:
        canon_tenant = _canonical_uuid(tenant_id, label="tenant_id")
    except ValueError as exc:
        err = RefusalCheckError(
            subject_kind="tenant", fail_closed_cause="invalid_subject"
        )
        _log_refusal_block(err)
        raise err from exc

    subjects: list[tuple[str, str]] = [("tenant", canon_tenant)]
    subjects.extend(_normalize_also_check(also_check))
    match = _find_matching_refusal_db(
        conn,
        tenant_id=canon_tenant,
        subjects=subjects,
        include_tenant_slug=True,
    )
    if match is not None:
        err = RefusedUseError(
            subject_kind=match.subject_kind,
            refusal_id=match.refusal_id,
            decided_at=match.decided_at,
            fail_closed_cause="recorded_refusal",
        )
        _log_refusal_block(err)
        raise err
