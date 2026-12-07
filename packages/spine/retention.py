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
  * Phase 2 processes each due or paused `report_content` clock in its own
    transaction under `FOR UPDATE SKIP LOCKED`, checking:
      (a) open manual `spine.retention_pauses` (never auto-resumed),
      (b) active `spine.legal_holds` (fail-closed on unrecognized scopes),
      (c) active appeals / contests (`spine.appeals.state IN ('opened','routed')`),
      (d) harm-correction reopen (`spine.cards.base = 'reopened_for_correction'`),
      (e) sibling reports sharing the same `(tenant_id, person_ref, card_id)`
          DEK slice that are not yet due or are themselves held.
  * When any hold is active, the worker records why via `retention_pauses` +
    `retention.clock_paused` (once, idempotently) and leaves the content intact.
  * When all holds are cleared and effective expiry has passed, the worker
    invokes `envelope.shred_envelope(conn, tenant_id=tenant_id, dek_id=dek_id)`
    and stages `retention.shredded` atomically in the same transaction.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import json
import re
from typing import Any, Sequence
import uuid

from packages.spine.reasons import has_visible_character
from packages.spine.roles import holds as holds_role
from packages.spine.store.envelope import shred_envelope
from packages.spine.tenancy import assert_session_tenant

REPORT_CONTENT_CLASS = "report_content"
ALLOWED_DATA_CLASSES = frozenset({REPORT_CONTENT_CLASS})

#: Whole-second bounds matching `0153_institutional_retention_schedule.sql`.
MIN_RETENTION_SECONDS = 60
MAX_RETENTION_SECONDS = 315_360_000  # 10 years

PAUSE_CAUSES = frozenset({"hold", "discovery", "restore", "exit"})

#: Campus-wide roles (`zone=None`) authorized to establish institutional
#: retention schedules, and to place/lift legal holds or manual clock pauses.
POLICY_ESTABLISHER_ROLES = ("approver", "shield_officer")
HOLD_OPERATOR_ROLES = ("shield_officer", "shield_backup", "approver")

WORKER_ACTOR_REF = "worker.retention"

_POLICY_REF_RE = re.compile(r"\A[!-~]{1,128}\Z")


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


def _require_aware_utc(dt: datetime | None, name: str) -> datetime:
    if dt is None:
        return datetime.now(timezone.utc)
    if not isinstance(dt, datetime) or dt.utcoffset() is None:
        raise ValueError(f"{name} must be a timezone-aware datetime")
    return dt.astimezone(timezone.utc)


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
    if data_class not in ALLOWED_DATA_CLASSES:
        raise ValueError(
            f"unsupported retention data_class {data_class!r}; expected one "
            f"of {sorted(ALLOWED_DATA_CLASSES)}"
        )
    return str(data_class)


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
    if not tail or tail != tail.strip():
        return None
    try:
        return str(uuid.UUID(tail))
    except (ValueError, AttributeError, TypeError):
        return None


def effective_expiry(
    nominal_expires_at: datetime,
    pauses: Sequence[tuple[datetime, datetime | None]],
) -> datetime:
    """Compute effective expiry = nominal expiry + sum of completed pauses.

    Negative/reversed pause intervals are clamped to zero so a malformed
    timestamp can never shorten a clock early.
    """
    eff = _require_aware_utc(nominal_expires_at, "nominal_expires_at")
    for paused_at, resumed_at in pauses:
        if resumed_at is None:
            continue
        p_utc = _require_aware_utc(paused_at, "paused_at")
        r_utc = _require_aware_utc(resumed_at, "resumed_at")
        delta = r_utc - p_utc
        if delta > timedelta(0):
            eff = eff + delta
    return eff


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


def _sealed_scope_summary(scope: dict[str, Any]) -> dict[str, Any]:
    """Safe scope representation for `spine.events` (never embeds raw person_ref)."""
    kind = scope.get("kind")
    if kind == "person":
        return {"kind": "person", "scoped": True}
    return dict(scope)


