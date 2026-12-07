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
    counted against a later single-signature notice.
  * Two concurrent workers claiming/dispatching over-cap sibling notices
    serialize per tenant inside PostgreSQL (`pg_advisory_xact_lock`) so
    at most one executes.
  * Once a notice is held for exceeding the rolling-window aggregate cap,
    it is NOT released merely by the window moving on; a fresh notice
    drafted/dispatched after the window slides past older deliveries
    succeeds.

No schema migration is required:
  * The cap ceiling is read from `spine.send_policy` (`blast_radius_cap`,
    ratified 150). An optional positive integer `window_seconds` on that
    policy row overrides the provisional 24-hour default
    (`DEFAULT_AGGREGATE_CAP_WINDOW_SECONDS = 86400`) without altering
    `send_policy_value_is_typed`.
  * A durable hold marker (`aggregate_cap_hold`, containing integer counts
    and timestamps only — zero PII) is recorded on the notice's 1:1
    `spine.outbox.payload_ref` row (`0097`'s unique index guarantees one
    `notice.dispatch` row per notice).
"""
from __future__ import annotations

import json
import unicodedata
import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Iterable

from packages.spine.reasons import has_visible_character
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

#: Namespace prefix for the per-tenant transaction-scoped advisory lock that
#: serializes aggregate-cap accounting and fence transitions.
_LOCK_NAMESPACE = "spine:notify:aggregate_cap:"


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
    """One prior dispatched/executed notice in or near the rolling window."""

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


def _require_aware_utc(clock: datetime, *, label: str = "clock") -> datetime:
    if not isinstance(clock, datetime) or clock.tzinfo is None or clock.utcoffset() is None:
        raise ValueError(
            f"{label} must be a timezone-aware datetime (got {clock!r}): "
            "refusing to evaluate a rolling window on a naive clock"
        )
    return clock.astimezone(timezone.utc)


def canonical_tenant_id(tenant_id) -> str:
    """Normalize a tenant UUID to canonical lowercase hyphenated form.

    Fails closed with `ValueError` on missing, non-string, or malformed UUIDs
    so hyphenless, uppercase, or whitespace-padded spellings of the same
    campus always share the exact same advisory lock key and window
    denominator.
    """
    if not isinstance(tenant_id, str):
        raise ValueError(
            f"tenant_id must be a UUID string (got {tenant_id!r})"
        )
    try:
        return str(uuid.UUID(tenant_id.strip()))
    except (ValueError, AttributeError, TypeError) as exc:
        raise ValueError(f"malformed tenant_id {tenant_id!r}") from exc


def _safe_nonneg_int(value, default: int) -> int:
    if isinstance(value, int) and not isinstance(value, bool) and value >= 0:
        return value
    return default


#: Invisible default-ignorable / filler code points outside `Cc`/`Cf` that
#: could be injected to spoof a distinct approver ref (`U+034F` Combining
#: Grapheme Joiner, `U+FE00..U+FE0F` variation selectors, Hangul fillers).
_FORBIDDEN_INVISIBLE_CHARS = frozenset(
    {"\u034f", "\u115f", "\u1160", "\u3164", "\uffa0"}
    | {chr(cp) for cp in range(0xFE00, 0xFE10)}
)


def _normalize_approver_ref(ref) -> str | None:
    """Return NFKC-normalized casefolded approver ref, or None if invisible
    or carrying any Unicode control (`Cc`), format (`Cf`), or forbidden
    invisible-joiner/variation-selector/filler character."""
    if not isinstance(ref, str) or not has_visible_character(ref):
        return None
    if any(
        unicodedata.category(ch) in ("Cc", "Cf")
        or ch in _FORBIDDEN_INVISIBLE_CHARS
        for ch in ref
    ):
        return None
    normalized = unicodedata.normalize("NFKC", ref.strip()).casefold()
    if not normalized or not has_visible_character(normalized):
        return None
    return normalized


def parse_cap_policy(cap_value) -> tuple[int, int]:
    """Validate `spine.send_policy` (`blast_radius_cap`) fail-closed.

    Returns `(cap, window_seconds)`. `cap` must be a non-negative integer
    (not bool). Optional `window_seconds`, if present, must be a positive
    integer (not bool) at most `MAX_AGGREGATE_CAP_WINDOW_SECONDS`; when
    absent, returns `DEFAULT_AGGREGATE_CAP_WINDOW_SECONDS`.
    """
    if not isinstance(cap_value, dict):
        raise ValueError(
            "the blast_radius_cap value is malformed — refusing to "
            "read a cap whose shape cannot be trusted"
        )
    cap = cap_value.get("cap")
    if not isinstance(cap, int) or isinstance(cap, bool) or cap < 0:
        raise ValueError(
            "the blast_radius_cap value is malformed — refusing to "
            "read a cap whose shape cannot be trusted"
        )
    if "window_seconds" in cap_value:
        window_seconds = cap_value["window_seconds"]
        if (
            not isinstance(window_seconds, int)
            or isinstance(window_seconds, bool)
            or window_seconds <= 0
            or window_seconds > MAX_AGGREGATE_CAP_WINDOW_SECONDS
        ):
            raise ValueError(
                "the blast_radius_cap window_seconds value is malformed — "
                "refusing to read a rolling window whose shape cannot be trusted"
            )
    else:
        window_seconds = DEFAULT_AGGREGATE_CAP_WINDOW_SECONDS
    return cap, window_seconds


def is_two_human_approval(approver_ref, artifact) -> bool:
    """Return True iff the approval record carries two DISTINCT non-empty
    visible human approvers free of Unicode control/format spoofing.

    Compatible with the follow-up two-human second-signature ceremony
    (`artifact.second_approval.approver_ref` or `artifact.second_approver_ref`).
    Self-countersigning (exact, case-folded, NFKC-equivalent NFC/NFD, or
    whitespace-padded) and any ref containing `Cc`/`Cf` characters return False.
    """
    first = _normalize_approver_ref(approver_ref)
    if first is None or not isinstance(artifact, dict):
        return False
    raw_second = None
    second_obj = artifact.get("second_approval")
    if isinstance(second_obj, dict) and isinstance(second_obj.get("approver_ref"), str):
        raw_second = second_obj["approver_ref"]
    elif isinstance(artifact.get("second_approver_ref"), str):
        raw_second = artifact["second_approver_ref"]
    second = _normalize_approver_ref(raw_second)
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
) -> AggregateCapDecision:
    """Pure, deterministic evaluation of Gate 6's rolling-window aggregate cap.

    All timestamps are explicit (never reads wall clock). Refusal messages
    carry counts and policy bounds only — zero recipient identifiers or PII.
    """
    canon_tenant = canonical_tenant_id(tenant_id)
    if not isinstance(cap, int) or isinstance(cap, bool) or cap < 0:
        raise ValueError(f"invalid cap {cap!r}")
    if (
        not isinstance(window_seconds, int)
        or isinstance(window_seconds, bool)
        or window_seconds <= 0
        or window_seconds > MAX_AGGREGATE_CAP_WINDOW_SECONDS
    ):
        raise ValueError(f"invalid window_seconds {window_seconds!r}")
    now_utc = _require_aware_utc(now, label="now")
    cutoff = now_utc - timedelta(seconds=window_seconds)

    candidate_set = {m for m in candidate_members if isinstance(m, str) and m}
    candidate_count = len(candidate_set)

    # Once a notice is held for exceeding the rolling-window aggregate cap,
    # it is NOT released merely by the window moving on (#655).
    if isinstance(prior_hold, dict) and prior_hold.get("held") is True:
        held_cap = _safe_nonneg_int(prior_hold.get("cap"), cap)
        held_prior_distinct = _safe_nonneg_int(prior_hold.get("prior_distinct"), 0)
        held_combined = _safe_nonneg_int(
            prior_hold.get("combined_distinct"), candidate_count
        )
        held_window = _safe_nonneg_int(
            prior_hold.get("window_seconds"), window_seconds
        )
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
    for prior in prior_dispatches:
        if canonical_tenant_id(prior.tenant_id) != canon_tenant:
            continue
        if prior.two_human:
            continue
        dispatched_utc = _require_aware_utc(prior.dispatched_at, label="dispatched_at")
        if dispatched_utc <= cutoff or dispatched_utc > now_utc:
            continue
        for m in prior.recipients:
            if isinstance(m, str) and m:
                prior_set.add(m)

    combined_set = prior_set | candidate_set
    prior_count = len(prior_set)
    combined_count = len(combined_set)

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
    for claim in in_flight_dispatches:
        if canonical_tenant_id(claim.tenant_id) != canon_tenant:
            continue
        if claim.two_human:
            continue
        for m in claim.recipients:
            if isinstance(m, str) and m:
                in_flight_set.add(m)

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
    tenant_id = canonical_tenant_id(tenant_id)
    assert_session_tenant(cur, tenant_id)
    cur.execute(
        "SELECT pg_advisory_xact_lock("
        "hashtextextended(%s || %s, 0))",
        (_LOCK_NAMESPACE, tenant_id),
    )


def read_cap_policy(cur) -> tuple[int, int, int]:
    """Read `(cap, window_seconds, version)` from `spine.send_policy`."""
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
    if not isinstance(traces, list):
        return [], []
    valid_uuids: set[str] = set()
    non_uuids: set[str] = set()
    for entry in traces:
        if not isinstance(entry, dict):
            continue
        refs = entry.get("reason_refs")
        if not isinstance(refs, (list, tuple)):
            continue
        for ref in refs:
            if not isinstance(ref, str) or not ref:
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
) -> tuple[str, ...]:
    """Resolve the distinct people of one notice through the minimization
    shield (`delivery_projections` ∪ `memberships` ∪ `declared_dependencies`).

    Fail-closed belt: if mirror rows were shredded or traces are incomplete
    so fewer distinct identifiers resolve than `recipient_count`, pad the
    shortfall with unique notice-scoped placeholders so unresolved people
    never silently undercount to zero.
    """
    tenant_id = canonical_tenant_id(tenant_id)
    assert_session_tenant(cur, tenant_id)
    resolved: set[str] = {
        r for r in known_projection_recipients if isinstance(r, str) and r
    }
    cur.execute(
        "SELECT DISTINCT recipient_ref FROM spine.delivery_projections "
        "WHERE tenant_id = %s AND notice_id = %s AND state <> 'withdrawn'",
        (tenant_id, notice_id),
    )
    for (ref,) in cur.fetchall():
        if isinstance(ref, str) and ref:
            resolved.add(ref)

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
            if isinstance(ref, str) and ref:
                resolved.add(ref)

    for ref in non_uuids:
        resolved.add(f"ref:{ref}")

    if isinstance(recipient_count, int) and recipient_count > len(resolved):
        shortfall = recipient_count - len(resolved)
        for idx in range(shortfall):
            resolved.add(f"unresolved:{notice_id}:{idx}")

    return tuple(sorted(resolved))


def effective_window_clock(cur, window_clock: datetime | None) -> datetime:
    """Return validated UTC `window_clock`, or PostgreSQL `now()` when None."""
    if window_clock is not None:
        return _require_aware_utc(window_clock, label="window_clock")
    cur.execute("SELECT now()")
    return _require_aware_utc(cur.fetchone()[0], label="database now()")


def check_windowed_aggregate_cap(
    cur,
    *,
    tenant_id: str,
    notice_id: str,
    cap: int,
    window_seconds: int,
    window_clock: datetime | None = None,
    include_live_claims: bool = False,
) -> tuple[AggregateCapDecision, datetime]:
    """Evaluate Gate 6's rolling-window aggregate cap against live PG state.

    Returns `(decision, effective_now_utc)`. Always verifies session tenancy
    and scopes every query to `tenant_id`.
    """
    tenant_id = canonical_tenant_id(tenant_id)
    assert_session_tenant(cur, tenant_id)
    if (
        not isinstance(window_seconds, int)
        or isinstance(window_seconds, bool)
        or window_seconds <= 0
        or window_seconds > MAX_AGGREGATE_CAP_WINDOW_SECONDS
    ):
        raise ValueError(f"invalid window_seconds {window_seconds!r}")
    now_utc = effective_window_clock(cur, window_clock)

    cur.execute(
        "SELECT payload_ref->'aggregate_cap_hold' FROM spine.outbox "
        "WHERE tenant_id = %s AND side_effect_type = 'notice.dispatch' "
        "  AND payload_ref->>'notice_id' = %s "
        "LIMIT 1",
        (tenant_id, str(notice_id)),
    )
    hrow = cur.fetchone()
    prior_hold = hrow[0] if hrow and isinstance(hrow[0], dict) else None

    cur.execute(
        "SELECT n.approval_id, a.approver_ref, a.artifact, "
        "       s.recipient_count, s.inclusion_traces "
        "FROM spine.notices n "
        "LEFT JOIN spine.approvals a "
        "  ON a.tenant_id = n.tenant_id AND a.approval_id = n.approval_id "
        "LEFT JOIN spine.impact_snapshots s "
        "  ON s.tenant_id = n.tenant_id "
        " AND s.snapshot_id::text = a.artifact->>'snapshot_id' "
        "WHERE n.tenant_id = %s AND n.notice_id = %s",
        (tenant_id, str(notice_id)),
    )
    crow = cur.fetchone()
    if crow is None:
        raise EpochStale(f"no notice {notice_id!r} in this tenant")
    _approval_id, _approver_ref, _artifact, cand_count, cand_traces = crow

    candidate_members = _resolve_notice_recipients(
        cur,
        tenant_id=tenant_id,
        notice_id=str(notice_id),
        recipient_count=cand_count,
        traces=cand_traces,
    )

    if isinstance(prior_hold, dict) and prior_hold.get("held") is True:
        decision = evaluate_windowed_aggregate_cap(
            tenant_id=tenant_id,
            cap=cap,
            window_seconds=window_seconds,
            now=now_utc,
            candidate_members=candidate_members,
            prior_dispatches=(),
            prior_hold=prior_hold,
        )
        return decision, now_utc

    priors: list[PriorDispatch] = []
    seen_outbox_notices: set[str] = set()

    # Source 1: executed / acknowledged notice dispatches on the outbox rail
    # inside the rolling window (cutoff, now_utc].
    cur.execute(
        "SELECT o.payload_ref->>'notice_id', "
        "       COALESCE((o.payload_ref->>'dispatched_at')::timestamptz, "
        "                o.claimed_at, o.created_at), "
        "       a.approver_ref, a.artifact, "
        "       s.recipient_count, s.inclusion_traces "
        "FROM spine.outbox o "
        "JOIN spine.notices n "
        "  ON n.tenant_id = o.tenant_id "
        " AND n.notice_id::text = o.payload_ref->>'notice_id' "
        "LEFT JOIN spine.approvals a "
        "  ON a.tenant_id = n.tenant_id AND a.approval_id = n.approval_id "
        "LEFT JOIN spine.impact_snapshots s "
        "  ON s.tenant_id = n.tenant_id "
        " AND s.snapshot_id::text = a.artifact->>'snapshot_id' "
        "WHERE o.tenant_id = %s "
        "  AND o.side_effect_type = 'notice.dispatch' "
        "  AND o.state IN ('executed', 'acknowledged') "
        "  AND o.payload_ref->>'notice_id' <> %s "
        "  AND COALESCE((o.payload_ref->>'dispatched_at')::timestamptz, "
        "               o.claimed_at, o.created_at) "
        "      > %s - make_interval(secs => %s) "
        "  AND COALESCE((o.payload_ref->>'dispatched_at')::timestamptz, "
        "               o.claimed_at, o.created_at) <= %s",
        (tenant_id, str(notice_id), now_utc, window_seconds, now_utc),
    )
    outbox_rows = cur.fetchall()
    for p_nid, p_at, p_approver, p_artifact, p_count, p_traces in outbox_rows:
        seen_outbox_notices.add(str(p_nid))
        two_human = is_two_human_approval(p_approver, p_artifact)
        if two_human:
            continue
        p_members = _resolve_notice_recipients(
            cur,
            tenant_id=tenant_id,
            notice_id=str(p_nid),
            recipient_count=p_count,
            traces=p_traces,
        )
        priors.append(
            PriorDispatch(
                tenant_id=tenant_id,
                notice_id=str(p_nid),
                dispatched_at=p_at,
                recipients=p_members,
                two_human=False,
            )
        )

    # Source 2: notices with live delivery projections inside the rolling
    # window (cutoff, now_utc] (covers notices minted without an outbox row
    # or where projections preserve shredded recipient refs).
    cur.execute(
        "SELECT d.notice_id::text, max(d.created_at), "
        "       a.approver_ref, a.artifact, "
        "       array_agg(DISTINCT d.recipient_ref) "
        "FROM spine.delivery_projections d "
        "JOIN spine.notices n "
        "  ON n.tenant_id = d.tenant_id AND n.notice_id = d.notice_id "
        "LEFT JOIN spine.approvals a "
        "  ON a.tenant_id = n.tenant_id AND a.approval_id = n.approval_id "
        "WHERE d.tenant_id = %s "
        "  AND d.notice_id::text <> %s "
        "  AND d.state <> 'withdrawn' "
        "  AND d.created_at > %s - make_interval(secs => %s) "
        "  AND d.created_at <= %s "
        "GROUP BY d.notice_id, a.approver_ref, a.artifact",
        (tenant_id, str(notice_id), now_utc, window_seconds, now_utc),
    )
    proj_rows = cur.fetchall()
    for p_nid, p_at, p_approver, p_artifact, p_refs in proj_rows:
        if str(p_nid) in seen_outbox_notices:
            continue
        two_human = is_two_human_approval(p_approver, p_artifact)
        if two_human:
            continue
        priors.append(
            PriorDispatch(
                tenant_id=tenant_id,
                notice_id=str(p_nid),
                dispatched_at=p_at,
                recipients=tuple(sorted(r for r in (p_refs or ()) if isinstance(r, str) and r)),
                two_human=False,
            )
        )

    in_flight: list[InFlightDispatch] = []
    if include_live_claims:
        cur.execute(
            "SELECT o.payload_ref->>'notice_id', "
            "       a.approver_ref, a.artifact, "
            "       s.recipient_count, s.inclusion_traces "
            "FROM spine.outbox o "
            "JOIN spine.notices n "
            "  ON n.tenant_id = o.tenant_id "
            " AND n.notice_id::text = o.payload_ref->>'notice_id' "
            "LEFT JOIN spine.approvals a "
            "  ON a.tenant_id = n.tenant_id AND a.approval_id = n.approval_id "
            "LEFT JOIN spine.impact_snapshots s "
            "  ON s.tenant_id = n.tenant_id "
            " AND s.snapshot_id::text = a.artifact->>'snapshot_id' "
            "WHERE o.tenant_id = %s "
            "  AND o.side_effect_type = 'notice.dispatch' "
            "  AND o.state = 'claimed' "
            "  AND o.lease_expires_at > now() "
            "  AND o.payload_ref->>'notice_id' <> %s",
            (tenant_id, str(notice_id)),
        )
        claim_rows = cur.fetchall()
        for c_nid, c_approver, c_artifact, c_count, c_traces in claim_rows:
            if is_two_human_approval(c_approver, c_artifact):
                continue
            c_members = _resolve_notice_recipients(
                cur,
                tenant_id=tenant_id,
                notice_id=str(c_nid),
                recipient_count=c_count,
                traces=c_traces,
            )
            in_flight.append(
                InFlightDispatch(
                    tenant_id=tenant_id,
                    notice_id=str(c_nid),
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
    )
    return decision, now_utc


def stamp_aggregate_cap_hold(
    cur,
    *,
    tenant_id: str,
    outbox_id: str | None = None,
    notice_id: str | None = None,
    decision: AggregateCapDecision,
    held_at: datetime,
) -> None:
    """Persist a PII-free `aggregate_cap_hold` marker on the notice's outbox
    row so the held notice is NOT released merely by the rolling window moving
    on (#655). Preserves `payload_ref->>'notice_id'` untouched and never
    stamps an already-executed, acknowledged, or dead-lettered row."""
    tenant_id = canonical_tenant_id(tenant_id)
    assert_session_tenant(cur, tenant_id)
    held_utc = _require_aware_utc(held_at, label="held_at")
    hold_payload = json.dumps({
        "held": True,
        "cap": decision.cap,
        "window_seconds": decision.window_seconds,
        "prior_distinct": decision.prior_distinct,
        "candidate_distinct": decision.candidate_distinct,
        "combined_distinct": decision.combined_distinct,
        "held_at": held_utc.isoformat(),
    })
    if outbox_id is not None:
        cur.execute(
            "UPDATE spine.outbox "
            "SET payload_ref = payload_ref || "
            "    jsonb_build_object('aggregate_cap_hold', %s::jsonb) "
            "WHERE tenant_id = %s AND outbox_id = %s "
            "  AND state IN ('pending', 'claimed')",
            (hold_payload, tenant_id, outbox_id),
        )
    elif notice_id is not None:
        cur.execute(
            "UPDATE spine.outbox "
            "SET payload_ref = payload_ref || "
            "    jsonb_build_object('aggregate_cap_hold', %s::jsonb) "
            "WHERE tenant_id = %s AND side_effect_type = 'notice.dispatch' "
            "  AND payload_ref->>'notice_id' = %s "
            "  AND state IN ('pending', 'claimed')",
            (hold_payload, tenant_id, str(notice_id)),
        )
