"""Carrier SMS webhook deduplication by per-tenant carrier message ID.

Issue #486 (Sitting 3 S3-B2-6, R9 D+E safe non-narrowing default):
- Same `(tenant_id, message_sid)` replayed while active -> returns the exact
  recorded `SmsInboundOut` payload (`disposition`, `reply`,
  `emergency_redirect`) with zero duplicate reports, cards, events, damper
  writes, or STOP/START/STOP ALL consent updates.
- Distinct `message_sid` values carrying identical words are never collapsed.
- Provisional 72-hour retention under ruling 209 (matching
  `reply_thread.WINDOW`) pending verification against walled rulings 196,
  3 of 2 Sep (c), and 186 (c) before real use.
"""
from __future__ import annotations

from datetime import datetime, timedelta

from packages.spine.reasons import has_visible_character
from packages.spine.tenancy import assert_session_tenant

#: Provisional dedup retention under ruling 209 until checked against the
#: walled retention rulings before real use.
RETENTION = timedelta(hours=72)

MAX_MESSAGE_SID_LENGTH = 256
DISPOSITIONS = frozenset(("admitted", "queued", "consent", "help"))
_LOCK_NAMESPACE = "sms_inbound_dedup"


def validate_message_sid(value: str) -> str:
    """Validate a non-None carrier message ID, failing closed on empty/bad IDs."""
    if not isinstance(value, str):
        raise ValueError("Invalid carrier message id.")
    if "\x00" in value:
        raise ValueError("Invalid carrier message id.")
    try:
        value.encode("utf-8")
    except UnicodeEncodeError as exc:
        raise ValueError("Invalid carrier message id.") from exc
    if not value or len(value) > MAX_MESSAGE_SID_LENGTH:
        raise ValueError("Invalid carrier message id.")
    if not has_visible_character(value):
        raise ValueError("Invalid carrier message id.")
    if any(ch.isspace() or ord(ch) < 32 or ord(ch) == 0x7F for ch in value):
        raise ValueError("Invalid carrier message id.")
    return value


def _require_tz_aware(now: datetime | None) -> datetime | None:
    """Ensure caller-supplied clocks are timezone-aware; None uses DB now()."""
    if now is None:
        return None
    if not isinstance(now, datetime) or now.tzinfo is None or now.utcoffset() is None:
        raise ValueError("clock must be timezone-aware")
    return now


def lock_message(cur, *, tenant_id: str, message_sid: str) -> None:
    """Serialize handling of `(tenant_id, message_sid)` within the transaction."""
    sid = validate_message_sid(message_sid)
    assert_session_tenant(cur, tenant_id)
    # Two-arg advisory lock (int4, int4) stays disjoint from damper.py's
    # single-arg (bigint) channel lock, and is always acquired BEFORE any
    # damper lock so concurrent requests cannot deadlock.
    cur.execute(
        "SELECT pg_advisory_xact_lock(hashtext(%s), hashtext(%s))",
        (_LOCK_NAMESPACE, f"{tenant_id}:{sid}"),
    )


def lookup(
    cur,
    *,
    tenant_id: str,
    message_sid: str,
    now: datetime | None = None,
) -> dict | None:
    """Return the recorded webhook reply for an unexpired `message_sid`, or None."""
    sid = validate_message_sid(message_sid)
    clock = _require_tz_aware(now)
    assert_session_tenant(cur, tenant_id)
    cur.execute(
        "SELECT disposition, reply, emergency_redirect "
        "FROM intake_meta.sms_inbound_dedup "
        "WHERE tenant_id = %s AND message_sid = %s "
        "AND expires_at > COALESCE(%s::timestamptz, now())",
        (tenant_id, sid, clock),
    )
    row = cur.fetchone()
    if row is None:
        return None
    return {
        "disposition": row[0],
        "reply": row[1],
        "emergency_redirect": bool(row[2]),
    }


def record(
    cur,
    *,
    tenant_id: str,
    message_sid: str,
    disposition: str,
    reply: str,
    emergency_redirect: bool,
    now: datetime | None = None,
    retention: timedelta | None = None,
) -> bool:
    """Persist the webhook response for `(tenant_id, message_sid)` until expiry.

    An unexpired existing row for the same `(tenant_id, message_sid)` is never
    overwritten; an expired row is atomically replaced with the fresh outcome.
    """
    sid = validate_message_sid(message_sid)
    if disposition not in DISPOSITIONS:
        raise ValueError(f"Unsupported SMS disposition: {disposition!r}")
    if not isinstance(reply, str) or "\x00" in reply:
        raise ValueError("Invalid reply text for dedup store.")
    try:
        reply.encode("utf-8")
    except UnicodeEncodeError as exc:
        raise ValueError("Invalid reply text for dedup store.") from exc
    if not isinstance(emergency_redirect, bool):
        raise ValueError("emergency_redirect must be a bool")

    ttl = RETENTION if retention is None else retention
    if not isinstance(ttl, timedelta) or ttl <= timedelta(0):
        raise ValueError("retention must be a positive timedelta")

    clock = _require_tz_aware(now)
    assert_session_tenant(cur, tenant_id)
    expires_at = None if clock is None else clock + ttl
    ttl_seconds = 0.0 if clock is not None else ttl.total_seconds()

    cur.execute(
        "INSERT INTO intake_meta.sms_inbound_dedup ("
        "    tenant_id, message_sid, disposition, reply, "
        "    emergency_redirect, created_at, expires_at"
        ") VALUES ("
        "    %s, %s, %s, %s, %s, "
        "    COALESCE(%s::timestamptz, now()), "
        "    COALESCE(%s::timestamptz, now() + make_interval(secs => %s))"
        ") "
        "ON CONFLICT (tenant_id, message_sid) DO UPDATE "
        "    SET disposition = EXCLUDED.disposition, "
        "        reply = EXCLUDED.reply, "
        "        emergency_redirect = EXCLUDED.emergency_redirect, "
        "        created_at = EXCLUDED.created_at, "
        "        expires_at = EXCLUDED.expires_at "
        "WHERE intake_meta.sms_inbound_dedup.tenant_id = EXCLUDED.tenant_id "
        "  AND intake_meta.sms_inbound_dedup.expires_at <= EXCLUDED.created_at",
        (
            tenant_id,
            sid,
            disposition,
            reply,
            emergency_redirect,
            clock,
            expires_at,
            ttl_seconds,
        ),
    )
    return cur.rowcount == 1


def sweep_expired(
    conn,
    *,
    tenant_id: str,
    now: datetime | None = None,
) -> int:
    """Delete expired carrier dedup records for `tenant_id`. Returns count."""
    clock = _require_tz_aware(now)
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "DELETE FROM intake_meta.sms_inbound_dedup "
            "WHERE tenant_id = %s "
            "AND expires_at <= COALESCE(%s::timestamptz, now())",
            (tenant_id, clock),
        )
        return cur.rowcount
