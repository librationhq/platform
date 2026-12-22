"""Q-25 (ruled card 7): the ONE lawful way to throw the kill switch.

**AND SINCE THE C1b CURE-3 DOOR THIS FILE OWNS THE SHARED PYTHON-SIDE
READING THE COMPOSE/CONFESSION CALL SITES REFUSE ON**
(`_refuse_under_freeze`, below — three call sites, one copy). NOT the
only reading in the tree, deliberately: the dispatch fence keeps its OWN
reads of these same rows (`current_epoch`, `verify_hold_epoch` — public,
imported by `send.py` — and the outbox's in-SQL legs) — consolidating
those here would put the fence's teeth behind one import, which is how a
refactor weakens a fence. It
was born inside `notify/confession.py`, which made canon's two-person
requirement a property of ONE FUNCTION rather than of the act — a
confession composed and approved through `compose.py` directly never met
it. The reading moved to the module that owns the switches so both
callers import ONE copy: two readings of one switch is a disagreement
waiting to happen, which the helper's own docstring already said about
its two call sites.

The fence READS the freeze rows; until now nothing wrote them but bare
SQL — the gravest control in the system carried no name. `set_freeze`
declares the named human to the schema (`app.freeze_actor` /
`app.freeze_reason`, LOCAL to this transaction) and flips the state;
**0083's triggers write the episode**, which is why this file no longer
does. That is the difference between a claim and a bind: the episode is
not written because this function remembered to, it is written because
the flip cannot happen otherwise. The log is INSERT-only (0083) —
unfreezing is a new episode, never an erasure.
"""
from __future__ import annotations
from datetime import datetime
import json
import uuid

from packages.spine import dual_control as _dual_control
from packages.spine.reasons import (
    SINGLE_LINE_CONTROL_RE,
    has_visible_character,
    is_visible_single_line,
    require_visible_single_line,
)
from packages.spine.tenancy import assert_session_tenant

#: Same control + bidi override/isolate class as console_api._CONTROL and
#: migration 0109's spine.is_visible_text(text).
_CONTROL = SINGLE_LINE_CONTROL_RE

#: Canonical `target_ref` for platform-wide `global_send_freeze` dual-control requests.
GLOBAL_FREEZE_TARGET_REF = "policy:global_send_freeze"
#: Matches 0083/0106 `tenant_send_freeze.reason` / `send_freeze_episodes.reason` ceiling.
MAX_FREEZE_REASON_LENGTH = 512
_ANONYMOUS_FREEZE_MSG = (
    "a freeze needs a named human and a reason — "
    "the gravest switch is never anonymous"
)


def _has_non_forbidden_visible_char(text: str) -> bool:
    return any(
        ch.isprintable()
        and not ch.isspace()
        and ord(ch) not in _dual_control._FORBIDDEN_CODEPOINTS
        for ch in text
    )


def validate_freeze_reason(reason: str) -> None:
    """Enforce exact ``str`` + 0107/0109 single-line visible text + #3135
    non-forbidden visible character + 0083 length ceiling on a freeze or
    replacement reason."""
    require_visible_single_line(
        reason, empty_message=_ANONYMOUS_FREEZE_MSG, field="reason",
    )
    if not _has_non_forbidden_visible_char(reason):
        raise ValueError(_ANONYMOUS_FREEZE_MSG)
    if len(reason) > MAX_FREEZE_REASON_LENGTH:
        raise ValueError(
            f"reason exceeds maximum length ({MAX_FREEZE_REASON_LENGTH})"
        )


def _validate_freeze_actor_and_reason(*, actor_ref: str, reason: str) -> None:
    """Enforce exact ``str`` + 0107/0109 single-line visible text + 0083 length
    ceiling (``MAX_FREEZE_REASON_LENGTH`` = 512) on ``actor_ref`` and ``reason``
    BEFORE touching the database connection (#3135)."""
    require_visible_single_line(
        actor_ref, empty_message=_ANONYMOUS_FREEZE_MSG, field="actor_ref",
    )
    if not _has_non_forbidden_visible_char(actor_ref):
        # Requiring a SINGLE character to satisfy
        # `isprintable() and not isspace() and ord(ch) not in _FORBIDDEN_CODEPOINTS`
        # closes spaces, zero-width controls, invisible blank fillers, and
        # split-witness pairs (`\u00ad\U00013441`, `\ue000\u2800`) simultaneously
        # while still accepting visible-plus-invisible strings byte-for-byte.
        raise ValueError(_ANONYMOUS_FREEZE_MSG)
    validate_freeze_reason(reason)