def legal_hold_matches(
    scope: Any, *, card_id: str, report_id: str, person_ref: str
) -> tuple[bool, str]:
    """Return `(matched, detail)` for an active `spine.legal_holds.scope`.

    FAIL-CLOSED: any unrecognized or malformed scope on an active legal hold
    row returns `(True, "..._fail_closed")` so automation can never spoliate
    evidence behind a hold shape it does not understand.
    """
    if not isinstance(scope, dict):
        return True, "unrecognized_scope_fail_closed"
    kind = scope.get("kind")
    if kind == "tenant":
        if set(scope) != {"kind"}:
            return True, "malformed_tenant_scope_fail_closed"
        return True, "tenant"
    if kind == "card":
        raw = scope.get("card_id")
        try:
            target = _canonical_uuid(raw, "card_id")
        except ValueError:
            return True, "malformed_card_scope_fail_closed"
        return (target == _canonical_uuid(card_id, "card_id")), "card"
    if kind == "report":
        raw = scope.get("report_id")
        try:
            target = _canonical_uuid(raw, "report_id")
        except ValueError:
            return True, "malformed_report_scope_fail_closed"
        return (target == _canonical_uuid(report_id, "report_id")), "report"
    if kind == "person":
        raw = scope.get("person_ref")
        if not isinstance(raw, str) or not has_visible_character(raw):
            return True, "malformed_person_scope_fail_closed"
        target = raw.strip()
        return (target == person_ref), "person"
    return True, f"unknown_scope_kind:{kind!r}_fail_closed"