def _is_platform_role(conn) -> bool:
    """True only when the DB session runs as a platform superuser role (never
    tenant-scoped `spine_app`)."""
    with conn.cursor() as cur:
        cur.execute(
            "SELECT current_user, "
            "COALESCE((SELECT r.rolsuper FROM pg_catalog.pg_roles r WHERE r.rolname = current_user), false)"
        )
        row = cur.fetchone()
    if row is None:
        return False
    db_user, is_super = row[0], bool(row[1])
    return bool(is_super) and str(db_user) != "spine_app"


def _require_platform_role(conn, *, action: str) -> None:
    if not _is_platform_role(conn):
        raise PermissionError(
            f"{action} affects platform-wide global_send_freeze and cannot be "
            "executed by tenant-scoped role spine_app"
        )


def build_global_freeze_change_payload(*, frozen: bool) -> tuple[str, dict]:
    """Build canonical `(target_ref, payload)` bound to a global send-freeze state change."""
    if type(frozen) is not bool:
        raise ValueError("frozen must be a boolean")
    return (
        GLOBAL_FREEZE_TARGET_REF,
        {"policy_key": "global_send_freeze", "frozen": frozen},
    )


def build_tenant_freeze_change_payload(*, tenant_id: str, frozen: bool) -> tuple[str, dict]:
    """Build canonical `(target_ref, payload)` bound to a tenant send-freeze state change."""
    canonical_tenant = _dual_control.validate_tenant_id(tenant_id)
    if type(frozen) is not bool:
        raise ValueError("frozen must be a boolean")
    return (
        f"policy:tenant_send_freeze:{canonical_tenant}",
        {"policy_key": "tenant_send_freeze", "tenant_id": canonical_tenant, "frozen": frozen},
    )


def initiate_global_freeze_change(
    conn,
    *,
    tenant_id: str,
    frozen: bool,
    first_actor_ref: str,
    reason: str,
    ttl_seconds: int,
    now: datetime,
) -> _dual_control.DualControlRequest:
    """Initiate a platform-role two-human dual-control request to change `global_send_freeze`."""
    target_ref, payload = build_global_freeze_change_payload(frozen=frozen)
    _dual_control._assert_connection_contract(conn)
    _require_platform_role(conn, action="initiate_global_freeze_change")
    return _dual_control.initiate_dual_control(
        conn,
        tenant_id=tenant_id,
        power_kind=_dual_control.POWER_OVER_CAP_SEND,
        target_ref=target_ref,
        action_payload=payload,
        first_actor_ref=first_actor_ref,
        reason=reason,
        ttl_seconds=ttl_seconds,
        now=now,
        zone=None,
    )


def authorize_global_freeze_change(
    conn,
    *,
    tenant_id: str,
    request_id: str,
    frozen: bool,
    executed_by_ref: str,
    now: datetime,
    consume: bool = True,
) -> _dual_control.DualControlRequest:
    """Verify (and optionally consume) a platform-role countersigned dual-control grant for `global_send_freeze`."""
    if type(consume) is not bool:
        raise ValueError("consume must be a boolean")
    target_ref, payload = build_global_freeze_change_payload(frozen=frozen)
    validated_executor = _dual_control.validate_target_ref(executed_by_ref)
    _dual_control._assert_connection_contract(conn)
    _require_platform_role(conn, action="authorize_global_freeze_change")
    if consume:
        return _dual_control.consume_dual_control(
            conn,
            tenant_id=tenant_id,
            request_id=request_id,
            power_kind=_dual_control.POWER_OVER_CAP_SEND,
            target_ref=target_ref,
            action_payload=payload,
            executed_by_ref=validated_executor,
            now=now,
            zone=None,
            require_human_executor=True,
        )
    return _dual_control._require_dual_control_with_executor(
        conn,
        tenant_id=tenant_id,
        request_id=request_id,
        power_kind=_dual_control.POWER_OVER_CAP_SEND,
        target_ref=target_ref,
        action_payload=payload,
        executed_by_ref=validated_executor,
        now=now,
        zone=None,
        require_human_executor=True,
    )


def initiate_tenant_freeze_change(
    conn,
    *,
    tenant_id: str,
    frozen: bool,
    first_actor_ref: str,
    reason: str,
    ttl_seconds: int,
    now: datetime,
) -> _dual_control.DualControlRequest:
    """Initiate a campus-wide two-human dual-control request to change this tenant's send freeze."""
    target_ref, payload = build_tenant_freeze_change_payload(
        tenant_id=tenant_id, frozen=frozen
    )
    return _dual_control.initiate_dual_control(
        conn,
        tenant_id=tenant_id,
        power_kind=_dual_control.POWER_OVER_CAP_SEND,
        target_ref=target_ref,
        action_payload=payload,
        first_actor_ref=first_actor_ref,
        reason=reason,
        ttl_seconds=ttl_seconds,
        now=now,
        zone=None,
    )


def authorize_tenant_freeze_change(
    conn,
    *,
    tenant_id: str,
    request_id: str,
    frozen: bool,
    executed_by_ref: str,
    now: datetime,
    consume: bool = True,
) -> _dual_control.DualControlRequest:
    """Verify (and optionally consume) a countersigned dual-control grant for this tenant's send freeze."""
    if type(consume) is not bool:
        raise ValueError("consume must be a boolean")
    target_ref, payload = build_tenant_freeze_change_payload(
        tenant_id=tenant_id, frozen=frozen
    )
    validated_executor = _dual_control.validate_target_ref(executed_by_ref)
    if consume:
        return _dual_control.consume_dual_control(
            conn,
            tenant_id=tenant_id,
            request_id=request_id,
            power_kind=_dual_control.POWER_OVER_CAP_SEND,
            target_ref=target_ref,
            action_payload=payload,
            executed_by_ref=validated_executor,
            now=now,
            zone=None,
            require_human_executor=True,
        )
    return _dual_control._require_dual_control_with_executor(
        conn,
        tenant_id=tenant_id,
        request_id=request_id,
        power_kind=_dual_control.POWER_OVER_CAP_SEND,
        target_ref=target_ref,
        action_payload=payload,
        executed_by_ref=validated_executor,
        now=now,
        zone=None,
        require_human_executor=True,
    )


def _apply_global_freeze_with_dual_control(
    conn,
    *,
    tenant_id: str,
    request_id: str,
    frozen: bool,
    actor_ref: str,
    reason: str,
    now: datetime | None,
) -> _dual_control.DualControlRequest:
    """Atomically verify, consume a dual-control grant, and flip `global_send_freeze`
    in ONE PostgreSQL transaction.

    Enforces `_dual_control._assert_connection_contract(conn)` BEFORE any SQL so
    a non-autocommit connection is never stranded in `INTRANS`, requires a
    platform role (never tenant-scoped `spine_app`), requires `actor_ref` to be
    an active operator seat, locks `spine.send_policy` (`FOR UPDATE`) to refuse
    no-ops before consumption, and rolls back BOTH `state='consumed'` and
    `spine.event_staging` if the freeze UPDATE or its `0083`/`0107`/`0109`
    triggers fail.
    """
    _validate_freeze_actor_and_reason(actor_ref=actor_ref, reason=reason)
    tenant_id = _dual_control.validate_tenant_id(tenant_id)
    _dual_control.validate_visible_reason(
        reason, field_name="reason", max_length=MAX_FREEZE_REASON_LENGTH,
    )
    target_ref, payload = build_global_freeze_change_payload(frozen=frozen)
    validated_executor = _dual_control.validate_target_ref(actor_ref)
    _dual_control._assert_connection_contract(conn)
    _require_platform_role(conn, action="lift_global_freeze")

    with conn.transaction():
        with conn.cursor() as cur:
            _dual_control._assert_tx_read_committed(cur)
            cur.execute(
                "SELECT (p.value->>'frozen')::boolean "
                "FROM spine.send_policy p "
                "WHERE p.policy_key = 'global_send_freeze' FOR UPDATE"
            )
            prow = cur.fetchone()
            if prow is None:
                raise RuntimeError(
                    "the global_send_freeze row is missing — the switch was NOT thrown"
                )
            currently_frozen = bool(prow[0])
            if currently_frozen is bool(frozen):
                raise ValueError(
                    "this switch is already where you are putting it — refusing "
                    "to consume a dual-control grant on a no-op"
                )
        # Strict acyclic lock order: send_policy -> dual_control_requests ->
        # operators (FOR SHARE) -> operator_roles (SHARE). Passing `now=now`
        # directly lets `_consume_dual_control_in_tx` evaluate `clock_timestamp()`
        # STRICTLY AFTER acquiring all locks when `now is None` (#3215).
        # `require_human_executor=True` enforces active operator seat AND
        # Ruling 140 shield-seat exclusion.
        consumed = _dual_control._consume_dual_control_in_tx(
            conn,
            tenant_id=tenant_id,
            request_id=request_id,
            power_kind=_dual_control.POWER_OVER_CAP_SEND,
            target_ref=target_ref,
            action_payload=payload,
            executed_by_ref=validated_executor,
            now=now,
            zone=None,
            require_human_executor=True,
        )
        canonical_handle = consumed.consumed_by_ref
        with conn.cursor() as cur:
            cur.execute(
                "SELECT set_config('app.freeze_actor', %s, true),"
                " set_config('app.freeze_reason', %s, true)",
                (canonical_handle, reason),
            )
            cur.execute(
                "UPDATE spine.send_policy SET value = %s "
                "WHERE policy_key = 'global_send_freeze'",
                (json.dumps({"frozen": bool(frozen)}),),
            )
            if cur.rowcount != 1:
                raise RuntimeError(
                    f"the global_send_freeze row is missing (rows touched: "
                    f"{cur.rowcount}) — the switch was NOT thrown"
                )
    return consumed