def _require_campus_role(
    conn, *, tenant_id: str, handle: str, roles: tuple[str, ...], action: str
) -> str:
    if not isinstance(handle, str) or not has_visible_character(handle):
        raise ValueError(f"{action} requires a named operator handle")
    clean = handle.strip()
    for role in roles:
        if holds_role(conn, tenant_id=tenant_id, handle=clean, role=role, zone=None):
            return clean
    raise PermissionError(
        f"operator {clean!r} is not authorized to {action} on tenant "
        f"{tenant_id}: requires an active campus-wide seat in {roles}"
    )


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
    at = _require_aware_utc(now, "now")
    with conn.transaction():
        actor = _require_campus_role(
            conn,
            tenant_id=tid,
            handle=established_by,
            roles=POLICY_ESTABLISHER_ROLES,
            action="establish a retention policy",
        )
        with conn.cursor() as cur:
            assert_session_tenant(cur, tid)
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
                if at < prior_established_at.astimezone(timezone.utc):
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
        expires_at = start + timedelta(seconds=secs)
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
            "     OR (%s = 'anonymous' AND reporter_ref IS NULL)) "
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
) -> dict[str, Any]:
    """Place an institutional legal hold and seal `retention.hold_placed`."""
    tid = _canonical_uuid(tenant_id, "tenant_id")
    clean_scope = validate_legal_hold_scope(scope)
    if not isinstance(reason, str) or not has_visible_character(reason):
        raise ValueError("placing a legal hold requires a non-blank reason")
    at = _require_aware_utc(now, "now")
    with conn.transaction():
        actor = _require_campus_role(
            conn,
            tenant_id=tid,
            handle=placed_by,
            roles=HOLD_OPERATOR_ROLES,
            action="place a legal hold",
        )
        with conn.cursor() as cur:
            assert_session_tenant(cur, tid)
            cards = _resolve_scope_cards(cur, tid, clean_scope)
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
            for cid in cards:
                cur.execute(
                    "INSERT INTO spine.event_staging "
                    "(tenant_id, card_id, literal, payload) "
                    "VALUES (%s, %s::uuid, 'retention.hold_placed', %s)",
                    (tid, cid, json.dumps(payload)),
                )
    return {
        "hold_id": hid,
        "tenant_id": tid,
        "scope": clean_scope,
        "placed_by": actor,
        "placed_at": placed_at,
        "affected_cards": cards,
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
    if not isinstance(reason, str) or not has_visible_character(reason):
        raise ValueError("lifting a legal hold requires a non-blank reason")
    at = _require_aware_utc(now, "now")
    with conn.transaction():
        actor = _require_campus_role(
            conn,
            tenant_id=tid,
            handle=lifted_by,
            roles=HOLD_OPERATOR_ROLES,
            action="lift a legal hold",
        )
        with conn.cursor() as cur:
            assert_session_tenant(cur, tid)
            cur.execute(
                "SELECT scope, lifted_at FROM spine.legal_holds "
                "WHERE tenant_id = %s AND hold_id = %s::uuid FOR UPDATE",
                (tid, hid),
            )
            row = cur.fetchone()
            if row is None:
                raise LookupError(f"no legal hold {hid!r} in tenant {tid}")
            scope, lifted_at = row[0], row[1]
            if lifted_at is not None:
                raise ValueError(f"legal hold {hid!r} is already lifted")
            cur.execute(
                "UPDATE spine.legal_holds SET lifted_at = %s "
                "WHERE tenant_id = %s AND hold_id = %s::uuid",
                (at, tid, hid),
            )
            cards: list[str] = []
            if isinstance(scope, dict) and scope.get("kind") in (
                "card", "report", "person", "tenant"
            ):
                try:
                    cards = _resolve_scope_cards(cur, tid, scope)
                except LookupError:
                    cards = []
            payload = {
                "hold_id": hid,
                "scope": _sealed_scope_summary(scope) if isinstance(scope, dict) else {"kind": "unknown"},
                "reason": reason.strip(),
                "lifted_by": actor,
                "lifted_at": at.isoformat(),
                "_actor": _human_actor(actor),
            }
            for cid in cards:
                cur.execute(
                    "INSERT INTO spine.event_staging "
                    "(tenant_id, card_id, literal, payload) "
                    "VALUES (%s, %s::uuid, 'retention.hold_lifted', %s)",
                    (tid, cid, json.dumps(payload)),
                )
    return {
        "hold_id": hid,
        "tenant_id": tid,
        "lifted_by": actor,
        "lifted_at": at,
        "affected_cards": cards,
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
    if cause not in PAUSE_CAUSES:
        raise ValueError(
            f"invalid pause cause {cause!r}; expected one of {sorted(PAUSE_CAUSES)}"
        )
    if not isinstance(reason, str) or not has_visible_character(reason):
        raise ValueError("pausing a retention clock requires a non-blank reason")
    at = _require_aware_utc(now, "now")
    with conn.transaction():
        actor = _require_campus_role(
            conn,
            tenant_id=tid,
            handle=paused_by,
            roles=HOLD_OPERATOR_ROLES,
            action="pause a retention clock",
        )
        with conn.cursor() as cur:
            assert_session_tenant(cur, tid)
            cur.execute(
                "SELECT subject_ref, data_class, policy_ref, expires_at, state "
                "FROM spine.retention_clocks "
                "WHERE tenant_id = %s AND clock_id = %s::uuid FOR UPDATE",
                (tid, cid),
            )
            clk = cur.fetchone()
            if clk is None:
                raise LookupError(f"no retention clock {cid!r} in tenant {tid}")
            subject_ref, data_class, policy_ref, _expires_at, _state = clk
            rep_id = parse_report_subject_ref(subject_ref)
            if rep_id is None:
                raise ValueError(f"clock {cid!r} does not reference a report subject")
            cur.execute(
                "SELECT r.card_id, d.shredded_at "
                "FROM spine.reports r "
                "LEFT JOIN spine.dek_registry d "
                "  ON d.tenant_id = r.tenant_id "
                " AND d.card_id = r.card_id "
                " AND d.data_class = %s "
                " AND d.person_ref = COALESCE(r.reporter_ref, 'anonymous') "
                "WHERE r.tenant_id = %s AND r.report_id = %s::uuid",
                (data_class, tid, rep_id),
            )
            rep = cur.fetchone()
            if rep is None:
                raise LookupError(f"report {rep_id!r} for clock {cid!r} not found")
            card_id, shredded_at = str(rep[0]), rep[1]
            if shredded_at is not None:
                raise ValueError(f"clock {cid!r} content is already shredded")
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
                "(tenant_id, card_id, literal, payload) "
                "VALUES (%s, %s::uuid, 'retention.clock_paused', %s)",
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
    if not isinstance(reason, str) or not has_visible_character(reason):
        raise ValueError("resuming a retention clock requires a non-blank reason")
    at = _require_aware_utc(now, "now")
    with conn.transaction():
        actor = _require_campus_role(
            conn,
            tenant_id=tid,
            handle=resumed_by,
            roles=HOLD_OPERATOR_ROLES,
            action="resume a retention clock",
        )
        with conn.cursor() as cur:
            assert_session_tenant(cur, tid)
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
            rep_id = parse_report_subject_ref(subject_ref)
            if rep_id is None:
                raise ValueError(f"clock {cid!r} does not reference a report subject")
            cur.execute(
                "SELECT card_id FROM spine.reports "
                "WHERE tenant_id = %s AND report_id = %s::uuid",
                (tid, rep_id),
            )
            rep = cur.fetchone()
            if rep is None:
                raise LookupError(f"report {rep_id!r} for clock {cid!r} not found")
            card_id = str(rep[0])
            if target_pid is not None:
                cur.execute(
                    "SELECT pause_id, cause, paused_at FROM spine.retention_pauses "
                    "WHERE tenant_id = %s AND clock_id = %s::uuid "
                    "AND pause_id = %s::uuid AND resumed_at IS NULL FOR UPDATE",
                    (tid, cid, target_pid),
                )
            else:
                cur.execute(
                    "SELECT pause_id, cause, paused_at FROM spine.retention_pauses "
                    "WHERE tenant_id = %s AND clock_id = %s::uuid "
                    "AND resumed_at IS NULL ORDER BY paused_at, pause_id FOR UPDATE",
                    (tid, cid),
                )
            to_resume = cur.fetchall()
            if not to_resume:
                raise ValueError(f"no open retention pause to resume on clock {cid!r}")
            new_expires = expires_at
            resumed_ids: list[str] = []
            for pid, cause, paused_at in to_resume:
                pid_s = str(pid)
                resumed_ids.append(pid_s)
                cur.execute(
                    "UPDATE spine.retention_pauses SET resumed_at = %s "
                    "WHERE tenant_id = %s AND pause_id = %s::uuid",
                    (at, tid, pid_s),
                )
                delta = at.astimezone(timezone.utc) - paused_at.astimezone(timezone.utc)
                if delta > timedelta(0):
                    new_expires = new_expires + delta
            cur.execute(
                "SELECT EXISTS (SELECT 1 FROM spine.retention_pauses "
                "WHERE tenant_id = %s AND clock_id = %s::uuid "
                "AND resumed_at IS NULL)",
                (tid, cid),
            )
            still_paused = cur.fetchone()[0]
            new_state = "paused" if still_paused else "running"
            cur.execute(
                "UPDATE spine.retention_clocks SET state = %s, expires_at = %s "
                "WHERE tenant_id = %s AND clock_id = %s::uuid",
                (new_state, new_expires, tid, cid),
            )
            for pid, cause, paused_at in to_resume:
                payload = {
                    "clock_id": cid,
                    "pause_id": str(pid),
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
                    "(tenant_id, card_id, literal, payload) "
                    "VALUES (%s, %s::uuid, 'retention.clock_resumed', %s)",
                    (tid, card_id, json.dumps(payload)),
                )
    return {
        "clock_id": cid,
        "resumed_pause_ids": resumed_ids,
        "state": new_state,
        "effective_expires_at": new_expires,
    }


def _pause_event_info(cur, tenant_id: str, card_id: str, pause_id: str) -> tuple[bool, bool]:
    """Return `(event_exists, managed_by_worker)` for `pause_id` on `card_id`."""
    cur.execute(
        "SELECT payload->>'managed_by' FROM spine.event_staging "
        "WHERE tenant_id = %s AND card_id = %s::uuid "
        "AND literal = 'retention.clock_paused' "
        "AND payload->>'pause_id' = %s LIMIT 1",
        (tenant_id, card_id, pause_id),
    )
    row = cur.fetchone()
    if row is not None:
        return True, row[0] == WORKER_ACTOR_REF
    cur.execute(
        "SELECT payload->>'managed_by' FROM spine.events "
        "WHERE tenant_id = %s AND card_id = %s::uuid "
        "AND literal = 'retention.clock_paused' "
        "AND payload->>'pause_id' = %s LIMIT 1",
        (tenant_id, card_id, pause_id),
    )
    row = cur.fetchone()
    if row is not None:
        return True, row[0] == WORKER_ACTOR_REF
    return False, False


def _backfill_missing_clocks(conn, *, tenant_id: str) -> int:
    """Attach `report_content` clocks to unshredded reports missing one."""
    attached = 0
    with conn.transaction(), conn.cursor() as cur:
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
            "SELECT r.report_id, r.received_at "
            "FROM spine.reports r "
            "JOIN spine.dek_registry d "
            "  ON d.tenant_id = r.tenant_id "
            " AND d.card_id = r.card_id "
            " AND d.data_class = %s "
            " AND d.person_ref = COALESCE(r.reporter_ref, 'anonymous') "
            " AND d.shredded_at IS NULL "
            "WHERE r.tenant_id = %s "
            "  AND r.content_text <> '' "
            "  AND NOT EXISTS ("
            "      SELECT 1 FROM spine.retention_clocks k "
            "      WHERE k.tenant_id = r.tenant_id "
            "        AND k.data_class = %s "
            "        AND k.subject_ref = 'report:' || r.report_id::text"
            "  ) "
            "ORDER BY r.received_at, r.report_id",
            (REPORT_CONTENT_CLASS, tenant_id, REPORT_CONTENT_CLASS),
        )
        missing = cur.fetchall()
        for report_id, received_at in missing:
            subject = report_subject_ref(str(report_id))
            expires_at = received_at + timedelta(seconds=secs)
            cur.execute(
                "INSERT INTO spine.retention_clocks "
                "(tenant_id, subject_ref, data_class, policy_ref, expires_at, state) "
                "VALUES (%s, %s, %s, %s, %s, 'running') "
                "ON CONFLICT (tenant_id, subject_ref, data_class) "
                "WHERE data_class = 'report_content' DO NOTHING "
                "RETURNING clock_id",
                (tenant_id, subject, REPORT_CONTENT_CLASS, policy_ref, expires_at),
            )
            if cur.fetchone() is not None:
                attached += 1
    return attached


def _collect_external_holds(
    cur,
    *,
    tenant_id: str,
    card_id: str,
    report_id: str,
    person_ref: str,
    card_base: str,
    now: datetime,
) -> tuple[list[str], list[str], list[str]]:
    """Return `(reasons, hold_ids, appeal_ids)` for all active external holds."""
    reasons: list[str] = []
    hold_ids: list[str] = []
    appeal_ids: list[str] = []

    # 1. Active legal holds (re-read inside transaction; fail-closed on scope)
    cur.execute(
        "SELECT hold_id, scope FROM spine.legal_holds "
        "WHERE tenant_id = %s AND lifted_at IS NULL "
        "ORDER BY placed_at, hold_id",
        (tenant_id,),
    )
    for hid, scope in cur.fetchall():
        matched, detail = legal_hold_matches(
            scope, card_id=card_id, report_id=report_id, person_ref=person_ref
        )
        if matched:
            hold_ids.append(str(hid))
            reasons.append(f"legal_hold:{detail}")

    # 2. Active appeals or contests on this card or report
    cur.execute(
        "SELECT appeal_id FROM spine.appeals "
        "WHERE tenant_id = %s AND state IN ('opened', 'routed') "
        "AND (card_id = %s::uuid "
        "     OR concerns->>'card_id' = %s "
        "     OR concerns->>'report_id' = %s) "
        "ORDER BY created_at, appeal_id",
        (tenant_id, card_id, card_id, report_id),
    )
    for (aid,) in cur.fetchall():
        appeal_ids.append(str(aid))
    if appeal_ids:
        reasons.append("active_appeal")

    # 3. Harm-correction reopen (ARCHITECTURE §5.7 W7-1)
    if card_base == "reopened_for_correction":
        reasons.append("harm_correction_reopen")

    # 4. Sibling reports sharing the same (tenant_id, person_ref, card_id)
    #    Ruling 48 slice that are not yet expired or are themselves paused/held.
    cur.execute(
        "SELECT r2.report_id, k2.clock_id, k2.expires_at, k2.state "
        "FROM spine.reports r2 "
        "LEFT JOIN spine.retention_clocks k2 "
        "  ON k2.tenant_id = r2.tenant_id "
        " AND k2.data_class = %s "
        " AND k2.subject_ref = 'report:' || r2.report_id::text "
        "WHERE r2.tenant_id = %s AND r2.card_id = %s::uuid "
        "  AND r2.report_id <> %s::uuid "
        "  AND COALESCE(r2.reporter_ref, 'anonymous') = %s "
        "  AND r2.content_text <> '' "
        "ORDER BY r2.report_id",
        (REPORT_CONTENT_CLASS, tenant_id, card_id, report_id, person_ref),
    )
    for sib_rep, sib_clk, sib_exp, sib_state in cur.fetchall():
        if sib_clk is None or sib_state == "paused" or sib_exp > now:
            reasons.append("sibling_slice_report_not_due")
            break
        # Check open retention pauses on the sibling clock too
        cur.execute(
            "SELECT EXISTS (SELECT 1 FROM spine.retention_pauses "
            "WHERE tenant_id = %s AND clock_id = %s::uuid "
            "AND resumed_at IS NULL)",
            (tenant_id, str(sib_clk)),
        )
        if cur.fetchone()[0]:
            reasons.append("sibling_slice_report_paused")
            break

    return reasons, hold_ids, appeal_ids


def sweep_retention(
    conn, *, tenant_id: str, now: datetime | None = None
) -> dict[str, Any]:
    """One retention worker pass for `tenant_id` at injectable clock `now`.

    Returns only non-zero / non-empty keys so an idle beat logs nothing.
    Each clock executes in its own atomic transaction under `FOR UPDATE SKIP
    LOCKED`, so interruption between clocks or retries never double-shred or
    leave inconsistent evidence.
    """
    tid = _canonical_uuid(tenant_id, "tenant_id")
    at = _require_aware_utc(now, "now")

    attached = _backfill_missing_clocks(conn, tenant_id=tid)

    with conn.cursor() as cur:
        assert_session_tenant(cur, tid)
        cur.execute(
            "SELECT clock_id FROM spine.retention_clocks "
            "WHERE tenant_id = %s AND data_class = %s "
            "AND ((state = 'running' AND expires_at <= %s) "
            "     OR state = 'paused') "
            "ORDER BY expires_at, clock_id",
            (tid, REPORT_CONTENT_CLASS, at),
        )
        candidates = [str(r[0]) for r in cur.fetchall()]

    shredded = 0
    held = 0
    resumed = 0
    already_shredded = 0
    skipped_locked = 0
    held_details: list[dict[str, Any]] = []

    for clock_id in candidates:
        with conn.transaction():
            with conn.cursor() as cur:
                assert_session_tenant(cur, tid)
                cur.execute(
                    "SELECT clock_id, subject_ref, data_class, policy_ref, "
                    "expires_at, state "
                    "FROM spine.retention_clocks "
                    "WHERE tenant_id = %s AND clock_id = %s::uuid "
                    "FOR UPDATE SKIP LOCKED",
                    (tid, clock_id),
                )
                clk = cur.fetchone()
                if clk is None:
                    skipped_locked += 1
                    continue
                _, subject_ref, data_class, policy_ref, expires_at, state = clk
                report_id = parse_report_subject_ref(subject_ref)
                if report_id is None:
                    continue

                cur.execute(
                    "SELECT r.card_id, COALESCE(r.reporter_ref, 'anonymous'), "
                    "c.base, d.dek_id, d.shredded_at "
                    "FROM spine.reports r "
                    "JOIN spine.cards c "
                    "  ON c.tenant_id = r.tenant_id AND c.card_id = r.card_id "
                    "JOIN spine.dek_registry d "
                    "  ON d.tenant_id = r.tenant_id "
                    " AND d.card_id = r.card_id "
                    " AND d.data_class = %s "
                    " AND d.person_ref = COALESCE(r.reporter_ref, 'anonymous') "
                    "WHERE r.tenant_id = %s AND r.report_id = %s::uuid "
                    "FOR UPDATE OF d",
                    (data_class, tid, report_id),
                )
                rep = cur.fetchone()
                if rep is None or rep[3] is None:
                    continue
                card_id = str(rep[0])
                person_ref = rep[1]
                card_base = rep[2]
                dek_id = str(rep[3])
                shredded_at = rep[4]

                if shredded_at is not None:
                    already_shredded += 1
                    continue

                # Inspect open retention_pauses rows under lock
                cur.execute(
                    "SELECT pause_id, cause, paused_at "
                    "FROM spine.retention_pauses "
                    "WHERE tenant_id = %s AND clock_id = %s::uuid "
                    "AND resumed_at IS NULL "
                    "ORDER BY paused_at, pause_id FOR UPDATE",
                    (tid, clock_id),
                )
                open_pauses = cur.fetchall()
                worker_pauses: list[tuple[str, str, datetime]] = []
                manual_pauses: list[tuple[str, str, datetime, bool]] = []
                for pid, cause, paused_at in open_pauses:
                    pid_s = str(pid)
                    has_event, is_worker = _pause_event_info(
                        cur, tid, card_id, pid_s
                    )
                    if is_worker:
                        worker_pauses.append((pid_s, cause, paused_at))
                    else:
                        manual_pauses.append((pid_s, cause, paused_at, has_event))

                ext_reasons, hold_ids, appeal_ids = _collect_external_holds(
                    cur,
                    tenant_id=tid,
                    card_id=card_id,
                    report_id=report_id,
                    person_ref=person_ref,
                    card_base=card_base,
                    now=at,
                )

                # Case 1: Manual / non-worker retention pause is open ->
                # respect unconditionally and never auto-resume.
                if manual_pauses:
                    if state != "paused":
                        cur.execute(
                            "UPDATE spine.retention_clocks SET state = 'paused' "
                            "WHERE tenant_id = %s AND clock_id = %s::uuid",
                            (tid, clock_id),
                        )
                    pause_reasons = list(ext_reasons)
                    for pid_s, cause, paused_at, has_event in manual_pauses:
                        pause_reasons.append(f"retention_pause:{cause}")
                        if not has_event:
                            payload = {
                                "clock_id": clock_id,
                                "pause_id": pid_s,
                                "subject_ref": subject_ref,
                                "policy_ref": policy_ref,
                                "cause": cause,
                                "reasons": pause_reasons,
                                "paused_at": paused_at.isoformat(),
                                "_actor": _worker_actor(),
                            }
                            cur.execute(
                                "INSERT INTO spine.event_staging "
                                "(tenant_id, card_id, literal, payload) "
                                "VALUES (%s, %s::uuid, 'retention.clock_paused', %s)",
                                (tid, card_id, json.dumps(payload)),
                            )
                    held += 1
                    held_details.append({
                        "clock_id": clock_id,
                        "report_id": report_id,
                        "card_id": card_id,
                        "reasons": sorted(set(pause_reasons)),
                    })
                    continue

                # Case 2: External hold (legal hold, active appeal, harm
                # correction reopen, or un-expired sibling slice) is active.
                if ext_reasons:
                    if not worker_pauses:
                        cause = (
                            "discovery"
                            if set(ext_reasons) == {"harm_correction_reopen"}
                            else "hold"
                        )
                        cur.execute(
                            "INSERT INTO spine.retention_pauses "
                            "(tenant_id, clock_id, cause, paused_at) "
                            "VALUES (%s, %s::uuid, %s, %s) RETURNING pause_id",
                            (tid, clock_id, cause, at),
                        )
                        pid_s = str(cur.fetchone()[0])
                        cur.execute(
                            "UPDATE spine.retention_clocks SET state = 'paused' "
                            "WHERE tenant_id = %s AND clock_id = %s::uuid",
                            (tid, clock_id),
                        )
                        payload = {
                            "clock_id": clock_id,
                            "pause_id": pid_s,
                            "subject_ref": subject_ref,
                            "policy_ref": policy_ref,
                            "cause": cause,
                            "reasons": sorted(set(ext_reasons)),
                            "hold_ids": hold_ids,
                            "appeal_ids": appeal_ids,
                            "managed_by": WORKER_ACTOR_REF,
                            "paused_at": at.isoformat(),
                            "_actor": _worker_actor(),
                        }
                        cur.execute(
                            "INSERT INTO spine.event_staging "
                            "(tenant_id, card_id, literal, payload) "
                            "VALUES (%s, %s::uuid, 'retention.clock_paused', %s)",
                            (tid, card_id, json.dumps(payload)),
                        )
                    held += 1
                    held_details.append({
                        "clock_id": clock_id,
                        "report_id": report_id,
                        "card_id": card_id,
                        "reasons": sorted(set(ext_reasons)),
                    })
                    continue

                # Case 3: No manual pauses and no external holds remain.
                if worker_pauses:
                    # Worker-managed hold-pause has cleared: resume and advance
                    # effective expiry by the paused span.
                    new_expires = expires_at
                    for pid_s, cause, paused_at in worker_pauses:
                        cur.execute(
                            "UPDATE spine.retention_pauses SET resumed_at = %s "
                            "WHERE tenant_id = %s AND pause_id = %s::uuid",
                            (at, tid, pid_s),
                        )
                        delta = (
                            at.astimezone(timezone.utc)
                            - paused_at.astimezone(timezone.utc)
                        )
                        if delta > timedelta(0):
                            new_expires = new_expires + delta
                    cur.execute(
                        "UPDATE spine.retention_clocks "
                        "SET state = 'running', expires_at = %s "
                        "WHERE tenant_id = %s AND clock_id = %s::uuid",
                        (new_expires, tid, clock_id),
                    )
                    for pid_s, cause, paused_at in worker_pauses:
                        payload = {
                            "clock_id": clock_id,
                            "pause_id": pid_s,
                            "subject_ref": subject_ref,
                            "policy_ref": policy_ref,
                            "cause": cause,
                            "reason": "holds_cleared",
                            "managed_by": WORKER_ACTOR_REF,
                            "paused_at": paused_at.isoformat(),
                            "resumed_at": at.isoformat(),
                            "effective_expires_at": new_expires.isoformat(),
                            "_actor": _worker_actor(),
                        }
                        cur.execute(
                            "INSERT INTO spine.event_staging "
                            "(tenant_id, card_id, literal, payload) "
                            "VALUES (%s, %s::uuid, 'retention.clock_resumed', %s)",
                            (tid, card_id, json.dumps(payload)),
                        )
                    expires_at = new_expires
                    state = "running"
                    resumed += 1
                elif state == "paused":
                    # Fail closed: clock is marked paused without a
                    # worker-managed pause row — do not shred or auto-resume.
                    held += 1
                    held_details.append({
                        "clock_id": clock_id,
                        "report_id": report_id,
                        "card_id": card_id,
                        "reasons": ["clock_state_paused"],
                    })
                    continue

                if state != "running" or expires_at > at:
                    continue

                # Eligible and due: invoke Ruling 48 slice-scoped shred_envelope
                # inside this transaction (runs as a savepoint) and stage
                # `retention.shredded` atomically with the erasure.
                shred_envelope(conn, tenant_id=tid, dek_id=dek_id)
                shred_payload = {
                    "clock": {
                        "clock_id": clock_id,
                        "subject_ref": subject_ref,
                        "data_class": data_class,
                        "effective_expires_at": expires_at.isoformat(),
                        "shredded_at": at.isoformat(),
                    },
                    "policy": policy_ref,
                    "dek_ref": dek_id,
                    "_actor": _worker_actor(),
                }
                cur.execute(
                    "INSERT INTO spine.event_staging "
                    "(tenant_id, card_id, literal, payload) "
                    "VALUES (%s, %s::uuid, 'retention.shredded', %s)",
                    (tid, card_id, json.dumps(shred_payload)),
                )
                shredded += 1

    return {
        k: v
        for k, v in (
            ("attached", attached),
            ("shredded", shredded),
            ("held", held),
            ("resumed", resumed),
            ("already_shredded", already_shredded),
            ("skipped_locked", skipped_locked),
            ("held_details", held_details),
        )
        if v
    }