def _apply_tenant_freeze_with_dual_control(
    conn,
    *,
    tenant_id: str,
    request_id: str,
    frozen: bool,
    actor_ref: str,
    reason: str,
    now: datetime | None,
) -> _dual_control.DualControlRequest:
    """Atomically verify, consume a dual-control grant, and flip this tenant's
    `spine.tenant_send_freeze` row in ONE PostgreSQL transaction."""
    _validate_freeze_actor_and_reason(actor_ref=actor_ref, reason=reason)
    tenant_id = _dual_control.validate_tenant_id(tenant_id)
    _dual_control.validate_visible_reason(
        reason, field_name="reason", max_length=MAX_FREEZE_REASON_LENGTH,
    )
    target_ref, payload = build_tenant_freeze_change_payload(
        tenant_id=tenant_id, frozen=frozen
    )
    validated_executor = _dual_control.validate_target_ref(actor_ref)
    _dual_control._assert_connection_contract(conn)

    with conn.transaction():
        with conn.cursor() as cur:
            _dual_control._assert_tx_read_committed(cur)
            assert_session_tenant(cur, tenant_id)
            cur.execute(
                "SELECT f.frozen FROM spine.tenant_send_freeze f "
                "WHERE f.tenant_id = %s FOR UPDATE",
                (tenant_id,),
            )
            trow = cur.fetchone()
            currently_frozen = bool(trow[0]) if trow is not None else False
            if currently_frozen is bool(frozen):
                raise ValueError(
                    "this switch is already where you are putting it — refusing "
                    "to consume a dual-control grant on a no-op"
                )
        consumed = _dual_control._consume_dual_control_in_tx(
            conn,
            tenant_id=tenant_id,
            request_id=request_id,
            power_kind=_dual_control.POWER_OVER_CAP_SEND,
            target_ref=target_ref,
            action_payload=payload,
            executed_by_ref=validated_executor,
            now=now,
            zone=None,
            require_human_executor=True,
        )
        canonical_handle = consumed.consumed_by_ref
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            cur.execute(
                "SELECT set_config('app.freeze_actor', %s, true),"
                " set_config('app.freeze_reason', %s, true)",
                (canonical_handle, reason),
            )
            cur.execute(
                "INSERT INTO spine.tenant_send_freeze (tenant_id, frozen,"
                " thrown_by, reason) VALUES (%s, %s, %s, %s) ON CONFLICT "
                "(tenant_id) DO UPDATE SET frozen = EXCLUDED.frozen",
                (tenant_id, bool(frozen), canonical_handle, reason),
            )
    return consumed


def lift_global_freeze(
    conn,
    *,
    tenant_id: str,
    request_id: str,
    actor_ref: str,
    reason: str,
    now: datetime,
) -> _dual_control.DualControlRequest:
    """Lift `global_send_freeze` (`frozen=False`) under a platform-role countersigned two-human dual-control grant.

    Enforces the dual-control connection contract and platform-role guard
    before any SQL, then locks `spine.send_policy`, consumes the single-use
    grant, and flips `global_send_freeze` atomically in one transaction.
    """
    now_utc = _dual_control.validate_clock(now)
    return _apply_global_freeze_with_dual_control(
        conn,
        tenant_id=tenant_id,
        request_id=request_id,
        frozen=False,
        actor_ref=actor_ref,
        reason=reason,
        now=now_utc,
    )


def lift_tenant_freeze(
    conn,
    *,
    tenant_id: str,
    request_id: str,
    actor_ref: str,
    reason: str,
    now: datetime,
) -> _dual_control.DualControlRequest:
    """Lift this tenant's `spine.tenant_send_freeze` (`frozen=False`) under a
    countersigned two-human dual-control grant in ONE atomic transaction."""
    now_utc = _dual_control.validate_clock(now)
    return _apply_tenant_freeze_with_dual_control(
        conn,
        tenant_id=tenant_id,
        request_id=request_id,
        frozen=False,
        actor_ref=actor_ref,
        reason=reason,
        now=now_utc,
    )


class StaleFreezeLift(Exception):
    """A lift named an earlier freeze episode; another freeze now stands.

    Issue #1180 (founder ruling 2026-12-01, "Refuse the lift, never the stop"):
    refused atomically under row lock so a colleague's newer stop is never
    lifted with a reason typed for an earlier one.
    """

    def __init__(self, *, episode_id: str, thrown_by: str, reason: str,
                 at: datetime):
        self.episode_id = episode_id
        self.thrown_by = thrown_by
        self.reason = reason
        self.at = at
        super().__init__(
            f"another freeze now stands ({thrown_by} at {at.isoformat()})")


class FreezeAlreadyAtState(Exception):
    """The campus switch is already in the requested position under lock."""

    def __init__(self, *, frozen: bool, actor_ref: str | None = None,
                 thrown_by: str | None = None,
                 reason: str | None = None, at: datetime | None = None,
                 episode_id: str | None = None):
        owner = actor_ref if actor_ref is not None else thrown_by
        self.frozen = frozen
        self.actor_ref = owner
        self.thrown_by = owner
        self.reason = reason
        self.at = at
        self.episode_id = episode_id
        super().__init__("this campus switch is already in that state")


class FreezeReasonReviewError(Exception):
    """A confirmation or replacement of a freeze reason cannot be recorded."""

    def __init__(self, detail: str, *, standing_freeze: dict | None = None,
                 status_code: int = 409):
        self.detail = detail
        self.standing_freeze = standing_freeze
        self.status_code = status_code
        super().__init__(detail)


def _standing_campus_freeze(cur, tenant_id: str):
    """Return `(episode_id, actor_ref, effective_reason, at)` for the latest
    campus `frozen` episode, ordered strictly by `episode_seq DESC`."""
    cur.execute(
        "SELECT e.episode_id::text, e.actor_ref, "
        "       COALESCE(CASE WHEN e.situation_changed "
        "                     AND r.decision = 'replaced' "
        "                     THEN r.reason END, e.reason), "
        "       e.at "
        "FROM spine.send_freeze_episodes e "
        "LEFT JOIN spine.send_freeze_reason_reviews r "
        "  ON r.tenant_id = e.tenant_id "
        " AND r.episode_id = e.episode_id "
        "WHERE e.scope = 'tenant' AND e.tenant_id = %s "
        "  AND e.action = 'frozen' "
        "ORDER BY e.episode_seq DESC LIMIT 1",
        (tenant_id,))
    return cur.fetchone()


def set_freeze(conn, *, actor_ref: str, reason: str, frozen: bool,
               tenant_id: str | None = None,
               expected_episode_id: str | None = None,
               seen_episode_id: str | None = None,
               check_seen_episode: bool = False,
               situation_changed: bool = False,
               report_already_at_state: bool = False,
               dual_control_request_id: str | None = None,
               dual_control_tenant_id: str | None = None,
               dual_control_now: datetime | None = None) -> None:
    """Throw or lift a send freeze, attributably. Global when
    `tenant_id` is None. Refuses an unnamed actor or an empty reason —
    'a named human always in the loop' applies most exactly here, and
    since 0083 the schema refuses it too (this check is the earlier,
    kinder error, never the only one).

    **THIS IS AN ACT, NOT A SETTING, AND IT IS NOT IDEMPOTENT.** Since
    the fourth Q-25 door, 0083 REFUSES BY NAME a write that puts a
    switch where it already is ('this switch is already where you are
    putting it') rather than passing it over and dropping the reason you
    gave with it. A caller that wants a STATE — a fixture seating the
    world, a console offering a toggle — reads the switch first and calls
    this only when it has to move; a caller that means an ACT calls it
    and lets the refusal be heard. The fence's reading is the reading
    that counts when there is no row: a missing campus row is NOT FROZEN,
    a missing platform row is FROZEN (send.py's two COALESCEs).
    **AND SINCE THE FIFTH DOOR THAT COVERS AN ARRIVAL TOO**: calling this
    with `frozen=False` on a campus that has no row yet is refused by the
    same sentence, because the fence already reads that campus as open —
    a first row seated OPEN is a non-act wearing an INSERT. A campus's
    first row lands only on its first throw. The platform row cannot be
    absent at all any more (0083 refuses its DELETE, TRUNCATE and
    re-key), so `tenant_id=None` is always an UPDATE."""
    if dual_control_now is not None:
        dual_control_now = _dual_control.validate_clock(dual_control_now)
    if type(frozen) is not bool:
        raise ValueError("frozen must be a boolean")
    # Enforce exact str + 0107/0109 single-line visible text (rejecting
    # \n/\r/\t/C0/C1/DEL/U+2028/U+2029, bidi controls U+202A-202E/U+2066-2069,
    # lone surrogates, and str subclasses) + 512 ceiling BEFORE opening
    # conn.transaction() (#3135).
    _validate_freeze_actor_and_reason(actor_ref=actor_ref, reason=reason)
    if dual_control_request_id is not None:
        if tenant_id is not None:
            canon_tenant = _dual_control.validate_tenant_id(tenant_id)
            if dual_control_tenant_id is not None:
                canon_dc_tenant = _dual_control.validate_tenant_id(
                    dual_control_tenant_id
                )
                if canon_dc_tenant != canon_tenant:
                    raise ValueError(
                        "dual_control_tenant_id must match tenant_id when both are provided"
                    )
            _apply_tenant_freeze_with_dual_control(
                conn,
                tenant_id=canon_tenant,
                request_id=dual_control_request_id,
                frozen=bool(frozen),
                actor_ref=actor_ref,
                reason=reason,
                now=dual_control_now,
            )
            return
        if dual_control_tenant_id is None:
            raise ValueError(
                "dual_control_tenant_id is required when dual_control_request_id is provided"
            )
        _apply_global_freeze_with_dual_control(
            conn,
            tenant_id=dual_control_tenant_id,
            request_id=dual_control_request_id,
            frozen=bool(frozen),
            actor_ref=actor_ref,
            reason=reason,
            now=dual_control_now,
        )
        return
    with conn.transaction(), conn.cursor() as cur:
        if tenant_id is None:
            # Tenant-scoped role `spine_app` cannot throw or lift platform-wide
            # `global_send_freeze`. For campus-scoped freezes (`tenant_id is not
            # None`), single-named-human throw/lift with typed reason behaves
            # uniformly across DB roles per Founder Ruling R2 (0083); callers
            # wanting two-human dual control opt in via `lift_tenant_freeze` or
            # `dual_control_request_id`.
            _require_platform_role(conn, action="set_freeze(tenant_id=None)")
        else:
            if not frozen and (expected_episode_id is not None
                               or report_already_at_state):
                # Issue #1180 (lift half): lock the campus switch row and check
                # standing state + episode atomically before moving it.
                cur.execute(
                    "SELECT frozen, thrown_by, reason, updated_at "
                    "FROM spine.tenant_send_freeze "
                    "WHERE tenant_id = %s FOR UPDATE",
                    (tenant_id,))
                row = cur.fetchone()
                if not row or not row[0]:
                    raise FreezeAlreadyAtState(frozen=False)
                if expected_episode_id is not None:
                    standing = _standing_campus_freeze(cur, tenant_id)
                    if standing is None:
                        raise StaleFreezeLift(
                            episode_id="", thrown_by=row[1],
                            reason=row[2], at=row[3])
                    if standing[0] != str(expected_episode_id):
                        raise StaleFreezeLift(
                            episode_id=standing[0], thrown_by=standing[1],
                            reason=standing[2], at=standing[3])
            elif frozen:
                # Issue #1180 (stop half): NEVER refuse a stale stop, and NEVER
                # check standing state outside FOR UPDATE. Lock the campus
                # switch row first; ONLY if no row exists yet (zero row lock
                # held), acquire the per-tenant advisory lock and re-lock FOR
                # UPDATE so concurrent first freezes serialize for ALL campus
                # `frozen=True` writes with an acyclic lock order (never AB-BA
                # with row locks).
                cur.execute(
                    "SELECT frozen, thrown_by, reason, updated_at "
                    "FROM spine.tenant_send_freeze "
                    "WHERE tenant_id = %s FOR UPDATE",
                    (tenant_id,))
                row = cur.fetchone()
                if row is None:
                    cur.execute(
                        "SELECT pg_advisory_xact_lock("
                        "hashtextextended('send_freeze:' || %s, 0))",
                        (tenant_id,))
                    cur.execute(
                        "SELECT frozen, thrown_by, reason, updated_at "
                        "FROM spine.tenant_send_freeze "
                        "WHERE tenant_id = %s FOR UPDATE",
                        (tenant_id,))
                    row = cur.fetchone()
                if report_already_at_state and row is not None and row[0]:
                    standing = _standing_campus_freeze(cur, tenant_id)
                    if standing is not None:
                        raise FreezeAlreadyAtState(
                            frozen=True,
                            actor_ref=standing[1],
                            reason=standing[2],
                            at=standing[3],
                            episode_id=standing[0],
                        )
                    raise FreezeAlreadyAtState(
                        frozen=True,
                        actor_ref=row[1],
                        reason=row[2],
                        at=row[3],
                        episode_id=None,
                    )
                if check_seen_episode:
                    cur.execute(
                        "SELECT episode_id::text "
                        "FROM spine.send_freeze_episodes "
                        "WHERE scope = 'tenant' AND tenant_id = %s "
                        "ORDER BY episode_seq DESC LIMIT 1",
                        (tenant_id,))
                    latest = cur.fetchone()
                    latest_id = latest[0] if latest else None
                    if seen_episode_id is None:
                        if latest_id is not None:
                            situation_changed = True
                    else:
                        try:
                            canonical_seen = str(
                                uuid.UUID(str(seen_episode_id)))
                        except (ValueError, AttributeError, TypeError):
                            situation_changed = True
                        else:
                            if latest_id != canonical_seen:
                                situation_changed = True
        # LOCAL: the name governs this flip and dies with the
        # transaction, so the next statement on this connection cannot
        # ride a name it never gave.
        cur.execute(
            "SELECT set_config('app.freeze_actor', %s, true),"
            " set_config('app.freeze_reason', %s, true),"
            " set_config('app.freeze_situation_changed', %s, true)",
            (actor_ref, reason,
             "true" if (frozen and tenant_id is not None
                        and situation_changed) else "false"))
        if tenant_id is None:
            # version/updated_at are 0068's `send_policy_bump` trigger's
            # to write on both tables — a writer that also wrote them was
            # a second author of one fact.
            cur.execute(
                "UPDATE spine.send_policy SET value = %s "
                "WHERE policy_key = 'global_send_freeze'",
                (json.dumps({"frozen": frozen}),))
            if cur.rowcount != 1:
                # the ratified row (0067) is missing: the fence reads it
                # to decide whether bytes may move, so a silent no-op
                # here would report a freeze that was never thrown. Since
                # the fifth door this is a belt against a database BELOW
                # 0083 — from 0083 on, the row's absence cannot be made.
                raise RuntimeError(
                    f"the global_send_freeze row is missing (rows touched: "
                    f"{cur.rowcount}) — the switch was NOT thrown")
        else:
            # the conflict arm sets `frozen` and NOTHING ELSE: 0083's
            # BEFORE seat ASSIGNS thrown_by/reason from the GUCs, so
            # `DO UPDATE SET thrown_by = EXCLUDED.thrown_by` was a second
            # author writing the same fact one statement earlier — inert
            # on a good day and a disagreement waiting to happen on any
            # other. One writer per fact.
            cur.execute(
                "INSERT INTO spine.tenant_send_freeze (tenant_id, frozen,"
                " thrown_by, reason) VALUES (%s, %s, %s, %s) ON CONFLICT "
                "(tenant_id) DO UPDATE SET frozen = EXCLUDED.frozen",
                (tenant_id, frozen, actor_ref, reason))


def review_freeze_reason(conn, *, tenant_id: str, actor_ref: str,
                         episode_id: str, decision: str,
                         reason: str | None = None) -> None:
    """Append-only confirmation or replacement of a stale-situation freeze's
    reason (issue #1180, founder ruling 2026-12-01).

    Locks the campus switch row, verifies the named episode is the currently
    standing campus freeze and was recorded with `situation_changed = true`
    without an existing review, and inserts one immutable row into
    `spine.send_freeze_reason_reviews`. Never unfreezes the campus.
    """
    require_visible_single_line(
        actor_ref,
        empty_message="a freeze reason review needs a named human",
        field="actor_ref",
    )
    if not _has_non_forbidden_visible_char(actor_ref):
        raise ValueError("a freeze reason review needs a named human")
    if decision not in ("confirmed", "replaced"):
        raise ValueError(f"unknown freeze reason review decision: {decision!r}")
    if decision == "replaced":
        if reason is None or _CONTROL.search(reason):
            raise ValueError(
                "replacing a freeze reason needs one line of visible plain "
                "text (1..512 chars, no control or bidi override characters)")
        try:
            validate_freeze_reason(reason)
        except ValueError as exc:
            raise ValueError(
                "replacing a freeze reason needs one line of visible plain "
                "text (1..512 chars, no control or bidi override characters)"
            ) from exc
    with conn.transaction(), conn.cursor() as cur:
        cur.execute(
            "SELECT frozen FROM spine.tenant_send_freeze "
            "WHERE tenant_id = %s FOR UPDATE",
            (tenant_id,))
        row = cur.fetchone()
        if not row or not row[0]:
            raise FreezeReasonReviewError(
                "this campus's sends are NOT frozen — there is no standing "
                "freeze whose reason can be confirmed or replaced.")
        cur.execute(
            "SELECT e.episode_id::text, e.actor_ref, e.reason, e.at, "
            "       e.situation_changed, r.decision, r.reason "
            "FROM spine.send_freeze_episodes e "
            "LEFT JOIN spine.send_freeze_reason_reviews r "
            "  ON r.tenant_id = e.tenant_id AND r.episode_id = e.episode_id "
            "WHERE e.scope = 'tenant' AND e.tenant_id = %s "
            "  AND e.action = 'frozen' "
            "ORDER BY e.episode_seq DESC LIMIT 1",
            (tenant_id,))
        standing = cur.fetchone()
        if standing is None:
            raise FreezeReasonReviewError(
                "the standing freeze has no recorded episode to confirm or "
                "replace.")
        (ep_id, ep_actor, ep_reason, ep_at,
         ep_changed, existing_decision, existing_reason) = standing
        if ep_id != str(episode_id):
            active_reason = (existing_reason
                             if existing_decision == "replaced"
                             else ep_reason)
            raise FreezeReasonReviewError(
                "another freeze now stands — this review named an earlier "
                f"freeze. {ep_actor!r} stopped this campus at "
                f"{ep_at.isoformat()} for the recorded reason "
                f"{active_reason!r}. Nothing changed and sending stays "
                "stopped.",
                standing_freeze={
                    "episode_id": ep_id,
                    "thrown_by": ep_actor,
                    "reason": active_reason,
                    "at": ep_at.isoformat(),
                })
        if actor_ref != ep_actor:
            raise FreezeReasonReviewError(
                f"only {ep_actor!r}, who threw this freeze, may confirm or "
                "replace its recorded reason. Nothing changed and sending "
                "stays stopped.",
                status_code=403)
        if not ep_changed:
            raise FreezeReasonReviewError(
                "the standing freeze's reason was not marked as typed before "
                "a situation change — there is no pending confirmation for "
                "this freeze.")
        if existing_decision is not None:
            raise FreezeReasonReviewError(
                "the standing freeze's reason has already been confirmed or "
                "replaced. Nothing changed and sending stays stopped.")
        recorded_reason = ep_reason if decision == "confirmed" else reason
        cur.execute(
            "INSERT INTO spine.send_freeze_reason_reviews "
            "(tenant_id, episode_id, decision, actor_ref, reason) "
            "VALUES (%s, %s, %s, %s, %s)",
            (tenant_id, ep_id, decision, actor_ref, recorded_reason))


def send_frozen(cur, tenant_id: str) -> tuple[bool, bool]:
    """`(global_frozen, campus_frozen)`, read the way the fence reads them:
    a missing PLATFORM row is FROZEN (fail closed), an absent CAMPUS row is
    not. Extracted 2026-09-30 from `_refuse_under_freeze` below (the
    ride-back ask, U-RP; maker 4718) so the ask's send asks the same one
    reading rather than a second spelling of it."""
    cur.execute(
        "SELECT COALESCE((SELECT (p.value->>'frozen')::boolean "
        "                 FROM spine.send_policy p "
        "                 WHERE p.policy_key = 'global_send_freeze'), true), "
        "       COALESCE((SELECT f.frozen "
        "                 FROM spine.tenant_send_freeze f "
        "                 WHERE f.tenant_id = %s), false)",
        (tenant_id,))
    return cur.fetchone()


def _refuse_under_freeze(cur, tenant_id: str, *, composed: bool,
                         leaves: str | None = None) -> None:
    """Canon (ARCHITECTURE.md:695-698): under an active send-freeze a
    correction requires TWO-PERSON approval, and that ceremony is unbuilt.

    **READ THE WAY THE FENCE READS IT, because a second reading of one
    switch is a disagreement waiting to happen.** Missing PLATFORM row =
    FROZEN (fail closed); absent CAMPUS row = unfrozen. Both are checked:
    canon says "an active send-freeze" and the global switch is one.

    One function, every call site — C1b's entry check and pre-commit
    re-check, and `compose.record_approval`'s lineage check — because two
    copies of one switch reading is the exact disagreement this
    docstring's first paragraph warns about.

    **`leaves` NAMES WHAT THE REFUSAL LEAVES BEHIND, AND IT EXISTS
    BECAUSE THE DEFAULT SENTENCE WOULD OTHERWISE LIE AT THE NEW CALL
    SITE.** From C1b's entry check nothing has been composed yet, so the
    un-composed branch is exact. From `record_approval` a DRAFT already
    exists — composed either by an earlier COMPLETED act (standalone:
    the draft survives this refusal) or by the SAME still-open confession
    act (C1b's path: the whole act, draft included, rolls back) — which
    is why that call site's `leaves` sentence names both fates as
    conditional rather than asserting either one (door 5 caught the
    first wording asserting only the committed-earlier fate — false from
    exactly the caller the kwarg exists to serve). The switch reading is
    shared; what each refusal says it left is the caller's own fact.
    """
    global_frozen, tenant_frozen = send_frozen(cur, tenant_id)
    if not (global_frozen or tenant_frozen):
        return
    which = "GLOBAL" if global_frozen else "campus"
    when = ("was thrown WHILE this confession was being composed and "
            "approved" if composed else "is live")
    left = leaves or ("the whole act — notice, audience slot, approval and "
                      "staged events — is rolled back" if composed else
                      "nothing has been composed and nothing approved")
    raise ValueError(
        f"the {which} send FREEZE {when}, and canon "
        "(ARCHITECTURE.md:695-698) requires a correction under "
        "an active send-freeze to carry TWO-PERSON approval "
        "(E9.3-class) — the freeze exists precisely for the "
        "compromised-approver / channel-hijack case that a "
        "single-approver correction would re-open. This piece "
        "approves on ONE named human's authority and the "
        "two-person ceremony is NOT BUILT, so the confession "
        f"is refused rather than flown on the one signature the "
        f"freeze was thrown to distrust: {left}. Lift the freeze "
        "(notify/freeze.py, which records who and why) or build "
        "the second-approver ceremony")
